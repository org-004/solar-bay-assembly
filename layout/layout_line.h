// A line of fixed stations (run 284): the optional block "line" of a staged
// rover_lane layout, and what it changes.
//
// The line (docs/rover-cell-line/README.md): the rover indexes the tube past
// fixed stations, one stage a stop. Upstream rail places, where an arm sets
// each rail, a hold-down from above holds it (the arm leaves) and a
// nutrunner below drives its strap's bolt; downstream module places, where a
// fixed arm sets each module and holds it while rivet units below, whose
// heads stand at the module's span and its two rails, set every rivet from
// below. The block's fields (layout/layout_parts.h, Line):
//   pitch_m, pitches_a_stop   each stage's tube_offset_m is the first's less
//                             pitch_m * pitches_a_stop per stage: the tube
//                             moves toward -Y by one index a stop;
//   index_settle_s            the index (the transfer between two stages)
//                             is the rover's drive over that distance plus
//                             this settling and sensing, in place of the
//                             rover's align_s (layout/layout_rover.cc);
//   rivets_a_module, rivet_heads, rivet_set_s, heads_clear_s
//                             a module_set's process seconds are its work
//                             row's (the set) plus ceil(rivets / heads) sets
//                             of rivet_set_s and the heads' drop out of the
//                             rails' hats: the arm holds the module through
//                             them (RivetSeconds);
//   hold_down_s               a rail_set's and a strap_bolt's process seconds
//                             each gain one hold-down move (engage, lift);
//   back_to_back              the next bay's tube comes in once the bay
//                             before has reached its last stage, and its
//                             first stage runs during that stage
//                             (layout/layout_bays.h, NextTubeStart);
//   head_span_m, heads_park_x_m, head_size, heads_drop_m, hold_down_lift_m
//                             the geometry the line's rows hold
//                             (layout/layout_line_rows.h);
//   rail (optional, run 290)  the rail's length, sheet and mass with its
//                             strap where it is not today's: the model
//                             draws every rail so (held, on the tube; the
//                             strap's share of the mass on its boxes) and
//                             the checker's load rows weigh it; its yaw
//                             inertia and rivet span are the design's,
//                             stated (layout_model_test holds the inertia);
//   takes_early (optional, run 290)
//                             each arm's first take (rail_take,
//                             module_take) of each stage may start with the
//                             transfer to the stage and hold its part through
//                             it, as first_rail_early does for the stage's
//                             first rail (layout/layout_ways.h);
//   rails_held (optional, run 303)
//                             no hold-downs (hold_down_s and
//                             hold_down_lift_m then absent or 0): the arm
//                             that sets a rail stays at its work pose,
//                             gripping it, until the end of its strap bolt's
//                             work, then retreats (the planner splits the
//                             rail_set; the wait between its work and its
//                             retreat has the work's near pairs);
//   rivet_arms (optional, run 304)
//                             no rivet units (the heads' fields absent):
//                             arms below set the rivets, work of kind
//                             "rivet" at the module's four holes (x at the
//                             rail's rivet span), each once its module's set
//                             has ended its work; the module's setting arm
//                             holds it at its work pose until its rivets'
//                             work has ended, as rails_held does a rail.
//   rivets_held (optional, run 319; with rivet_arms)
//                             the holes (0-3) whose rivets the hold waits
//                             for (tack); the others are set after the
//                             module arm lets go (finish). A list of holes,
//                             or a list of them a module place (module m at
//                             place m % pitches_a_stop). Absent: all four.
//   fasten_at_seat (optional, the owner 2026-12-08)
//                             a strap bolt's arm and a rivet's arm are at
//                             their work poses before the rail or the module
//                             is set down, and their work starts when it is
//                             seated (the start of its set's work), so that
//                             the set and the fastening run together
//                             (layout/layout_seat.h: the order, the wait at
//                             the work pose, and the tool's pairs against
//                             the part that comes down onto it).
//   wait_at_approach (optional, the owner 2026-12-09)
//                             an arm that carries a rail or a module to its
//                             set may wait at the set's approach pose until
//                             its way down is clear, where before it could
//                             wait only before the carry
//                             (layout/layout_hover.h: the scheduler's choice
//                             and the verifier's rule).
// With a line the bay has no locate, pin or swage and no pin magazines: a
// module is fastened while it is set (PointCount 0), or with rivet_arms by
// its "rivet" work.
// A pallet's "points" (layout/layout_parts.h, Pallet) let each module arm
// take from its own pallet.

#ifndef LAYOUT_LAYOUT_LINE_H_
#define LAYOUT_LAYOUT_LINE_H_

#include <algorithm>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "layout/layout_pair.h"  // Run 331: a module arm that sets a stop's two modules at once.

