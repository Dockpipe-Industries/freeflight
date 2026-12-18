#include "freeflight/path.hpp"
#include "freeflight/server.hpp"
#include <fstream>
#include <random>

using namespace freeflight;
namespace fs = std::filesystem;

namespace {
class Client {
  public:
    explicit Client(const std::string &binary, const fs::path &config)
        : server_({binary, "--config", pathToUtf8(config)}) {}

    /// Return the advertised MCP tools for this session.
    Json tools() {
        return request("tools/list", Json::object()).at("tools");
    }

    /// Exercise the public tool boundary and preserve errors for assertions.
    Json call(const std::string &name, const Json &arguments) {
        auto result = request("tools/call", {{"name", name}, {"arguments", arguments}});
        if (result.value("isError", false))
            throw std::runtime_error(result.at("content").at(0).at("text").get<std::string>());
        return result.at("structuredContent");
    }

  private:
    Process server_;
    int sequence_ = 0;

    Json request(const std::string &method, Json params) {
        params["_meta"] = {{"io.modelcontextprotocol/protocolVersion", "2026-07-28"},
                           {"io.modelcontextprotocol/clientCapabilities", Json::object()}};
        return server_
            .request(
                {{"jsonrpc", "2.0"}, {"id", ++sequence_}, {"method", method}, {"params", params}})
            .at("result");
    }
};
/// Construct reciprocal metadata without invoking commands from a workspace.
void registerCheckout(const fs::path &common, const fs::path &checkout) {
    const auto registration = common / "worktrees" / checkout.filename();
    fs::create_directories(registration);
    fs::create_directory(checkout);
    std::ofstream(registration / "HEAD") << "fixture\n";
    std::ofstream(registration / "commondir") << "../..\n";
    std::ofstream(registration / "gitdir") << pathToUtf8(checkout / ".git") << '\n';
    std::ofstream(checkout / ".git") << "gitdir: " << pathToUtf8(registration) << '\n';
}

void expectFailure(Client &server, const std::string &operation, const Json &arguments,
                   std::string_view message) {
    try {
        server.call(operation, arguments);
    } catch (const std::runtime_error &error) {
        if (std::string_view(error.what()).find(message) != std::string_view::npos)
            return;
        throw;
    }
    throw std::runtime_error("Unexpected success for " + operation);
}
} // namespace

/// Verify registration, explicit activation and revocation in one server lifetime.
int main(int argc, char **argv) {
    if (argc != 2)
        return 1;
    const auto base = fs::canonical(fs::current_path()) /
                      ("activation-" + std::to_string(std::random_device{}()));
    if (!fs::create_directory(base))
        return 1;
    const auto main = base / "main";
    const auto common = main / ".git";
    fs::create_directories(common / "objects");
    fs::create_directory(common / "refs");
    std::ofstream(common / "HEAD") << "fixture\n";
    const auto first = base / "first";
    const auto second = base / "second";
    registerCheckout(common, first);
    const auto config = base / "server.json";
    std::ofstream(config) << Json{{"engines", Json::object()},
                                  {"trustedRoots", Json::array({pathToUtf8(main)})}};
    Client server(argv[1], config);
    const auto initial = server.call("workspace.list", Json::object());
    registerCheckout(common, second);
    for (const auto &tool : server.tools().get<Json::array_t>()) {
        const auto name = tool.at("name");
        if ((name == "workspace.discover" || name == "engine.capabilities" ||
             name == "semantic.query") &&
            tool.at("description").get<std::string>().find("workspace.open") == std::string::npos)
            return 1;
    }
    for (int attempt = 0; attempt < 2; ++attempt) {
        const auto found = server.call("workspace.discover", Json::object());
        if (found.at("linkedWorktrees") != Json::array({pathToUtf8(first), pathToUtf8(second)}))
            return 1;
        for (const auto &checkout : {first, second}) {
            for (const auto *language : {"pipelang", "cpp"}) {
                Json arguments = {{"root", pathToUtf8(checkout)}, {"language", language}};
                expectFailure(server, "engine.capabilities", arguments, "workspace.open");
                arguments["operation"] = "workspaceSymbols";
                expectFailure(server, "semantic.query", arguments, "workspace.open");
            }
        }
        if (server.call("workspace.list", Json::object()) != initial)
            return 1;
    }
    for (const auto &checkout : {first, second}) {
        Json arguments = {{"root", pathToUtf8(checkout)}};
        if (!server.call("workspace.open", arguments).at("active").get<bool>())
            return 1;
        arguments["language"] = "cpp";
        expectFailure(server, "engine.capabilities", arguments, "lsp_backend_unavailable");
    }
    fs::remove(common / "worktrees/second/gitdir");
    const auto unrelated = base / "other";
    fs::create_directories(unrelated / ".git");
    for (const auto &path : {second, unrelated}) {
        Json arguments = {{"root", pathToUtf8(path)}};
        expectFailure(server, "workspace.open", arguments, "outside startup-authorized");
        arguments["language"] = "cpp";
        expectFailure(server, "engine.capabilities", arguments, "outside startup-authorized");
    }
    fs::remove_all(base);
}
