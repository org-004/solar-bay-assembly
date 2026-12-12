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
//   seat_clearance   (task 476) a fastener waiting at its work point below
//                    work_clearance_m of the part coming down (fault_step.h);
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

#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <nlohmann/json.hpp>

#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "physics/fault_table.h"
#include "physics/fault_tack.h"
#include "physics/pallet_stack.h"
#include "physics/physics_arm.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"
#include "physics/rail_hold.h"

namespace cell::layout {

struct FaultCountOptions {
  std::string layout;  // The layout named, or the chosen one.
  int seed = 1;
  int modules = 150;                    // At least this many modules, both types in turn.
  std::map<std::string, double> scale;  // A row's spread times this.
  bool zero = false;                    // Every spread 0.
  std::string slots;                    // "7.0x9.0"; "" reads the layout's.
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
  // The pallets' modules as free bodies (task 487, physics/pallet_stack.h):
  // on unless `pallet` is false; `pallet_only` runs nothing else (a
  // screening of holds and gusts: the other faults are not counted).
  bool pallet = true;
  bool pallet_only = false;
  std::string pallet_hold = "layout";  // ParsePalletHold; "layout": each pallet's dock (task 490).
  // With pallet_only: the pallets again for each hold and each gust at 10 m
  // fixed (below 0: drawn, as the count), a table of each (FaultCount::sweep).
  std::vector<std::string> pallet_holds;
  std::vector<double> pallet_gusts;
  std::string command;  // For the record.
  // The rail station's hold against its tube's hole (task 428,
  // physics/rail_hold.h): level (the default) or follow, and the tab's width.
  RailHoldPolicy rail_hold = RailHoldPolicy::kLevel;
  double tab_mm = bay::kTabWidth * 1e3;  // 10 mm since task 489; --tab 12 the variant.
  // The looks' miss rates the count is also given at (task 431), every look
  // kind at each rate, beside the record's (the table's); and the sensing
  // faults per 1,000 modules each kind's target rate is found for (R4).
  std::vector<double> look_miss = {0.0, 0.001, 0.01, 0.05};
  double look_target_per_1000 = 1.0;
  // Task 499: looks not made ("rivet", "nut"; physics/fault_blind.h), and the
  // chance a try after a miss misses again whatever the rate (0: each on its own).
  std::set<std::string> skip_looks;
  double look_retry_repeat = 0.0;
};

// One fault.
struct Fault {
  int bay = 0;
  std::string type;           // The bay's layout.
  std::string kind, outcome;  // outcome: recovered, line_stops, spoilt.
  int step = 0;               // The plan's step number, 0 for none.
  std::string operation, arm;
  int module = -1, rail = -1, hole = -1;
  double value = 0.0, limit = 0.0;
  std::string unit;
  // What made it: each term (a row's id, or "physics: ..." for what physics
  // gave) and its value in the fault's unit (a physics row: its draw in its
  // own unit), the largest first.
  std::vector<std::pair<std::string, double>> terms;
  std::string cause;  // The largest term.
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
  std::vector<FaultRun> nominal;        // Bay 0 as planned: every spread 0.
  RailHoldRule hold;                    // The rail station's (task 428).
  std::vector<TackPlan> tack_plans;     // Task 454.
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
  bool physics = false;                    // The row enters physics: rerun.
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
void NoteMargin(FaultMargins* margins, const std::string& check, double value, double limit,
                double room, const std::string& unit, const std::string& where);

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

struct LookTally {
  int looks = 0, retried = 0, missed = 0, coarse_off = 0, camera = 0, retries = 0;
};

// A count's looks at one rate (task 431, physics/fault_looks.cc).
struct LookSweep {
  double rate = -1.0;  // Every kind's try at this rate; below 0: the table's.
  int faults = 0, line_stops = 0, recovered = 0, spoilt = 0;
  std::map<std::string, int> by_kind;
  std::map<std::string, LookTally> looks;  // By look kind.
  double retry_s = 0.0;
};

// A look kind's rate at which its sensing faults reach the target (R4).
struct LookTarget {
  std::string kind;        // A look kind, or "all" (every kind at one rate).
  int looks = 0;           // Looks made over the count, at rate 0.
  double rate = -1.0;      // Below 0: not reached over the count's looks.
  int sensing_faults = 0;  // The kind's sensing faults at that rate.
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
  std::set<std::string> skip_looks;  // Task 499: as the options.
  double look_retry_repeat = 0.0;
  FaultMargins margins;          // Of the count itself (not of the sensitivity's reruns).
  std::vector<TackFigure> tack;  // Each module's tacked stage (task 454).
  // The pallets (task 487): every take's stack, by pallet place and life.
  struct PalletRow {
    int bay = 0, module = -1, pallet = 0, life = 0, left = 0, faults = 0;
    std::string type;
    double gust = 0.0, worst_turn_deg = 0.0, take_turn_deg = 0.0;
  };
  std::vector<PalletRow> pallet;
  int pallet_lives = 0;
  std::string pallet_hold;
  bool pallet_only = false;
  struct SweepRow {
    std::string hold;
    double gust = -1.0;  // Below 0: drawn.
    int takes = 0, fallen = 0, moved = 0;
    int by_left[6] = {0, 0, 0, 0, 0, 0};  // Faults with 36-28, 27-19, 18-10, 9-5, 4-3, 2-1 left.
    double take_turn_deg = 0.0;           // The next module's most turn after a retreat.
  };
  std::vector<SweepRow> sweep;
  // The looks (task 431): at the table's rates (the record's), and at each
  // rate of look_miss; each type's scored cycle_s (0 when unscored) for the
  // seconds a module over the mix; each look kind's target rate (R4).
  LookSweep looks;
  std::vector<LookSweep> look_sweep;
  std::vector<double> cycle_s;  // By type, as scored.
  std::vector<LookTarget> look_targets;
  double look_target_per_1000 = 1.0;
  int look_retries = 0;
  double look_retry_s = 0.0;
};

// Loads a bay type: its layout and plan from LAYOUT_DIR/PLAN_DIR (or the
// tree's), its checker's world, its takes, rails and chains, and runs the
// chains. Nothing, with *error, on a fault.
std::unique_ptr<BayType> LoadBayType(const std::string& name, const ModelPaths& paths, int threads,
                                     std::string* error);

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

// A hold of the pallets' stacks from its words (physics/fault_pallet.cc):
// "none", "layout" (each pallet's own dock, task 490), or a comma list of backstop:DEG (the deck
// leaned back DEG against a plate behind the stack), tilt:DEG (leaned back, no plate), plate:M (the
// plate's height), screen:K (the pressure from behind and the ends times K)
// and turn:DEG (the pallet turned about z: the wind's direction to the stack).
bool ParsePalletHold(const std::string& spec, StackHold* hold, std::string* error);

// The hold of a pallet as its layout docks it (task 490; "layout" above):
// backstop:<lean_deg>,plate:<plate_m>, or none without a dock; and its words
// for every pallet of `layout`.
StackHold LayoutHold(const Pallet& p);
std::string LayoutHoldText(const Layout& layout);

// The count's pallets (task 487, physics/fault_pallet.cc): every pallet
// place's modules taken by the count's takes in order (bay after bay, a
// fresh pallet every `modules` takes), each pallet's life run in physics
// with its stack's lean and the deck's tilt drawn from module_lean and
// pallet_tilt (their real draws) and each take's gust and direction as its
// run has them; the faults (pallet_fallen, pallet_moved) and *out's pallet
// rows and margin. Empty with *error on a failed run.
std::vector<Fault> PalletFaults(const std::vector<const BayType*>& types,
                                const std::vector<std::pair<int, int>>& bays, int reuse,
                                const Draws& draws, const StackHold& hold, int threads,
                                FaultCount* out, std::string* error);

// The count's end when its pallets failed (`error`) or with
// options.pallet_only: the pallets' faults and sweep (PalletSweep) in `out`.
FaultCount PalletsOnly(const FaultCountOptions& options, const FaultTables& tables,
                       const std::vector<const BayType*>& types,
                       const std::vector<std::pair<int, int>>& bays,
                       const std::vector<Fault>& pallet, std::string error, FaultCount out);

// The count's pallets with options.pallet_hold (PalletFaults); out's
// pallet_hold and pallet_only set.
std::vector<Fault> CountPallets(const FaultCountOptions& options, const Draws& draws,
                                const std::vector<const BayType*>& types,
                                const std::vector<std::pair<int, int>>& bays, FaultCount* out,
                                std::string* error);

// With options.pallet_holds or pallet_gusts: the pallets again for each hold
// and gust, a row of out->sweep each (physics/fault_pallet.cc).
bool PalletSweep(const FaultCountOptions& options, const FaultTables& tables,
                 const std::vector<const BayType*>& types,
                 const std::vector<std::pair<int, int>>& bays, int reuse, FaultCount* out,
                 std::string* error);

// The physics draws and options of a run of bay `bay`.
PhysicsOptions RunOptions(const BayType& type, const Draws& draws, int bay, int take, int rail,
                          std::vector<std::pair<std::string, double>>* used);

// Runs every take and rail of the bays given (bay index, type index) in
// physics on `threads` threads, in order. With `takes_of` (runs of the same
// bays), its takes' runs are kept and only the rails run (task 428).
std::vector<std::vector<FaultRun>> RunBays(
    const std::vector<const BayType*>& types, const std::vector<std::pair<int, int>>& bays,
    const Draws& draws, const ModelPaths& paths, int threads,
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
                             std::vector<TackFigure>* tack = nullptr,
                             const std::set<std::string>& skip_looks = {});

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
                const std::map<int, TackHoleOutcome>& holes, double joint_capture_mm,
                FaultMargins* margins, std::vector<Fault>* out, std::vector<TackFigure>* figures);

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
                       const std::map<int, RailSetPose>& poses,
                       const std::map<int, std::string>& arms, std::vector<Fault>* out,
                       FaultMargins* margins);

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

