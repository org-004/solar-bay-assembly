// The faults of one step's figures in the fault count (physics/fault_count.h):
// its motors (motor_clip), its clearance (collision, clearance_c16) and,
// since task 476, a fastener waiting at its work point against the part that
// comes down onto it under line.fasten_at_seat (seat_clearance: the step's
// PhysicsStep::seat_clearance_m against work_clearance_m, C16's 15 mm; the
// margin "seat tool"). A seat fault is not counted again as the step's
// clearance when the step's least clearance is that same pair.

#ifndef PHYSICS_FAULT_STEP_H_
#define PHYSICS_FAULT_STEP_H_

#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "physics/fault_count.h"

namespace cell::layout {

void StepFaults(const FaultTables& tables, int bay, const std::string& type, int number,
                const std::string& what, const std::string& arm, double clearance_m,
                double clearance_limit_m, double ratio,
                const std::vector<std::pair<std::string, double>>& draws,
                std::vector<Fault>* out, FaultMargins* margins = nullptr,
                std::optional<double> seat_m = std::nullopt, double seat_limit_m = 0.0);

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_STEP_H_
