// The fault count (task 410): a layout's bays of both types run in physics
// with the world disturbed, and every fault physics shows, counted and named.
//
// The bays. A layout <name> and its 8-module twin <name>_m8 (when its file
// and plan are in the tree; a name ending _m8 takes its stem as the other
// type) are run in turn, bay after bay, until at least `modules` modules have
// been run. Each bay is the plan's bay 0 (the later bays repeat its
// modules), run as run_physics --bay 0 runs it (physics/physics_arm.h), in a
// world drawn for that bay from the table (physics/fault_table.h):
//   - every module take and set (PhysicsRun, a pair gripper's two modules in
//     one run) with the module turned on its pallet by the take look's
//     residual tilt (physics:module_tilt, physics:module_lean) and the module
//     arm's base turned by the set look's (physics:arm_tilt, about the set's
//     working point, where the look holds the work's place);
//   - every rail take and set with the rail arm's base turned the same way;
//   - every other step of every arm (the chains: rivets, strap bolts, ways
//     back) once a type, as planned: no row of the table enters them, so
//     every bay shares that run (R6: only the phases a disturbance touches).
// The looks are 3D cameras (run 398: Zivid 2+ M60 on every arm) that see a
// part's whole pose before the arm works it, so what they see is taken out:
// the rover's stop, the platforms' place, settlement and tilt, the pallets'
// place and tilt, where and how a module lies. Those rows are listed in the
// table as corrected, with their spreads, and never drawn; what is left is
// each look's residual rows. The residual in tilt enters physics (above);
// the residual in place is added to the outcome the look serves: the
// module's set-down (set_xy, set_yaw), the rail's pose (rail_xy), the
// rivet's tip (rivet_xy) and the nutrunner's socket (nut_xy), with the
// parts' own rows, which no look sees (hole_rows, hole_edge, outline,
// tube_hole_along/across, rail_slot). The arms' change of posture to make a
// correction is left out (fault_kinds.csv, correction_posture).
//
// The faults (rover_cell/faults/fault_kinds.csv), each at most once a step,
// a joint, a hole, a rail or a module:
//   grip_failed      a run's grip refused (arm/suction.h's rules);
//   grip_slip        a held module's cups slipping (task 419): the friction
//                    its load needs (the weld's force on it in physics,
//                    wind included) over the cups' force less their pull, at
//                    least the glass's (dry, or wet in a bay drawn wet), or
//                    one cup's pull over its holding force; the module's
//                    later faults are not counted;
//   motor_clip       a step's peak force over a motor's limit at least 1;
//   collision        a step's least clearance in physics below 0;
//   clearance_c16    below clearance_m (a working zone's pairs with relief);
//   joint_closed     a hole row more than the joint's capture along the tube
//                    from its rail's slot (the rail's slots: the layout's
//                    line.rail, "slots A x B", or --slots), one a joint
//                    (a module's side), held at its worst hole;
//   rivet_nose_miss  the rivet's tip (the look's residual plus the arm's
//                    work-point error in physics, added at their worst)
//                    outside rivet_tip of its passage, a hole whose joint is open;
//   nut_socket_miss  the same for the strap's nut, nut_socket;
//   rail_tab_unseated the rail's tab outside its hole's play (the rule's
//                    tab: physics/rail_hold.h), or turned round the tube
//                    against its hole by more than that play;
//   pins_across      (task 428) a module's pins off their rail's slots across
//                    the tube by more than bay::kModuleJointAcrossTube (task
//                    438's 1.95 mm), the module fitted
//                    across to its two rails' tops as its set look sees them;
//   rail_roll        (task 428) a module's two rails turned round the tube
//                    more than rail_relative_roll apart (task 427's rule);
//   modules_touching two neighbours' gap below 0;
//   module_gate      the set-down outside the gate (3 mm, 0.15 deg) of a
//                    module whose every rivet still goes in.
// A module whose take or set did not run (its run's grip failed) has no
// later faults: the line has stopped.
//
// Task 454 adds the tacked stage: each module from its arm's release to its
// last rivet in a model of its own (physics/physics_tack.h; TackFaults below),
// with three kinds: tack_corner_lift, tack_hole_moved and tack_pulled.
//
// Task 419 adds the wind (a gust on every take's run, on the held modules
// and the released ones: physics/physics_run.h, wind_*), the suction grip's
// limit (above) and a bowed tube (an outcome: the turn of the tube between a
// module's centre and its rails at each joint, BayFaults), each a row of
// the table with its captures.
//
// Task 428 adds the tube's holes: tube_hole_round and tube_hole_along (EN
// 1090-2 class 2 as the proxy task 424 found; class 1 with --scale ...=2) and
// tube_roll_held enter each rail's set in physics through the rail station's
// hold (physics/rail_hold.h): level (the default) holds the rail level and at
// its place inside its tab's play and turns it only by what its hole lies
// beyond; follow sets its tab at the hole's centre. On a rails_held line the
// rail is held by its strap where the gripper lets it go
// (PhysicsOptions::strap_holds_rail), so physics shows it where it is
// released; its top across and its turn are what the modules' pins_across
// and rail_roll read.
//
// The same seed gives the same record, byte for byte, with any thread count.

