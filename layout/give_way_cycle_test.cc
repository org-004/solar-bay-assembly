// A give-way cycle in the scheduler (layout/layout_give_way.h, task 475).
//
// StuckGiveWay on a hand-built schedule, then the cycle as the planner meets
// it: line Q's bay of 8 (rover_cell_line_q_m8, task 430) planned two bays
// back to back at seed 2. In bay 1 nut_arm_0 back at its wait pose (step 83)
// stands 0.0530 m from module_arm_b's held module 6 (step 96) against the
// schedule's clearance_m + plan_pad_m (0.053); step 83 gives way to step 96,
// which waits for the tube's move to stage 5, which waits for every arm at
// its wait pose, step 83 among them. Without the resolution the schedule is
// blocked there (plan_layout exit 1, "bay 1: the schedule is blocked"); with
// it the plan completes and the verifier passes it at clearance_m, with C16's
// work clearance.

#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_give_way.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

struct ToyBlock {
  bool in_range = true, placed = false;
  int after = -1;
};

TEST(StuckGiveWay, FindsABlockOrderedAfterOneNotPlaced) {
  // 0 placed; 1 gave way to 2; 2 is not placed (it waits, through its
  // stage, for 1): the cycle.
  std::vector<ToyBlock> blocks(3);
  blocks[0].placed = true;
  blocks[1].after = 2;
  EXPECT_EQ(StuckGiveWay(blocks), (std::pair<int, int>{1, 2}));
  // Once 2 is placed, 1 is not stuck.
  blocks[2].placed = true;
  EXPECT_EQ(StuckGiveWay(blocks), (std::pair<int, int>{-1, -1}));
  // A block outside the part planned is never stuck.
  blocks[2].placed = false;
  blocks[1].in_range = false;
  EXPECT_EQ(StuckGiveWay(blocks), (std::pair<int, int>{-1, -1}));
}

TEST(GiveWayCycle, LineQBayOf8AtSeed2Completes) {
  const char* dir = std::getenv("LAYOUT_DIR");
  const std::string path =
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/rover_cell_line_q_m8.json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  PlanOptions options;
  options.seed = 2;
  options.bays = 2;
  options.threads = 2;
  const PlanResult r =
      PlanLayout(*layout, ModelPaths::FromEnvironment(), Sha256OfFile(path), options);
  for (const std::string& f : r.faults) ADD_FAILURE() << f;
  EXPECT_TRUE(r.plan.complete);
  EXPECT_EQ(PlanExitStatus(r), 0);
  EXPECT_TRUE(r.verify.ok);
  EXPECT_GE(r.verify.least_clearance_m, layout->margins.clearance_m);
  if (layout->margins.work_clearance_m > 0.0) {
    EXPECT_GE(r.verify.least_work_clearance_m, layout->margins.work_clearance_m);
  }
}

}  // namespace
}  // namespace cell::layout
