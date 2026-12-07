// Process seconds and the critical path (layout/scorecard_process.h, task
// 205 R4): the walk on a small plan made by hand whose path can be read, with
// a wait and a "for X to pass" wait; run 198's figures on the chosen layout's
// two types; a work row marked measured moves its seconds from assumed to
// backed; a basis word that is not one of the three fails the layout's load.

#include <cstdlib>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_plan.h"
#include "layout/scorecard_process.h"

namespace cell::layout {
namespace {

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
}

Segment Seg(const std::string& kind, int step, double t0, double t1,
            const std::string& reason = "") {
  Segment s;
  s.kind = kind;
  s.step = step;
  s.t0 = t0;
  s.t1 = t1;
  s.reason = reason;
  return s;
}

BayEvent Ev(const std::string& kind, int step, double t0, double t1, int bay) {
  BayEvent e;
  e.kind = kind;
  e.step = step;
  e.t0 = t0;
  e.t1 = t1;
  e.bay = bay;
  return e;
}

StepTime St(int number, const std::string& what, const std::string& arm, int bay) {
  StepTime s;
  s.number = number;
  s.what = what;
  s.arm = arm;
  s.bay = bay;
  return s;
}

Work Row(const std::string& kind, const std::string& arm, const std::string& basis) {
  Work w;
  w.kind = kind;
  w.arm = arm;
  w.points = "all";
  w.basis = basis;
  return w;
}

// Two arms and the rover, one bay and the next bay's tube_in at 13 s:
//
//   rover  tube_in 0-1, clamp 1-3; bay_out 13-14 and bay 1's tube_in 13-14
//   a      waits 0-3 for the tube; take rail 0: move 3-4, work 4-6,
//          retreat 6-7; waits 7-9.5 "for b to pass"; pin 0/0: move 9.5-10.5,
//          work 10.5-12.5, retreat 12.5-13
//   b      waits 0-7 for a's take rail 0 (its end released it); locate 0/0:
//          move 7-8, work 8-11, retreat 11-12; a distraction 12-12.8
//
// The path, walked back from 13: a's retreat, work and move of the pin; at
// 9.5 nothing ends and a waited for b to pass, so b's locate work from 8 to
// 9.5 (1.5 of its 3 s); b's move 7-8; b's wait ends at 7, so a's retreat
// that ended at 7, then a's work and move of the take; the clamp at 3, the
// tube_in at 1.
Plan HandPlan() {
  Plan p;
  p.bays = 2;
  ArmPlan a, b;
  a.name = "a";
  a.segments = {Seg("wait", 3, 0, 3, "for the tube to come in and be clamped"),
                Seg("move", 3, 3, 4),
                Seg("work", 3, 4, 6),
                Seg("retreat", 3, 6, 7),
                Seg("wait", 5, 7, 9.5, "for b to pass: a_tool to b_link_5"),
                Seg("move", 5, 9.5, 10.5),
                Seg("work", 5, 10.5, 12.5),
                Seg("retreat", 5, 12.5, 13)};
  b.name = "b";
  b.segments = {Seg("wait", 4, 0, 7, "for step 3 (take rail 0) by a"),
                Seg("move", 4, 7, 8),
                Seg("work", 4, 8, 11),
                Seg("retreat", 4, 11, 12),
                Seg("move", 6, 12, 12.8)};
  p.arms = {a, b};
  p.events = {Ev("tube_in", 1, 0, 1, 0), Ev("clamp", 2, 1, 3, 0), Ev("release", 7, 13, 13, 0),
              Ev("bay_out", 8, 13, 14, 0), Ev("tube_in", 9, 13, 14, 1)};
  p.steps = {St(1, "tube in", "", 0),       St(2, "clamp", "", 0),
             St(3, "take rail 0", "a", 0),  St(4, "locate 0/0", "b", 0),
             St(5, "pin 0/0", "a", 0),      St(6, "back to wait", "b", 0),
             St(7, "release", "", 0),       St(8, "bay out", "", 0),
             St(9, "tube in", "", 1)};
  return p;
}

Layout HandLayout(const std::string& locate_basis) {
  Layout l;
  l.work = {Row("rail_take", "a", "ours"), Row("locate", "b", locate_basis),
            Row("pin", "a", "ours")};
  return l;
}

TEST(CriticalPath, WalksTheHandPlanThroughAWaitAndAPass) {
  std::string error;
  const auto path = CriticalPath(HandPlan(), 0, &error);
  ASSERT_TRUE(path.has_value()) << error;
  struct Want {
    const char* resource;
    const char* kind;
    double t0, t1;
    bool pass;
  };
  const std::vector<Want> want = {
      {"rover", "tube_in", 0, 1, false}, {"rover", "clamp", 1, 3, false},
      {"a", "move", 3, 4, false},        {"a", "work", 4, 6, false},
      {"a", "retreat", 6, 7, false},     {"b", "move", 7, 8, false},
      {"b", "work", 8, 9.5, true},       {"a", "move", 9.5, 10.5, false},
      {"a", "work", 10.5, 12.5, false},  {"a", "retreat", 12.5, 13, false}};
  ASSERT_EQ(path->size(), want.size());
  for (size_t i = 0; i < want.size(); ++i) {
    EXPECT_EQ((*path)[i].resource, want[i].resource) << i;
    EXPECT_EQ((*path)[i].kind, want[i].kind) << i;
    EXPECT_DOUBLE_EQ((*path)[i].t0, want[i].t0) << i;
    EXPECT_DOUBLE_EQ((*path)[i].t1, want[i].t1) << i;
    EXPECT_EQ((*path)[i].pass, want[i].pass) << i;
  }
}

TEST(ProcessSeconds, OfTheHandPlan) {
  std::string error;
  auto p = ComputeProcessSeconds(HandLayout("ours"), HandPlan(), 0, &error);
  ASSERT_TRUE(p.has_value()) << error;
  EXPECT_DOUBLE_EQ(p->span_s, 13.0);
  EXPECT_EQ(p->pass_links, 1);
  // All: clamp 2 + take 2 + locate 3 + pin 2; critical: locate 1.5 of 3.
  EXPECT_DOUBLE_EQ(p->all_s, 9.0);
  EXPECT_DOUBLE_EQ(p->critical_s, 7.5);
  EXPECT_DOUBLE_EQ(p->all_assumed_s, 9.0);
  EXPECT_DOUBLE_EQ(p->critical_backed_s, 0.0);
  ASSERT_EQ(p->kinds.size(), 4u);
  EXPECT_EQ(p->kinds[0].kind, "rail_take");
  EXPECT_EQ(p->kinds[1].kind, "locate");
  EXPECT_DOUBLE_EQ(p->kinds[1].critical_s, 1.5);
  EXPECT_EQ(p->kinds[3].kind, "clamp");

  // The locate row measured: its seconds move from assumed to backed.
  p = ComputeProcessSeconds(HandLayout("measured"), HandPlan(), 0, &error);
  ASSERT_TRUE(p.has_value()) << error;
  EXPECT_DOUBLE_EQ(p->all_backed_s, 3.0);
  EXPECT_DOUBLE_EQ(p->all_assumed_s, 6.0);
  EXPECT_DOUBLE_EQ(p->critical_backed_s, 1.5);
  EXPECT_DOUBLE_EQ(p->critical_assumed_s, 6.0);
}

TEST(CriticalPath, StopsWhereNothingEndsAndNamesThePoint) {
  Plan p = HandPlan();
  p.arms[0].segments[4].reason = "hold";  // No longer "for b to pass".
  std::string error;
  EXPECT_FALSE(CriticalPath(p, 0, &error).has_value());
  EXPECT_NE(error.find("stops at 9.500000 s"), std::string::npos) << error;
}

// ways_when_clear (task 248): the bay goes out, and the next tube comes in, at
// 12.4 while b is still going back to wait (12-12.8): the path runs through
// b's way back to 12.4, then b's locate, then a's take as before.
TEST(CriticalPath, WalksAWayStartedWhileAnArmGoesBackToWait) {
  Plan p = HandPlan();
  for (BayEvent& e : p.events) {
    if (e.t0 == 13) e.t0 = 12.4;
    if (e.kind == "release") e.t1 = 12.4;
  }
  std::string error;
  const auto path = CriticalPath(p, 0, &error);
  ASSERT_TRUE(path.has_value()) << error;
  ASSERT_EQ(path->size(), 9u);
  EXPECT_EQ(path->back().resource, "b");
  EXPECT_EQ(path->back().kind, "move");
  EXPECT_DOUBLE_EQ(path->back().t0, 12.0);
  EXPECT_DOUBLE_EQ(path->back().t1, 12.4);
  EXPECT_TRUE(path->back().pass);
  EXPECT_EQ((*path)[7].kind, "retreat");
  EXPECT_EQ((*path)[5].resource, "b");
  EXPECT_DOUBLE_EQ((*path)[5].t0, 7.0);
  // Without the back-to-wait step there is nothing to walk to.
  p.steps[5].what = "move away";
  EXPECT_FALSE(CriticalPath(p, 0, &error).has_value());
  EXPECT_NE(error.find("stops at 12.400000 s"), std::string::npos) << error;
}

std::optional<Layout> Load(const std::string& name, std::string* error) {
  return LoadLayout(Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", error);
}

std::optional<Plan> PlanOf(const std::string& name) {
  std::string error;
  auto plan = PlanFromJson(ReadFile(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json"),
                           &error);
  EXPECT_TRUE(plan.has_value()) << name << ": " << error;
  return plan;
}

// Run 198's count by hand on rover_cell_v8 (v34) at 27bbd50 (task 205 R3), and
// v35's (rover_cell_v8_ta, take_ahead, run 192): the same process seconds, and 6 s
// fewer on the path at either size, three module takes taken ahead of the path.
TEST(ProcessSeconds, OfV34Are198sAndOfV35) {
  struct Case {
    const char* name;
    double all_s, critical_s;
  };
  for (const Case& c : {Case{"rover_cell_v8", 456.0, 213.073}, Case{"rover_cell_v8_m8", 408.0, 196.035},
                      Case{"rover_cell_v8_ta", 456.0, 207.094}, Case{"rover_cell_v8_ta_m8", 408.0, 190.035}}) {
    std::string error;
    const auto layout = Load(c.name, &error);
    ASSERT_TRUE(layout.has_value()) << error;
    const auto plan = PlanOf(c.name);
    ASSERT_TRUE(plan.has_value());
    const auto p = ComputeProcessSeconds(*layout, *plan, 0, &error);
    ASSERT_TRUE(p.has_value()) << error;
    EXPECT_NEAR(p->all_s, c.all_s, 0.0005) << c.name;
    EXPECT_NEAR(p->critical_s, c.critical_s, 0.0005) << c.name;
    EXPECT_DOUBLE_EQ(p->all_assumed_s, p->all_s) << c.name;
    EXPECT_DOUBLE_EQ(p->critical_assumed_s, p->critical_s) << c.name;
    EXPECT_EQ(p->pass_links, 6) << c.name;
  }
}

// rover_cell_v8 with its swage rows' basis set to `word`, loaded from a copy.
std::optional<Layout> V8WithSwage(const std::string& word, std::string* error, int* row) {
  nlohmann::ordered_json j = nlohmann::ordered_json::parse(
      ReadFile(Dir("LAYOUT_DIR", "rover_cell/layouts") + "/rover_cell_v8.json"));
  *row = -1;
  for (size_t i = 0; i < j.at("work").size(); ++i) {
    if (j["work"][i]["kind"] == "swage") {
      j["work"][i]["basis"] = word;
      if (*row < 0) *row = static_cast<int>(i);
    }
  }
  const std::string path = Dir("TEST_TMPDIR", "/tmp") + "/rover_cell_v8.json";
  std::ofstream(path) << j.dump(2);
  return LoadLayout(path, error);
}

TEST(ProcessSeconds, AMeasuredRowMovesItsSecondsToBacked) {
  std::string error;
  int row = 0;
  const auto base = Load("rover_cell_v8", &error);
  ASSERT_TRUE(base.has_value()) << error;
  const auto measured = V8WithSwage("measured", &error, &row);
  ASSERT_TRUE(measured.has_value()) << error;
  const auto plan = PlanOf("rover_cell_v8");
  ASSERT_TRUE(plan.has_value());
  const auto before = ComputeProcessSeconds(*base, *plan, 0, &error);
  const auto after = ComputeProcessSeconds(*measured, *plan, 0, &error);
  ASSERT_TRUE(before.has_value() && after.has_value()) << error;
  double swage_all = 0.0, swage_critical = 0.0;
  for (const ProcessKind& k : after->kinds) {
    if (k.kind != "swage") continue;
    EXPECT_TRUE(k.backed);
    EXPECT_EQ(k.basis, "measured");
    swage_all = k.all_s;
    swage_critical = k.critical_s;
  }
  EXPECT_NEAR(swage_all, 108.0, 1e-6);
  EXPECT_GT(swage_critical, 30.0);
  EXPECT_NEAR(after->all_s, before->all_s, 1e-6);
  EXPECT_NEAR(after->critical_s, before->critical_s, 1e-6);
  EXPECT_NEAR(after->all_backed_s, swage_all, 1e-6);
  EXPECT_NEAR(after->all_assumed_s, before->all_assumed_s - swage_all, 1e-6);
  EXPECT_NEAR(after->critical_backed_s, swage_critical, 1e-6);
  EXPECT_NEAR(after->critical_assumed_s, before->critical_assumed_s - swage_critical, 1e-6);
}

TEST(ProcessBasis, AnUnknownWordFailsTheLayoutWithItsRow) {
  std::string error;
  int row = 0;
  EXPECT_FALSE(V8WithSwage("estimated", &error, &row).has_value());
  EXPECT_NE(error.find("work[" + std::to_string(row) + "].basis"), std::string::npos) << error;
  EXPECT_NE(error.find("swage of pin_arm_a"), std::string::npos) << error;
  EXPECT_NE(error.find("\"estimated\""), std::string::npos) << error;
  EXPECT_TRUE(V8WithSwage("vendor_fed", &error, &row).has_value()) << error;
}

}  // namespace
}  // namespace cell::layout
