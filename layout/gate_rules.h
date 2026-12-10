// The rules of the scorecard's gates whose limit is the owner's or the
// program's (layout/gate_rules.json, task 453), compiled in. A card holds each
// such gate's figure, unit and what it is of; its limit, its sense ("holds")
// and its verdict are made here wherever a card is computed or read, so a
// change of a rule rewrites no card (rover_cell/scores/). The gates whose
// limit is the layout's own (least_clearance_m, least_work_clearance_m) or
// the arms' measured limits (motor_torque_ratio) keep it in the card.
#ifndef LAYOUT_GATE_RULES_H_
#define LAYOUT_GATE_RULES_H_

#include <string>

#include "layout/scorecard.h"

namespace cell::layout {

struct GateRule {
  std::string name;
  std::string holds;  // "<=", "<" or ">=": the figure holds the limit.
  double limit = 0.0;
  std::string rule;   // Whose rule and since when, for a reader.
};

// The rule of the gate named `name`, or nullptr when its limit is not a rule
// of layout/gate_rules.json.
const GateRule* GateRuleOf(const std::string& name);

// Whether `figure` passes `rule`.
bool Holds(const GateRule& rule, double figure);

// Sets g's limit, holds and pass from its rule; false (g unchanged) when it
// has none.
bool ApplyGateRule(Gate* g);

// Every gate of the card through ApplyGateRule, then card->pass.
void ApplyGateRules(Scorecard* card);

}  // namespace cell::layout

#endif  // LAYOUT_GATE_RULES_H_
