// The KR 210's physics-safe limit with a two-module gripper (task 385,
// layout/torque_limits.h): run 369 measured +0.131 of physics over inverse
// dynamics on line L's pair arm, so 0.86 in place of the single-module 0.88.
//
//   1. The limit is the arm's as equipped: a KR 210 with a pair gripper (lines
//      L, M, N) 0.86 for moves and time-optimal legs holding one module off
//      the flange's axis (held "module" or "module pair open"), else 0.88; a
//      KR 210 with one module (rover_cell_v13's module arms) keeps 0.88
//      holding anything; KR 20 and KR 10 their own.
//   2. plan_layout's refusal (TimingOverLimit): M (v54), timed at 0.87, is
//      refused; N is not; v13's KR 210s timed at 0.90 against 0.88 are not
//      held by it; with off_axis_torque_limit the rest may be timed to 0.88.
//   3. The gate: a pair arm at 0.869 (M's figure) fails, at 0.859 passes, and
//      its basis states the pair's limit; one without a pair does not.
//   4. The chosen cards' module arm (rover_cell_line_n, line O of task 387,
//      and their _m8) is held to 0.86 and within it.

#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/scorecard.h"
#include "layout/scorecard_torque.h"
#include "layout/torque_limits.h"

namespace cell::layout {
namespace {

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

Layout Load(const std::string& name) {
  std::string error;
  const std::optional<Layout> l =
      LoadLayout(Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &error);
  if (!l) ADD_FAILURE() << name << ": " << error;
  return l ? *l : Layout{};
}

const ArmUse* ArmOf(const Layout& l, const std::string& name) {
  for (const ArmUse& a : l.arms) {
    if (a.name == name) return &a;
  }
  return nullptr;
}

TEST(TorqueLimits, ThePairGripperLowersTheKr210s) {
  for (const char* name : {"rover_cell_line_l", "rover_cell_line_m", "rover_cell_line_n",
                           "rover_cell_line_n_m8"}) {
    const Layout l = Load(name);
    const ArmUse* m = ArmOf(l, "module_arm");
    ASSERT_NE(m, nullptr) << name;
    EXPECT_TRUE(CarriesModulePair(*m)) << name;
    EXPECT_TRUE(HasPairTorqueLimit(*m)) << name;
    EXPECT_EQ(TorqueLimitOf(*m), kTorqueLimitKr210Pair) << name;
    EXPECT_EQ(LegToppLimitOf(*m), kTorqueLimitKr210Pair) << name;
    for (const char* held : {"module", "module pair open"}) {
      EXPECT_TRUE(HoldsOffAxis(*m, held)) << held;
      EXPECT_EQ(TorqueLimitOf(*m, held), 0.86) << name << " " << held;
      EXPECT_EQ(LegToppLimitOf(*m, held), 0.86) << name << " " << held;
    }
    for (const char* held : {"", "module pair"}) {
      EXPECT_FALSE(HoldsOffAxis(*m, held)) << held;
      EXPECT_EQ(TorqueLimitOf(*m, held), 0.88) << name << " " << held;
      EXPECT_EQ(LegToppLimitOf(*m, held), 0.88) << name << " " << held;
    }
    for (const ArmUse& a : l.arms) {
      if (a.name == "module_arm") continue;
      EXPECT_FALSE(HasPairTorqueLimit(a)) << name << " " << a.name;
      EXPECT_EQ(TorqueLimitOf(a), TorqueLimitOf(a.model)) << name << " " << a.name;
      EXPECT_EQ(LegToppLimitOf(a), LegToppLimitOf(a.model)) << name << " " << a.name;
    }
  }
  EXPECT_DOUBLE_EQ(kTorqueLimitKr210Pair, 0.86);
  // One module: the KR 210 keeps its model's 0.88.
  const Layout v13 = Load("rover_cell_v13");
  for (const char* arm : {"module_arm", "module_arm_a"}) {
    const ArmUse* a = ArmOf(v13, arm);
    ASSERT_NE(a, nullptr) << arm;
    EXPECT_EQ(a->model, "kr210_r2700_2");
    EXPECT_FALSE(CarriesModulePair(*a)) << arm;
    EXPECT_EQ(TorqueLimitOf(*a), kTorqueLimitKr210) << arm;
    EXPECT_EQ(TorqueLimitOf(*a), 0.88) << arm;
    EXPECT_EQ(TorqueLimitOf(*a, "module"), 0.88) << arm;
  }
}

TEST(TorqueLimits, ThePlannerRefusesAPairArmTimedOverIt) {
  const Layout m = Load("rover_cell_line_m");
  const std::string why = TimingOverLimit(*ArmOf(m, "module_arm"));
  EXPECT_NE(why.find("move_torque_limit 0.8700 is over 0.86"), std::string::npos) << why;
  EXPECT_NE(why.find("0.86"), std::string::npos) << why;
  for (const char* name : {"rover_cell_line_n", "rover_cell_line_n_m8", "rover_cell_line_o",
                           "rover_cell_line_o_m8", "rover_cell_v13"}) {
    for (const ArmUse& a : Load(name).arms) {
      EXPECT_EQ(TimingOverLimit(a), "") << name << " " << a.name;
    }
  }
  // Each field alone, and no torque timing at all.
  // At 0.86 throughout (no off_axis_torque_limit): each field alone over it.
  ArmUse a = *ArmOf(Load("rover_cell_line_n"), "module_arm");
  ASSERT_EQ(TimingOverLimit(a), "");
  EXPECT_EQ(a.off_axis_torque_limit, 0.86);
  a.off_axis_torque_limit = 0.0;
  a.move_torque_limit = a.move_time_optimal = a.leg_time_optimal = 0.86;
  ASSERT_EQ(TimingOverLimit(a), "");
  ArmUse b = a;
  b.leg_time_optimal = 0.87;
  EXPECT_NE(TimingOverLimit(b).find("leg_time_optimal"), std::string::npos);
  b = a;
  b.move_time_optimal = 0.861;
  EXPECT_NE(TimingOverLimit(b).find("move_time_optimal"), std::string::npos);
  // Off the axis at 0.86, the rest to the model's 0.88.
  b = a;
  b.off_axis_torque_limit = 0.86;
  b.move_torque_limit = b.move_time_optimal = b.leg_time_optimal = 0.88;
  EXPECT_EQ(TimingOverLimit(b), "");
  b.off_axis_torque_limit = 0.87;
  EXPECT_NE(TimingOverLimit(b).find("off_axis_torque_limit 0.8700 is over 0.86"), std::string::npos)
      << TimingOverLimit(b);
  b.off_axis_torque_limit = 0.86;
  b.move_time_optimal = 0.89;
  EXPECT_NE(TimingOverLimit(b).find("move_time_optimal 0.8900 is over 0.88"), std::string::npos)
      << TimingOverLimit(b);
  b = a;
  b.move_torque_limit = 0.0;
  b.move_time_optimal = 0.0;
  b.leg_time_optimal = 0.0;
  EXPECT_NE(TimingOverLimit(b).find("needs move_torque_limit"), std::string::npos);
}

ArmTorque Gated(const std::string& arm, double exact, double limit, bool pair) {
  ArmTorque t;
  t.arm = arm;
  t.model = "kr210_r2700_2";
  t.gated = true;
  t.segments = 10;
  t.exact = exact;
  t.ratio = exact;
  t.limit = limit;
  t.pair_limit = pair;
  t.axis = "j3";
  t.step = 41;
  t.bay = 0;
  t.segment = "move";
  return t;
}

TEST(TorqueLimits, TheGateHoldsThePairArmToIt) {
  const Gate over = TorqueGate({Gated("module_arm", 0.8690, 0.86, true)});
  EXPECT_FALSE(over.pass);
  EXPECT_EQ(over.limit, 0.86);
  EXPECT_NE(over.basis.find(kTorqueLimitPairBasis), std::string::npos) << over.basis;
  const Gate within = TorqueGate({Gated("module_arm", 0.8590, 0.86, true)});
  EXPECT_TRUE(within.pass);
  const Gate one = TorqueGate({Gated("module_arm", 0.8690, 0.88, false)});
  EXPECT_TRUE(one.pass);
  EXPECT_EQ(one.basis.find(kTorqueLimitPairBasis), std::string::npos) << one.basis;
}

TEST(TorqueLimits, TheChosenCardsModuleArmIsWithinIt) {
  for (const char* name : {"rover_cell_line_n", "rover_cell_line_n_m8", "rover_cell_line_o",
                           "rover_cell_line_o_m8"}) {
    std::ifstream in(Dir("SCORES_DIR", "rover_cell/scores") + "/" + name + ".json");
    ASSERT_TRUE(in.good()) << name;
    std::stringstream s;
    s << in.rdbuf();
    const nlohmann::json card = nlohmann::json::parse(s.str());
    bool seen = false;
    for (const nlohmann::json& t : card.at("torque")) {
      if (t.at("arm") != "module_arm") continue;
      seen = true;
      // The figure's segment's limit: off the axis 0.86, else 0.88.
      const double limit = t.at("limit").get<double>(), leg = t.at("leg_limit").get<double>();
      EXPECT_TRUE(limit == 0.86 || limit == 0.88) << name << " " << limit;
      EXPECT_TRUE(leg == 0.86 || leg == 0.88) << name << " " << leg;
      EXPECT_LE(t.at("ratio").get<double>(), limit) << name;
      EXPECT_LE(t.at("leg_ratio").get<double>(), leg) << name;
    }
    EXPECT_TRUE(seen) << name;
    bool gate = false;
    for (const nlohmann::json& g : card.at("gates")) {
      if (g.at("name") != kTorqueGateName) continue;
      gate = true;
      EXPECT_TRUE(g.at("pass").get<bool>()) << name;
      EXPECT_NE(g.at("basis").get<std::string>().find(kTorqueLimitPairBasis), std::string::npos);
    }
    EXPECT_TRUE(gate) << name;
  }
}

}  // namespace
}  // namespace cell::layout
