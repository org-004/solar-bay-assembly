// A pair gripper's two modules in physics (run 369, physics/physics_pair.cc):
// on line L (rover_cell_line_l, run 331), the module arm's first stop of two
// modules runs from frame 1's take to the end of the pair's hold. Both
// modules are free bodies welded to the gripper; through the carry they keep
// the pair's pitch as one rigid load; each is let go on its own rails within
// the set-down gate; the record holds the pair as two takes and agrees with
// the plan. Frame 2's take alone is refused: it runs with its pair's first.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>

#include <Eigen/Core>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_pair.h"
#include "layout/layout_player.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace {

constexpr char kLine[] = "rover_cell_line_l";

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  return text.str();
}

Eigen::Vector3d BodyPos(const mjModel& m, const mjData& d, const char* name) {
  const int b = mj_name2id(&m, mjOBJ_BODY, name);
  EXPECT_GE(b, 0) << name;
  return b < 0 ? Eigen::Vector3d::Zero()
               : Eigen::Vector3d(d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]);
}

TEST(PhysicsPair, LineLsPairIsHeldAsOneLoadAndSetOnItsRails) {
  std::string error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + kLine + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + kLine + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<PhysicsWorld> world = LoadPhysicsWorld(*layout, paths, &error);
  ASSERT_TRUE(world != nullptr) << error;

  // Bay 0's first take by frame 1 followed by frame 2's (modules 2 and 1).
  const BayStep* first = nullptr;
  const BayStep* second = nullptr;
  for (const BayStep& s : world->report.steps) {
    if (s.kind != "module_take") continue;
    if (first != nullptr && second == nullptr && s.arm == first->arm) {
      if (PairFrameOfTake(*layout, s.index) == 2) {
        second = &s;
      } else {
        first = nullptr;
      }
    }
    if (first == nullptr && PairFrameOfTake(*layout, s.index) == 1) first = &s;
    if (second != nullptr) break;
  }
  ASSERT_NE(first, nullptr);
  ASSERT_NE(second, nullptr);
  const Tool* tool = PairToolOf(*layout, first->arm);
  ASSERT_NE(tool, nullptr);

  // Frame 2's take alone is refused.
  {
    PhysicsOptions alone;
    alone.take = second->index;
    std::string why;
    EXPECT_EQ(PhysicsRun::Create(*layout, *plan, *world, paths, alone, &why), nullptr);
    EXPECT_NE(why.find("frame 2"), std::string::npos) << why;
  }

  PhysicsOptions options;
  options.take = first->index;
  std::unique_ptr<PhysicsRun> run =
      PhysicsRun::Create(*layout, *plan, *world, paths, options, &error);
  ASSERT_TRUE(run != nullptr) << error;
  // The pair's carry: the move of the first set, after frame 2 has closed.
  double carry_t0 = 0.0, carry_t1 = 0.0;
  int set_step = 0;
  for (const ArmPlan& a : plan->arms) {
    if (a.name != first->arm) continue;
    for (const Segment& g : a.segments) {
      if (g.kind == "move" && g.held == kHeldPair && set_step == 0) {
        set_step = g.step;
        carry_t0 = g.t0;
        carry_t1 = g.t1;
      }
    }
  }
  ASSERT_GT(carry_t1, carry_t0 + 1.0);
  const mjModel& m = run->model();
  const int suction = mj_name2id(&m, mjOBJ_EQUALITY, "suction");
  const int pair_suction = mj_name2id(&m, mjOBJ_EQUALITY, "pair_suction");
  ASSERT_GE(suction, 0);
  ASSERT_GE(pair_suction, 0);
  int samples = 0;
  double first_mm = -1.0, worst_pitch_mm = 0.0, worst_spread_mm = 0.0, worst_height_mm = 0.0;
  while (run->Step()) {
    const double t = run->PlanTime();
    if (t < carry_t0 + 0.5 || t > carry_t1) continue;  // Frame 2 closed by then.
    const mjData& d = *run->data();
    ASSERT_TRUE(d.eq_active[suction] != 0 && d.eq_active[pair_suction] != 0) << "at " << t;
    // The two modules side by side at the pair's pitch (each gripped where
    // its frame found it, so within a few millimetres), level with each
    // other, and their distance the same all through the carry: one rigid
    // load.
    const Eigen::Vector3d a = BodyPos(m, d, "carried_module");
    const Eigen::Vector3d b = BodyPos(m, d, "pair_module");
    const double apart_mm = (a - b).norm() * 1e3;
    if (first_mm < 0.0) first_mm = apart_mm;
    worst_pitch_mm = std::max(worst_pitch_mm, std::abs(apart_mm - tool->pair_pitch_m * 1e3));
    worst_spread_mm = std::max(worst_spread_mm, std::abs(apart_mm - first_mm));
    const int mount = mj_name2id(&m, mjOBJ_BODY, (first->arm + "_tool_mount").c_str());
    const Eigen::Vector3d z(d.xmat[9 * mount + 2], d.xmat[9 * mount + 5], d.xmat[9 * mount + 8]);
    worst_height_mm = std::max(worst_height_mm, std::abs((a - b).dot(z)) * 1e3);
    ++samples;
  }
  const PhysicsResult r = run->Finish();
  ASSERT_TRUE(r.ok) << r.error;
  std::printf("%s", PhysicsText(r).c_str());
  std::printf(
      "carry of the pair: %d ticks, pitch within %.4f mm, distance within %.4f mm, level "
      "within %.4f mm\n",
      samples, worst_pitch_mm, worst_spread_mm, worst_height_mm);
  EXPECT_GT(samples, 1000);
  EXPECT_LT(worst_pitch_mm, 3.0);
  EXPECT_LT(worst_spread_mm, 0.1);
  EXPECT_LT(worst_height_mm, 0.5);

  // Both modules, each on its own rails within the gate, as two takes.
  EXPECT_EQ(r.pair_take, second->index);
  ASSERT_EQ(r.record.takes.size(), 2u);
  EXPECT_EQ(r.record.takes[0].module, r.module);
  EXPECT_EQ(r.record.takes[1].module, r.pair_module);
  EXPECT_EQ(PairPartner(*layout, r.module), r.pair_module);
  for (const PhysicsTake& take : r.record.takes) {
    EXPECT_LE(take.set_down.offset_mm, r.record.gate_offset_mm) << "module " << take.module;
    EXPECT_LE(std::abs(take.set_down.yaw_deg), r.record.gate_yaw_deg) << "module " << take.module;
    ASSERT_EQ(take.steps.size(), 2u);
    for (const PhysicsStep& s : take.steps) {
      // Each module where the plan has it within the arm's own lag (about
      // 1 mrad at 2.5 m), the close of frame 2 included.
      EXPECT_LT(s.max_frame_error_mm, 5.0) << "step " << s.number;
      EXPECT_GE(s.least_clearance_m, r.record.clearance_m) << "step " << s.number;
    }
  }
  EXPECT_EQ(r.record.takes[0].steps[1].number, set_step);
  EXPECT_TRUE(CheckPhysicsRecord(r.record, *plan, r.record.plan_sha256).empty());
}

}  // namespace
}  // namespace cell::layout