// The looks (task 431, physics/fault_looks.cc). Every look the cell makes
// is rows of the table: its camera's error at the canopy's light (the rail,
// module, rivet and nut looks' trueness and fit rows, entering rail_xy,
// set_xy, rivet_xy and nut_xy; the pallet's and the rover stop's coarse
// looks, pallet_look and rover_stop_look, held against their room as
// coarse_look_off) and its miss, look_miss_<kind>: a Bernoulli a try, its
// spread the rate (the planning value; unmeasured). A look is made before
// the step it serves, in the plan's order:
//   rail        each rail_set      serves the modules on that rail
//   module      each module_set    its module
//   rivet       each rivet         its hole's module
//   nut         each strap_bolt    the modules on that rail
//   pallet      each module_take   its module
//   rover_stop  each stop (clamp, transfer): the modules worked at that stage
// A try misses when its draw is under the rate. A missed try is tried again
// up to look_retries times, look_retry_s each (seconds on the line's
// critical path); saved by a retry, the look is look_retried (recovered),
// else look_missed (line_stops) and the cell stops the modules it serves:
// their faults from that step on are not counted, nor their later looks. A
// module the line stopped at before (grip_slip, joint_closed, ...) makes no
// later look. The draws do not depend on the rate, so a look missed at one
// rate is missed at every higher one.
struct LookKind {
  std::string kind, step_kind, miss_row;
  std::vector<std::string> camera_rows;
};
const std::vector<LookKind>& LookKinds();

