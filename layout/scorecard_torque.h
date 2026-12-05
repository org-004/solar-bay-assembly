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
// arms built from models/arm.xml (source "kuka", the KR 210 R2700-2), whose
// actuators hold the torque of each axis as forcerange. The KR 10 and KR 20
// models (models/kr10_r1100_2.xml, kr20_r1810_2.xml) have no motors, and no
// other model's limits are held to a source: such an arm is listed as not
// gated, with the reason, never passed in silence. A gated arm whose model
// cannot be built is an error, not a pass.
//
// Inverse dynamics runs 1 to 7 % below physics on unsaturated moves, and
// servo feedback adds about 0.05 on joint 1 (library physics.md, runs 045 and
// 209: on rover_cell_v11 physics read 0.951 and 0.964 on joint 1 where this
// reads at most 0.900); the gate's limit is 1.0 of the inverse dynamics.

#ifndef LAYOUT_SCORECARD_TORQUE_H_
#define LAYOUT_SCORECARD_TORQUE_H_

#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"

namespace cell::layout {

inline constexpr char kTorqueGateName[] = "motor_torque_ratio";

// One arm's worst demand over the plan.
struct ArmTorque {
  std::string arm;
  std::string model;          // The catalogue key.
  bool gated = false;
  std::string why;            // Not gated: why.
  double ratio = 0.0;         // Worst |force| / limit, rounded to 4 decimals.
  std::string axis;           // "j1" to "j6" or "track"; "" when no segment.
  int step = -1, bay = -1;    // Where the worst is; -1 when no segment.
  std::string segment;        // "move wait -> tools", "approach", "work", ...
  int segments = 0;           // Segments run through the dynamics.
  double exact = 0.0;         // The worst unrounded (not in the file): the gate holds it.
};

// True when the catalogue model `key` carries motor torque limits.
bool ModelHasTorqueLimits(const std::string& key);

// Every arm of `layout` in its order, gated or not, over every bay of
// `plan`. Nothing, with *error set, when a gated arm's dynamics cannot be
// built or a segment cannot be run.
std::optional<std::vector<ArmTorque>> ComputeArmTorque(const Layout& layout, const Plan& plan,
                                                       const ModelPaths& paths,
                                                       std::string* error);

// The card's section: one line per arm.
std::string TorqueText(const std::vector<ArmTorque>& arms);

}  // namespace cell::layout

#endif  // LAYOUT_SCORECARD_TORQUE_H_
