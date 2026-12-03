// The placement controller of run 104: phases P1 to P9 (run 092 as revised by
// run 100) for a straddle portal setting a finished bay onto the placed bay's
// neck and its saddle. It reads only sensor data (principle P3): frames of a
// camera (the neck tip's pose in the bay's end-face frame and the far saddle's
// seat in the frame of the bay's point above it), delivered late and noisy, and
// its own axes' encoders and force sensors. It writes each carriage axis's
// servo control. It knows the bay's design (lengths, the overhang's static
// slope) and its own servos, nothing of the scene's truth.
//
// Phases (seconds per phase are what it reports):
//   P1 sense: five camera frames, averaged.
//   P2 coarse: one move of all six axes at once, each rest-to-rest with its
//      acceleration limit (2 m/s^2 at the bay's ends, ours), that aligns the
//      bay's end with the neck's axis and roll, kStandoff short of its tip.
//   P3 settle: from the move's command end until the sensed lateral position
//      of the neck stays within +-tol over kSettleWindow (tol 0.19 mm bare,
//      1.36 mm with a 3 mm lead-in: field.md's 99 % sigma, i.e. 0.38 of the
//      capture c/2 + w). With `shaped`, every move's command is convolved
//      with three ZV shapers (the bay's 6.40 Hz, zeta 0.02; the overhangs
//      flapping opposite ways on the portal's pitch, 4.07 Hz, zeta 0.02; the
//      portal on its tyres at 1.71 Hz, zeta 0.05, between the model's pitch
//      1.68 and roll 1.74 Hz; the model's modes as identified by run 104, ours)
//      and the shaper's extra time counts in P3.
//      `shaped` acts on P2 and P5, whose residual is the settle; P6's and
//      P7's moves are always shaped (unshaped, the portal's pitch rings and
//      the slide jams on the neck's tip).
//   P4 verify: five fresh frames, averaged.
//   P5 fine: while the residual is over the fine tolerance (0.2 of the capture
//      laterally, 0.2 deg in pitch and yaw, 0.15 deg in roll; ours), a
//      correction move, its settle and a new P4, at most three moves.
//   P6 insert: along the bay's end axis, standoff + neck length - 5 mm at the
//      acceleration limit (0.5 m/s^2 when the capture c/2 + w is under 2 mm,
//      ours), then a creep at 20 mm/s (4 mm/s once the camera sees
//      the face within 1.5 mm of the shoulder) whose force is capped at
//      kInsertForce (1.5 kN, ours) until the axis stalls against the shoulder;
//      a stall before the camera sees the face within 3 mm of the shoulder is
//      a jam on the neck's tip, and the controller stops.
//      The portal pitches on its tyres under the slide's acceleration (about
//      1.2 mrad, 5 mm at the joint, at 2 m/s^2), more than the capture: from
//      P6's start the carriage cancels the portal's pitch and roll since then,
//      read from an inclinometer on the portal, at the bay's end, across and
//      in height, until the neck is 10 mm inside the bore.
//   P7 lower: rotate the bay about its end (yaw and pitch) to put its far
//      point on the sensed saddle seat, then admittance on X, Z, yaw and pitch
//      (forces low-passed at 20 ms) until each cradle's Z and X force is under
//      0.8 kUnloaded (kUnloaded 150 N, ours) for 25 ms. From P7 on, the Y axis
//      holds half the insertion limit against the shoulder.
//   P8 fasten: the roll lock, an ideal clamp engaged by the harness (one
//      rivet, 2.0 s, reported beside the measure, not simulated).
//   P9 release: the clamp opens (instant in the model).
#ifndef FIELD_PLACEMENT_PLACEMENT_CONTROL_H_
#define FIELD_PLACEMENT_PLACEMENT_CONTROL_H_

#include <array>
#include <deque>
#include <string>
#include <vector>

#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

