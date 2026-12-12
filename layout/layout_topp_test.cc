// An arm's move_time_optimal (layout/layout_parts.h): each move
// timed time-optimally along its own path (layout/layout_topp.h), carried in
// the plan as Segment::path_speed and played by every reader through
// SegmentTrajectory (layout/layout_player.h). No bay is planned here: the
// solver on a case with a known answer, the profile's round trip through
// Trajectory and the plan file, the field's reading, and the committed moves
// of rover_cell_v13's module_arm_a timed again under its torque limit.

#include "layout/layout_topp.h"

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "arm/path_timing.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"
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

// The time of x = sd^2 on knots s, sdd constant between them.
double TimeOf(const std::vector<double>& s, const std::vector<double>& x) {
  double t = 0.0;
  for (size_t k = 0; k + 1 < s.size(); ++k) {
    t += 2.0 * (s[k + 1] - s[k]) / (std::sqrt(x[k]) + std::sqrt(x[k + 1]));
  }
  return t;
}

// One axis of inertia m along a straight path: tau = m sdd. The fastest
// move of length S within force F and speed V is bang-bang: accelerate at
// F / m, cruise at V if it is reached, brake at F / m.
TEST(Topp, AConstantInertiaIsBangBang) {
  const double m = 2.0, force = 10.0, length = 1.0;
  ToppPart p;
  const int n = 400;
  for (int k = 0; k <= n; ++k) {
    p.s.push_back(length * k / n);
    p.dq.push_back({1, 0, 0, 0, 0, 0, 0});
    p.a.push_back({m, 0, 0, 0, 0, 0, 0, 0});
    p.b.push_back({});
    p.d.push_back({});
    p.c.push_back({});
  }
  const ToppRow limit = {force, 1, 1, 1, 1, 1, 1, 1, 1};
  for (double speed : {100.0, 1.0}) {
    std::vector<double> x;
    std::string error;
    ASSERT_TRUE(ToppSolve(p, limit, {speed, 1, 1, 1, 1, 1, 1}, &x, &error)) << error;
    const double acc = force / m;
    const double want = speed * speed / acc >= length ? 2.0 * std::sqrt(length / acc)
                                                      : length / speed + speed / acc;
    EXPECT_NEAR(TimeOf(p.s, x), want, 1e-3 * want) << speed;
    EXPECT_EQ(x.front(), 0.0);
    EXPECT_EQ(x.back(), 0.0);
    for (double v : x) EXPECT_LE(v, speed * speed * (1 + 1e-9));
  }
  // Gravity the motor cannot hold: rest is not controllable.
  ToppPart heavy = p;
  for (auto& c : heavy.c) c[0] = 2.0 * force;
  std::vector<double> x;
  std::string error;
  EXPECT_FALSE(ToppSolve(heavy, limit, {1, 1, 1, 1, 1, 1, 1}, &x, &error));
  EXPECT_NE(error.find("not controllable"), std::string::npos) << error;
}

// A profile on a trajectory's knots is played exactly: at each knot's time
// the arm is at the knot's point, the duration is the knots' sum, and the
// ends are the waypoints at rest. Wrong profiles are refused.
TEST(Topp, APathSpeedPlaysTheSamePath) {
  std::vector<Eigen::VectorXd> w(4, Eigen::VectorXd::Zero(7));
  w[1] << 0.5, 0.2, 0, 0, 0, 0, 0.3;
  w[2] << 0.9, -0.4, 0.3, 0, 0.1, 0, 0.6;
  w[3] << 1.0, -1.4, 0.3, 0.2, 0.1, 0, 0.6;  // A sharp turn: a stop or a tight blend.
  JointLimits limits;
  limits.velocity = Eigen::VectorXd::Constant(7, 2.0);
  limits.acceleration = Eigen::VectorXd::Constant(7, 6.0);
  limits.jerk = Eigen::VectorXd::Constant(7, 60.0);
  const std::optional<Trajectory> t = Trajectory::Plan(w, limits);
  ASSERT_TRUE(t.has_value());
  std::vector<bool> rest;
  const std::vector<double> knots = t->Knots(kToppLineStep, kToppBlendIntervals, &rest);
  ASSERT_GE(knots.size(), 3u);
  EXPECT_NEAR(knots.back(), t->length(), 1e-12);
  std::vector<double> speed(knots.size(), 0.0);
  for (size_t k = 0; k < knots.size(); ++k) speed[k] = rest[k] ? 0.0 : 0.5 + 0.1 * std::sin(k);
  const std::optional<Trajectory> timed = t->WithPathSpeed(knots, speed);
  ASSERT_TRUE(timed.has_value());
  double time = 0.0;
  for (size_t k = 0; k + 1 < knots.size(); ++k) {
    Eigen::VectorXd q, d1, d2;
    t->PathAt(knots[k], &q, &d1, &d2);
    if (k > 0) {
      EXPECT_LT((timed->At(time).position - q).norm(), 1e-9) << k;
    }
    time += 2.0 * (knots[k + 1] - knots[k]) / (speed[k] + speed[k + 1]);
  }
  EXPECT_NEAR(timed->duration(), time, 1e-9);
  EXPECT_LT((timed->At(timed->duration()).position - w.back()).norm(), 1e-12);
  EXPECT_LT((timed->At(time * 0.999999).position - w.back()).norm(), 1e-4);
  std::vector<double> bad = speed;
  bad.pop_back();
  EXPECT_FALSE(t->WithPathSpeed(knots, bad).has_value());
  bad = speed;
  bad[knots.size() / 2] = -1.0;
  EXPECT_FALSE(t->WithPathSpeed(knots, bad).has_value());
  bad = speed;
  bad.back() = 0.3;
  EXPECT_FALSE(t->WithPathSpeed(knots, bad).has_value());
}

