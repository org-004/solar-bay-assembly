// The placement of run 104 run in MuJoCo: the scene of placement_model.h, a
// sensor model in front of the controller of placement_control.h, the gates a
// placement must pass, and the measures (seconds per phase, residual
// vibration, forces and strokes per cradle axis). This file is the harness and
// the scorer: it reads the simulation's truth to make sensor data and to judge
// the gates; the controller never sees it (principle P3).
//
// Sensors: SensorSettings (task 219: a bought set by default, run 210; the
// scene's own camera of 100 Hz, 20 ms, sigma 0.05 mm / 0.01 deg before it,
// CameraSensor) give the neck's, the saddle's and the latch knob's frames;
// P1 reads one frame of a coarse snapshot sensor; encoders exact; axis
// forces with sigma 5 N (load cells, ours).
//
// The controller steps every 0.5 ms; the physics in steps of the model's time
// step between (run 117: 0.05 ms for the bays' axial chain, ten per control
// step; run 108's lumped springs at 0.5 ms).
//
// Before t = 0 (the arrival) the scene settles 1.0 s with the servos holding
// the arrival's command and twenty times the damping, so that both bays sag
// and the rover sinks on its tyres before the clock starts. Task 146: the
// clock starts at the hand-over pose of the entry (kEntrySeconds before it,
// replayed) with the entry's residual sway, and stops with the cradles clear
// of the tube (release, then P9); the measure is reported with and without
// the entry.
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
// frames' period and latency, SensorSettings), and P8 releases only once it sees
// the pin at its stop ("latch: not engaged" when it does not within 0.5 s).
// No roll lock engages at release: the pin holds the bays. The run goes on
// to 2.0 s after release (the rover's drive-off, ours; the grips have let go,
// so nothing of the rover touches the bay) and two more gates hold: the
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

#include "field_placement/entry_drive.h"
#include "field_placement/latch_model.h"
#include "field_placement/placement_control.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

// The model's modes at a tyre (the modes RoverModeHz and BayModeHz give at
// 150, 300 and 500 kN/m; the nearest of the three), with run 128's zeta.
// Task 185: the model's reference, for reporting and for the design table
// below; the controller is never given it at the scene's stiffness.
ShaperModes ShaperModesFor(double tyre_stiffness, const BayFigures& bay = NineModuleBay());

// Task 185: the controller's modes on a site whose tyres it has not sensed
// yet (its first bay there), for the bay it carries.
// A site's stiffness (150-500 kN/m, run 128) is not known to the rover, and
// its sensors could not measure the modes in time for P2's shapers (task
// 185's report: fits of the inclinometer's roll and pitch over P2's forced
// response and P3's free one missed by 30-400 %), while one table at every
// tyre rang the roll for seconds (300 kN/m's on 500: P3 5.2 s, draw 12) or
// let P6.1 meet the neck at 4.8 kN (on 150, draw 12). So each tyre-borne
// mode is shaped over its range on 150-500 kN/m (two ZVs, robust), and the
// windows and the slide's period follow its slowest end.
inline constexpr double kDesignTyreStiffness = 300e3;
ShaperModes DesignShaperModes(const BayFigures& bay = NineModuleBay());
// Task 224: the tyres the model's tables were built at (SiteIndex 0, 1, 2).
inline constexpr double kTableTyres[3] = {150e3, 300e3, 500e3};
// Task 224: each tyre-borne mode shaped over its range on the tables of
// tyres lo_k and hi_k (two ZVs), as DesignShaperModes does over all three.
ShaperModes RobustShaperModes(double lo_k, double hi_k, const BayFigures& bay = NineModuleBay());
// Task 185: the modes for the next bay on a site from what the rover sensed
// at its last release there (mode_sense.h). Task 224: a sensed index within
// kOnTable of a table's (0, 1, 2) gets that table, one ZV a mode; one
// between two tables gets both, robustly (RobustShaperModes): 185's
// interpolation at the index left 400 kN/m's across mode ringing (its zeta
// 0.05 shaped for 0.073: ~4 % of the move, 1.5 mm at the neck), P3's
// half-period window passed it, P4's mean sat in a trough and P6.1 met the
// neck 3.3 mm off axis at 5,679 N (9-module, draw 18). A fit the rover does
// not trust (SiteTrusted) gets the site's first-bay table (DesignShaperModes).
// So the settings change only at the tables and the band's edges, never
// inside a bracket: an index of 1.45 and one of 1.55 shape alike.
inline constexpr double kOnTable = 0.05;
ShaperModes SiteShaperModes(const SiteSense& site, const BayFigures& bay = NineModuleBay());

