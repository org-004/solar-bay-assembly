// The parts of a layout, as data: the structs that layout/layout.h's Layout is
// made of, from a Box to an Approach. Each mirrors one object of a layout
// file field for field, and a field's name in the file is the member's name;
// layout/layout.h's opening comment gives the form, the frame and the units, and
// layout/layout_read.cc reads each part (layout/layout_read.h).
//
// They are in a header of their own only so that layout/layout.h stays within
// the size //tools:file_size_test allows. Include layout/layout.h, not this
// header: it includes this one.
//
// Where a new field goes. A field of one of these parts is declared in its
// struct here and read in its reader in layout/layout_read.cc. A new top-level
// field of a layout is declared in Layout in layout/layout.h and read in
// ReadLayout in layout/layout.cc, beside the other optional fields of the flat
// rack (the list of allowed keys is in ReadLayout's call of Fields).

#ifndef LAYOUT_LAYOUT_PARTS_H_
#define LAYOUT_LAYOUT_PARTS_H_

#include <array>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace cell::layout {

using Vec3 = std::array<double, 3>;

// On base "rover_lane" only (layout/layout_rover.h, "The lane floor"): a thing
// that stands on the lane's floor while the cell works, not on a platform.
// It travels on the platform its "rack" names, moved there by
// transit_shift_m (a translation of every box, base, beam and pick point);
// the transport rows check it there. basis says why it stands there in
// transit.
struct LaneFloor {
  Vec3 transit_shift_m{};
  std::string basis;
};

// One box of a simple shape: full sizes and the centre, in its owner's frame.
struct Box {
  std::string name;
  Vec3 size{};
  Vec3 pos{};
};

// The two racks while the cell works (base "two_flat_racks"): each the base
// alone, and how they are set down. Rack "a" is the reference; the checker
// moves rack "b" and what stands on it.
struct TwoFlatRacksState {
  std::string end_frames;      // "taken_off" or "dropped", both racks.
  double gap_m = 0.025;        // Nominal gap between the long sides.
  double gap_lo_m = 0.0;       // The tolerance of the gap as set down:
  double gap_hi_m = 0.050;     //   from gap_lo_m to gap_hi_m.
  double misalign_m = 0.025;   // Rack "b" along Y, either way, at the nominal gap.
  std::string note;            // What the layout asks of the bases, in words.
  // Not in the file: how far rack "b" and what stands on it are moved from
  // their places at the nominal gap (MovedRackB sets it; zero as read).
  Vec3 b_shift{};
};

// The margins the checks and the planner keep for this layout. Never below
// 0.010 m and 5 degrees.
//
// Clearance by constraint C16 (the owner, 2026-12-03). `clearance_m` holds
// between every two objects, but for the pairs of a working zone, which are
// held to `work_clearance_m` instead (optional; 0 when absent, and then
// there is no zone and every pair is held to clearance_m exactly as before).
// When present it lies in [0.010, clearance_m].
//
// The working zone of a work point (LayoutScene::AtWorkPoint fills
// DesignPairs::zone; layout/layout_scene.h) is drawn so:
//   - when: the arm on that point's approach leg, at the work, and on its
//     retreat leg, from the work pose up to but not including the leg's far
//     pose (the approach or retreat pose). The far pose is where the
//     free-air move begins or ends, and that move is planned and verified at
//     clearance_m with no pair by design, so the far pose is held to
//     clearance_m too; the zone ends exactly where the arm's position stops
//     being a short, straight, slow move at the workpiece (approach and
//     retreat legs run at most 0.5 m/s along a fixed line, 0.10 to 0.40 m
//     long). Every work point's workpiece is still then: the tube is clamped
//     in the rover's holder, which is stopped and holding (a stage transfer
//     and the ways start only with every arm at its wait pose), and the
//     pallets and stocks do not move. Waits at the work pose between the
//     locate, pin and swage of one hole are the work's.
//   - what moves in it: the arm's tool (every box) and the part it holds.
//     Never its links or carriage, and never another arm or what another
//     arm holds: arm to arm is always clearance_m.
//   - what it is against, the workpiece and the parts directly beside it:
//       rail_take: the rails' stock;   pins_take: its magazine's stock;
//       rail_set k: the tube and rails k-1, k+1;
//       strap_bolt k: the tube and rails k-1, k, k+1;
//       module_take j: the pack, every pallet module and the pallets'
//       decks (the module is drawn out of a pack at one frame's pitch,
//       30 mm: the module after the next is 30 mm from the one in hand);
//       module_set m: the tube, rails m, m+1 and modules m-1, m+1;
//       locate, pin, swage at module m: the tube, rails m, m+1 and
//       modules m-1, m, m+1.
//     "Directly beside" is the next part of the same row on either side: a
//     tool working at one place of a row of parts at a 10 mm module gap and a
//     1.1 m rail pitch cannot but pass its neighbours at less than 50 mm (the
//     pin nose passes the next module's frame at 26 to 29 mm, runs 097 and
//     101), and nothing further off is that near by the bay's design. The
//     rover and its holder, the platforms, the beams, the items and every
//     arm are outside every zone.
struct Margins {
  double clearance_m = 0.010;
  double work_clearance_m = 0.0;  // 0: absent, no working zone.
  double joint_margin_deg = 5.0;
  std::string reason;
  std::string basis;
};

