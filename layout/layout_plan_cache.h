// The planner's cache of move trajectories (task 315). Planner::Check and
// Planner::StateAt (layout/layout_plan.cc) read where an arm is at every
// sample of the schedule, and ConfigAt (layout/layout_plan_data.h) solves a
// move's trajectory again at each call: 19% of the planner's CPU (run 313).
// MoveTrajectoryCache keeps each move's trajectory, keyed by everything
// SegmentTrajectory (layout/layout_player.h) reads of the segment: the arm,
// the path, speed_scale, rounding and path_speed, compared bit for bit. The arm's
// motion and the figures are the planner's, fixed before it schedules, so
// a hit returns the very trajectory ConfigAt would solve and At gives the
// same Config to the bit: no plan changes.
//
// Not thread-safe: one cache per Planner, read only by its scheduler, which
// runs on one thread (Planner::Schedule; the threads of Planner::PlanMoves
// and the path tries never call Check or StateAt).

#ifndef LAYOUT_LAYOUT_PLAN_CACHE_H_
#define LAYOUT_LAYOUT_PLAN_CACHE_H_

#include <cstdint>
#include <map>
#include <optional>
#include <vector>

#include "arm/path_timing.h"
#include "layout/layout_plan_data.h"

namespace cell::layout {

class MoveTrajectoryCache {
 public:
  // ConfigAt(segment, motion, f, t), with a move's trajectory solved once
  // for arm `arm`. `motion` and `f` must be the same for every call with
  // one arm (the planner's motions_[arm] and f_).
  Config At(int arm, const Segment& segment, const ArmMotion& motion, const PlanFigures& f,
            double t);

  // How many trajectories are kept.
  size_t size() const { return trajectories_.size(); }

 private:
  // The arm, then the bits of speed_scale, the path's size, every joint of
  // the path and every path speed.
  using Key = std::vector<std::uint64_t>;
  std::map<Key, std::optional<Trajectory>> trajectories_;
  Key key_;  // Reused to build each lookup's key.
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLAN_CACHE_H_