// The field is read, refused without move_torque_limit or out of range, and
// absent on every committed layout.
TEST(Topp, TheFieldIsReadAndRefusedWhereItDoesNotBelong) {
  std::string text = ReadText(LayoutPath("rover_cell_v13"));
  const std::string from = "\"move_torque_limit\": 0.87";
  const size_t at = text.find(from);
  ASSERT_NE(at, std::string::npos);
  const std::string path = Env("TEST_TMPDIR", "/tmp") + "/rover_cell_v13.json";
  auto with = [&](const std::string& to, std::string* error) {
    std::string t = text;
    t.replace(at, from.size(), to);
    std::ofstream(path, std::ios::binary) << t;
    return LoadLayout(path, error);
  };
  std::string error;
  const std::optional<Layout> on = with(from + ", \"move_time_optimal\": 0.86", &error);
  ASSERT_TRUE(on.has_value()) << error;
  int arms = 0;
  for (const ArmUse& a : on->arms) arms += a.move_time_optimal == 0.86;
  EXPECT_EQ(arms, 1);
  EXPECT_FALSE(with(from + ", \"move_time_optimal\": 0.4", &error).has_value());
  EXPECT_NE(error.find("move_time_optimal: must be in [0.5, 1]"), std::string::npos) << error;
  EXPECT_FALSE(with("\"move_time_optimal\": 0.86", &error).has_value());
  EXPECT_NE(error.find("move_time_optimal: needs move_torque_limit"), std::string::npos) << error;
  const std::optional<Layout> v41 = LoadLayout(LayoutPath("rover_cell_v13"), &error);
  ASSERT_TRUE(v41.has_value()) << error;
  for (const ArmUse& a : v41->arms) EXPECT_EQ(a.move_time_optimal, 0.0) << a.name;
}

// rover_cell_v13's module_arm_a, bay 0 at 9: each move timed time-optimally at 0.87
// asks at most 0.87 of every motor where the gate reads it (AlongSegment, 5 ms)
// and is quicker than the plan's one scale; the profile survives the plan file.
TEST(Topp, V41sModuleArmMovesAreQuickerWithinTheLimit) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath("rover_cell_v13"), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  std::optional<Plan> plan =
      PlanFromJson(ReadText(Env("PLAN_DIR", "rover_cell/plans") + "/rover_cell_v13.json"), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;
  const std::string arm = "module_arm_a";
  const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm), plan->figures);
  std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*layout, paths, arm, &error);
  ASSERT_TRUE(dynamics) << error;
  double planned = 0.0, optimal = 0.0;
  int moves = 0;
  for (ArmPlan& ap : plan->arms) {
    if (ap.name != arm) continue;
    for (Segment& s : ap.segments) {
      if (s.kind != "move" || s.path.size() < 2 || s.t0 > 120.0 || moves >= 6) continue;
      ++moves;
      std::vector<double> speed;
      double duration = 0.0;
      ASSERT_TRUE(ToppTime(*dynamics, s.path, s.tool, s.held, motion, plan->figures, 0.87, &speed,
                           &duration, &error))
          << s.step << ": " << error;
      Segment timed = s;
      timed.speed_scale = 1.0;
      timed.path_speed = speed;
      EXPECT_NEAR(SegmentMoveDuration(timed, motion, plan->figures), duration, 1e-9);
      TorqueDemand demand;
      ASSERT_TRUE(dynamics->AlongSegment(timed, motion, plan->figures, &demand, &error)) << error;
      EXPECT_LE(demand.Worst(), 0.87) << s.step;
      EXPECT_GT(demand.Worst(), 0.80) << s.step;  // At the limit, not far below.
      EXPECT_LT(duration, s.planned_s) << s.step;
      planned += s.planned_s;
      optimal += duration;
      s.speed_scale = 1.0;
      s.path_speed = speed;
      s.planned_s = duration;
    }
  }
  ASSERT_EQ(moves, 6);
  EXPECT_LT(optimal, 0.8 * planned) << optimal << " against " << planned;
  // Through the plan file: the same speeds within its 6 decimals, the same duration.
  const std::optional<Plan> back = PlanFromJson(PlanToJson(*plan), &error);
  ASSERT_TRUE(back.has_value()) << error;
  for (size_t a = 0; a < plan->arms.size(); ++a) {
    for (size_t g = 0; g < plan->arms[a].segments.size(); ++g) {
      const Segment& s = plan->arms[a].segments[g];
      const Segment& r = back->arms[a].segments[g];
      ASSERT_EQ(s.path_speed.size(), r.path_speed.size());
      if (s.path_speed.empty()) continue;
      EXPECT_NEAR(SegmentMoveDuration(r, motion, plan->figures), s.planned_s, 1e-5) << s.step;
    }
  }
}

}  // namespace
}  // namespace cell::layout
