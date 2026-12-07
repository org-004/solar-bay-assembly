// The motor torque gate of a scorecard (task 199; layout/scorecard.md, "The
// motor torque gate"): every joint of every arm within its motor's torque over
// the bays of the committed plan, or the layout does not pass.
//
// For each arm of the layout, every segment of the plan's bays that has a path
// (moves, approaches, work and retreats; waits stand still under the arm's
// brakes) is run through ArmDynamics::AlongSegment (layout/layout_torque.h):
// inverse dynamics (mj_inverse) along the segment as the plan times it, at the
// segment's own speed_scale, with the tool on the flange and the held part
// rigid at the tool's working point. The demand is |force| over the motor's
// limit for joints 1 to 6 and the track. An arm's figure is its worst demand
// over all of them, with the joint, step, bay and segment where it is.
//
// An arm is gated when its catalogue model carries motor torque limits: the
// KUKA models, whose actuators hold the torque of each axis as forcerange,
// the vendor's URDF effort (kroshu/kuka_robot_descriptions at d2fa437):
// models/arm.xml (source "kuka", the KR 210 R2700-2) and, since task 220,
// models/kr20_r1810_2.xml and kr10_r1100_2.xml (the pin arms' KR 20 R1810-2
// and the bolt arm's KR 10 R1100-2, servos since run 204). No other model's
// limits are held to a source: such an arm is listed as not gated, with the
// reason, never passed in silence. A gated arm whose model cannot be built is
// an error, not a pass. A held pin magazine (no body in the model) is a
// 0.5 kg point mass at the tool's working site.
//
// The limit is not 1.0 (task 220, R3). Physics reads above inverse dynamics:
// the position servos lag their target and push back (library physics.md),
// so a plan at 0.99 here could clip a motor in physics. Each model's limit is
// 1.0 less the largest excess of physics over inverse dynamics measured on
// any of its arms and joints run unclipped (TorqueLimitOf, kTorqueLimitBasis;
// the measurements in docs/rover-cell-r1/run220/ and run228/): an arm passes when its
// worst demand is at most its model's limit, and the gate names the arm with
// the least margin. One limit for all three models would hold the KR 210s
// to the KR 10's excess, which physics does not show on them.

#ifndef LAYOUT_SCORECARD_TORQUE_H_
#define LAYOUT_SCORECARD_TORQUE_H_

#include <array>
#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"

