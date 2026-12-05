// A mixed run of bays (run 206; layout/layout_bays.h, PlanBays; layout/
// layout_plan.h, BayRun): bays of 9 and 8 modules back to back on one cell,
// rover_cell_v8_ta and its twin rover_cell_v8_ta_m8. PlanBays plans a short
// mixed sequence with each bay's own layout and report, here with a planner
// of one bay that times the report's steps one after another (the real one
// takes minutes a bay: //layout:plan_layout --bays 9,9,9,8,8,8,9); each bay
// holds its own count in its steps, its takes go on along the pallet, and
// the changeover of a run whose bays do not depend on the bay before is 0.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"

namespace cell::layout {
namespace {

Layout Load(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  const std::string path =
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
  std::string error;
  std::optional<Layout> layout = LoadLayout(path, &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout ? *layout : Layout{};
}

BayStep Step(int number, const std::string& kind, int index, const std::string& arm) {
  BayStep s;
  s.number = number;
  s.kind = kind;
  s.index = index;
  s.arm = arm;
  s.what = kind + " " + std::to_string(index);
  return s;
}

// A checker's report of a bay of `modules` modules, as far as the run needs
// it: the bay's events and, for each module, its take and its set.
CheckReport ReportOf(int modules) {
  CheckReport r;
  r.pass = true;
  int n = 0;
  r.steps.push_back(Step(++n, "tube_in", -1, ""));
  r.steps.push_back(Step(++n, "clamp", -1, ""));
  for (int m = 0; m < modules; ++m) {
    r.steps.push_back(Step(++n, "module_take", m, "module_arm_a"));
    r.steps.push_back(Step(++n, "module_set", m, "module_arm_a"));
  }
  r.steps.push_back(Step(++n, "release", -1, ""));
  r.steps.push_back(Step(++n, "bay_out", -1, ""));
  return r;
}

// The planner of one bay: the report's steps one after another from the
// clamp's end, a second each, the events their layout's seconds.
struct Planned {
  int modules = 0, taken = 0;
};
PlanResult PlanInTurn(const Layout& layout, const CheckReport& report, std::vector<Planned>* log,
                      const BayClock& clock) {
  log->push_back({BayModules(layout), clock.taken});
  PlanResult r;
  Plan& p = r.plan;
  p.layout = layout.name;
  p.complete = true;
  for (const ArmUse& a : layout.arms) p.arms.push_back({a.name, {}});
  double t = 0.0;
  for (const BayStep& s : report.steps) {
    double span = 1.0;
    if (s.kind == "tube_in") span = layout.tube_in.time_s;
    if (s.kind == "clamp") span = layout.holder.clamp_s;
    if (s.kind == "release") span = layout.holder.release_s;
    if (s.kind == "bay_out") span = layout.bay_out.time_s;
    if (s.arm.empty()) p.events.push_back({s.kind, s.number, t, t + span, 0});
    p.steps.push_back({s.number, s.what, s.arm, t, t + span, 0});
    t += span;
  }
  p.bay_planned_s = t;
  return r;
}

TEST(MixedRun, EachBayIsPlannedWithItsOwnCountAndTheTakesGoOn) {
  const Layout nine = Load("rover_cell_v8_ta");
  const Layout eight = Load("rover_cell_v8_ta_m8");
  ASSERT_EQ(BayModules(nine), 9);
  ASSERT_EQ(BayModules(eight), 8);
  PlanOptions options;
  options.bay_modules = {9, 9, 8, 8, 9};  // 9 to 8 and 8 to 9, each after a steady bay.
  options.bays = 5;
  std::vector<CheckReport> reports = {ReportOf(9), ReportOf(8)};
  std::vector<Planned> log;
  const PlanResult r = PlanBays(
      nine, &eight, ModelPaths::FromEnvironment(), options,
      [&](int, const Layout& layout, const CheckReport& report, const BayClock& clock) {
        return PlanInTurn(layout, report, &log, clock);
      },
      &reports);
  ASSERT_TRUE(r.plan.complete) << (r.faults.empty() ? "" : r.faults.front());
  ASSERT_EQ(r.plan.bays, 5);
  // Each bay was planned with the layout of its count, its takes after the
  // bays before's on the pallets (36 modules: 9 + 9 + 8 + 8 = 34 fit).
  ASSERT_EQ(log.size(), 5u);
  const std::vector<int> taken = {0, 9, 18, 26, 34};
  for (size_t b = 0; b < log.size(); ++b) {
    EXPECT_EQ(log[b].modules, options.bay_modules[b]) << "bay " << b;
    EXPECT_EQ(log[b].taken, b + 1 < log.size() ? taken[b] : 0)
        << "bay " << b << ": 34 + 9 > 36, a full set of pallets";
  }
  // Each bay's steps: numbered from b * 22 (the most steps of a bay, the
  // 9's: 2 + 2 * 9 + 2), its own count of sets and takes.
  const int stride = static_cast<int>(reports[0].steps.size());
  std::map<int, int> sets, takes, steps;
  for (const StepTime& s : r.plan.steps) {
    EXPECT_EQ(BayOfStep(s.number, stride), s.bay) << s.number;
    ++steps[s.bay];
    sets[s.bay] += s.what.rfind("module_set", 0) == 0 ? 1 : 0;
    takes[s.bay] += s.what.rfind("module_take", 0) == 0 ? 1 : 0;
  }
  for (int b = 0; b < 5; ++b) {
    const int m = options.bay_modules[b];
    EXPECT_EQ(sets[b], m) << "bay " << b;
    EXPECT_EQ(takes[b], m) << "bay " << b;
    EXPECT_EQ(steps[b], 2 * m + 4) << "bay " << b;
  }
  // The changeover: bays that do not depend on the bay before have steady
  // intervals of their own count, and changeovers of 0.
  Plan plan = r.plan;
  plan.bay_modules = options.bay_modules;
  const Changeover c = ChangeoverOf(nine, plan);
  ASSERT_EQ(c.interval_s.size(), 5u);
  ASSERT_EQ(c.steady_s.count(9), 1u);
  ASSERT_EQ(c.steady_s.count(8), 1u);
  EXPECT_NEAR(c.steady_s.at(9) - c.steady_s.at(8), 2.0, 1e-6);  // A take and a set a module.
  ASSERT_EQ(c.changeover_s.count({9, 8}), 1u);
  ASSERT_EQ(c.changeover_s.count({8, 9}), 1u);
  EXPECT_NEAR(c.changeover_s.at({9, 8}), 0.0, 1e-6);
  EXPECT_NEAR(c.changeover_s.at({8, 9}), 0.0, 1e-6);
  EXPECT_EQ(c.span_modules, 43);
}

TEST(MixedRun, ABayOfACountWithoutALayoutIsRefused) {
  const Layout nine = Load("rover_cell_v8_ta");
  PlanOptions options;
  options.bay_modules = {9, 8};
  options.bays = 2;
  std::vector<CheckReport> reports = {ReportOf(9)};
  int planned = 0;
  const PlanResult r = PlanBays(
      nine, nullptr, ModelPaths::FromEnvironment(), options,
      [&](int, const Layout&, const CheckReport&, const BayClock&) {
        ++planned;
        return PlanResult{};
      },
      &reports);
  EXPECT_FALSE(r.plan.complete);
  EXPECT_EQ(planned, 0);
  ASSERT_FALSE(r.faults.empty());
  EXPECT_NE(r.faults.front().find("no layout of 8 modules"), std::string::npos) << r.faults.front();
}

TEST(MixedRun, ARunOfOneLayoutIsNumberedAsBefore) {
  const Layout nine = Load("rover_cell_v8_ta");
  const CheckReport report = ReportOf(9);
  const BayRun run = SameBays(nine, report, 3);
  EXPECT_EQ(run.stride, static_cast<int>(report.steps.size()));
  EXPECT_EQ(run.taken, (std::vector<int>{0, 9, 18}));
  const std::vector<StepInBay> a = StepsOfBays(run), b = StepsOfBays(report, 3);
  ASSERT_EQ(a.size(), b.size());
  for (size_t k = 0; k < a.size(); ++k) {
    EXPECT_EQ(a[k].bay, b[k].bay);
    EXPECT_EQ(a[k].step.number, b[k].step.number);
    EXPECT_EQ(a[k].step.index, b[k].step.index);
  }
}

}  // namespace
}  // namespace cell::layout
