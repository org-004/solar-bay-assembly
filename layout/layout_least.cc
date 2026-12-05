#include "layout/layout_least.h"

#include <algorithm>
#include <cstring>
#include <limits>
#include <utility>

namespace cell::layout {
namespace {

using Vec = Eigen::Vector3d;

// As PairQuery's: far below any distance that matters, far above the
// rounding of coordinates of some metres.
constexpr double kSlack = 1e-9;  // m
// Obstacles are passed over in runs of this many, by the box around the
// run, before one by one.
constexpr int kRun = 8;
// How far above the last answer the pairs are boxed: the answer moves by
// less than this from one instant to the next almost always.
constexpr double kAbove = 0.05;  // m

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
      } else if (least::Relief(g, o) < 0.0) {
        cullable_ = false;
      }
      kind_[i * n + j] = k;
    }
  }
  pose_.resize(n);
  boxed_.assign(n, false);
  mb_.resize(moving_.size());
  ob_.resize(n);
  const size_t runs = (n + kRun - 1) / kRun;
  run_lo_.resize(runs);
  run_hi_.resize(runs);
  run_plane_.assign(runs, false);
}

void LeastQuery::Box(const mjModel& m, const mjData& d) {
  lo_.setConstant(std::numeric_limits<double>::infinity());
  hi_.setConstant(-std::numeric_limits<double>::infinity());
  for (size_t i = 0; i < moving_.size(); ++i) {
    mb_[i] = least::WorldAabb(m, d, moving_[i].geom);
    if (mb_[i].plane) {
      lo_.setConstant(-std::numeric_limits<double>::infinity());
      hi_.setConstant(std::numeric_limits<double>::infinity());
    }
    lo_ = lo_.cwiseMin(mb_[i].c - mb_[i].h);
    hi_ = hi_.cwiseMax(mb_[i].c + mb_[i].h);
  }
  const size_t n = obstacles_.size();
  for (size_t r = 0; r * kRun < n; ++r) {
    bool changed = false;
    const size_t end = std::min(n, (r + 1) * kRun);
    for (size_t j = r * kRun; j < end; ++j) {
      const std::array<mjtNum, 12> p = Pose(d, obstacles_[j].geom);
      if (boxed_[j] && std::memcmp(p.data(), pose_[j].data(), sizeof(p)) == 0) {
        continue;
      }
      pose_[j] = p;
      boxed_[j] = true;
      ob_[j] = least::WorldAabb(m, d, obstacles_[j].geom);
      changed = true;
    }
    if (!changed) continue;
    run_plane_[r] = false;
    run_lo_[r].setConstant(std::numeric_limits<double>::infinity());
    run_hi_[r].setConstant(-std::numeric_limits<double>::infinity());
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
    if (cull && !run_plane_[r] &&
        Separation(run_lo_[r], run_hi_[r], lo_, hi_) >= pass) {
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
        if (least::AabbGap(mb_[i], ob_[j]) <= 0.0) {
          near_.push_back({0.0, static_cast<int>(i), j});
        }
        continue;
      }
      const double gap =
          least::AabbGap(mb_[i], ob_[j]) + least::Relief(moving_[i], obstacles_[j]);
      if (gap < bound) pairs_.push_back({gap, static_cast<int>(i), j});
    }
  }
}

Nearest LeastQuery::Least(const mjModel& m, mjData* d, double far) {
  ++calls_;
  Box(m, *d);
  const double bound = std::min(far, std::max(0.0, last_) + kAbove);
  Collect(bound, cullable_);
  Nearest best = least::MeasurePairs(m, d, moving_, obstacles_, pairs_, far);
  if (best.distance > bound) {
    // Some pair at or above the bound may be nearer: measure as LeastDistance
    // does, every pair below `far`.
    ++again_;
    Collect(far, false);
    best = least::MeasurePairs(m, d, moving_, obstacles_, pairs_, far);
  }
  last_ = best.distance;
  return least::MeasureNear(m, d, moving_, obstacles_, near_, best);
}

}  // namespace cell::layout
