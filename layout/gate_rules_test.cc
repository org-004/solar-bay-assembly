// Task 453: the gates whose limit is a rule (layout/gate_rules.json) are made
// where a card is read, and a card holds none of a rule's limit or verdict.
// A change of a rule is layout/gate_rules.json and the figures pinned here;
// no card under rover_cell/scores/ is rewritten.
#include "layout/gate_rules.h"

#include <string>

#include <gtest/gtest.h>

#include "bay/flat_rack.h"
#include "layout/scorecard.h"

namespace cell::layout {
namespace {

// The rules as the owner set them. Changing one is a change here and in
// layout/gate_rules.json, nothing else.
TEST(GateRules, AreTheOwners) {
  struct Want {
    const char* name;
    const char* holds;
    double limit;
  };
  const Want want[] = {{"check_rows_failed", "<=", 0.0},
                       {"mass_in_transit_kg", "<=", 10700.0},
                       {"transit_load_a_kg", "<=", 10700.0},
                       {"transit_load_b_kg", "<=", 10700.0},
                       {"s_per_module", "<", 17.5}};
  for (const Want& w : want) {
    const GateRule* r = GateRuleOf(w.name);
    ASSERT_NE(r, nullptr) << w.name;
    EXPECT_EQ(r->holds, w.holds) << w.name;
    EXPECT_DOUBLE_EQ(r->limit, w.limit) << w.name;
    EXPECT_FALSE(r->rule.empty()) << w.name;
  }
  // The clearance and torque gates take their limits from the layout and the
  // arms: no rule.
  EXPECT_EQ(GateRuleOf("least_clearance_m"), nullptr);
  EXPECT_EQ(GateRuleOf("least_work_clearance_m"), nullptr);
  EXPECT_EQ(GateRuleOf("motor_torque_ratio"), nullptr);
}

// The checker's transport mass rows and the truck check keep their own
// constant; one figure with the gates.
TEST(GateRules, TransitGateIsTheCheckersFigure) {
  EXPECT_DOUBLE_EQ(GateRuleOf("transit_load_a_kg")->limit, flat_rack::kTransitMassLimitKg);
  EXPECT_DOUBLE_EQ(GateRuleOf("mass_in_transit_kg")->limit, flat_rack::kTransitMassLimitKg);
}

TEST(GateRules, HoldsEachSense) {
  const GateRule* s = GateRuleOf("s_per_module");
  EXPECT_TRUE(Holds(*s, 17.49));
  EXPECT_FALSE(Holds(*s, 17.5));
  const GateRule* kg = GateRuleOf("transit_load_a_kg");
  EXPECT_TRUE(Holds(*kg, 10700.0));
  EXPECT_FALSE(Holds(*kg, 10700.1));
}

// A card written before task 453 holds a ruled gate's limit and verdict; they
// are read, and replaced by the rule's.
constexpr char kOldCard[] = R"({
  "layout": "old", "layout_sha256": "a", "plan_sha256": "b", "rates_sha256": "c",
  "measures": [], "figures": [],
  "gates": [
    {"name": "transit_load_a_kg", "figure": 12000.0, "limit": 13608.0, "unit": "kg", "holds": "<=",
     "pass": true, "basis": "platform a's rows"},
    {"name": "least_clearance_m", "figure": 0.06, "limit": 0.05, "unit": "m", "holds": ">=",
     "pass": true, "basis": "least distance"}
  ],
  "part_count": [], "driven_axes": [], "mass_in_transit": [], "mass_left_out": [], "operations": []
})";

TEST(GateRules, AnOldCardIsReadWithTodaysRule) {
  std::string error;
  const std::optional<Scorecard> card = ScorecardFromJson(kOldCard, &error);
  ASSERT_TRUE(card.has_value()) << error;
  ASSERT_EQ(card->gates.size(), 2u);
  EXPECT_DOUBLE_EQ(card->gates[0].limit, 10700.0);
  EXPECT_FALSE(card->gates[0].pass);
  EXPECT_DOUBLE_EQ(card->gates[1].limit, 0.05);  // the layout's: as written
  EXPECT_TRUE(card->gates[1].pass);
  EXPECT_FALSE(card->pass);
}

// A card is written without a ruled gate's limit, sense or verdict, and reads
// back with them.
TEST(GateRules, ACardHoldsTheFigureOnly) {
  std::string error;
  std::optional<Scorecard> card = ScorecardFromJson(kOldCard, &error);
  ASSERT_TRUE(card.has_value()) << error;
  const std::string text = ScorecardToJson(*card);
  const size_t at = text.find("\"transit_load_a_kg\"");
  ASSERT_NE(at, std::string::npos);
  const std::string gate = text.substr(at, text.find('}', at) - at);
  EXPECT_EQ(gate.find("\"limit\""), std::string::npos) << gate;
  EXPECT_EQ(gate.find("\"pass\""), std::string::npos) << gate;
  EXPECT_EQ(gate.find("\"holds\""), std::string::npos) << gate;
  const std::optional<Scorecard> again = ScorecardFromJson(text, &error);
  ASSERT_TRUE(again.has_value()) << error;
  EXPECT_DOUBLE_EQ(again->gates[0].limit, 10700.0);
  EXPECT_FALSE(again->gates[0].pass);
  EXPECT_EQ(ScorecardToJson(*again), text);
}

}  // namespace
}  // namespace cell::layout
