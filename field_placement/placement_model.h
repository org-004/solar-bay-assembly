// The placement scene of run 104 as MuJoCo XML: a straddle portal on four
// tyre springs holding a finished bay on its carriage axes over the pile line,
// the placed bay on its saddle with its neck free, and two piles' saddles at
// sampled errors. Library field.md and rover.md hold the figures; "ours" marks
// a number this run chose.
//
// World: Y along the row, X across, Z up. The placed bay's shoulder (its tube's
// end, the neck's root) is at Y = 0; its neck stands to Y = 0.1.
//   - Pile A, the placed bay's saddle, 0.5 m before the shoulder; the placed
//     bay's plain end rests on the bay before it at Y = -10.616 (pitch and yaw
//     hinges at that point, the pitch hinge with a spring whose stiffness the
//     draw sets: free gives the neck's 2.24 deg, stiff about 1.2 deg, field.md).
//   - Pile B, the new bay's saddle, at Y = 10.116: one pile per bay, so each
//     bay rests on its saddle and on the joint (ours; it gives 100's 2.24 deg).
//   - Saddles: 90 deg V-blocks (ours) whose seat holds the tube's axis 87.7 mm
//     above the pile top; the faces reach about 0.1 m above the tube's bottom.
// Bays: 410.3 kg over 10.616 m (38.65 kg/m), EI 4.18e5 N m^2, CG 0.103 m above
// the axis, modules lumped as mass and inertia on the tube (ours). The new bay:
// a rigid span between hold_3 and hold_7 (4.576 m; its own first mode,
// clamped-clamped, is 17.7 Hz) and two overhangs of 3.02 m, each kOverhangLinks
// rigid links on pitch and yaw hinges with springs EI/l (a Hencky chain, ours).
// The placed bay: kPlacedLinks links the same way, no roll (it is fastened).
// Portal: 1,800 kg, CG 1.2 m, a body on a vertical slide, a roll hinge and a
// pitch hinge at the ground whose springs are four tyres of 100 kN/m at
// +-1.575 m across and +-2.25 m along (ours: wheelbase 4.5 m), damping 5 %.
// Its carriage: Y slide, X slide, Z slide, yaw, pitch and roll hinges at the
// bay's centre (light bodies with gravity compensation, ours), welded to the
// new bay's span (the clamp), an equality that the harness switches off at
// release. A joint equality on the bay's roll is the roll lock, switched on at
// release. Each carriage axis has one servo (an affine actuator: kp, kv, force
// limited) whose control the controller writes.
//
// Sensors (MuJoCo sensors; the harness adds noise and latency):
//   neck_pos, neck_quat: the neck tip's frame in the new bay's end-face frame;
//   saddle_pos: pile B's seat in the frame of the new bay's point above it;
//   q0..q5, v0..v5: carriage joint positions and speeds; f0..f5 actuator forces.
#ifndef FIELD_PLACEMENT_PLACEMENT_MODEL_H_
#define FIELD_PLACEMENT_PLACEMENT_MODEL_H_

#include <string>

namespace cell::field_placement {

inline constexpr double kBayLength = 10.616;
inline constexpr double kBayMass = 410.3;
inline constexpr double kBayEI = 4.18e5;
inline constexpr double kBayCgHeight = 0.103;
inline constexpr double kHoldHalfSpan = 2.288;   // hold_3/hold_7, 4.576 m apart
inline constexpr double kSaddleBeforeEnd = 0.5;  // pile to the shoulder
inline constexpr double kSeatAboveTop = 0.0877;  // V-block, axis over pile top
inline constexpr double kArrivalGap = 0.15;      // end face to neck tip, nominal
inline constexpr double kArrivalRise = 0.2;      // axis over the seat at arrival
inline constexpr int kOverhangLinks = 4;
inline constexpr int kPlacedLinks = 8;
inline constexpr double kTrackHalf = 1.575;
inline constexpr double kWheelbaseHalf = 2.25;
inline constexpr double kTyreStiffness = 1.0e5;
inline constexpr double kPortalMass = 1800;
inline constexpr double kPortalCg = 1.2;

// Carriage axis order: 0 Y, 1 X, 2 Z, 3 yaw, 4 pitch, 5 roll.
inline constexpr int kAxes = 6;

// What one draw sets: the machine's stop and the piles' errors (m, rad).
struct Draw {
  double portal_x = 0, portal_y = 0, heading = 0, pitch = 0;
  double pile_a_y = 0, pile_a_x = 0, pile_a_z = 0;   // the placed bay's saddle
  double prev_x = 0, prev_z = 0;                     // the placed bay's plain end
  double pile_b_y = 0, pile_b_x = 0, pile_b_z = 0;   // the new bay's saddle
  double neck_roll = 0;                              // rivet holes' roll
  double end_fixity = 0;                             // 0 pinned .. 1 clamped
};

struct ModelSettings {
  double clearance = 0.001;
  double lead_in = 0.003;
  double pile_top = 1.5;  // m, R5's height (ours, of 1.1 to 1.8)
};

std::string PlacementXml(const Draw& draw, const ModelSettings& settings);

// The servo gains of each axis (kp, kv) and its force limit, and the carriage's
// moving masses seen by each axis (for the controller's feedforward).
struct AxisServo {
  double kp, kv, force_limit, inertia;
};
AxisServo ServoOf(int axis);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_MODEL_H_
