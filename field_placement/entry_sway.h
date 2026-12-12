// The entry's yaw sway damped through the swivel from what the
// rover senses, and the hand-over decided on what it senses.
//
// The entry (entry_drive.h) leaves the bay yawing on the masts' and the
// clamp's compliance (1.36-3.02 Hz for 9 modules, 1.75-3.36 Hz for 8 over
// the masts' published bracket, damping ratio 0.012 and up). The
// swivel (rover_machine.h, +-2 deg) turns the bay above that compliance, so a
// swivel angle is a move of the yaw spring's base: commanding it at
//   swivel = -c (rate - planned rate)
// from a rate gyro at the grip adds a damping ratio of about c * omega / 2 to
// the yaw mode whatever its frequency, with no frequency or damping of the
// mode read or assumed. "Planned rate" is the heading rate the rover's own
// steering commands (its path), so that the turn the entry makes is not
// fought. The command is the rate through a first-order low-pass at 100 Hz:
// the loop's phase lag at the carriage's and the clamp's modes (40-80 Hz) is
// what destabilises it. A linearisation of the scene at 16
// corners (k 52-2,167 kN/m, ratio 0.005-0.05, the clamp as in the scene or
// stiff): at c 0.068 s and 100 Hz every corner is stable and the yaw mode's
// damping ratio is 0.27-0.43; c 0.10 holds, c 0.136 goes unstable at 76 Hz
// with the stiff clamp (gain margin 1.47-2); 20 Hz goes unstable at 39-42 Hz.
//
// The hand-over: an inertial unit at the grip (three rates, three specific
// forces) bounds the bay's ends' motion over a window of one period of the
// slowest across mode (the rover's on its tyres: 0.9 of the slowest across
// mode the site's shapers take from what the rover sensed at its last
// release, placement_run.h's SiteShaperModes, or of the design's table for a
// site's first bay; 0.95 Hz (0.96 at 150 kN/m) when not given):
// each signal's half-range over the
// window (half its peak-to-peak: the amplitude of what still rings, gravity's
// constant share removed), through a first-order low-pass at 10 Hz (out of
// the loop: a carriage's ring of microns at 40 Hz would read as millimetres)
// and divided by that filter's gain at the fastest mode it bounds, over the
// slowest mode's angular frequency (squared for a force):
//   across   x + r yaw    (the across mode above, less g / 1.5 m for the
//                          tilt the rover's roll gives the force; yaw's
//                          lowest, 1.36 Hz)
//   vertical z + r pitch  (0.9 of the slowest along mode the site's shapers
//                          take, as the across; 2.0 Hz when not given: below
//   along    y             the rover's bounce and pitch on 150 kN/m tyres)
// r the farther end's reach from the masts' midpoint. The entry hands over at
// the first control step after its motion in which each bound is within its
// limit (2 mm; the sweeps report the scene's truth against kHandOverSway,
// 1 mm). Bounds, not fits: they read no
// frequency of the scene.
//
// The unit (pub, Analog Devices ADIS16495 datasheet):
// rate noise 0.0015 deg/s/sqrt(Hz) (angle random walk 0.09 deg/sqrt(h)),
// in-run bias 0.8 deg/h (taken as up to 1 deg/h, drawn per draw); force noise
// 1.3e-4 m/s^2/sqrt(Hz) (velocity random walk 0.008 m/s/sqrt(h)); each white
// on every 0.5 ms sample. It sits on the cradle's jaw: in the scene on the
// bay at the grip (the scene's clamp weld is a modelling compliance;
// a jaw that grips the tube turns with it).
#ifndef FIELD_PLACEMENT_ENTRY_SWAY_H_
#define FIELD_PLACEMENT_ENTRY_SWAY_H_

#include <array>
#include <cstdint>
#include <deque>
#include <random>

#include "core/portable_random.h"

