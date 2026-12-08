// The placement controller of runs 104 and 108: phases P1 to P9 (run 092 as
// revised by run 100) setting a finished bay onto the placed bay's neck and
// its saddle. It reads only sensor data (principle P3): frames of a camera
// (the neck tip's pose in the bay's end-face frame and the far saddle's seat
// in the frame of the bay's point above it), delivered late and noisy, its
// own axes' encoders and force sensors, and an inclinometer on the machine.
// It writes each axis's servo control. It knows the bay's design (lengths,
// the overhang's static slope), its own servos and its machine's modes,
// nothing of the scene's truth.
//
// Task 146 rebuilt it on the rover beneath the modules (placement_model.h):
// it starts at the hand-over pose of run 161's entry; axis 0 is the drive
// (the axial motion is by driving), the others the cradles' (X and yaw the
// side-shifts, Z and pitch the masts, roll the driven bearing). Every move's
// duration is set by the actuators' own limits (the drive at DriveAccel, the
// masts 0.20 m/s and 1 m/s^2, the side-shifts 0.5 m/s and 2 m/s^2) on one
// trapezoid shared by every axis. The shapers' modes are the rover's (the
// "portal" below reads "the rover": kModeAcross its roll and sway, kModeAlong
// its pitch and surge, kModeYaw, kModeBounce; ShaperModes per tyre). P6's
// force is read from the masts' along load cell and the carriage's
// accelerometer, not the drive (the tyres are between); its slide changes
// speed in steps that each last one period of the rover's along mode
// (slide_period), which leave the surge no ring; the inclinometer's pitch is
// not fed to the drive (pitch_to_y off: it fed the surge back). From P7 the
// drive is a position servo carrying its share of the turn about the end,
// with a slow admittance that holds kSeatHold on the shoulder (a force on
// free wheels let the rover's surge load the joint). P9 is the clamp's
// opening and the masts' drop clear of the tube (ReleaseSeconds).
//
// Task 178, for tyres of any stiffness in 150-500 kN/m (none of it reads
// the stiffness; the shapers' tables still follow the tyre given,
// ShaperModesFor): a surge damper on the drive (surge_gain: the body's speed
// from the forces on it, fed back to the wheels' position, so that the
// tyres' force damps the rover's surge; the load cell's admittance of 146
// rang on 500 kN/m tyres, zeta 0.05, up to 1.85 kN axial in P7.2); the seat by
// the camera (seat_gap: P6 brakes on the gap the camera sees between the end
// face's nearest rim point and the shoulder and ends with it 0.10-0.15 mm
// short, without the 2 mm/s creep to 300 N of task 146, and the drive then
// holds that gap, backing off on the load cell over seat_hold: on 150 kN/m
// tyres the drive's command ran 1-2 mm ahead of the end and met the
// shoulder at 8 mm/s, 1.66 kN); and P4 and P5 sense the mean of the settle
// window's frames (window_average: five frames, 50 ms, of a sway P3 still
// passes made fine moves chase it, the p95's P5).
//
// Stabilised (run 108's R5, not the default): in every phase from the arrival the
// carriage cancels the portal's pitch and roll since the arrival, read from
// the inclinometer, by moving the bay's centre and turning its pitch and roll
// the other way, so that the bay holds its pose in the world while the portal
// rocks on its tyres; the correction is held once the neck is 10 mm inside the
// bore (from there the joint guides the end). Its moves are then shaped for
// the bay's modes only. Over run 108's 200 draws it settled faster at the
// median and slower at p95 than the default, and took a cradle over 3 kN in
// P2. Not stabilised (run 104, the default): the correction acts in P6 only,
// at the bay's end, and P2's and P5's moves are also shaped for the portal.
//
// Phases (seconds per phase are what it reports):
//   P1 sense: five camera frames, averaged; task 219 (coarse_capture): one
//      frame of the coarse sensor, the rover holding still for its capture
//      (task 253: captured in the driven entry's settle, placement_run.h).
//   P2 coarse: one move of all six axes at once, each rest-to-rest with its
//      acceleration limit (2 m/s^2 at the bay's ends, ours), that aligns the
//      bay's end with the neck's axis and roll, kStandoff short of its tip.
//      When the end arrives closer to the neck's tip than kStandoff + 20 mm,
//      a move along the axis comes first, and when the far point arrives
//      lower than kFarClear over its seat, a move up by the difference
//      (run 108: in run 104's draw 195 the far end arrived on the saddle's
//      arm and held the Y axis at its force limit until the single move
//      dragged it free and drove the bore onto the neck from above).
//   P3 settle: from the move's command end until the sensed lateral position
//      of the neck stays within +-tol over kSettleWindow (0.38 of the capture
//      c/2 + w, field.md's 99 % sigma). With `shaped`, every move's command is
//      convolved with ZV shapers: the bay's 6.43 Hz (zeta 0.02) and the
//      overhangs flapping opposite ways on the portal's pitch, 3.13 Hz (zeta
//      0.02), and when not stabilised the portal on its tyres, roll 1.54 Hz
//      and pitch 2.66 Hz (zeta 0.05) (the model's modes, run 108's --modes);
//      the shaper's extra time counts in P3. `shaped` acts on P2 and P5; P7's
//      move is always shaped, for the bay's modes only (the joint then holds
//      the bay's end). Run 117 (per_axis_shaping, the default): each axis's
//      command is convolved only with the shapers of the modes it excites
//      (kAxisModes), so a move ends when its slowest moving axis's shaper does
//      (X's and roll's: the bay and the portal's roll, 0.40 s; run 108 shaped
//      every axis for all four, 0.75 s).
//   P4 verify: five fresh frames, averaged.
//   P5 fine: while the residual is over the fine tolerance (0.4 of the capture
//      laterally, 0.2 deg in pitch and yaw, 0.15 deg in roll; ours), a
//      correction move, its settle and a new P4, at most three moves (task
//      253: verify_fine false: one move, then P6; off).
//   P6 insert (run 108): along the bay's end axis, first a move to kEntryGap
//      short of the neck's tip, shaped for the bay's modes (unshaped, its
//      2 m/s^2 rang the overhangs by +-1 mm at the joint), then one
//      force-controlled slide to the shoulder. Its speed is the least of a profile
//      over the distance s (2 m/s^2; entry_speed from 1 mm before the neck's
//      tip, junction_speed from 0.5 mm before the lead-in's end to 0.7 mm past it
//      (entry_speed when the camera saw the end within kClearOffset of the
//      neck's axis as it reached the tip, so that the bore does not touch),
//      cruise_speed along the neck, pre_seat_speed over the last
//      pre_seat_zone and seat_speed over the last seat_zone before the
//      shoulder, the distances from P4's frames; crossing the
//      lead-in's end slowly, because the model's boxes there stop the bore's
//      mouth along the axis for a time step when it slides over them),
//      scaled by the Y axis's force F since P6's start less the force that
//      accelerates the bay and the carriage (the encoder's acceleration,
//      both low-passed at 5 ms): full below 0.3 kInsertSet, nothing at
//      kInsertSet and backwards above it, so that the axis pushes about
//      kInsertSet at most. The axis stalls against the shoulder: F over 0.5
//      kInsertSet with the axis still for 10 ms. A stall before the camera
//      sees the face within 3 mm of the shoulder is a jam on the neck, and
//      the controller stops.
//      Run 117: until the shoulder's first touch (the force estimate over
//      kTouchForce within kTouchZone of it) the Y axis also cancels the
//      portal's pitch since P6's start, read from the inclinometer (pitch x
//      the carriage's height): the slide's braking rings the portal's pitch
//      (2.66 Hz), which moved the end along the row by +-0.3 mm, so that in
//      run 108 it met the shoulder at 6.9 mm/s with seat_speed 3 mm/s. From
//      the touch the correction is held and the force loop runs at
//      kTouchSpeed. That let the zones before the shoulder shrink from 3 mm
//      at 20 mm/s and 0.7 mm at 3 mm/s to 1 mm and 0.4 mm. The approach to
//      kEntryGap is shaped for the overhangs' mode only (run 108: and the bay's).
//      Run 127: P2 and P5 leave the end kStandoff (3 mm, was 30) short of the
//      tip, so that no approach is needed; the joint model's lead-in no
//      longer catches the bore's mouth (joint_model.h), so the tip and the
//      lead-in are crossed at entry_speed = junction_speed = 60 mm/s, the
//      speed its 30 deg cam keeps under the axial limit with a margin (worst
//      of 40 draws: 850 N at 50 mm/s, 1,177 N at 70, 1,503 N at 100). The
//      slide along the neck stays 2 m/s^2 and 0.25 m/s: braking then starts
//      one period of the portal's pitch (0.376 s) after accelerating, which
//      leaves no ring at the touch; faster profiles rang it and overshot the
//      shoulder (slide_accel, slide_decel, slide_period, cruise_speed).
//   P7 lower: rotate the bay about its end (yaw and pitch) to put its far
//      point on the sensed saddle seat (from the frames of the last 50 ms),
//      accelerating at the limits and slowing at lower_accel of them (run
//      108: slowing at the full limit, the far cradle's Z force reached 3 kN
//      as the bay's far end stopped against the bent neck), shaped for the
//      modes of lower_modes (run 117: the overhangs' alone, 0.16 s; run 108
//      the bay's and the overhangs', 0.24 s),
//      then admittance on X, Z, yaw and pitch
//      (forces low-passed at 5 ms; 20 ms in run 104) until each cradle's Z and X force is under
//      0.8 kUnloaded (kUnloaded 150 N, ours) for 25 ms. From P7 on, the Y axis
//      holds kSeatHold against the shoulder.
//   P8 fasten: the roll lock, an ideal clamp engaged by the harness (one
//      rivet, reported beside the measure, not simulated). Run 119, with
//      `latch`: the spring latch of latch_model.h fastens the bays as P6
//      seats them; P8 is the check that it did: release waits until the
//      camera sees the pin at its stop (kLatchFrames frames in a row within
//      latch_seen), and a pin not seen there within kLatchWait is a failure,
//      "latch: not engaged". The harness then engages no roll lock.
//      With or without the latch, P8 releases only at a step where the
//      cradles' forces as sensed (unfiltered, sigma 5 N) are also under
//      kReleaseSensed, kUnloaded less three sigma (run 119: the 5 ms low-pass let a 30 Hz ring at the end of
//      the unloading release at 160 N in one draw of 200, against the
//      harness's 150 N gate at that instant); else "release: cradles not
//      unloaded" after kLatchWait.
//   P9 release: the clamp opens (instant in the model).
//
// Ours (run 108): kInsertSet 600 N, the three speeds of P6, junction_speed, kEntryGap,
// kClearOffset, kFarClear, lower_accel, kSeatHold 100 N, kSettleWindow.
// Ours (run 117): seat_zone 0.4 mm, pre_seat_zone 1 mm (pre_seat_speed 20 mm/s
// as run 108's), kTouchForce 150 N, kTouchZone 1.5 mm, kTouchSpeed 3 mm/s
// (run 108's seat speed), kAxisModes, lower_modes, approach_modes, lower_accel 0.4
// and admittance_scale 0.75.
#ifndef FIELD_PLACEMENT_PLACEMENT_CONTROL_H_
#define FIELD_PLACEMENT_PLACEMENT_CONTROL_H_

