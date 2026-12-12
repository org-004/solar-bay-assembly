// The rail station's hold against its tube's hole (task 428,
// physics/rail_hold.h): the tab's play, the two holds, and the rule a
// released rail is held to. No physics (physics_run_test runs the release).

#include "physics/rail_hold.h"

#include <cmath>
#include <numbers>
#include <string>

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

constexpr double kDeg = std::numbers::pi / 180.0;

TEST(RailHold, TheTabsPlayIsTask424s) {
  EXPECT_DOUBLE_EQ(RailHoldRule().tab_mm, 10.0);  // Task 489's rail.
  RailHoldRule twelve;
  twelve.tab_mm = 12.0;
  EXPECT_NEAR(twelve.PlayAcrossMm(), 0.8875, 0.001);
  EXPECT_NEAR(twelve.PlayAlongMm(), 2.3556, 0.001);
  EXPECT_NEAR(twelve.PlayRoundDeg(), 0.8202, 0.001);
  RailHoldRule ten;
  ten.tab_mm = 10.0;
  EXPECT_NEAR(ten.PlayAcrossMm(), 1.8875, 0.001);
  EXPECT_NEAR(ten.PlayAlongMm(), 3.649, 0.001);
}

TEST(RailHold, FollowTurnsTheRailAsItsHole) {
  RailHoldRule rule;
  rule.policy = RailHoldPolicy::kFollow;
  const RailHold h = HoldRail(rule, 1.0, -0.5);
  EXPECT_NEAR(h.round_rad, 1.0 / 62.0, 1e-12);
  EXPECT_DOUBLE_EQ(h.along_mm, -0.5);
}

TEST(RailHold, LevelHoldsTheRailInsideThePlayAndTurnsItOnlyByTheExcess) {
  RailHoldRule rule;  // Level, keeps 0.34; the 12 mm tab (`--tab 12`).
  rule.tab_mm = 12.0;
  // The 10 mm tab (task 489's rail, the default) holds that hole level.
  EXPECT_EQ(HoldRail(RailHoldRule(), 1.3, 0.0).round_rad, 0.0);
  EXPECT_NEAR(HoldRail(RailHoldRule(), 1.7, 0.0).round_rad, (1.7 - 1.5475) / 62.0,
              1e-5);  // 2.5 mm tab (510)
  const double room = rule.PlayAcrossMm() - rule.keep_mm;
  EXPECT_EQ(HoldRail(rule, 0.0, 0.0).round_rad, 0.0);
  EXPECT_EQ(HoldRail(rule, room - 1e-9, 0.0).round_rad, 0.0);
  EXPECT_EQ(HoldRail(rule, -room + 1e-9, 2.0).round_rad, 0.0);
  EXPECT_EQ(HoldRail(rule, 0.0, 2.0).along_mm, 0.0);
  EXPECT_NEAR(HoldRail(rule, 1.3, 0.0).round_rad, (1.3 - room) / 62.0, 1e-12);
  EXPECT_NEAR(HoldRail(rule, -2.0, 0.0).round_rad, -(2.0 - room) / 62.0, 1e-12);
  EXPECT_NEAR(HoldRail(rule, 0.0, -3.0).along_mm, -(3.0 - (rule.PlayAlongMm() - rule.keep_mm)),
              1e-12);
  // Two neighbours' holes 0.8 mm off either way (2.4 sigma of class 2):
  // their rails within 427's 0.5 deg of each other, held (0.47 at the 2.5 mm
  // tab of task 510, 0.39 at 2 mm); followed, 1.48. At a class 2 hole's whole 1 mm either way,
  // held, 0.76.
  const double held =
      (HoldRail(rule, 0.8, 0.0).round_rad - HoldRail(rule, -0.8, 0.0).round_rad) / kDeg;
  EXPECT_NEAR(held, 0.4667, 0.001);
  RailHoldRule follow;
  follow.policy = RailHoldPolicy::kFollow;
  EXPECT_NEAR((HoldRail(follow, 1.0, 0.0).round_rad - HoldRail(follow, -1.0, 0.0).round_rad) / kDeg,
              1.848, 0.001);
}

// A rail released turned otherwise than the rule holds it is caught.
TEST(RailHold, ARailReleasedOutsideItsHoldFails) {
  RailHoldRule rule;
  rule.tab_mm = 12.0;
  std::string why;
  EXPECT_TRUE(ReleasedAsHeld(rule, 0.4, 0.003, kRailHoldToleranceDeg, &why)) << why;
  EXPECT_FALSE(ReleasedAsHeld(rule, 0.4, 0.4 / 62.0 / kDeg, kRailHoldToleranceDeg, &why));
  EXPECT_NE(why.find("held to 0.0000"), std::string::npos) << why;
  const double held = HoldRail(rule, 1.5, 0.0).round_rad / kDeg;
  EXPECT_TRUE(ReleasedAsHeld(rule, 1.5, held + 0.01, kRailHoldToleranceDeg, nullptr));
  EXPECT_FALSE(ReleasedAsHeld(rule, 1.5, 1.5 / 62.0 / kDeg, kRailHoldToleranceDeg, nullptr));
  EXPECT_FALSE(ReleasedAsHeld(rule, 1.5, 0.0, kRailHoldToleranceDeg, nullptr));
}

}  // namespace
}  // namespace cell::layout
