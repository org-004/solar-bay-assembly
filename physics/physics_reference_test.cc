// The reference a physics run plays on a leg (task 228,
// layout/layout_leg_spline.h), on every approach and retreat of the chosen
// version v40's committed plans (rover_cell_v12 and its twin, three bays):
//   - at each waypoint, at the instant the plan's law reaches it, the smooth
//     reference is the waypoint, as ConfigAt has it;
//   - between the leg's first and last millisecond (the leg law's own start
//     and stop, which inverse dynamics sees as well), the reference's
//     acceleration as physics takes it (central differences over kDifference,
//     1 ms, at every 0.5 ms tick) changes by no more than
//     kAccelerationJumpBound from one tick to the next on any axis;
//   - played piecewise-linearly as before (ConfigAt), the same legs break that
//     bound: the test tells the two apart.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout_leg_spline.h"
#include "layout/layout_plan_data.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace {

constexpr double kTick = 0.5e-3;  // s, PhysicsOptions' timestep.
// rad/s^2 (m/s^2 on the track) from one tick to the next. On v40 the smooth
// reference's largest is 0.0296 (bolt_arm, a strap bolt's retreat); the
// piecewise-linear one's 4.04 (pin_arm_b, a retreat).
constexpr double kAccelerationJumpBound = 0.1;

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  return text.str();
}

Plan PlanOf(const std::string& name) {
  const char* dir = std::getenv("PLAN_DIR");
  const std::string path =
      std::string(dir != nullptr ? dir : "rover_cell/plans") + "/" + name + ".json";
  std::string error;
  std::optional<Plan> plan = PlanFromJson(ReadText(path), &error);
  if (!plan) ADD_FAILURE() << path << ": " << error;
  return plan.value_or(Plan{});
}

// The largest tick-to-tick change of the reference's acceleration on any
// axis, physics' way, over the leg less its first and last millisecond.
double LargestJump(const Segment& g, const std::function<Config(double)>& at, double* where) {
  const double h = kDifference;
  auto accel = [&](double t) {
    const Config c0 = at(t - h), c1 = at(t), c2 = at(t + h);
    Config a{};
    for (int j = 0; j < 7; ++j) a[j] = (c2[j] - 2.0 * c1[j] + c0[j]) / (h * h);
    return a;
  };
  double most = 0.0;
  Config last = accel(g.t0 + 2 * h);
  for (double t = g.t0 + 2 * h + kTick; t <= g.t1 - 2 * h; t += kTick) {
    const Config a = accel(t);
    for (int j = 0; j < 7; ++j) {
      if (std::abs(a[j] - last[j]) > most) {
        most = std::abs(a[j] - last[j]);
        *where = t;
      }
    }
    last = a;
  }
  return most;
}

class LegReference : public ::testing::TestWithParam<int> {};

TEST_P(LegReference, PassesTheWaypointsAndItsAccelerationHasNoJump) {
  const std::string name = GetParam() == 0 ? "rover_cell_v12" : "rover_cell_v12_m8";
  const Plan plan = PlanOf(name);
  ASSERT_FALSE(plan.arms.empty());
  const ArmMotion motion;  // A leg's ConfigAt reads neither.
  const PlanFigures figures;
  int legs = 0;
  double smooth_most = 0.0, linear_most = 0.0;
  std::string smooth_at, linear_at;
  for (const ArmPlan& arm : plan.arms) {
    for (const Segment& g : arm.segments) {
      if ((g.kind != "approach" && g.kind != "retreat") || !(g.t1 - g.t0 > 4 * kDifference))
        continue;
      ++legs;
      const LegSpline spline(g.path);
      // The waypoints, at the instants the law reaches their fractions.
      for (double s : spline.knots()) {
        double lo = 0.0, hi = 1.0;
        for (int k = 0; k < 60; ++k) ((LegLaw((lo + hi) / 2) < s) ? lo : hi) = (lo + hi) / 2;
        const double t = g.t0 + (lo + hi) / 2 * (g.t1 - g.t0);
        const Config smooth = SmoothLegAt(g, spline, t), linear = ConfigAt(g, motion, figures, t);
        for (int j = 0; j < 7; ++j) {
          ASSERT_NEAR(smooth[j], linear[j], 1e-9)
              << arm.name << " step " << g.step << " " << g.kind;
        }
      }
      double t_smooth = 0.0, t_linear = 0.0;
      const double smooth =
          LargestJump(g, [&](double t) { return SmoothLegAt(g, spline, t); }, &t_smooth);
      const double linear =
          LargestJump(g, [&](double t) { return ConfigAt(g, motion, figures, t); }, &t_linear);
      const std::string where = arm.name + " step " + std::to_string(g.step) + " " + g.kind +
                                " at " + std::to_string(t_smooth);
      EXPECT_LE(smooth, kAccelerationJumpBound) << where;
      if (smooth > smooth_most) {
        smooth_most = smooth;
        smooth_at = where;
      }
      if (linear > linear_most) {
        linear_most = linear;
        linear_at = arm.name + " step " + std::to_string(g.step) + " " + g.kind;
      }
    }
  }
  std::printf(
      "%s: %d legs; largest acceleration jump a tick: smooth %.4f (%s), piecewise-linear %.4f (%s)\n",
      name.c_str(), legs, smooth_most, smooth_at.c_str(), linear_most, linear_at.c_str());
  EXPECT_GT(legs, 100);
  EXPECT_GT(linear_most, 10 * kAccelerationJumpBound);
}

INSTANTIATE_TEST_SUITE_P(V40, LegReference, ::testing::Values(0, 1));

// A spline through three points of a straight line is the line, played at
// the law's pace; through a bend it passes every waypoint.
TEST(LegSpline, IsTheLineOnALineAndPassesItsWaypoints) {
  const std::vector<Config> line = {Config{}, Config{0.1, 0.2}, Config{0.2, 0.4}};
  const LegSpline s(line);
  for (double f : {0.0, 0.25, 0.5, 0.8, 1.0}) {
    EXPECT_NEAR(s.At(f)[0], 0.2 * f, 1e-12);
    EXPECT_NEAR(s.At(f)[1], 0.4 * f, 1e-12);
  }
  const std::vector<Config> bend = {Config{}, Config{0.1}, Config{0.1, 0.1}, Config{0.1, 0.1},
                                    Config{0.2, 0.1}};
  const LegSpline b(bend);
  ASSERT_EQ(b.knots().size(), 4u);  // The repeated waypoint is one knot.
  EXPECT_EQ(b.At(b.knots()[2])[1], 0.1);
  EXPECT_NEAR(b.At(b.knots()[1])[0], 0.1, 1e-12);
  EXPECT_EQ(b.At(1.0), bend.back());
  EXPECT_EQ(b.At(0.0), bend.front());
}

}  // namespace
}  // namespace cell::layout
