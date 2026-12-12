// Checks the heavy-process lock: a second taker waits, says who holds the
// lock, and goes on when the first ends; the escapes and the rules that keep a
// process from waiting for its own parent hold.
//
//   bazel test //core:heavy_lock_test

#include "core/heavy_lock.h"

#include <unistd.h>

#include <cstdlib>
#include <string>

#include <gtest/gtest.h>
#include <sys/wait.h>

namespace {

std::string LockFile() {
  const char* dir = std::getenv("TEST_TMPDIR");
  return std::string(dir != nullptr ? dir : "/tmp") + "/heavy_lock_test." +
         std::to_string(getpid()) + ".lock";
}

// Runs `body` in a child; returns its stderr and exit status.
template <typename F>
std::pair<std::string, int> Child(F body) {
  int fds[2];
  EXPECT_EQ(pipe(fds), 0);
  const pid_t pid = fork();
  if (pid == 0) {
    dup2(fds[1], 2);
    close(fds[0]);
    close(fds[1]);
    body();
    _exit(0);
  }
  close(fds[1]);
  std::string out;
  char buf[256];
  ssize_t n;
  while ((n = read(fds[0], buf, sizeof buf)) > 0) out.append(buf, n);
  close(fds[0]);
  int status = 0;
  waitpid(pid, &status, 0);
  return {out, WIFEXITED(status) ? WEXITSTATUS(status) : -1};
}

TEST(HeavyLock, ASecondTakerWaitsNamingTheHolderAndGoesOnWhenItEnds) {
  const std::string file = LockFile();
  const int first = cell::TakeHeavyLock("first", file);
  ASSERT_GE(first, 0);
  // The second taker is started while the first holds; it prints its line at
  // once and blocks. Release the first only after reading the line.
  int fds[2];
  ASSERT_EQ(pipe(fds), 0);
  const pid_t second = fork();
  if (second == 0) {
    dup2(fds[1], 2);
    close(fds[0]);
    close(first);  // forked with the first taker's descriptor, which shares its lock
    cell::TakeHeavyLock("second", file);
    _exit(7);
  }
  close(fds[1]);
  std::string line;
  char c;
  while (read(fds[0], &c, 1) == 1 && c != '\n') line += c;
  int status = 0;
  EXPECT_EQ(waitpid(second, &status, WNOHANG), 0) << "the second taker did not wait";
  EXPECT_NE(line.find("second: waiting for " + std::to_string(getpid())), std::string::npos)
      << line;
  EXPECT_NE(line.find("SBA_HEAVY_PARALLEL=1"), std::string::npos) << line;
  close(first);  // the first ends
  ASSERT_EQ(waitpid(second, &status, 0), second);
  EXPECT_EQ(WEXITSTATUS(status), 7);
  close(fds[0]);
  unlink(file.c_str());
}

TEST(HeavyLock, FreeLockTakesNoWaitingLine) {
  const std::string file = LockFile();
  const auto [err, status] = Child([&] { cell::TakeHeavyLock("only", file); });
  EXPECT_EQ(err, "");
  EXPECT_EQ(status, 0);
  unlink(file.c_str());
}

TEST(HeavyLock, EscapesAndParentsSkipTheLock) {
  unsetenv("GITHUB_ACTIONS");
  unsetenv("SBA_HEAVY_PARALLEL");
  unsetenv("SBA_HEAVY_HELD");
  unsetenv("TEST_TMPDIR");
  setenv("SBA_MEMORY_MAX_FILE", "/nonexistent", 1);
  EXPECT_EQ(cell::HeavyLockSkipReason(), "no memory limit");
  const std::string file = LockFile();
  {
    FILE* f = fopen(file.c_str(), "w");
    fputs("6979321856\n", f);
    fclose(f);
  }
  setenv("SBA_MEMORY_MAX_FILE", file.c_str(), 1);
  // Under `bazel test` this process is itself inside Bazel's server.
  const std::string base = cell::HeavyLockSkipReason();
  EXPECT_TRUE(base.empty() || base == "inside Bazel") << base;
  setenv("SBA_HEAVY_HELD", "1", 1);
  EXPECT_EQ(cell::HeavyLockSkipReason(), "SBA_HEAVY_HELD");
  unsetenv("SBA_HEAVY_HELD");
  setenv("SBA_HEAVY_PARALLEL", "1", 1);
  EXPECT_EQ(cell::HeavyLockSkipReason(), "SBA_HEAVY_PARALLEL");
  unsetenv("SBA_HEAVY_PARALLEL");
  setenv("GITHUB_ACTIONS", "true", 1);
  EXPECT_EQ(cell::HeavyLockSkipReason(), "GITHUB_ACTIONS");
  unsetenv("GITHUB_ACTIONS");
  setenv("TEST_TMPDIR", "/tmp", 1);
  EXPECT_EQ(cell::HeavyLockSkipReason(), "a Bazel test");
  setenv("SBA_MEMORY_MAX_FILE", "/nonexistent", 1);
  unlink(file.c_str());
}

}  // namespace
