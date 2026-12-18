#include "freeflight/worktrees.hpp"
#include "freeflight/path.hpp"
#include <algorithm>
#include <array>
#include <deque>
#include <fstream>
#include <set>

namespace freeflight {
namespace fs = std::filesystem;
namespace {
// Compare the recorded location itself, so replacing a checkout, registration or
// metadata directory with a symlink cannot redirect the grant to its target.
bool directory(const fs::path &path) {
    std::error_code error;
    return !path.empty() && fs::is_directory(fs::symlink_status(path, error)) &&
           fs::canonical(path, error) == path;
}

bool regular(const fs::path &path) {
    std::error_code error;
    return fs::is_regular_file(fs::symlink_status(path, error)) &&
           fs::canonical(path, error) == path;
}

/// Read one bounded Git path, relative to the file containing it when applicable.
/// Missing, malformed and partially updated metadata never confer access.
fs::path pointer(const fs::path &file, std::string_view prefix = {}) {
    if (!regular(file))
        return {};
    std::ifstream input(file, std::ios::binary);
    std::array<char, 32768> buffer;
    input.read(buffer.data(), buffer.size());
    if (!input.eof() || input.bad())
        return {};
    std::string_view line(buffer.data(), input.gcount());
    if (line.ends_with('\n'))
        line.remove_suffix(1);
    if (line.ends_with('\r'))
        line.remove_suffix(1);
    if (!line.starts_with(prefix) || line.find_first_of("\r\n\0", 0, 3) != line.npos)
        return {};
    line.remove_prefix(prefix.size());
    if (line.empty())
        return {};
    try {
        const auto target = pathFromUtf8(line);
        if (!target.is_absolute() && target.has_root_path())
            return {};
        const auto resolved = file.parent_path() / target;
        std::error_code error;
        const auto canonical = fs::canonical(resolved, error);
        auto normalized = resolved.lexically_normal();
        if (!normalized.has_filename())
            normalized = normalized.parent_path();
        if (error || canonical != normalized)
            return {};
        return canonical;
    } catch (const fs::filesystem_error &) {
        return {};
    }
}

bool repositoryMetadata(const fs::path &common) {
    return directory(common) && regular(common / "HEAD") && directory(common / "objects") &&
           directory(common / "refs");
}
} // namespace

bool Worktree::valid() const {
    const auto marker = repository / ".git";
    return directory(repository) && (marker == common || pointer(marker, "gitdir: ") == common) &&
           repositoryMetadata(common) && directory(common / "worktrees") &&
           directory(registration) && regular(registration / "HEAD") &&
           pointer(registration / "commondir") == common && directory(checkout) &&
           pointer(registration / "gitdir") == checkout / ".git" &&
           pointer(checkout / ".git", "gitdir: ") == registration;
}

void Worktrees::pin(const fs::path &repository) {
    const auto common = pointer(repository / ".git", "gitdir: ");
    if (repositoryMetadata(common))
        separate_.emplace(repository, common);
}

std::map<fs::path, Worktree> Worktrees::discover(const std::vector<fs::path> &roots,
                                                 std::size_t budget, std::stop_token stop) const {
    std::map<fs::path, Worktree> result;
    std::deque<fs::path> pending(roots.begin(), roots.end());
    // Probe only fixed metadata on startup roots before spending the shared
    // entry budget. Preserve configuration order within each priority group.
    std::stable_partition(pending.begin(), pending.end(), [&](const fs::path &root) {
        if (stop.stop_requested())
            throw std::runtime_error("Cancelled");
        return directory(root) && (separate_.contains(root) || repositoryMetadata(root / ".git"));
    });

    std::set<fs::path> visited;
    while (!pending.empty() && budget > 0) {
        if (stop.stop_requested())
            throw std::runtime_error("Cancelled");
        auto repository = std::move(pending.front());
        pending.pop_front();
        if (!visited.insert(repository).second || !directory(repository))
            continue;
        auto common = repository / ".git";
        if (const auto pin = separate_.find(repository); pin != separate_.end())
            common = pin->second;
        const bool boundary = repositoryMetadata(common);
        if (!boundary && regular(repository / ".git"))
            continue;
        const auto parent = boundary ? common / "worktrees" : repository;
        if (!directory(parent))
            continue;
        std::error_code error;
        for (fs::directory_iterator it(parent, error), end; !error && it != end && budget > 0;
             it.increment(error)) {
            if (stop.stop_requested())
                throw std::runtime_error("Cancelled");
            --budget;
            const auto &path = it->path();
            if (!fs::is_directory(it->symlink_status(error)))
                continue;
            if (!boundary) {
                if (path.filename() != ".git")
                    pending.push_back(path);
                continue;
            }
            const auto marker = pointer(path / "gitdir");
            if (marker.filename() != ".git")
                continue;
            const auto checkout = marker.parent_path();
            Worktree worktree{repository, common, path, checkout};
            if (worktree.valid())
                result.emplace(checkout, std::move(worktree));
        }
    }
    return result;
}
} // namespace freeflight
