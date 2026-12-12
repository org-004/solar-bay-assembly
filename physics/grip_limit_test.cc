// Tests of physics/grip_limit.h against loads whose limit is known by hand.

#include "physics/grip_limit.h"

#include <cmath>

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

std::vector<std::array<double, 2>> Grid() {  // Line P's 4 x 4 cups (task 419).
  std::vector<std::array<double, 2>> cups;
  for (int i = 0; i < 4; ++i) {
    for (int j = 0; j < 4; ++j) cups.push_back({(i - 1.5) * 0.297, (j - 1.5) * 0.11});
  }
  return cups;
}

TEST(GripLimit, PureShearIsForceOverHold) {
  const auto cups = Grid();
  const std::vector<double> c(16, 190.0);
  EXPECT_NEAR(GripFrictionNeeded(cups, c, 300.0, 400.0, 0.0), 500.0 / 3040.0, 1e-9);
}

TEST(GripLimit, PureTwistTurnsAboutTheCentre) {
  const auto cups = Grid();
  const std::vector<double> c(16, 190.0);
  double sr = 0.0;
  for (const auto& p : cups) sr += std::hypot(p[0], p[1]);
  // All cups at full friction across their radius: Mz = mu sum c r.
  EXPECT_NEAR(GripFrictionNeeded(cups, c, 0.0, 0.0, 100.0), 100.0 / (190.0 * sr), 1e-6);
  // Task 419's sum holds pure twist to less than that (higher lever).
  EXPECT_LT(GripFrictionSum(cups, c, 0.0, 0.0, 100.0),
            GripFrictionNeeded(cups, c, 0.0, 0.0, 100.0));
}

TEST(GripLimit, TwoCupsTurningAboutOne) {
  // Two cups 1 m apart along x; force fy at the second with no moment about
  // the first: it turns about the first, F / c: 1 / 1 = the second cup alone.
  const std::vector<std::array<double, 2>> cups = {{{0.0, 0.0}}, {{1.0, 0.0}}};
  const std::vector<double> c = {100.0, 100.0};
  // Moment about the origin of fy = 50 at x = 1 is 50 N m.
  EXPECT_NEAR(GripFrictionNeeded(cups, c, 0.0, 50.0, 50.0), 0.5, 1e-4);
}

TEST(GripLimit, ShearAndTwistAddLessThanTheSum) {
  const auto cups = Grid();
  const std::vector<double> c(16, 190.0);
  const double exact = GripFrictionNeeded(cups, c, 0.0, 400.0, 60.0);
  EXPECT_LT(exact, GripFrictionSum(cups, c, 0.0, 400.0, 60.0));
  EXPECT_GT(exact, 400.0 / 3040.0);
}

TEST(GripLimit, NoHoldNoGrip) {
  const auto cups = Grid();
  EXPECT_GE(GripFrictionNeeded(cups, std::vector<double>(16, 0.0), 1.0, 0.0, 0.0), 1e9);
}

TEST(GripLimit, KeptForARunGivesTheSameBits) {
  // One GripLimit asked again and again (a run's ticks, task 473) answers as
  // a new one each time, to the bit, whatever it was asked before.
  const auto cups = Grid();
  const GripLimit kept(cups);
  for (int k = 0; k < 20; ++k) {
    std::vector<double> c(16);
    for (int i = 0; i < 16; ++i) c[i] = 150.0 + 3.0 * ((i * 7 + k) % 11);
    const double fx = 37.0 * k - 300.0, fy = 400.0 - 23.0 * k, mz = 5.0 * k - 40.0;
    EXPECT_EQ(kept.Needed(c, fx, fy, mz), GripLimit(cups).Needed(c, fx, fy, mz));
  }
}

}  // namespace
}  // namespace cell::layout
