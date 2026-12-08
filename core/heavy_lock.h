// One heavy process at a time in a container (task 286): the binaries an
// engineer runs by hand beside Bazel (plan_layout, check_layout, run_physics)
// take this lock at the top of main, and tools/bazel takes it, shared, around
// every Bazel build, test and run. A second heavy process, or a Bazel command
// beside a heavy one, waits with one line on stderr naming the holder, instead
// of both being killed by the kernel's out-of-memory killer.
//
// The lock is flock(2) on /tmp/sba-heavy.lock (SBA_HEAVY_LOCK_FILE names
// another file), shared by every worktree in the container. A process takes it
// only inside a container with a memory limit (not on GitHub Actions), so CI and
// a machine with no limit run as before. It does not take it when
//   - SBA_HEAVY_PARALLEL is set (the engineer's escape, named in the waiting
//     line: use it only where two at once are known to fit);
//   - SBA_HEAVY_HELD is set: tools/bazel holds the lock for this process's
//     parent Bazel command, and a process that took the lock sets it for its
//     children, so nothing waits for its own parent;
//   - it is a Bazel test or runs inside Bazel's server (TEST_TMPDIR, or an
//     ancestor named "bazel(...)"): the command that started it holds the lock.
// tools/heavy_lock_test.py holds the shell half to the same rules.
//
//   int main(...) { cell::WaitForHeavyLock("plan_layout"); ... }

#ifndef CORE_HEAVY_LOCK_H_
#define CORE_HEAVY_LOCK_H_

#include <string>

namespace cell {

// Blocks until this process may run beside nothing else heavy, then holds the
// lock until it exits. Never fails: with no lock file it returns at once.
void WaitForHeavyLock(const char* tool);

// Why WaitForHeavyLock would not take the lock, or "" if it would.
std::string HeavyLockSkipReason();

// The lock itself, on `lock_file`: a waiting line on stderr if it is held, then
// the exclusive lock. Returns the open descriptor (-1: no lock file).
int TakeHeavyLock(const char* tool, const std::string& lock_file);

}  // namespace cell

#endif  // CORE_HEAVY_LOCK_H_