inline constexpr int kPhases = 9;
inline constexpr double kStandoff = 0.030;     // m, after P2 and P5 (ours)
inline constexpr double kInsertForce = 1500;   // N, the insertion's force limit (ours)
inline constexpr double kUnloaded = 150;       // N per cradle axis (ours)
inline constexpr double kSettleWindow = 0.30;  // s, half the portal's period (ours)

struct CameraFrame {
  double stamp = 0;  // s, when it was taken
  Vec3 neck;         // neck tip in the end-face frame
  Mat3 neck_rot = Identity();
  Vec3 saddle;       // seat in the far point's frame
};

struct AxisReading {
  std::array<double, kAxes> q{}, v{}, f{};
  double portal_pitch = 0, portal_roll = 0;  // rad, inclinometer, since arrival
};

struct ControlSettings {
  bool shaped = true;
  double clearance = 0.001;
  double lead_in = 0.003;
  double carriage_height = 1.79;  // m, the carriage's axes over the ground (machine)
};

class PlacementController {
 public:
  explicit PlacementController(const ControlSettings& settings);

  // One control step at time t: the frames delivered since the last step and
  // the axes' readings. Returns each axis's control.
  std::array<double, kAxes> Step(double t, const std::vector<CameraFrame>& frames,
                                 const AxisReading& axes);

  bool release_requested() const { return release_; }
  bool failed() const { return !failure_.empty(); }
  const std::string& failure() const { return failure_; }
  int phase() const { return phase_; }
  // Seconds per phase P1..P9 (P8 and P9 are 0: see the header).
  const std::array<double, kPhases>& phase_seconds() const { return seconds_; }
  // When P2's command ended and when the first fine move did (or -1).
  double coarse_command_end() const { return coarse_end_; }

 private:
  struct AxisMove {
    double q0 = 0, q1 = 0, accel = 1, duration = 0;
  };
  struct Motion {
    double start = 0;
    bool shaped = false;
    std::array<AxisMove, kAxes> axes{};
    double unshaped_end = 0, end = 0;
  };

  void StartMotion(double t, const std::array<double, kAxes>& from,
                   const std::array<double, kAxes>& to, bool shaped, double accel_scale = 1.0);
  void Reference(double t, std::array<double, kAxes>* q, std::array<double, kAxes>* v,
                 std::array<double, kAxes>* a) const;
  std::array<double, kAxes> AlignTarget(const CameraFrame& sense,
                                        const std::array<double, kAxes>& q, double standoff) const;
  std::array<double, kAxes> PoseToAxes(const Mat3& rot, Vec3 pos,
                                       const std::array<double, kAxes>& q) const;
  bool Settled(double since) const;
  bool Average(double since, int count, CameraFrame* out) const;
  bool NeedsFine(const CameraFrame& sense) const;
  void Enter(int phase, double t);

  ControlSettings settings_;
  double tol_settle_ = 0, tol_fine_ = 0;
  std::deque<CameraFrame> frames_;
  int phase_ = 1;
  double phase_start_ = 0;
  std::array<double, kPhases> seconds_{};
  Motion motion_;
  bool moving_ = false;
  std::array<double, kAxes> hold_{};
  bool hold_set_ = false;
  int fine_moves_ = 0;
  double settle_from_ = 0;
  double coarse_end_ = -1;
  // P6 and P7 state.
  int sub_ = 0;
  double creep_start_ = 0, creep_s_ = 0;
  bool creep_slow_ = false;
  std::array<double, kAxes> creep_from_{};
  Vec3 insert_dir_;
  double pitch0_ = 0, roll0_ = 0;  // the portal's attitude at P6's start
  double comp_x_ = 0, comp_z_ = 0;  // P6's correction for it
  bool comp_frozen_ = false;
  double admit_v_[kAxes] = {};
  std::array<double, kAxes> force_lp_{};  // axis forces, low-passed (20 ms)
  double push_sign_ = -1;
  int unloaded_steps_ = 0;
  bool release_ = false;
  std::string failure_;
};

// The ZV-ZV shaper's impulses (time, amplitude) the controller uses.
std::vector<std::array<double, 2>> ShaperImpulses();

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_CONTROL_H_
