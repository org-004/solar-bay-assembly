// The placement scene as MuJoCo XML (run 104; task 146: on the rover beneath
// the modules): the rover on its four tyres holding a finished bay on its two
// masts' cradles, the placed bay on its saddle with its neck free, and two
// piles' saddles at sampled errors. Library field.md and rover.md hold the
// figures; the rover's own come from interfaces/rover_envelope.json through
// rover_machine.h; "ours" marks a number a run chose.
//
// World: Y along the row, X across, Z up. The placed bay's shoulder (its tube's
// end, the neck's root) is at Y = 0; its neck stands to Y = 0.1.
//   - Pile A, the placed bay's saddle, 0.5 m before the shoulder; the placed
//     bay's plain end rests on the bay before it at Y = -10.616. Task 305 (the
//     default): joined there to the previous bay's neck end, hinged on its own
//     pile 0.5 m back with the rest of that bay as a spring (a row's support);
//     or (row_support false) pitch and yaw hinges at the plain end, the pitch
//     hinge with a spring whose stiffness the draw sets: free gives the neck's
//     2.24 deg, stiff about 1.2 deg, field.md).
//   - Pile B, the new bay's saddle, at Y = 10.116: one pile per bay, 0.5 m
//     before each joint (the pile plan of runs 140/144: the 10.616 m between
//     piles leaves the rover's 7.20 m pile-free span).
//   - Saddles: 90 deg V-blocks (ours) whose seat holds the tube's axis 87.7 mm
//     above the pile top; the faces reach about 0.1 m above the tube's bottom.
// Bays: 410.3 kg over 10.616 m (38.65 kg/m), EI 4.18e5 N m^2, CG 0.103 m above
// the axis, modules lumped as mass and inertia on the tube (ours). The new bay:
// a rigid span between hold_3 and hold_7 (4.576 m; its own first mode,
// clamped-clamped, is 17.7 Hz) and two overhangs of 3.02 m, each kOverhangLinks
// rigid links on pitch and yaw hinges with springs EI/l (a Hencky chain, ours).
// The placed bay: kPlacedLinks links the same way, no roll (it is fastened).
// Task 181 (ModelSettings::bay, bay_figures.h): or the 8-module bay, 365.3 kg
// over 9.472 m, gripped at hold_2/hold_6: the span between them as above, the
// overhangs 1.876 m (plain end) and 3.020 m (neck end), its CoG 0.572 m off
// the masts' midpoint toward hold_6; the rover centred under the masts' midpoint,
// pile B 0.5 m before the new bay's end, the placed bay an 8-module bay too.
//
// The rover (task 146; the envelope's form, run 140): a body of the envelope's
// length x width from its ground clearance to its height (a uniform box, CG
// halfway, ours), the envelope's mass, on four tyres at +-track/2 across and
// +-wheelbase/2 along. It starts at the hand-over pose of run 161's entry
// (run 162's path at 90 deg/s, replayed, not driven: see placement_run.h):
// stopped, the plain end 0.26 m behind the placed neck's shoulder, the tube's
// axis 0.180 m over seated. Bodies and joints, from the ground up:
//   drive (car_y): the wheels' place along the rover's heading, a slide on the
//     ground moved by the wheel drive (an actuator, the drive's force limit;
//     the wheels and hubs kWheelMass). Axial motion is by driving: there is no
//     slide on the rover.
//   rover: the body on the tyres, springs at the ground: bounce (4 k), side
//     (4 x 0.5 k), along (4 x 0.85 k), roll and pitch (4 k over the track and
//     wheelbase), yaw (the side and along springs at the wheels), damping
//     zeta of the tyre (128) on each. k per wheel by ModelSettings.
//   mast: the masts' compliance at the cradles' height: across 2 x 52 kN/m
//     and yaw from the same springs at +-hold_half (158), along 861 kN/m
//     (160's rigid-rover along mode), zeta kMastZeta.
//   the cradles' axes, as one equivalent carriage at the span's centre: X and
//     yaw the two side-shifts' common and differential stroke (the swivels
//     free), Z and pitch the two masts' common and differential stroke, roll
//     the driven bearing at one clamp. The harness reports each mast's force
//     and stroke from them (X3 = X + l yaw, Z3 = Z - l pitch, l = hold_half).
// The carriage is welded to the new bay's span (the clamp), an equality that
// the harness switches off at release. A joint equality on the bay's roll is
// the roll lock, switched on at release without the latch. Each axis has one
// servo (an affine actuator: kp, kv, force limited) whose control the
// controller writes.
//
// Sensors (MuJoCo sensors; the harness adds noise and latency):
//   neck_pos, neck_quat: the neck tip's frame in the new bay's end-face frame;
//   saddle_pos: pile B's seat in the frame of the new bay's point above it;
//   q0..q5, v0..v5: axis positions and speeds (q0 the drive's encoder);
//   f0..f5 actuator forces (f0 the drive's traction); the masts' along force
//   (a load cell: their spring and damper) and the carriage's acceleration
//   along the rover (an accelerometer), which P6 reads in place of the drive.
#ifndef FIELD_PLACEMENT_PLACEMENT_MODEL_H_
#define FIELD_PLACEMENT_PLACEMENT_MODEL_H_

