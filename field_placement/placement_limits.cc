// Task 414: the placement's limits (placement_limits.h), moved from
// placement_sweep.cc with a short id and the stage of each peak added.
#include "field_placement/placement_limits.h"

#include <algorithm>
#include <cmath>

#include "field_placement/joint_signal.h"
#include "field_placement/placement_control.h"
#include "field_placement/placement_model.h"
#include "field_placement/rover_machine.h"

namespace cell::field_placement {
namespace {

// Task 215: C16 while the entry drives, as a use of it: 50 mm / least (100 % at 50 mm).
double EntryUse(double least_mm) {
  return least_mm >= 1e8 ? 0.0 : least_mm <= 0 ? 1e9 : 100.0 * 50.0 / least_mm;
}

}  // namespace

std::vector<LimitRow> LimitRows(const BayFigures& bay, Judged judged) {
  const RoverMachine& r = Rover();
  const double deg = 57.29577951308232;
  using P = const Placement&;
  auto ax = [&bay](char axis, bool far) {
    return std::string(1, axis) + (far ? bay.FarName() : bay.NearName());
  };
  auto at = [](int k) { return [k](P p) { return p.peak_stage[k]; }; };
  auto none = [](P) { return -1; };
  auto entry = [](P) { return -2; };
  const bool cfc = judged == Judged::kCfc60, frame = judged == Judged::kFrame;
  // Task 501: CFC 60's peak is kept at the raw peak's stage (the phase the force was largest in);
  // so is the frame's mean (task 513).
  std::vector<LimitRow> rows = {
      {cfc     ? "net axial joint force, CFC 60 (N)"
       : frame ? "net axial joint force, mean over 22.9 ms (N)"
               : "net axial joint force (N)",
       "axial", kInsertForce,
       [cfc, frame](P p) {
         return cfc     ? p.joint.axial.cfc_peak()
                : frame ? p.joint.axial.frame_peak()
                        : p.peak_axial_n;
       },
       [](P p) { return p.peak_axial_stage; }},
      {"cradle " + ax('X', false) + " force (N)", "X_near", 3000.0,
       [](P p) { return p.peak_force[0]; }, at(0)},
      {"cradle " + ax('X', true) + " force (N)", "X_far", 3000.0,
       [](P p) { return p.peak_force[1]; }, at(1)},
      {"cradle " + ax('Z', false) + " force (N)", "Z_near", 3000.0,
       [](P p) { return p.peak_force[2]; }, at(2)},
      {"cradle " + ax('Z', true) + " force (N)", "Z_far", 3000.0,
       [](P p) { return p.peak_force[3]; }, at(3)},
      {cfc ? "drive force, CFC 60 (N)" : "drive force (N)", "drive", kDriveForce,
       [cfc](P p) {  // task 513: a drive held at its rating is at it (AtLimit)
         return AtLimit(
             cfc ? std::max(p.entry.traction_n, p.joint.drive.cfc_peak()) : p.peak_force[4],
             kDriveForce);
       },
       at(4)},
      {"roll bearing torque (N m)", "roll_torque", 1500.0, [](P p) { return p.peak_force[5]; },
       at(5)},
      {"side-shift " + ax('X', false) + " (m)", "side_near", r.side_shift,
       [](P p) { return p.stroke[0]; }, none},
      {"side-shift " + ax('X', true) + " (m)", "side_far", r.side_shift,
       [](P p) { return p.stroke[1]; }, none},
      {"cradle " + ax('Z', false) + " height over its top (m)", "stroke_near",
       r.axis_max - kTubeRadius, [](P p) { return p.stroke[2]; }, none},
      {"cradle " + ax('Z', true) + " height over its top (m)", "stroke_far",
       r.axis_max - kTubeRadius, [](P p) { return p.stroke[3]; }, none},
      // The bottom of the masts' range as a use of it: limit / height (100 % at the bottom).
      {"cradle lowest, bottom / height (%)", "cradle_low", 100.0,
       [&r](P p) {
         return 100.0 * (r.axis_min - kTubeRadius) / std::min(p.cradle_low[0], p.cradle_low[1]);
       },
       none},
      {"drive travel (m)", "travel", r.axial_travel, [](P p) { return std::abs(p.stroke[4]); },
       none},
      {"roll (deg)", "roll", r.roll_max * deg, [deg](P p) { return p.stroke[5] * deg; }, none},
      {"swivel (deg)", "swivel", kSwivelMax * deg, [deg](P p) { return p.swivel * deg; }, none},
      {"C16 entry to piles, 50 mm / least (%)", "c16_piles", 100.0,
       [](P p) { return EntryUse(p.entry.pile_mm); }, entry},
      {"C16 entry to placed bay or drive, 50 mm / least (%)", "c16_placed", 100.0,
       [](P p) { return EntryUse(p.entry.placed_mm); }, entry},
      // Task 486: the sun shrouds' rigid parts, entry to release and after (shroud_clearance.h):
      // 50 mm driving or moving the bay, 15 mm still, as a use of the limit then.
      {"C16 shroud J (joint) to piles, placed bay or drive, limit / least (%)", "c16_shroud_j",
       100.0, [](P p) { return p.shroud.j.use; }, [](P p) { return p.shroud.j.stage; }},
      {"C16 shroud F (far saddle) to piles, placed bay or drive, limit / least (%)", "c16_shroud_f",
       100.0, [](P p) { return p.shroud.f.use; }, [](P p) { return p.shroud.f.stage; }},
  };
  return rows;
}

bool WithinLimits(const Placement& p, const BayFigures& bay) {
  if (!p.counts) return false;
  for (const LimitRow& row : LimitRows(bay))
    if (row.get(p) > row.limit) return false;
  return true;
}

}  // namespace cell::field_placement
