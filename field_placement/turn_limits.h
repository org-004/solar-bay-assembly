// Tasks 285 and 296: two limits on the turns the controller commands on a crest
// at the joint pile (placement_control.cc), apart so that the controller stays
// within its size cap.
#ifndef FIELD_PLACEMENT_TURN_LIMITS_H_
#define FIELD_PLACEMENT_TURN_LIMITS_H_

#include <algorithm>
#include <cmath>

namespace cell::field_placement {

// Task 285: P7's turn onto the saddles past kEdgeTurn (a crest at pile A)
// pivots toward the face's rim that it presses into the seated shoulder (below
// for a turn down), ramped in over kEdgeRamp: about the face's centre a 3.4 deg
// turn drove the rim r sin 3.4 deg = 3.7 mm in, 1.6 kN axial. Flat ground's
// turns reach 2.3 deg and are as before. Returns the pivot's offset (m) along
// the bay's vertical, signed with the turn.
inline double EdgePivot(double pitch, double tube_radius) {
  constexpr double kDegree = 3.14159265358979323846 / 180.0;
  constexpr double kEdgeTurn = 2.4 * kDegree, kEdgeRamp = 0.5 * kDegree;
  const double edge = std::clamp((std::abs(pitch) - kEdgeTurn) / kEdgeRamp, 0.0, 1.0);
  return std::copysign(tube_radius * edge, pitch);
}

// Task 296 (R4): P2's coarse move pitches the bay on the masts' trapezoid; its
// pitch acceleration loads the heavier cradle on top of its static share.
// Measured in the scene (8 modules, +2 deg crest at pile A, 1.47 m, the 300
// kN/m shapers, draw 18: the static hold_6 2,228 N, a 3.75 deg turn at 0.56
// rad/s^2 reached 3,003 N; at 0.8, 0.65 and 0.5 of the acceleration 2,898,
// 2,815 and 2,732 N): the peak is the static load plus kCradleRise plus
// kCradlePerPitchAccel times the pitch acceleration. Returns the scale on the
// move's acceleration that keeps that under kCradleTarget (5 % under the
// cradle's 3,000 N), 1 when it is already under. The fit is of long turns:
// below kEdgeTurn's 2.4 deg (flat ground's P2 turns reach 2.2 deg, mostly short
// and triangular, which load the cradle less than the fit says) it is 1.
// dz and dpitch: the move's height (m) and pitch (rad); half_span: the masts'
// half spacing (m); fz, fpitch: the masts' sensed force (N) and pitch moment
// (N m) at rest, whose larger cradle share is the heavier cradle's static load.
inline double PitchAccelScale(double dz, double dpitch, double half_span, double mast_accel,
                              double fz, double fpitch) {
  const double heavier_n = (std::abs(fz) + std::abs(fpitch / half_span)) / 2;
  if (std::abs(dpitch) < 2.4 * 3.14159265358979323846 / 180.0) return 1.0;
  constexpr double kCradleTarget = 2850, kCradleRise = 233,
                   kCradlePerPitchAccel = 970;  // N, N, N s^2/rad
  const double stroke =
      std::max(std::abs(dz - half_span * dpitch), std::abs(dz + half_span * dpitch));
  if (stroke < 1e-6) return 1.0;
  const double pitch_accel =
      mast_accel * std::abs(dpitch) / stroke;  // the longer mast at its limit
  const double room = kCradleTarget - heavier_n - kCradleRise;
  if (kCradlePerPitchAccel * pitch_accel <= room) return 1.0;
  return std::clamp(room / (kCradlePerPitchAccel * pitch_accel), 0.25, 1.0);
}

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_TURN_LIMITS_H_
