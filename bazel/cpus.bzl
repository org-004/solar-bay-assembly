"""Purpose: Tell Bazel how many CPUs a test that runs more than one thread takes, so that
it schedules such a test beside others without overloading the machine.

Bazel schedules a test as one CPU unless it is tagged "cpu:N". The layout
checker (layout/layout_stages.cc RunAll: up to min(runs, hardware_concurrency,
4) threads), the planner (layout/layout_plan.cc PlanMoves and
layout/layout_plan_tries.cc: options.threads, 3) and the placement tests
(field_placement/placement_test.cc: a thread per placement) start threads from
the machine's core count, so on 4 vCPUs a test counted as one CPU carries more
than one core's work.

Measured alone (strace -f; user CPU over wall time), the tests tagged below use
about 1.5 to 1.9 cores, so they say "cpu:2". Not "cpu:4": a test whose threads
wait on the slowest run (RunAll hands out whole runs) does not keep four cores
busy, and under the default --local_resources=cpu=4 a "cpu:4" test could not be
scheduled beside anything. "cpu:2" leaves room for two more.

TAKES_2_CPUS is added to a target's tags. It only changes how Bazel schedules
the test, not what the test asserts or what it writes.
"""

TAKES_2_CPUS = ["cpu:2"]