namespace cell::layout {

inline constexpr char kTorqueGateName[] = "motor_torque_ratio";

// The gate's limit of a catalogue model (task 220, measured again by tasks
// 228 and 227): 1.0 less physics' largest excess over inverse dynamics on that
// model's arms, rounded down to 0.01. Task 227 measured it on the motors from
// KUKA's data (models/*.xml: armature and torque limits, task 227) on
// rover_cell_v12 and rover_cell_v12_m8 (v40), bay 0, every arm and stage,
// with every servo's force limit lifted four times so that none clips,
// physics playing legs on the smooth reference (layout/layout_leg_spline.h;
// docs/rover-cell-v41/README.md). Task 228's figures on the old motors were
// KR 210 0.92, KR 20 0.89, KR 10 0.90. 1.0 for a model without a measurement
// (none is gated today).
inline constexpr double kTorqueLimitKr210 = 0.88;
inline constexpr double kTorqueLimitKr20 = 0.90;
inline constexpr double kTorqueLimitKr10 = 0.93;
double TorqueLimitOf(const std::string& key);
// The limits and their measure, as the gate's basis states them.
inline constexpr char kTorqueLimitBasis[] =
    "limits physics-safe (task 220, measured again by tasks 228 and 227): 1.0 less physics' "
    "largest excess over inverse dynamics, servos unclipped, legs on a smooth reference, motors "
    "from KUKA's data (task 227), rover_cell_v12 and _m8 bay 0: KR 210 0.88 (+0.1184, "
    "module_arm_a j4), KR 20 0.90 (+0.0912, pin_arm_b j2), KR 10 0.93 (+0.0655, bolt_arm j1)";

// The gate's limit of a catalogue model for a leg timed time-optimally
// (Segment::path_speed on an approach or a retreat, arm field
// leg_time_optimal, task 268): 1.0 less physics' largest excess over inverse
// dynamics on such legs, measured as the limits above (servos lifted four
// times, legs on the smooth reference) but segment by segment (a leg's own
// peak against the larger of its and the segment before it's inverse
// dynamics; docs/rover-cell-v43-legs/segments.py), on rover_cell_v15_legs_m8
// bay 0 (seed 1): KR 210 +0.0549 (0.94), KR 20 +0.1257 (0.87), KR 10 none
// over 5 legs (1.00); each held at most at its model's gate above, which is
// not loosened: KR 210 0.88, KR 20 0.87, KR 10 0.93.
inline constexpr double kLegToppLimitKr210 = 0.88;
inline constexpr double kLegToppLimitKr20 = 0.87;
inline constexpr double kLegToppLimitKr10 = 0.93;
double LegToppLimitOf(const std::string& key);
inline constexpr char kLegToppLimitBasis[] =
    "time-optimal legs (task 268) against their own physics-safe limits, measured segment by "
    "segment on rover_cell_v15_legs_m8 bay 0, servos unclipped, each at most its model's: "
    "KR 210 0.88 (+0.0549, module_arm_a j4), KR 20 0.87 (+0.1257, pin_arm_c j2), KR 10 0.93 (none)";

// One arm's worst demand over the plan.
struct ArmTorque {
  std::string arm;
  std::string model;          // The catalogue key.
  bool gated = false;
  std::string why;            // Not gated: why.
  double ratio = 0.0;         // Worst |force| / limit, rounded to 4 decimals.
  double limit = 1.0;         // The gate's limit for this arm (TorqueLimitOf).
  std::string axis;           // "j1" to "j6" or "track"; "" when no segment.
  int step = -1, bay = -1;    // Where the worst is; -1 when no segment.
  std::string segment;        // "move wait -> tools", "approach", "work", ...
  int segments = 0;           // Segments run through the dynamics.
  double exact = 0.0;         // The worst unrounded (not in the file): the gate holds it.
  // Its legs timed time-optimally (task 268), held apart to LegToppLimitOf:
  // the same figures over them; leg_segments 0 (and nothing in the file)
  // without such legs, whose segments are in the figures above.
  int leg_segments = 0;
  double leg_ratio = 0.0, leg_limit = 0.0, leg_exact = 0.0;
  std::string leg_axis;
  int leg_step = -1, leg_bay = -1;
};

// True when the catalogue model `key` carries motor torque limits.
bool ModelHasTorqueLimits(const std::string& key);

// Every arm of `layout` in its order, gated or not, over every bay of
// `plan`. Nothing, with *error set, when a gated arm's dynamics cannot be
// built or a segment cannot be run.
std::optional<std::vector<ArmTorque>> ComputeArmTorque(const Layout& layout, const Plan& plan,
                                                       const ModelPaths& paths,
                                                       std::string* error);

// One arm's demand in one step of the plan: the worst of each axis over the
// step's segments (joints 1 to 6, then the track), unrounded.
struct StepTorque {
  std::string arm;
  int step = -1, bay = -1;
  std::array<double, 7> ratio{};
  int segments = 0;
};

// Every gated arm's demand step by step, in the layout's arm order and each
// arm's segment order (layout/torque_steps.cc prints it beside a physics
// record's torque_ratio: how R3's offset of task 220 was measured). With
// smooth_legs, legs on physics' smooth reference (ArmDynamics::set_smooth_legs;
// task 228, R5); the gate does not use it.
// With `segments`, each segment's own demand too (torque_steps --segments,
// task 268): the arm, step, its kind and start, whether it is a leg with path
// speeds, and the worst of each axis over it.
struct SegmentTorque {
  std::string arm, kind;
  int step = -1, bay = -1;
  double t0 = 0.0;
  bool topp_leg = false;
  std::array<double, 7> ratio{};
};
std::optional<std::vector<StepTorque>> ComputeStepTorque(const Layout& layout, const Plan& plan,
                                                         const ModelPaths& paths,
                                                         std::string* error,
                                                         bool smooth_legs = false,
                                                         std::vector<SegmentTorque>* segments = nullptr);

// The card's section: one line per arm.
std::string TorqueText(const std::vector<ArmTorque>& arms);

}  // namespace cell::layout

#endif  // LAYOUT_SCORECARD_TORQUE_H_
