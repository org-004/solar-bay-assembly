// bound.h
//
// A lower bound on cycle_s, the time a bay over a run of bays, that no
// layout can beat for given process times, leg lengths, speeds, numbers of
// stations and exchange times. The derivation, its assumptions and the proof
// sketch of each term are in rover_cell/bound/bound.md; this header is its
// program. The bay is the parts page's: `rails` rails, `modules` = rails - 1
// modules, each on rails m and m+1, `pins_per_module` holes a module.
//
// Every step of a bay is of one of nine kinds (KindNames()). A step that
// touches the bay (rail_set, strap_bolt, module_set, locate, pin, swage) can
// happen only while its bay is held in the lane, in its "window": from the
// end of its clamp (the hand-over of the tube) to the start of its release.
// Takes (rail_take, module_take, pins_take) touch neither tube nor bay.
//
// The floor of a step is its process_s; the floor of a visit (the station
// comes to a work pose, works, leaves) adds the approach and retreat legs
// timed by the time model's leg law (LegS) and settle_s for the move into
// it. pin and swage share the locate's visit at their hole; rail_take visits
// once per magazine fill and module_take once per gripper load.
//
// The bound is the largest of
//   - window terms w: the critical path inside a window, and for each group
//     of stations and each kind, head + work / stations + tail; each gives
//     cycle >= (first_in + last_out + (bays - 1) between + bays w) / bays;
//   - span terms: a group's whole work over its stations, every kind;
//   - with stages (a layout's staging): the stage term, the sum over the
//     stages of each stage's largest window term, worked out on that stage's
//     parts and the stations that reach it, plus the transfers between them.
// A head (tail) is the longer of the longest process path before (after) a
// step and, for each group, the work of the steps before (after) it that
// group must do, over its stations. Work includes, for a group with a
// motion, a floor on the moves between consecutive visits (MoveS).

#ifndef ROVER_CELL_BOUND_BOUND_H_
#define ROVER_CELL_BOUND_BOUND_H_

#include <map>
#include <string>
#include <vector>