struct BayLooks {
  std::vector<Fault> faults;               // look_retried, look_missed, coarse_look_off.
  std::map<int, int> stopped;              // Module: the step the cell stopped it at.
  std::map<int, int> stopped_rails;        // Rail: the same.
  std::map<std::string, LookTally> tally;  // By look kind.
  double retry_s = 0.0;
  // Each look made: its kind and its first try's draw in [0, 1).
  std::vector<std::pair<std::string, double>> first_try;
};

// The looks of a bay of a type (its checker report's steps, `modules` a
// bay) after the bay's other faults. `rates`: a look kind's rate in place
// of the table's (its row's spread times its scale). `skip`: kinds not
// looked at (task 499); `repeat`: a try after a miss misses with this
// chance whatever the rate (task 499, R3; 0: every try on its own).
BayLooks LooksOfBay(const FaultTables& tables, const CheckReport& report, const std::string& type,
                    int modules, int bay, const Draws& draws, const std::vector<Fault>& faults,
                    const std::map<std::string, double>& rates, FaultMargins* margins = nullptr,
                    const std::set<std::string>& skip = {}, double repeat = 0.0);

// The bay's faults with its looks: a stopped module's (and rail's) faults
// from the step it was stopped at dropped, the looks' added.
std::vector<Fault> WithLooks(const std::vector<Fault>& faults, const BayLooks& looks);

// The look kind a fault's cause belongs to (its miss row or one of its
// camera's rows), or "".
std::string LookOfCause(const std::string& cause);

// A count's faults and looks summed as one LookSweep row.
LookSweep SumLooks(double rate, const std::vector<Fault>& faults,
                   const std::vector<BayLooks>& looks);

// The count's looks at each rate of options.look_miss and each kind's
// target rate (R4), from `evaluate`: the count's faults with every bay's
// looks at the rates given (none: the table's).
using LookEvaluate = std::function<std::vector<Fault>(const std::map<std::string, double>* rates,
                                                      std::vector<BayLooks>* looks)>;
void SweepLooks(const FaultCountOptions& options, const LookEvaluate& evaluate, FaultCount* out);

// A type's cycle_s as its scores file has it (SCORES_DIR, else
// rover_cell/scores, <name>.json), 0 when there is none.
double ScoredCycleS(const std::string& name);

// The looks' section of the text, and of the record.
std::string LooksText(const FaultCount& count);
nlohmann::ordered_json LooksJson(const FaultCount& count);

// The rail's slots of a layout file: line.rail.slots, else "slots A x B" in
// line.rail.source, as "AxB"; "" when neither.
std::string LayoutSlots(const std::string& layout_path);

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_COUNT_H_
