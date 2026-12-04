// The checker's rows of base "rover_lane" (layout/layout_rover.h): the rover's
// own rows, the ways as the rover's moves, and the variants at the ends of
// the rover's position error.
//
// The rover's rows (check "rover", RoverRows), made once:
//   lane                 the rover in the lane at its narrowest
//                        (rover_lane.width_lo_m, platform "b" moved, as the
//                        gap rows move it) and at the ends of its position
//                        error across: the least of the two clearances
//                        between the body's sides and the platforms' long
//                        sides, limit clearance_m;
//   payload              the finished bay's mass (bay::kBayMass, 410.3 kg)
//                        against payload_kg;
//   tube axis height     the tube's axis_z inside tube_axis_min_m ..
//                        tube_axis_max_m: the lesser distance to either end,
//                        limit 0;
//   deck below the tube  axis_z less height_m, limit deck_below_axis_m;
//   lane, heading        when the heading is checked (HeadingChecked,
//                        layout/layout_rover.h): as "lane", the body turned
//                        by heading_error_deg about its centre, so that it
//                        spans width_m cos h + length_m sin h across; limit
//                        clearance_m (a lane that leaves out the heading
//                        fails here: r1's 1.750 m, run 166);
//   second rover         with two rovers (TwoRovers): the bay going out
//                        from the last stage along bay_out_path and the next
//                        tube coming in along tube_in_path from the feeder,
//                        both from the bay out's start at their own way's
//                        constant speed, each on its rover: the least gap
//                        along the lane between the loads and the bodies,
//                        limit clearance_m.
// The variants (check "rover", RoverVariants): reach, clearance, ways, port
// and approach made again at every stage with the rover and the tube moved
// by MovedRover to the ends of its position error: across
// +/-position_error_across_m, along +/-position_error_along_m, and the four
// corners (a direction whose error is 0 is left out); when the heading is
// checked, turned by +/-heading_error_deg about the body's centre (MovedRover's
// yaw), alone with every kind, and at the ends of the across error with the
// ways only: the rover drives in, between stages, out and back at its
// heading error, while at its place the masts' align holds the tube within
// +/-0.25 deg (run 166) and the across variants already move it 0.10 m. One
// row each, items "across +100 mm", "along -100 mm", "across +100 mm, along
// -100 mm", "heading +1.00 deg", "heading -1.00 deg, across +100 mm", ...,
// made as the gap rows are (layout/layout_check.h, "The gap"), against the same
// rows at the rover's place.
//
// The ways on this base (RoverWaysRows, in place of the "ways" rows of
// layout/layout_stage_rows.h). The rover's geoms (the holder's) travel with
// what it carries and are measured, moved, against everything else at
// clearance_m (SweepSpec::travels), never against what they carry; what
// is there is LayoutScene::WayObstacles' (every arm at its wait pose):
//   tube in              the tube and the rover along tube_in_path;
//   stage <s>: tube at rest
//                        as on two racks (layout/layout_stage_rows.h);
//   stage <s>: rover at rest
//                        the rover alone at the stage's place, path empty;
//   stage <a> to <b>     the tube with the bay as built and the rover moved
//                        to the next stage;
//   bay out              the bay and the rover along bay_out_path;
//   rover back           the rover alone, empty, from the drop-off to the
//                        feeder in a straight line (the drive back of the
//                        tube in; layout/layout_rover.h).
// So the rover fits the lane at every place it takes: these rows, the
// lane row and the variants.

#ifndef LAYOUT_LAYOUT_ROVER_ROWS_H_
#define LAYOUT_LAYOUT_ROVER_ROWS_H_

#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_scene.h"
#include "layout/layout_stages.h"

namespace cell::layout {

// The rover's own rows (above).
std::vector<CheckRow> RoverRows(const Layout& layout, double clearance_m);

// The variants at the ends of the rover's position error (check "rover").
std::vector<GapVariant> RoverVariants(const Layout& layout);

// The ways rows of one stage (`stage` null without staging); `end` is the
// bay as built at the stage's end.
std::vector<CheckRow> RoverWaysRows(const LayoutScene& scene, mjData* d,
                                    const Layout& layout,
                                    const StageScope* stage, const Built& end,
                                    double clearance_m, double step_m);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_ROVER_ROWS_H_
