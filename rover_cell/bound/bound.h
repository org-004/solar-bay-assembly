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
//   - span terms: a group's whole work over its stations, every kind.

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

struct Params {
  std::string name;
  int bays = 3;
  int rails = 10;
  int modules = 9;
  int pins_per_module = 4;
  int rails_held = 1;          // Rails one station carries at once.
  int modules_held = 1;        // Modules one station carries at once.
  int pins_per_magazine = 36;  // Pins one pins_take brings.
  double settle_s = 0;         // Floor of the move into a visit.
  double leg_speed = 0, leg_accel = 0;          // Approach legs.
  double retreat_speed = 0, retreat_accel = 0;  // Retreat legs.
  double first_in_s = 0;  // Start of the measure to the end of bay 0's clamp.
  double between_s = 0;   // Start of bay b's release to the end of bay b+1's clamp.
  double last_out_s = 0;  // Start of the last bay's release to the end of its bay_out.
  std::map<std::string, int> stations;  // Group name -> number of stations.
  std::map<std::string, Kind> kinds;    // Every one of KindNames().
};

// Reads a parameter file (rover_cell/bound/*.json): every number is an
// object {"value": ..., "basis": ...}. Throws std::runtime_error with the
// field's name when a field is missing or a value is out of range.
Params ParseParams(const std::string& json_text);
Params ReadParams(const std::string& path);

// Duration of a leg of length_m under the time model's law
// (src/layout_replay.cc, LegDuration): max(1.5 L / v, sqrt(6 L / a)); 0 for
// L = 0. Joint speed limits can only make a planned leg longer.
double LegS(double length_m, double speed, double accel);

struct Term {
  std::string name;     // "critical_path", "group:<g>", "kind:<k>", "span:<g>".
  std::string detail;   // The figures it is made of.
  bool window = false;  // A window term (window_s set) or a span term.
  double window_s = 0;  // The window's floor by this term.
  double cycle_s = 0;   // The cycle's floor by this term.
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
};

Result Compute(const Params& p);

}  // namespace bound

#endif  // ROVER_CELL_BOUND_BOUND_H_
