// A leg played on a smooth reference (task 228).
//
// The plan's legs (approach and retreat, layout/layout_plan_data.h) are lists
// of the checker's samples of a straight move of the tool, about 25 joint-space
// waypoints, timed by the leg's law: the fraction s of the path's joint-space
// length at time u of 1 is 3u^2 - 2u^3 (layout/layout_player.cc, LegFraction).
// ConfigAt plays that fraction along the straight pieces between the
// waypoints, so each joint's speed jumps at every waypoint and its
// acceleration is a train of impulses there. A physics run that differentiates
// the reference every 0.5 ms tick (physics/physics_run.h, kDifference) fed the
// servos a reference acceleration swinging between about 1.7 and 5.5 rad/s^2
// every ~11 ms on the KR 10's joint 2 (run 223), which no robot controller
// commands: a KUKA controller's spline motion is smooth through its points.
//
// LegSpline is the same path as a cubic spline in s through the same
// waypoints at the same fractions (knots at their cumulative joint-space
// lengths, as AlongPath has them; natural ends; zero-length pieces skipped).
// Played by the same law, the arm passes every waypoint at the same instant
// and pose as before; between waypoints the pose, speed and acceleration are
// continuous (acceleration P''(s) s'^2 + P'(s) s'' with P twice continuously
// differentiable), and the tick-to-tick change of the acceleration is bounded
// by the spline's jerk times the tick. Its pose between two waypoints differs
// from the straight piece's by a fraction of the pieces' bend (micro-radians
// on the cell's legs, whose waypoints sample one smooth IK curve).
//
// Only the physics run plays legs so (physics/physics_arm.cc,
// physics/physics_run.cc); the planner, the verifier and the torque gate keep
// ConfigAt, so that no plan changes. ArmDynamics may read it (opt-in,
// layout/layout_torque.h, smooth_legs).

#ifndef LAYOUT_LAYOUT_LEG_SPLINE_H_
#define LAYOUT_LAYOUT_LEG_SPLINE_H_

#include <map>
#include <string>
#include <utility>
#include <vector>

#include "layout/layout_plan_data.h"
#include "layout/layout_player.h"

namespace cell::layout {

// The leg's law (layout/layout_player.cc's LegFraction): the fraction of the
// leg's length at time u of 1, u clamped to [0, 1].
double LegLaw(double u);

class LegSpline {
 public:
  explicit LegSpline(const std::vector<Config>& path);
  // The point at fraction s of the path's joint-space length (clamped to
  // [0, 1]); at a waypoint's fraction, the waypoint.
  Config At(double s) const;
  // The point, its first and its second derivative in s at fraction s
  // (clamped to [0, 1]): a time-optimal leg's path (task 268, LegToppTime).
  void Derivatives(double s, Config* q, Config* d1, Config* d2) const;
  // The knots' fractions, one per waypoint kept (the first 0, the last 1).
  const std::vector<double>& knots() const { return s_; }

 private:
  std::vector<double> s_;  // Knots.
  std::vector<Config> q_;  // Waypoints at the knots.
  std::vector<Config> m_;  // Second derivatives in s at the knots.
};

// Where the arm is at plan time t of a leg segment on the smooth reference:
// spline.At(LegLaw((t - t0) / (t1 - t0))), the path's ends outside [t0, t1];
// a leg with path speeds (task 268) at LegToppFraction(path_speed, t - t0).
// `spline` is LegSpline(segment.path).
Config SmoothLegAt(const Segment& segment, const LegSpline& spline, double t);

// The reference a physics run plays for one arm: the player's pose
// (PlanPlayer::At), except on an approach or a retreat, where SmoothLegAt.
// `arm` indexes the player's arms (the layout's order); `name` finds the
// arm's segments in the plan. Keeps the splines it has made: one per run, not
// shared between threads.
class SmoothReference {
 public:
  SmoothReference(const PlanPlayer& player, int arm, const std::string& name);
  Config At(double t) const;

 private:
  const PlanPlayer& player_;
  int arm_;
  int plan_arm_ = -1;                         // Index into the plan's arms, -1 if it has none.
  mutable std::map<int, LegSpline> splines_;  // By segment index.
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_LEG_SPLINE_H_
