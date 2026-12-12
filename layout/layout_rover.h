// Base "rover_lane": two 20 ft platforms with a lane between them, and a
// rover in the lane that brings the tube in, holds it while the bay is built
// on it and carries the bay out (the rover cell, rover_cell/README.md).
//
// The form. A layout on this base has the fields of a layout on
// "two_flat_racks" (layout/layout.h, "Two racks"), with three differences:
//   - "rover_lane" in place of "two_flat_racks": end_frames, width_m (the
//     lane between the platforms' long sides, set by the layout),
//     width_lo_m and width_hi_m (its tolerance as set down), misalign_m
//     (platform "b" along Y either way) and note. The platforms are the two
//     20 ft flat racks of bay/flat_rack.h, "a" on -X and "b" on +X, the lane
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
//     The body form (run 093) reads nothing from interfaces/; the portal
//     (below) reads its figures of the shared envelope there.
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
// two-rack layouts); and, for a line's rover (Rover::wheels; the cells
// before the lines keep the body alone), four wheels at the corners (task
// 436), each a box
// tyre_width_m across and tyre_diameter_m along and high, wheelbase_m /
// 2 along and wheel_track_m / 2 across from the body's centre: read from
// the envelope (BodyWheelFigures), they stand beyond the body's ends and
// above its top. Its figures give the holder the layout is checked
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
// Way's (layout/layout_parts.h); the drive back is the straight line from the
// drop-off to the feeder, both at their stages' places.
//
// The rover's position error. The rover stops within position_error_across_m
// across the lane and position_error_along_m along it of its place; the
// checker reruns reach, clearance, ways, port and approach with the rover and
// the tube moved to the ends of it (MovedRover; layout/layout_rover_rows.h).
// The heading (runs 166, 173): on a layout of the body form under C16
// (margins.work_clearance_m set; HeadingChecked) the checker also turns the
// rover and what it carries by +/-heading_error_deg about the centre of its
// body (MovedRover's yaw_rad), in the lane row "lane, heading" and in the
// heading variants (layout/layout_rover_rows.h). Elsewhere heading_error_deg
// is a figure of the form, not checked.
//
// Two rovers (field "rovers": {"count": 2, "basis"}, run 173; absent: one).
// A second rover grips the next tube at the feeder while the bay is built
// and follows the first in on the drive-through lane: the next tube_in
// starts with the bay_out (NextTubeStart, layout/layout_bays.h) and both
// run on the same path profile. The rover that carries the bay out keeps it
// (it takes it to the field), so the bay out has no release, and no rover
// drives back, so the tube in has neither the drive back nor the grip:
// tube_in_s is tube_in_path's time and bay_out_s bay_out_path's. The
// exchange from the bay out's start to the next clamp's end is then
// tube_in_path + align_s, against bay_out_path + grip_release_s + the drive
// back + grip_close_s + tube_in_path + align_s with one rover (run 163's
// derivation, docs/rover-cell-r1/bound_r1.py, case (b)). The checker's row
// "second rover" holds the two loads and bodies apart along the lane.
//
// The portal (rover "form": "portal", run 115). The shared rover of run 105,
// form (b'), now interfaces/rover_envelope_105_portal.json (superseded by
// run 145's rover beneath the modules; the portal cells stay on it until the
// rover cell re-lays them): a straddle portal whose
// crossbeams stand beyond the bay's ends, nothing of it over the bay or
// under the tube. Its figures of size, mass, payload, speed, tube height and
// roll are read from that file (PortalEnvelopeFigures; the file at
// RoverEnvelopePath()), never written in the layout: the layout's "figures"
// holds only PortalOwnFigureNames() (times, position errors, the roll lock,
// the shape of its members, ours) and is refused a figure the envelope
// gives. Its shape (RoverBoxes), centred on x = tube.axis_x and along Y on
// the bay (plain_end_y to plain_end_y + bay::kBayLength): a crossbeam at
// each end, width_m across, crossbeam_depth_m along Y, from free_height_m to
// height_m, its inner face beyond the bay's end by (length_m -
// 2 crossbeam_depth_m - bay::kBayLength) / 2; under each end of each
// crossbeam a leg, from the ground to free_height_m, across from
// inner_width_m / 2 to width_m / 2 (the wheels at track_m / 2 run under
// them); between the legs on each side a side member from
// side_member_bottom_m to side_member_top_m. At each grip a C-arm from the
// +X side member only: a post kRoverMast square on the side member's inner
// edge, from its top to the arm, and an arm c_arm_depth_m deep under the
// saddle from the saddle's -X edge to the post's outer face, then the saddle
// and the cheeks of the body form. The
// rows of check "rover" for a portal (layout/layout_rover_rows.h) add the frame
// beyond the bay and the modules between the legs, and leave out the deck
// below the tube (there is none).
//
// The lane floor (field "lane_floor" of an arm, a stock or an item; run
// 115). On this base an arm with its track, a stock or an item may stand on
// the lane's floor (z from 0) rather than on a platform: inside the portal,
// between its legs. It still names the platform it travels on ("rack") and
// gives {"transit_shift_m": [dx, dy, dz], "basis"}: in transit it stands on
// that platform, moved by the shift (InTransit), and the transport rows
// (envelope, on the deck, the gap, mass) check it there. While the cell
// works it stands where the file puts it: it does not move with platform
// "b" in the gap rows (MovedRackB), as the rover does not.

