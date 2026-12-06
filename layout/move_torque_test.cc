// An arm's move_torque_limit (layout/layout_parts.h, run 187): each move of
// a KR 210, and since task 223 of a KR 20 or KR 10, timed at its own speed scale, the largest at which its inverse
// dynamics ask at most that fraction of every motor (layout/layout_torque.h,
// ArmDynamics::LargestScale), carried in the plan as Segment::speed_scale.
// No bay is planned here: the moves are rover_cell_v6's committed ones, and
// the committed plans of rover_cell_v9, _v9_two, _v10, _v11 and _v12 (and
// v12's _m8) are read as they are.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

std::optional<Plan> PlanOf(const std::string& name) {
  std::string error;
  std::optional<Plan> plan =
      PlanFromJson(ReadText(Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json"), &error);
  EXPECT_TRUE(plan.has_value()) << name << ": " << error;
  return plan;
}

// v10's text with `from` replaced by `to`, loaded from a file of the test's own.
std::optional<Layout> V10With(const std::string& from, const std::string& to, std::string* error) {
  std::string text = ReadText(LayoutPath("rover_cell_v10"));
  const size_t at = text.find(from);
  EXPECT_NE(at, std::string::npos) << from;
  if (at == std::string::npos) return std::nullopt;
  text.replace(at, from.size(), to);
  const std::string path = Env("TEST_TMPDIR", "/tmp") + "/rover_cell_v10.json";
  std::ofstream(path, std::ios::binary) << text;
  return LoadLayout(path, error);
}

TEST(MoveTorque, TheFieldIsReadAndRefusedWhereItDoesNotBelong) {
  std::string error;
  const std::optional<Layout> v10 = LoadLayout(LayoutPath("rover_cell_v10"), &error);
  ASSERT_TRUE(v10.has_value()) << error;
  int with = 0;
  for (const ArmUse& a : v10->arms) {
    if (a.move_torque_limit > 0.0) {
      ++with;
      EXPECT_EQ(a.move_torque_limit, 0.9) << a.name;
      EXPECT_EQ(a.speed_scale, 1.0) << a.name;
    }
  }
  EXPECT_EQ(with, 2);
  const std::string field = "\"move_torque_limit\": 0.9";
  EXPECT_FALSE(V10With(field, field + ", \"speed_scale\": 0.8", &error).has_value());
  EXPECT_NE(error.find("move_torque_limit: is not with speed_scale"), std::string::npos) << error;
  EXPECT_FALSE(V10With(field, "\"move_torque_limit\": 0.4", &error).has_value());
  EXPECT_NE(error.find("[0.5, 1]"), std::string::npos) << error;
  EXPECT_TRUE(V10With(field, "\"move_torque_limit\": 1.0", &error).has_value()) << error;
}

TEST(MoveTorque, ASegmentsScaleStretchesItsMoveAndIsWrittenOnlyWhenNotOne) {
  const std::optional<Plan> plan = PlanOf("rover_cell_v6");
  ASSERT_TRUE(plan.has_value());
  const Segment* move = nullptr;
  for (const ArmPlan& a : plan->arms) {
    for (const Segment& s : a.segments) {
      if (move == nullptr && s.kind == "move" && s.path.size() > 2) move = &s;
    }
  }
  ASSERT_NE(move, nullptr);
  ArmMotion m;
  m.limits.velocity = Eigen::VectorXd::Constant(7, 2.0);
  m.limits.acceleration = Eigen::VectorXd::Constant(7, 6.0);
  m.limits.jerk = Eigen::VectorXd::Constant(7, 60.0);
  Segment slow = *move;
  slow.speed_scale = 0.5;
  const double full = MoveDuration(move->path, SegmentMotion(m, *move), plan->figures);
  const double half = MoveDuration(slow.path, SegmentMotion(m, slow), plan->figures);
  ASSERT_GT(full, 0.0);
  EXPECT_NEAR(half / full, 2.0, 0.02);
  // The plan file: 1 is not written, so a plan without move_torque_limit is
  // written byte for byte as before; another scale is, and read back.
  const std::string text = PlanToJson(*plan);
  EXPECT_EQ(text.find("speed_scale"), std::string::npos);
  Plan scaled = *plan;
  for (ArmPlan& a : scaled.arms) {
    for (Segment& s : a.segments) {
      if (s.kind == "move") s.speed_scale = 0.83;
    }
  }
  std::string error;
  const std::optional<Plan> back = PlanFromJson(PlanToJson(scaled), &error);
  ASSERT_TRUE(back.has_value()) << error;
  int moves = 0;
  for (const ArmPlan& a : back->arms) {
    for (const Segment& s : a.segments) {
      if (s.kind != "move") continue;
      ++moves;
      EXPECT_EQ(s.speed_scale, 0.83);
    }
  }
  EXPECT_GT(moves, 0);
}

// rover_cell_v6's step 43, module_arm_a carrying module 2 from its take:
// 1.400 of joint 1's limit at full speed (run 187, //layout:torque_moves);
// the largest scale under 0.90 was 0.80 on our armature; on KUKA's (task 227,
// 2.2 times the KR 210's j1 armature) it is 0.69, and 0.70 asks more.
TEST(MoveTorque, TheLargestScaleOfAMoveOverItsLimit) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath("rover_cell_v6"), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanOf("rover_cell_v6");
  ASSERT_TRUE(plan.has_value());
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;
  const std::string arm = "module_arm_a";
  std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*layout, paths, arm, &error);
  ASSERT_TRUE(dynamics) << error;
  // The datasheet's speeds: v6's speed_scale 0.75 divided out.
  const ArmMotion full =
      ScaledMotion(MotionOf(*scene, scene->ArmIndex(arm), plan->figures), 1.0 / 0.75);
  const Segment* move = nullptr;
  for (const ArmPlan& a : plan->arms) {
    if (a.name != arm) continue;
    for (const Segment& s : a.segments) {
      if (s.kind == "move" && s.step == 43) move = &s;
    }
  }
  ASSERT_NE(move, nullptr);
  ASSERT_EQ(move->held, "module");
  double scale = 0.0;
  TorqueDemand at;
  ASSERT_TRUE(dynamics->LargestScale(move->path, move->tool, move->held, full, plan->figures, 1.0,
                                     &scale, &at, &error))
      << error;
  const double at_one = scale;
  ASSERT_TRUE(dynamics->LargestScale(move->path, move->tool, move->held, full, plan->figures, 0.9,
                                     &scale, &at, &error))
      << error;
  std::printf("step 43: largest scale %.2f under 1.0, %.2f under 0.9 (worst %.4f, axis %d)\n",
              at_one, scale, at.Worst(), at.WorstAxis() + 1);
  EXPECT_DOUBLE_EQ(scale, 0.69);
  EXPECT_LE(at.Worst(), 0.9);
  EXPECT_EQ(at.WorstAxis(), 0);
  EXPECT_GT(at_one, scale);
  const std::optional<Trajectory> faster =
      MoveTrajectory(move->path, ScaledMotion(full, 0.70), plan->figures);
  ASSERT_TRUE(faster.has_value());
  TorqueDemand over;
  ASSERT_TRUE(dynamics->AlongMove(*faster, move->tool, move->held, &over, &error)) << error;
  EXPECT_GT(over.Worst(), 0.9);
  // A limit no scale meets: gravity alone asks more than 0.5 of joint 2.
  EXPECT_FALSE(dynamics->LargestScale(move->path, move->tool, move->held, full, plan->figures, 0.5,
                                      &scale, &at, &error));
}

