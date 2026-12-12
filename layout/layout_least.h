// LeastDistance (layout/layout_scene.h) asked again and again of one moving
// set against one obstacle list, as the replay measures a plan at its
// instants (layout/layout_replay.cc): the same answers, bit for bit, with
// far fewer boxes made and far fewer pairs boxed (run 186).

#ifndef LAYOUT_LAYOUT_LEAST_H_
#define LAYOUT_LAYOUT_LEAST_H_

#include <array>
#include <cstdint>
#include <map>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "layout/layout_scene.h"

namespace cell::layout {

// LeastDistanceIn(m, d, moving, obstacles, far) for one moving set and one
// obstacle list at many poses. It rests on these:
//   - a geom's box depends on its pose alone, so an obstacle's box is kept
//     while its pose (geom_xpos, geom_xmat) is the same to the bit;
//   - the pairs are measured nearest box first, and the measuring stops at
//     the first box no nearer than the best found: only pairs with a box
//     gap below the answer are ever measured. So the pairs with a gap below
//     a bound T, measured alone, give the very same measuring whenever their
//     best is at most T. T is the last answer and a little more; when the
//     best is above T, every pair below `far` is measured, as LeastDistance
//     does;
//   - an obstacle whose box is at least T (and 1 nm against rounding) from
//     the box around the whole moving set gives no pair below T and is
//     passed over, by runs of obstacles first. Pairs near by design count
//     only when their boxes touch, and T is above zero: none is passed over.
// The boxes, gaps and measuring are LeastDistanceIn's own code
// (layout/layout_scene.cc), copied to the letter so that they agree to the
// bit. A relief below zero (reliefs are clearance_m - work_clearance_m)
// turns the passing over off.
class LeastQuery {
 public:
  LeastQuery() = default;
  LeastQuery(std::vector<MovingGeom> moving, std::vector<Obstacle> obstacles);
  // `by_hand`, when given, marks (by geom) the geoms whose pose the caller
  // may set after mj_kinematics; see watch_.
  Nearest Least(const mjModel& m, mjData* d, const std::vector<char>* by_hand = nullptr,
                double far = kSceneFar);
  // Back to the state of a query just made from its lists: the next Least
  // boxes everything again and starts from no last answer, so it gives what
  // a new LeastQuery would, without making the pairs' kinds again (task 473).
  void Forget();

  // A box as LeastDistanceIn makes it; a plane has none.
  struct Box {
    Eigen::Vector3d c = Eigen::Vector3d::Zero();
    Eigen::Vector3d h = Eigen::Vector3d::Zero();
    bool plane = false;
  };
  struct Pair {
    double gap;
    int i, j;
  };

 private:
  void MakeBoxes(const mjModel& m, const mjData& d, const std::vector<char>* by_hand);
  void Collect(double bound, bool cull);

  std::vector<MovingGeom> moving_;
  std::vector<Obstacle> obstacles_;
  std::vector<unsigned char> kind_;           // Per pair i * obstacles + j: 0, 1 or 2.
  std::vector<std::array<mjtNum, 12>> pose_;  // Of each obstacle when boxed.
  // Obstacles whose pose can change from call to call: every one without
  // `by_hand`; with it, those of a body with a joint or a mocap body on its
  // way to the world (watch_), and those marked among the rest (shifted_:
  // the caller only moves their position). The rest stand where
  // mj_kinematics puts them from the model alone (not edited while a plan is
  // verified): boxed once.
  std::vector<int> watch_, shifted_;
  bool started_ = false;
  std::vector<char> dirty_;  // Runs boxed again in this call.
  std::vector<Box> mb_, ob_;
  std::vector<Eigen::Vector3d> run_lo_, run_hi_;
  std::vector<bool> run_plane_;
  Eigen::Vector3d lo_, hi_;  // Around the moving set.
  bool cullable_ = true;     // No relief below zero.
  std::vector<int> keep_;
  std::vector<Pair> pairs_, near_;
  double last_ = kSceneFar;  // The pairs' best at the last call.
};

// LeastQuery's by slot, each made at its first use and all dropped together
// (when what they measure changes).
class LeastQueries {
 public:
  // The scene's tube, rails, modules and holder are marked by hand: the
  // Measurer (layout_replay.cc) moves them after mj_kinematics.
  Nearest Least(int slot, const LayoutScene& scene, mjData* d,
                const std::vector<MovingGeom>& moving, const std::vector<Obstacle>& obstacles);
  void Clear() { q_.clear(); }
  // LeastQuery::Forget on each: the next answers are a new set's.
  void Forget() {
    for (auto& [slot, q] : q_) q.Forget();
  }

 private:
  std::map<int, LeastQuery> q_;
  std::vector<char> by_hand_;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_LEAST_H_
