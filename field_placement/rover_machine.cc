// The rover's figures from interfaces/rover_envelope.json; see rover_machine.h.
#include "field_placement/rover_machine.h"

#include <cmath>
#include <cstdlib>
#include <map>
#include <stdexcept>
#include <string>

#include "interfaces/rover_envelope.h"

namespace cell::field_placement {
namespace {

// m/s: the entry's drive speed, the envelope's speed_travel before task 355.
constexpr double kEntryDriveSpeed = 1.0;

const interfaces::RoverEnvelope& Envelope() {
  static const interfaces::RoverEnvelope envelope = [] {
    const char* path = std::getenv("ENVELOPE_PATH");
    return interfaces::RoverEnvelope::Load(path != nullptr ? path
                                                           : "interfaces/rover_envelope.json");
  }();
  return envelope;
}

RoverMachine Load() {
  const interfaces::RoverEnvelope& env = Envelope();
  RoverMachine r{};
  r.mass = env.value("mass");
  r.length = env.value("length");
  // Task 486: the envelope's width (1.29 m, run 352's body) as the scene's
  // body; 355 to 464 kept 1.40 m (its roll and yaw inertia move placed_s).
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
  // Task 355: the envelope's speed_travel is 2.0 m/s with the suspension
  // unlocked; the entry is driven locked, and its speed is a placement
  // question, so the scene keeps today's 1.0 m/s (run 099) until a placement
  // task sets it.
  r.speed_travel = kEntryDriveSpeed;
  r.grip_force = env.value("grip_force");
  r.steering_lock = env.value("steering_lock");
  r.steering_rate = env.value("steering_rate");
  r.mass_counted = env.value("mass_counted");
  r.shroud_joint_mass = env.value("shroud_joint_mass");
  r.shroud_far_mass = env.value("shroud_far_mass");
  r.shroud_close = env.value("shroud_close_time");
  r.snapshot_capture = env.sensor_value("snapshot_camera", "capture_time");
  return r;
}

}  // namespace

const RoverMachine& Rover() {
  static const RoverMachine rover = Load();
  return rover;
}

double HoldHalfSpan() { return Rover().hold_half; }

const BayGrip& EnvelopeBayGrip(int modules) {
  static const std::map<int, BayGrip> grips = [] {
    std::map<int, BayGrip> out;
    const interfaces::RoverEnvelope& env = Envelope();
    for (const interfaces::EnvelopeBay& b : env.bays()) {
      out[b.modules] = {b.near_hold, b.far_hold, env.cradle_y_near(b.modules),
                        env.cradle_y_far(b.modules)};
    }
    return out;
  }();
  const auto it = grips.find(modules);
  if (it == grips.end()) {
    throw std::out_of_range("rover envelope: no bay of " + std::to_string(modules) + " modules");
  }
  return it->second;
}

double TyreZetaFor(double k) {
  if (k < 225e3) return 0.14;
  if (k < 400e3) return 0.10;
  return 0.05;
}

}  // namespace cell::field_placement