// The committed plans of the layouts with move_torque_limit: every move and
// leg of such an arm asks at most the limit at its own scale, in every bay;
// each such arm keeps some at full speed, and each layout slows some (an arm
// whose moves all ask little slows none);
// no other arm's segment is scaled.
TEST(MoveTorque, CommittedPlansKeepEachMoveWithinItsLimit) {
  // Since task 227 the models carry KUKA's motors: only plans timed on them are held here (the
  // older plans were timed on the old armature and torque limits).
  for (const std::string name : {"rover_cell_v13", "rover_cell_v13_m8"}) {
    SCOPED_TRACE(name);
    std::string error;
    const std::optional<Layout> layout = LoadLayout(LayoutPath(name), &error);
    ASSERT_TRUE(layout.has_value()) << error;
    const std::optional<Plan> plan = PlanOf(name);
    ASSERT_TRUE(plan.has_value());
    const ModelPaths paths = ModelPaths::FromEnvironment();
    const std::unique_ptr<LayoutScene> scene =
        LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
    ASSERT_TRUE(scene) << error;
    int slowed_in_layout = 0;
    for (const ArmUse& arm : layout->arms) {
      const ArmPlan* ap = nullptr;
      for (const ArmPlan& a : plan->arms) {
        if (a.name == arm.name) ap = &a;
      }
      ASSERT_NE(ap, nullptr);
      if (!(arm.move_torque_limit > 0.0)) {
        for (const Segment& s : ap->segments) EXPECT_EQ(s.speed_scale, 1.0) << arm.name;
        continue;
      }
      std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*layout, paths, arm.name, &error);
      ASSERT_TRUE(dynamics) << error;
      const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm.name), plan->figures);
      int full = 0, slowed = 0;
      double worst = 0.0;
      for (const Segment& s : ap->segments) {
        const bool leg = s.kind == "approach" || s.kind == "retreat";
        if ((s.kind != "move" && !leg) || s.path.empty()) continue;
        TorqueDemand d;
        ASSERT_TRUE(dynamics->AlongSegment(s, motion, plan->figures, &d, &error)) << error;
        EXPECT_LE(d.Worst(), arm.move_torque_limit) << arm.name << " step " << s.step;
        worst = std::max(worst, d.Worst());
        (s.speed_scale == 1.0 ? full : slowed) += 1;
      }
      std::printf("%s %s: %d moves and legs at full speed, %d slowed, worst %.4f\n", name.c_str(),
                  arm.name.c_str(), full, slowed, worst);
      EXPECT_GT(full, 0) << arm.name;
      slowed_in_layout += slowed;
    }
    EXPECT_GT(slowed_in_layout, 0);
  }
}