// Task 146: the entry, run 161's path at 90 deg/s with the lowering
// overlapped (run 162's entry162.py at STEER_RATE 90, R2; der): from the
// rover stopped in the aisle beside the bay's position, bay raised, to the
// hand-over pose, its settle to 1 mm included. Task 215: the entry is driven
// in the scene (RunSettings::drive_entry, entry_drive.h); this replayed
// figure is only the old comparison that placement_sweep prints beside the
// simulated one, labelled as replayed, with RunSettings::drive_entry false.
inline constexpr double kEntrySeconds = 5.60;
// The residual sway the replayed entry leaves at the hand-over (161's R_ACC,
// 1 mm at the bay; der 162: set by the bay's 6.40 Hz bending), imposed at
// t = 0 when the entry is not driven.
inline constexpr double kEntrySway = 0.001;

// Task 219: the sensors that see the joint, as fields of the run (flags on
// placement_sweep). The defaults are run 210's bought set:
//   P3-P8, laser line profilers, an LMI Gocator 2350 at the joint (or a
//   Keyence LJ-X8400) and a Gocator 2380 at the far saddle: frames at 200 Hz
//   (both makers publish 170 Hz-5 kHz); latency 10 ms ESTIMATED (no maker
//   publishes it; 210's estimate from exposure, frame and transfer; 50 ms is
//   its pessimistic bracket, task 219's R5); noise sigma 0.05 mm on the
//   neck tip's position and on the latch knob, 0.05 deg on each of the
//   neck's angles (ours, over the profilers' 2-5 um repeatability, for the
//   fit of a profile to the tube), 0.5 mm on the saddle's seat (2380's wider
//   field).
//   P1, a Zivid 2+ M60 snapshot (3D, 60-80 um point precision at its range):
//   the rover holds still for coarse_capture (0.30 s with HDR on galvanised
//   steel, 210) and the controller reads one frame of it, sigma 80 um and
//   0.05 deg, taken at the capture's midpoint and delivered at its end, in
//   place of five averaged frames. coarse_capture 0: P1 averages five
//   profiler frames, as the scene's camera did.
struct SensorSettings {
  double frame_period = 0.005;    // s
  double latency = 0.010;         // s, estimated
  double neck_sigma = 0.00005;    // m
  double angle_sigma_deg = 0.05;  // deg
  double saddle_sigma = 0.0005;   // m
  double pin_sigma = 0.00005;     // m
  double coarse_capture = 0.30;   // s
  double coarse_sigma = 0.00008;  // m
  double coarse_angle_deg = 0.05;  // deg
};
// The scene's camera to task 219 (ours, one camera for every phase): 100 Hz,
// 20 ms, sigma 0.05 mm / 0.01 deg, saddle 0.5 mm, pin 0.05 mm, P1 five frames.
SensorSettings CameraSensor();
// The sensors in one line ("sensor: ..."), for placement_sweep's outputs.
std::string SensorLine(const SensorSettings& s);

