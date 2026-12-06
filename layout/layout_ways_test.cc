// first_rail_early and ways_when_clear (layout/layout_ways.h, run 222): the
// fields read and refused, the rules' steps, ClearWays refusing a way while an
// arm stands in it, and a plan the planner made with both fields on v41's
// rover_cell_v13 (layout/testdata/rover_cell_v13_r12.json, seed 1, three bays
// of 9; docs/rover-cell-transfer-rules/) verified with them, refused without
// each, refused tampered, and walked by the critical chain.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_check.h"
#include "layout/layout_critical.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_ways.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

std::string LayoutPath(const std::string& name) {
  return Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

// v41's layout at 9, its checker's report, and the plan made with both
// fields; loaded once.
struct Loaded {
  std::string error;
  Layout layout;  // rover_cell_v13 as committed.
  CheckReport report;
  Plan plan;      // Of rover_cell_v13_r12.
};

const Loaded& TheLoaded() {
  static const Loaded* loaded = [] {
    auto* l = new Loaded;
    const std::string path = LayoutPath("rover_cell_v13");
    std::optional<Layout> layout = LoadLayout(path, &l->error);
    if (!layout) return l;
    l->layout = *layout;
    std::optional<CheckReport> report = CheckReportOf(
        l->layout, Sha256OfFile(path), ModelPaths::FromEnvironment(), ReportDir(), &l->error);
    if (!report) return l;
    l->report = *report;
    std::optional<Plan> plan =
        PlanFromJson(ReadFile("layout/testdata/rover_cell_v13_r12.json"), &l->error);
    if (!plan) return l;
    l->plan = *plan;
    return l;
  }();
  return *loaded;
}

#define NEED_LOADED()                      \
  const Loaded& c = TheLoaded();           \
  if (!c.error.empty()) FAIL() << c.error;

// rover_cell_v13 with the fields, named as the plan's layout.
Layout With(const Layout& base, bool rail, bool clear) {
  Layout l = base;
  l.name = "rover_cell_v13_r12";
  l.first_rail_early = rail;
  l.ways_when_clear = clear;
  return l;
}

VerifyReport Verify(const Loaded& c, const Layout& layout, const Plan& plan) {
  return VerifyPlanWithReport(layout, ModelPaths::FromEnvironment(), plan,
                              plan.layout_sha256, c.report);
}

std::string Faults(const VerifyReport& r) {
  std::string s;
  for (const std::string& f : r.faults) s += "  " + f + "\n";
  return s;
}

bool AnyFault(const VerifyReport& r, const std::string& part) {
  for (const std::string& f : r.faults) {
    if (f.find(part) != std::string::npos) return true;
  }
  return false;
}

TEST(Fields, ReadAndRefused) {
  const std::string dir = Env("TEST_TMPDIR", "/tmp");
  nlohmann::json j = nlohmann::json::parse(ReadFile(LayoutPath("rover_cell_v13")));
  std::string error;
  {
    const std::optional<Layout> plain = LoadLayout(LayoutPath("rover_cell_v13"), &error);
    ASSERT_TRUE(plain) << error;
    EXPECT_FALSE(plain->first_rail_early);
    EXPECT_FALSE(plain->ways_when_clear);
  }
  j["first_rail_early"] = true;
  j["ways_when_clear"] = true;
  j["name"] = "both";
  std::ofstream(dir + "/both.json") << j.dump();
  const std::optional<Layout> both = LoadLayout(dir + "/both.json", &error);
  ASSERT_TRUE(both) << error;
  EXPECT_TRUE(both->first_rail_early);
  EXPECT_TRUE(both->ways_when_clear);
  j["ways_when_clear"] = "yes";
  j["name"] = "bad";
  std::ofstream(dir + "/bad.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/bad.json", &error));
  EXPECT_NE(error.find("ways_when_clear"), std::string::npos) << error;
}

TEST(Rules, TheFirstRailOfEachStageAndTheWayBack) {
  NEED_LOADED();
  const Layout on = With(c.layout, true, true);
  std::vector<std::string> early;
  int back = 0;
  for (const BayStep& s : c.report.steps) {
    EXPECT_FALSE(FirstRailEarly(c.layout, c.report.steps, s)) << s.what;
    EXPECT_FALSE(BackThroughWay(c.layout, s)) << s.what;
    if (FirstRailEarly(on, c.report.steps, s)) early.push_back(s.what);
    back += BackThroughWay(on, s) ? 1 : 0;
    EXPECT_EQ(BackThroughWay(on, s), s.kind == "to_wait") << s.what;
  }
  // Stages 1, 2 and 3 of v13 open with rails 0, 5 and 8 (run 221 sets 4 and 7 a stage early).
  EXPECT_EQ(early, (std::vector<std::string>{"take rail 0", "take rail 5", "take rail 8"}));
  EXPECT_GT(back, 5);
}

