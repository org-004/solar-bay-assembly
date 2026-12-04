// The placement of run 104 run in MuJoCo: the scene of placement_model.h, a
// sensor model in front of the controller of placement_control.h, the gates a
// placement must pass, and the measures (seconds per phase, residual
// vibration, forces and strokes per cradle axis). This file is the harness and
// the scorer: it reads the simulation's truth to make sensor data and to judge
// the gates; the controller never sees it (principle P3).
//
// Sensors (ours): the camera gives a frame every 10 ms, delivered 20 ms after
// it is taken, with noise sigma 0.05 mm on the neck tip's position, 0.01 deg
// on each of its angles and 0.5 mm on the saddle's seat; encoders exact; axis
// forces with sigma 5 N.
//
// The controller steps every 0.5 ms; the physics in steps of the model's time
// step between (run 117: 0.05 ms for the bays' axial chain, ten per control
// step; run 108's lumped springs at 0.5 ms).
//
// Before t = 0 (the arrival) the scene settles 1.0 s with the servos holding
// the arrival's command and twenty times the damping, so that both bays sag
// and the portal sinks on its tyres before the clock starts.
//
// Gates (a placement counts only when all hold):
//   inserted (axial): at fastening (P8, the release instant) and 0.5 s after
//     release, the end face's rim within 0.43 mm of the shoulder at its
//     nearest point (the rivet holes' axial play, field.md, read as the
//     plain end's depth). The insertion's force is capped by the controller.
//     A seated joint carries the bays' bending moment and tilts to its
//     clearance (c / 100 mm, 0.57 deg at c = 1 mm): the face then touches the
//     shoulder on one side and opens r * tilt at 90 deg from it. That spread
//     is measured and reported (hole_spread_mm), not gated (run 104's
//     reading; see its report).
//   roll: the bays' rivet holes within 0.40 deg in roll, at P8 and after;
//   seated: at release every cradle axis under 150 N (unloaded); 0.5 s after,
//     the new bay's far point within 5 mm of its seat and saddle B carrying
//     at least a quarter of its weight;
//   and the controller did not stop on a failure of its own.
// Run 119, with the latch (RunSettings::latch, the default): its force acts
// between the plain end's last body and the neck's every physics step and
// counts in the net axial joint force before release; the camera also reads
// the latch's knob (the pin's distance from its stop, sigma 0.05 mm, with the
// frames' 10 ms and 20 ms latency, ours), and P8 releases only once it sees
// the pin at its stop ("latch: not engaged" when it does not within 0.5 s).
// No roll lock engages at release: the pin holds the bays. The run goes on
// to 2.0 s after release (the portal's drive-off, ours; the grips have let go,
// so nothing of the portal touches the bay) and two more gates hold: the
// pin's tip met the lead-in, not the neck's end ("latch: stubbed on the
// neck's end"), and the pin is still at its stop 2.0 s after release ("latch:
// lost after release"). The neck hole's diameter and both holes' positions
// are drawn per draw (SampleDraw, after the other errors).
//
// Draws: each error uniform within its bounds (ours: the bounds as given,
// spread evenly), seeded by (seed, index) through core/portable_random.h.
#ifndef FIELD_PLACEMENT_PLACEMENT_RUN_H_
#define FIELD_PLACEMENT_PLACEMENT_RUN_H_

#include <array>
#include <cstdint>
#include <string>

#include "field_placement/latch_model.h"
#include "field_placement/placement_control.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

struct RunSettings {
  ModelSettings model;
  bool shaped = true;
  bool stabilised = false;  // the inclinometer in every phase (run 108's R5)
  double entry_speed = 0.06, cruise_speed = 0.25, seat_speed = 0.003;  // P6 (ours; run 127 entry)
  double seat_zone = 0.0004;                                           // P6 (ours, run 117)
  double pre_seat_zone = 0.001, pre_seat_speed = 0.02;                 // P6 (ours, run 117)
  double junction_speed = 0.06;                                        // P6 (ours, run 127)
  bool pitch_to_y = true;                                              // P6 (run 117)
  bool per_axis_shaping = true;                                        // P2, P5 (run 117)
  std::array<int, kAxes> axis_modes = {kAxisModes[0], kAxisModes[1], kAxisModes[2],
                                       kAxisModes[3], kAxisModes[4], kAxisModes[5]};
  int lower_modes = kModeOverhang;                          // P7 (run 117)
  int approach_modes = kModeOverhang;                       // P6 (run 117)
  double lower_overshoot = 0.0, admittance_scale = 0.75;              // P7 (run 117)
  double lower_accel = 0.4;                                            // P7 (ours)
  // Run 119: the spring latch of latch_model.h fastens the bays (P8 checks
  // it); false: run 117's ideal roll lock at release.
  bool latch = true;
  LatchDesign latch_design;
  // Run 119's hold test: from 0.1 s after release, ramped over 0.2 s, a pull
  // on the new bay away from the shoulder along the neck's axis (N; 109's
  // 597 N, a bay on a 15 % grade) and a moment about it (N m; 109's 112 N m,
  // wind at 5 m/s). Zero by default: the placement's own figures have none.
  double hold_pull = 0, hold_moment = 0;
  // Run 127 (placement_control.h): P2's standoff, P3's settle window, P6's
  // slide acceleration, braking and its period.
  double standoff = kStandoff, settle_window = kSettleWindow;
  double slide_accel = 2.0, slide_decel = 2.0;
  double slide_period = 0;  // s (run 127)
  bool trace = false;  // print a line of state every 50 ms to stderr
  std::string frames;  // when set, a CSV of points in the side view every 40 ms to this file
};

