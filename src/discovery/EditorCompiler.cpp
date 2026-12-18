#include <algorithm>
#include <compiler.hpp>
#include <iostream>
#include <map>
#include <set>

namespace {
using namespace pipelang::models;
using Json = nlohmann::json;
using Sources = std::vector<ModuleSource>;

/// Collect imports from the compiler's own index. Local modules take precedence.
void addDependencies(Sources &sources) {
    Sources sdk = {
#include "SdkFragments.inc"
    };
    const auto projectIndex = indexProjectSources(sources);
    const auto sdkIndex = indexProjectSources(sdk);
    std::set<std::string> local;
    std::set<std::string> wanted;
    for (const auto &fragment : projectIndex.at("fragments")) {
        local.insert(fragment.at("name").get<std::string>());
        for (const auto &name : fragment.at("imports"))
            wanted.insert(name.get<std::string>());
    }

    const auto &fragments = sdkIndex.at("fragments");
    std::map<std::string, std::string> included;
    bool changed;
    do {
        changed = false;
        for (const auto &fragment : fragments) {
            const auto name = fragment.at("name").get<std::string>();
            if (local.contains(name) || !wanted.contains(name))
                continue;
            if (!included.emplace(fragment.at("path").get<std::string>(), name).second)
                continue;
            for (const auto &dependency : fragment.at("imports"))
                changed |= wanted.insert(dependency.get<std::string>()).second;
        }
    } while (changed);
    for (auto &source : sdk) {
        const auto fragment = included.find(source.path);
        if (fragment == included.end())
            continue;
        source.name = fragment->second;
        sources.push_back(std::move(source));
    }
}

/// SDK offsets have no editor document. Never map them onto a caller's file.
bool dependency(const Json &item) {
    return item.value("path", "").starts_with("sdk/") ||
           item.value("declaration_path", "").starts_with("sdk/");
}

Json analyze(Sources &sources, const std::string &entry) {
    addDependencies(sources);
    if (sources.size() > resourceBudget().sourceFragments)
        throw std::runtime_error("Too many project and SDK fragments");
    auto result = analyzeProjectModules(sources, entry);
    for (const auto *key : {"symbols", "methods", "calls", "types"}) {
        auto &items = result.at(key).get_ref<Json::array_t &>();
        std::erase_if(items, [](const auto &item) {
            return dependency(item) ||
                   (item.contains("definition") && dependency(item.at("definition")));
        });
        for (auto &item : items) {
            if (item.contains("type_definition") && dependency(item.at("type_definition")))
                item.erase("type_definition");
            if (item.contains("implementations"))
                std::erase_if(item.at("implementations").get_ref<Json::array_t &>(), dependency);
        }
    }
    return result;
}

/// Accept only the two bounded, single-request protocols used by navigation.
Json dispatch(const Json &request) {
    const auto protocol = request.at("protocol").get<std::string>();
    const bool index = protocol == "pipelang.native-model-index.v1";
    if (!index && protocol != "pipelang.native-model-analysis.v1")
        throw std::runtime_error("Unsupported editor operation");
    const auto &input = request.at(index ? "sources" : "modules");
    if (!input.is_array() || input.empty() || input.size() > resourceBudget().sourceFragments)
        throw std::runtime_error("Invalid source count");
    Sources sources;
    for (const auto &item : input) {
        const auto path = item.at("path").get<std::string>();
        if (path.starts_with("sdk/"))
            throw std::runtime_error("Reserved SDK namespace");
        sources.push_back({item.value("name", ""), item.at("source").get<std::string>(), path});
    }
    try {
        if (index)
            return indexProjectSources(sources);
        return analyze(sources, request.at("entry").get<std::string>());
    } catch (const Diagnostic &error) {
        Json detail = {{"code", "PLM1001"},      {"message", error.what()}, {"path", error.path},
                       {"module", error.module}, {"offset", error.offset},  {"length", 0}};
        return {{"ok", false}, {"protocol", protocol}, {"diagnostics", Json::array({detail})}};
    }
}
} // namespace

/// Run one compiler request over stdio without reading project files or launching tools.
int main() {
    try {
        const auto &limits = resourceBudget();
        std::string input(limits.inputBytes + 1, '\0');
        std::cin.read(input.data(), static_cast<std::streamsize>(input.size()));
        if (!std::cin.eof())
            return 2;
        input.resize(std::cin.gcount());
        const auto request = Json::parse(input, [](int depth, Json::parse_event_t, Json &) {
            if (depth > 16)
                throw std::runtime_error("Invalid request depth");
            return true;
        });
        const auto output = dispatch(request).dump();
        if (output.size() >= limits.outputBytes)
            return 2;
        std::cout << output << '\n';
        return std::cout ? 0 : 2;
    } catch (const std::exception &) {
        return 2;
    }
}