// What a pair in a working zone is relieved of: clearance_m -
// work_clearance_m, or 0 without the field.
inline double ZoneRelief(const Margins& m) {
  return m.work_clearance_m > 0.0 ? m.clearance_m - m.work_clearance_m : 0.0;
}

struct TubePlace {
  double axis_x = 0.0;
  double axis_z = 0.0;
  double plain_end_y = 0.0;
  // The tube, the bay and the holder turned by yaw_rad about +Z through
  // (axis_x, plain_end_y + yaw_centre_y): the rover's heading error (runs
  // 166, 173). Never read from a file; set by MovedRover for the checker's
  // heading variants (layout/layout_rover_rows.h).
  double yaw_rad = 0.0;
  double yaw_centre_y = 0.0;
};

// One place where the holder grips the tube: which of the model's stretches
// bay_hold_<hold> and how long a piece of it, centred on the stretch.
struct Grip {
  int hold = 0;
  double length = 0.0;
};

struct Holder {
  std::string does;
  std::vector<Grip> grips;
  int angle_pin_hold = 0;      // The end stretch whose rivet holes fix the angle.
  double resists_nm = 0.0;     // Moment about the tube's axis it is built for.
  double holds_within_deg = 0.0;  // How close to straight up it keeps the holes.
  double clamp_s = 0.0;        // Time to close on a tube.
  double release_s = 0.0;      // Time to let a finished bay go.
  double mass_kg = 0.0;
  std::vector<Box> boxes;      // Its shape, in the layout's frame.
  bool travels_inside = true;
  std::string rack;            // "a" or "b" on two_flat_racks, else "".
  std::string basis;           // "ours" or "published".
  std::string source;
};

// One stage of the work on a tube that is worked in sections (Staging).
struct Stage {
  std::string name;            // Unique in the layout: "1", "infeed end".
  double tube_offset_m = 0.0;  // The tube's place: "tube" moved by this along +Y.
  std::string rails;           // The rails set at this stage: "0-3".
  std::string modules;         // The modules set at this stage: "0-2", or "".
  // Opt-in (run 131): the modules whose holes (locate, pin, swage) are
  // worked at this stage, with the tube at this stage's place: "2-4". Absent
  // (""): the stage's own modules. A module's holes are worked at its own
  // stage or a later one, at exactly one; a hole of an earlier stage's
  // module is one the pin arms reach after the tube has moved on (pin arms
  // that follow the tube). Read by the checker, not by the planner.
  std::string holes;
  std::vector<Grip> grips;     // The holder's grips at this stage.
  int angle_pin_hold = 0;      // The stretch whose rivet holes fix the angle.
  // What puts its pin in those holes at this stage: "holder", or
  // "item:<name>", an item of the layout (an infeed or outfeed unit, which
  // need not travel); the stretch must lie at that thing's boxes.
  std::string angle_pin_by = "holder";
  std::string held_by;         // What else holds the tube, in words.
  std::string note;
};

struct Staging {
  std::string why;             // Why these sections and stages.
  double transfer_s = 0.0;     // Moving the tube from one stage to the next.
  std::vector<Stage> stages;   // In order; at least one.
  std::string basis;
};

