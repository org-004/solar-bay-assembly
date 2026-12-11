// Task 486: C16 of the sun shrouds' rigid parts (shrouds.h) as the scene
// moves them on the carriage, against the piles (A, B and the next bay's C,
// plumb), saddles A and B, the placed bay's end (its tube's last 2 m and its
// modules' first 3 m) or the drive (its adapter, body and motor, and the
// first bay on its other side): 441's obstacles (shroud.py `obstacles`), as
// the scene's own C16 (entry_drive.cc) sizes them. The least distance
// between two convex solids by alternating projections (441's method).
// Limits (directives/constraints.md, as 441 R2 reads them): 50 mm while the
// rover drives or the carriage moves the bay (the entry's motion, P2-P8),
// 15 mm with the rover and the bay still (from the end of the entry's
// motion through P1, with J's skirts and tray out; from release on).
// The carried bay is not an obstacle here (441: 15 mm, on one carriage).
#ifndef FIELD_PLACEMENT_SHROUD_CLEARANCE_H_
#define FIELD_PLACEMENT_SHROUD_CLEARANCE_H_

#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "field_placement/bay_figures.h"
#include "field_placement/shrouds.h"

namespace cell::field_placement {

inline constexpr double kC16Still = 0.015;  // m, the rover and the bay still

// One shroud's tightest moment: its least clearance against its limit then.
struct ShroudC16 {
  double use = 0;         // % of the limit used: 100 * limit / least (least 0: 1,000)
  double least_mm = 1e9;  // the clearance then
  double limit_mm = 50;
  std::string what;       // part to obstacle
  int stage = -1;         // 10 * phase + step, -2 the entry
};
struct ShroudReport {
  bool on = false;
  ShroudC16 j, f;
  // The entry's own (R7): each shroud's least clearance while the rover
  // drives in (50 mm), and the carriage's offset then in the rover's frame
  // from where it stood as the entry began (m, x across, y along, z up: the
  // bay's sway on the masts, and in z the masts' planned lowering too).
  ShroudC16 j_entry, f_entry;
  double j_entry_sway[3] = {0, 0, 0}, f_entry_sway[3] = {0, 0, 0};
};

// One line for placement_sweep: each shroud's tightest moment ("" when off).
std::string ShroudText(const ShroudReport& r);

class ShroudClearance {
 public:
  // Off (no shrouds on the carriage, or a scene without its sites): Check does nothing.
  ShroudClearance(const mjModel* m, const BayFigures& bay, bool on);
  // At `d`: `skirts` J's P1 parts out, `still` the 15 mm limit, `stage` as ShroudC16's.
  void Check(const mjData* d, bool skirts, bool still, int stage);
  // The entry's: as Check with `stage` -2, keeping the entry's least and
  // the sway then apart (ShroudReport's j_entry, f_entry).
  void CheckEntry(const mjData* d, bool skirts, bool still);
  const ShroudReport& report() const { return report_; }

 private:
  BayFigures bay_;
  std::vector<ShroudPart> parts_;
  int car_ = -1, saddle_a_ = -1, saddle_b_ = -1, pile_c_ = -1, target_ = -1;
  int drive_ = -1, motor_ = -1, other_ = -1, rover_ = -1;
  bool entry_started_ = false;
  double entry_ref_[3] = {0, 0, 0};
  ShroudReport report_;
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SHROUD_CLEARANCE_H_