#include <algorithm>
#include <array>
#include <cstdio>
#include <deque>
#include <string>
#include <vector>

#include "field_placement/mode_sense.h"
#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

inline constexpr int kPhases = 9;
// The modes a shaper cancels (bits), and the ones each axis's moves are
// shaped for (run 117, chosen over 40 draws against all four on every axis):
// Y the overhangs and the portal's pitch; X the bay and the portal's roll; Z,
// yaw and pitch the bay, the overhangs and the portal's pitch; roll the bay
// and the portal's roll. Leaving the overhangs or the pitch out of Z or yaw
// tripled the bay's residual; leaving the roll out of every axis but X and
// roll cost nothing.
// Task 146, on the rover: kModeAcross is the rover's roll and sway on its
// tyres and masts, kModeAlong its pitch and surge, kModeYaw the bay's yaw on
// the masts' side springs and the tyres, kModeBounce its bounce.
inline constexpr int kModeBay = 1, kModeOverhang = 2, kModeAcross = 4, kModeAlong = 8;
inline constexpr int kModeYaw = 16, kModeBounce = 32;
inline constexpr int kModeMasks = 64;
// Task 306: the yaw's without the overhangs' (the bay's pitch on the masts, which
// a turn about the vertical does not drive); its 0.15-0.18 s more set P3.
inline constexpr int kAxisModes[6] = {kModeOverhang | kModeAlong,
                                      kModeBay | kModeAcross,
                                      kModeBay | kModeOverhang | kModeAlong,
                                      kModeBay | kModeYaw,
                                      kModeBay | kModeOverhang | kModeAlong,
                                      kModeBay | kModeAcross};
