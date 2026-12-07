// The pin chain of layout/pin_chain.h on a bay's step list (task 277): the
// module's hole steps a locate, pin or swage waits for. The planner's needs
// (layout/layout_plan.cc), the verifier (layout/layout_replay.cc) and the
// critical path (layout/layout_critical.cc) call it, so the three read one rule.
#ifndef LAYOUT_LAYOUT_PIN_CHAIN_H_
#define LAYOUT_LAYOUT_PIN_CHAIN_H_

#include <functional>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"

namespace cell::layout {

// The layout's order.pin_chain is V1 ("h0_h2_then_h3_h1", layout/pin_chain.h).
bool PinChainV1(const Layout& layout);

// The BayStep numbers of the hole steps of `steps[i]`'s module that it waits
// for. Under V1 by layout/pin_chain.h, wherever they stand in the list. Else
// (serial) the module's hole step before it in the list; under
// swage_after_pins, for a swage, the module's last pin before it. Empty for a
// step that is no hole step, or the first of its module.
std::vector<int> HoleStepNeeds(const Layout& layout, const std::vector<BayStep>& steps, int i);

// Whether `to` is reached from `from` along `deps` (each node walked once).
// Under V1 the planner gives way (layout/layout_plan.cc) only when the block
// given way to does not itself wait, through its needs, earlier gives and its
// arm's order, for the block that would give way: two arms at one module would
// otherwise block the schedule for good.
bool DependsOn(int from, int to, const std::function<std::vector<int>(int)>& deps);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PIN_CHAIN_H_
