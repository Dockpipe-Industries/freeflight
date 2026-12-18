#pragma once
#include "freeflight/process.hpp"
#include "freeflight/worktrees.hpp"
#include <filesystem>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <stdexcept>
#include <stop_token>
#include <string>

namespace freeflight {
using Json = nlohmann::json;

class EngineError : public std::runtime_error {
  public:
    explicit EngineError(Json detail)
        : std::runtime_error(detail.dump()), detail(std::move(detail)) {}
    Json detail;
};

class Server {
  public:
    explicit Server(const Json &configuration);
    Json tools() const;
    Json call(const std::string &name, const Json &arguments, std::stop_token stop);
    void clientRoots(const Json &roots);

  private:
    struct Engine {
        std::unique_ptr<Process> process;
        Json capabilities;
        std::filesystem::path root;
    };
    std::vector<std::filesystem::path> roots_;
    std::vector<std::filesystem::path> active_;
    Json candidates_ = Json::array();
    Json resources_;
    bool trustedCsharp_ = false;
    bool sourceRoots_ = false;
    std::set<std::filesystem::path> explicitWorkspaces_;
    std::filesystem::path route(const std::filesystem::path &root,
                                const std::filesystem::path &file, const std::string &language,
                                std::stop_token stop) const;
    std::vector<std::filesystem::path> trustedRoots_;
    Worktrees worktrees_;
    std::map<std::filesystem::path, Worktree> linked_;
    /// Search access and trust roots together under one cancellable entry budget.
    std::map<std::filesystem::path, Worktree> discoverLinks(std::stop_token stop) const;
    bool projectTrusted(const std::filesystem::path &root) const;
    bool trusts(const std::filesystem::path &root) const;
    std::string defaultProject_;
    std::map<std::filesystem::path, std::string> projects_;
    std::map<std::filesystem::path, std::string> associations_;
    std::map<std::string, std::vector<std::string>> commands_;
    std::map<std::string, Engine> engines_;
    /// Resolve an absolute path without granting access. Callers must check containment.
    std::filesystem::path resolve(const std::string &path) const;
    void requireAuthorized(const std::filesystem::path &canonicalPath) const;
    /// Return the owning registration for an external project or throw if outside policy.
    std::optional<Worktree> registrationFor(const std::filesystem::path &root,
                                            std::stop_token stop) const;
    void close(const std::filesystem::path &root);
    Engine &engine(const std::filesystem::path &root, const std::string &language,
                   std::stop_token stop);
    unsigned long sequence_ = 0;
};
} // namespace freeflight
