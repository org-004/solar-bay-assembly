// Task 414: the limits a placement is judged against, shared by
// placement_sweep (its margins and "within every gate and every limit", task
// 200) and fault_count (each limit passed is a fault of its kind). Moved
// from placement_sweep.cc unchanged: the rows, their order, labels and
// limits are task 146's to 418's.
#ifndef FIELD_PLACEMENT_PLACEMENT_LIMITS_H_
#define FIELD_PLACEMENT_PLACEMENT_LIMITS_H_

#include <functional>
#include <string>
#include <vector>

#include "field_placement/bay_figures.h"
#include "field_placement/placement_run.h"

namespace cell::field_placement {

// One limit of the model: its label (X3/Z3 the near cradle of `bay`, as
// placement_sweep prints them), a short id for records (axial, X_near,
// X_far, Z_near, Z_far, drive, roll_torque, side_near, side_far,
// stroke_near, stroke_far, cradle_low, travel, roll, swivel, c16_piles,
// c16_placed), its limit, the peak a placement reached, and where it was
// reached: 10 * phase + step, or -1 when the placement does not keep it, or
// -2 for the entry.
struct LimitRow {
  std::string what;
  std::string id;
  double limit;
  std::function<double(const Placement&)> get;
  std::function<int(const Placement&)> stage;
};

// Task 501: judged on `judged`: kRawPeak (each physics step's value, as
// since task 146; placement_sweep) or kCfc60 (the net axial joint force and
// the drive's force after release's start through SAE J211-1's CFC 60,
// joint_signal.h: the count's default; the entry's traction stays its peak).
enum class Judged { kRawPeak, kCfc60 };
std::vector<LimitRow> LimitRows(const BayFigures& bay, Judged judged = Judged::kRawPeak);

// Task 200: a placement that counts (every gate) with every peak within its limit.
bool WithinLimits(const Placement& p, const BayFigures& bay);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_LIMITS_H_
