#include "core/heavy_lock.h"

#include <fcntl.h>
#include <unistd.h>

#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <vector>

#include <sys/file.h>
#include <sys/stat.h>
#include <sys/sysmacros.h>

namespace cell {
namespace {

bool Set(const char* name) {
  const char* v = std::getenv(name);
  return v != nullptr && *v != '\0';
}

// Pids holding a flock on a file, from /proc/locks, not this process: those on
// the file named "major:minor:inode" (as /proc/locks names it), or with
// `inode_only` those on any file with its inode.
std::vector<long> HoldersMatching(const std::string& lock_id, bool inode_only) {
  std::vector<long> pids;
  std::ifstream locks("/proc/locks");
  std::string line;
  const std::string inode = lock_id.substr(lock_id.rfind(':') + 1);
  while (std::getline(locks, line)) {
    std::istringstream in(line);
    std::string number, kind, advisory, mode, pid, id;
    in >> number >> kind;
    if (kind == "->") continue;  // a waiter, not a holder
    in >> advisory >> mode >> pid >> id;
    if (kind != "FLOCK") continue;
    if (inode_only ? id.substr(id.rfind(':') + 1) != inode : id != lock_id) continue;
    const long p = std::strtol(pid.c_str(), nullptr, 10);
    if (p > 0 && p != static_cast<long>(getpid()) && access(("/proc/" + pid).c_str(), F_OK) == 0) {
      pids.push_back(p);
    }
  }
  return pids;
}

// On an overlay file system /proc/locks names the lower file's device, so when
// no lock has the exact name, the file's inode alone is matched.
std::vector<long> Holders(const std::string& lock_id) {
  std::vector<long> pids = HoldersMatching(lock_id, false);
  if (pids.empty()) pids = HoldersMatching(lock_id, true);
  return pids;
}

std::string Command(long pid) {
  std::ifstream in("/proc/" + std::to_string(pid) + "/cmdline", std::ios::binary);
  std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
  for (char& c : text) {
    if (c == '\0') c = ' ';
  }
  while (!text.empty() && text.back() == ' ') text.pop_back();
  if (text.size() > 120) text = text.substr(0, 117) + "...";
  return text;
}

std::string Waiting(const char* tool, const struct stat& file) {
  std::string who;
  char id[64];
  std::snprintf(id, sizeof id, "%02x:%02x:%lu", major(file.st_dev), minor(file.st_dev),
                static_cast<unsigned long>(file.st_ino));
  const std::vector<long> pids = Holders(id);
  for (size_t i = 0; i < pids.size() && i < 3; ++i) {
    who += (who.empty() ? "" : "; ") + std::to_string(pids[i]) + " (" + Command(pids[i]) + ")";
  }
  if (pids.size() > 3) who += " and " + std::to_string(pids.size() - 3) + " more";
  if (who.empty()) who = "another heavy process";
  return std::string(tool) + ": waiting for " + who +
         " to finish: one heavy process at a time in this container (SBA_HEAVY_PARALLEL=1 to run "
         "beside it where both fit)\n";
}

// True when an ancestor is Bazel's server (its process title is "bazel(<dir>)").
bool UnderBazelServer() {
  long pid = getppid();
  for (int depth = 0; pid > 1 && depth < 64; ++depth) {
    std::ifstream cmd("/proc/" + std::to_string(pid) + "/cmdline", std::ios::binary);
    std::string arg0;
    std::getline(cmd, arg0, '\0');
    if (arg0.rfind("bazel(", 0) == 0) return true;
    std::ifstream stat("/proc/" + std::to_string(pid) + "/stat");
    std::string text;
    std::getline(stat, text);
    const size_t close = text.rfind(')');  // "pid (comm) S ppid ..."
    if (close == std::string::npos) return false;
    long ppid = 0;
    if (std::sscanf(text.c_str() + close + 1, " %*c %ld", &ppid) != 1) return false;
    pid = ppid;
  }
  return false;
}

// The container's memory limit applies: the rule of tools/memory_budget.sh.
bool HasMemoryLimit() {
  const char* file = std::getenv("SBA_MEMORY_MAX_FILE");
  std::ifstream in(file != nullptr && *file != '\0' ? file : "/sys/fs/cgroup/memory.max");
  std::string limit;
  in >> limit;
  return !limit.empty() && limit.find_first_not_of("0123456789") == std::string::npos;
}

}  // namespace

std::string HeavyLockSkipReason() {
  const char* github = std::getenv("GITHUB_ACTIONS");
  if (github != nullptr && std::string(github) == "true") return "GITHUB_ACTIONS";
  if (Set("SBA_HEAVY_PARALLEL")) return "SBA_HEAVY_PARALLEL";
  if (Set("SBA_HEAVY_HELD")) return "SBA_HEAVY_HELD";
  if (Set("TEST_TMPDIR")) return "a Bazel test";
  if (!HasMemoryLimit()) return "no memory limit";
  if (UnderBazelServer()) return "inside Bazel";
  return "";
}

int TakeHeavyLock(const char* tool, const std::string& lock_file) {
  const int fd = open(lock_file.c_str(), O_RDWR | O_CREAT | O_CLOEXEC, 0666);
  if (fd < 0) return -1;
  fchmod(fd, 0666);  // other users of the container share it; best effort
  if (flock(fd, LOCK_EX | LOCK_NB) != 0) {
    if (errno != EWOULDBLOCK) return fd;
    struct stat st;
    fstat(fd, &st);
    const std::string line = Waiting(tool, st);
    std::fputs(line.c_str(), stderr);
    std::fflush(stderr);
    while (flock(fd, LOCK_EX) != 0 && errno == EINTR) {
    }
  }
  return fd;
}

void WaitForHeavyLock(const char* tool) {
  if (!HeavyLockSkipReason().empty()) return;
  const char* file = std::getenv("SBA_HEAVY_LOCK_FILE");
  if (TakeHeavyLock(tool, file != nullptr && *file != '\0' ? file : "/tmp/sba-heavy.lock") >= 0) {
    setenv("SBA_HEAVY_HELD", "1", 1);  // children (a checker the planner starts) do not wait
  }
}

}  // namespace cell
