// The time-optimal timing of a move along its own path (task 240): an arm's
// move_torque_limit times a move by one speed scale of a fixed profile
// (layout/layout_torque.h, LargestScale), so only the worst instant of the
// move meets the motors' limit. Here the path speed is as high as the motors
// allow at every point of the path.
//
// The path is the one Trajectory::Plan builds through the move's waypoints
// (arm/path_timing.h): its straight pieces and smoothstep blends, the corners
// it stops at, the same within max_deviation of the checked polyline. Along
// path position s the arm is at q(s); its axes ask
//   tau(s) = a(s) sdd + b(s) sd^2 + d(s) sd + c(s)
// (a = M q', b = M q'' + Coriolis(q'), d = damping q', c = gravity), read
// from ArmDynamics' inverse dynamics (mj_inverse, the held part rigid, the
// track's servo force) at three states per knot. On the knots of
// Trajectory::Knots(kToppLineStep, kToppBlendIntervals) TOPP-RA's two passes
// (Pham & Pham 2018; task 238's docs/rover-cell-topp/topp.py, ported) find
// the fastest x = sd^2 with sdd constant between knots and, at both ends of
// every interval, every axis within limit x its motor's limit and within its
// datasheet speed (ArmMotion's velocity), from rest to rest at each part's
// ends (the path's ends and the corners it stops at). No acceleration or
// jerk cap: the profile is bang-bang in torque, which is why the gate of an
// arm so timed is measured in physics again (docs/rover-cell-topp-plan/).
//
// The knots' interpolation lets inverse dynamics between knots exceed the
// limit by a little (238: up to 0.008), so the timed move is read again by
// ArmDynamics::AlongMove (every 5 ms, as the torque gate) and solved again a
// little lower until it holds the limit.

#ifndef LAYOUT_LAYOUT_TOPP_H_
#define LAYOUT_LAYOUT_TOPP_H_

#include <array>
#include <string>
#include <vector>

#include "layout/layout_plan_data.h"
#include "layout/layout_torque.h"

namespace cell::layout {

// One part of a path (rest to rest) on its knots: s, and per knot q'(s) and
// the coefficients of tau above, seven axes each.
struct ToppPart {
  std::vector<double> s;
  std::vector<std::array<double, 7>> dq, a, b, d, c;
};

// TOPP-RA on one part: x = sd^2 at each knot, |tau_j| <= limit[j] and
// |q'_j sd| <= speed[j]; x is 0 at both ends. False with *error when rest is
// not controllable somewhere (the motors cannot hold the arm still there).
bool ToppSolve(const ToppPart& part, const std::array<double, 7>& limit,
               const std::array<double, 7>& speed, std::vector<double>* x, std::string* error);

// The move along `path` (MoveTrajectory's path with `motion`) timed
// time-optimally at `limit` of every motor's limit (layout/layout_parts.h,
// move_time_optimal): its path speeds at the knots (Segment::path_speed,
// rounded down to 1e-6) and its duration without the settle, as
// SegmentTrajectory plays them. False with *error on a fault.
bool ToppTime(ArmDynamics& dynamics, const std::vector<Config>& path, const std::string& tool,
              const std::string& held, const ArmMotion& motion, const PlanFigures& f,
              double limit, std::vector<double>* path_speed, double* duration,
              std::string* error);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_TOPP_H_
