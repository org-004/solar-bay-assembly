// A layout's move_rounding in a plan (layout/layout.h, layout/
// layout_rounding.h): line K with its fasteners at the seat, its rails taken
// as they lie and its moves rounded (docs/rover-cell-move-rounding/) verifies
// from its file; its arms stand still inside their moves a fraction as often
// as the same cell's without the field; and the plan does not verify against
// the layout without the field.

#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"

namespace cell::layout {
namespace {

const char kBase[] = "rover_cell_line_k_seat_rails";
const char kName[] = "rover_cell_line_k_seat_rails_round";

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

Plan PlanOf(const std::string& name) {
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json", std::ios::binary);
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

// What a plan's moves of one kind add up to.
struct Count {
  int moves = 0, rounded = 0, stops = 0;
  double seconds = 0.0;
};

// Where a time-optimal move stands still between its ends: a knot of path
// speed 0 that is not the first or last, a run of them counted once. (A move
// timed by one speed scale has no path speeds and counts none: one move of
// the base's, which holds nothing.)
int StopsInside(const Segment& s) {
  int stops = 0;
  for (size_t k = 1; k + 1 < s.path_speed.size(); ++k) {
    if (s.path_speed[k] == 0.0 && s.path_speed[k - 1] != 0.0) ++stops;
  }
  return stops;
}

// The module arms' moves, all or those holding a module.
Count ModuleArms(const Plan& plan, bool held) {
  Count c;
  for (const ArmPlan& a : plan.arms) {
    if (a.name.rfind("module_arm", 0) != 0) continue;
    for (const Segment& s : a.segments) {
      if (s.kind != "move" || (held && s.held.empty())) continue;
      ++c.moves;
      c.rounded += s.rounding > 0.0 ? 1 : 0;
      c.stops += StopsInside(s);
      c.seconds += s.t1 - s.t0;
    }
  }
  return c;
}

TEST(VerifyMoveRounding, ThePlanVerifiesAndItsCarriesDoNotHalt) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(kName), &error);
  ASSERT_TRUE(layout) << error;
  EXPECT_EQ(layout->move_rounding, 0.3);
  const Plan plan = PlanOf(kName);
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport report = CheckLayout(*layout, paths);
  const VerifyReport v =
      VerifyPlanWithReport(*layout, paths, plan, Sha256OfFile(LayoutPath(kName)), report, {});
  EXPECT_TRUE(v.ok) << Faults(v);
  EXPECT_TRUE(v.faults.empty()) << Faults(v);

  // Three bays of nine modules, each carried once: the same cell without
  // the field stops 73 times on the way, 2.7 times a module.
  const Plan base = PlanOf(kBase);
  const Count before = ModuleArms(base, true), after = ModuleArms(plan, true);
  EXPECT_EQ(before.moves, 27);
  EXPECT_EQ(after.moves, 27);
  EXPECT_EQ(before.rounded, 0);
  EXPECT_EQ(before.stops, 73);
  EXPECT_EQ(after.rounded, 27);
  EXPECT_LE(after.stops, 5);
  EXPECT_LT(after.seconds, 0.72 * before.seconds);
  // Every move of the module arms, a part held or not.
  EXPECT_EQ(ModuleArms(base, false).stops, 153);
  EXPECT_LE(ModuleArms(plan, false).stops, 9);

  // The same plan against the layout without the field: every rounded move
  // is named. (The layout's file, and so its sha256, is the same.)
  Layout without = *layout;
  without.move_rounding = 0.0;
  VerifyOptions first;
  const VerifyReport refused =
      VerifyPlanWithReport(without, paths, plan, Sha256OfFile(LayoutPath(kName)), report, first);
  EXPECT_FALSE(refused.ok);
  bool named = false;
  for (const std::string& f : refused.faults) {
    named =
        named || f.find("the layout's move_rounding allows up to 0.000000") != std::string::npos;
  }
  EXPECT_TRUE(named) << Faults(refused);
}

}  // namespace
}  // namespace cell::layout
