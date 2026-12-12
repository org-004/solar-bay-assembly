// line_bound.h
//
// A lower bound on cycle_s for a line of fixed stations (run 291; the line:
// layout/layout_line.h, run 284). The rover indexes the tube past the
// stations, one stage a stop; rovers run back to back. The derivation is in
// rover_cell/bound/bound.md ("A line of fixed stations"); this header is its
// program. A bound file with "form": "line" is read by ReadLineParams;
// BoundOfFile reads either form.
//
// The floor is the earliest schedule of a system of constraints that every
// plan under the time model satisfies (each x >= y + c, every c a floor):
//   - bay 0's first stop starts after tube_in + align; a stop's next starts
//     an index after every visit of the stop has retreated (the transfer);
//   - a visit (rail_set, strap_bolt, module_set) starts its approach once
//     its stop has begun and its arm is free; a strap_bolt once its rail's
//     set has ended its work and a move into the bolt's visit (settle_s);
//   - an arm that takes its part (a rail from the magazine, a module from
//     its pallet) is free for its next set only after the set's retreat, a
//     move to the stock, the take's visit and a move back (each move at
//     least MoveS of its group's least stock-to-bay distance plus settle_s):
//     its round trip; any other arm after its retreat and settle_s;
//   - back to back (layout/layout_bays.h, LineShift): bay b+1's tube_in
//     starts once bay b has reached its last stop, and bay b+1's first
//     index once bay b's bay_out has ended;
//   - the release once the last stop's visits have retreated, then bay_out.
// Every leg by the time model's law (LegS) or, for an arm with
// leg_time_optimal, bang-bang (LegToppS). cycle_s >= the span over bays.

#ifndef ROVER_CELL_BOUND_LINE_BOUND_H_
#define ROVER_CELL_BOUND_LINE_BOUND_H_

#include <map>
#include <string>
#include <vector>

#include "rover_cell/bound/bound.h"

namespace bound {

// One arm of the line: what it does to which parts, whether it takes each
// part from a stock before it sets it, and the floor of its moves.
struct LineArm {
  std::string name;
  std::string sets;        // "rail_set", "strap_bolt" or "module_set".
  std::string takes;       // "rail_take", "module_take" or "" (none).
  std::vector<int> parts;  // Rails (rail_set, strap_bolt) or modules.
  bool leg_time_optimal = false;
  Motion motion;  // stock_bay_m is its least stock-to-place distance.
};

struct LineStop {
  std::string name;
  std::vector<int> rails, modules;
};

struct LineParams {
  std::string name;
  int bays = 3;
  int modules = 9;
  double settle_s = 0;
  double leg_speed = 0, leg_accel = 0, retreat_speed = 0, retreat_accel = 0;
  double tube_in_s = 0, align_s = 0, index_s = 0, bay_out_s = 0;
  std::map<std::string, Kind> kinds;  // rail_take, rail_set, strap_bolt, module_take, module_set.
  std::vector<LineArm> arms;
  std::vector<LineStop> stops;
  double reference_cycle_s = 0;  // The plan's, printed beside it.
};

// A piece of the binding chain: what it is and its seconds.
struct LinePiece {
  std::string what;      // e.g. "index", "rail_set rail 4 (rail_arm_0)".
  std::string category;  // index, exchange, rail_chain, module_set, round_trip, back_to_back.
  double s = 0;
};

struct LineResult {
  double span_s = 0;
  double bound_s = 0;                          // span / bays: the floor on cycle_s.
  double one_bay_s = 0;                        // Bay 0 alone, tube_in to bay_out.
  double interval_s = 0;                       // Last bay_out end less the one before.
  std::vector<double> stop_s;                  // Bay 0: each stop's dwell (arrival to departure).
  std::vector<LinePiece> chain;                // The binding chain, start to end.
  std::map<std::string, double> by_category;   // Its seconds, by category.
  std::map<std::string, double> visit_s;       // Per kind: approach + process + retreat.
  std::map<std::string, double> round_trip_s;  // Per arm: set's work end to next set's approach.
};

bool IsLineFile(const std::string& json_text);
LineParams ParseLineParams(const std::string& json_text);
LineParams ReadLineParams(const std::string& path);
LineResult ComputeLine(const LineParams& p);

// bound_s of a bound file of either form (Compute or ComputeLine).
double BoundOfFile(const std::string& path);

}  // namespace bound

#endif  // ROVER_CELL_BOUND_LINE_BOUND_H_
