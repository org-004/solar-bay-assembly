// The transport rows "rack a stowed apart" and "rack b stowed apart" (run
// 131): no two things stowed on one platform go into each other in transit.
//
// The other transport rows (src/layout_rows.h) hold every stowed geom
// inside its platform's envelope, above its deck and clear of the gap, and
// each thing that does not move standing on the deck; none of them looks at
// two things on one platform against each other. Run 125 moved the pin
// arms' beams and the pin lane on platform a of rover_cell_v2_ma2 by box
// arithmetic to make room for a second module arm's beam, unchecked. These
// rows check it, opt-in, on a layout on two platforms (base "two_flat_racks"
// or "rover_lane") that gives "stowed_apart": true (src/layout.h), in the
// stowed model the transport rows build (InTransit: what works on the lane
// floor moved by its transit_shift_m). Opt-in because the scorecards count
// the checker's rows (docs/scorecard.md), and a committed scorecard does not
// change; every committed two-platform layout passes them (run 131).
//
// A thing is one of what the platform carries, each by the platform its
// layout names (its "rack"): an arm with its links at its stow pose and
// stow_track, its carriage, its beam, the tool on its flange, its tools
// waiting on the carriage and any part it holds; a stock (its boxes); an
// item that travels (its boxes); the holder when it travels. The geoms of
// one thing are not measured against each other (a carriage runs on its
// beam; an arm's links touch by design). Every pair of two things on the
// platform is measured by the layout code's one distance function
// (LeastDistanceIn, src/layout_scene.h: mj_geomDistance, convex hulls for
// meshes), out to 1 m. The row's figure is the least distance, the limit 0:
// it fails only where two things go into each other (touching passes, as
// a box set on another does); the detail names the pair. A platform with
// fewer than two things passes with the figure 1.000 (nothing within 1 m).

#ifndef SRC_LAYOUT_STOWED_H_
#define SRC_LAYOUT_STOWED_H_

#include <string>
#include <vector>

#include "src/layout.h"
#include "src/layout_check.h"
#include "src/layout_model.h"
#include "src/layout_scene.h"  // mjModel, mjData and LeastDistanceIn.

namespace cell::layout {

// One thing on a platform and its geoms in a model made by LoadLayoutModel.
struct StowedThing {
  std::string name;  // "arm pin_arm_a", "stock pins", "item pin_lane", "holder".
  std::vector<int> geoms;
};

// The things that stand on platform `rack` ("a" or "b"), in the layout's
// order: arms, the holder, stocks, items.
std::vector<StowedThing> StowedThings(const Layout& layout, const LayoutHandles& h,
                                      const std::string& rack);

// The row "rack <rack> stowed apart" of the stowed model (m, d), its
// kinematics done: the least distance between two of the platform's things.
CheckRow StowedApartRow(const Layout& layout, const mjModel& m, mjData* d,
                        const LayoutHandles& h, const std::string& rack);

}  // namespace cell::layout

#endif  // SRC_LAYOUT_STOWED_H_
