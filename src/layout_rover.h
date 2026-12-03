// Base "rover_lane": two 20 ft platforms with a lane between them, and a
// rover in the lane that brings the tube in, holds it while the bay is built
// on it and carries the bay out (the rover cell, rover_cell/README.md).
//
// The form. A layout on this base has the fields of a layout on
// "two_flat_racks" (src/layout.h, "Two racks"), with three differences:
//   - "rover_lane" in place of "two_flat_racks": end_frames, width_m (the
//     lane between the platforms' long sides, set by the layout),
//     width_lo_m and width_hi_m (its tolerance as set down), misalign_m
//     (platform "b" along Y either way) and note. The platforms are the two
//     20 ft flat racks of src/flat_rack.h, "a" on -X and "b" on +X, the lane
//     taking the place of the gap: every rule of two racks holds (a thing
//     stands on one platform and names it; the transport rows per platform;
//     the gap rows, here the lane at the ends of its tolerance).
//   - "rover" in place of "holder", "tube_in" and "bay_out", which the file
//     may not have: does, figures, grips, grip_length_m, angle_pin_hold,
//     tube_in_path, bay_out_path, feeder, drop_off, basis, source.
//     "figures" holds every name of RoverFigureNames(), each
//     {"value", "basis", "source"}; the unit ends the name. A basis is
//     "published", "derived", "ours" or starts with "provisional" (a figure
//     of a proposal the owner has not approved, which the basis names).
//     Nothing here is read from interfaces/: only the owner sets the shared
//     envelope (interfaces/README.md), and its values are not set.
//   - In "staging" the stages have no grips, angle_pin_hold or angle_pin_by
//     and the block no transfer_s: the rover's grips hold the tube at every
//     stage and the rover drives it from stage to stage.
//
// The rover in the layout. It stands in the lane under the tube, centred on
// the tube's axis (x = tube.axis_x) and, along Y, on the middle of its
// grips; it moves with the tube at every stage. Its shape (RoverBoxes): a
// body width_m x length_m x height_m from the ground; at each grip a mast
// from the body's top to a cradle under the tube (a saddle grip_length_m
// long and two cheeks beside the tube, as the holder stands of the
// two-rack layouts). Its figures give the holder the layout is checked
// with (LayoutFromRover): the grips, angle pin, resists_nm and
// holds_within_deg are the rover's; clamp_s is align_s (the rover settles
// and locks the roll at its place); release_s is 0 (the rover keeps the
// bay; it lets it go at the drop-off, in the bay out); the holder does not
// travel on a platform (the rover is a vehicle of its own) and names no
// platform.
//
// The rover's moves and their times (RoverMoves). The tube in: the rover
// drives back empty from where it left the last bay to the feeder (one
// rover: the next tube cannot be in place before the last bay has left),
// closes its grips on a tube (grip_close_s) and carries it along
// tube_in_path. The bay out: it carries the bay along bay_out_path and lets
// it go (grip_release_s). A move between stages: the partly built bay over
// the difference of the stages' offsets, then align_s; staging.transfer_s is
// the longest of them. A leg of a path: its distance across the ground at
// the speed of what it carries (speed_unladen_m_s, speed_tube_m_s,
// speed_bay_m_s) and then its rise or fall at lift_speed_m_s, each from
// rest to rest at accel_m_s2 (DriveSeconds: d / v + v / a, or 2 sqrt(d / a)
// when the speed is not reached). The paths are the tube's offsets, as a
// Way's (src/layout_parts.h); the drive back is the straight line from the
// drop-off to the feeder, both at their stages' places.
//
// The rover's position error. The rover stops within position_error_across_m
// across the lane and position_error_along_m along it of its place; the
// checker reruns reach, clearance, ways, port and approach with the rover and
// the tube moved to the ends of it (MovedRover; src/layout_rover_rows.h).
// heading_error_deg is a figure of the form, not checked: the tube's frame
// has no yaw (src/layout.h, "The bay in a layout").

#ifndef SRC_LAYOUT_ROVER_H_
#define SRC_LAYOUT_ROVER_H_

#include <string>
#include <vector>

#include "src/layout.h"

namespace cell::layout {

inline constexpr char kRoverLaneBase[] = "rover_lane";

// The shape of the cradles, ours: as the holder stands of the two-rack
// layouts (a mast 0.16 m square, a saddle 0.22 m across and 0.04 m thick
// whose top is 0.5 mm under the tube, cheeks 0.03 x 0.065 m whose inner
// faces are 3 mm off the tube).
inline constexpr double kRoverMast = 0.16;
inline constexpr double kRoverSaddleWidth = 0.22;
inline constexpr double kRoverSaddleThickness = 0.04;
inline constexpr double kRoverSaddleGap = 0.0005;
inline constexpr double kRoverCheekWidth = 0.03;
inline constexpr double kRoverCheekHeight = 0.065;
inline constexpr double kRoverCheekGap = 0.003;

// Whether the layout's base is "rover_lane".
bool OnRoverLane(const Layout& layout);

// Whether the layout stands on two 20 ft platforms side by side: base
// "two_flat_racks" or "rover_lane" (the lane is the gap).
bool OnTwoPlatforms(const Layout& layout);

// The names of the rover's figures, every one required.
const std::vector<std::string>& RoverFigureNames();

// A figure's value; throws std::out_of_range for a name the rover lacks.
double RoverValue(const Rover& rover, const std::string& name);

// Seconds to move `distance` from rest to rest at top speed `speed` and
// acceleration `accel`.
double DriveSeconds(double distance, double speed, double accel);

// The rover's moves and their times (the opening comment).
struct RoverMoves {
  double back_m = 0.0;       // The drive back, empty.
  double back_s = 0.0;
  double tube_in_m = 0.0;    // Across the ground along tube_in_path.
  double tube_in_s = 0.0;    // Back, grip, tube_in_path.
  double bay_out_m = 0.0;
  double bay_out_s = 0.0;    // bay_out_path, release.
  double transfer_s = 0.0;   // The longest move between stages, align_s in.
  std::vector<double> transfers_s;  // Each move between stages.
};
// `offsets` are the stages' tube_offset_m in order ({0} without staging).
RoverMoves RoverMovesOf(const Rover& rover, const std::vector<double>& offsets);

// The rover's boxes in the layout's frame with the tube at `tube`.
std::vector<Box> RoverBoxes(const Rover& rover, const TubePlace& tube);

// The layout with the rover and the tube it holds moved (dx, dy) from their
// place: the tube's place and the holder's boxes. Only for "rover_lane".
Layout MovedRover(const Layout& layout, double dx, double dy);

}  // namespace cell::layout

#endif  // SRC_LAYOUT_ROVER_H_