struct RunSettings {
  ModelSettings model;
  SensorSettings sensor;  // task 219
  // Task 215: the entry driven in the scene before the placement (from the
  // aisle, bay raised; entry_drive.h); false: the scene starts at the
  // hand-over pose with kEntrySway imposed (the replayed comparison).
  bool drive_entry = true;
  // Task 215: the driven entry waits for its sway to settle to 1 mm before
  // the hand-over (162's entry did); false: the placement starts as the
  // motion ends.
  bool entry_settle = true;
  // Task 236: the swivel's damping of the entry's sway and the gyro it reads
  // (entry_sway.h); damp false holds the swivel at zero as 215 did (no flag:
  // placement_sweep is at its 1,000 lines).
  SwayDamperSettings entry_damping;
  // Task 253: P1's snapshot (SensorSettings::coarse_capture) taken in the
  // driven entry's settle: the camera captures back to back from the end of
  // the motion (the commands held but the swivel's damping) and P2 starts at
  // the hand-over from the latest capture over by then, or from the one under
  // way as it ends. The hand-over's sensed bound covers the capture (its
  // window, one period of 0.9 of the slowest across mode, 0.62 s or more, is
  // longer than two captures). False: the capture starts at the hand-over.
  // Off (task 253): P1 0.30 -> 0 s, but P2 then starts on the entry's
  // ringing that P1's wait let decay: P5 3.27 s, three fine moves, in draw 37
  // of the 9-module bay at 500 kN/m, and with verify_fine false its P6
  // caught the neck's tip at 6,049 N axial (2 of 100 draws over a limit).
  bool p1_in_settle = false;
  // Task 236: the entry's lowering ends this long before its drive (s;
  // entry_path.h): the masts' ring has decayed by the hand-over (the bound's
  // vertical part at the end of the motion 4.3 -> 1.7 mm, 9 modules).
  double entry_lower_lead = 1.0;
  bool shaped = true;
  bool stabilised = false;  // the inclinometer in every phase (run 108's R5)
  double entry_speed = 0.03, cruise_speed = 0.15, seat_speed = 0.002;  // P6 (ours; task 146: 30, 150, 2 mm/s)
  // Task 363: the seat zone 0.55 mm (was run 108's 0.7). At 0.7 the command reached seat_speed
  // with the rim 0.17-0.54 mm short of the shoulder while the end rang about its command (+-0.3
  // mm, about 2.6 Hz) after the brake; from about 0.25 mm out (8 @ 300) the ring's swing back
  // held the rim gap over seat_gap + seat_band at 2 mm/s for 0.24-0.33 s more (the creep, P6 >
  // 1.75 s: 39 / 70 / 51 draws of 100 on the 8 at 300 / 400 / 500). At 0.4 the creep went but the
  // slide ended at 3-4 mm/s and 8 @ 500's P7.1 took Z6 to 3,043 N in 10 draws. docs/seat-creep/.
  double seat_zone = 0.00055;                                          // P6 (ours)
  double pre_seat_zone = 0.003, pre_seat_speed = 0.02;                 // P6 (ours, run 108's 3 mm)
  double junction_speed = 0.03;                                        // P6 (ours, task 146)
  bool pitch_to_y = false;  // P6 (run 117; task 146: off, on the rover it feeds the surge to the drive)
  bool per_axis_shaping = true;                                        // P2, P5 (run 117)
  std::array<int, kAxes> axis_modes = {kAxisModes[0], kAxisModes[1], kAxisModes[2],
                                       kAxisModes[3], kAxisModes[4], kAxisModes[5]};
  int lower_modes = kModeOverhang;                          // P7 (run 117)
  // Task 185: the controller's modes are DesignShaperModes of the bay it
  // carries (model.bay), robust over 150-500 kN/m, or from `site`; shapers_of 8 or 9 gives every bay that
  // bay's table instead (task 200's R2 gap). Nothing here follows the tyre.
  int shapers_of = 0;
  // Task 185: what the rover sensed at its last release on this site
  // (Placement::site of the bay before); unknown: its first bay there, on
  // the design's robust table. Known: SiteShaperModes.
  SiteSense site;
  int approach_modes = kModeOverhang;                       // P6 (run 117)
  double lower_overshoot = kLowerOvershoot, admittance_scale = 3.0;  // P7 (run 117 0.75; task 146: 2, a slower unload; task 178: 3)
  double lower_accel = kLowerAccel;  // P7, the masts' braking in m/s^2 (task 184: m/s^2; task 217: 1.0 with the overshoot)
  // Task 184: the masts' speed and acceleration at the cradle (task 217: run
  // 179's LL30 reeved 2:1, 0.40 m/s and 2 m/s^2, by default; run 158's 0.20 and 1).
  double mast_speed = kMastSpeed, mast_accel = kMastAccel;
  // Run 119: the spring latch of latch_model.h fastens the bays (P8 checks
  // it); false: run 117's ideal roll lock at release.
  bool latch = true;
  bool engage_offset = true;  // task 305: the bay pitched up at engage over a dip (engage_offset.h)
  LatchDesign latch_design;
  // Run 119's hold test: from 0.1 s after release, ramped over 0.2 s, a pull
  // on the new bay away from the shoulder along the neck's axis (N; 109's
  // 597 N, a bay on a 15 % grade) and a moment about it (N m; 109's 112 N m,
  // wind at 5 m/s). Zero by default: the placement's own figures have none.
  double hold_pull = 0, hold_moment = 0;
  // Run 127 (placement_control.h): P2's standoff, P3's settle window, P6's
  // slide acceleration, braking and its period.
  // Task 146: settle_window < 0 is half a period of the rover's across mode
  // (0.39 s at 300 kN/m): at run 127's 0.2 s a +-1.3 mm sway at 1.3 Hz passed
  // P3 at its turning point and the end met the neck's tip 3.1 mm off its
  // axis (draw 47 of 200 jammed).
  double standoff = kStandoff, settle_window = -1;
  // Task 146: the slide is the drive's (DriveAccel both ways), and braking
  // starts one period of the rover's along mode after accelerating (run
  // 127's method; slide_period < 0: 1 / along_hz of the controller's modes).
  // Task 181: < 0 is DriveAccel of the bay held (model.bay).
  double slide_accel = -1, slide_decel = -1;
  double slide_period = -1;  // s
  double entry_sway = kEntrySway;  // m at the bay's ends, task 146
  // Task 178 (placement_control.h; each chosen over draws at 150, 300 and
  // 500 kN/m, none of them reads the tyres' stiffness): the surge damper on
  // the drive (surge_gain s; 0 is 146-r5's drive), the seat by the camera
  // (seat_gap: P6 ends with the rim 0.10-0.15 mm short of the shoulder, P7
  // and P8 hold that gap; 0 is 146-r5's stall at 300 N and kSeatHold on the
  // load cell), the load cell's back-off from P7 at seat_hold (0 N: each
  // 100 N of hold added about 100 N to the axial peak in P7.2 at 500 kN/m),
  // P4 and P5 aiming fine moves at the settle window's mean
  // (window_average), and P7's unloading slower (admittance_scale 3: at 500
  // kN/m draw 34 of 100 1,504 -> 1,324 N, at 150 draw 2 1,362 -> 1,177 N, P7
  // +0.34 s; the axial peak in P7.2 is the joint's friction as it takes the
  // bay's moment, 1.1-1.5 kN at 2 on every tyre, and moves by 10-20 % per
  // draw with the hold or the timing).
  // grouped_moves (not the default): P2's and P5's moves on one trapezoid per
  // group of actuators and P3's two windows: P3 at 300 kN/m 0.996 -> 0.566 s
  // at zero errors, but P6 slower (1.56 -> 1.88 s) and P3 4.68 s in draw 2 at
  // 150 kN/m (the masts' and the drive's moves after the side-shifts' end ring
  // the rover's roll, which no shaper of theirs cancels).
  double surge_gain = 0.02, surge_hp = 0.5, surge_lp = 0.01;
  // Task 279: seat_band 0.10 mm (--seat-band 0.1) cut the 8-module bay's
  // stalls but took draw 37 of the 9-module bay on 150 kN/m to 1,511 N axial
  // in P7.1 (limit 1,500): not landed.
  double seat_gap = 0.0001, seat_band = 0.00005, gap_gain = 5.0, seat_gap_max = 0.00025;
  double seat_hold = 0.0;
  bool window_average = true;
  // Task 185 (ControlSettings::fit_window, quiet_share; both off): two
  // levers on P3 that the sensed modes allow, each cut P3 at zero errors
  // (300 kN/m: 0.996 -> 0.656 s with both) but neither landed:
  // --fit-window 0.2 --fit-amp 0.5 took draw 82's axial joint force on 150
  // kN/m in P7.2 from 1,051 to 1,528 N (P3 0.85 s, then P6 2.13 s), and
  // --quiet-share 0.1 slowed the 8-module bay's P6 (zero errors, 300 kN/m:
  // 6.146 -> 6.336 s).
  double fit_window = 0, fit_rms = 0.0001, fit_amp = 0.5, quiet_share = 0;
  bool grouped_moves = false;
  // Task 306: ControlSettings::split_settle, and the settle windows (when
  // settle_window and settle_window_z < 0) settle_share of a period of the
  // slowest sensed mode that moves the end (ShaperModes::SlowestSettle: across,
  // along, the overhangs, yaw), both windows (before: 0.5, of across for the
  // lateral one and of along or the overhangs for the height). With the yaw's
  // shaper (kAxisModes): P3 at 300 kN/m 0.927 / 0.850 -> 0.762 / 0.665 s at zero
  // errors, --mix 12.370 -> 12.326 s (docs/p3-settle).
  bool split_settle = true;
  double settle_share = 0.35;
  // Task 306: P3's and P5's check also waits until the sensed along position's
  // slope over the height's window is within along_drift (m/s; < 0: seat_gap /
  // surge_hp, the drift the surge damper's high-pass still carries kept within
  // the camera's seat gap): P6's distance to the shoulder is the along position
  // P6 starts from, and a slide that starts while it still creeps after P2's move
  // reaches its seat zone short of the shoulder and creeps on at seat_speed.
  double along_drift = -1;
  bool verify_fine = true;  // task 253: ControlSettings::verify_fine (false broke axial, p1_in_settle)
  double settle_window_z = -1;  // s; < 0: settle_share of a period of SlowestSettle
  bool trace = false;  // print a line of state every 50 ms to stderr
  std::string frames;  // when set, a CSV of points in the side view every 40 ms to this file
  // Task 189: when set, the whole state every 20 ms to this file ("t phase
  // stage qpos..." lines, then "# release T seconds S"), and the scene with
  // its visual-only geometry (ModelSettings::visual) to this path + ".xml",
  // for field_placement:placement_render. Output only: the run is the same.
  std::string poses;
};