namespace bound {

// The nine kinds of step, in the bay's order.
const std::vector<std::string>& KindNames();
bool TouchesTheBay(const std::string& kind);

struct Kind {
  std::string station;   // The group of stations that does it.
  int able = 0;          // Stations of that group able to; 0 = all of them.
  double process_s = 0;  // Per part (rails, modules, holes; per magazine for pins_take).
  double approach_m = 0;
  double retreat_m = 0;
};

// A group's floor on a move between two visits: its tool's top speed, the
// sum over the joints of the joint's datasheet speed times the farthest the
// working point can be from its axis; a joint reaches its speed no sooner
// than to_full_speed_s (the planner's joint acceleration is speed / that);
// the track's speed and acceleration (0: no track); and the least distances
// the tool must travel between the end of one visit's retreat and the start
// of the next visit's approach.
struct Motion {
  bool set = false;
  double tool_speed = 0;       // m/s.
  double to_full_speed_s = 0;  // s.
  double track_speed = 0, track_accel = 0;
  double bay_bay_m = 0;    // Between two visits to the bay.
  double stock_bay_m = 0;  // Between a take (rack, pallet) and a visit to the bay.
};

// One stage of a staged bay: its rails and modules (the steps on them, and
// on their holes and strap bolts, happen in the stage's window) and, per
// group, the stations that reach at least one of its points.
struct Stage {
  std::string name;
  std::vector<int> rails, modules;
  // The modules whose holes (locate, pin, swage) are worked in this stage's
  // window: the file's optional "holes" (run 131: pin arms that follow the
  // tube work an earlier stage's holes at a later stage, as the layout's
  // staging.stages[].holes), else `modules`. Each module's holes in exactly
  // one stage, its own or a later one.
  std::vector<int> holes;
  std::map<std::string, int> reach;
};

struct Params {
  std::string name;
  int bays = 3;
  int rails = 10;
  int modules = 9;
  int pins_per_module = 4;
  int rails_held = 1;          // Rails one station carries at once.
  int modules_held = 1;        // Modules one station carries at once.
  int pins_per_magazine = 36;  // Pins one pins_take brings.
  // The module's pin chain (layout/pin_chain.h, task 277): the file's optional
  // bay.pin_chain, written by layout_terms.py from the layout's order.pin_chain.
  // "serial" (absent) or "h0_h2_then_h3_h1" (V1: the last two holes at once).
  std::string pin_chain = "serial";
  double settle_s = 0;         // Floor of the move into a visit.
  double leg_speed = 0, leg_accel = 0;          // Approach legs.
  double retreat_speed = 0, retreat_accel = 0;  // Retreat legs.
  double first_in_s = 0;  // Start of the measure to the end of bay 0's clamp.
  double between_s = 0;   // Start of bay b's release to the end of bay b+1's clamp.
  double last_out_s = 0;  // Start of the last bay's release to the end of its bay_out.
  std::map<std::string, int> stations;  // Group name -> number of stations.
  std::map<std::string, Kind> kinds;    // Every one of KindNames().
  std::map<std::string, Motion> motion;  // Groups with a floor on their moves.
  // Groups with an arm whose layout sets leg_time_optimal (task 268): its
  // legs may be timed by TOPP within the same caps, so the bound floors them
  // by LegToppS, not LegS (task 273). The file's optional
  // stations.<group>.leg_time_optimal, written by layout_terms.py.
  std::map<std::string, bool> leg_time_optimal;
  std::vector<Stage> stages;  // Empty: the bay is built in one place.
  double transfer_s = 0;      // Each transfer between two stages.
  // Groups whose steps on a stage's parts may happen in that stage's window
  // or any later one (pin arms that follow the tube; a lever of cycle_bound,
  // never read from a file).
  std::map<std::string, bool> follows;
  // Not used by the bound; printed beside it when the file gives them: the
  // planned cycle_s and the bound before stages and moves (run 107).
  double reference_cycle_s = 0, reference_bound_s = 0;
};

// Reads a parameter file (rover_cell/bound/*.json): every number is an
// object {"value": ..., "basis": ...}. Throws std::runtime_error with the
// field's name when a field is missing or a value is out of range.
Params ParseParams(const std::string& json_text);
Params ReadParams(const std::string& path);

// Duration of a leg of length_m under the time model's law
// (layout/layout_replay.cc, LegDuration): max(1.5 L / v, sqrt(6 L / a)); 0 for
// L = 0. Joint speed limits can only make a planned leg longer.
double LegS(double length_m, double speed, double accel);

// The least time a leg of length_m can take from rest to rest with its speed
// at most `speed` and its acceleration at most `accel` (bang-bang, the floor
// of a leg timed by TOPP within the law's caps): 2 sqrt(L / a) when
// sqrt(L a) <= v, else L / v + v / a; 0 for L = 0. Never more than LegS.
double LegToppS(double length_m, double speed, double accel);

// The floor of the approach (retreat) leg of a kind's visit: LegToppS when
// its group has leg_time_optimal, else LegS, at the time model's caps.
double ApproachS(const Params& p, const std::string& kind);
double RetreatS(const Params& p, const std::string& kind);

// The least time a move of the tool over distance_m can take under the
// group's motion: the least T with
//   tool_speed g(T, to_full_speed_s) + track_speed g(T, track_speed / track_accel)
//   >= distance_m,  g(T, t) = T - t for T >= 2 t, else T^2 / (4 t),
// the farthest a joint can carry the working point from rest to rest in T
// at its speed and acceleration limits (bound.md, "Moves"). 0 for no motion.
double MoveS(double distance_m, const Motion& m);

struct Term {
  std::string name;     // "critical_path", "group:<g>", "kind:<k>", "span:<g>", "stages".
  std::string detail;   // The figures it is made of.
  bool window = false;  // A window term (window_s set) or a span term.
  double window_s = 0;  // The window's floor by this term.
  double cycle_s = 0;   // The cycle's floor by this term.
  // A window term's parts: head + (work + moves) / stations + tail.
  double head_s = 0, work_s = 0, moves_s = 0, tail_s = 0;
  std::string head_by, tail_by;  // The group whose work makes the head, the tail.
};

// One stage's window: its largest term, and every term.
struct StageResult {
  std::string name;
  double window_s = 0;
  Term binding;
  std::vector<Term> terms;
};

struct Result {
  std::vector<Term> terms;
  double exchange_s = 0;  // (first_in + last_out + (bays - 1) between) / bays.
  double window_s = 0;    // The largest window term.
  double bound_s = 0;     // The largest cycle_s of the terms.
  std::string binding;    // The name of the term that gives it.
  double interval_s = 0;  // Steady state, bays -> infinity: between + window_s.
  // Per kind, the floor of its work in one bay (process + visits).
  std::map<std::string, double> work_s;
  std::vector<StageResult> stages;  // Empty without stages.
  double moves_s = 0;  // Moves in the binding term, per station (0 if none).
};

Result Compute(const Params& p);

}  // namespace bound

#endif  // ROVER_CELL_BOUND_BOUND_H_
