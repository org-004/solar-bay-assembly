// A physics run of a plan whose moves are rounded (a layout's move_rounding,
// layout/layout_rounding.h; task 442) follows the blend the plan wrote, not
// the corner of the waypoint polyline the blend replaces.
//
// On rover_cell_line_p_round's committed plan: of every module carry in bay 0
// with a rounding of its own, the corner the plan's rounded path (what
// PlanPlayer plays, layout/layout_player.h) passes farthest from. Its take and
// set are run in physics (PhysicsRun, the arm on its servos, the module in
// its suction) and the arm's measured joint angles are read at every tick of
// that move:
//   - the plan's rounded path passes the corner at least kLeastBlend away (a
//     blend, not a hair: the same path unrounded, as Trajectory::Plan times it
//     with the plan's own max_deviation, comes within that max_deviation);
//   - the measured angles come no nearer the corner than half the blend's
//     distance;
//   - and they keep to the rounded path within a fifth of it.
// A run playing the polyline would pass through the corner (distance 0) and
// stray from the rounded path by the blend's whole distance there.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <gtest/gtest.h>

#include "arm/arm.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace {

constexpr const char* kLayout = "rover_cell_line_p_round";
constexpr double kLeastBlend = 0.02;  // rad of joint space (six joints, Euclidean).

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

double Distance(const Config& a, const Config& b) {
  double s = 0.0;
  for (int j = 0; j < 6; ++j) s += (a[j] - b[j]) * (a[j] - b[j]);
  return std::sqrt(s);
}

double Distance(const Eigen::VectorXd& q, const Config& b) {
  Config a{};
  for (int j = 0; j < 6; ++j) a[j] = q[j];
  return Distance(a, b);
}

// A rounded carry's corner: the arm, its segment, the waypoint, and how near
// the plan's rounded path and the same path unrounded come to it.
struct Corner {
  int plan_arm = -1, scene_arm = -1, segment = -1, waypoint = -1;
  double rounded = 0.0, unrounded = 0.0;
  int module = -1;
};

