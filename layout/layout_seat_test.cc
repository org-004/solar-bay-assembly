// fasten_at_seat (layout/layout_seat.h): the field read, which steps fasten at
// the seat and whose part each fastens, the wait before a work, the pair of a
// fastener at its work point and the part that comes down onto it, and the
// marks that pair's obstacles carry in line K's scene.

#include "layout/layout_seat.h"

#include <cstdlib>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_model.h"
#include "layout/layout_plan_data.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

Layout Named(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string error;
  const std::optional<Layout> layout = LoadLayout(
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

BayStep Step(int number, const std::string& kind, int index) {
  BayStep s;
  s.number = number;
  s.kind = kind;
  s.index = index;
  return s;
}

Segment Seg(const std::string& kind, int step, double q, const std::string& held = "") {
  Segment s;
  s.kind = kind;
  s.step = step;
  s.held = held;
  Config c{};
  c[0] = q;
  s.path = {c};
  return s;
}

TEST(Seat, OnlyWithTheFieldAndOnlyTheFastenings) {
  const Layout k = Named("rover_cell_line_k");
  const Layout seat = Named("rover_cell_line_k_seat");
  ASSERT_TRUE(k.line && seat.line);
  EXPECT_FALSE(FastensAtSeat(k));
  EXPECT_TRUE(FastensAtSeat(seat));
  for (const char* kind : {"strap_bolt", "rivet"}) {
    EXPECT_FALSE(SeatFastening(k, kind)) << kind;
    EXPECT_TRUE(SeatFastening(seat, kind)) << kind;
  }
  for (const char* kind :
       {"rail_take", "rail_set", "module_take", "module_set", "to_wait", "locate"}) {
    EXPECT_FALSE(SeatFastening(seat, kind)) << kind;
  }
}

TEST(Seat, AFasteningFastensItsOwnPart) {
  EXPECT_TRUE(FastensPartOf(Step(1, "strap_bolt", 4), Step(2, "rail_set", 4)));
  EXPECT_FALSE(FastensPartOf(Step(1, "strap_bolt", 4), Step(2, "rail_set", 5)));
  EXPECT_FALSE(FastensPartOf(Step(1, "strap_bolt", 4), Step(2, "module_set", 4)));
  for (int hole = 8; hole < 12; ++hole) {
    EXPECT_TRUE(FastensPartOf(Step(1, "rivet", hole), Step(2, "module_set", 2))) << hole;
    EXPECT_FALSE(FastensPartOf(Step(1, "rivet", hole), Step(2, "module_set", 3))) << hole;
  }
  EXPECT_FALSE(FastensPartOf(Step(1, "rivet", 8), Step(2, "rail_set", 2)));
  EXPECT_FALSE(FastensPartOf(Step(1, "rail_set", 4), Step(2, "strap_bolt", 4)));
}

TEST(Seat, AWaitBeforeItsWorkStandsBetweenTheApproachAndTheWorkOfOneStep) {
  std::vector<Segment> segs = {Seg("move", 7, 0.0), Seg("approach", 7, 1.0), Seg("wait", 7, 1.0),
                               Seg("work", 7, 1.0), Seg("retreat", 7, 1.0),  Seg("wait", 9, 1.0)};
  EXPECT_TRUE(WaitBeforeItsWork(segs, 2));
  EXPECT_FALSE(WaitBeforeItsWork(segs, 1));  // Not a wait.
  EXPECT_FALSE(WaitBeforeItsWork(segs, 5));  // After a retreat.
  segs[3].step = 8;                          // The work of another step.
  EXPECT_FALSE(WaitBeforeItsWork(segs, 2));
  segs[3].step = 7;
  segs[2].path[0][0] = 1.5;  // Off the pose the approach ended at.
  EXPECT_FALSE(WaitBeforeItsWork(segs, 2));
}

TEST(Seat, ThePairLastsWhileThePartComesDownOntoTheFastener) {
  const Layout seat = Named("rover_cell_line_k_seat");
  const BayStep rivet = Step(42, "rivet", 10), set = Step(41, "module_set", 2);
  const BayStep other = Step(47, "module_set", 1), bolt = Step(20, "strap_bolt", 2);
  auto arm = [](const BayStep& step, const std::string& kind, const std::string& held) {
    SeatArm a;
    a.step = &step;
    a.kind = kind;
    a.held = held;
    return a;
  };
  for (const char* at : {"approach", "work", "retreat"}) {
    for (const char* down : {"approach", "work"}) {
      EXPECT_EQ(SeatPair(seat, arm(rivet, at, ""), arm(set, down, "module")), 1)
          << at << " " << down;
      EXPECT_EQ(SeatPair(seat, arm(set, down, "module"), arm(rivet, at, "")), 2)
          << at << " " << down;
    }
  }
  // The fastener on its way there, the part in a free-air move or already let go: no pair.
  EXPECT_EQ(SeatPair(seat, arm(rivet, "move", ""), arm(set, "approach", "module")), 0);
  EXPECT_EQ(SeatPair(seat, arm(rivet, "wait", ""), arm(set, "approach", "module")), 0);
  EXPECT_EQ(SeatPair(seat, arm(rivet, "work", ""), arm(set, "move", "module")), 0);
  EXPECT_EQ(SeatPair(seat, arm(rivet, "work", ""), arm(set, "work", "")), 0);
  EXPECT_EQ(SeatPair(seat, arm(rivet, "work", ""), arm(set, "retreat", "")), 0);
  // Another module's set, another kind of part, another bay, and line K without the field.
  EXPECT_EQ(SeatPair(seat, arm(rivet, "work", ""), arm(other, "work", "module")), 0);
  EXPECT_EQ(SeatPair(seat, arm(bolt, "work", ""), arm(set, "work", "module")), 0);
  SeatArm next = arm(set, "work", "module");
  next.bay = 400;
  EXPECT_EQ(SeatPair(seat, arm(rivet, "work", ""), next), 0);
  EXPECT_EQ(
      SeatPair(Named("rover_cell_line_k"), arm(rivet, "work", ""), arm(set, "work", "module")), 0);
}

TEST(Seat, AnArmOfAScheduleRow) {
  const std::vector<BayStep> steps = {Step(41, "module_set", 2), Step(42, "rivet", 10)};
  const std::map<int, int> index = {{41, 0}, {42, 1}};
  const std::vector<Segment> segs = {Seg("move", 42, 0.0),    Seg("approach", 42, 1.0),
                                     Seg("wait", 42, 1.0),    Seg("work", 42, 1.0),
                                     Seg("retreat", 42, 1.0), Seg("wait", 41, 2.0)};
  EXPECT_EQ(SeatArmOf(segs, 0, false, steps, index).kind, "move");
  EXPECT_EQ(SeatArmOf(segs, 1, false, steps, index).kind, "approach");
  // Waiting, or standing for good, where the approach ended: at the work pose.
  EXPECT_EQ(SeatArmOf(segs, 2, false, steps, index).kind, "work");
  EXPECT_EQ(SeatArmOf(segs, 2, false, steps, index).step, &steps[1]);
  EXPECT_EQ(SeatArmOf(segs, 1, true, steps, index).kind, "work");
  // Where a retreat ended it is at no work point.
  EXPECT_EQ(SeatArmOf(segs, 5, false, steps, index).kind, "");
  EXPECT_EQ(SeatArmOf(segs, 4, true, steps, index).kind, "");
  EXPECT_EQ(SeatArmOf(segs, -1, false, steps, index).step, nullptr);
  const std::vector<Segment> held = {Seg("approach", 41, 0.0, "module"),
                                     Seg("work", 41, 0.0, "module")};
  EXPECT_EQ(SeatArmOf(held, 1, false, steps, index).held, "module");
}

// In line K's scene: against the module that module_arm_b brings down, a
// rivet tool's nose is near by design and its body in the working zone; the
// arm's links, and the module arm's own links and gripper, carry no mark.
TEST(Seat, TheObstaclesCarryThePartsOwnPairs) {
  const Layout seat = Named("rover_cell_line_k_seat");
  std::string error;
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(seat, ModelPaths::FromEnvironment(), seat.margins.joint_margin_deg, &error);
  ASSERT_NE(scene, nullptr) << error;
  const double relief = ZoneRelief(seat.margins);
  ASSERT_GT(relief, 0.0);
  const int setter = scene->ArmIndex("module_arm_b"), fastener = scene->ArmIndex("rivet_arm_0a");
  ASSERT_GE(setter, 0);
  ASSERT_GE(fastener, 0);
  const std::vector<MovingGeom> holding = scene->Moving(setter, "module_gripper", "module");
  const std::vector<Obstacle> part =
      SeatObstacles(*scene, setter, "module_gripper", "module", true);
  ASSERT_EQ(part.size(), holding.size());
  int held = 0;
  for (size_t i = 0; i < part.size(); ++i) {
    EXPECT_EQ(part[i].geom, holding[i].geom);
    if (holding[i].group == kHeld) {
      ++held;
      EXPECT_EQ(part[i].skip, static_cast<unsigned>(kToolLast));
      EXPECT_EQ(part[i].near, static_cast<unsigned>(kToolLast));
      EXPECT_EQ(part[i].zone, static_cast<unsigned>(kToolBody));
      EXPECT_EQ(part[i].relief, relief);
    } else {
      EXPECT_EQ(part[i].skip | part[i].near | part[i].zone, 0u) << scene->GeomName(part[i].geom);
      EXPECT_EQ(part[i].relief, 0.0);
    }
  }
  EXPECT_GT(held, 0);
  const std::vector<MovingGeom> tool = scene->Moving(fastener, "rivet_tool", "");
  const std::vector<Obstacle> nose = SeatObstacles(*scene, fastener, "rivet_tool", "", false);
  ASSERT_EQ(nose.size(), tool.size());
  int last = 0, body = 0;
  for (size_t i = 0; i < nose.size(); ++i) {
    if (tool[i].group == kToolLast) {
      ++last;
      EXPECT_EQ(nose[i].skip, static_cast<unsigned>(kHeld));
      EXPECT_EQ(nose[i].near, static_cast<unsigned>(kHeld));
      EXPECT_EQ(nose[i].zone, 0u);
    } else if (tool[i].group == kToolBody) {
      ++body;
      EXPECT_EQ(nose[i].skip | nose[i].near, 0u);
      EXPECT_EQ(nose[i].zone, static_cast<unsigned>(kHeld));
      EXPECT_EQ(nose[i].relief, relief);
    } else {
      EXPECT_EQ(nose[i].skip | nose[i].near | nose[i].zone, 0u) << scene->GeomName(nose[i].geom);
    }
  }
  EXPECT_EQ(last, 1);
  EXPECT_GT(body, 0);
}

}  // namespace
}  // namespace cell::layout
