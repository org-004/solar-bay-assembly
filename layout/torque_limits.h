// The physics-safe motor torque limits of the catalogue's KUKA models, and of
// an arm as the layout equips it (task 385): what the scorecard's torque gate
// (layout/scorecard_torque.h) holds a plan's inverse dynamics to, and what
// plan_layout holds an arm's timing fields (move_torque_limit,
// move_time_optimal, leg_time_optimal) to before it plans.
//
// A model's limit is 1.0 less physics' largest excess over inverse dynamics
// measured on its arms unclipped (tasks 220, 228, 227). A KR 210 R2700-2 that
// carries a two-module gripper (a tool with "pair", run 331) has its own,
// lower limit: run 369 measured +0.131 on line L's frame-2 take, frame 1's
// module held 0.572 m off the flange's axis (physics 1.000 at j3, a clip,
// against inverse dynamics 0.869; docs/rover-cell-line-l-physics/README.md),
// against +0.118 on one module, and the step that set it held one module
// off the axis: on the same arm the steps holding nothing read at most
// +0.1052 (back to wait) and the closed pair at most +0.0861. So a pair arm's
// segments holding one module off the axis (held "module", frame 1's alone,
// or "module pair open", frame 2 taking) are held to 0.86, the rest to the
// model's 0.88; a pair arm timed over these is refused by plan_layout and
// fails the gate. A KR 210 with one module keeps 0.88 everywhere.

#ifndef LAYOUT_TORQUE_LIMITS_H_
#define LAYOUT_TORQUE_LIMITS_H_

#include <string>

#include "layout/layout_parts.h"

namespace cell::layout {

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
// A KR 210 R2700-2 with a two-module gripper holding one module off the
// flange's axis (task 385 from run 369's +0.1310, rover_cell_line_l and _m8
// bay 0, step 41, j3, servos lifted four times).
inline constexpr double kTorqueLimitKr210Pair = 0.86;
double TorqueLimitOf(const std::string& key);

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

// True when the arm carries a two-module gripper (a tool with pair_pitch_m).
bool CarriesModulePair(const ArmUse& arm);
// True when the arm's limits are the pair's (a KR 210 carrying a pair).
bool HasPairTorqueLimit(const ArmUse& arm);
// True when a pair arm holding `held` (a Segment's held) holds one module off
// the flange's axis: "module" (frame 1's alone) or "module pair open".
bool HoldsOffAxis(const ArmUse& arm, const std::string& held);
// The arm's limit as equipped over a segment holding `held`: the pair's when
// it holds off the axis, else its model's.
double TorqueLimitOf(const ArmUse& arm, const std::string& held);
double LegToppLimitOf(const ArmUse& arm, const std::string& held);
// The least of those over any segment: the pair's for a pair arm.
double TorqueLimitOf(const ArmUse& arm);
double LegToppLimitOf(const ArmUse& arm);

// Why plan_layout refuses the arm's timing ("" when it does not): an arm with
// the pair's limit must time its moves by torque (move_torque_limit);
// move_torque_limit, move_time_optimal and leg_time_optimal may not exceed
// the pair's off-axis limit, or with off_axis_torque_limit the model's, that
// field then at most the off-axis limit. Other arms are not held here (their
// timing fields have planned above their gate's figure since task 223; the
// gate reads what the plan does).
std::string TimingOverLimit(const ArmUse& arm);

}  // namespace cell::layout

#endif  // LAYOUT_TORQUE_LIMITS_H_
