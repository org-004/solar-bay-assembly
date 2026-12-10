// A layout of the cell, as data.
//
// A layout says where everything of the cell that builds bays stands: the
// container in its working state, the tube and what holds it, every arm with
// its tools, the pallet of modules, the stocks of rails and pins, the ways a
// bare tube comes in and a finished bay leaves, and which things travel
// inside the container. One JSON file under rover_cell/layouts/ is one layout, and
// nothing about a layout is written anywhere else: the model that is looked
// at (layout/layout_model.h) and the checks (layout/layout_check.h) are both made
// from the file. docs/layout.md explains the layouts and compares them.
//
// The structs mirror the file field for field; a field's name in the file is
// the member's name. The parts (Box to Approach) are in layout/layout_parts.h,
// the rest below. LoadLayout reads a file and refuses one with a missing or
// unknown field, a wrong type, an arm model that is not in
// arm/arm_catalog.h, or a name that is used twice, and says which.
//
// Where a new field goes: a top-level field is declared in Layout below and
// read in ReadLayout in layout/layout.cc; a field of a part is declared in its
// struct in layout/layout_parts.h and read in layout/layout_read.cc. The field
// readers both use (Fields, Number, ...) are in layout/layout_read.h.
//
// Which layout is chosen is not in a layout file. A registered version's
// layout file may not change (rover_cell/versions.json keeps its sha256), so a
// flag there could never move to a later layout. The chosen layout is the
// layout of the newest version in rover_cell/versions.json whose status is
// "chosen" (layout/scorecard.md); ChosenLayout reads it there, and
// tools/evolution/add.sh, which registers a version, is what changes it. A
// layout file that still has a "chosen" field is refused as having an
// unknown field.
//
// The frame. One frame for everything, the first cell's (run 011): the
// origin is on the ground under the middle of the cell, +Y runs along the
// cell, +Z is up, +X is across. Metres, kilograms, seconds; angles in
// degrees in the file because people write it.
//
// The bay in a layout. The tube's axis is parallel to Y. "tube" gives the
// place of the bay's frame of bay/bay_hardware.h (origin on the axis at the
// plain end, +Y along the tube, +Z up through the locating holes): its
// origin is at (axis_x, plain_end_y, axis_z) and its axes are the layout's.
//
// A tool's frame has its origin at the centre of the arm's flange and its z
// axis pointing out of the flange. The tool's working point is at
// (0, 0, length); at a work point the tool's z axis lies along the direction
// the document gives for that work, and where the part has a long side (a
// module, a rail) the tool's x axis lies along it. A box is given by its
// full sizes along x, y, z and the place of its centre.
//
// The kinds of work, and what each needs reached (bay/sources.md gives
// the points and directions; bay/bay_hardware.h holds them):
//   rail_take    a rail taken from the stock "rails", once for each rail;
//   rail_set     a rail set down on the tube from above, 10 points;
//   strap_bolt   a strap's bolt driven along -X under the tube, 10 points;
//   module_take  a module taken off the pallet, 36 points, the stack one
//                module smaller each time (see Pallet for the direction);
//   module_set   a module set down on its two rails from above, 9 points;
//   locate       the nose of "Locating a module before pinning" brought up
//                under a hole, 36 points;
//   pin          a pin put in, at the same 36 points;
//   swage        its collar swaged from below, at the same 36 points;
//   pins_take    a magazine of pins taken from a stock of pins, once a bay
//                for each arm that pins: point i is taken from the i-th
//                stock whose name is "pins" or starts with "pins_".
//
// The base. "base" is "rover_lane", the rover cell's (layout/layout_rover.h);
// the reader refuses any other. The model and every check are made with it.
//
// Two racks. Base "rover_lane" stands on two 20 ft flat racks of
// bay/flat_rack.h (ISO 668's 6.058 x 2.438 m each) set down side by side,
// long sides adjacent, structurally separate but one cell, the lane between
// them; its reader reads the rest of the file as a layout on two racks
// ("two_flat_racks", the lane as the gap, a form no file has). The frame: the origin on the ground under the middle
// of the pair as set down at the nominal gap, +Y along the racks, +X across;
// rack "a" stands on -X, its long side at x = -gap_m / 2, rack "b" on +X, its
// long side at x = +gap_m / 2, both centred on y = 0. Every arm, the holder,
// and every stock and item that travels names the rack it stands on, "a" or
// "b" (the field "rack", required on this base and refused on the others):
// a thing stands on one rack only, and travels on it. Arms may reach across
// the gap. The checker checks each rack on its own (its stow envelope, what
// it carries) and the cell as one with rack "b" and everything on it moved to
// the ends of the stated tolerance of where the racks are set down: the gap
// from gap_lo_m to gap_hi_m, and rack "b" shifted along Y by up to
// misalign_m either way. Ports lie on the outline of the pair's outer
// rectangle.
//
// Stages. A torque tube longer than the base is worked in sections: the
// infeed and the outfeed units move it through the cell, and the work is
// done in stages. "staging" (optional, on either flat-rack base) lists them
// in order; without it there is one stage, the whole bay with the tube at
// "tube", as before. At stage s the tube lies at "tube" moved by
// tube_offset_m along +Y (its plain end at plain_end_y + tube_offset_m); the
// stage's rails are set and bolted and its modules taken, set, located,
// pinned and swaged there, while the holder grips the stage's grips (the
// stretches bay_hold_<hold> of the tube, which move with it) and the infeed
// or the outfeed holds the rest of the tube ("held_by", in words). Every
// rail and every module is in exactly one stage. A strap bolt goes with its
// rail, a hole with its module, a take with the part it takes, an arm's pin
// magazine with its first hole. A module's two rails (m and m + 1) are set
// at its stage or an earlier one. Between two stages the units move the tube
// and what is built on it by the difference of their offsets
// (staging.transfer_s each time).
//
// Work divided among arms. "work" may hold several entries of one kind, each
// naming an arm, a tool and the points of the kind that arm does: "points" is
// "all" or a list of numbers and ranges such as "0-11,14,20-23", both ends
// included. PointCount gives how many points a kind has in a layout. Each
// point of each kind must be given to exactly one entry: LoadLayout refuses a
// layout with a point given to no arm or to two, and says which. Several arms
// may be of the same model.
//
// Pallets. "pallets" is a list of pallet places. The points of module_take
// run through the pallets in order: point j of pallet p has the number
// (modules of the pallets before p) + j. The bay that is checked takes its
// module m as point m, so from the first pallet; the points of the other
// pallets are checked for reach, clearance and approach and are in no step
// of the bay.
//
// Ports (flat rack). A port is where a separate unit, one that can be
// exchanged, stands against the cell: what feeds it parts or takes bays
// away. docs/flat-rack-cell.md, "The ports", gives them as an interface.
//
// Approaches (flat rack). For each kind of work, from where the tool comes
// to a work point and to where it leaves it, by rule: a direction and a
// distance. The approach pose is the work pose with the tool's working point
// moved by approach_m along approach_dir and the tool's orientation kept; the
// tool then moves straight to the work pose. The retreat pose is the work
// pose moved by retreat_m along retreat_dir; the tool moves straight to it
// after the work. A direction is given in the tool's frame as it is at the
// work pose ("tool": [0, 0, -1] is straight back along the tool's axis) or in
// the layout's frame ("world": [0, 0, 1] is straight up), or for a module
// take in its pallet's frame ("pallet", layout/layout_line.h).