struct Placement {
  bool counts = false;
  std::string gate;  // the first gate that failed, or ""
  std::array<double, kPhases> phase_s{};
  std::array<double, kP6Parts> p6_parts{};  // task 276: P6 by what bounded it
  // R7 (task 146): the floor per phase in run 123's form (see Floor in placement_run.cc).
  std::array<double, kPhases> floor_s{};
  double seconds = 0;           // hand-over to release
  // Task 215: the entry as driven (entry.driven false: replayed).
  EntryReport entry;
  // Seconds per bay placed, arrival (stopped in the aisle) to release: the
  // entry as driven, or kEntrySeconds when it was not.
  double PlacedSeconds() const { return seconds + (entry.driven ? entry.seconds : kEntrySeconds); }
  double face_gap_mm = 0;      // nearest rim point to the shoulder, worse of P8 and after
  double hole_spread_mm = 0;   // the rim's gap 90 deg from the contact, at P8
  double joint_tilt_deg = 0;   // the bays' axes at the joint, at P8
  double roll_error_deg = 0, far_error_mm = 0, saddle_share = 0;
  double neck_tilt_deg = 0;     // the placed neck's pitch at arrival
  double neck_rise_deg = 0;     // task 305: less its supports' chord (the bay's own rise)
  double bay_residual_mm = 0;   // the near end's vibration about the bay's span after P2
  double rover_residual_mm = 0;  // the rover's roll at the joint's height after P2
  double pitch_residual_mm = 0;   // the rover's pitch at the joint (5.3 m out) after P2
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
  // m: X3 X7 (side-shift, largest |.|), Z3 Z7 (the cradle's height over the
  // ground, highest), Y (the drive's travel), roll rad (largest |.|).
  std::array<double, 6> stroke{};
  std::array<double, 2> cradle_low{1e9, 1e9};  // m: Z3 Z7 lowest cradle height
  double swivel = 0;                           // rad: the bay's yaw on the rover, largest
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
  // Task 185: the rover's roll and pitch unladen as its inclinometer found
  // them after the release (for the next bay on the site).
  SiteSense site;
};