struct Placement {
  bool counts = false;
  std::string gate;  // the first gate that failed, or ""
  std::array<double, kPhases> phase_s{};
  double seconds = 0;           // arrival to release
  double face_gap_mm = 0;      // nearest rim point to the shoulder, worse of P8 and after
  double hole_spread_mm = 0;   // the rim's gap 90 deg from the contact, at P8
  double joint_tilt_deg = 0;   // the bays' axes at the joint, at P8
  double roll_error_deg = 0, far_error_mm = 0, saddle_share = 0;
  double neck_tilt_deg = 0;     // the placed neck's pitch at arrival
  double bay_residual_mm = 0;   // the near end's vibration about the bay's span after P2
  double portal_residual_mm = 0;  // the portal's roll at the joint's height after P2
  double pitch_residual_mm = 0;   // the portal's pitch at the joint (5.3 m out) after P2
  double penetration_mm = 0;      // deepest joint contact
  int penetration_stage = 0;      // 10 * phase + step where it was deepest
  double peak_axial_n = 0;        // net joint contact force along the axis, arrival to release
  int peak_axial_stage = 0;       // 10 * phase + step where it peaked
  double peak_axial_gap_mm = 0;   // the end face's distance from the shoulder then
  double peak_contact_n = 0;      // run 104's figure: the largest single contact's axial force, P6
  double peak_seat_n = 0;         // run 117: the net axial joint force's peak in P6 (the seat)
  int peak_seat_stage = 0;
  // Run 127: the net axial joint force's peak in P6 with the face more than
  // 3 mm from the shoulder (the tip, the lead-in and the neck, not the seat),
  // and the face's distance from the shoulder then.
  double peak_lead_n = 0, peak_lead_gap_mm = 0;
  // Run 127: the box rings' catch: in P6, the largest axial share of a single
  // joint contact whose normal is within 45 deg of the neck's axis (more
  // axial than the lead-in's 30 deg face gives, 60 deg from it), away from
  // the seat (face > 3 mm from the shoulder), and the face's distance then.
  double peak_catch_n = 0, peak_catch_gap_mm = 0;
  // Run 127: from arrival until P6 starts, the least distance along the
  // neck's axis from its tip to the plain end's face (its outer rim's
  // nearest point; negative: past the tip) and the end's offset from the
  // neck's axis then (mm).
  double tip_clear_mm = 1e9, tip_clear_offset_mm = 0;
  std::array<double, 6> peak_force{};  // N: X3 X7 Z3 Z7 Y, roll N m
  std::array<int, 6> peak_stage{};     // 10 * phase + step of each peak
  std::array<double, 6> stroke{};      // m: X3 X7 Z3 Z7 Y, roll rad (largest |.|)
  // Run 119, the latch (zero without it).
  double latch_snap_s = -1;      // when its pin first reached its stop in the neck's hole (truth)
  bool latch_engaged = false;    // at its stop in the hole at release (truth)
  bool latch_held = false;       // still there kLatchHold after release
  bool latch_stubbed = false;    // its tip met the neck's end below the lead-in
  double latch_cam_n = 0;        // its largest force along the axis in P6 (the lead-in, the neck, the hole)
  double latch_cam_gap_mm = 0;   // the face's distance from the shoulder then
  double latch_offset_mm = 0;    // the pin's axis from the neck hole's centre at release
  double latch_window_mm = 0;    // the offset its diameter at the neck's surface allows there
  double latch_depth_mm = 0;     // the pin's tip past the neck's surface, least from release on
  double latch_pin_p7_n = 0;     // the pin's largest load on a hole's wall or edge, P7 and P8
  double latch_pin_release_n = 0;  // the same from release to kLatchHold after
  bool latch_chamfer_loaded = false;  // a load after release on the chamfer, not the diameter
};

Draw SampleDraw(std::uint32_t seed, int index);

Placement RunPlacement(const Draw& draw, const RunSettings& settings);

// R2: the new bay's first bending frequency clamped at hold_3/hold_7 (Hz) and
// the portal's roll frequency with the bay (Hz), each from a ring-down.
double BayBendingHz();
// The same ring-down with the tips pushed opposite ways and/or the near tip's
// height read in the world (so that the portal's share shows).
double BayModeHz(bool antisymmetric, bool world);
double PortalRollHz();
double PortalPitchHz();  // the portal's pitch on its tyres (the controller's 2nd shaper)
double PortalModeHz(const char* tyre_joint);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_RUN_H_