inline constexpr double kStandoff = 0.003;     // m, after P2 and P5 (ours; 30 mm to run 119)
inline constexpr double kInsertForce = 1500;   // N, the insertion's force limit (ours, run 104)
inline constexpr double kInsertSet = 600;      // N, P6's force set point (ours)
inline constexpr double kClearOffset = 0.00025;  // m, P6 crosses the lead-in's end fast within it (ours)
inline constexpr double kFarClear = 0.15;      // m, the far point over its seat before P2 (ours)
inline constexpr double kEntryGap = 0.002;     // m, P6's approach stops this short of the tip (ours)
inline constexpr double kSeatHold = 100;       // N, Y against the shoulder from P7 (ours)
inline constexpr double kUnloaded = 150;       // N per cradle axis (ours)
inline constexpr double kSettleWindow = 0.20;  // s (ours; run 127, 0.30 to run 119)
inline constexpr int kLatchFrames = 2;         // run 119 (ours)
inline constexpr double kReleaseSensed = 135;  // N, run 119 (ours)
inline constexpr double kLatchWait = 0.5;      // s, run 119 (ours)

struct CameraFrame {
  double stamp = 0;  // s, when it was taken
  Vec3 neck;         // neck tip in the end-face frame
  Mat3 neck_rot = Identity();
  Vec3 saddle;       // seat in the far point's frame
  double pin = 0;    // run 119: the latch pin's distance from its stop (its knob), m
  bool coarse = false;  // task 219: P1's snapshot (RunSettings::sensor), not a profiler's frame
};