namespace cell::field_placement {

// The share of a site's sensed mode the hand-over's bound divides by (ours).
inline constexpr double kSiteModeShare = 0.9;

struct SwayDamperSettings {
  bool from_site = true;      // across_hz and slow_hz from the site's shapers (placement_run.cc)
  bool damp = true;           // false: the swivel held at zero
  double gain_s = 0.068;      // c (s): the swivel's rad per rad/s of sway rate
  double lowpass_hz = 100.0;  // the rate's filter in the loop
  // The bay's pitch damped as its yaw, through the carriage's pitch
  // (the masts' differential lift) from the same unit's pitch rate.
  bool damp_pitch = true;
  double pitch_gain_s = 0.068;  // s: the carriage's rad per rad/s of pitch rate
  double pitch_max = 0.2 * 3.14159265358979 / 180.0;  // rad
  // The bay's across sway (the rover's roll on its tyres) damped
  // through the side-shift from the unit's roll rate times tilt_height.
  // Both on by default (--no-entry-tail turns them off).
  bool damp_across = true;
  // The hand-over waits until the damping's commands are this small (the placement's controller
  // starts from zero on every axis: a larger step at the hand-over took Z3 to 3,228 N).
  double pitch_handover = 0.005 * 3.14159265358979 / 180.0, across_handover = 0.0002;  // rad; m
  // 0.068 at 20 Hz goes unstable (both signs); 0.02 through 5 Hz holds at zero error.
  double across_gain_s = 0.02, across_max = 0.005, across_lowpass_hz = 5.0;  // s; m; Hz
  double pitch_lowpass_hz =
      20.0;  // the pitch rate's filter (100 Hz took the cradles' Z to 2,964 N on gyro noise)
  double swivel_max = 1.5 * 3.14159265358979 / 180.0;  // rad, within the swivel's +-2 deg
  double bound_hz = 10.0;                              // the bound's filter
  double yaw_hz = 1.36, yaw_fastest_hz = 3.36;         // the bracket of the yaw mode
  double across_hz = 0.95, across_fastest_hz = 1.6;    // the rover's across mode, 150-500 kN/m
  double tilt_height = 1.5;  // m: the grip over the roll's pivot, at least (its force's tilt share)
  double slow_hz = 2.0, fastest_hz = 5.0;                      // along, vertical and pitch
  double rate_noise = 0.0015 * 3.14159265358979 / 180.0;       // rad/s/sqrt(Hz)
  double rate_bias = 1.0 * 3.14159265358979 / 180.0 / 3600.0;  // rad/s, at most
  // `--bound-less-plan` (off): the bound's along part reads the specific force along
  // less the drive's planned acceleration (else it reads the drive's own braking for ~0.61 s).
  bool along_less_plan = false;
  double force_noise = 1.3e-4;  // m/s^2/sqrt(Hz)
  // The hand-over's limits on the bound's parts (m): across + yaw, vertical +
  // pitch, along (2 mm: the bound reads 2-7 times the ends' motion the scene
  // then shows; the sweeps report that truth).
  double across_limit = 0.002, vertical_limit = 0.002, along_limit = 0.002;
};

class SwayDamper {
 public:
  // `reach`: the farther of the bay's ends from the masts' midpoint (m);
  // `dt`: the control step (s); `seed`: the unit's noise for this draw.
  SwayDamper(const SwayDamperSettings& s, double reach, double dt, std::uint32_t seed);
  // One control step: the unit's true rates (rad/s) and specific forces
  // (m/s^2) in the grip's frame (x across, y along, z up; the scene's
  // sensors, to which the noise and bias are added here) and the planned
  // heading rate (rad/s). Returns the swivel's command (rad).
  // `planned_along`: the drive's planned acceleration along the row (m/s^2;
  // along_less_plan).
  double Step(const std::array<double, 3>& rate, const std::array<double, 3>& force,
              double planned_rate, double planned_along = 0.0);
  // The bound on the ends' motion over the last window (m), and whether a
  // whole window has been seen.
  double SwayBound() const;
  // Every part within its limit.
  bool Within() const;
  bool WindowFull() const { return static_cast<int>(history_.size()) >= window_; }
  double swivel() const { return swivel_; }
  double pitch() const { return pitch_; }    // the carriage's pitch command (rad)
  double across() const { return across_; }  // the side-shift's command (m)
  // The last rates and specific forces read, noise and bias in.
  const std::array<double, 3>& rate_sensed() const { return rate_; }
  const std::array<double, 3>& force_sensed() const { return force_read_; }
  // The bound's parts (m): across + yaw, vertical + pitch, along; yaw, pitch.
  std::array<double, 5> SwayParts() const;

 private:
  SwayDamperSettings s_;
  double reach_, dt_, alpha_, alpha_pitch_ = 1, alpha_across_ = 1, beta_, filtered_ = 0,
                              swivel_ = 0, pitch_filtered_ = 0, pitch_ = 0, roll_filtered_ = 0,
                              across_ = 0, rate_sigma_ = 0, force_sigma_ = 0;
  std::array<double, 3> bias_{}, slow_{};  // the bound's filters: yaw rate, pitch rate, unused
  std::array<double, 3> force_{};          // the bound's filters: across, along, vertical
  std::array<double, 3> rate_{}, force_read_{};
  bool started_ = false;
  int window_ = 1;
  std::deque<std::array<double, 5>> history_;  // yaw rate, pitch rate, across, along, vertical
  std::mt19937 rng_;
  NormalDraw unit_{0.0, 1.0};
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ENTRY_SWAY_H_
