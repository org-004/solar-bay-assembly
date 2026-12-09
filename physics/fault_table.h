// The tables the fault count reads (task 410; physics/fault_count.h), and its
// seeded draws.
//
// rover_cell/faults/disturbances.csv: one row a disturbance, with what it is,
// what one draw is of (`per`), its unit, its distribution and spread, what it
// enters and its basis and source. A spread is a +/- bound: `uniform` draws
// evenly within it, `normal` takes it as three standard deviations (the
// statistical bound of like confidence of run 398), `none` draws nothing.
// `enters` says where a draw goes:
//   physics:<what>   into the run in physics (PhysicsOptions' disturbance:
//                    module_lean, pallet_tilt, platform_tilt);
//   outcome:<what>   added to a physics outcome before it is held against its
//                    capture (a look's residual, a part's own error);
//   corrected:<by>   taken out by a look or the calibration: listed with its
//                    spread, never drawn (what is left is the look's rows);
//   left_out         not modelled.
// rover_cell/faults/captures.csv: what each check holds an outcome against.
// rover_cell/faults/fault_kinds.csv: each kind of fault, what shows it, what
// it means for the line (recovered, line_stops, spoilt) and whether it is
// counted or left out, with what modelling it would take.
//
// A draw is a function of (seed, bay, row, instance, axis) alone: the same
// draw whatever else is drawn, so a row scaled on its own (the sensitivity)
// changes only its own draws.

#ifndef PHYSICS_FAULT_TABLE_H_
#define PHYSICS_FAULT_TABLE_H_

#include <map>
#include <optional>
#include <string>
#include <vector>

namespace cell::layout {

struct DisturbanceRow {
  std::string id, what, per, unit, distribution;
  double spread = 0.0;
  std::string enters, basis, source;
  // The part of `enters` before and after its colon.
  std::string EntersKind() const;
  std::string Target() const;
};

struct CaptureRow {
  std::string id;
  double value = 0.0;
  std::string unit, basis, source;
};

struct FaultKindRow {
  std::string kind, what, shown_by, outcome, status, needs;
};

struct FaultTables {
  std::vector<DisturbanceRow> rows;
  std::vector<CaptureRow> captures;
  std::vector<FaultKindRow> kinds;
  std::string sha256;  // Of the three files' texts, joined.
  const DisturbanceRow* Row(const std::string& id) const;
  const CaptureRow* Capture(const std::string& id) const;
  const FaultKindRow* Kind(const std::string& kind) const;
};

// The records of a CSV text (RFC 4180: quoted fields, "" inside quotes).
std::optional<std::vector<std::vector<std::string>>> ParseCsv(const std::string& text,
                                                              std::string* error);

// Reads the three tables from `dir` (rover_cell/faults). Nothing, with
// *error, on a missing file or column, an unknown distribution, per, enters
// or outcome, a row without a basis of published, derived or ours, or a
// negative spread.
std::optional<FaultTables> ReadFaultTables(const std::string& dir, std::string* error);

// The unit draw of a row's instance: uniform in [-1, 1) or normal with
// standard deviation 1/3; 0 for `none`.
double UnitDraw(int seed, int bay, const DisturbanceRow& row, const std::string& instance,
                int axis);

// The draws of one count: a row's draw is its unit draw times its spread
// times its scale (1 unless set; 0 for every row with `zero`).
class Draws {
 public:
  Draws(const FaultTables& tables, int seed, std::map<std::string, double> scale, bool zero);
  // The draw of row `id` for an instance, in the row's unit.
  double Of(const std::string& id, int bay, const std::string& instance, int axis = 0) const;
  // Every row entering `enters` (as "outcome:set_xy"), drawn for the
  // instance its `per` picks among `instances` (keys "operation", "arm_bay",
  // "module", "module_side", "rail", "pallet", "platform", "bay"): each
  // row's id and draw, in the table's order.
  std::vector<std::pair<std::string, double>> Terms(
      const std::string& enters, int bay, const std::map<std::string, std::string>& instances,
      int axis) const;
  double Scale(const std::string& id) const;
  const FaultTables& tables() const { return tables_; }

 private:
  const FaultTables& tables_;
  int seed_;
  std::map<std::string, double> scale_;
  bool zero_;
};

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_TABLE_H_