struct AxisReading {
  std::array<double, kAxes> q{}, v{}, f{};
  double rover_pitch = 0, rover_roll = 0;  // rad, inclinometer, since arrival
  // Task 146: the masts' along force on the carriage (a load cell, N) and
  // the carriage's acceleration along the rover (an accelerometer, m/s^2).
  double along_force = 0, along_accel = 0;
};

// The modes the shapers cancel (Hz, damping ratio); task 146: the rover's,
// from the model's ring-downs (placement_sweep --modes) at each tyre
// (RunSettings picks the table of its tyre; run 128 made them settings).
// Task 185: a mode with a lower end (*_lo_hz > 0) is shaped robustly over
// [lo, hi] by a ZV at each end (lo at lo_zeta, hi at its own zeta).
struct ShaperModes {
  double bay_hz = 6.43, overhang_hz = 3.13, across_hz = 1.54, along_hz = 2.66;
  double yaw_hz = 2.0, bounce_hz = 4.0;
  double bay_zeta = 0.02, overhang_zeta = 0.02, tyre_zeta = 0.05;
  double overhang_lo_hz = 0, across_lo_hz = 0, along_lo_hz = 0, yaw_lo_hz = 0, bounce_lo_hz = 0;
  double lo_zeta = 0.05;
  // Task 279: the surge P6's slide steps on (its period is one ramp's or one
  // brake's length; RunSettings::slide_period); 0: along_hz.
  double slide_hz = 0, slide_lo_hz = 0;
  double SlowestAcross() const { return across_lo_hz > 0 ? across_lo_hz : across_hz; }
  double SlowestAlong() const { return along_lo_hz > 0 ? along_lo_hz : along_hz; }
  // Task 306: the slowest of the modes that move the end across, along or up (P3's windows).
  double SlowestSettle() const {
    return std::min({SlowestAcross(), SlowestAlong(), SlowestOverhang(), yaw_lo_hz > 0 ? yaw_lo_hz : yaw_hz});
  }
  double SlowestOverhang() const { return overhang_lo_hz > 0 ? overhang_lo_hz : overhang_hz; }
  double SlowestSlide() const { return slide_lo_hz > 0 ? slide_lo_hz : slide_hz > 0 ? slide_hz : SlowestAlong(); }
};

