// LeastDistance (layout/layout_scene.h) asked again and again of one moving
// set against one obstacle list, as the replay measures a plan at its
// instants (layout/layout_replay.cc): the same answers, bit for bit, with
// far fewer pairs boxed. Also the pieces of LeastDistance it shares with
// layout/layout_scene.cc, so that both run the very same code.

#ifndef LAYOUT_LAYOUT_LEAST_H_
#define LAYOUT_LAYOUT_LEAST_H_

#include <array>
#include <cstdint>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "layout/layout_scene.h"

namespace cell::layout {
namespace least {

// A geom's world box, from its model box and its pose; a plane has none.
struct Aabb {
  Eigen::Vector3d c = Eigen::Vector3d::Zero();
  Eigen::Vector3d h = Eigen::Vector3d::Zero();
  bool plane = false;
};
Aabb WorldAabb(const mjModel& m, const mjData& d, int g);
// The distance between two boxes, 0 when they touch or one is a plane.
double AabbGap(const Aabb& a, const Aabb& b);

// A pair to measure: moving[i] against obstacles[j], with its box gap.
struct Pair {
  double gap;
  int i, j;
};

// The relief of a pair: its obstacle's when the moving geom's group is in
// the obstacle's working zone.
double Relief(const MovingGeom& g, const Obstacle& o);

// LeastDistance's measuring of its pairs (box gap, relief added, below
// `far`), nearest box first, until no box is nearer than the best.
Nearest MeasurePairs(const mjModel& m, mjData* d, const std::vector<MovingGeom>& moving,
                     const std::vector<Obstacle>& obstacles, std::vector<Pair>& pairs,
                     double far);
// Then the pairs near by design whose boxes touch, in the order found: only
// going into each other counts.
Nearest MeasureNear(const mjModel& m, mjData* d, const std::vector<MovingGeom>& moving,
                    const std::vector<Obstacle>& obstacles, const std::vector<Pair>& near,
                    Nearest best);

}  // namespace least

// LeastDistanceIn(m, d, moving, obstacles, far) for one moving set and one
// obstacle list at many poses. It rests on these:
//   - a geom's box depends on its pose alone, so an obstacle's box is kept
//     while its pose (geom_xpos, geom_xmat) is the same to the bit;
//   - the pairs are measured nearest box first and the measuring stops at
//     the first box no nearer than the best found: only pairs with a box
//     gap below the answer are ever measured. So the pairs with a gap below
//     a bound T, measured alone, give the very same measuring whenever their
//     best is at most T; T is the last answer and a little more, and when
//     the best is above T every pair below `far` is measured again;
//   - an obstacle whose box is at least T (and 1 nm against rounding) from
//     the box around the whole moving set gives no pair below T and is
//     passed over, by runs of obstacles first. Pairs near by design count
//     only when their boxes touch: none is passed over.
// Reliefs must not be below zero (they are clearance_m - work_clearance_m);
// with one that is, every obstacle is boxed against every moving geom.
class LeastQuery {
 public:
  LeastQuery() = default;
  LeastQuery(std::vector<MovingGeom> moving, std::vector<Obstacle> obstacles);
  Nearest Least(const mjModel& m, mjData* d, double far = kSceneFar);

  // Calls, and calls that measured every pair below `far` again.
  std::int64_t calls() const { return calls_; }
  std::int64_t again() const { return again_; }

 private:
  void Box(const mjModel& m, const mjData& d);
  void Collect(double bound, bool cull);

  std::vector<MovingGeom> moving_;
  std::vector<Obstacle> obstacles_;
  std::vector<unsigned char> kind_;  // Per pair i * obstacles + j: 0, 1 or 2.
  std::vector<std::array<mjtNum, 12>> pose_;  // Of each obstacle when boxed.
  std::vector<bool> boxed_;
  std::vector<least::Aabb> mb_, ob_;
  std::vector<Eigen::Vector3d> run_lo_, run_hi_;
  std::vector<bool> run_plane_;
  Eigen::Vector3d lo_, hi_;  // Around the moving set.
  bool cullable_ = true;     // No relief below zero.
  std::vector<int> keep_;
  std::vector<least::Pair> pairs_, near_;
  double last_ = kSceneFar;  // The pairs' best at the last call.
  std::int64_t calls_ = 0, again_ = 0;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_LEAST_H_