struct Tool {
  std::string name;
  std::string does;
  double mass_kg = 0.0;
  double length = 0.0;         // Flange to working point.
  std::vector<Box> boxes;      // In the tool's frame.
  // Where it waits when it is not on the flange: in the frame of the arm's
  // base (so it rides with a carriage), the centre of a box of wait_size.
  Vec3 waits_at{};
  Vec3 wait_size{};
  // Optional "pair" (run 331, layout/layout_pair.h): a two-module gripper,
  // its frames pair_pitch_m apart along the tool's y about the working
  // point; frame 2 spreads by pair_open_m for its take. 0: one module.
  double pair_pitch_m = 0.0;
  double pair_open_m = 0.0;
  std::string pair_note;
  // Optional "cups" (task 484): a suction gripper's own cups, a grid of
  // along x across cups at the given pitches about the working point, each
  // holding force_n at its vacuum. The fault count's grip (physics/fault_wind.cc)
  // reads them in place of captures.csv's cup rows. along 0: none given.
  int cups_along = 0;
  int cups_across = 0;
  double cup_pitch_along_m = 0.0;
  double cup_pitch_across_m = 0.0;
  double cup_force_n = 0.0;
  double cup_mass_kg = 0.0;
  std::string cup_part, cup_basis, cup_source;
  std::string basis, source;
};

// A straight track under an arm's base. The base stands at
// base_pos + s * direction for s from lo to hi.
struct Track {
  Vec3 direction{0.0, 1.0, 0.0};
  double lo = 0.0;
  double hi = 0.0;
  double speed = 0.0;          // m/s
  double accel = 0.0;          // m/s^2
  double mass_kg = 0.0;        // Beam and carriage together.
  // Optional (task 255): the carriage's own mass, kg, of mass_kg (the rest is
  // the beam's); absent (< 0), half of mass_kg, as before.
  double carriage_kg = -1.0;
  // Optional (task 255): the drive's force limit, N: the physics servo's
  // force range and the track row of the torque and TOPP limits. Absent
  // (0), kTrackForce (layout/layout_model.h), 6,000 N.
  double force_n = 0.0;
  // Optional (task 264): the mechanical stops' distance beyond each end of
  // the stroke [lo, hi], m, in [0, 0.1]. Only a physics model (a state with a
  // physics_arm, layout/layout_model.h) widens the slide's range by it; the
  // checker and the planner keep the stroke. Absent (0), the stops are at the
  // stroke's ends, as before: an arm that waits at an end of its stroke then
  // presses its servo against the stop (task 264: a TMF-1 at 8 m/s^2 met
  // its 4,350 N there).
  double overtravel_m = 0.0;
  Box beam;                    // Fixed, in the layout's frame.
  Box carriage;                // Moves with the base, in the base's frame.
  // Optional: the arm whose beam this carriage also rides ("" when it rides
  // its own only). The arms of one shared beam may stand on one line: each
  // carriage counts as near by design to every beam of the group, as to its
  // own; carriage to carriage and links to beams stay counted. The named arm
  // has a track of the same direction and shares no beam itself.
  std::string shares_beam_with;
  std::string basis;
  std::string source;
};

