// The rover and the lane of base "rover_lane", as data: the structs that
// layout/layout.h's Layout holds for that base (Layout::rover, Layout::lane).
// They mirror the blocks "rover" and "rover_lane" of a layout file;
// layout/layout_rover.h's opening comment gives the form, the frame and the
// rules, and layout/layout_rover.cc reads them.
//
// They are in a header of their own so that layout/layout.h and
// layout/layout_parts.h stay within the size //tools:file_size_test allows.
// Include layout/layout.h, not this header: it includes this one.

#ifndef LAYOUT_LAYOUT_ROVER_PARTS_H_
#define LAYOUT_LAYOUT_ROVER_PARTS_H_

#include <array>
#include <map>
#include <string>
#include <vector>

namespace cell::layout {

// One figure of the rover: its value in the unit its name ends in, where it
// comes from ("published", "derived", "ours", or "provisional: ..." for a
// figure of a proposal the owner has not approved) and the source.
struct RoverFigure {
  double value = 0.0;
  std::string basis;
  std::string source;
};

// The lane between the two platforms (base "rover_lane"): its width as set
// down, and the tolerance of how the platforms are set down, as
// TwoFlatRacksState's gap (layout/layout_parts.h).
struct LaneState {
  std::string end_frames;    // "taken_off" or "dropped", both platforms.
  double width_m = 0.0;      // Nominal width between the long sides.
  double width_lo_m = 0.0;   // The tolerance of the width as set down:
  double width_hi_m = 0.0;   //   from width_lo_m to width_hi_m.
  double misalign_m = 0.0;   // Platform "b" along Y, either way.
  std::string note;
};

// The rover (base "rover_lane"): a four-wheeled vehicle in the lane that
// brings the tube in, holds it while the bay is built on it and carries the
// bay out. Its figures by name (RoverFigureNames(), layout/layout_rover.h).
struct Rover {
  // "" (absent in the file): a body under the tube with a mast to each
  // cradle (run 093). "portal": run 105's straddle portal, form (b'), whose
  // figures are read from interfaces/rover_envelope_105_portal.json
  // (superseded by run 145; layout/layout_rover.h, "The portal").
  std::string form;
  std::string does;
  std::map<std::string, RoverFigure> figures;
  std::vector<int> grips;      // The stretches bay_hold_<k> its cradles hold.
  double grip_length_m = 0.0;  // How long a piece of each, centred.
  int angle_pin_hold = 0;      // The grip whose roll lock fixes the angle.
  // The tube's offsets from its place at the first stage along the way in
  // (from where the rover takes it at the feeder to [0, 0, 0]) and from its
  // place at the last stage along the way out (from [0, 0, 0] to where the
  // rover lets the bay go).
  std::vector<std::array<double, 3>> tube_in_path, bay_out_path;
  // Rovers that work the lane: 1, or 2 when a second follows the first in
  // (field "rovers", layout/layout_rover.h), with the basis of that choice.
  int rovers = 1;
  std::string rovers_basis;
  // Whether its checked shape has the envelope's four wheels (task 436): the
  // body form of a line (a layout with "line", layout/layout_line.h). The
  // cells before the lines keep the body alone, as they were registered on
  // run 140's 0.58 m wheel, inside the body.
  bool wheels = false;
  std::string feeder;          // In words: where it takes a tube.
  std::string drop_off;        // In words: where it leaves a bay.
  std::string basis;
  std::string source;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_ROVER_PARTS_H_