TEST(PhysicsRounding, APhysicsRunFollowsTheRoundedCarryNotItsCorner) {
  std::string error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + kLayout + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + kLayout + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  ASSERT_GT(layout->move_rounding, 0.0);
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  std::optional<CheckReport> report =
      CheckReportOf(*layout, Sha256OfFile(layout_path), paths, ReportDir(), &error);
  ASSERT_TRUE(report.has_value()) << error;
  ASSERT_TRUE(report->error.empty()) << report->error;
  PhysicsWorld world;
  world.report = std::move(*report);
  world.scene = LayoutScene::Load(*layout, paths, world.report.joint_margin_deg, &error);
  ASSERT_TRUE(world.scene != nullptr) << error;
  const LayoutScene& scene = *world.scene;
  const PlanPlayer player(scene, world.report, *plan);

  // Bay 0's takes in the plan's order: module_take index by module.
  std::vector<int> take_of_module(64, -1);
  int takes = 0;
  double bay0_end = 0.0;
  for (const StepTime& s : plan->steps) {
    if (s.bay != 0) continue;
    bay0_end = std::max(bay0_end, s.end);
    if (s.what.rfind("take module ", 0) == 0)
      take_of_module.at(std::stoi(s.what.substr(12))) = takes++;
  }
  ASSERT_GT(takes, 0);

  // The rounded carries of bay 0 and their corners.
  Corner best;
  int rounded_carries = 0;
  for (size_t k = 0; k < plan->arms.size(); ++k) {
    const ArmPlan& a = plan->arms[k];
    const int arm = scene.ArmIndex(a.name);
    if (arm < 0) continue;
    const ArmMotion motion = MotionOf(scene, arm, plan->figures);
    for (size_t g = 0; g < a.segments.size(); ++g) {
      const Segment& seg = a.segments[g];
      if (seg.kind != "move" || seg.held != "module" || seg.rounding <= 0.0 || seg.t1 > bay0_end)
        continue;
      if (seg.path.size() < 3) continue;
      ++rounded_carries;
      Segment plain = seg;
      plain.rounding = 0.0;
      plain.path_speed.clear();
      const std::optional<Trajectory> unrounded = SegmentTrajectory(plain, motion, plan->figures);
      ASSERT_TRUE(unrounded.has_value());
      const size_t corners = seg.path.size() - 2;
      std::vector<double> near(corners, 1e9), near_plain(corners, 1e9);
      for (double t = seg.t0; t <= seg.t1; t += 1e-3) {
        const Config c = player.At(t).arms[arm].config;
        for (size_t w = 0; w < corners; ++w)
          near[w] = std::min(near[w], Distance(c, seg.path[w + 1]));
      }
      for (double t = 0.0; t <= unrounded->duration(); t += 0.5e-3) {
        Config c{};
        const Eigen::VectorXd q = unrounded->At(t).position;
        for (int j = 0; j < 6; ++j) c[j] = q[j];
        for (size_t w = 0; w < corners; ++w)
          near_plain[w] = std::min(near_plain[w], Distance(c, seg.path[w + 1]));
      }
      for (size_t w = 0; w < corners; ++w) {
        if (near[w] > best.rounded) {
          best = Corner{
              static_cast<int>(k), arm, static_cast<int>(g), static_cast<int>(w + 1), near[w],
              near_plain[w],       -1};
        }
      }
    }
  }
  ASSERT_GT(rounded_carries, 0) << "no module carry of bay 0 is rounded";
  ASSERT_GE(best.rounded, kLeastBlend);
  const ArmPlan& a = plan->arms[best.plan_arm];
  const Segment& seg = a.segments[best.segment];
  EXPECT_LE(best.unrounded, plan->figures.max_deviation + 1e-6);
  // The carry's module: the set step's.
  for (const StepTime& s : plan->steps) {
    if (s.bay == 0 && s.number == seg.step && s.what.rfind("set module ", 0) == 0)
      best.module = std::stoi(s.what.substr(11));
  }
  ASSERT_GE(best.module, 0) << "the carry is not a set's: step " << seg.step;
  std::printf(
      "%s's carry of module %d (step %d, %.3f to %.3f s, rounding %.4f): corner %d of %zu; "
      "rounded path %.4f rad from it, unrounded %.5f\n",
      a.name.c_str(), best.module, seg.step, seg.t0, seg.t1, seg.rounding, best.waypoint,
      seg.path.size(), best.rounded, best.unrounded);

  PhysicsOptions options;
  options.take = take_of_module.at(best.module);
  ASSERT_GE(options.take, 0);
  std::unique_ptr<PhysicsRun> run =
      PhysicsRun::Create(*layout, *plan, world, paths, options, &error);
  ASSERT_TRUE(run != nullptr) << error;
  const std::string prefix = a.name + "_";
  const std::optional<Arm> arm =
      FindArm(run->model(), ArmNames{prefix, prefix + "tool_mount", prefix + "work_" + seg.tool});
  ASSERT_TRUE(arm.has_value());
  double near = 1e9, stray = 0.0;
  int ticks = 0;
  while (run->Step()) {
    const double t = run->PlanTime();
    if (t < seg.t0 || t > seg.t1) continue;
    const Eigen::VectorXd q = JointAngles(*arm, *run->data());
    near = std::min(near, Distance(q, seg.path[best.waypoint]));
    stray = std::max(stray, Distance(q, player.At(t).arms[best.scene_arm].config));
    ++ticks;
  }
  const PhysicsResult r = run->Finish();
  ASSERT_TRUE(r.ok) << r.error;
  ASSERT_EQ(r.arm, a.name);
  ASSERT_GT(ticks, 100);
  std::printf(
      "physics: %d ticks of the carry; nearest the corner %.4f rad; farthest from the rounded path %.4f\n",
      ticks, near, stray);
  EXPECT_GE(near, 0.5 * best.rounded);
  EXPECT_LE(stray, 0.2 * best.rounded);
}

}  // namespace
}  // namespace cell::layout