namespace cell::layout {

// Reads "line" of `j` into l->line, if it is there; refused off rover_lane.
void ReadLine(const nlohmann::json& j, Layout* l);
// After the work, the pallets and the stages are read: checks the stages'
// offsets and the pallets' points and adds the line's seconds to the work
// rows' process_s.
void ApplyLine(Layout* l);

inline bool IsLine(const Layout& l) { return l.line.has_value(); }
inline bool BackToBack(const Layout& l) { return l.line && l.line->back_to_back; }
// A line's "takes_early" (run 290).
inline bool TakesEarly(const Layout& l) { return l.line && l.line->takes_early; }
// Whether a take may start with its stage's transfer: first_rail_early or
// takes_early (layout/layout_ways.h).
inline bool RailsHeld(const Layout& l) { return l.line && l.line->rails_held; }
inline bool ModulesHeld(const Layout& l) { return l.line && l.line->rivet_arms; }
// Whether a step of `kind` may move to its approach pose while its module's
// set is under way (line.rivet_move_early, task 368): rivets only.
inline bool MovesEarly(const Layout& l, const std::string& kind) {
  return kind == "rivet" && l.line && l.line->rivet_move_early;
}
// A line's "fasten_at_seat" (layout/layout_seat.h).
inline bool FastensAtSeat(const Layout& l) { return l.line && l.line->fasten_at_seat; }
// A line's "wait_at_approach" (layout/layout_hover.h).
inline bool WaitsAtApproach(const Layout& l) { return l.line && l.line->wait_at_approach; }
// Whether a step of `kind` ends at its work still holding its part (rails_held,
// rivet_arms): its retreat waits for HeldUntil (layout/layout_ways.h).
inline bool HeldAtWork(const Layout& l, const std::string& kind) {
  return (RailsHeld(l) && kind == "rail_set") || (ModulesHeld(l) && kind == "module_set");
}
// Whether module `module`'s hole `hole` (0-3) is one its setting arm holds
// it for (line.rivets_held; all four when absent).
inline bool RivetHeld(const Layout& l, int module, int hole) {
  if (!l.line || l.line->rivets_held.empty()) return true;
  const auto& by_place = l.line->rivets_held;
  const std::vector<int>& h = by_place[by_place.size() == 1 ? 0 : module % by_place.size()];
  return std::find(h.begin(), h.end(), hole) != h.end();
}
// A module's holes in the order their rivets are set: the held ones first.
inline std::vector<int> RivetOrder(const Layout& l, int module) {
  std::vector<int> out;
  for (const bool held : {true, false}) {
    for (int i = 0; i < bay::kPinsPerModule; ++i) {
      if (RivetHeld(l, module, i) == held) out.push_back(i);
    }
  }
  return out;
}
inline bool AnyEarlyTake(const Layout& l) { return l.first_rail_early || TakesEarly(l); }
// The mass of a rail with its strap: the line's "rail", else today's.
inline double RailMassOf(const Layout& l) {
  return l.line && l.line->rail_mass_kg > 0.0 ? l.line->rail_mass_kg : bay::kRailMass;
}

// The seconds a module_set adds to its work row's: the rivet sets and the
// heads' drop.
double RivetSeconds(const Line& line);
// The rover's index between two stops.
double IndexDistance(const Line& line);

// The module_take point `index` of the layout: its pallet and its place on
// it (0 taken first). Without points the pallets follow in order.
void PalletPlaceOf(const Layout& l, int index, int* pallet, int* slot);
// A take's leg given in its pallet's own frame (approach rule frame "pallet",
// task 387): `dir` turned about z by the yaw_deg of the pallet module_take
// point `index` is on, as the scene places the pallet (layout_model.cc). A
// pallet of modules on edge stacks them along its +y, the glass of each
// toward -y, so [0, -0.7071, 0.7071] draws the module out of the stack and
// up at 45 degrees at any yaw; a "world" leg written for yaw 90 drags it
// through the stack of a pallet at yaw 180 (task 382's probe). Zero when
// `kind` is not "module_take" or the point is on no pallet.
Vec3 PalletLegDirection(const Layout& l, const std::string& kind, int index, const Vec3& dir);
// The module_take point behind `index` on its pallet (index + 1 without
// points); -1 when it is the pallet's last.
int NextOnPallet(const Layout& l, int index);
// A move's world keeps the pallet points from `total - on_pallets` on. Two
// arms take from their own pallets at once, so the points just before those
// that are on another pallet than the one nearest `arm` may not have left
// yet: they are kept too (far from the arm, they only make the world larger).
int LineOnPallets(const Layout& l, const ArmUse& arm, int on_pallets, int total);

// A mixed run of a line (run 295, `counts` each bay's modules): each arm
// takes from its own pallet, so after bays of one count a pallet holds what
// its own takes left, not what the other count's numbering of the points
// assumes. The pallets' points and the module_take work's of both layouts
// are named again in the order the run takes them: bay b's take i is the
// point BayRun::taken[b] + i, on the pallet its own layout puts its take i
// on, each pallet's takes in turn from the top of its stack; the points no
// bay takes follow. Nothing in the cell changes, only the names of its
// pallets' modules. Call it once, on the layouts as read. False, and
// nothing changed, off a line, without points, when the layouts' pallets
// differ, or a pallet would run out before the pallets' total does.
bool NameLineRunPoints(const std::vector<int>& counts, Layout* layout, Layout* twin);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_LINE_H_
