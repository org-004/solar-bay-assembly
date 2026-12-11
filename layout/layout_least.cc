// See layout/layout_least.h.

#include "layout/layout_least.h"

#include <algorithm>
#include <cstring>
#include <limits>
#include <utility>

namespace cell::layout {
namespace {

using Vec = Eigen::Vector3d;
using Aabb = LeastQuery::Box;
using Pair = LeastQuery::Pair;

// As PairQuery's: far below any distance that matters, far above the
// rounding of coordinates of some metres.
constexpr double kSlack = 1e-9;  // m
// Obstacles are passed over in runs of this many, by the box around the
// run, before one by one.
constexpr int kRun = 8;
// How far above the last answer pairs are boxed: the answer moves by less
// than this from one instant to the next almost always.
constexpr double kAbove = 0.05;  // m

// ---- LeastDistanceIn's code (layout/layout_scene.cc), to the letter.

[[gnu::noinline]] Aabb WorldAabb(const mjModel& m, const mjData& d, int g) {
  Aabb box;
  if (m.geom_type[g] == mjGEOM_PLANE) {
    box.plane = true;
    return box;
  }
  const mjtNum* a = m.geom_aabb + 6 * g;
  Eigen::Map<const Eigen::Matrix<mjtNum, 3, 3, Eigen::RowMajor>> r(
      d.geom_xmat + 9 * g);
  const Vec p(d.geom_xpos[3 * g], d.geom_xpos[3 * g + 1],
              d.geom_xpos[3 * g + 2]);
  box.c = p + r * Vec(a[0], a[1], a[2]);
  box.h = r.cwiseAbs() * Vec(a[3], a[4], a[5]);
  return box;
}

[[gnu::noinline]] double AabbGap(const Aabb& a, const Aabb& b) {
  if (a.plane || b.plane) return 0.0;
  const Vec gap = ((a.c - b.c).cwiseAbs() - a.h - b.h).cwiseMax(0.0);
  return gap.norm();
}

double Relief(const MovingGeom& g, const Obstacle& o) {
  return (o.zone & g.group) ? o.relief : 0.0;
}

// Measure's first half: the pairs, nearest box first.
Nearest MeasurePairs(const mjModel& m, mjData* d,
                     const std::vector<MovingGeom>& moving,
                     const std::vector<Obstacle>& obstacles,
                     std::vector<Pair>& pairs, double far) {
  auto after = [](const Pair& a, const Pair& b) {
    if (a.gap != b.gap) return a.gap > b.gap;
    if (a.i != b.i) return a.i > b.i;
    return a.j > b.j;
  };
  std::make_heap(pairs.begin(), pairs.end(), after);
  Nearest best;
  best.distance = far;
  for (auto end = pairs.end(); end != pairs.begin(); --end) {
    if (pairs.front().gap >= best.distance) break;  // The least left.
    std::pop_heap(pairs.begin(), end, after);
    const Pair& p = *(end - 1);
    const int g = moving[p.i].geom;
    const int h = obstacles[p.j].geom;
    const double relief = Relief(moving[p.i], obstacles[p.j]);
    const double dist =
        mj_geomDistance(&m, d, g, h, best.distance - relief, nullptr) + relief;
    if (dist < best.distance) {
      best.distance = dist;
      best.moving = g;
      best.obstacle = h;
      best.relief = relief;
    }
  }
  return best;
}

// Measure's second half: pairs near by design, only going into each other.
Nearest MeasureNear(const mjModel& m, mjData* d,
                    const std::vector<MovingGeom>& moving,
                    const std::vector<Obstacle>& obstacles,
                    const std::vector<Pair>& near, Nearest best) {
  for (const Pair& p : near) {
    const int g = moving[p.i].geom;
    const int h = obstacles[p.j].geom;
    const double dist = mj_geomDistance(&m, d, g, h, 0.0, nullptr);
    if (dist < 0.0 && dist < best.distance) {
      best.distance = dist;
      best.moving = g;
      best.obstacle = h;
      best.near = true;
      best.relief = 0.0;
    }
  }
  return best;
}

// ---- The passing over.

// The largest separation, over the axes, between boxes [alo, ahi] and
// [blo, bhi]; no more than that of any boxes inside them.
double Separation(const Vec& alo, const Vec& ahi, const Vec& blo, const Vec& bhi) {
  double sep = -std::numeric_limits<double>::infinity();
  for (int k = 0; k < 3; ++k) {
    sep = std::max(sep, blo[k] - ahi[k]);
    sep = std::max(sep, alo[k] - bhi[k]);
  }
  return sep;
}

std::array<mjtNum, 12> Pose(const mjData& d, int g) {
  std::array<mjtNum, 12> p;
  std::memcpy(p.data(), d.geom_xpos + 3 * g, 3 * sizeof(mjtNum));
  std::memcpy(p.data() + 3, d.geom_xmat + 9 * g, 9 * sizeof(mjtNum));
  return p;
}

}  // namespace

LeastQuery::LeastQuery(std::vector<MovingGeom> moving, std::vector<Obstacle> obstacles)
    : moving_(std::move(moving)), obstacles_(std::move(obstacles)) {
  const size_t n = obstacles_.size();
  kind_.assign(moving_.size() * n, 0);
  for (size_t i = 0; i < moving_.size(); ++i) {
    for (size_t j = 0; j < n; ++j) {
      const MovingGeom& g = moving_[i];
      const Obstacle& o = obstacles_[j];
      unsigned char k = 1;
      if (g.geom == o.geom) {
        k = 0;
      } else if (o.skip & g.group) {
        k = (o.near & g.group) ? 2 : 0;
      } else if (!(Relief(g, o) >= 0.0)) {
        cullable_ = false;
      }
      kind_[i * n + j] = k;
    }
  }
  pose_.resize(n);
  mb_.resize(moving_.size());
  ob_.resize(n);
  const size_t runs = (n + kRun - 1) / kRun;
  run_lo_.resize(runs);
  run_hi_.resize(runs);
  run_plane_.assign(runs, false);
}

void LeastQuery::MakeBoxes(const mjModel& m, const mjData& d,
                           const std::vector<char>* by_hand) {
  constexpr double kInf = std::numeric_limits<double>::infinity();
  lo_.setConstant(kInf);
  hi_.setConstant(-kInf);
  bool plane = false;
  for (size_t i = 0; i < moving_.size(); ++i) {
    mb_[i] = WorldAabb(m, d, moving_[i].geom);
    plane = plane || mb_[i].plane;
    lo_ = lo_.cwiseMin(mb_[i].c - mb_[i].h);
    hi_ = hi_.cwiseMax(mb_[i].c + mb_[i].h);
  }
  if (plane) {  // Near everything.
    lo_.setConstant(-kInf);
    hi_.setConstant(kInf);
  }
  const size_t n = obstacles_.size();
  if (!started_) {
    for (size_t j = 0; j < n; ++j) {
      const int g = obstacles_[j].geom;
      bool chain = by_hand != nullptr;  // Fixed to the world.
      for (int b = m.geom_bodyid[g]; b > 0; b = m.body_parentid[b]) {
        if (m.body_jntnum[b] > 0 || m.body_mocapid[b] >= 0) chain = false;
      }
      if (!chain) {
        watch_.push_back(static_cast<int>(j));
      } else if ((*by_hand)[g]) {
        shifted_.push_back(static_cast<int>(j));
      }
    }
  }
  std::vector<char>& changed = dirty_;
  changed.assign(run_plane_.size(), !started_);
  if (!started_) {
    for (size_t j = 0; j < n; ++j) ob_[j] = WorldAabb(m, d, obstacles_[j].geom);
  }
  for (int j : watch_) {
    const std::array<mjtNum, 12> p = Pose(d, obstacles_[j].geom);
    if (started_ && std::memcmp(p.data(), pose_[j].data(), sizeof(p)) == 0) continue;
    pose_[j] = p;
    ob_[j] = WorldAabb(m, d, obstacles_[j].geom);
    changed[j / kRun] = true;
  }
  for (int j : shifted_) {  // Their orientation is the model's.
    const mjtNum* x = d.geom_xpos + 3 * obstacles_[j].geom;
    if (started_ && std::memcmp(x, pose_[j].data(), 3 * sizeof(mjtNum)) == 0) continue;
    std::memcpy(pose_[j].data(), x, 3 * sizeof(mjtNum));
    ob_[j] = WorldAabb(m, d, obstacles_[j].geom);
    changed[j / kRun] = true;
  }
  started_ = true;
  for (size_t r = 0; r * kRun < n; ++r) {
    const size_t end = std::min(n, (r + 1) * kRun);
    if (!changed[r]) continue;
    run_plane_[r] = false;
    run_lo_[r].setConstant(kInf);
    run_hi_[r].setConstant(-kInf);
    for (size_t j = r * kRun; j < end; ++j) {
      if (ob_[j].plane) run_plane_[r] = true;
      run_lo_[r] = run_lo_[r].cwiseMin(ob_[j].c - ob_[j].h);
      run_hi_[r] = run_hi_[r].cwiseMax(ob_[j].c + ob_[j].h);
    }
  }
}

void LeastQuery::Collect(double bound, bool cull) {
  const size_t n = obstacles_.size();
  keep_.clear();
  const double pass = bound + kSlack;
  for (size_t r = 0; r * kRun < n; ++r) {
    const size_t end = std::min(n, (r + 1) * kRun);
    if (cull && !run_plane_[r] && Separation(run_lo_[r], run_hi_[r], lo_, hi_) >= pass) {
      continue;
    }
    for (size_t j = r * kRun; j < end; ++j) {
      if (cull && !ob_[j].plane &&
          Separation(ob_[j].c - ob_[j].h, ob_[j].c + ob_[j].h, lo_, hi_) >= pass) {
        continue;
      }
      keep_.push_back(static_cast<int>(j));
    }
  }
  pairs_.clear();
  near_.clear();
  for (size_t i = 0; i < moving_.size(); ++i) {
    const unsigned char* kind = kind_.data() + i * n;
    for (int j : keep_) {
      if (kind[j] == 0) continue;
      if (kind[j] == 2) {
        if (AabbGap(mb_[i], ob_[j]) <= 0.0) near_.push_back({0.0, static_cast<int>(i), j});
        continue;
      }
      const double gap = AabbGap(mb_[i], ob_[j]) + Relief(moving_[i], obstacles_[j]);
      if (gap < bound) pairs_.push_back({gap, static_cast<int>(i), j});
    }
  }
}

void LeastQuery::Forget() {
  watch_.clear();
  shifted_.clear();
  started_ = false;
  last_ = kSceneFar;
}

Nearest LeastQuery::Least(const mjModel& m, mjData* d, const std::vector<char>* by_hand,
                          double far) {
  MakeBoxes(m, *d, by_hand);
  const double bound = std::min(far, std::max(0.0, last_) + kAbove);
  // Passing over needs a bound above zero: pairs near by design count
  // whenever their boxes touch.
  Collect(bound, cullable_ && bound > 0.0);
  Nearest best = MeasurePairs(m, d, moving_, obstacles_, pairs_, far);
  if (best.distance > bound) {
    // A pair at or above the bound may be nearer: every pair below `far`,
    // as LeastDistance measures them.
    Collect(far, false);
    best = MeasurePairs(m, d, moving_, obstacles_, pairs_, far);
  }
  last_ = best.distance;
  return MeasureNear(m, d, moving_, obstacles_, near_, best);
}

Nearest LeastQueries::Least(int slot, const LayoutScene& scene, mjData* d,
                            const std::vector<MovingGeom>& moving,
                            const std::vector<Obstacle>& obstacles) {
  const mjModel& m = scene.model();
  if (by_hand_.empty()) {
    const LayoutHandles& h = scene.handles();
    by_hand_.assign(m.ngeom, 0);
    for (int g : h.tube_geoms) by_hand_[g] = 1;
    for (int g : h.holder_geoms) by_hand_[g] = 1;
    for (const auto& r : h.rail_geoms) for (int g : r) by_hand_[g] = 1;
    for (const auto& r : h.module_geoms) for (int g : r) by_hand_[g] = 1;
  }
  auto it = q_.find(slot);
  if (it == q_.end()) it = q_.emplace(slot, LeastQuery(moving, obstacles)).first;
  return it->second.Least(m, d, &by_hand_);
}

}  // namespace cell::layout