// ClearWays never starts a way while an arm of `back` stands where a
// swage puts it (its tool at a hole of a module on the tube), and starts it
// at once when no arm is on its way.
TEST(ClearWays, RefusesAWayWhileAnArmIsAtTheBay) {
  NEED_LOADED();
  const Layout on = With(c.layout, true, true);
  std::string error;
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(on, ModelPaths::FromEnvironment(), c.report.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;
  const int arm = scene->ArmIndex("pin_arm_b");
  ASSERT_GE(arm, 0);
  // pin_arm_b's pose in the middle of its first swage of the plan.
  const PlanPlayer player(*scene, c.report, c.plan);
  double at = -1.0;
  const int n = static_cast<int>(c.report.steps.size());
  for (const ArmPlan& ap : c.plan.arms) {
    if (ap.name != "pin_arm_b") continue;
    for (const Segment& s : ap.segments) {
      if (s.kind != "work" || at >= 0.0 || BayOfStep(s.step, n) != 0) continue;
      for (const BayStep& st : c.report.steps) {
        if (st.number == s.step && st.kind == "swage") at = 0.5 * (s.t0 + s.t1);
      }
    }
  }
  ASSERT_GT(at, 0.0);
  const WorldAt work = player.At(at);
  const std::vector<MovingGeom> set = scene->Moving(arm, work.arms[arm].tool, "");
  auto pose = [&](int a, double t, mjData* d) -> const std::vector<MovingGeom>& {
    ArmPose p;
    const SceneArm& sa = scene->arm(a);
    for (int j = 0; j < 6; ++j) p.q[j] = t < 1.0 ? work.arms[a].config[j] : sa.wait[j];
    p.track = t < 1.0 ? work.arms[a].config[6] : sa.wait_track;
    scene->SetPose(d, a, p);
    return set;
  };
  Built built;
  for (int r = 0; r < 4; ++r) built.rails.push_back(r);
  for (int m = 0; m < 3; ++m) built.modules.push_back(m);
  ClearWays ways(on, *scene, c.plan.figures, 0.0);
  const double T = ways.Start(0, built, 0.0, 3.0, {{arm, 0.0, 3.0}}, pose);
  EXPECT_GE(T, 1.0 - 1e-9);
  EXPECT_LE(T, 3.0);
  EXPECT_DOUBLE_EQ(ways.Start(0, built, 0.5, 3.0, {}, pose), 3.0);
  // Out: every arm home by the bay_out's end.
  EXPECT_GE(ways.Start(-1, built, 0.0, 10.0, {{arm, 9.0, 10.0}}, pose),
            10.0 - on.bay_out.time_s - 1e-9);
}

TEST(Planned, BothFieldsPassTheVerifier) {
  NEED_LOADED();
  ASSERT_TRUE(c.plan.complete);
  const VerifyReport r = Verify(c, With(c.layout, true, true), c.plan);
  EXPECT_TRUE(r.ok) << Faults(r);
  EXPECT_TRUE(r.faults.empty()) << Faults(r);
  EXPECT_NE(r.ways_least.find("held"), std::string::npos) << r.ways_least;
  EXPECT_GE(r.least_clearance_m, c.plan.figures.clearance_m - 1e-4);
  // The plan uses both: a first rail take starts during a transfer, and a
  // to_wait move runs into one.
  bool rail = false, back = false;
  const int n = static_cast<int>(c.report.steps.size());
  for (const BayEvent& e : c.plan.events) {
    if (e.kind != "transfer") continue;
    for (const ArmPlan& ap : c.plan.arms) {
      for (const Segment& s : ap.segments) {
        if (s.kind == "wait" || s.t1 <= e.t0 + 1e-6 || s.t0 >= e.t1 - 1e-6) continue;
        const BayStep& st = c.report.steps[StepOfBay(s.step, n) - 1];
        rail = rail || st.kind == "rail_take";
        back = back || st.kind == "to_wait";
      }
    }
  }
  EXPECT_TRUE(rail);
  EXPECT_TRUE(back);
}

TEST(Refused, WithoutFirstRailEarly) {
  NEED_LOADED();
  const VerifyReport r = Verify(c, With(c.layout, false, true), c.plan);
  EXPECT_FALSE(r.ok);
  EXPECT_TRUE(AnyFault(r, "arm module_arm")) << Faults(r);
}

TEST(Refused, WithoutWaysWhenClear) {
  NEED_LOADED();
  const VerifyReport r = Verify(c, With(c.layout, true, false), c.plan);
  EXPECT_FALSE(r.ok);
  EXPECT_TRUE(AnyFault(r, "back to wait") || AnyFault(r, "not at its wait pose")) << Faults(r);
}

// A transfer put off by a second: the first rail take now starts before it.
TEST(Refused, ARailTakenBeforeItsTransferStarts) {
  NEED_LOADED();
  Plan p = c.plan;
  bool moved = false;
  for (BayEvent& e : p.events) {
    if (e.kind == "transfer" && e.bay == 0 && e.to_stage == 2) {
      e.t0 += 1.0;
      e.t1 += 1.0;
      moved = true;
    }
  }
  ASSERT_TRUE(moved);
  const VerifyReport r = Verify(c, With(c.layout, true, true), p);
  EXPECT_FALSE(r.ok);
  EXPECT_TRUE(AnyFault(r, "before the transfer to stage 2 starts")) << Faults(r);
}

TEST(Chain, NamesTheNewWaits) {
  NEED_LOADED();
  const Layout on = With(c.layout, true, true);
  std::string error;
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(on, ModelPaths::FromEnvironment(), c.report.joint_margin_deg, &error);
  ASSERT_TRUE(scene) << error;
  const PlanPlayer player(*scene, c.report, c.plan);
  const std::vector<CriticalChain> chains = CriticalChains(on, c.report, *scene, player, &error);
  ASSERT_EQ(chains.size(), 3u) << error;
  std::string all;
  for (const CriticalChain& ch : chains) {
    double at = ch.from_s;
    for (const ChainLink& l : ch.links) {
      EXPECT_NEAR(l.start - l.wait_s, at, 1e-6) << l.what;
      at = l.end;
      all += l.text + "\n";
    }
    EXPECT_NEAR(at, ch.to_s, 1e-6);
  }
  // On v13 the chains run through the clear ways, not the early rail takes.
  EXPECT_NE(all.find("(ways_when_clear)"), std::string::npos) << all;
}

}  // namespace
}  // namespace cell::layout
