// MotionOf (layout/layout_plan_data.h): an arm's joint and track limits for
// timing its moves, from the catalogue's datasheet speeds, the layout's
// track and the plan's figures, slowed by the arm's speed_scale.

#include <array>
#include <cmath>
#include <string>

#include "layout/layout_player.h"

namespace cell::layout {

namespace {
constexpr double kPi = 3.14159265358979323846;
}  // namespace

ArmMotion MotionOf(const LayoutScene& scene, int arm, const PlanFigures& f) {
  const SceneArm& a = scene.arm(arm);
  ArmMotion m;
  m.limits.velocity.resize(7);
  m.limits.acceleration.resize(7);
  m.limits.jerk.resize(7);
  m.weights.resize(7);
  m.lower.resize(7);
  m.upper.resize(7);
  const std::string model = a.use ? a.use->model : std::string();
  static const std::array<double, 6> kKukaWeights = {4.5, 4.2, 3.0, 1.8, 1.8, 1.3};
  static const std::array<double, 6> kUrWeights = {1.8, 1.6, 1.0, 0.6, 0.5, 0.4};
  for (int j = 0; j < 6; ++j) {
    const double v = a.cat->joint_speed_deg_s[j] * kPi / 180.0;
    m.limits.velocity[j] = v;
    m.limits.acceleration[j] = v / f.to_full_speed_s;
    m.limits.jerk[j] = m.limits.acceleration[j] / f.jerk_rise_s;
    if (model == "kr210_r2700_2") {
      m.weights[j] = kKukaWeights[j];
    } else if (model == "ur10e") {
      m.weights[j] = kUrWeights[j];
    } else {
      m.weights[j] = j < 3 ? a.cat->reach_m : 0.5 * a.cat->reach_m;
    }
    m.lower[j] = a.lo[j];
    m.upper[j] = a.hi[j];
  }
  const bool track = a.use && a.use->track.has_value();
  const double tv = track ? a.use->track->speed : 1.0;
  const double ta = track ? a.use->track->accel : tv / f.to_full_speed_s;
  m.limits.velocity[6] = tv;
  m.limits.acceleration[6] = ta;
  m.limits.jerk[6] = ta / f.jerk_rise_s;
  m.weights[6] = 1.0;
  m.lower[6] = track ? a.use->track->lo : 0.0;
  m.upper[6] = track ? a.use->track->hi : 0.0;
  // The arm's speed_scale (layout/layout_parts.h): the same paths played slower.
  return ScaledMotion(m, a.use ? a.use->speed_scale : 1.0);
}

ArmMotion ScaledMotion(const ArmMotion& motion, double s) {
  ArmMotion m = motion;
  if (s == 1.0) return m;
  m.limits.velocity *= s;
  m.limits.acceleration *= s * s;
  m.limits.jerk *= s * s * s;
  return m;
}

ArmMotion SegmentMotion(const ArmMotion& motion, const Segment& segment) {
  const bool moving =
      segment.kind == "move" || segment.kind == "approach" || segment.kind == "retreat";
  return ScaledMotion(motion, moving ? segment.speed_scale : 1.0);
}

}  // namespace cell::layout