struct ArmUse {
  std::string name;            // Unique in the layout; prefixes its names in the model.
  std::string model;           // A key of arm/arm_catalog.h.
  std::string does;
  Vec3 base_pos{};             // The arm's base frame at s = 0.
  Vec3 base_rpy_deg{};         // Roll, pitch, yaw of the base frame.
  std::optional<Track> track;
  std::vector<Tool> tools;
  std::string first_tool;      // On the flange when a bay starts.
  // Where the carriage stands for a kind of work: one value for every point
  // of the kind, or one for each point. A kind that is not listed leaves the
  // checker to search the track near the point.
  std::map<std::string, std::vector<double>> stops;
  std::array<double, 6> wait_joints_deg{};  // Where it waits while others work.
  double wait_track = 0.0;
  std::array<double, 6> stow_joints_deg{};  // For transport.
  double stow_track = 0.0;
  std::string stow_tool;       // On the flange for transport; may be empty.
  double tool_change_s = 0.0;
  std::string rack;            // "a" or "b" on two_flat_racks, else "".
  // "one_posture_per_module" (optional, false when absent): the checker
  // gives all of this arm's holes of a module (locate, pin, swage) poses of
  // one pose family, chosen together (layout/layout_check.h, "One posture per
  // module"). Only layouts with approach rules use it.
  bool one_posture_per_module = false;
  // "wrist_turn_deg" (optional, 0 when absent: no bound; only with
  // one_posture_per_module): the largest turn of joint 6 the checker allows
  // between two consecutive holes of a module when it chooses their poses
  // together; poses whose turn is larger are not chosen (a tool symmetric
  // about the flange's axis leaves joint 6 free, and the choice by the
  // move's time alone let it swing 136 to 192 degrees within a module).
  double wrist_turn_deg = 0.0;
  // "speed_scale" (optional, 1 when absent; in (0, 1]): the arm's moves are
  // timed at this fraction of its datasheet joint speeds and its track's
  // speed, accelerations at its square and jerks at its cube (the same
  // paths played slower, arm/path_timing.h), so that a move asks less torque
  // of the motors (the inertial part goes with the square): the arm the
  // planner would otherwise drive over its motors' limits.
  double speed_scale = 1.0;
  // "move_torque_limit" (optional, 0 when absent: none; in [0.5, 1]; not
  // with speed_scale; run 187; the planner faults on an arm the torque model
  // does not know, layout/layout_torque.h: a KUKA on a track): each of the arm's moves
  // is timed at its own speed scale (Segment::speed_scale, layout/
  // layout_plan_data.h), the largest multiple of 0.01 up to 1 at which the
  // inverse dynamics of the timed move, the held part rigid (layout/
  // layout_torque.h), ask at most this fraction of every motor's limit (six
  // joints and the track). Unlike speed_scale, which the worst move sets for
  // all of them, a move that asks little keeps its full speed. Its approach
  // and retreat legs are timed the same way (their law with the arm's limits
  // at the scale, layout/layout_torque.h, MoveTorqueTimer::Leg).
  double move_torque_limit = 0.0;
  // "move_time_optimal" (optional, 0 when absent: none; in [0.5, 1]; only
  // with move_torque_limit, which still times the legs; task 240): each of
  // the arm's moves is timed time-optimally along its own path (TOPP-RA,
  // layout/layout_topp.h), with every motor within this fraction of its limit
  // by the same inverse dynamics and every axis within its datasheet speed,
  // no acceleration or jerk cap: the profile (Segment::path_speed) instead of
  // one scale of a fixed profile. A move it cannot time so is timed as
  // move_torque_limit times it.
  double move_time_optimal = 0.0;
  // "move_servo_inertia" (optional, false when absent; only with
  // move_torque_limit; task 264): the inverse dynamics that time the arm's
  // moves and legs and that its torque gate reads (layout/layout_torque.h,
  // ArmDynamics) count, on each of its seven axes, what the physics run's
  // servo asks besides: h (kv + damping) qdd, the velocity gain and damping
  // that MuJoCo's implicitfast integrator takes implicitly at the run's
  // timestep h (kServoTimestep). Without it a plan whose axes accelerate hard
  // reads that much below physics (a TMF-1 track at 8 m/s^2 +0.23 of its
  // 4,350 N; a KR 20's joint 1 at 22.6 rad/s^2 +0.20 of its 1,618 N m).
  bool move_servo_inertia = false;
  // "leg_time_optimal" (optional, 0 when absent: none; in [0.5, 1]; only with
  // move_torque_limit; task 268): each approach and retreat leg of the arm is
  // also timed time-optimally along its own path (layout/layout_topp.h,
  // LegToppTime), every motor within this fraction of its limit, every axis
  // within its datasheet speed, the working point within the leg's caps
  // (approach_legs, retreat_legs), and played so (Segment::path_speed on the
  // leg) wherever that is quicker than its law at move_torque_limit's scale.
  // The torque gate holds such legs to their own measured limits
  // (layout/scorecard_torque.h, LegToppLimitOf).
  double leg_time_optimal = 0.0;
  // "off_axis_torque_limit" (optional, 0 when absent: none; in [0.5, 1]; only
  // with move_torque_limit; task 385): for an arm with a two-module gripper,
  // the fraction that times its moves and legs while it holds one module off
  // the flange's axis (held "module", frame 1's alone, or "module pair open"),
  // in place of move_torque_limit, move_time_optimal and leg_time_optimal when
  // lower. The torque gate holds those segments to the pair's off-axis limit
  // and the rest to the model's (layout/torque_limits.h).
  double off_axis_torque_limit = 0.0;
  std::optional<LaneFloor> lane_floor;  // On base "rover_lane" only.
};

