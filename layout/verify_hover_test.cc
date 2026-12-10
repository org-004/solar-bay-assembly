// A line's wait_at_approach in a plan (layout/layout_hover.h): v57's cell
// with the field (docs/rover-cell-wait-at-approach/) verifies from its file;
// module_arm_a, which in the same cell without the field holds each stop's
// second module at the pallet until the first is let go, makes the carry and
// waits above the place instead, the module it holds never nearer than the
// clearance to the other arm's module and gripper; the second module is
// seated no later than without the field; and the plan does not verify
// against the layout without the field. The verifier measures the arm
// standing above against every other arm, refuses it when a clearance above
// what it keeps is asked, and refuses the wait moved onto the work pose.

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
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_hover.h"
#include "layout/layout_line.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

const char kBase[] = "rover_cell_line_k_seat_rails_round";
const char kName[] = "rover_cell_line_k_seat_rails_round_hover";

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

// HOVER_SUFFIX, by hand only: "_m8" measures the twin of 8 and its base.
std::string Name() { return std::string(kName) + Dir("HOVER_SUFFIX", ""); }
std::string Base() { return std::string(kBase) + Dir("HOVER_SUFFIX", ""); }

// HOVER_PLAN_DIR, by hand only: the plans of another draw
// (docs/rover-cell-wait-at-approach/README.md, its seed 2), measured as the
// committed ones are.
Plan PlanOf(const std::string& name) {
  std::ifstream in(Dir("HOVER_PLAN_DIR", Dir("PLAN_DIR", "rover_cell/plans").c_str()) + "/" + name +
                       ".json",
                   std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  std::string error;
  std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  EXPECT_TRUE(plan) << name << ": " << error;
  return plan ? *plan : Plan{};
}

std::string Faults(const VerifyReport& r) {
  std::string s;
  for (size_t i = 0; i < r.faults.size() && i < 12; ++i) s += "  " + r.faults[i] + "\n";
  return s;
}

// The checker's report of the layout, made once for both tests.
const CheckReport& ReportOf(const Layout& layout, const ModelPaths& paths) {
  static const CheckReport report = CheckLayout(layout, paths);
  return report;
}

const ArmPlan& ArmOf(const Plan& plan, const std::string& name) {
  static const ArmPlan none;
  for (const ArmPlan& a : plan.arms) {
    if (a.name == name) return a;
  }
  ADD_FAILURE() << "no arm " << name;
  return none;
}

// An arm's waits with a module in hand on the way to its set: before the
// carry and at the approach pose.
struct Waits {
  int carries = 0, above = 0;
  double before_s = 0.0, above_s = 0.0, longest_above_s = 0.0;
  std::vector<double> seats;  // The start of each set's work.
};

Waits ModuleWaits(const ArmPlan& a) {
  Waits w;
  const std::vector<Segment>& s = a.segments;
  for (size_t g = 0; g < s.size(); ++g) {
    if (s[g].kind == "work" && s[g].held == "module") w.seats.push_back(s[g].t0);
    if (s[g].kind == "move" && s[g].held == "module") {
      ++w.carries;
      for (size_t k = g; k > 0 && s[k - 1].kind == "wait" && s[k - 1].held == "module"; --k) {
        w.before_s += s[k - 1].t1 - s[k - 1].t0;
      }
    }
    if (s[g].kind != "wait" || !WaitBeforeItsApproach(s, static_cast<int>(g))) continue;
    ++w.above;
    w.above_s += s[g].t1 - s[g].t0;
    w.longest_above_s = std::max(w.longest_above_s, s[g].t1 - s[g].t0);
  }
  return w;
}

TEST(VerifyHover, ThePlanVerifiesAndTheSecondModuleWaitsAboveItsPlace) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(Name()), &error);
  ASSERT_TRUE(layout) << error;
  ASSERT_TRUE(WaitsAtApproach(*layout));
  const Plan plan = PlanOf(Name());
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport& report = ReportOf(*layout, paths);
  const VerifyReport v =
      VerifyPlanWithReport(*layout, paths, plan, Sha256OfFile(LayoutPath(Name())), report, {});
  EXPECT_TRUE(v.ok) << Faults(v);
  EXPECT_TRUE(v.faults.empty()) << Faults(v);

  // Three bays of nine: twelve stops of two modules, the second module's
  // module_arm_a's. Without the field it waits at the pallet every time.
  const Plan base = PlanOf(Base());
  const Waits before = ModuleWaits(ArmOf(base, "module_arm_a"));
  const Waits after = ModuleWaits(ArmOf(plan, "module_arm_a"));
  EXPECT_EQ(before.carries, 12);
  EXPECT_EQ(after.carries, 12);
  EXPECT_EQ(before.above, 0);
  EXPECT_GE(after.above, 9);
  EXPECT_LT(after.before_s, 0.6 * before.before_s);
  // The other module arm sets each stop's first module and never waits with it.
  EXPECT_EQ(ModuleWaits(ArmOf(plan, "module_arm_b")).above, 0);
  // Every wait above a place has a reason that names an arm.
  for (const ArmPlan& a : plan.arms) {
    for (size_t g = 0; g < a.segments.size(); ++g) {
      if (!WaitBeforeItsApproach(a.segments, static_cast<int>(g))) continue;
      EXPECT_FALSE(a.segments[g].held.empty()) << a.name;
      EXPECT_EQ(a.segments[g].reason.rfind("for ", 0), 0u) << a.segments[g].reason;
      EXPECT_NE(a.segments[g].reason.find(" to pass: "), std::string::npos) << a.segments[g].reason;
    }
  }
  // No set of the arm starts its work later than without the field, and
  // the three bays end sooner.
  ASSERT_EQ(before.seats.size(), after.seats.size());
  for (size_t k = 0; k < after.seats.size(); ++k) EXPECT_LE(after.seats[k], before.seats[k] + 1e-6) << k;
  ASSERT_FALSE(plan.events.empty());
  EXPECT_LT(plan.events.back().t1, base.events.back().t1);

  // While module_arm_a waits above a place, the module it holds against the
  // module in module_arm_b's grip and against that arm's gripper: at every
  // sample at least the clearance apart (the approach pose has no pair by
  // design and no working zone).
  std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, layout->margins.joint_margin_deg, &error);
  ASSERT_NE(scene, nullptr) << error;
  const PlanPlayer player(*scene, report, plan);
  const int ia = scene->ArmIndex("module_arm_a"), ib = scene->ArmIndex("module_arm_b");
  ASSERT_GE(ia, 0);
  ASSERT_GE(ib, 0);
  DataPtr d = scene->MakeData();
  double to_module = kSceneFar, to_gripper = kSceneFar;
  int beside_a_grip = 0;
  const std::vector<Segment>& segs = ArmOf(plan, "module_arm_a").segments;
  for (size_t g = 0; g < segs.size(); ++g) {
    if (!WaitBeforeItsApproach(segs, static_cast<int>(g))) continue;
    bool gripped = false;
    for (double t = segs[g].t0; t <= segs[g].t1; t += plan.figures.sample_s) {
      const WorldAt w = player.At(t);
      player.SetPoses(w, d.get());
      mj_kinematics(&scene->model(), d.get());
      std::vector<MovingGeom> mine;
      for (const MovingGeom& m : scene->Moving(ia, w.arms[ia].tool, w.arms[ia].held)) {
        if (m.group == kHeld) mine.push_back(m);
      }
      ASSERT_FALSE(mine.empty());
      std::vector<Obstacle> module, gripper;
      for (const MovingGeom& m : scene->Moving(ib, w.arms[ib].tool, w.arms[ib].held)) {
        if (m.group == kHeld) module.push_back({m.geom, 0u, 0u});
        if (m.group == kToolBody || m.group == kToolLast) gripper.push_back({m.geom, 0u, 0u});
      }
      ASSERT_FALSE(gripper.empty());
      gripped = gripped || !module.empty();
      if (!module.empty()) {
        to_module = std::min(to_module, scene->LeastDistance(d.get(), mine, module).distance);
      }
      to_gripper = std::min(to_gripper, scene->LeastDistance(d.get(), mine, gripper).distance);
    }
    beside_a_grip += gripped ? 1 : 0;
  }
  std::printf("module_arm_a waits above a place %d times, %.2f s in all, %.2f s at most; "
              "%d of them while module_arm_b holds a module; its module is then at least "
              "%.4f m from that module and %.4f m from module_arm_b's gripper\n",
              after.above, after.above_s, after.longest_above_s, beside_a_grip, to_module, to_gripper);
  EXPECT_GE(beside_a_grip, 9);
  EXPECT_GE(to_module, layout->margins.clearance_m);
  EXPECT_GE(to_gripper, layout->margins.clearance_m);

  // The same plan against the layout without the field: R21 names a wait
  // that stands nowhere an arm may wait. (The layout's file, and so its
  // sha256, is the same.)
  Layout without = *layout;
  without.line->wait_at_approach = false;
  const VerifyReport refused =
      VerifyPlanWithReport(without, paths, plan, Sha256OfFile(LayoutPath(Name())), report, {});
  EXPECT_FALSE(refused.ok);
  int named = 0;
  for (const std::string& f : refused.faults) {
    named += f.find("stands neither at the arm's wait pose") != std::string::npos ? 1 : 0;
  }
  EXPECT_GE(named, 1) << Faults(refused);
}

