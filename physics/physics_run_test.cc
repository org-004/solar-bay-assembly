// The run in physics of the chosen layout (physics/physics_run.h), again: it
// runs, both its steps count by the rule of layout/scorecard.md, and it gives
// the committed record's figures (rover_cell/physics/<layout>.json) within tolerances,
// so that a change to the plan, the model or the follower that breaks the
// run, or moves its figures, is caught. The tolerances are for another
// platform or compiler, not for a change: MuJoCo's arithmetic may differ in
// the last digits, which a contact can grow to a few microns.

#include "physics/physics_run.h"

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "physics/physics_record.h"
#include "physics/rail_hold.h"

namespace cell::layout {
namespace {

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

// The chosen layout's world as LoadPhysicsWorld makes it (its checker report
// and the scene built from it), the report read from the file its
// check_report rule made (layout/layout_report_file.h) instead of computed
// again: on rover_cell_v5 the checker takes minutes, and every shard ran it
// (run 177). LoadPhysicsWorld itself is held below on a layout whose checker
// takes seconds (TheWorldIsTheCheckersReportAndItsScene).
std::unique_ptr<PhysicsWorld> WorldOf(const Layout& layout, const std::string& layout_path,
                                      std::string* error) {
  const ModelPaths paths = ModelPaths::FromEnvironment();
  std::optional<CheckReport> report =
      CheckReportOf(layout, Sha256OfFile(layout_path), paths, ReportDir(), error);
  if (!report.has_value()) return nullptr;
  if (!report->error.empty()) {
    *error = report->error;
    return nullptr;
  }
  auto world = std::make_unique<PhysicsWorld>();
  world->report = std::move(*report);
  world->scene = LayoutScene::Load(layout, paths, world->report.joint_margin_deg, error);
  if (!world->scene) return nullptr;
  return world;
}

// Bay 0's takes in order (their module_take index): the first that starts
// while another arm holds a rail, and that arm in *holder; -1 if none does.
int RailHeldTake(const Plan& p, std::string* holder) {
  int k = 0;
  for (const StepTime& s : p.steps) {
    if (s.bay != 0 || s.what.rfind("take module ", 0) != 0) continue;
    for (const ArmPlan& a : p.arms) {
      if (a.name == s.arm) continue;
      for (const Segment& g : a.segments) {
        if (g.held == "rail" && g.t0 <= s.start && s.start < g.t1) *holder = a.name;
      }
    }
    if (!holder->empty()) return k;
    ++k;
  }
  return -1;
}

// LoadPhysicsWorld is CheckLayout's report and the scene built with its
// joint margin (rover_cell_first: no one-posture arm, seconds).
TEST(PhysicsRun, TheWorldIsTheCheckersReportAndItsScene) {
  std::string error;
  const std::string layout_path =
      Env("LAYOUT_DIR", "rover_cell/layouts") + "/rover_cell_first.json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<PhysicsWorld> world = LoadPhysicsWorld(*layout, paths, &error);
  ASSERT_TRUE(world != nullptr) << error;
  ASSERT_TRUE(world->scene != nullptr);
  const CheckReport checked = CheckLayout(*layout, paths);
  ASSERT_TRUE(checked.error.empty()) << checked.error;
  EXPECT_EQ(CheckReportToJson(world->report, layout->name, "-"),
            CheckReportToJson(checked, layout->name, "-"));
}

TEST(PhysicsRun, TheChosenLayoutsModuleIsCarriedAndSetAsRecorded) {
  std::string error;
  const std::optional<std::string> name = ReferenceLayout(VersionsPath(), &error);
  ASSERT_TRUE(name.has_value()) << error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + *name + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + *name + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const std::unique_ptr<PhysicsWorld> world = WorldOf(*layout, layout_path, &error);
  ASSERT_TRUE(world != nullptr) << error;
  const PhysicsResult r =
      RunPhysics(*layout, *plan, *world, ModelPaths::FromEnvironment(), PhysicsOptions{},
                 Sha256OfFile(layout_path), Sha256OfFile(plan_path));
  ASSERT_TRUE(r.ok) << r.error;
  std::printf("%s", PhysicsText(r).c_str());
  ASSERT_EQ(r.record.takes.size(), 1u);
  const PhysicsTake& run = r.record.takes.front();
  ASSERT_EQ(run.steps.size(), 2u);
  for (const PhysicsStep& s : run.steps) {
    EXPECT_TRUE(s.counted) << "step " << s.number << ": least clearance " << s.least_clearance_m
                           << " m, set-down " << run.set_down.offset_mm << " mm";
  }
  EXPECT_TRUE(CheckPhysicsRecord(r.record, *plan, Sha256OfFile(plan_path)).empty());

  // Two parts held at once (run 154): the chosen layout's module_arm sets the
  // rails while module_arm_a takes the modules, so some take starts while
  // module_arm holds a rail. That take runs in physics, the rail held at
  // module_arm's gripper as the plan has it (kinematic, as the other arms),
  // and both its steps count. Bay 0's takes in order (their module_take
  // index), the first that starts while another arm holds a rail. When it is
  // the take run above (rover_cell_v5: take 0) its steps were checked there;
  // otherwise it is run here on its own. (This was the separate test
  // AModuleIsTakenWhileAnotherArmHoldsARail, which ran the same take again.)
  // With modules_start "take_ahead" (run 192, rover_cell_v8_ta) every take
  // of bay 0 starts as the set before it ends, when module_arm holds no
  // rail; the case is then run on rover_cell_v13_r12's plan (v13 with its
  // first rails a stage early; v8's until run 245), in
  // ATakeWhileAnotherArmHoldsARailOnV8, which reads that layout's checker
  // report and so runs in the weekly physics_run_weekly_test (run 225).
  {
    std::string holder;
    const int take = RailHeldTake(*plan, &holder);
    if (take >= 0) {
      std::printf("%s: take %d starts while %s holds a rail\n", layout->name.c_str(), take,
                  holder.c_str());
    }
    if (take >= 0 && take != run.take) {
      PhysicsOptions options;
      options.take = take;
      const PhysicsResult held =
          RunPhysics(*layout, *plan, *world, ModelPaths::FromEnvironment(), options,
                     Sha256OfFile(layout_path), Sha256OfFile(plan_path));
      ASSERT_TRUE(held.ok) << held.error;
      std::printf("take %d, a rail held by %s:\n%s", take, holder.c_str(),
                  PhysicsText(held).c_str());
      ASSERT_EQ(held.record.takes.size(), 1u);
      for (const PhysicsStep& s : held.record.takes.front().steps) {
        EXPECT_TRUE(s.counted) << "step " << s.number << ": least clearance "
                               << s.least_clearance_m;
      }
    }
  }

  const std::string record_path = Env("PHYSICS_DIR", "rover_cell/physics") + "/" + *name + ".json";
  const std::string text = ReadText(record_path);
  if (text.empty()) {
    GTEST_SKIP() << record_path << " is not committed yet";
  }
  const std::optional<PhysicsRecord> committed = PhysicsRecordFromJson(text, &error);
  ASSERT_TRUE(committed.has_value()) << error;
  EXPECT_EQ(committed->plan_sha256, r.record.plan_sha256);
  EXPECT_EQ(committed->layout_sha256, r.record.layout_sha256);
  // The record may hold several takes of the bay: this run's is the one of
  // its module.
  const PhysicsTake* kept = nullptr;
  for (const PhysicsTake& t : committed->takes) {
    if (t.module == run.module) kept = &t;
  }
  ASSERT_NE(kept, nullptr) << "the record holds no take of module " << run.module;
  EXPECT_EQ(kept->take, run.take);
  ASSERT_EQ(kept->steps.size(), run.steps.size());
  for (size_t i = 0; i < kept->steps.size(); ++i) {
    const PhysicsStep& a = kept->steps[i];
    const PhysicsStep& b = run.steps[i];
    EXPECT_EQ(a.number, b.number);
    EXPECT_EQ(a.counted, b.counted) << "step " << a.number;
    EXPECT_NEAR(a.planned_s, b.planned_s, 1e-6) << "step " << a.number;
    EXPECT_NEAR(a.least_clearance_m, b.least_clearance_m, 1e-4) << "step " << a.number;
    EXPECT_NEAR(a.plan_least_clearance_m, b.plan_least_clearance_m, 1e-4) << "step " << a.number;
    EXPECT_NEAR(a.max_joint_error_mrad, b.max_joint_error_mrad,
                0.05 + 0.05 * a.max_joint_error_mrad)
        << "step " << a.number;
    EXPECT_NEAR(a.max_frame_error_mm, b.max_frame_error_mm, 0.05 + 0.05 * a.max_frame_error_mm)
        << "step " << a.number;
  }
  EXPECT_NEAR(kept->set_down.offset_mm, run.set_down.offset_mm, 0.05);
  EXPECT_NEAR(kept->set_down.yaw_deg, run.set_down.yaw_deg, 0.005);
  if (committed->takes.size() == 1) {
    EXPECT_NEAR(committed->counted_s, r.record.counted_s, 1e-6);
  }
}

// The chosen layout's case of a take while another arm holds a rail
// (TheChosenLayoutsModuleIsCarriedAndSetAsRecorded), when the chosen layout
// has no such take (modules_start "take_ahead", run 192): run on
// rover_cell_v13_r12 (run 222's candidate: v13 with its first rails set a
// stage early) and its plan (layout/testdata, three bays; bay 0's take 0
// starts while module_arm holds a rail). Run 245: it was rover_cell_v8 (v34,
// the same cell with its takes after their rails' bolts) until run 227's
// KUKA motor data (3bb4d61: armature and torque limits) changed the KR 210's: v8's module arm
// asks 1.00 of joint 1's limit in steps 15 and 16, and the rule counts a step
// only below 1.0 (MotorsBelow, run 204), so the take counted 0 s although its
// least clearance was 0.0617 m and 0.0549 m and the set-down 0.98 mm. v10
// (v8 with move_torque_limit 0.90 of the old motors) asks 1.00 of every joint
// in step 16, so it is no better; v13_r12 was timed on the new motors, and
// every step of its take counts. The take is the same case: the rail held
// while the module is taken, carried and set, and every step counts by the
// rule. v13_r12 is a candidate, not registered, so its checker report is made
// in the weekly run only and this case runs in physics_run_weekly_test (run
// 225).
TEST(PhysicsRun, ATakeWhileAnotherArmHoldsARailOnV8) {
  std::string error;
  const std::optional<std::string> name = ReferenceLayout(VersionsPath(), &error);
  ASSERT_TRUE(name.has_value()) << error;
  const std::optional<Plan> chosen_plan =
      PlanFromJson(ReadText(Env("PLAN_DIR", "rover_cell/plans") + "/" + *name + ".json"), &error);
  ASSERT_TRUE(chosen_plan.has_value()) << error;
  std::string chosen_holder;
  if (RailHeldTake(*chosen_plan, &chosen_holder) >= 0) {
    GTEST_SKIP() << *name
                 << " has such a take: TheChosenLayoutsModuleIsCarriedAndSetAsRecorded runs it";
  }
  const std::string held_path =
      Env("LAYOUT_DIR", "rover_cell/layouts") + "/rover_cell_v13_r12.json";
  const std::string held_plan_path = "layout/testdata/rover_cell_v13_r12.json";
  const std::optional<Layout> held_layout = LoadLayout(held_path, &error);
  ASSERT_TRUE(held_layout.has_value()) << error;
  const std::optional<Plan> held_plan = PlanFromJson(ReadText(held_plan_path), &error);
  ASSERT_TRUE(held_plan.has_value()) << error;
  const std::unique_ptr<PhysicsWorld> held_world = WorldOf(*held_layout, held_path, &error);
  ASSERT_TRUE(held_world != nullptr) << error;
  std::string holder;
  const int take = RailHeldTake(*held_plan, &holder);
  ASSERT_GE(take, 0) << "no take starts while another arm holds a rail";
  std::printf("%s: take %d starts while %s holds a rail\n", held_layout->name.c_str(), take,
              holder.c_str());
  PhysicsOptions options;
  options.take = take;
  const PhysicsResult held =
      RunPhysics(*held_layout, *held_plan, *held_world, ModelPaths::FromEnvironment(), options,
                 Sha256OfFile(held_path), Sha256OfFile(held_plan_path));
  ASSERT_TRUE(held.ok) << held.error;
  std::printf("take %d, a rail held by %s:\n%s", take, holder.c_str(), PhysicsText(held).c_str());
  ASSERT_EQ(held.record.takes.size(), 1u);
  for (const PhysicsStep& s : held.record.takes.front().steps) {
    EXPECT_TRUE(s.counted) << "step " << s.number << ": least clearance " << s.least_clearance_m;
  }
}

// The chosen layout's first rail set (run 074): the rail is carried at the
// gripper, let go on the tube and comes to rest there, it counts by the
// rail gate, and its figures are the committed record's once one is
// committed (rover_cell/physics/ holds none since the retired v25's).
TEST(PhysicsRun, TheChosenLayoutsFirstRailIsCarriedAndSetAsRecorded) {
  std::string error;
  const std::optional<std::string> name = ReferenceLayout(VersionsPath(), &error);
  ASSERT_TRUE(name.has_value()) << error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + *name + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + *name + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const std::unique_ptr<PhysicsWorld> world = WorldOf(*layout, layout_path, &error);
  ASSERT_TRUE(world != nullptr) << error;
  const std::vector<int> rails = BayRails(world->report, &error);
  if (rails.empty()) GTEST_SKIP() << "the chosen layout's module arm sets no rail";
  PhysicsOptions options;
  options.rail = rails.front();
  const PhysicsResult r = RunPhysics(*layout, *plan, *world, ModelPaths::FromEnvironment(), options,
                                     Sha256OfFile(layout_path), Sha256OfFile(plan_path));
  ASSERT_TRUE(r.ok) << r.error;
  std::printf("%s", PhysicsText(r).c_str());
  EXPECT_GE(r.rail_tube_contacts, 1);
  EXPECT_LT(r.rail_speed_mm_s, 1.0);
  ASSERT_TRUE(r.record.takes.empty());
  ASSERT_EQ(r.record.rails.size(), 1u);
  const PhysicsRailSet& run = r.record.rails.front();
  EXPECT_TRUE(run.step.counted);
  EXPECT_TRUE(CheckPhysicsRecord(r.record, *plan, Sha256OfFile(plan_path)).empty());

  const std::string record_path = Env("PHYSICS_DIR", "rover_cell/physics") + "/" + *name + ".json";
  const std::string text = ReadText(record_path);
  if (text.empty()) {
    GTEST_SKIP() << record_path << " is not committed yet";
  }
  const std::optional<PhysicsRecord> committed = PhysicsRecordFromJson(text, &error);
  ASSERT_TRUE(committed.has_value()) << error;
  // A record made while BayRails gave no rail for this layout (before run
  // 187's fallback to every arm's rail sets) carries none to compare.
  if (committed->rails.empty()) GTEST_SKIP() << record_path << " carries no rail set";
  const PhysicsRailSet* kept = nullptr;
  for (const PhysicsRailSet& s : committed->rails) {
    if (s.rail == run.rail) kept = &s;
  }
  ASSERT_NE(kept, nullptr) << "the record holds no set of rail " << run.rail;
  EXPECT_EQ(kept->step.number, run.step.number);
  EXPECT_EQ(kept->step.counted, run.step.counted);
  EXPECT_NEAR(kept->step.least_clearance_m, run.step.least_clearance_m, 1e-4);
  for (int j = 0; j < 7; ++j) EXPECT_NEAR(kept->torque_ratio[j], run.torque_ratio[j], 0.01);
  EXPECT_NEAR(kept->pose.across_mm, run.pose.across_mm, 0.05);
  EXPECT_NEAR(kept->pose.along_mm, run.pose.along_mm, 0.05);
  EXPECT_NEAR(kept->pose.round_deg, run.pose.round_deg, 0.005);
  EXPECT_NEAR(kept->pose.yaw_deg, run.pose.yaw_deg, 0.005);
}

// Task 428 (AC3): the rail station holds each rail level and at its place
// inside its tab's play, and turns it round the tube only by what its hole
// lies beyond that; physics releases the rail so held. Each case runs the
// chosen layout's first rail set with the hold its hole gives (held by its
// strap at the release on a rails_held line, as the fault count runs it) and
// fails when the rail comes to rest turned round the tube outside that rule
// (by more than kRailHoldToleranceDeg), or not seated on the tube.
// SBA_RAIL_HOLD_LAYOUT and SBA_RAIL_HOLD_RAIL name another layout and rail.
TEST(PhysicsRun, TheChosenLayoutsRailIsReleasedAsTheStationHoldsIt) {
  std::string error;
  // The chosen line (its rail arms hold each rail until its strap's bolt is
  // run), or the layout an environment names.
  std::optional<std::string> name = ChosenLayout(VersionsPath(), &error);
  if (const char* named = std::getenv("SBA_RAIL_HOLD_LAYOUT"); named != nullptr && named[0] != '\0')
    name = named;
  ASSERT_TRUE(name.has_value()) << error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + *name + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + *name + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const std::unique_ptr<PhysicsWorld> world = WorldOf(*layout, layout_path, &error);
  ASSERT_TRUE(world != nullptr) << error;
  const std::vector<int> rails = BayRails(world->report, &error);
  if (rails.empty()) GTEST_SKIP() << "the chosen layout's module arm sets no rail";
  struct Case {
    RailHoldPolicy policy;
    double round_mm, along_mm;
  };
  // Inside the play less what the look keeps (level), beyond it either way,
  // a class 1 hole's 2 mm, and the station before task 428 (follow).
  const std::vector<Case> cases = {{RailHoldPolicy::kLevel, 0.0, 0.0},
                                   {RailHoldPolicy::kLevel, 0.45, 0.8},
                                   {RailHoldPolicy::kLevel, 1.30, 0.0},
                                   {RailHoldPolicy::kLevel, -2.00, -2.0},
                                   {RailHoldPolicy::kFollow, 1.00, 1.0}};
  for (const Case& c : cases) {
    RailHoldRule rule;
    rule.policy = c.policy;
    const RailHold hold = HoldRail(rule, c.round_mm, c.along_mm);
    PhysicsOptions options;
    options.rail = std::getenv("SBA_RAIL_HOLD_RAIL") ? std::atoi(std::getenv("SBA_RAIL_HOLD_RAIL"))
                                                     : rails.front();
    options.rail_round = hold.round_rad;
    options.rail_along_m = hold.along_mm * 1e-3;
    options.strap_holds_rail = RailsHeld(*layout);
    const PhysicsResult r = RunPhysics(*layout, *plan, *world, ModelPaths::FromEnvironment(),
                                       options, Sha256OfFile(layout_path), Sha256OfFile(plan_path));
    ASSERT_TRUE(r.ok) << r.error;
    std::printf(
        "%s hole %.2f round, %.2f along: held %.4f deg, %.3f mm; released %.4f deg, %.3f mm\n",
        RailHoldName(c.policy).c_str(), c.round_mm, c.along_mm, hold.round_rad * 180.0 / M_PI,
        hold.along_mm, r.rail_pose.round_deg, r.rail_pose.along_mm);
    std::string why;
    EXPECT_TRUE(
        ReleasedAsHeld(rule, c.round_mm, r.rail_pose.round_deg, kRailHoldToleranceDeg, &why))
        << why;
    EXPECT_NEAR(r.rail_pose.along_mm, hold.along_mm, 0.05);
    EXPECT_GE(r.rail_tube_contacts, 1);
    EXPECT_LT(r.rail_speed_mm_s, 1.0);
    // Turned with its rail, the arm's tool keeps its clearance: no collision.
    for (const PhysicsFigures& f : r.steps) EXPECT_GE(f.clearance_m, 0.0) << f.clearance_pair;
  }
}

}  // namespace
}  // namespace cell::layout