Draw SampleDraw(std::uint32_t seed, int index);

Placement RunPlacement(const Draw& draw, const RunSettings& settings);

// Task 185: the controller's settings for a run (what RunPlacement gives the
// controller): from the run's settings, the bay it carries and its own
// arrival pose, never the scene's tyres.
ControlSettings ControllerSettings(const Draw& draw, const RunSettings& settings);

// Task 181: the held bay as the scene has it, settled 4 s at the hand-over
// pose at zero errors (the placement's own pre-roll is 1 s): its mass, its
// CoG along it from the masts' midpoint (+ toward the far, neck end) and from
// its plain end, its CoG over the axis, and the static load on the near and
// the far cradle (N, up; from the Z and pitch servos' forces).
struct HeldBay {
  double mass_kg = 0, cg_m = 0, cg_from_plain_m = 0, cg_height_m = 0;
  std::array<double, 2> cradle_z{};
};
HeldBay HeldBayStatics(const ModelSettings& settings);

// R2: the new bay's first bending frequency clamped at hold_3/hold_7 (Hz) and
// the portal's roll frequency with the bay (Hz), each from a ring-down.
double BayBendingHz();
// The same ring-down with the tips pushed opposite ways and/or the near tip's
// height read in the world (so that the portal's share shows).
double BayModeHz(bool antisymmetric, bool world, const ModelSettings& settings);
// Task 146: the rover's mode that a push on one of its joints rings (a tyre
// joint: tyre_roll, tyre_pitch, tyre_z, tyre_x, tyre_y, tyre_yaw; or a
// mast's: mast_x, mast_y, mast_yaw), from the ring-down of that joint.
double RoverModeHz(const char* joint, const ModelSettings& settings);


}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_RUN_H_