// The verifier's own measure of the arm standing above its place, and its
// refusals: a clearance higher than what the standing arm keeps is broken
// inside the wait, and the same wait moved past the approach leg, onto the
// work pose, stands where no arm may wait.
TEST(VerifyHover, TheStandingArmIsMeasuredAndAWaitElsewhereIsRefused) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(Name()), &error);
  ASSERT_TRUE(layout) << error;
  const Plan plan = PlanOf(Name());
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport& report = ReportOf(*layout, paths);
  const std::string sha = Sha256OfFile(LayoutPath(Name()));
  std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, layout->margins.joint_margin_deg, &error);
  ASSERT_NE(scene, nullptr) << error;

  // module_arm_a's first wait above a place.
  int arm = -1;
  size_t g = 0;
  for (size_t i = 0; i < plan.arms.size() && arm < 0; ++i) {
    if (plan.arms[i].name != "module_arm_a") continue;
    for (size_t k = 0; k < plan.arms[i].segments.size(); ++k) {
      if (WaitBeforeItsApproach(plan.arms[i].segments, static_cast<int>(k))) {
        arm = static_cast<int>(i);
        g = k;
        break;
      }
    }
  }
  ASSERT_GE(arm, 0);
  const Segment wait = plan.arms[static_cast<size_t>(arm)].segments[g];

  // Every sample of the wait: the standing arm, its gripper and its module
  // against every other arm and what it holds, and against the cell.
  VerifyOptions o;
  o.edges = false;
  o.from_s = wait.t0;
  o.to_s = wait.t1;
  double least = kSceneFar;
  int samples = 0;
  std::vector<std::string> others;
  o.on_sample = [&](double, const std::vector<Closest>& measured) {
    ++samples;
    for (const Closest& c : measured) {
      const bool mine = c.arm == "module_arm_a" || c.other_arm == "module_arm_a";
      if (!mine || c.by_design) continue;
      EXPECT_FALSE(c.zone) << c.a << " " << c.b;  // No working zone at the approach pose.
      least = std::min(least, c.distance);
      const std::string other = c.arm == "module_arm_a" ? c.other_arm : c.arm;
      if (!other.empty() && std::find(others.begin(), others.end(), other) == others.end()) {
        others.push_back(other);
      }
    }
  };
  const VerifyReport v = VerifyPlanWithReport(*layout, paths, plan, sha, report, o);
  EXPECT_TRUE(v.ok) << Faults(v);
  EXPECT_GE(samples, 2);
  EXPECT_EQ(static_cast<int>(others.size()), scene->ArmCount() - 1);
  EXPECT_GE(least, layout->margins.clearance_m);
  std::printf("module_arm_a above its place from %.2f to %.2f s: %d samples, least %.4f m "
              "against %zu other arms and the cell\n",
              wait.t0, wait.t1, samples, least, others.size());

  // The same samples held to a clearance 2 mm above that least: the wait
  // itself is refused (the plan's margins then differ from the checker's,
  // which is refused too).
  Plan tight = plan;
  tight.figures.clearance_m = least + 0.002;
  o.on_sample = nullptr;
  const VerifyReport closer = VerifyPlanWithReport(*layout, paths, tight, sha, report, o);
  EXPECT_FALSE(closer.ok);
  int inside = 0;
  for (const std::string& f : closer.faults) {
    double t = -1.0;
    if (std::sscanf(f.c_str(), "at %lf s", &t) != 1) continue;
    inside += f.find("module_arm_a") != std::string::npos && t >= wait.t0 - 1e-6 &&
                      t <= wait.t1 + 1e-6
                  ? 1
                  : 0;
  }
  EXPECT_GE(inside, 1) << Faults(closer);

  // The wait moved past the approach leg: the arm descends at once and
  // stands at the work pose, holding its module, before its work.
  Plan moved = plan;
  std::vector<Segment>& s = moved.arms[static_cast<size_t>(arm)].segments;
  Segment leg = s[g + 1];
  ASSERT_EQ(leg.kind, "approach");
  const double d = wait.t1 - wait.t0;
  leg.t0 -= d;
  leg.t1 -= d;
  Segment w = wait;
  w.t0 = leg.t1;
  w.t1 = leg.t1 + d;
  w.path = {leg.path.back()};
  s[g] = leg;
  s[g + 1] = w;
  ASSERT_FALSE(WaitBeforeItsApproach(s, static_cast<int>(g + 1)));
  VerifyOptions all;
  all.edges = false;
  const VerifyReport elsewhere = VerifyPlanWithReport(*layout, paths, moved, sha, report, all);
  EXPECT_FALSE(elsewhere.ok);
  int named = 0;
  for (const std::string& f : elsewhere.faults) {
    named += f.find("stands neither at the arm's wait pose") != std::string::npos ? 1 : 0;
  }
  EXPECT_GE(named, 1) << Faults(elsewhere);
}

}  // namespace
}  // namespace cell::layout
