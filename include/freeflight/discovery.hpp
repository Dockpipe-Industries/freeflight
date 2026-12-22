#pragma once
#include "freeflight/server.hpp"

namespace freeflight {
/// Prepare an authorized worker's project inputs. Temporary compile records live through open.
class ProjectInputs {
  public:
    ProjectInputs() = default;
    ProjectInputs(const ProjectInputs &) = delete;
    ProjectInputs &operator=(const ProjectInputs &) = delete;
    ~ProjectInputs();

    /// Resolve automatic projects after the core has established trust and checkout identity.
    void prepare(const std::string &language, std::vector<std::string> &command, Json &params,
                 std::stop_token stop);
    /// Report inferred coverage without changing the backend's supported operations.
    void describe(Json &analysis) const;

  private:
    std::filesystem::path temporary_;
    bool discovered_ = false;
};
} // namespace freeflight
