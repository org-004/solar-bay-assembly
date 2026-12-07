// A module's pin chain (task 277): which of a module's hole steps a hole step
// waits for. One rule, read alike by the planner's needs (layout/layout_plan.cc),
// the verifier (layout/layout_replay.cc), the critical path
// (layout/layout_critical.cc), all three through layout/layout_pin_chain.h, and
// the lower bound (rover_cell/bound/bound.cc), which reads no layout and takes
// the chain from its parameter file (layout_terms.py writes it from the layout).
// Header only and without dependencies for that reason.
//
// The layout's opt-in field order.pin_chain (layout/layout.h, WorkOrder):
//   "serial" (absent; every registered version): the holes are located one after
//     another in bay::kLocateOrder (h0, h2, h3, h1), each pinned before the next
//     is located; under swage_after_pins a swage waits for the module's last pin.
//   "h0_h2_then_h3_h1" (V1; tasks 251, 256, 272): h0, then h2, then h3 and h1
//     at once: the locates of the last two holes of the locate order each wait
//     for the pin of the hole before them, not for each other, so two arms may
//     locate and pin them at once; every swage waits for both their pins (and
//     so for all four). Physics basis: task 256 simulated the chain. Needs
//     swage_after_pins (the layout refuses it without).
#ifndef LAYOUT_PIN_CHAIN_RULE_H_
#define LAYOUT_PIN_CHAIN_RULE_H_

#include <string>
#include <utility>
#include <vector>

namespace cell::layout {

inline constexpr const char* kPinChainSerial = "serial";
inline constexpr const char* kPinChainV1 = "h0_h2_then_h3_h1";

// Under V1: the positions in the locate order (0 .. holes - 1) whose pins the
// locate at position k waits for.
inline std::vector<int> V1LocateAfter(int k, int holes) {
  if (k <= 0) return {};
  if (holes >= 3 && k == holes - 1) return {holes - 3};
  return {k - 1};
}

// Under V1: the positions whose pins every swage of the module waits for.
inline std::vector<int> V1SwageAfter(int holes) {
  if (holes >= 2) return {holes - 2, holes - 1};
  return {holes - 1};
}

// Under V1: the steps (kind, work point index 4 m + hole) of module m that the
// hole step (kind, index) waits for; `order` is the locate order
// (bay::kLocateOrder). A pin waits for its own hole's locate.
template <typename Order>
std::vector<std::pair<std::string, int>> V1Needs(const std::string& kind, int index,
                                                 const Order& order) {
  const int holes = static_cast<int>(order.size());
  const int base = index - index % holes;
  std::vector<std::pair<std::string, int>> out;
  if (kind == "pin") {
    out.emplace_back("locate", index);
  } else if (kind == "locate") {
    int k = 0;
    while (k < holes && order[k] != index % holes) ++k;
    for (int p : V1LocateAfter(k, holes)) out.emplace_back("pin", base + order[p]);
  } else if (kind == "swage") {
    for (int p : V1SwageAfter(holes)) out.emplace_back("pin", base + order[p]);
  }
  return out;
}

}  // namespace cell::layout

#endif  // LAYOUT_PIN_CHAIN_RULE_H_