// The small arms (task 223): rover_cell_v12 is rover_cell_v11 with
// move_torque_limit 0.86 on the KR 20 pin arms and 0.85 on the KR 10 bolt
// arm. v11's pin_arm_b retreat of step 294 (bay 1) asks 1.4499 of joint 2
// (task 220's worst; 1.3668 on KUKA's motors, task 227); v12 plays the same
// leg slower and within 0.86. A KR 20 move over its limit at full speed is
// played at the largest scale under the arm's move_torque_limit, which
// LargestScale finds again from the datasheet's motion: since task 227 on
// rover_cell_v13 (0.89), the chosen plan timed on the models as they are
// (v12's was timed on the old armature).
const Segment* SegmentOf(const Plan& plan, const std::string& arm, int step,
                         const std::string& kind) {
  for (const ArmPlan& a : plan.arms) {
    if (a.name != arm) continue;
    for (const Segment& s : a.segments) {
      if (s.step == step && s.kind == kind) return &s;
    }
  }
  return nullptr;
}

TEST(MoveTorque, TheSmallArmsLegsAndMovesAreTimedFromTheirTorque) {
  std::string error;
  const std::optional<Layout> v11 = LoadLayout(LayoutPath("rover_cell_v11"), &error);
  ASSERT_TRUE(v11.has_value()) << error;
  const std::optional<Layout> v12 = LoadLayout(LayoutPath("rover_cell_v12"), &error);
  ASSERT_TRUE(v12.has_value()) << error;
  for (const ArmUse& a : v12->arms) {
    if (a.model == "kr20_r1810_2") EXPECT_EQ(a.move_torque_limit, 0.86) << a.name;
    if (a.model == "kr10_r1100_2") EXPECT_EQ(a.move_torque_limit, 0.85) << a.name;
  }
  const std::optional<Plan> before = PlanOf("rover_cell_v11");
  const std::optional<Plan> after = PlanOf("rover_cell_v12");
  ASSERT_TRUE(before.has_value() && after.has_value());
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*v12, paths, after->figures.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;

  const std::string pin_b = "pin_arm_b";
  std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*v12, paths, pin_b, &error);
  ASSERT_TRUE(dynamics) << error;
  const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(pin_b), after->figures);
  const Segment* fast = SegmentOf(*before, pin_b, 294, "retreat");
  const Segment* slow = SegmentOf(*after, pin_b, 294, "retreat");
  ASSERT_NE(fast, nullptr);
  ASSERT_NE(slow, nullptr);
  TorqueDemand d_fast, d_slow;
  ASSERT_TRUE(dynamics->AlongSegment(*fast, motion, before->figures, &d_fast, &error)) << error;
  ASSERT_TRUE(dynamics->AlongSegment(*slow, motion, after->figures, &d_slow, &error)) << error;
  std::printf("pin_arm_b step 294 retreat: v11 %.4f (axis %d) in %.3f s; v12 scale %.2f, %.4f "
              "(axis %d) in %.3f s\n",
              d_fast.Worst(), d_fast.WorstAxis() + 1, fast->t1 - fast->t0, slow->speed_scale,
              d_slow.Worst(), d_slow.WorstAxis() + 1, slow->t1 - slow->t0);
  EXPECT_EQ(fast->speed_scale, 1.0);
  EXPECT_GT(d_fast.Worst(), 1.3);
  EXPECT_EQ(d_fast.WorstAxis(), 1);
  EXPECT_LT(slow->speed_scale, 1.0);
  EXPECT_LE(d_slow.Worst(), 0.86);
  EXPECT_GT(slow->t1 - slow->t0, fast->t1 - fast->t0);

  const std::string pin_a = "pin_arm_a";
  const std::optional<Layout> v13 = LoadLayout(LayoutPath("rover_cell_v13"), &error);
  ASSERT_TRUE(v13.has_value()) << error;
  const std::optional<Plan> v13_plan = PlanOf("rover_cell_v13");
  ASSERT_TRUE(v13_plan.has_value());
  const std::unique_ptr<LayoutScene> v13_scene =
      LayoutScene::Load(*v13, paths, v13_plan->figures.joint_margin_deg, &error);
  ASSERT_TRUE(v13_scene) << error;
  double limit = 0.0;
  for (const ArmUse& a : v13->arms) {
    if (a.name == pin_a) limit = a.move_torque_limit;
  }
  EXPECT_EQ(limit, 0.89);
  dynamics = ArmDynamics::Create(*v13, paths, pin_a, &error);
  ASSERT_TRUE(dynamics) << error;
  const ArmMotion full = MotionOf(*v13_scene, v13_scene->ArmIndex(pin_a), v13_plan->figures);
  const Segment* move = nullptr;  // The first slowed move of pin_arm_a.
  for (const ArmPlan& a : v13_plan->arms) {
    if (a.name != pin_a) continue;
    for (const Segment& s : a.segments) {
      if (move == nullptr && s.kind == "move" && s.path.size() >= 2 && s.speed_scale < 1.0) {
        move = &s;
      }
    }
  }
  ASSERT_NE(move, nullptr);
  TorqueDemand at_full;
  Segment one = *move;
  one.speed_scale = 1.0;
  ASSERT_TRUE(dynamics->AlongSegment(one, full, v13_plan->figures, &at_full, &error)) << error;
  double scale = 0.0;
  TorqueDemand at;
  ASSERT_TRUE(dynamics->LargestScale(move->path, move->tool, move->held, full, v13_plan->figures,
                                     limit, &scale, &at, &error))
      << error;
  std::printf("v13 pin_arm_a step %d move: full speed %.4f (axis %d); largest scale under %.2f "
              "%.2f (%.4f), the plan's %.2f\n",
              move->step, at_full.Worst(), at_full.WorstAxis() + 1, limit, scale, at.Worst(),
              move->speed_scale);
  EXPECT_GT(at_full.Worst(), limit);
  EXPECT_LT(scale, 1.0);
  EXPECT_LE(at.Worst(), limit);
  EXPECT_DOUBLE_EQ(move->speed_scale, scale);
}

}  // namespace
}  // namespace cell::layout
