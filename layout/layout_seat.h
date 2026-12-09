// Fastening at the seat: a line's optional field "fasten_at_seat" (the owner,
// 2026-12-08; layout/layout_line.h), and the one definition of it for the
// planner (layout/layout_plan.cc), the verifier (layout/layout_replay.cc) and
// the measurer (layout/layout_measure.cc).
//
// Without the field a fastening step waits for the end of its part's set: a
// strap_bolt starts once its rail's set has ended its work, a rivet once its
// module's has, and the arm leaves its wait pose only then. With it the
// fastener is at its work pose before the part comes down, and fastens it as
// it seats:
//   - order: the fastening's move and approach may start with its part's set
//     step (the planner's choice: the set is then already on the schedule and
//     the fastener is placed against it); the arm then waits at its work pose,
//     and its work starts no earlier than the part is seated, the start of the
//     set's work segment (the end of the set's approach leg). The set's work
//     and the fastening's then run together. This is what the verifier holds:
//     the fastening's work from its part's seat on;
//   - the wait: an arm may wait at its work pose between the approach and the
//     work of such a step (WaitBeforeItsWork), with the work point's own pairs;
//   - clearance (C16; layout/layout_parts.h, Margins). While the part is on
//     its set's approach leg or at its set's work, held by the arm that sets
//     it, and the fastener is at that part's work point (on its approach leg,
//     waiting or working at its work pose, on its retreat leg), the fastener's
//     tool holds against the held part the pairs it holds against that part
//     once it is set (LayoutScene::AtWorkPoint): the tool's last box is near
//     it by design and must not go into it, and the rest of the tool is in a
//     working zone with it, held to work_clearance_m. Nothing else changes:
//     the fastener's links against the part, and everything of one arm
//     against the other arm's links, carriage and tool, stay at clearance_m,
//     as every other pair of arms does at every other instant.
// The fastenings: strap_bolt k of the rail that rail_set k sets, and a rivet
// at hole i of the module that module_set i / 4 sets.

#ifndef LAYOUT_LAYOUT_SEAT_H_
#define LAYOUT_LAYOUT_SEAT_H_

#include <map>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_plan_data.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// Whether a step of `kind` fastens at the seat in this layout: a strap_bolt
// or a rivet under line.fasten_at_seat.
bool SeatFastening(const Layout& layout, const std::string& kind);
// Whether `fastening` (a strap_bolt or a rivet) fastens the part that `set`
// (a rail_set or a module_set) sets. Steps of one bay.
bool FastensPartOf(const BayStep& fastening, const BayStep& set);

// R21: the wait segs[g] stands at the work pose between the approach and the
// work of one step.
bool WaitBeforeItsWork(const std::vector<Segment>& segs, int g);

// One arm at an instant, as much of it as the pair below asks.
struct SeatArm {
  const BayStep* step = nullptr;  // The step of its segment; nullptr: none.
  // Its segment's kind, with "work" for a wait at the work pose before the
  // work (WaitBeforeItsWork, or an arm that stands where its approach ended).
  std::string kind;
  std::string held;  // What it holds.
  int bay = 0;       // Anything that tells the bays of a plan apart.
};
// An arm of a schedule's row at its segment g, or with `standing` where its
// last segment ended. `steps` and `index` (a step's number to its place in
// `steps`) are the bay's.
SeatArm SeatArmOf(const std::vector<Segment>& segs, int g, bool standing,
                  const std::vector<BayStep>& steps, const std::map<int, int>& index);
// 1 when a is the fastener at its work point of the part that b is setting
// down (on its set's approach leg or at its work, holding it), 2 when b is
// a's, 0 otherwise and without the field.
int SeatPair(const Layout& layout, const SeatArm& a, const SeatArm& b);
// Arm `other`'s moving set as the obstacles of the other arm of such a pair,
// with the pairs' marks (layout/layout_scene.h, Obstacle). `other_sets`: it
// is the arm that sets the part, and the fastener's set moves against these;
// else it is the fastener, and the setter's set does.
std::vector<Obstacle> SeatObstacles(const LayoutScene& scene, int other, const std::string& tool,
                                    const std::string& held, bool other_sets);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_SEAT_H_
