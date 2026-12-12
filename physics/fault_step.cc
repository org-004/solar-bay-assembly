// See physics/fault_step.h.

#include "physics/fault_step.h"

namespace cell::layout {

using fault_internal::Add;

// The faults of one step's figures: its motors and its clearance.
void StepFaults(const FaultTables& tables, int bay, const std::string& type, int number,
                const std::string& what, const std::string& arm, double clearance_m,
                double clearance_limit_m, double ratio,
                const std::vector<std::pair<std::string, double>>& draws, std::vector<Fault>* out,
                FaultMargins* margins, std::optional<double> seat_m, double seat_limit_m) {
  const std::string where =
      type + " bay " + std::to_string(bay) + " step " + std::to_string(number) + " (" + what + ")";
  NoteMargin(margins, "motor " + arm, ratio, 1.0, 1.0 - ratio, "of the motor's limit", where);
  NoteMargin(margins, "clearance", clearance_m * 1e3, clearance_limit_m * 1e3,
             (clearance_m - clearance_limit_m) * 1e3, "mm", where + ", " + arm);
  Fault f;
  f.bay = bay;
  f.type = type;
  f.step = number;
  f.operation = what;
  f.arm = arm;
  f.terms = draws;
  if (ratio >= 1.0) {
    Fault c = f;
    c.kind = "motor_clip";
    c.value = ratio;
    c.limit = 1.0;
    c.unit = "of the motor's limit";
    Add(tables, c, out);
  }
  // Task 476: a fastener waiting at its work point against the part coming
  // down onto it (fasten_at_seat), on its own; the step's clearance is then
  // not counted again for the same pair.
  bool seat_counted = false;
  if (seat_m) {
    NoteMargin(margins, "seat tool", *seat_m * 1e3, seat_limit_m * 1e3,
               (*seat_m - seat_limit_m) * 1e3, "mm", where + ", " + arm);
    if (*seat_m < seat_limit_m) {
      Fault c = f;
      c.kind = *seat_m < 0.0 ? "collision" : "seat_clearance";
      c.value = *seat_m * 1e3;
      c.limit = *seat_m < 0.0 ? 0.0 : seat_limit_m * 1e3;
      c.unit = "mm";
      Add(tables, c, out);
      // The same pair: a near-by-design pair into the part reads alike in both;
      // any other, less the zone's relief in the seat's figure.
      seat_counted =
          clearance_m >= *seat_m + (*seat_m < 0.0 ? 0.0 : clearance_limit_m - seat_limit_m) - 1e-9;
    }
  }
  if (clearance_m < clearance_limit_m && !seat_counted) {
    Fault c = f;
    c.kind = clearance_m < 0.0 ? "collision" : "clearance_c16";
    c.value = clearance_m * 1e3;
    c.limit = clearance_m < 0.0 ? 0.0 : clearance_limit_m * 1e3;
    c.unit = "mm";
    Add(tables, c, out);
  }
}

}  // namespace cell::layout
