// Task 305 (paper run 300): the bay pitched up inside the joint's clearance
// at engage, so that its far end clears pile B's saddle over a dip at pile A
// that the placed neck's rise does not cover. The controller (placement_control.cc,
// at its size cap) takes the offset from here.
//
// A plain end tilted theta to the neck fits over the overlap L when its axis
// crosses the neck's at the overlap's middle and theta L <= c (field.md: the
// joint's angle at full depth c/L). The sensing's 3-sigma error eats into c:
// s = 3 (sigma of the neck's place + sigma of its angle x L), the bought
// profiler's 0.05 mm and 0.05 deg give 0.41 mm (300's budget 0.41-0.56), so
// theta = atan((c - s) / L): 0.05 / 0.34 / 0.62 deg at c = 0.5 / 1.0 / 1.5 mm.
// The controller turns it on only as far as the sensed far point needs:
// aligned on the neck, the far point would stand h over its seat (P1's
// snapshot of the seat plus the aligned pose's change at the far point);
// it needs |x| (a 90 deg V's faces) plus kEngageMargin.
#ifndef FIELD_PLACEMENT_ENGAGE_OFFSET_H_
#define FIELD_PLACEMENT_ENGAGE_OFFSET_H_

#include <algorithm>
#include <array>
#include <cmath>

namespace cell::field_placement {

inline constexpr double kEngageMargin = 0.010;  // m, the far point's axis over the V's faces (ours)

// The largest offset (rad) for a diametral clearance c over the overlap (m)
// and the sensor's sigmas (m, rad); 0 when the budget eats the clearance.
inline double EngageOffsetMax(double clearance, double overlap, double neck_sigma,
                              double angle_sigma) {
  const double budget = 3.0 * (neck_sigma + angle_sigma * overlap);
  return std::atan(std::max(0.0, clearance - budget) / overlap);
}

// The offset (rad, up) for a move from `hold` to `aligned` (the axes: X at
// [1], Z at [2], yaw at [3], pitch at [4]) given the seat in the far point's
// frame (saddle_x, saddle_z), the far point and the end along the bay (far_y,
// end_y): the move takes the far point across by far_x and up by far_z.
inline double EngagePitchOffset(const std::array<double, 6>& hold,
                                const std::array<double, 6>& aligned, double far_y, double end_y,
                                double saddle_x, double saddle_z, double max_offset) {
  if (max_offset <= 0) return 0;
  auto far_x = [&](const std::array<double, 6>& q) {
    return q[1] - far_y * std::sin(q[3]) * std::cos(q[4]);
  };
  auto far_z = [&](const std::array<double, 6>& q) { return q[2] + far_y * std::sin(q[4]); };
  const double x = saddle_x - (far_x(aligned) - far_x(hold)),
               h = far_z(aligned) - far_z(hold) - saddle_z;
  return std::clamp((std::abs(x) + kEngageMargin - h) / (far_y - end_y), 0.0, max_offset);
}

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ENGAGE_OFFSET_H_