struct ControlSettings {
  // Task 181: the bay held (its end face, far point and overhang's slope in
  // the frame of the masts' midpoint, its masses for the servos' feedforward).
  BayFigures bay = NineModuleBay();
  // Task 184: the masts' speed (m/s) and acceleration (m/s^2) at the cradle;
  // run 158's 0.20 and 1 by default, run 179's LL30 reeved 2:1 0.40 and 2.
  double mast_speed = kMastSpeed, mast_accel = kMastAccel;
  bool shaped = true;
  bool stabilised = false;  // the inclinometer in every phase (run 108's R5; not the default)
  // P6's speeds, m/s (ours): through the lead-in, along the neck, onto the shoulder.
  double entry_speed = 0.06, cruise_speed = 0.25, seat_speed = 0.003;  // run 127: entry 60 (was 30)
  // m before the shoulder at seat_speed (ours; run 108 0.7 mm, run 117 0.4).
  double seat_zone = 0.0004;
  // m before the shoulder at pre_seat_speed, m/s (ours; run 108 3 mm, run 117 1 mm).
  double pre_seat_zone = 0.001, pre_seat_speed = 0.02;
  double junction_speed = 0.06;  // m/s over the lead-in's end (ours; run 108 to 119 6 mm/s)
  bool pitch_to_y = true;  // run 117: P6 cancels the portal's pitch on Y too
  // Run 117: P2's and P5's moves shaped per axis for the modes it excites
  // (kAxisModes) instead of every axis for all four.
  bool per_axis_shaping = true;
  std::array<int, kAxes> axis_modes = {kAxisModes[0], kAxisModes[1], kAxisModes[2],
                                       kAxisModes[3], kAxisModes[4], kAxisModes[5]};
  // P7's turn (run 117): its shaper's modes (run 108: bay and overhang; the
  // bay's alone took Z7 to 2,982 N over 80 draws, the overhangs' 2,949), the
  // far point aimed this far below the sensed seat (m; 15 and 30 mm raised
  // Z7 and saved nothing), and the unloading admittance's scale (1: run
  // 108's; run 117 0.75, 0.5 took the axial joint force to 1,511 N).
  int lower_modes = kModeOverhang;
  int approach_modes = kModeOverhang;  // P6's approach (run 108: bay and overhang)
  double lower_overshoot = kLowerOvershoot;  // task 217: m below the sensed seat (rover_machine.h)
  double admittance_scale = 0.75;
  // P7's turn slows at lower_accel of the acceleration limits (ours; run 108
  // 0.5, run 117 0.4: with the shorter shaper, 0.5 took Z7 to 3,080 N in one
  // of 200 draws, 0.4 to 2,732 N). Task 184: lower_accel is the masts'
  // braking in m/s^2 (the scale lower_accel / mast_accel on every actuator's
  // limit), the same as before at the masts' 1 m/s^2. Task 217: kLowerAccel
  // with the overshoot at the masts' 2 m/s^2 (rover_machine.h).
  double lower_accel = kLowerAccel;
  double clearance = 0.001;
  double lead_in = 0.003;
  // Task 305: the most the bay pitches up at engage over a dip (rad;
  // engage_offset.h, from the clearance and the sensor's sigmas); 0 off.
  double engage_offset_max = 0;
  // Run 119: the latch is fastened before release; P8 waits until the camera
  // sees its pin within latch_seen of its stop in kLatchFrames frames in a
  // row, or fails after kLatchWait.
  bool latch = false;
  double latch_seen = 0.0002;  // m (ours)
  double carriage_height = 1.79;  // m, the carriage's axes over the ground (machine)
  ShaperModes shaper_modes;
  // Run 127: where P2 and P5 leave the end, short of the neck's tip (m; run
  // 104 to 119 kStandoff 30 mm, with P6's approach to kEntryGap after); P6's
  // approach is left out when the end is within kEntryGap + 2 mm of the tip.
  double standoff = kStandoff;
  double settle_window = kSettleWindow;  // s, P3's and P5's window (run 127)
  // Run 127: P6's slide accelerates at slide_accel and brakes into each zone
  // at slide_decel (m/s^2; 2 and 2 to run 119). With slide_period > 0 (s)
  // the speed along the neck is not cruise_speed but the one at which
  // braking starts slide_period after accelerating (CruiseSpeed).
  double slide_accel = 1.0, slide_decel = 1.0;  // task 146: the drive's 1 m/s^2
  double slide_period = 0;
  // Task 178: the surge damper. The drive's command is moved back by
  // surge_gain (s) times the carriage's speed along the rover less the
  // command's own (the accelerometer integrated, its bias taken at rest in
  // P1, high-passed at surge_hp s), so that the tyres' force damps the
  // rover's surge whatever their stiffness. 0: off.
  double surge_gain = 0, surge_hp = 0.5, surge_lp = 0.01;
  // Task 178: the seat by the camera. With seat_gap > 0 (m), P6 slows on
  // the gap the camera sees between the end face's nearest rim point and
  // the shoulder (RimGap) as well as on its own distance, and ends once that
  // gap is within seat_gap + seat_band; from P7 on, the drive holds that gap
  // at seat_gap (gap_gain, 1/s) instead of kSeatHold on the load cell, and
  // backs off whenever the load cell reads over kSeatHold.
  double seat_gap = 0, seat_band = 0.00005, gap_gain = 5.0;
  double seat_gap_max = 0.00025;  // m: from P7 the load cell's back-off stops at this rim gap
  double seat_hold = kSeatHold;  // N, from P7 on (task 178: a setting)
  // Task 178: P4 and P5 sense from the settle window's frames (AverageSettled)
  // instead of five fresh frames.
  bool window_average = false;
  // Task 178: P2's and P5's moves on one trapezoid per group of actuators
  // (StartMotion), P3 with its two windows (SettledSplit).
  bool grouped_moves = false;
  // Task 306: P3's and P5's check in SettledSplit's two windows (the across
  // axes' from their own end, the others' from theirs) on one trapezoid, the
  // windows' range limits the bound of settle_bound.h. False: one window from
  // the last axis's end, ranges within 2 tol (Settled).
  bool split_settle = true;
  double along_drift = 0;  // m/s, task 306: see RunSettings
  // Task 253: false: P6 starts as P5's first fine move ends (its shapers'
  // tail included), without P5's settle window and second look (236: one
  // move in nearly every draw, p95 1.135 s against a median of 1.050); P6's
  // check at the neck's tip (kClearOffset) still reads the frames. True:
  // the settle window and the look after every fine move, up to three (the
  // default: false let P6 start on a ringing end, placement_run.h p1_in_settle).
  bool verify_fine = true;
  double settle_window_z = 0.2;  // s
  // Task 185: with fit_window > 0 (s) and one across mode known (a site's
  // sensed modes, not the robust table), P3 and P5 also end once the frames
  // of the last fit_window, fitted across with a sine at across_hz (centre,
  // cosine, sine), show its amplitude within fit_amp of the settle
  // tolerance, the fit's residual within fit_rms, and their height's range
  // within 2 fit_amp of it over the window: a window shorter than half the
  // roll's period. P4 and P5 then aim across at the fit's centre. (fit_amp
  // 1: P3's median on 300 kN/m 1.00 -> 0.81 s over 24 draws, but P5's 0 ->
  // 0.97 s, the height still settling when P4 sensed; 0.5 holds P5.)
  double fit_window = 0, fit_rms = 0.0001;
  double fit_amp = 1.0;  // of the settle tolerance: the fit's amplitude at most this
  // Task 185: a move's mode is shaped only when the move unshaped could leave
  // it ringing by more than quiet_share of the settle tolerance (Audible); 0:
  // every mode of the axis's mask, as before.
  double quiet_share = 0;
  // Task 219: the frames' period and their latency (s; the scene's camera
  // by default, RunSettings::sensor gives the bought set's): P6's gap lead
  // is latency + period / 2 of the slide's speed, and the controller keeps
  // the last 4 s of frames. coarse_capture: P1 waits for one coarse frame
  // (CameraFrame::coarse) instead of averaging five.
  double frame_period = 0.010, latency = 0.020;
  bool coarse_capture = false;
};

