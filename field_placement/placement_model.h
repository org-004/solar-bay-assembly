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
// The portal of interfaces/rover_envelope.json (run 105's form (b')): track
// 3.15 m, 2,500 kg; its frame of 11.2 m between the crossbeams' inner faces
// puts the wheels at +-5.6 m along (run 108, ours: run 104 had 4.5 m and
// 1,800 kg). Its inertia as a solid box 11.6 x 3.5 x 2.9 m (ours).
inline constexpr double kTrackHalf = 1.575;
inline constexpr double kWheelbaseHalf = 5.6;
inline constexpr double kTyreStiffness = 1.0e5;
inline constexpr double kPortalMass = 2500;
inline constexpr double kPortalCg = 1.2;
inline constexpr double kPortalLength = 11.6, kPortalWidth = 3.5, kPortalHeight = 2.9;
// The bays' axial compliance (run 108): the tube's EA (124 x 3.0, E 200 GPa)
// over the new bay's near overhang, lumped as two slides in series, one
// between its span and the overhang and one under the overhang's last link,
// and over the placed bay from its plain end to its saddle,
// lumped as a slide under its last link (the neck's); damping zeta 0.05
// (ours). Run 104's bays were rigid along their axes.
// Run 117 (ModelSettings::axial_chain, the default): a chain along each tube
// instead. The near overhang's four links are each split into axial_split
// bodies on slides of EA over their length (eight elements of 0.378 m by
// default); the far overhang slides on EA over its length against the span
// (so its 117 kg is not rigidly behind the impact); every link of the placed
// bay slides on EA over its length (nine elements, its plain end held along
// the axis by the bay before it). The span between the grips stays rigid with
// the carriage. Its highest axial mode, about 12.8 kHz rad/s, needs a time
// step of 0.05 ms (omega h 0.64; 0.5 ms is unstable for the explicit springs
// of implicitfast).
inline constexpr double kTubeEA = 2.0e11 * 1.1404e-3;
inline constexpr double kAxialZeta = 0.05;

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
  // Run 119, the latch (latch_model.h): the neck's bottom hole (diameter, its
  // centre's offset around the neck and along it from nominal) and the pin's
  // axis offset in the plain end (its hole's position plus the pin's place in it).
  double neck_hole_d = 0.014315, neck_hole_x = 0, neck_hole_y = 0;
  double pin_x = 0, pin_y = 0;
};

struct ModelSettings {
  double clearance = 0.001;
  double lead_in = 0.003;
  double pile_top = 1.5;  // m, R5's height (ours, of 1.1 to 1.8)
  // Run 117: the bays' axial compliance as a chain along each tube (see
  // kTubeEA) at the time step it needs; false gives run 108's lumping at
  // 0.5 ms. axial_split: axial elements per link of the near overhang.
  bool axial_chain = true;
  int axial_split = 2;
  double timestep = 0.00005;  // s; the controller steps every 0.5 ms
  // Run 128: the tyres' vertical stiffness per wheel (N/m) and damping ratio
  // (of each of the portal's bounce, roll and pitch on them). The defaults
  // are run 108's guesses (ours); docs/placement/tyres/ gives published ranges.
  double tyre_stiffness = kTyreStiffness;
  double tyre_zeta = 0.05;
};

std::string PlacementXml(const Draw& draw, const ModelSettings& settings);

// The carriage's height over the ground at arrival: kArrivalRise over the
// seat, raised when the portal's pitch tips the far end down, so that both
// ends arrive at least kArrivalRise over their seats (run 108, ours: in run
// 104's draw 195 the far end arrived on saddle B's arm).
double ArrivalGripHeight(const Draw& draw, const ModelSettings& settings);

// The servo gains of each axis (kp, kv) and its force limit, and the carriage's
// moving masses seen by each axis (for the controller's feedforward).
struct AxisServo {
  double kp, kv, force_limit, inertia;
};
AxisServo ServoOf(int axis);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_MODEL_H_
