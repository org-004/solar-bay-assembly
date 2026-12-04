// The reader of a layout on base "rover_lane" (layout/layout_rover.h gives the
// form). layout/layout.cc's ReadLayout hands such a file here; this reads the
// blocks "rover_lane" and "rover", refuses what the base does not have, and
// reads the rest as a layout on "two_flat_racks" in which the lane is the
// gap and the rover gives the holder, the ways and the staging's transfer
// time (layout/layout_rover.h, "The rover in the layout", "The rover's moves").
//
// What it refuses, each with the field's path: a "holder", "tube_in",
// "bay_out" or "two_flat_racks" field; a staging's transfer_s, or a stage's
// grips, angle_pin_hold or angle_pin_by; a lane whose width is not within
// its tolerance (0 < width_lo_m <= width_m <= width_hi_m) or whose
// misalignment is negative; a rover without one of its figures or with an
// unknown one; a figure without a value, a basis or a source, a basis that
// is not "published", "derived", "ours" or "provisional...", a size, mass,
// payload, speed, acceleration or holding figure that is not above zero, or
// an error or time below zero; no grip, a grip of a stretch that does not
// exist or given twice, an angle_pin_hold that is not a grip, a grip length
// not above zero; a rover shorter than the spread of its masts; a path of
// fewer than two points, a tube_in_path that does not end at [0, 0, 0] or a
// bay_out_path that does not start there.

#ifndef LAYOUT_LAYOUT_ROVER_READ_H_
#define LAYOUT_LAYOUT_ROVER_READ_H_

#include <nlohmann/json.hpp>

#include "layout/layout.h"

namespace cell::layout {

// Reads the top-level object `top` of a layout on "rover_lane"; `read` reads
// a layout on the other bases (layout/layout.cc's ReadLayout). Throws
// LayoutError (layout/layout_read.h) or std::runtime_error naming the field.
Layout ReadRoverLaneLayout(const nlohmann::json& top,
                           Layout (*read)(const nlohmann::json&));

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_ROVER_READ_H_
