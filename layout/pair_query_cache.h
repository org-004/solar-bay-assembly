// PairQuery objects kept from one call of the checker's leg walk to the next
// (run 266). A PairQuery keeps the world boxes of the geoms that do not move
// with its arm from its first Place; it is given again only where nothing
// that places those bodies has changed since: the same mjData, arm, moving
// geoms and obstacles, and the same qpos (but for the joints of bodies that
// move with the arm) and mocap poses. Otherwise a new one is made. Answers
// are those of a new PairQuery, to the bit. One per Checker (one thread).

#ifndef LAYOUT_PAIR_QUERY_CACHE_H_
#define LAYOUT_PAIR_QUERY_CACHE_H_

#include <memory>
#include <vector>

#include <mujoco/mujoco.h>

#include "layout/layout_scene.h"

namespace cell::layout {

class PairQueryCache {
 public:
  explicit PairQueryCache(const LayoutScene& scene) : scene_(scene) {}
  // The query in `slot` (any small index the caller keeps for one use).
  PairQuery& Get(int slot, const mjData* d, int arm, const std::vector<MovingGeom>& moving,
                 std::vector<Obstacle> obstacles);

 private:
  struct Entry {
    const mjData* d = nullptr;
    int arm = -1;
    std::vector<MovingGeom> moving;
    std::vector<Obstacle> obstacles;
    std::vector<mjtNum> fixed;  // qpos off the arm, mocap_pos, mocap_quat.
    std::unique_ptr<PairQuery> query;
  };
  // What places the bodies that do not move with `arm`.
  std::vector<mjtNum> Fixed(const mjData* d, int arm);

  const LayoutScene& scene_;
  std::vector<Entry> entries_;
  std::vector<std::vector<bool>> arm_qpos_;  // Per arm: qpos it moves.
};

}  // namespace cell::layout

#endif  // LAYOUT_PAIR_QUERY_CACHE_H_