// The pallet's own frame: its origin at pos, x along the modules' long side,
// y along the stack, z up, turned by yaw_deg about z from the layout's frame.
// "on_long_edge": the modules stand on their long edge on the deck, side by
// side along y, the full stack centred on pos; module j (0 is taken first) has
// its centre at y = (j - (modules - 1) / 2) * pitch and at the deck's height
// plus half a module's width, and its glass faces -y. It is taken by its
// glass: the working point is the centre of the glass face, the tool's z
// along +y, the tool's x along the pallet's x or its opposite. "flat": the
// modules lie glass up in one stack on the deck, module j at the height of
// the deck plus (modules - 1 - j) * pitch, taken from above: the working
// point is the centre of the top module's glass, the tool's z down.
// A pallet's dock (task 490, layout/pallet_dock.h): the top leaned back on
// a hinge, a plate behind the stack; stowed on platform `rack`.
struct PalletDock {
  double lean_deg = 0.0, plate_m = 0.0, mass_kg = 0.0;
  std::string rack, how, basis, source;
  std::vector<Box> stowed;  // In the layout's frame.
};

struct Pallet {
  Vec3 pos{};                  // Centre of its footprint, on the ground.
  double yaw_deg = 0.0;        // 0: the modules' long side along X.
  int modules = 0;
  std::string stands;          // "on_long_edge" or "flat".
  std::string how;             // How the modules stand on it, in words.
  double base_height = 0.0;    // Top of the pallet's deck above pos.
  double pitch = 0.0;          // From one module to the next in the stack.
  // "points" (optional; run 284): the module_take points of its modules,
  // top of the stack first, so that two arms' pallets interleave in the order
  // the bay takes them. Without it the pallets' points follow in order.
  std::vector<int> points;
  bool outside = true;
  // Optional "frame" (run 331): the frame of a pair gripper that takes its
  // modules, 1 or 2 (layout/layout_pair.h).
  int frame = 1;
  std::string basis;
  std::string source;
  std::optional<PalletDock> dock;  // Optional "dock" (task 490).
};

// A stock of parts. The pick point is where the tool's working point is when
// a part is taken, with the tool's z along pick_axis.
struct Stock {
  std::string name;            // "rails", "pins".
  std::string part;
  std::string how;             // How the parts arrive and are presented.
  Vec3 pick_pos{};
  Vec3 pick_axis{0.0, 0.0, -1.0};
  int holds = 0;
  double mass_kg = 0.0;
  std::vector<Box> boxes;      // In the layout's frame.
  bool outside = true;
  std::string rack;            // On two_flat_racks, for a stock not outside.
  std::string basis;
  std::string source;
  std::optional<LaneFloor> lane_floor;  // On base "rover_lane" only.
  // Optional "pick_offsets" (run 303): lanes; part k is picked at pick_pos
  // plus pick_offsets[k % size] (PickOf), so two arms may take at once.
  std::vector<Vec3> pick_offsets;
  // Optional "pick_x": the part's long axis as it lies in the stock, level
  // with the pick. The tool's x is along it at the take, either sign, as it
  // is along the part where it is set: the jaws close on the part as it
  // lies. Without it the take is at any spin, and a plan may show the part
  // turned in the gripper between its take and its set.
  std::optional<Vec3> pick_x;
};

// Where part k of stock s is picked: pick_pos, plus its lane's offset.
inline Vec3 PickOf(const Stock& s, int k) {
  Vec3 p = s.pick_pos;
  if (s.pick_offsets.empty()) return p;
  const Vec3& o = s.pick_offsets[static_cast<size_t>(k) % s.pick_offsets.size()];
  for (int i = 0; i < 3; ++i) p[i] += o[i];
  return p;
}

// Where the strap bolts come from, if not from a stock: with their rails.
// A way in or out: the thing moves through the offsets in order, each
// measured from its place in the holder. The space it sweeps must be empty.
struct Way {
  std::string what;            // In words: carried by what, through which opening.
  std::vector<Vec3> path;
  double time_s = 0.0;
  std::string basis;
};