// Task 276: P6's parts: the approach move; accelerating at the ramp (one
// slide period); at the entry, junction, cruise, pre-seat, seat speeds;
// braking toward the entry/junction, cruise, pre-seat and seat zones; braking on the
// camera's gap; slowed by the force scale; the force loop after the touch;
// the stall's confirmation (steps counted toward 20).
inline constexpr int kP6Parts = 15;
inline constexpr const char* kP6PartNames[kP6Parts] = {
    "approach", "accel", "v_free", "v_entry", "v_junction", "v_cruise", "v_preseat", "v_seat",
    "brake_entry", "brake_preseat", "brake_seat", "brake_cam", "force_scaled", "touched", "stall_confirm"};

class PlacementController {
 public:
  explicit PlacementController(const ControlSettings& settings);

  // One control step at time t: the frames delivered since the last step and
  // the axes' readings. Returns each axis's control.
  std::array<double, kAxes> Step(double t, const std::vector<CameraFrame>& frames,
                                 const AxisReading& axes);

  bool release_requested() const { return release_; }
  // Task 185: the rover's modes unladen from its inclinometer after the
  // release (mode_sense.h); unknown until the run has gone kSenseTo past it.
  SiteSense SensedSite() const { return sense_.Sense(); }
  bool failed() const { return !failure_.empty(); }
  const std::string& failure() const { return failure_; }
  int phase() const { return phase_; }
  // The phase and its step, 10 * phase + step (for the harness's attribution).
  int stage() const { return 10 * phase_ + sub_; }
  // P6's force estimate along the axis (also for the trace).
  double insert_force() const {
    // Task 254: the accelerometer is tared with the load cell (at rest it
    // reads gravity's share along the rover, which f_ref_ holds already: on
    // a 15 % grade 1.45 m/s^2, about 870 N of the held mass's weight counted
    // twice, past kInsertSet, so P6 backed away from the joint for ever).
    return push_sign_ * (f_y_lp_ - f_ref_ - HeldAlongMass(settings_.bay) * (accel_lp_ - accel_ref_));
  }
  // Task 146: P9, the clamp's opening and the masts' drop clear of the tube
  // after the release instant (s).
  // Task 184: at the masts' speed and acceleration (run 158's by default).
  static double ReleaseSeconds(double mast_speed = kMastSpeed, double mast_accel = kMastAccel);
  // Seconds per phase P1..P9 (P8 and P9 are 0: see the header).
  const std::array<double, kPhases>& phase_seconds() const { return seconds_; }
  // Task 276: P6's seconds by what bounded the slide's command at each step
  // (kP6Parts, kP6PartNames); output only, the run is the same.
  const std::array<double, kP6Parts>& p6_parts() const { return p6_parts_; }
  // R7 (task 146): each phase's moves at the actuators' full limits,
  // unshaped and unsettled (P2, P5, P7's turn: the trapezoid of the
  // slowest actuator; P6: the slide bang-bang at kDriveForce on the moving
  // mass); the harness adds the rest of run 123's form.
  const std::array<double, kPhases>& floor_seconds() const { return floor_; }
  // When P2's command ended and when the first fine move did (or -1).
  double coarse_command_end() const { return coarse_end_; }

