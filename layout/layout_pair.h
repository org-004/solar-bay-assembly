// A two-module gripper (run 331, line L): one module arm takes both modules
// of a stop, one after the other, and sets them together as one rigid load.
//
// The tool's optional "pair" {pitch_m, open_m, note} (layout/layout_parts.h,
// Tool): two vacuum frames on a spreading axis along the tool's y, frame 1 at
// y = -pitch_m / 2 and frame 2 at +pitch_m / 2, the working point between
// them, so that the pair's centre of mass lies on the flange's axis. Frame 2
// spreads by open_m for its take, so that the module frame 1 already holds
// stands clear of the stack it is taken from, and closes after the take's
// retreat, in free air. Closed, the two modules lie at the bay's own pitch:
// their 10 mm gap is the product's design gap, not a clearance (C16, the
// manager's decision of turn 354); the pair keeps the layout's clearances
// against everything else.
//
// A pallet's optional "frame" (1 or 2): the frame that takes its modules.
// Frame 1 takes a stop's first module in the layout's order (or a stop's
// only one), with frame 2 above it; frame 2 the second, the tool turned half
// a turn about its z so that frame 1, holding its module, is above.
//
// What is held (layout/layout_scene.h, Moving): "module" is frame 1's module
// alone; kHeldPair both, closed; kHeldPairOpen both, frame 2 spread. A
// stop's two module_set steps share one work pose (the planner's chain of
// two steps at one pose): the first sets both modules (its work row's
// process seconds), the second takes no time and holds the pair until the
// tack rivets of both modules are set (HeldUntil, layout/layout_ways.h).

#ifndef LAYOUT_LAYOUT_PAIR_H_
#define LAYOUT_LAYOUT_PAIR_H_

#include <string>
#include <vector>

#include "layout/layout.h"

namespace cell::layout {

inline constexpr char kHeldPair[] = "module pair";
inline constexpr char kHeldPairOpen[] = "module pair open";

// The pair tool of the arm that does `kind`'s point `index`, or of `arm`;
// nullptr when it has none.
const Tool* PairToolOf(const Layout& l, const std::string& arm);
const Tool* PairToolFor(const Layout& l, const std::string& kind, int index);
// The module set with module m at its stop by the same pair arm, or -1.
int PairPartner(const Layout& l, int m);
// Whether module m is in frame 1: the first of its pair in the layout's
// order of modules, or a module with no partner.
bool PairFirst(const Layout& l, int m);
// Whether a module_set of module m is the second of a pair (no time of its
// own, the pair held until both modules' tacks).
inline bool PairSecond(const Layout& l, const std::string& kind, int m) {
  return kind == "module_set" && PairPartner(l, m) >= 0 && !PairFirst(l, m);
}
// Whether the step of `kind` at `index` ends at its work holding its part:
// HeldAtWork (layout/layout_line.h), but not the first set of a pair.
bool HeldAtWorkStep(const Layout& l, const std::string& kind, int index);
// The module_set point whose solved poses a set of module m uses: the first
// of its pair's (one work pose for both), else m.
inline int PairSetPoint(const Layout& l, const std::string& kind, int m) {
  return kind == "module_set" && PairSecond(l, kind, m) ? PairPartner(l, m) : m;
}
// What the arm holds after a step's retreat: a spread pair closes there.
inline std::string HeldAfter(const std::string& held) {
  return held == kHeldPairOpen ? std::string(kHeldPair) : held;
}
// The frame (1 or 2) that takes pallet point `index` (module_take).
int PairFrameOfTake(const Layout& l, int index);
// The takes (indices into `order`, the layout's order of modules) to make
// at take k: k; with k's partner's after it when order[k] is first of a
// pair; none when order[k] is the second, already taken with its partner.
std::vector<int> PairTakes(const Layout& l, const std::vector<int>& order, int k);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PAIR_H_