#include <limits>
#include <string>

#include "field_placement/bay_figures.h"
#include "field_placement/placement_math.h"
#include "field_placement/rover_machine.h"

namespace cell::field_placement {

// Task 181: the bay's length, mass, EI, CoG and holds are ModelSettings::bay
// (bay_figures.h): the 9-module bay (10.616 m, 410.3 kg) by default.
inline constexpr double kSaddleBeforeEnd = 0.5;  // pile to the shoulder
inline constexpr double kSeatAboveTop = 0.0877;  // V-block, axis over pile top
// The hand-over pose of run 161's entry (der 161/162, entry162.py): the plain
// end 0.26 m behind the placed neck's shoulder (0.16 m from its tip) and the
// tube's axis 0.180 m over seated. Task 236: 0.190 m (C16 at the hand-over:
// saddle B's top came to 48.1 mm under the far end, right after the
// lowering, in 100 draws of the 8-module bay at 300 kN/m with the pile 18 mm
// high; ours). The gap counts the rover's pitch (PlacementXml). Task 253:
// 0.170 m (162's 0.16): C16 to the placed bay came to 45.8-47.6 mm (tube to
// neck, the motion's last 0.08 s) in 4 of 100 draws of the 9-module bay at
// 150 kN/m; the stop 10 mm farther back adds 10 mm to P2's drive move.
inline constexpr double kArrivalGap = 0.170;   // end face to neck tip, nominal
inline constexpr double kArrivalRise = 0.190;  // axis over the seat at arrival
inline constexpr int kOverhangLinks = 4;
inline constexpr int kPlacedLinks = 8;
// The rover's tyres per wheel by default: the envelope's tyre_vertical_stiffness,
// the Trelleborg 180/90-16 AF302 at 2.2 bar, 215 kN/m (task 379; the scene's
// default since task 486, 300 kN/m of run 128 before; zeta 0.14 by TyreZetaFor).
inline constexpr double kTyreStiffness = 215e3;
// The masts' moving stages and the cradles above the mast springs (ours).
inline constexpr double kMastTopMass = 60.0;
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

// Axis order: 0 Y (the drive), 1 X, 2 Z, 3 yaw, 4 pitch, 5 roll (the cradles).
inline constexpr int kAxes = 6;

// What one draw sets: the machine's stop and the piles' errors (m, rad).
struct Draw {
  double rover_x = 0, rover_y = 0, heading = 0, pitch = 0;  // the stop at the hand-over pose
  double pile_a_y = 0, pile_a_x = 0, pile_a_z = 0;          // the placed bay's saddle
  double prev_x = 0, prev_z = 0;                            // the placed bay's plain end
  double pile_b_y = 0, pile_b_x = 0, pile_b_z = 0;          // the new bay's saddle
  double neck_roll = 0;                                     // rivet holes' roll
  double end_fixity = 0;                                    // 0 pinned .. 1 clamped
  // Run 119, the latch (latch_model.h): the neck's bottom hole (diameter, its
  // centre's offset around the neck and along it from nominal) and the pin's
  // axis offset in the plain end (its hole's position plus the pin's place in it).
  double neck_hole_d = 0.014315, neck_hole_x = 0, neck_hole_y = 0;
  double pin_x = 0, pin_y = 0;
  // Task 414 (fault_count.h): each pile's plumb along the row and across it
  // and its twist (rad), turning its saddle about the seat. SampleDraw
  // leaves them at zero.
  double pile_a_lean_along = 0, pile_a_lean_across = 0, pile_a_twist = 0;
  double pile_b_lean_along = 0, pile_b_lean_across = 0, pile_b_twist = 0;
};

// Task 418 (row_drive.h): the drive post's bending along the row, N/m: a
// W6x12 H-pile (Nextracker's patents name W6x9 / W6x12 as the conventional
// tracker pile; I = 22.1 in^4 about its strong axis, the stiffer of the two,
// ours) as a cantilever from the ground to the pile top (1.47 m), 3EI/L^3.
// A rigid post (0) seats the 9-module bay at 2.8 kN (the rover's surge on a
// rigid stop; a placed bay's end gives along by its tube's length).
inline constexpr double kDrivePostAlongK = 1.737e6;
inline constexpr double kDriveMass = 120.0;  // kg: NX's 99 kg drive assembly and the adapter (ours)

struct ModelSettings {
  // Task 181: the bay placed (and the placed bay before it, the same kind):
  // the 9-module bay at hold_3/hold_7 or the 8-module bay at hold_2/hold_6.
  BayFigures bay = NineModuleBay();
  double clearance = 0.001;
  double lead_in = 0.003;
  // m: the top of the design case's pile tops, 1.21-1.47 m (manager, turn
  // 139, from run 169; program.md), the worst for the hold_7 cradle's stroke.
  double pile_top = 1.47;
  // Task 146: the tyres' vertical stiffness per wheel (N/m) and damping ratio
  // (run 128: 150 / 300 / 500 kN/m, zeta 0.14 / 0.10 / 0.05).
  double tyre_stiffness = kTyreStiffness;
  double tyre_zeta = 0.14;
  // Run 117: the bays' axial compliance as a chain along each tube (see
  // kTubeEA) at the time step it needs; false gives run 108's lumping at
  // 0.5 ms. axial_split: axial elements per link of the near overhang.
  bool axial_chain = true;
  int axial_split = 2;
  double timestep = 0.00005;  // s; the controller steps every 0.5 ms
  // Task 501: the step from P6 on (the joint's contacts: slide, lower, fasten
  // and the latch's hold after release); 0: timestep throughout. Must divide 0.5 ms.
  double contact_timestep = 0;
  // Task 189: geometry for the picture only (placement_visual.h): the bays'
  // tubes, rails and modules, the rover's body, wheels, masts and cradles,
  // the piles and the ground, each without contact or mass. Off in every run;
  // the scene's bodies and joints are the same either way.
  bool visual = false;
  // Task 215: the drive's body also slides across and turns about its centre
  // (joints entry_x before car_y and entry_yaw after it, servos a6 and a7:
  // the steered wheels holding the entry's path, kEntryWheelK below) so that
  // the entry is driven in the scene (entry_drive.h); false: run 146's drive,
  // along the row only, the scene as before.
  bool entry_joints = false;
  // Task 236: the masts' lateral stiffness per mast tip (N/m) and damping
  // ratio (rover_machine.h: run 235's central values) and the clamp weld's
  // time constant (s; 0.002 as since 146, 235's "stiff" 0.0002), so that a
  // controller can be run over 235's bracket (no placement_sweep flag: it is
  // at its 1,000 lines; task 236 screened with one).
  double mast_lateral_k = kMastLateralK;
  double mast_lateral_zeta = kMastLateralZeta;
  double clamp_solref = 0.002;
  // Task 254: the ground's slope (field.md "Slopes and undulation", the
  // design case: grade up to 15 % along the row, cross up to 5 %). The scene
  // stands on the ground: Z is the ground's normal, and gravity is tilted
  // (GroundGravity). grade: rise per metre toward the placed bay (-Y; > 0 the
  // placed bay uphill, the new bay pulled away from the joint); cross: rise
  // per metre toward the aisle at +X (the field rule, 169 R5: the rover
  // enters from the uphill aisle). The piles stand plumb: a pile top's
  // height counts along gravity, so its seat stands pile_top x cos(tilt)
  // over the ground, and C16's piles lean with gravity (entry_drive.cc).
  // crest_deg: the ground's change of grade at pile A, the pile behind the
  // joint (169: crests 0.30-1.42 deg, dips 3 deg; > 0 a crest, < 0 a dip):
  // the placed bay's segment falls away behind pile A by that angle, so its
  // plain end stands (its length - 0.5 m) x tan(crest_deg) lower.
  double grade = 0, cross = 0, crest_deg = 0;
  // Task 305: the placed bay's support. true: as a row holds it, its plain
  // end joined to the previous bay's neck end, which rests on its own pile
  // 0.5 m back (prev_x, prev_z; the rest of that bay a spring, see
  // PlacementXml); false: run 146's hinge at the plain end, its fixity drawn
  // (Draw::end_fixity), which clamps the bay 0.5 m off its real support.
  // joint_k: the joint's rotational stiffness (N m/rad), 0 rigid (riveted;
  // the least neck rise), 5.79e4 the clearance's (109, field.md).
  bool row_support = true;
  double joint_k = 0;
  // Task 418 (run 416's row built out from its drive, R2): what the new bay
  // goes onto, the rover's heading in its entry and the row's end. The
  // joint's convention is the bay's (BayFigures::neck_leads). on_drive: the
  // first bay beside the drive, onto its torque tube adapter (row_drive.h)
  // in place of a placed bay; drive_side +1 north, -1 south (the drive's
  // motor toward the aisle the rover enters from, or away from it). heading:
  // +1 toward the placed end (162's entry, the scene's before task 418), -1
  // away from it (the entry mirrored along the row), 0 the rule EntryHeading
  // gives. row_end: the last bay of a row, nothing beyond its own pile (else
  // the next bay's pile stands one spacing beyond pile B, a C16 obstacle).
  // tta_roll_deg: the adapter's roll pinned (deg; NaN: drawn, row_drive.h).
  bool on_drive = false;
  int drive_side = 1;
  int heading = 1;  // task 464: toward by default
  bool row_end = false;
  double tta_roll_deg = std::numeric_limits<double>::quiet_NaN();
  // The drive's support along the row (N/m; row_drive.h): its post's
  // bending, 0 rigid.
  double tta_along_k = kDrivePostAlongK;
  // Task 464 (R5): onto the drive, the rover stops from the adapter's mouth
  // as it sensed it from the aisle before its S-curve (the post's +-50 mm
  // along the row, the draw's pile_a_y), not from its nominal place, so that
  // the mouth's error no longer eats the arrival gap (kArrivalGap) or adds
  // to the travel. The look is the snapshot camera's from the aisle (ours:
  // its error, a few mm, is left out beside the stop's +-0.10 m); the
  // scene does not time the aisle, so it costs no second here. false:
  // task 418's stop from the nominal mouth (--mouth nominal).
  bool sense_mouth = true;
};

// Task 418: the rover's heading in its entry, +1 toward the placed end or -1
// away (ModelSettings::heading, or its rule when 0): toward unless the bay's
// near overhang is the longer, whose rover then stands too near its own pile
// B to come in from beyond it (run 416, R2: the 8-module bay neck first,
// gripped at hold_2/hold_6, hold_7/hold_3 counted from its neck: -0.710 m
// toward, +0.839 m away).
int EntryHeading(const ModelSettings& settings);

// Task 254: gravity (m/s^2) in the ground's frame (ModelSettings::grade,
// cross); {0, 0, -9.81} on flat ground.
Vec3 GroundGravity(const ModelSettings& settings);
// Task 254: the drive's force that holds the rover still on the grade (N,
// + toward +Y): the rover's and the bay's weight along the row (but the
// carriages', which the scene compensates), reversed. The drive holds it beyond
// its kDriveForce (a rover that climbs the design case's 15 % needs about
// 3.2 kN of it), so a0's force range is centred on it; the scorer counts the
// drive's force net of it.
double DriveGradeForce(const ModelSettings& settings);

// Task 215 (ours): the steered wheels' hold on the path across and in yaw,
// as servos 100 times stiffer than the drive's (a0) so that the tyres' side
// and yaw springs, not the steering, set the rover's modes (the across mode
// moves under 0.1 %); damped critically on the wheels' mass and inertia.
inline constexpr double kEntryWheelK = 4e8;  // N/m across; N m/rad in yaw

std::string PlacementXml(const Draw& draw, const ModelSettings& settings);

// The carriage's height over the ground at arrival: kArrivalRise over the
// seat, raised when the rover's pitch tips the far end down, so that both
// ends arrive at least kArrivalRise over their seats (run 108, ours: in run
// 104's draw 195 the far end arrived on saddle B's arm).
double ArrivalGripHeight(const Draw& draw, const ModelSettings& settings);

// The servo gains of each axis (kp, kv) and its force limit, and the masses
// each axis moves (for the controller's feedforward): axis 0 the drive (the
// whole rover and the bay), the others the cradles' axes.
struct AxisServo {
  double kp, kv, force_limit, inertia;
};
AxisServo ServoOf(int axis, const BayFigures& bay);

// Task 486: the sun shrouds J and F (shrouds.h) on the carriage, on unless
// placement_sweep's --no-shrouds turns them off for the whole process: their
// bodies in the scene, their masses in what the servos are told
// (ServoOf, AboveTyres), their C16 and P1's wait for J's skirts.
bool ShroudsOnCarriage();
void SetShroudsOnCarriage(bool on);

// The mass the masts carry along the row above their springs (the bay, the
// masts' tops and the carriage): P6's force estimate is the masts' along
// force less this mass times the carriage's acceleration.
double HeldAlongMass(const BayFigures& bay);

// The drive's force limit (N): run 140's 2.5 kN of traction (P6's floor by
// driving, 0.559 s on 1,950 kg), as run 104's Y axis had.
inline constexpr double kDriveForce = 2500;
// The drive's acceleration in every move: half of kDriveForce on the mass it
// moves (0.54 m/s^2; ours): a step of acceleration rings the rover's surge on
// its tyres, and the tyres' force overshoots it up to 2x (1.7x at zeta 0.1).
double DriveAccel(const BayFigures& bay);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_MODEL_H_
