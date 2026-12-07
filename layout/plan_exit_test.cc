// plan_layout's exit status (layout/layout_plan.h, PlanExitStatus; task
// 255): a move-timing fault leaves the plan complete (run 240), and
// plan_layout still exits 1 on it.

#include <gtest/gtest.h>

#include "layout/layout_plan.h"

namespace cell::layout {
namespace {

TEST(PlanExit, ACompletePlanWithoutFaultsExitsZero) {
  PlanResult r;
  r.plan.complete = true;
  EXPECT_EQ(PlanExitStatus(r), 0);
}

TEST(PlanExit, AnIncompletePlanExitsOne) {
  PlanResult r;
  r.plan.complete = false;
  EXPECT_EQ(PlanExitStatus(r), 1);
}

TEST(PlanExit, AMoveOrLegThatCannotBeTimedExitsOneThoughThePlanIsComplete) {
  for (const char* fault :
       {"step 12: its move cannot be timed within its motors: a move that cannot be timed",
        "step 7 (set module 0): a leg cannot be timed at 0.87",
        "bay 1: step 40: its move cannot be timed within its motors: no time-optimal profile"}) {
    PlanResult r;
    r.plan.complete = true;
    r.faults.push_back(fault);
    EXPECT_EQ(PlanExitStatus(r), 1) << fault;
  }
}

TEST(PlanExit, OtherFaultsOfACompletePlanDoNotChangeIt) {
  PlanResult r;
  r.plan.complete = true;
  r.faults.push_back("not verified (PLAN_SKIP_VERIFY=1)");
  EXPECT_EQ(PlanExitStatus(r), 0);
}

}  // namespace
}  // namespace cell::layout
