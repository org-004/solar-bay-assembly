// moves_against_motion (layout/layout.h, run 230): a move planned against the
// other arms where the schedule has them, not only at their wait poses.
//
// Every move is first planned with the other arms at their wait poses
// (MoveWorld) and then placed on the clock, put off 0.25 s at a time until no
// other arm is in its way (layout/layout_plan.cc, Schedule). An arm that would
// follow another into a shared work area is held until the other has left,
// because its path, planned with that area empty, runs through it. With the
// field, a block put off by another arm's motion (not by a step it waits for)
// has its moves planned again in a MotionWorld: the other arms at their wait
// poses, as before (so that R16's test of the verifier holds unchanged), and
// also at every instant of the schedule over the move's window, each with the
// tool and part it has then. The block so re-planned is placed by the same
// timed test (the scheduler's, then the verifier's C16) and kept only when it
// ends sooner than the block held. Nothing else of planning changes; without
// the field no plan changes.
//
// This file also holds MoveWorld's code (declared in layout/layout_plan.h).

#ifndef LAYOUT_LAYOUT_TIMED_H_
#define LAYOUT_LAYOUT_TIMED_H_

#include <cstdint>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "layout/layout_plan_data.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// Every arm's pose, tool and held part at one instant of the schedule (by
// arm index; the moving arm's entries are not read).
struct ArmsAt {
  std::vector<Config> poses;
  std::vector<std::string> tools, held;
  bool operator==(const ArmsAt& o) const {
    return poses == o.poses && tools == o.tools && held == o.held;
  }
};

// The free-test of one move against the other arms at their wait poses (as
// MoveWorld: the scene with every other arm there) and at each of `instants`
// (the other arms alone, each with its tool and part, as the scheduler
// measures them): free only when free in every one of them, at
// `clearance_m`. Owns its mjData; one per thread.
class MotionWorld {
 public:
  MotionWorld(const LayoutScene& scene, int arm, const std::string& tool,
              const std::string& held, const Built& built, double clearance_m,
              const std::vector<ArmsAt>& instants);
  ~MotionWorld();
  bool Free(const Config& c);

 private:
  struct World;
  const LayoutScene& scene_;
  int arm_;
  double clearance_m_;
  std::vector<std::unique_ptr<World>> worlds_;  // The wait poses' first.
};

// What PlanAgainstMotion asks for and gives.
struct MotionMove {
  int arm = -1;
  std::string tool, held;
  Built built;
  Config from{}, to{};
  std::uint32_t seed = 0;
  int step = 0;  // For PLAN_DEBUG's lines.
  // Results.
  std::vector<Config> path;
  int budget = 0;
  std::int64_t queries = 0;
};

// Plans `move` in a MotionWorld of `instants` as the planner plans any move
// (RRT-Connect over `budgets`, the path shortened, the figures' path_tries on
// up to `threads` threads, the quickest kept), at clearance_m + plan_pad_m.
// False when the ends are not free there or no path is found.
bool PlanAgainstMotion(const LayoutScene& scene, const ArmMotion& motion,
                       const PlanFigures& f, const std::vector<int>& budgets, int threads,
                       const std::vector<ArmsAt>& instants, MotionMove* move);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_TIMED_H_