// Who does a kind of work, with which tool, and how long it takes at the
// point, not counting the move there. One entry for each arm that does some
// of the kind's points.
struct Work {
  std::string kind;
  std::string arm;
  std::string tool;
  std::string points;          // "all", or numbers and ranges: "0-11,14".
  double process_s = 0.0;
  std::string note;
  std::string basis;
};

// Anything else: a transfer cart, a tool rack, a feeder.
struct Item {
  std::string name;
  std::string does;
  bool travels_inside = false;
  double mass_kg = 0.0;
  std::vector<Box> boxes;      // In the layout's frame.
  std::string rack;            // On two_flat_racks, for an item that travels.
  std::string basis;
  std::string source;
  std::optional<LaneFloor> lane_floor;  // On base "rover_lane" only.
};

// A shade canopy over the stations (task 430; optional "canopy", read by
// layout/layout_canopy.h): parts, each on one platform with its mass and two
// shapes. Deployed, the boxes stand where the cell works and are obstacles to
// every arm, its tools and its held part at margins.clearance_m (C16's 50 mm),
// in the checker, the planner, the verifier and physics: a roof box is the
// arms' ceiling, a mast a post. Stowed, the boxes are what travels on the
// part's platform: the transport rows' envelope, stowed top and mass count
// them.
struct CanopyPart {
  std::string name;  // Unique in the canopy.
  std::string rack;  // "a" or "b".
  double mass_kg = 0.0;
  std::vector<Box> deployed;  // In the layout's frame.
  std::vector<Box> stowed;    // In the layout's frame.
  std::string basis;
  std::string source;
};

struct Canopy {
  std::string design;  // In words: which design, resized how.
  std::string basis;
  // The arms' ceiling over the whole cell, m above the ground (task 423: a
  // monitored Cartesian workspace limit, KUKA SafeOperation class): deployed,
  // a thin box from this height up over x and y +-kCanopyCeilingHalfM, an
  // obstacle to every arm at clearance_m like the roof, so that no arm rises
  // past the roof's level beyond its edges either. Not stowed: it is no part.
  double ceiling_m = 0.0;
  std::vector<CanopyPart> parts;
};
inline constexpr double kCanopyCeilingHalfM = 10.0;

// A port: where a separate unit stands against the cell.
struct Port {
  std::string name;            // Unique in the layout.
  // What crosses it, one of: "tubes" (bare tubes in), "bays" (finished bays
  // out), "modules", "rails", "pin_magazines".
  std::string crosses;
  std::string unit;            // The unit that stands there, in words.
  // The port's frame, fixed to the base: its origin on the outline of the
  // base's footprint at the deck's height, its x axis turned by frame_yaw_deg
  // about z from the layout's x and pointing out of the base into the zone.
  Vec3 frame_pos{};
  double frame_yaw_deg = 0.0;
  // The space the unit may occupy, in the layout's frame: outside the base's
  // footprint. `name` of the box is not used.
  Box zone;
  // What stands in the zone and where parts are handed over, each one of
  //   "pallet:<index>"   a pallet place and the modules on it,
  //   "stock:<name>"     a stock; parts are handed over at its pick point,
  //   "item:<name>"      an item that does not travel (a cart),
  //   "way:tube_in"      the tube at the first offset of tube_in,
  //   "way:bay_out"      the bay at the last offset of bay_out.
  std::vector<std::string> hands_over;
  // The name of another port whose zone this one shares because one unit
  // serves both (tubes in and bays out on one cart), or "".
  std::string shares_zone_with;
  std::string presents;        // In which pose a part is presented, in words.
  double per_bay = 0.0;        // How many parts cross it for one bay.
  std::string basis;
};