#ifndef LAYOUT_LAYOUT_H_
#define LAYOUT_LAYOUT_H_

#include <array>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "bay/bay_hardware.h"
#include "layout/layout_parts.h"
#include "layout/layout_rover_parts.h"

namespace cell::layout {

// The order of the bay's work, where it differs from the plain one (an
// optional field "order" of a layout on the flat rack; without it every
// member has its default, which is the order of run 011). The planner's
// rules for each member are in the opening comment of layout/layout_plan.h.
struct WorkOrder {
  // The bay's modules in the order they are set: the k-th module taken (the
  // nearest left on the pallet, module_take point k) is set as bay module
  // modules[k]. A permutation of 0..8; empty: 0, 1, ..., 8.
  std::vector<int> modules;
  // When the first module may be taken: "after_all_bolts" (once every strap
  // bolt is driven) or "after_their_rails" (each module once the strap bolts
  // of its own two rails are driven); or "take_ahead" (run 192): a module's
  // take waits for no bolt, and its set for the strap bolts of its own two
  // rails, the arm holding the module where the take's retreat left it.
  // The rule in one place: layout/layout_plan_stages.h, RailsBoltedBefore.
  std::string modules_start = "after_all_bolts";
  // What of a module's two rails the step that modules_start gates waits
  // for (task 262): "rail_bolts" (absent: their strap bolts, as above) or
  // "rail_sets" (only their sets: the module goes onto rails not yet
  // strapped, which tasks 260 and 261 found holds in physics, bay/sources.md,
  // "Holding the tube"; the bolts still come before the stage's transfer and
  // the release). The rule in one place: RailStepBefore.
  std::string module_set_after = "rail_bolts";
  // When an arm with holes changes to its pin tool and takes its magazine:
  // "just_in_time" (for its first hole, once that hole's module is set) or
  // "early" (as soon as its work before is done; it then waits for the
  // module where the magazine take's retreat left it).
  std::string pin_tools = "just_in_time";
  std::string note;
  std::string basis;
};

// "retreat_legs" (optional, flat rack bases only): the figures of a leg that
// leaves contact into free air (a retreat), in place of the plan's leg_speed
// and leg_accel, which approaches keep (layout/layout_plan.h, PlanFigures).
// At most kMaxRetreatSpeed and kMaxRetreatAccel; without it a retreat runs at
// the approach's figures. Every leg is also held to its arm's joint speeds and
// accelerations (LegDuration), so a figure above what the joints give binds
// nothing. Sources (run 193, docs/legs/README.md): a retreat needs nothing
// sensed ahead of it and moves away from the work, so the arm binds it: the
// joints (KUKA datasheet speeds, reached in to_full_speed_s 0.3 s: a KR 210
// leg reaches 3.5-6.2 m/s^2 at its speed_scale, a KR 10 7.7, a KR 20 5.3-10.5
// at the cell's poses) and the held part's torque (physics/). 10 m/s^2 lies
// above every KR 210 and KR 10 leg; 2 m/s is the KR C4's default ceiling for
// a straight (CP) motion, DEF_VEL_CP; stopping in one 12 ms RSI cycle from it
// takes 24 mm of the 50 mm C16 keeps outside a working zone.
inline constexpr double kMaxRetreatSpeed = 2.0;   // m/s of the working point.
inline constexpr double kMaxRetreatAccel = 10.0;  // m/s^2 of the working point.
// "approach_legs" (optional, flat rack bases only; run 118): the same
// figures for a leg that comes from free air to its work point (an
// approach), in place of the plan's leg_speed and leg_accel, within
// kMaxApproachSpeed and kMaxApproachAccel. The leg's profile
// (layout/layout_plan_data.h, LegDuration) ends at rest; its speed d before
// the end is at most sqrt(2 a d). Sources (run 193, docs/legs/README.md): the
// camera looks at rest before the leg (look-then-move: a 90 fps frame of 11 ms
// and its latency fit in settle_s), and the force-guarded contact is the
// work's (process_s); what binds is a contact the camera missed, up to 2 mm
// (its error at the standoff and the flange's tolerance) before the end. The
// guard must stop the tool within its float, 2 mm, in one 12 ms RSI cycle:
// v <= 0.167 m/s at 2 mm, so a <= 0.167^2 / (2 * 0.002) = 6.9 m/s^2, taken as
// 6. Inside the 15 mm working zone a stop in 12 ms bounds the speed to
// 1.25 m/s, taken as 1. Without it an approach runs at leg_speed and
// leg_accel, and a retreat without retreat_legs keeps them too.
inline constexpr double kMaxApproachSpeed = 1.0;  // m/s of the working point.
inline constexpr double kMaxApproachAccel = 6.0;  // m/s^2 of the working point.
struct RetreatLegs {
  double speed = 0.0;
  double accel = 0.0;
  std::string basis;
};

// "path_tries" (optional, flat rack bases only; run 042): each move is
// searched from this many seeds, the move's own first, each path shortened,
// and the one whose timed trajectory is quickest is kept (PlanFigures). An
// integer from 2 to kMaxPathTries. Why: a blocked move gets whatever way round
// the obstacle its one search found, and shortening never changes that way;
// another seed often goes round closer. Without it, one search.
inline constexpr int kMaxPathTries = 16;

// "move_rounding" (optional): the most, in radians of joint space, that a
// move's corners may be rounded off its waypoints' polyline. Each move then
// takes the widest rounding of move_rounding, half of it, a quarter ... whose
// rounded path is free by the test its edges passed, when that is quicker
// (layout/layout_rounding.h), and the plan names it (Segment::rounding).
// Above the plan's max_deviation, at most kMaxMoveRounding. Why: the search
// gives a move corners, and within max_deviation (0.002 rad) a sharp corner is
// a stop; a module was carried to its place through two to four of them.
// Without it every corner is rounded within max_deviation, unchecked.
inline constexpr double kMaxMoveRounding = 0.5;

inline constexpr double kMaxSampleS = 0.05;  // "sample_s" below.

struct Layout {
  std::string name;            // The file's stem.
  std::string title;
  std::string summary;         // One paragraph.
  std::string small_arms_stand;  // "below" the tube.
  // "rover_lane" (layout/layout_rover.h); "two_flat_racks" only while its
  // reader reads the rest (layout/layout.cc, ReadOnPlatforms).
  std::string base;
  // "bay_modules" (optional, any base; run 141): how many modules the bay
  // has, bay::kMinModuleCount to bay::kMaxModuleCount (8 to 10); without it
  // bay::kModuleCount (9). The bay's rails (one more), holes, holds, the
  // tube's length and the bay's mass follow it (bay/bay_hardware.h, the
  // functions that take `modules`), and so do the points of every kind
  // (PointCount) and "all" in a stage. BayModules, BayRails and BayHolds
  // below give the counts.
  int bay_modules = bay::kModuleCount;
  TwoFlatRacksState two_flat_racks;  // The lane as the gap.
  // Base "rover_lane" (layout/layout_rover.h): the lane and the rover. The
  // reader also sets two_flat_racks (the lane as the gap), holder, tube_in,
  // bay_out and staging's transfer_s from them.
  LaneState lane;
  std::optional<Rover> rover;
  // In the file only on a flat rack base ("flat_rack", "two_flat_racks"); so
  // are ports, approaches, order and staging below.
  Margins margins;
  TubePlace tube;
  Holder holder;
  std::vector<ArmUse> arms;
  std::vector<Pallet> pallets;   // At least one.
  std::vector<Stock> stocks;
  std::string strap_bolts_from;  // In words.
  Way tube_in;
  Way bay_out;
  std::vector<Work> work;
  std::string rail_order;  // "all_rails_then_all_bolts" or "each_rail_then_its_bolt".
  WorkOrder order;                    // Only with base "flat_rack"; optional.
  std::vector<Item> items;
  std::optional<Canopy> canopy;  // Optional (task 430): layout/layout_parts.h, Canopy.
  std::vector<Port> ports;            // Only with base "flat_rack".
  std::vector<Approach> approaches;   // Only with base "flat_rack"; one a kind.
  std::optional<Staging> staging;  // Optional (flat rack); without it one stage, the bay at "tube".
  std::optional<Line> line;  // Optional, staged rover_lane only (layout/layout_line.h).
  std::optional<RetreatLegs> retreat_legs;  // Optional on a flat rack base.
  std::optional<RetreatLegs> approach_legs;  // Optional on a flat rack base (run 118).
  std::optional<int> path_tries;  // Optional on a flat rack base.
  double move_rounding = 0.0;     // Optional; 0 when absent.
  // "stowed_apart" (optional, two-platform bases; run 131): the transport
  // rows "rack a stowed apart" and "rack b stowed apart" (layout/layout_stowed.h).
  bool stowed_apart = false;
  // "swage_after_pins" (optional, flat rack bases only; run 070): a swage of
  // module m waits for the module's set and its last pin step, whichever arm
  // sets it, not for the swage before it, so two arms may swage one module at
  // once (bay/sources.md: swaging needs only that all four pins are in).
  // Locates and pins keep their order. Without it, or false, each hole step
  // waits for the module's hole step before it.
  bool swage_after_pins = false;
  // "borrowed_last" (optional, flat rack bases only; run 072): a hole step of
  // a module that another arm locates (borrowed work, meant for swages lent
  // under swage_after_pins) is done after the arm's own modules of the bay,
  // in the order of the modules' sets, not at its module's place. The
  // checker's step list carries the order (layout/layout_check.cc, SolveAll),
  // so the planner, the verifier and the critical chain follow it. Without
  // it, or false, each arm works its steps in the modules' set order.
  bool borrowed_last = false;
  // "modules_while_bolting" (optional, flat rack bases only; run 130): the
  // arms that set and bolt the rails are not the arm that sets the modules
  // (two leaders, rover_cell_v4), so modules are set while rails are still
  // set and bolted. Each move of an arm that sets or bolts rails, and sets
  // no module, is planned with every module that may be set while it runs:
  // those whose take waits for no step of that arm at or after the move's,
  // directly or through a bolt's rail set (layout/layout_plan.cc). Without it,
  // or false, those moves see only the rails (one leader).
  bool modules_while_bolting = false;
  // "first_rail_early" (optional, staged layouts; run 222): the first
  // rail_take of each stage may start before its stage opens, during the
  // transfer to it (the first stage's: during the tube_in and the clamp,
  // from the tube_in's start); its arm holds the rail through the rest of
  // the transfer and sets it once the stage opens. The planner keeps the arm
  // and the held rail clearance_m + plan_pad_m from the tube, its parts and
  // the rover where they are on their way; the verifier holds clearance_m
  // (layout/layout_ways.h). Without it, or false, the take waits for its
  // stage to open.
  bool first_rail_early = false;
  // "ways_when_clear" (optional, any base; run 222): a transfer, and the
  // bay's going out, start once every arm still on its way back to its wait
  // pose (a "back to wait" step) is clear of the bay and the rover by
  // clearance_m + plan_pad_m where they are through the way (and, out, of
  // the next tube coming in), and has its wait pose by the bay_out's end,
  // instead of once every arm is home (layout/layout_ways.h). Without it, or
  // false, every arm is home first.
  bool ways_when_clear = false;
  // "sample_s" (optional, flat rack bases only; run 077): PlanFigures::sample_s,
  // in (0, kMaxSampleS] s. The scheduler checks the schedule's clearance every
  // sample_s and the verifier replays it at the plan's figure, so a smaller
  // one sees dips between the default's samples (run 076). Without it, 0.05.
  std::optional<double> sample_s;
};

// Reads rover_cell/layouts/<name>.json. Returns nothing and sets *error on any fault.
std::optional<Layout> LoadLayout(const std::string& path, std::string* error);

// The names of the layouts in a directory (the files' stems), sorted.
std::vector<std::string> ListLayouts(const std::string& directory);

// The registry of versions: the environment's VERSIONS_JSON when it is set,
// else "rover_cell/versions.json".
std::string VersionsPath();

// The direction whose chosen layout a program or a test uses when it names
// none: the rover cell's. Each direction has its own chosen version (run 115).
inline constexpr char kRoverCellDirection[] = "rover-cell";
inline constexpr char kDefaultDirection[] = "rover-cell";

// The name of a direction's chosen layout: the stem of the layout path of
// the last version (the newest; the file lists them oldest first) of that
// direction whose status is "chosen" and that records a layout. Returns
// nothing and sets *error when the file cannot be read or parsed or the
// direction has no such version.
std::optional<std::string> ChosenLayout(
    const std::string& versions_path, std::string* error,
    const std::string& direction = kDefaultDirection);

// The layout the tests that need a rover cell's tracks, pin work, one
// posture a module or physics record take (run 284): the chosen layout, or,
// when that is a line (its file has "line", layout/layout_line.h), the newest
// version of the direction before it, chosen or superseded, whose layout is
// not one. Returns nothing and sets *error as ChosenLayout.
std::optional<std::string> ReferenceLayout(
    const std::string& versions_path, std::string* error,
    const std::string& direction = kDefaultDirection);

// The stages of the layout's work: its staging's, or one stage named "1"
// with offset 0, every rail and module and the holder's own grips and angle
// pin, when it has none.
std::vector<Stage> StagesOf(const Layout& layout);

// The bay's counts in this layout ("bay_modules"): its modules, its rails
// (one more) and its holds (bay_hold_0 .. BayHolds - 1).
inline int BayModules(const Layout& layout) { return layout.bay_modules; }
inline int BayRails(const Layout& layout) {
  return bay::RailCount(layout.bay_modules);
}
inline int BayHolds(const Layout& layout) {
  return bay::HoldCount(layout.bay_modules);
}

// The rails and the modules of a stage, sorted ("all" gives every one of a
// bay of `bay_modules` modules).
std::vector<int> StageRails(const Stage& stage, int bay_modules);
std::vector<int> StageModules(const Stage& stage, int bay_modules);
// The modules whose holes are worked at a stage: its holes, else its
// modules (layout/layout_parts.h, Stage::holes).
std::vector<int> StageHoles(const Stage& stage, int bay_modules);

// The layout as it stands at a stage: the tube moved by the stage's
// tube_offset_m along +Y, the holder's grips and angle pin the stage's.
// Everything else, the bay's division of work included, is the layout's.
Layout AtStage(const Layout& layout, const Stage& stage);

// The layout with rack "b" set down (dx, dy) from its nominal place (a gap
// of gap_m + dx; dy along the racks): rack "b" and everything that stands on
// it move with it (each arm's base and track beam, the stocks and items that
// travel on "b"; the rover, the holder, stands on neither).
// Rack "a", what stands on it, and the units outside the bases (pallets,
// stocks and items that do not travel, the ports) stay: they are set down
// relative to the cell by their own means; so does a thing on the lane floor
// of base "rover_lane" (layout/layout_rover.h). Adds (dx, dy) to
// two_flat_racks.b_shift. Only for bases on two platforms.
Layout MovedRackB(const Layout& layout, double dx, double dy);

// Points as a work entry writes them ("all", "0-3,7"), checked against
// count; throws std::runtime_error naming `path` on a fault.
std::vector<int> ParsePointList(const std::string& text, int count,
                                const std::string& path);

// Small lookups. Each returns nullptr when there is none.
const ArmUse* FindArm(const Layout& layout, const std::string& name);
// The index of the arm whose beam arm `arm` rides: the arm its track's
// shares_beam_with names, else `arm` itself.
int BeamArm(const Layout& layout, int arm);
const Tool* FindTool(const ArmUse& arm, const std::string& name);
// The first entry of the kind: the only one where the kind is not divided.
const Work* FindWork(const Layout& layout, const std::string& kind);
// The entry of the kind that has the point `index`.
const Work* FindWork(const Layout& layout, const std::string& kind, int index);
// The points of a work entry, sorted; "all" gives 0 .. PointCount - 1.
std::vector<int> PointsOf(const Layout& layout, const Work& work);
// How many points a kind of work has in this layout: rail_take, rail_set and
// strap_bolt the bay's rails (10), module_set its modules (9), locate, pin and
// swage four a module (36), module_take the
// modules of all pallets, pins_take the number of stocks of pins; rivet four a
// module on a line with rivet_arms (layout/layout_line.h), else none.
int PointCount(const Layout& layout, const std::string& kind);
// The kinds worked at a module's holes: locate, pin, swage and rivet.
bool IsHoleKind(const std::string& kind);
// The bay's modules in the order they are set (WorkOrder::modules, or
// 0..BayModules - 1 when the layout gives none), and the inverse: where module m comes.
std::vector<int> ModuleOrder(const Layout& layout);
std::vector<int> ModulePositions(const Layout& layout);
// The stocks of pins in the file's order: named "pins" or "pins_...".
std::vector<const Stock*> PinStocks(const Layout& layout);
// The names of the arms that have a point of any of these kinds, in the
// layout's order of arms.
std::vector<std::string> ArmsDoing(const Layout& layout,
                                   const std::vector<std::string>& kinds);
const Approach* FindApproach(const Layout& layout, const std::string& kind);
const Port* FindPort(const Layout& layout, const std::string& name);
const Stock* FindStock(const Layout& layout, const std::string& name);

// The kinds of work, in the order of the comment above.
const std::vector<std::string>& WorkKinds();

// The words a work row's `basis` may be (task 205; layout/scorecard.md, "Process
// seconds"): where its process_s comes from. "ours" is our own estimate
// (assumed); "measured" (a measurement) and "vendor_fed" (a vendor's cycle that
// includes feeding and engaging the part) are sources (backed). LoadLayout
// refuses any other word and names the row. The rover's figures take
// "measured" and "vendor_fed" too, beside their own words.
const std::vector<std::string>& ProcessBasisWords();
// True for "measured" and "vendor_fed".
bool IsBackedBasis(const std::string& basis);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_H_