#ifndef PHYSICS_FAULT_COUNT_H_
#define PHYSICS_FAULT_COUNT_H_

#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "physics/fault_table.h"
#include "physics/physics_arm.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"
#include "physics/physics_tack.h"
#include "physics/rail_hold.h"

namespace cell::layout {

struct FaultCountOptions {
  std::string layout;      // The layout named, or the chosen one.
  int seed = 1;
  int modules = 150;       // At least this many modules, both types in turn.
  std::map<std::string, double> scale;  // A row's spread times this.
  bool zero = false;       // Every spread 0.
  std::string slots;       // "7.0x9.0"; "" reads the layout's.
  int threads = 1;
  bool sensitivity = false;  // Every drawn row at 0, half and twice its spread.
  // Only these rows' sensitivity (none: every row's).
  std::vector<std::string> sensitivity_rows;
  // A row's draw fixed to this value, in its unit (task 419: a case, not a count).
  std::map<std::string, double> fixed;
  // A capture of captures.csv set to this value (task 471: a way of holding
  // the module compared, not a count); an id not in the table is an error.
  std::map<std::string, double> captures;
  // Each bay's runs in physics serve this many bays of outcome draws (bays
  // b, b + B, b + 2B, ... of B run): the cheap way to many modules, sound
  // only as far as the rows entering physics move the count little.
  int reuse = 1;
  std::string tables_dir = "rover_cell/faults";
  std::string command;     // For the record.
  // The rail station's hold against its tube's hole (task 428,
  // physics/rail_hold.h): level (the default) or follow, and the tab's width.
  RailHoldPolicy rail_hold = RailHoldPolicy::kLevel;
  double tab_mm = 12.0;
};

// One fault.
struct Fault {
  int bay = 0;
  std::string type;        // The bay's layout.
  std::string kind, outcome;  // outcome: recovered, line_stops, spoilt.
  int step = 0;            // The plan's step number, 0 for none.
  std::string operation, arm;
  int module = -1, rail = -1, hole = -1;
  double value = 0.0, limit = 0.0;
  std::string unit;
  // What made it: each term (a row's id, or "physics: ..." for what physics
  // gave) and its value in the fault's unit (a physics row: its draw in its
  // own unit), the largest first.
  std::vector<std::pair<std::string, double>> terms;
  std::string cause;       // The largest term.
};

// A run in physics of one bay: a take (and its set) or a rail's set.
struct FaultRun {
  int take = -1, rail = -1;
  std::string arm;
  bool ok = false;
  std::string error;
  PhysicsRecord record;
  std::vector<std::pair<std::string, double>> physics_draws;  // Row id, draw.
};

// The tacked stage of a module (task 454) as bay 0's plan times it: its
// arm's release (the start of its set's retreat, once the tacks' work has
// ended), the neighbours' set coming down (its approach), and each rivet's
// look (the start of its approach), tip's entry (its work's start) and set
// (its work's end); a rivet set by the release is a tack.
struct TackPlan {
  int module = -1, set_step = 0;
  double release = 0.0, down_t0 = 0.0, down_t1 = 0.0, approach_m = 0.0;
  struct Rivet {
    int hole = -1, step = 0;  // hole 0-3 of the module.
    double look = 0.0, entry = 0.0, set = 0.0;
    bool tack = false;
  };
  std::vector<Rivet> rivets;
};
std::vector<TackPlan> TackPlans(const Layout& layout, const Plan& plan, const CheckReport& report);

// One bay type, loaded once: the layout, its plan, the checker's world and
// the bay's runs, and the chains run once.
struct BayType {
  std::string name;
  int modules = 0;
  Layout layout;
  Plan plan;
  std::unique_ptr<PhysicsWorld> world;
  std::string layout_sha256, plan_sha256;
  std::vector<int> takes, rails;
  std::vector<ArmChain> chains;
  std::vector<ArmChainResult> chain_results;
  std::map<int, double> work_error_mm;  // Step number: worst work-segment error.
  std::vector<FaultRun> nominal;          // Bay 0 as planned: every spread 0.
  RailHoldRule hold;                      // The rail station's (task 428).
  std::vector<TackPlan> tack_plans;       // Task 454.
};

// What the count drew at a finish hole before its tacked stage (task 454):
// the joint along the tube (hole row to rail slot, mm) and the rivet's tip
// against its passage (mm, x and y, and its work point's error).
struct TackHoleOutcome {
  double along_mm = 0.0;
  double tip_x = 0.0, tip_y = 0.0, tracking = 0.0;
  bool has_tip = false;
};

// One module's tacked stage in a count, with the draws it was run with.
struct TackFigure {
  int bay = 0, module = -1;
  std::string type;
  double gust = 0.0, mu = 0.0, clamp_n = 0.0, input_side_n = 0.0;
  TackStageResult stage;
};

// The joint along the tube nearest to closing over the count (task 438): a
// hole row's distance from its rail's slot, its capture and its terms in mm.
struct JointClosure {
  int bay = -1;
  std::string type;
  int module = -1, rail = -1, hole = -1;
  double value = 0.0, limit = 0.0;
  std::vector<std::pair<std::string, double>> terms;
};

struct KindCount {
  std::string kind, outcome;
  int faults = 0;
};

struct Sensitivity {
  std::string row;
  bool physics = false;                 // The row enters physics: rerun.
  std::map<std::string, int> half, twice;  // By kind.
  std::map<std::string, int> zero;         // The row at 0 (task 419): its share by removal.
};

// How near the count came to each fault's limit (task 442): for each check,
// the value with the least room left over every bay, module, step and arm,
// faulted or not. Text only (FaultText): the record's bytes do not change.
struct FaultMargin {
  double value = 0.0, limit = 0.0;
  double room = 1e300;  // In the value's unit; below 0 is a fault.
  std::string unit, where;
  int checks = 0;
};
using FaultMargins = std::map<std::string, FaultMargin>;
// Keeps `room` for `check` when it is the least so far.
void NoteMargin(FaultMargins* margins, const std::string& check, double value, double limit, double room,
                const std::string& unit, const std::string& where);

// The joints' figures over a count (task 419): the worst joint's error along
// the tube against its capture, where it was, and the largest term a bowed
// tube gave any joint.
struct JointFigures {
  double worst_mm = 0.0;
  int bay = -1, module = -1;
  std::string type;
  double bow_largest_mm = 0.0;
  int joints = 0;
};

struct FaultCount {
  bool ok = false;
  std::string error;
  std::string layout;
  std::vector<std::pair<std::string, int>> types;  // Name, modules a bay.
  std::vector<std::string> layout_sha256, plan_sha256;
  std::string slots;
  double joint_capture_mm = 0.0;
  int seed = 0, bays = 0, modules = 0, reuse = 1;
  bool zero = false;
  RailHoldRule hold;  // The rail station's hold and the tab (task 428).
  std::map<std::string, double> scale;
  std::map<std::string, double> fixed;
  std::vector<Fault> faults;
  // Every take's grip (task 419): the most friction its cups needed, the
  // most pull on one cup over its force, and the run's gust at 10 m.
  struct GripRow {
    int bay = 0, module = -1;
    std::string type;
    double friction = 0.0, peel = 0.0, gust = 0.0;
    bool wet = false;
  };
  std::vector<GripRow> grips;
  JointFigures joints;
  JointClosure closure;  // The largest closure of the count's draws.
  // The same across the tube, against bay::kModuleJointAcrossTube (R4).
  JointClosure closure_across;
  std::map<std::string, int> by_kind;
  // Zero spreads: whether bay 0 of each type matches the committed record.
  std::string agreement;
  // Zero spreads: each type's bay 0 set-down along the tube by module, as
  // planned (task 438), one line a type.
  std::vector<std::string> set_down_along;
  std::vector<Sensitivity> sensitivity;
  std::string command, tables_sha256;
  FaultMargins margins;  // Of the count itself (not of the sensitivity's reruns).
  std::vector<TackFigure> tack;  // Each module's tacked stage (task 454).
};

// Loads a bay type: its layout and plan from LAYOUT_DIR/PLAN_DIR (or the
// tree's), its checker's world, its takes, rails and chains, and runs the
// chains. Nothing, with *error, on a fault.
std::unique_ptr<BayType> LoadBayType(const std::string& name, const ModelPaths& paths,
                                     int threads, std::string* error);

// The captures' value of `id`, or `fallback`.
double CaptureOr(const FaultTables& tables, const std::string& id, double fallback);

// The wind on a take's run and the grip's cups (task 419,
// physics/fault_wind.cc): the gust at 10 m of wind_gust taken to the
// module's height, its direction (wind_direction, and its second draw for
// whether a flat module is pushed down or lifted), the coefficients and the
// cups: the gripper's own (a tool's "cups", task 484) when `gripper` has
// them, else those of captures.csv; the gust drawn is added to *used.
void WindAndCups(const Draws& draws, int bay, const std::string& op, const Tool* gripper,
                 PhysicsOptions* o, std::vector<std::pair<std::string, double>>* used);

// The tool of `arm` in `layout` that carries its own cups, or nullptr.
const Tool* GripperCups(const Layout& layout, const std::string& arm);

// Whether any tool of `layout` carries its own cups.
bool LayoutHasCups(const Layout& layout);

// The physics draws and options of a run of bay `bay`.
PhysicsOptions RunOptions(const BayType& type, const Draws& draws, int bay, int take, int rail,
                          std::vector<std::pair<std::string, double>>* used);

// Runs every take and rail of the bays given (bay index, type index) in
// physics on `threads` threads, in order. With `takes_of` (runs of the same
// bays), its takes' runs are kept and only the rails run (task 428).
std::vector<std::vector<FaultRun>> RunBays(const std::vector<const BayType*>& types,
                                         const std::vector<std::pair<int, int>>& bays,
                                         const Draws& draws, const ModelPaths& paths,
                                         int threads,
                                         const std::vector<std::vector<FaultRun>>* takes_of = nullptr);

// The faults of one bay from its runs.
// With `margins`, each check's room is noted there too (NoteMargin); with
// `joints`, its joints' figures widened into it; with `largest`, its joint
// nearest to closing along the tube replaces *largest when nearer, and with
// `across` the same across the tube (task 438).
// With `tack`, each module's tacked stage (task 454) is kept there.
std::vector<Fault> BayFaults(const BayType& type, int bay, const std::vector<FaultRun>& runs,
                             const Draws& draws, double joint_capture_mm,
                             FaultMargins* margins = nullptr, JointFigures* joints = nullptr,
                             JointClosure* largest = nullptr, JointClosure* across = nullptr,
                             std::vector<TackFigure>* tack = nullptr);

// The tacked stage's faults of a bay (task 454, physics/fault_tack.cc): each
// module not in `skip` (its line stopped before) run from its release to its
// last rivet in physics (physics/physics_tack.h) with the bay's draws and
// its set-down, and held against its checks:
//   tack_corner_lift  a finish hole's clip off its rail by more than the
//                     finish rivet's grip takes (tack_lift_gap) while the
//                     rivet's tip is in its hole;
//   tack_hole_moved   a finish hole moved, between the rivet's look and its
//                     tip's entry, out of the tip's capture (with the tip's
//                     own error), its joint's passage closed by the stage's
//                     slip, or the hole moved further than the float's
//                     travel with the tip in it;
//   tack_pulled       a set rivet's pull over its pull-out (tack_pull_out).
// Each fault's terms are the stage without wind and the wind's share.
void TackFaults(const BayType& type, int bay, const std::vector<FaultRun>& runs, const Draws& draws,
                const std::map<int, SetDown>& set_down, const std::set<int>& skip,
                const std::map<int, TackHoleOutcome>& holes, double joint_capture_mm, FaultMargins* margins,
                std::vector<Fault>* out, std::vector<TackFigure>* figures);

// Zero spreads (physics/fault_planned.cc): whether bay 0's runs as planned
// give the committed record's set-downs and rail poses, to its precision; and
// each module's set-down along the tube, with the worst, as one line.
std::string Agreement(const BayType& type, const std::vector<FaultRun>& runs);
std::string SetDownAlong(const BayType& type, const std::vector<FaultRun>& runs);

// The whole count.
FaultCount CountFaults(const FaultCountOptions& options, const ModelPaths& paths);

// The record (JSON, the same bytes for the same count) and the text.
std::string FaultRecordJson(const FaultCount& count, const FaultTables& tables);
std::string FaultText(const FaultCount& count, const FaultTables& tables);

// The rails of a bay against their tube's holes (task 428,
// physics/fault_rails.cc). A rail's hole: the draws of the rows entering
// physics:tube_hole_round (its arc off the tube's top line, mm, + towards
// the rail's +x: the hole's own error and the tube's roll in its holder) and
// physics:tube_hole_along, each with its terms.
struct RailHole {
  double round_mm = 0.0, along_mm = 0.0;
  std::vector<std::pair<std::string, double>> round, along;
};
RailHole HoleOf(const Draws& draws, int bay, int rail);

// What the rails left for the modules: each rail's slot along the tube, its
// yaw, its top across the tube (where the module's pins are) and its turn
// round the tube, each with its terms in its own unit.
struct RailOutcome {
  std::map<int, double> y_mm, yaw_rad, top_mm, round_deg;
  std::map<int, std::vector<std::pair<std::string, double>>> y_terms, top_terms, round_terms;
};

// The rails' faults (rail_tab_unseated: the tab outside its hole's play, by
// the station's rule's tab) and their outcome.
RailOutcome RailFaults(const BayType& type, int bay, const Draws& draws,
                       const std::map<int, RailSetPose>& poses, const std::map<int, std::string>& arms,
                       std::vector<Fault>* out, FaultMargins* margins);

// Each module against its two rails (task 428): pins_across, the module
// fitted across to its rails as its set look sees them, each side's pins at
// most bay::kModuleJointAcrossTube (1.95 mm) from its rail's top; rail_roll,
// its two rails' turns round the tube apart by more than rail_relative_roll
// (427's rule).
void ModuleRailFaults(const BayType& type, int bay, const Draws& draws, const RailOutcome& rails,
                      const std::map<int, SetDown>& set_down,
                      const std::map<int, std::string>& module_arm, const std::set<int>& skip,
                      std::vector<Fault>* out, FaultMargins* margins);

// Shared by the count's files.
namespace fault_internal {
const BayStep* StepOf(const CheckReport& report, const std::string& kind, int index);
double Sum(const std::vector<std::pair<std::string, double>>& terms);
// A fault of a kind the table counts, its terms sorted, the largest first.
void Add(const FaultTables& tables, Fault f, std::vector<Fault>* out);
}  // namespace fault_internal

// The rail's slots of a layout file: line.rail.slots, else "slots A x B" in
// line.rail.source, as "AxB"; "" when neither.
std::string LayoutSlots(const std::string& layout_path);

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_COUNT_H_
