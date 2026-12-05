// The rover's figures from interfaces/rover_envelope.json; see rover_machine.h.
#include "field_placement/rover_machine.h"

#include <cmath>
#include <cstdlib>
#include <string>

#include "interfaces/rover_envelope.h"

namespace cell::field_placement {
namespace {

RoverMachine Load() {
  const char* path = std::getenv("ENVELOPE_PATH");
  const auto env = interfaces::RoverEnvelope::Load(path != nullptr ? path : "interfaces/rover_envelope.json");
  RoverMachine r{};
  r.mass = env.value("mass");
  r.length = env.value("length");
  r.width = env.value("width");
  r.height = env.value("height");
  r.ground_clearance = env.value("ground_clearance");
  r.track = env.value("track");
  r.wheelbase = env.value("wheelbase");
  // Half the masts' spacing (run 176: mast_y need not be symmetric about
  // the bay's centre; task 181 places the bay's CoG off the masts' midpoint).
  r.hold_half = (env.value("mast_y_max") - env.value("mast_y_min")) / 2.0;
  r.side_shift = env.value("cradle_side_shift_max");
  r.axis_min = env.value("tube_axis_height_min");
  r.axis_max = env.value("tube_axis_height_max");
  r.roll_max = env.value("rotation_max");
  r.end_height_difference = env.value("end_height_difference");
  r.axial_travel = env.value("axial_travel");
  r.accel_travel = env.value("accel_travel");
  r.speed_travel = env.value("speed_travel");
  r.grip_force = env.value("grip_force");
  return r;
}

}  // namespace

const RoverMachine& Rover() {
  static const RoverMachine rover = Load();
  return rover;
}

double HoldHalfSpan() { return Rover().hold_half; }

double TyreZetaFor(double k) {
  if (k < 225e3) return 0.14;
  if (k < 400e3) return 0.10;
  return 0.05;
}

}  // namespace cell::field_placement