// A line of fixed stations (optional block "line"; run 284;
// layout/layout_line.h says what it changes).
struct Line {
  double pitch_m = 0.0;         // The bay's pitch, 1.144 m.
  int pitches_a_stop = 0;       // The tube is indexed by this many pitches a stop.
  double index_settle_s = 0.0;  // Settling and sensing after each index's drive.
  int rivets_a_module = 0;      // Blind rivets a module, set from below.
  int rivet_heads = 0;          // Heads that set one rivet each at once, a module place.
  double rivet_set_s = 0.0;     // One set of all heads, start to start.
  double heads_clear_s = 0.0;   // The heads dropping out of the rails' hats.
  double hold_down_s = 0.0;     // A rail's hold-down engaging (and again lifting).
  bool back_to_back = false;    // The next tube comes up during the last stop.
  double head_span_m = 0.0;     // Heads across the tube: the module's span (X).
  double heads_park_x_m = 0.0;  // Where the heads wait across the tube while it indexes.
  Vec3 head_size{};             // One head's box (x across, y along, z up).
  double heads_drop_m = 0.0;    // How far the heads drop below their set pose.
  double hold_down_lift_m = 0.0;  // The hold-down's pad above a rail's top, lifted.
  // Optional "rail" (run 290): the rail's shape where it is not today's
  // (bay/bay_hardware.h); 0 is today's. RailMassOf, layout/layout_line.h.
  double rail_length_m = 0.0;   // Across the tube.
  double rail_sheet_m = 0.0;    // The hat's sheet.
  double rail_mass_kg = 0.0;    // With its strap, pins and bolt.
  double rail_strap_mass_kg = 0.0;  // Of which the strap, pins and bolt.
  double rail_yaw_inertia = 0.0;  // kg m2 about its CoG, the design's (stated).
  double rail_span_m = 0.0;     // Its rivet holes across the tube (stated).
  double rail_strap_width_m = 0.0, rail_strap_thickness_m = 0.0;  // The band drawn (task 510); 0: the M8's.
  // Optional "takes_early" (run 290): each arm's first take of a stage may
  // start with the transfer to it and hold its part through it.
  bool takes_early = false;
  // Optional "rails_held" (run 303): no hold-downs; each rail's setting arm
  // keeps gripping it at its work pose until its strap bolt's work ends.
  bool rails_held = false;
  // Optional "held_after_swing" (run 303): rail arms whose held rail stands in
  // a module arm's swing; each of their rail sets waits for the start of its
  // stop's first module set (HeldRailSetAfter, layout/layout_ways.h).
  std::vector<std::string> held_after_swing;
  // Optional "rivet_arms" (run 304): no rivet units; arms below set the
  // rivets as work of kind "rivet" (four a module, the holes at the rail's
  // span), and each module's setting arm holds it at its work pose until its
  // rivets' work ends. The heads' fields are then absent and unused.
  bool rivet_arms = false;
  // Optional "rivets_held" (run 319, with rivet_arms): the holes (0-3) whose
  // rivets the module's setting arm holds it for (tack); the module's other
  // rivets are set after it lets go (finish), the module then located by its
  // tack rivets. Each arm sets a module's held rivets before its others.
  // Either one list of holes for every module or one list a module place
  // (module m at place m % pitches_a_stop); stored by place (one entry: all).
  // Absent: all four (line J).
  std::vector<std::vector<int>> rivets_held;
  // Optional "rivet_move_early" (task 368, with rivet_arms): a rivet step's
  // move to its approach pose may run while its module's set is under way, so
  // that its approach starts when the set's work ends (the scheduler's Need
  // lead; R21 then counts the step from its approach, layout_replay.cc).
  bool rivet_move_early = false;
  // Optional "fasten_at_seat" (the owner, 2026-12-08; layout/layout_seat.h): a
  // part's fastener (its strap bolt's arm, its rivets' arms) is at its work
  // pose before the part is set down, and its work starts when the part is
  // seated, the start of its set's work, not the end.
  bool fasten_at_seat = false;
  // Optional "wait_at_approach" (the owner, 2026-12-09; layout/layout_hover.h):
  // an arm that carries a rail or a module to its set may wait at the set's
  // approach pose for its way down to clear, not only before the carry.
  bool wait_at_approach = false;
  std::string note;
  std::string basis;
};

// The approach and the retreat of one kind of work, by rule.
struct Approach {
  std::string kind;
  std::string approach_frame;  // "tool", "world" or "pallet" (layout/layout_line.h).
  Vec3 approach_dir{};         // From the work pose to the approach pose; unit length.
  double approach_m = 0.0;
  std::string retreat_frame;   // "tool", "world" or "pallet".
  Vec3 retreat_dir{};          // From the work pose to the retreat pose; unit length.
  double retreat_m = 0.0;
  std::string note;            // Why this direction and distance.
  std::string basis;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PARTS_H_
