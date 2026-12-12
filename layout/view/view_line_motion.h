// Purpose: Describe how playback animates the equipment that holds rails and sets rivets. The
// viewer uses the plan to position parts that stay parked in the checked layout.

// The line's hold-downs and rivet heads in the viewer's playback:
// drawing only. A line's layout (layout/layout_line.h) draws them as fixed
// items, parked: each hold-down's beam lifted hold_down_lift_m above a rail's
// top, each rivet unit's carriage (its beam and two heads) lowered
// heads_drop_m and parked at its drawn x. Their timing is only in the plan:
// ApplyLine adds hold_down_s to each rail_set's and strap_bolt's work and
// RivetSeconds to each module_set's. LineMotion reads those work segments
// of the committed plan and moves the items' geoms as the plan has them:
//   - a hold-down's beam lowers hold_down_lift_m over the last hold_down_s of
//     its rail's rail_set work (it engages, the arm leaves), stays down, and
//     lifts over the last hold_down_s of that rail's strap_bolt work;
//   - in each module_set work's rivet set (its last RivetSeconds) the
//     carriages of both sides' rivet units at the module's place move across
//     to the module's span (x = +/- head_span_m / 2) over heads_clear_s, rise
//     heads_drop_m over the next heads_clear_s, set, drop over the last
//     heads_clear_s (the plan's heads_clear_s) and go back to their parked x
//     over heads_clear_s after the work. The plan holds no time for the move
//     across; heads_clear_s, the time of the same carriage's drop, is used.
// The moving geoms are drawn opaque yellow (Highlight), so that what moves
// stands out from the other items, which the viewer draws translucent.
// A rail's hold-down is the one whose beam is nearest along the tube to the
// rail's work point at its stage; a module's units are those whose carriage
// is nearest along the tube to the module's work point.

#ifndef LAYOUT_VIEW_LINE_MOTION_H_
#define LAYOUT_VIEW_LINE_MOTION_H_

#include <string>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_player.h"

namespace cell::layout {

class LineMotion {
 public:
  // Nothing moves unless the layout is a line with hold_down_* and
  // rivet_heads_* items. `player` gives the plan's steps.
  LineMotion(const Layout& layout, const PlanPlayer& player, const mjModel& model);
  // Moves the items' geoms in `d` (after mj_kinematics) to schedule time t.
  void Apply(double t, mjData* d) const;
  // Colours the geoms that move opaque yellow in `model`.
  void Highlight(mjModel* model) const;
  // What was found, in one line, for the viewer's log.
  std::string Summary() const;

 private:
  // One item's geoms moved by a world offset that is a sum of ramps: each
  // ramp adds `delta`, scaled from 0 at t0 to 1 at t1 (smoothly).
  struct Ramp {
    double t0 = 0.0, t1 = 0.0;
    Eigen::Vector3d delta = Eigen::Vector3d::Zero();
  };
  struct Moving {
    std::string item;
    std::vector<int> geoms;
    std::vector<Ramp> ramps;
  };
  std::vector<Moving> moving_;
  int presses_ = 0, rivet_sets_ = 0;
};

}  // namespace cell::layout

#endif  // LAYOUT_VIEW_LINE_MOTION_H_
