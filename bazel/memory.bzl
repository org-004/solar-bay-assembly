"""memory: what Bazel is told about the memory a heavy action takes (run 232).

Bazel starts an action only while the memory the running actions declare,
plus its own, fits in its RAM budget (--local_resources=memory=MiB). Unless
told otherwise it counts a test and any other action as a small fixed
amount, and in an engineer's container it takes its budget from
the node's 16 GiB, not from the container's limit (6,450 MiB on org-main), so
three checker reports at about 1.8 GiB each plus the Bazel server could start
together and pass the limit (runs 207, 214, 220, 222, 227).

Two halves:
  - each heavy action declares its peak: a test by takes_mib(N) among its
    tags (Bazel's "resources:memory:N"), a checker report by CHECK_REPORT_MIB
    (bazel/check_report.bzl's resource_set);
  - tools/bazel (which Bazelisk runs in place of Bazel, so every build, test,
    coverage and run an engineer types) and tools/check.sh give Bazel a budget
    from tools/memory_budget.sh, read from the container's limit,
    /sys/fs/cgroup/memory.max less 2,048 MiB (at least 1,024): the Bazel server (813 to
    1,545 MiB resident over a checker edit's check.sh in run 232; its heap
    grows with its age), its client, the shell and the engineer's agent
    (about 250 MiB). With no limit (a plain machine) or
    GITHUB_ACTIONS=true (CI) Bazel keeps its default budget.

N is the peak resident memory measured for the target in run 232
(/proc/<pid>/status VmRSS sampled every 0.5 s over a whole check.sh after a
checker edit, per shard), rounded up by 5 to 10 %. A test that grows past
its N should have N raised; a test under about 300 MiB needs no tag. The
declaration only changes which actions Bazel runs side by side, never what
a test asserts. Where memory is not short (CI: 16 GB, 4 cores) the CPUs bind
first and the order is unchanged: four actions at the largest N, 2,000 MiB,
take 8,000 MiB of the 10.7 GB budget Bazel gives itself there.
"""

# A checker report (check_layout over one layout, up to 4 threads): 1,070 to
# 1,881 MiB measured (rover_cell_v1 the least, rover_cell_v9_two the most).
CHECK_REPORT_MIB = 2000

def takes_mib(n):
    """The tags that tell Bazel a test takes n MiB at its peak."""
    return ["resources:memory:%d" % n]
