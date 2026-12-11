// Fastening at the seat (line.fasten_at_seat, layout/layout_seat.h): the
// pairs of a fastener and the part that comes down onto it, without the plan,
// for the checker (layout/layout_check.h) as well as the planner, the
// verifier and the measurer (layout/layout_seat.h includes this).
//
// The checker's row (task 476, SeatRows). For each fastening at the seat (a
// strap_bolt k under rail_set k, a rivet at hole i under module_set i / 4)
// whose point and whose part's set are both solved, the fastener stands at
// its work pose, as it waits there under the rule, and the setter walks its
// set's approach leg (the approach row's samples, SolvedPoint::
// approach_leg_deg) from the seat up to the approach pose. At every sample
// the descending part (the setter's held geoms) is measured against the
// fastener with SeatObstacles' marks: the tool's last box near by design
// (counted only when into the part), the rest of the tool in the working
// zone at work_clearance_m (C16, 15 mm), the fastener's links and carriage
// at clearance_m. One row each, check "approach", item "seat <fastening> as
// <set> comes down": figure the least over the samples of the zone's own
// distance and of the other pairs' distance less the zone's relief (so that
// both read against work_clearance_m), limit work_clearance_m (clearance_m
// without a zone); a pair near by design that goes into the part gives its
// (negative) distance. The detail names the pair and how far above the seat.
// No rows without the field.

#ifndef LAYOUT_LAYOUT_SEAT_PAIRS_H_
#define LAYOUT_LAYOUT_SEAT_PAIRS_H_

#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// Whether a step of `kind` fastens at the seat in this layout: a strap_bolt
// or a rivet under line.fasten_at_seat.
bool SeatFastening(const Layout& layout, const std::string& kind);
// Whether `fastening` (a strap_bolt or a rivet) fastens the part that `set`
// (a rail_set or a module_set) sets. Steps of one bay.
bool FastensPartOf(const BayStep& fastening, const BayStep& set);
// The set kind and index whose part the fastening of `kind` at `index`
// fastens: rail_set k for strap_bolt k, module_set i / 4 for rivet i; ""
// for any other kind.
std::pair<std::string, int> SetOfFastening(const std::string& kind, int index);

// Arm `other`'s moving set as the obstacles of the other arm of such a pair,
// with the pairs' marks (layout/layout_scene.h, Obstacle). `other_sets`: it
// is the arm that sets the part, and the fastener's set moves against these;
// else it is the fastener, and the setter's set does.
std::vector<Obstacle> SeatObstacles(const LayoutScene& scene, int other, const std::string& tool,
                                    const std::string& held, bool other_sets);

// The checker's rows of the fastener waiting at its work pose while its part
// comes down (above). `points`: the checker's solved points of one place.
std::vector<CheckRow> SeatRows(const LayoutScene& scene, const std::vector<SolvedPoint>& points,
                               double clearance_m);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_SEAT_PAIRS_H_
