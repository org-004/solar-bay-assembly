// The rover beneath the modules as task 146 places a bay with it: every
// figure of the machine that interfaces/rover_envelope.json sets, read from
// that file through interfaces/rover_envelope.h (no copy here), and the
// figures the envelope leaves to the placement model, each with its source.
//
// The envelope's file is read once per process, from $ENVELOPE_PATH when it
// is set, else "interfaces/rover_envelope.json" relative to the working
// directory (a Bazel target that uses this lists
// //interfaces:rover_envelope.json in its data; `bazel run` and `bazel test`
// start in the runfiles' root). A file that is missing or a figure that is
// not set throws (interfaces/rover_envelope.h): nothing computes with a guess.
#ifndef FIELD_PLACEMENT_ROVER_MACHINE_H_
#define FIELD_PLACEMENT_ROVER_MACHINE_H_

namespace cell::field_placement {

struct RoverMachine {
  // From interfaces/rover_envelope.json (run 140's machine, landed by run 145).
  double mass;              // kg, without payload
  double length, width;     // m, the body
  double height;            // m, overall at rest (the cradles lowered)
  double ground_clearance;  // m
  double track, wheelbase;  // m
  double
      hold_half;  // m, (mast_y_max - mast_y_min) / 2: each cradle's centre from the masts' midpoint
  double side_shift;          // m, cradle_side_shift_max (each cradle, +-)
  double axis_min, axis_max;  // m, tube_axis_height_min/max: the held tube's axis over the ground
  double roll_max;            // rad, rotation_max (the driven roll at one clamp, +-)
  double end_height_difference;  // m, between the bay's ends (pitch by the masts' difference)
  double axial_travel;           // m, along the axis by driving
  double accel_travel;           // m/s^2, the drive's acceleration limit, laden
  double speed_travel;           // m/s, the drive's top speed, laden
  double grip_force;             // N per cradle
  // Task 215: the parallel-park entry's steering (runs 140, 161, 162).
  double steering_lock;  // rad, each wheel either way (counter-phase four-wheel steer)
  double steering_rate;  // rad/s, the entry's design rate (90 deg/s)
  // Task 486: the rover everything counted (mass_counted, against the gate
  // of 2,600 kg), the sun shrouds' masses (441: J at the joint, F at the far
  // saddle; on the carriage, shrouds.h), the time J's P1 skirts and tray take
  // to close before P1's snapshot, and that snapshot's capture (the PRO S).
  double mass_counted;                        // kg
  double shroud_joint_mass, shroud_far_mass;  // kg
  double shroud_close;                        // s
  double snapshot_capture;                    // s
};

// The envelope's figures (read once; throws when the file or a figure is missing).
const RoverMachine& Rover();

// The cradle's centre from the masts' midpoint along the bay (half the
// masts' spacing): the near cradle (hold_3, or hold_2 for the 8-module bay of
// task 181) at -HoldHalfSpan(), the far one at +HoldHalfSpan().
double HoldHalfSpan();

// The bay of `modules` modules as the envelope gives it (run 194,
// interfaces/rover_envelope.json "bays"): the holds its cradles grip, plain
// end's first, and where the cradles grip it from the bay's centre, + toward
// the neck end (the 8-module bay: hold_2/hold_6, -2.860 / +1.716 m). Throws
// std::out_of_range when the envelope has no such bay.
struct BayGrip {
  int near_hold, far_hold;
  double cradle_near, cradle_far;  // m, from the bay's centre
};
const BayGrip& EnvelopeBayGrip(int modules);

// What the envelope leaves open, as the placement model takes it (each with
// its source; der derived, pub published, ours assumed).
// The masts (task 217, the default since; interfaces/rover_envelope.json
// mast_speed and mast_accel): run 179's LL30 reeved 2:1 in the 4-stage guide
// (pub/der), 0.40 m/s and 2 m/s^2 at the cradle, 5 kN, simulated by task 184;
// The tip's lateral stiffness per mast (task 236 puts run 235's central
// values in the scene): 640 kN/m at the hand-over (L 1.48 m from the mast's
// base; der: plate and pad formulae over the guide's sections, which are
// ours; bracket 206-2,167 kN/m), ratio 0.031 of critical (pub: a loaded
// forklift mast's measured decay; bracket 0.005-0.05). One value over the
// stroke (235 finds k falling to 85 kN/m at the entry's raised 2.0 m: not
// modelled). Run 158's 52 kN/m and ratio 0.05 (ours) before task 236.
inline constexpr double kMastSpeed = 0.40;
inline constexpr double kMastAccel = 2.0;
inline constexpr double kMastLateralK = 640e3;
inline constexpr double kMastLateralZeta = 0.031;
// Task 217: P7's turn brakes at the masts at kLowerAccel (m/s^2; it
// accelerates at the full kMastAccel) and aims kLowerOvershoot (m) below the
// far saddle's seat as the camera senses it, so that the far end lands while
// the turn still brakes instead of under P7.2's admittance at up to 0.1 m/s.
// Task 184 had to brake at 0.3 with no overshoot: the landing's axial joint
// force reached 1,531 N in draw 79 of the 8-module bay at 150 kN/m at 0.4.
// With the overshoot: 914 N at 1.0, 938 N at 2.0 (draw 79). Above 1.0 the
// heavy cradle binds in P7.1: Z6 2,757 N at 1.0, 2,872 N at 1.25, 3,020 N
// (> 3,000) at 1.5 in draw 25 of the 8-module bay at 150 kN/m.
inline constexpr double kLowerAccel = 1.0;
inline constexpr double kLowerOvershoot = 0.003;
// Run 158's masts (makers' data, SERAPID LinkLift LL30 unreeved), the
// default until task 217: 0.20 m/s and 1 m/s^2, P7 braking 0.4 m/s^2 and no
// overshoot (placement_sweep --slow-masts).
inline constexpr double kSlowMastSpeed = 0.20;
inline constexpr double kSlowMastAccel = 1.0;
inline constexpr double kSlowLowerAccel = 0.4;
// Along the row the two masts and the clamped tube act as one frame: run 160
// found the bay's along mode at 6.96 Hz with the rover held rigid; with the
// 450 kg at the grips that is k = 450 (2 pi 6.96)^2 = 861 kN/m (der from 160).
inline constexpr double kMastAlongK =
    450.0 * (2 * 3.14159265358979 * 6.96) * (2 * 3.14159265358979 * 6.96);
inline constexpr double kMastZeta = 0.05;  // ours
// The tyres (run 128, pub): vertical 150 / 300 / 500 kN/m per wheel, zeta
// 0.14 / 0.10 / 0.05 (soil / central / hard ground); 300 the default. Side
// and fore-aft stiffness 0.5 and 0.85 of vertical (run 160's central ratios,
// pub for other small tyres).
inline constexpr double kTyreLateralRatio = 0.5;
inline constexpr double kTyreAlongRatio = 0.85;
double TyreZetaFor(double vertical_stiffness);
// Task 414: a wheel's tyre (N/m) on ground of cone index ci_mpa: the tyre in
// series with the ground's spring under it, 2 E a / (1 - nu^2) with E = 3 CI
// (ours), a = 0.101 m (the wheel's 7.0 kN at 2.2 bar, der) and nu = 0.35
// (ours); field_placement/faults/spreads.csv's ground_ci row.
inline double GroundStiffness(double ci_mpa) {
  return 2.0 * (3.0 * ci_mpa * 1e6) * 0.101 / (1.0 - 0.35 * 0.35);
}
inline double OnGround(double tyre_k, double ci_mpa) {
  return ci_mpa > 0 ? 1.0 / (1.0 / tyre_k + 1.0 / GroundStiffness(ci_mpa)) : tyre_k;
}  // 128's zeta for the nearest of 150/300/500
// The cradles' side-shift, a linear module (run 140: not a forklift
// side-shifter): 2 m/s^2 at the cradle (run 104's 2 m/s^2, ours) and 0.5 m/s
// (ours). The driven roll: run 104's 2 m/s^2 at the bay's edge (1.191 m).
inline constexpr double kSideShiftAccel = 2.0;
inline constexpr double kSideShiftSpeed = 0.5;
// The swivel at each cradle (run 140): +-2 deg of the bay's yaw on the rover.
inline constexpr double kSwivelMax = 2.0 * 3.14159265358979 / 180.0;
// The clamp from below (run 158: SCHUNK PGN-plus-P 200-2, 0.28 s) opens
// before the masts lower clear of the tube; the drop that clears it (ours).
inline constexpr double kGripOpen = 0.28;
inline constexpr double kReleaseDrop = 0.020;
// The wheels and drive as the mass the drive's force moves before the tyres
// (ours: four 6.50-10 wheels and hubs, 25 kg each).
inline constexpr double kWheelMass = 100.0;

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ROVER_MACHINE_H_