 private:
  struct AxisMove {
    double q0 = 0, q1 = 0, accel = 1, duration = 0;
    double t_accel = 0, t_decel = 0;  // task 178: each axis's own ramps (grouped_moves)
  };
  struct Motion {
    double start = 0;
    double t_accel = 0, t_decel = 0;  // task 146: the shared trapezoid's ramps
    bool shaped = false;
    bool portal = false;  // the shaper includes the portal's modes
    std::array<AxisMove, kAxes> axes{};
    std::array<int, kAxes> modes{};  // each axis's shaper
    double unshaped_end = 0, end = 0;
    double across_end = 0, other_end = 0;  // task 178: see StartMotion
  };

  void Stabilise(const AxisReading& axes);
  double InsertSpeedCap(int* zone = nullptr) const;
  double CruiseSpeed() const;  // run 127; task 146: cruise_speed
  double CruiseSpeedRun127() const;  // run 127's, kept for its record
  void StartMotion(double t, const std::array<double, kAxes>& from,
                   const std::array<double, kAxes>& to, bool shaped, double accel_scale = 1.0,
                   bool bay_only = false, double decel_scale = 0, int bay_modes = -1);
  // Task 185: the modes of `modes` that a move of the given stroke (m at the
  // bay's ends) and trapezoid could ring by more than quiet_share.
  int Audible(int modes, double stroke, const AxisMove& move) const;
  void Reference(double t, std::array<double, kAxes>* q, std::array<double, kAxes>* v,
                 std::array<double, kAxes>* a) const;
  std::array<double, kAxes> AlignTarget(const CameraFrame& sense,
                                        const std::array<double, kAxes>& q, double standoff) const;
  std::array<double, kAxes> PoseToAxes(const Mat3& rot, Vec3 pos,
                                       const std::array<double, kAxes>& q) const;
  bool Settled(double since) const;
  // Task 178: the mean of the frames of the settle window just passed (since
  // the last motion's end), so that P4 and P5 sense the mean of what still
  // rings rather than 50 ms of it.
  bool AverageSettled(CameraFrame* out) const;
  // Task 178 (grouped_moves): P3's check with the lateral position's window
  // (settle_window) from the end of the axes that move the end across and
  // the height's (settle_window_z) from the others'.
  bool SettledSplit() const;
  bool Split() const { return settings_.grouped_moves || settings_.split_settle; }
  // Task 185: the across fit over the frames since max(since, the last
  // frame - window): its centre, amplitude and residual (m); false: too few.
  bool FitAcross(double since, double window, double* centre, double* amp, double* rms) const;
  bool FitSettled(double since) const;
  // P4 and P5: the frames a fine move aims from and whether one is needed
  // (task 178: see window_average); false until there are frames enough.
  bool Sense(double fresh_since, CameraFrame* sense, bool* off) const;
  bool Average(double since, int count, CameraFrame* out) const;
  int FramesIn(double seconds) const;  // task 219: the frames the sensor gives in `seconds`
  bool NeedsFine(const CameraFrame& sense) const;
  // Task 178: the end face's nearest rim point to the shoulder along the
  // neck's axis (m), from the mean of the last `count` frames (false: none).
  bool RimGap(int count, double* gap) const;
  void Enter(int phase, double t);
  // P7's unloading admittance, one step; whether every cradle is unloaded.
  bool Admit();
  // P8 (run 119): release when the latch is seen (with `latch`) and the
  // cradles are unloaded both low-passed (`low`) and as sensed this step.
  void Fasten(double t, bool low);

