#include "layout/pair_query_cache.h"

#include <algorithm>
#include <cstddef>
#include <cstring>
#include <memory>
#include <utility>
#include <vector>

namespace cell::layout {

namespace {

bool Same(const std::vector<MovingGeom>& a, const std::vector<MovingGeom>& b) {
  if (a.size() != b.size()) return false;
  for (size_t i = 0; i < a.size(); ++i) {
    if (a[i].geom != b[i].geom || a[i].group != b[i].group) return false;
  }
  return true;
}

bool Same(const std::vector<Obstacle>& a, const std::vector<Obstacle>& b) {
  if (a.size() != b.size()) return false;
  for (size_t i = 0; i < a.size(); ++i) {
    if (a[i].geom != b[i].geom || a[i].skip != b[i].skip || a[i].near != b[i].near ||
        a[i].zone != b[i].zone ||
        std::memcmp(&a[i].relief, &b[i].relief, sizeof(double)) != 0) {
      return false;
    }
  }
  return true;
}

}  // namespace

std::vector<mjtNum> PairQueryCache::Fixed(const mjData* d, int arm) {
  const mjModel& m = scene_.model();
  if (arm_qpos_.size() <= static_cast<size_t>(arm)) arm_qpos_.resize(arm + 1);
  std::vector<bool>& own = arm_qpos_[arm];
  if (own.empty()) {
    own.assign(m.nq, false);
    const std::vector<bool> moves = scene_.MovesWith(arm);
    for (int j = 0; j < m.njnt; ++j) {
      if (!moves[m.jnt_bodyid[j]]) continue;
      const int adr = m.jnt_qposadr[j];
      const int end = j + 1 < m.njnt ? m.jnt_qposadr[j + 1] : m.nq;
      for (int k = adr; k < end; ++k) own[k] = true;
    }
  }
  std::vector<mjtNum> f;
  f.reserve(m.nq + 7 * m.nmocap);
  for (int k = 0; k < m.nq; ++k) {
    if (!own[k]) f.push_back(d->qpos[k]);
  }
  f.insert(f.end(), d->mocap_pos, d->mocap_pos + 3 * m.nmocap);
  f.insert(f.end(), d->mocap_quat, d->mocap_quat + 4 * m.nmocap);
  return f;
}

PairQuery& PairQueryCache::Get(int slot, const mjData* d, int arm,
                               const std::vector<MovingGeom>& moving,
                               std::vector<Obstacle> obstacles) {
  if (entries_.size() <= static_cast<size_t>(slot)) entries_.resize(slot + 1);
  Entry& e = entries_[slot];
  std::vector<mjtNum> fixed = Fixed(d, arm);
  // Bitwise, so that a signed zero or a NaN is not taken for its twin.
  const bool same_fixed =
      e.fixed.size() == fixed.size() &&
      std::equal(fixed.begin(), fixed.end(), e.fixed.begin(), [](mjtNum a, mjtNum b) {
        return std::memcmp(&a, &b, sizeof(mjtNum)) == 0;
      });
  if (e.query && e.d == d && e.arm == arm && same_fixed && Same(e.moving, moving) &&
      Same(e.obstacles, obstacles)) {
    return *e.query;
  }
  e.d = d;
  e.arm = arm;
  e.moving = moving;
  e.obstacles = obstacles;
  e.fixed = std::move(fixed);
  e.query = std::make_unique<PairQuery>(scene_, arm, moving, std::move(obstacles));
  return *e.query;
}

}  // namespace cell::layout
