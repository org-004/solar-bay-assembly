// A pair gripper's work points (layout/layout_pair.h, run 331): where its
// working point stands for each take and set.

#include <map>
#include <string>
#include <vector>

#include <Eigen/Core>

#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_pair.h"

namespace cell::layout {

void PairPoints(const Layout& layout, const std::string& kind, std::vector<WorkPoint>* out) {
  if (kind != "module_take" && kind != "module_set") return;
  const Eigen::Vector3d up = Eigen::Vector3d::UnitZ();
  std::map<int, Eigen::Vector3d> at;  // Each module's own set point.
  for (const WorkPoint& p : *out) at[p.index] = p.pos;
  for (WorkPoint& p : *out) {
    const Tool* tool = PairToolFor(layout, kind, p.index);
    if (tool == nullptr) continue;
    const double half = tool->pair_pitch_m / 2.0;
    Eigen::Vector3d y;
    if (kind == "module_take") {
      // On its long edge (a flat pallet keeps the plain take): frame 1 at
      // the glass with frame 2 above it; frame 2, spread, with frame 1 and
      // its module above.
      if (p.pallet >= 0 && layout.pallets[p.pallet].stands == "flat") continue;
      const bool second = PairFrameOfTake(layout, p.index) == 2;
      y = second ? -up : up;
      p.pos += (second ? half + tool->pair_open_m : half) * up;
    } else {
      // Frame 1's module (the pair's first, or the only one) on its place,
      // frame 2 toward the stop's other place: place 0 (even modules) has
      // it toward -Y of the bay, place 1 toward +Y.
      const int f1 = PairFirst(layout, p.index) ? p.index : PairPartner(layout, p.index);
      y = BayDirection(layout, Eigen::Vector3d::UnitY()) * (f1 % 2 == 0 ? -1.0 : 1.0);
      p.pos = at[f1] + half * y;
    }
    p.x = y.cross(p.z.normalized());
    p.has_x = true;
    p.x_signed = true;
  }
}

}  // namespace cell::layout
