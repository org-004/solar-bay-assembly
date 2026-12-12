// An arm's leg_time_optimal (layout/layout_parts.h): approach and
// retreat legs timed time-optimally along their own paths (layout/layout_topp.h,
// LegToppTime), carried as Segment::path_speed on the leg and played by
// ConfigAt (planner, verifier, gate) and SmoothLegAt (physics). No bay is
// planned here: the profile's arithmetic, the field's reading, and rover_cell_v15's
// committed legs timed again within their caps and a torque limit.

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_leg_spline.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"
#include "layout/layout_topp.h"
#include "layout/layout_torque.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

std::string LayoutPath(const std::string& name) {
  return Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

// A constant speed runs the fraction linearly; a ramp up and down plays to
// 1 at its duration and never back.
TEST(LegTopp, TheProfilePlaysItsFraction) {
  std::vector<double> v(kLegToppIntervals + 1, 2.0);
  EXPECT_NEAR(LegToppDuration(v), 0.5, 1e-12);
  EXPECT_NEAR(LegToppFraction(v, 0.25), 0.5, 1e-12);
  for (int k = 0; k <= kLegToppIntervals; ++k) {
    v[k] = 4.0 * std::min(k, kLegToppIntervals - k) / kLegToppIntervals;
  }
  const double d = LegToppDuration(v);
  ASSERT_GT(d, 0.0);
  EXPECT_NEAR(LegToppFraction(v, d), 1.0, 1e-9);
  EXPECT_NEAR(LegToppFraction(v, 0.5 * d), 0.5, 1e-9);
  double last = 0.0;
  for (int i = 1; i <= 100; ++i) {
    const double s = LegToppFraction(v, d * i / 100.0);
    EXPECT_GE(s, last - 1e-15);
    last = s;
  }
  EXPECT_LT(LegToppDuration(std::vector<double>(3, 1.0)), 0.0);  // Not the knots' count.
}

TEST(LegTopp, TheFieldIsReadAndRefusedWhereItDoesNotBelong) {
  std::string text = ReadText(LayoutPath("rover_cell_v15"));
  const std::string from = "\"move_time_optimal\": 0.87";
  const size_t at = text.find(from);
  ASSERT_NE(at, std::string::npos);
  const std::string path = Env("TEST_TMPDIR", "/tmp") + "/rover_cell_v15.json";
  auto with = [&](const std::string& to, std::string* error) {
    std::string t = text;
    t.replace(at, from.size(), to);
    std::ofstream(path, std::ios::binary) << t;
    return LoadLayout(path, error);
  };
  std::string error;
  const std::optional<Layout> on = with(from + ", \"leg_time_optimal\": 0.86", &error);
  ASSERT_TRUE(on.has_value()) << error;
  int arms = 0;
  for (const ArmUse& a : on->arms) arms += a.leg_time_optimal == 0.86;
  EXPECT_EQ(arms, 1);
  EXPECT_FALSE(with(from + ", \"leg_time_optimal\": 1.2", &error).has_value());
  EXPECT_NE(error.find("leg_time_optimal: must be in [0.5, 1]"), std::string::npos) << error;
  const std::optional<Layout> v43 = LoadLayout(LayoutPath("rover_cell_v15"), &error);
  ASSERT_TRUE(v43.has_value()) << error;
  for (const ArmUse& a : v43->arms) EXPECT_EQ(a.leg_time_optimal, 0.0) << a.name;
}

// rover_cell_v15's committed legs of bay 0's first 120 s, every arm: each timed
// time-optimally at `limit` holds the limit where the gate reads it
// (AlongSegment), keeps the leg's caps (LegToppFault), ends where the law
// ends on both players and survives the plan file. Prints each arm's legs'
// seconds by the law and so timed.
TEST(LegTopp, V43sLegsHoldTheirLimitAndCaps) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath("rover_cell_v15"), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  std::optional<Plan> plan =
      PlanFromJson(ReadText(Env("PLAN_DIR", "rover_cell/plans") + "/rover_cell_v15.json"), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;
  const PlanFigures& f = plan->figures;
  const double limit = 0.85;
  int legs = 0, quicker = 0, kept = 0;
  for (ArmPlan& ap : plan->arms) {
    const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(ap.name), f);
    std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*layout, paths, ap.name, &error);
    ASSERT_TRUE(dynamics) << error;
    double law = 0.0, optimal = 0.0;
    for (Segment& s : ap.segments) {
      if ((s.kind != "approach" && s.kind != "retreat") || s.path.size() < 2 || s.t0 > 120.0)
        continue;
      const bool retreat = s.kind == "retreat";
      // The leg's rule distance from its law at scale 1 is not in the plan:
      // take the joint path's bound, the length whose law gives the
      // segment's own duration at its scale (the caps bind at scale 1).
      const double length = 0.1;
      std::vector<double> speed;
      double duration = 0.0;
      if (!LegToppTime(*dynamics, s.path, length, retreat ? f.retreat_speed : f.leg_speed,
                       retreat ? f.retreat_accel : f.leg_accel, retreat, s.tool, s.held, motion, f,
                       limit, &speed, &duration, &error)) {
        // Gravity alone over the limit somewhere (a module held out): the leg keeps its law.
        EXPECT_NE(error.find("not controllable"), std::string::npos)
            << ap.name << " " << s.step << ": " << error;
        ++kept;
        continue;
      }
      Segment timed = s;
      timed.speed_scale = 1.0;
      timed.path_speed = speed;
      timed.t1 = timed.t0 + duration;
      EXPECT_NEAR(LegSegmentDuration(timed, length, retreat, motion, f), duration, 1e-12);
      EXPECT_EQ(LegToppFault(timed, length, retreat, true, f), "") << ap.name << " " << s.step;
      EXPECT_NE(LegToppFault(timed, length, retreat, false, f), "");
      TorqueDemand demand;
      ASSERT_TRUE(dynamics->AlongSegment(timed, motion, f, &demand, &error)) << error;
      EXPECT_LE(demand.Worst(), limit) << ap.name << " " << s.step;
      const LegSpline spline(s.path);
      const Config end = SmoothLegAt(timed, spline, timed.t1 - 1e-9);
      const Config here = ConfigAt(timed, motion, f, timed.t1 - 1e-9);
      for (int j = 0; j < 7; ++j) {
        EXPECT_NEAR(end[j], s.path.back()[j], 1e-5);
        EXPECT_NEAR(here[j], s.path.back()[j], 1e-5);
      }
      law += s.t1 - s.t0;
      optimal += std::min(duration, s.t1 - s.t0);
      quicker += duration < s.t1 - s.t0;
      ++legs;
      s.speed_scale = 1.0;
      s.path_speed = speed;
      s.t1 = s.t0 + duration;
    }
    std::printf("%s: legs %.3f s by the plan, %.3f s at the quicker of it and TOPP at %.2f\n",
                ap.name.c_str(), law, optimal, limit);
  }
  EXPECT_GT(legs, 20);
  EXPECT_LT(kept, legs / 4);
  std::printf("legs %d timed, quicker %d, %d kept their law\n", legs, quicker, kept);
  const std::optional<Plan> back = PlanFromJson(PlanToJson(*plan), &error);
  ASSERT_TRUE(back.has_value()) << error;
  for (size_t a = 0; a < plan->arms.size(); ++a) {
    for (size_t g = 0; g < plan->arms[a].segments.size(); ++g) {
      const Segment& s = plan->arms[a].segments[g];
      const Segment& r = back->arms[a].segments[g];
      ASSERT_EQ(s.path_speed.size(), r.path_speed.size());
      if (s.path_speed.empty() || s.kind == "move") continue;
      EXPECT_NEAR(LegToppDuration(r.path_speed), s.t1 - s.t0, 1e-5) << s.step;
    }
  }
}

}  // namespace
}  // namespace cell::layout
