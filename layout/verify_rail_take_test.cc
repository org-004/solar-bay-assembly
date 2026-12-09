// A stock's pick_x in a plan (layout/layout_parts.h, Stock): line K with its
// fasteners at the seat and its rails taken as they lie
// (docs/rover-cell-rail-take/) verifies; its two rail arms, whose lanes, rail
// places and wait poses mirror each other, move as mirror images, every move
// a straight line found without a search; and line K's own plan, whose takes
// are at any spin, is found when its layout is read with pick_x.

#include <algorithm>
#include <cmath>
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

const char kBase[] = "rover_cell_line_k_seat";
const char kName[] = "rover_cell_line_k_seat_rails";
const double kPi = 3.14159265358979323846;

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

std::vector<const Segment*> Moves(const Plan& plan, const std::string& arm) {
  std::vector<const Segment*> out;
  for (const ArmPlan& a : plan.arms) {
    if (a.name != arm) continue;
    for (const Segment& s : a.segments) {
      if (s.kind == "move") out.push_back(&s);
    }
  }
  return out;
}

// The least turn between two angles, in radians.
double Turn(double a, double b) {
  const double d = std::fmod(std::abs(a - b), 2.0 * kPi);
  return std::min(d, 2.0 * kPi - d);
}

TEST(VerifyRailTake, ThePlanVerifiesAndTheRailArmsMirror) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(kName), &error);
  ASSERT_TRUE(layout) << error;
  const Stock* rails = FindStock(*layout, "rails");
  ASSERT_NE(rails, nullptr);
  ASSERT_TRUE(rails->pick_x);
  const Plan plan = PlanOf(kName);
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport report = CheckLayout(*layout, paths);
  const VerifyReport v =
      VerifyPlanWithReport(*layout, paths, plan, Sha256OfFile(LayoutPath(kName)), report, {});
  EXPECT_TRUE(v.ok) << Faults(v);
  EXPECT_TRUE(v.faults.empty()) << Faults(v);

  // Three bays of ten rails, five to an arm: a take, a set and a move back
  // for each. A1, A4 and A6 change sign in the mirror of an arm's X-Z plane.
  const std::vector<const Segment*> m0 = Moves(plan, "rail_arm_0");
  const std::vector<const Segment*> m1 = Moves(plan, "rail_arm_1");
  ASSERT_EQ(m0.size(), 45u);
  ASSERT_EQ(m1.size(), 45u);
  for (size_t k = 0; k < m0.size(); ++k) {
    for (const Segment* s : {m0[k], m1[k]}) {
      EXPECT_EQ(s->budget, 0) << k << ": found by a search";
      EXPECT_EQ(s->path.size(), 2u) << k << ": not a straight line";
    }
    EXPECT_NEAR(m0[k]->t1 - m0[k]->t0, m1[k]->t1 - m1[k]->t0, 1e-3) << k;
    if (m0[k]->path.size() != 2u || m1[k]->path.size() != 2u) continue;
    for (size_t w = 0; w < 2; ++w) {
      for (int j = 0; j < 6; ++j) {
        const double sign = (j == 0 || j == 3 || j == 5) ? -1.0 : 1.0;
        EXPECT_LT(Turn(m0[k]->path[w][j], sign * m1[k]->path[w][j]), 1e-4)
            << "move " << k << ", waypoint " << w << ", joint " << j + 1;
      }
    }
  }
}

TEST(VerifyRailTake, AnySpinIsFoundWithPickX) {
  std::string error;
  std::optional<Layout> base = LoadLayout(LayoutPath(kBase), &error);
  ASSERT_TRUE(base) << error;
  const Plan plan = PlanOf(kBase);
  const ModelPaths paths = ModelPaths::FromEnvironment();
  for (Stock& s : base->stocks) {
    if (s.name == "rails") s.pick_x = Vec3{1.0, 0.0, 0.0};
  }
  const CheckReport report = CheckLayout(*base, paths);
  const VerifyReport found =
      VerifyPlanWithReport(*base, paths, plan, Sha256OfFile(LayoutPath(kBase)), report, {});
  EXPECT_FALSE(found.ok);
  bool rail_arm_0 = false, rail_arm_1 = false;
  for (const std::string& f : found.faults) {
    if (f.find("take rail") == std::string::npos) continue;
    rail_arm_0 = rail_arm_0 || f.find("rail_arm_0") != std::string::npos;
    rail_arm_1 = rail_arm_1 || f.find("rail_arm_1") != std::string::npos;
  }
  EXPECT_TRUE(rail_arm_0) << Faults(found);
  EXPECT_TRUE(rail_arm_1) << Faults(found);
}

}  // namespace
}  // namespace cell::layout