#ifndef LAYOUT_LAYOUT_ROVER_H_
#define LAYOUT_LAYOUT_ROVER_H_

#include <string>
#include <utility>
#include <vector>

#include "layout/layout.h"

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

// The names of the rover's figures, every one required: of the body form
// (written in the layout), and of a portal (PortalOwnFigureNames() written
// in the layout, the rest read from the envelope).
const std::vector<std::string>& RoverFigureNames();
const std::vector<std::string>& PortalFigureNames();

// Of a portal: the figures the layout writes, and those read from the
// envelope, each {figure, envelope field}; rotation_max_deg is the field
// rotation_max in degrees.
const std::vector<std::string>& PortalOwnFigureNames();
const std::vector<std::pair<std::string, std::string>>& PortalEnvelopeFigures();

// The portal's envelope file: $ROVER_ENVELOPE, else
// interfaces/rover_envelope_105_portal.json (run 105's portal, superseded by
// the rover beneath the modules in run 145 and kept for the portal cells)
// from the working directory (a program's runfiles, a test's).
std::string RoverEnvelopePath();

// The body form's wheels (task 436): figures read from the rover's envelope,
// never written in the layout, each {figure, envelope field}. RoverBoxes
// draws a box at each corner from them: tyre_width_m across, tyre_diameter_m
// along and high, centred wheelbase_m / 2 along from the body's centre and
// wheel_track_m / 2 across, standing on the floor.
const std::vector<std::pair<std::string, std::string>>& BodyWheelFigures();

// The body form's envelope file: $ENVELOPE_PATH, else
// interfaces/rover_envelope.json from the working directory.
std::string BodyEnvelopePath();

// Whether the rover is the portal.
bool IsPortal(const Rover& rover);

// Whether the checker turns the rover by its heading error (above): the
// body form, margins.work_clearance_m set and heading_error_deg above 0.
bool HeadingChecked(const Layout& layout);

// Whether a second rover follows the first in (above).
bool TwoRovers(const Layout& layout);

// A figure's value; throws std::out_of_range for a name the rover lacks.
double RoverValue(const Rover& rover, const std::string& name);

// Seconds to move `distance` from rest to rest at top speed `speed` and
// acceleration `accel`.
double DriveSeconds(double distance, double speed, double accel);

// The rover's moves and their times (the opening comment).
struct RoverMoves {
  double back_m = 0.0;  // The drive back, empty.
  double back_s = 0.0;
  double tube_in_m = 0.0;  // Across the ground along tube_in_path.
  double tube_in_s = 0.0;  // Back, grip, tube_in_path.
  double bay_out_m = 0.0;
  double bay_out_s = 0.0;           // bay_out_path, release.
  double transfer_s = 0.0;          // The longest move between stages, align_s in.
  std::vector<double> transfers_s;  // Each move between stages.
};
// `offsets` are the stages' tube_offset_m in order ({0} without staging).
RoverMoves RoverMovesOf(const Rover& rover, const std::vector<double>& offsets);

// The rover's boxes in the layout's frame with the tube at `tube`.
std::vector<Box> RoverBoxes(const Rover& rover, const TubePlace& tube,
                            int bay_modules = bay::kModuleCount);

// The layout as it travels: each thing on the lane floor moved by its
// transit_shift_m. Other bases, and layouts without one, unchanged.
Layout InTransit(const Layout& layout);

// The layout with the rover and the tube it holds moved (dx, dy) from their
// place: the tube's place and the holder's boxes. Only for "rover_lane".
// With yaw_rad, also turned by it about +Z through the centre of the
// rover's body box: the tube's yaw_rad and yaw_centre_y (runs 166, 173).
Layout MovedRover(const Layout& layout, double dx, double dy, double yaw_rad = 0.0);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_ROVER_H_
