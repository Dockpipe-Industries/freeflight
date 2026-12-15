#pragma once

#include <filesystem>
#include <map>
#include <stop_token>
#include <vector>

namespace freeflight {
struct Worktree {
    std::filesystem::path repository;
    std::filesystem::path common;
    std::filesystem::path registration;

    /// Recheck both Git pointers before retaining a workspace or its workers.
    bool valid(const std::filesystem::path &checkout) const;
};

class Worktrees {
  public:
    /// Pin separate Git directories only for repositories named by the operator.
    void pin(const std::filesystem::path &repository);

    /// Walk from startup roots to repository boundaries, then read Git registrations.
    /// Stops at the entry budget or throws on cancellation. Never runs Git.
    std::map<std::filesystem::path, Worktree>
    discover(const std::vector<std::filesystem::path> &roots, std::size_t budget,
             std::stop_token stop) const;

  private:
    std::map<std::filesystem::path, std::filesystem::path> separate_;
};
} // namespace freeflight