  ControlSettings settings_;
  std::array<std::vector<std::array<double, 2>>, kModeMasks> shapers_;  // per kMode* mask
  double tol_settle_ = 0, tol_fine_ = 0;
  std::deque<CameraFrame> frames_;
  CameraFrame coarse_;         // task 219: P1's snapshot
  bool coarse_seen_ = false;
  int phase_ = 1;
  double phase_start_ = 0;
  std::array<double, kPhases> seconds_{};
  Motion motion_;
  bool moving_ = false;
  std::array<double, kAxes> hold_{};
  bool hold_set_ = false;
  bool coarse_two_ = false;                // P2: the axis first, then the rest
  double p2_scale_ = 1.0;                  // task 296: P2's acceleration scale (turn_limits.h)
  std::array<double, kAxes> coarse_to_{};
  std::array<double, kAxes> comp_{};      // the inclinometer's correction
  // P6: distance along the axis, its speed, the profile's marks, Y's force.
  double cruise_ = 0.25;  // run 127: P6's speed along the neck, m/s
  double ins_s_ = 0, ins_v_ = 0, ins_tip_ = 0, ins_end_ = 0, f_ref_ = 0, f_y_lp_ = 0, accel_ref_ = 0;
  bool ins_checked_ = false, ins_clear_ = false;  // the end on the neck's axis at the tip
  double accel_lp_ = 0;
  double seat_offset_y_ = 0;
  std::array<double, kPhases> floor_{};  // task 146: the drive's admittance offset from P7  // the Y axis's acceleration (encoder), low-passed
  int fine_moves_ = 0;
  double settle_from_ = 0;
  double coarse_end_ = -1;
  // P6 and P7 state.
  int sub_ = 0;
  double creep_start_ = 0, creep_s_ = 0;
  bool creep_slow_ = false;
  std::array<double, kAxes> creep_from_{};
  Vec3 insert_dir_;
  double pitch_offset_ = 0;  // task 305: the bay's pitch up from the neck's axis at engage (rad)
  double pitch0_ = 0, roll0_ = 0;  // the portal's attitude at P6's start (not stabilised)
  bool comp_frozen_ = false;
  bool touched_ = false;  // run 117: P6 from the shoulder's first touch
  double admit_v_[kAxes] = {};
  std::array<double, kAxes> force_lp_{};  // axis forces, low-passed (20 ms)
  double push_sign_ = -1;
  int unloaded_steps_ = 0;
  double raw_cradle_ = 0;  // N, this step's largest cradle force as sensed
  // Task 178: the surge damper's state (see ControlSettings::surge_gain).
  double acc_bias_ = 0, surge_v_ = 0, surge_e_ = 0, drive_ref_prev_ = 0, ref_q0_ = 0;
  double drive_v_prev_ = 0, drive_v_ref_ = 0;
  int bias_n_ = 0;
  bool drive_ref_set_ = false, drive_v_set_ = false;
  bool release_ = false;
  bool fit_used_ = false;  // task 185: the last settle passed on the across fit
  double release_t_ = 0;
  ModeSense sense_;  // task 185
  std::string failure_;
  std::array<double, kP6Parts> p6_parts_{};  // task 276
  double p6_last_t_ = -1;
  std::FILE* p6_trace_ = nullptr;  // task 276: env P6_TRACE, a line a step in P6
  const char* p6_trace_path_ = nullptr;  // task 279: read once, at construction
};

// The shaper's impulses (time, amplitude) the controller uses: ZV shapers for
// the bay's modes, and with `portal` also for the portal's roll and pitch.
std::vector<std::array<double, 2>> ShaperImpulses(bool portal);
// The same for the modes of a kMode* mask (run 117).
std::vector<std::array<double, 2>> ShaperImpulses(int modes, const ShaperModes& at = {});

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_CONTROL_H_
