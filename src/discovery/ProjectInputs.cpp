#include "freeflight/discovery.hpp"
#include "freeflight/path.hpp"
#include <Discovery.hpp>
#include <algorithm>
#include <fstream>
#include <random>
#include <set>

namespace freeflight {
namespace {
namespace fs = std::filesystem;
using Rules = discovery::ProjectRules;

bool contains(const fs::path &root, const fs::path &path) {
    const auto relative = path.lexically_relative(root);
    return !relative.empty() && !relative.is_absolute() && *relative.begin() != "..";
}

fs::path sdkDirectory(const fs::path &sdk, const fs::path &suffix) {
    if (!sdk.is_absolute())
        throw std::runtime_error("Expected an absolute SDK directory");
    const auto path = fs::canonical(sdk) / suffix;
    if (fs::canonical(path) != path || !fs::is_directory(path))
        throw std::runtime_error("Invalid SDK directory");
    return path;
}

struct Inventory {
    std::set<fs::path> sources;
    std::set<fs::path> nested;
    bool database = false;
};

/// Read directory metadata only. Never descend into a linked directory or another checkout.
Inventory scan(const fs::path &root, const fs::path &cache, bool pipe, const Json &limits,
               std::size_t &remaining, std::stop_token stop, Rules &rules) {
    Inventory inventory;
    auto bytes = limits.at("maxWorkspaceBytes").get<std::uintmax_t>();
    std::vector<fs::path> pending{root};
    while (!pending.empty()) {
        const auto directory = pending.back();
        pending.pop_back();
        for (const auto &entry : fs::directory_iterator(directory)) {
            if (stop.stop_requested())
                throw std::runtime_error("Discovery cancelled");
            if (remaining == 0)
                throw std::runtime_error("Project discovery entry limit exceeded");
            --remaining;
            const auto &path = entry.path();
            if (path.filename() == ".git" || path == cache)
                continue;
            if (!pipe && path.filename() == "compile_commands.json") {
                inventory.database = true;
                return inventory;
            }
            if (entry.is_symlink())
                continue;
            if (entry.is_directory()) {
                if (fs::exists(fs::symlink_status(path / ".git")))
                    inventory.nested.insert(path);
                else
                    pending.push_back(path);
                continue;
            }
            if (!entry.is_regular_file())
                continue;
            const auto extension = pathToUtf8(path.extension());
            if (pipe ? extension != ".pipe" : rules.Driver(extension).value().empty())
                continue;
            const auto size = entry.file_size();
            if (size > bytes || size > limits.at("maxFileBytes") ||
                inventory.sources.size() >= limits.at("maxFiles"))
                throw std::runtime_error("Project sources exceed configured limits");
            bytes -= size;
            inventory.sources.insert(path);
        }
    }
    return inventory;
}

/// Read a bounded literal entry hint only from an ordinary in-project CMake file.
std::string manifest(const fs::path &root, const fs::path &directory, size_t limit) {
    if (directory == root || directory.filename() != "src")
        return {};
    const auto file = directory.parent_path() / "CMakeLists.txt";
    if (!fs::is_regular_file(fs::symlink_status(file)) || fs::file_size(file) > limit)
        return {};
    std::ifstream stream(file, std::ios::binary);
    std::string contents(limit, '\0');
    stream.read(contents.data(), static_cast<std::streamsize>(limit));
    contents.resize(stream.gcount());
    return contents;
}

void preparePipe(const fs::path &root, const fs::path &sdk, const Inventory &inventory,
                 Rules &rules, std::vector<std::string> &command, Json &params) {
    if (inventory.sources.empty())
        throw std::runtime_error("No PipeLang source files in this checkout");
    std::map<fs::path, std::string> roots;
    fs::path entry;
    int best = 5;
    const auto limit = std::min<size_t>(262144, params.at("resources").at("maxFileBytes"));
    for (const auto &source : inventory.sources) {
        auto parent = source.parent_path().lexically_relative(root).generic_u8string();
        const std::string relative(parent.begin(), parent.end());
        auto directory =
            (root / pathFromUtf8(rules.SourceRoot(relative).value())).lexically_normal();
        if (directory.filename().empty())
            directory = directory.parent_path();
        if (!roots.contains(directory)) {
            if (roots.size() >= 16)
                throw std::runtime_error("Too many PipeLang roots. Open a smaller project");
            roots.emplace(directory, manifest(root, directory, limit));
        }
        const auto name = source.lexically_relative(directory).generic_u8string();
        const auto rank =
            rules
                .EntryPriority(pathToUtf8(source.filename()), std::string(name.begin(), name.end()),
                               roots.at(directory))
                .value();
        if (rank < best) {
            best = static_cast<int>(rank);
            entry = source;
        }
    }
    command.resize(5);
    command.push_back(pathToUtf8(entry));
    auto selected = pipelang::model::List<std::string>::Empty();
    for (const auto &[directory, contents] : roots) {
        const auto encoded = directory.generic_u8string();
        const std::string key(encoded.begin(), encoded.end());
        if (!rules.NeedsRoot(selected, key).value())
            continue;
        for (const auto &nested : inventory.nested)
            if (contains(directory, nested))
                throw std::runtime_error("PipeLang source root crosses a repository boundary");
        selected.add(key);
        command.push_back(pathToUtf8(directory));
    }
    if (!sdk.empty()) {
        std::vector<std::string> compilerRoots(command.begin() + 6, command.end());
        compilerRoots.push_back(pathToUtf8(sdkDirectory(sdk, "sdk/libraries")));
        params["compilerRoots"] = compilerRoots;
    }
}

std::string gccFlag() {
#ifdef __linux__
    std::error_code error;
    const auto driver = fs::canonical("/usr/bin/c++", error);
    const auto name = driver.filename().string();
    const auto split = name.find("-g++-");
    if (!error && split != std::string::npos) {
        const auto version = name.substr(split + 5);
        const auto install = fs::path("/usr/lib/gcc") / name.substr(0, split) / version;
        if (fs::is_directory(install) &&
            fs::is_regular_file(fs::path("/usr/include/c++") / version / "cstddef"))
            return pathToUtf8(install);
    }
#endif
    return {};
}

/// Write serialized records to a private intermediate file consumed by the existing adapter.
void writeCommands(const fs::path &file, const fs::path &root, const fs::path &sdk,
                   const Inventory &inventory, Rules &rules, std::stop_token stop) {
    const auto toolchain = gccFlag();
    std::string nativeHeaders, jsonHeaders;
    if (!sdk.empty()) {
        nativeHeaders = pathToUtf8(sdkDirectory(sdk, "sdk/pipeview/model/native/include"));
        jsonHeaders = pathToUtf8(sdkDirectory(sdk, "modules/json/include"));
    }
    auto records = Json::array();
    size_t remaining = 32 * 1024 * 1024 - 1;
    for (const auto &source : inventory.sources) {
        if (stop.stop_requested())
            throw std::runtime_error("Discovery cancelled");
        const auto flags = rules
                               .Arguments(pathToUtf8(source.extension()), pathToUtf8(source),
                                          pathToUtf8(root), toolchain, nativeHeaders, jsonHeaders)
                               .value();
        std::vector<std::string> arguments;
        for (int index = 0; index < flags.count(); ++index)
            arguments.push_back(flags.at(index));
        Json record = {{"directory", pathToUtf8(source.parent_path())},
                       {"file", pathToUtf8(source)},
                       {"arguments", arguments}};
        const auto size = record.dump().size() + 1;
        if (size > remaining)
            throw std::runtime_error("Inferred commands exceed 32 MiB");
        remaining -= size;
        records.push_back(std::move(record));
    }
    std::ofstream output(file, std::ios::binary);
    output.exceptions(std::ios::failbit | std::ios::badbit);
    output << records;
    output.close();
}
} // namespace

ProjectInputs::~ProjectInputs() {
    if (!temporary_.empty()) {
        std::error_code ignored;
        fs::remove(temporary_ / "compile_commands.json", ignored);
        fs::remove(temporary_, ignored);
    }
}

void ProjectInputs::prepare(const std::string &language, std::vector<std::string> &command,
                            Json &params, std::stop_token stop) {
    const bool pipe = language == "pipelang";
    if ((!pipe && language != "cpp") || command.size() < 5 || command[2] != language)
        return;
    if (pipe && command.size() > 5 && command[5] != "auto")
        return;
    if (!pipe) {
        if (command.size() < 6)
            return;
        if (command[4] == "discover")
            command[4] = "auto";
        else if (command[4] != "auto" || command.size() < 7 || command[6] != "--sdk")
            return;
    }
    try {
        fs::path sdk;
        if (command.size() > 6 && command[6] == "--sdk") {
            if (command.size() < 8 || !pathFromUtf8(command[7]).is_absolute())
                throw std::runtime_error("Expected absolute SDK directory");
            sdk = pathFromUtf8(command[7]);
            command.erase(command.begin() + 6, command.begin() + 8);
        }
        const auto root = pathFromUtf8(params.at("root").get<std::string>());
        const auto &limits = params.at("resources");
        auto remaining = limits.at("maxDirectoryEntries").get<size_t>();
        Rules rules;
        if (pipe) {
            if (command.size() > 6)
                throw std::runtime_error("Invalid automatic PipeLang settings");
            auto inventory = scan(root, {}, true, limits, remaining, stop, rules);
            preparePipe(root, sdk, inventory, rules, command, params);
            discovered_ = true;
            return;
        }
        const auto cache = pathFromUtf8(command[5]);
        if (!cache.is_absolute())
            throw std::runtime_error("Expected absolute cache path");
        const auto repository = pathFromUtf8(params.value("repository", ""));
        bool mapped = false;
        for (size_t index = 6; index < command.size();) {
            const bool container = command[index] == "--container";
            if (container)
                ++index;
            if (index >= command.size())
                return;
            std::error_code error;
            const auto project = fs::canonical(pathFromUtf8(command[index]), error);
            if (!error && (project == root || project == repository))
                mapped = true;
            index += container ? 4 : 2;
        }
        if (mapped)
            return;
        const auto inventory = scan(root, cache, false, limits, remaining, stop, rules);
        bool inherited = false;
        if (!inventory.database && !repository.empty() &&
            params.at("checkout") == params.at("root"))
            inherited = scan(repository, cache, false, limits, remaining, stop, rules).database;
        if (!rules.Infer(inventory.database, inherited, mapped, inventory.sources.size()).value())
            return;
        fs::create_directories(cache);
        const auto path = cache / ("inferred-" + std::to_string(std::random_device{}()));
        if (!fs::create_directory(path))
            throw std::runtime_error("Could not reserve a private command directory");
        temporary_ = path;
        const auto file = path / "compile_commands.json";
        writeCommands(file, root, sdk, inventory, rules, stop);
        command[4] = pathToUtf8(file);
    } catch (const std::exception &error) {
        throw EngineError({{"code", "lsp_backend_unavailable"}, {"message", error.what()}});
    }
}

void ProjectInputs::describe(Json &analysis) const {
    if (discovered_)
        analysis["coverage"] = "discovered-import-closure";
    if (!temporary_.empty()) {
        analysis["coverage"] = "inferred-commands";
        analysis["degradedFidelity"] = true;
        analysis["loadWarnings"] =
            Json::array({"Inferred commands omit build-specific flags and generated headers."});
    }
}
} // namespace freeflight
