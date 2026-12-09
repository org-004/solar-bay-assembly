// PairQuery::Closer (layout/layout_scene.h), moved out of
// layout/layout_scene.cc in run 316. After Keep has passed over the
// obstacles far from the box around the whole moving set, each moving
// geom's box is tried against the box around each block of kBlock kept runs
// and each kept run of kRun fixed obstacles, and a block or run that cannot
// hold a pair nearer than `far` for that geom is passed over whole. Closer's
// answer is whether any pair shows a distance below `far`, a pure function
// of each pair, so neither which pairs are passed over by their boxes nor
// the order in which the others are tried changes it (layout_scene_test
// compares it with LeastDistance).

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <limits>
#include <vector>

#include <mujoco/mujoco.h>

#include "layout/layout_scene.h"
#include "layout/pair_query_state.h"

namespace cell::layout {

namespace {

using pair_query::Aabb;
using pair_query::AabbGap;
using pair_query::CloserBlock;
using pair_query::CloserKept;
using pair_query::CloserTables;
using pair_query::kBlock;
using pair_query::kCullSlack;
using pair_query::kRun;
using pair_query::Vec;

// As LeastDistance's: the obstacle's relief when the moving geom's group is
// in its working zone.
double Relief(const MovingGeom& g, const Obstacle& o) {
  return (o.zone & g.group) ? o.relief : 0.0;
}

constexpr double kInf = std::numeric_limits<double>::infinity();

// The least relief of the measured pairs (+inf without any) and whether
// any pair is near by design: the bound that passes a run or block over.
void Build(const std::vector<MovingGeom>& moving, const std::vector<Obstacle>& obstacles,
           const std::vector<unsigned char>& kind, CloserTables* t) {
  const size_t n = obstacles.size();
  t->least_relief = kInf;
  t->near = false;
  for (size_t i = 0; i < moving.size(); ++i) {
    for (size_t j = 0; j < n; ++j) {
      if (kind[i * n + j] == 1) {
        t->least_relief = std::min(t->least_relief, Relief(moving[i], obstacles[j]));
      } else if (kind[i * n + j] == 2) {
        t->near = true;
      }
    }
  }
  t->built = true;
}

// The separation, over the three axes, of the box [lo, hi] from [blo, bhi]
// (to rounding far below kCullSlack no more than any pair's box gap).
double Sep(const Vec& lo, const Vec& hi, const Vec& blo, const Vec& bhi) {
  double sep = -kInf;
  for (int k = 0; k < 3; ++k) {
    sep = std::max(sep, lo[k] - bhi[k]);
    sep = std::max(sep, blo[k] - hi[k]);
  }
  return sep;
}

}  // namespace

bool PairQuery::Closer(mjData* d, double far) {
  const mjModel& m = scene_.model();
  const size_t n = obstacles_.size();
  // One pair: whether it alone makes LeastDistance's answer nearer than far.
  auto shows = [&](int i, int j) {
    const unsigned char kind = kind_[static_cast<size_t>(i) * n + j];
    if (kind == 0) return false;
    const double gap = AabbGap(s_->mb[i], s_->ob[j]);
    const int g = moving_[i].geom;
    const int h = obstacles_[j].geom;
    if (kind == 2) {
      if (gap > 0.0) return false;
      const double dist = mj_geomDistance(&m, d, g, h, 0.0, nullptr);
      return dist < 0.0 && dist < far;
    }
    const double relief = Relief(moving_[i], obstacles_[j]);
    return gap + relief < far &&
           mj_geomDistance(&m, d, g, h, far - relief, nullptr) + relief < far;
  };
  // The pair that showed it last time first: a move's next configuration is
  // usually stopped by the same pair.
  if (last_i_ >= 0 && shows(last_i_, last_j_)) return true;
  CloserTables& t = s_->closer;
  if (!t.built) Build(moving_, obstacles_, kind_, &t);
  // The obstacles that may be nearer than far to the moving set's box, by
  // run (consecutive in keep_), and blocks of up to kBlock of those runs
  // with the box around each where all its runs are fixed.
  Keep(far);
  t.kept.clear();
  t.blocks.clear();
  for (size_t e = 0; e < keep_.size();) {
    const int r = keep_[e] / kRun;
    size_t end = e;
    while (end < keep_.size() && keep_[end] / kRun == r) ++end;
    if (t.kept.size() % kBlock == 0) {
      t.blocks.push_back({static_cast<int>(t.kept.size()), 0, true,
                          Vec::Constant(kInf), Vec::Constant(-kInf)});
    }
    CloserBlock& b = t.blocks.back();
    t.kept.push_back({r, static_cast<int>(e), static_cast<int>(end)});
    b.end = static_cast<int>(t.kept.size());
    b.fixed = b.fixed && s_->run_fixed[r];
    b.lo = b.lo.cwiseMin(s_->run_lo[r]);
    b.hi = b.hi.cwiseMax(s_->run_hi[r]);
    e = end;
  }
  // A measured pair shows only below far - relief, a pair near by design
  // only at a gap of 0.
  double below = t.least_relief < kInf ? far - t.least_relief : -kInf;
  if (t.near) below = std::max(below, 0.0);
  const double beyond = below + kCullSlack;
  const bool cull = far > 0.0 && std::isfinite(far);
  for (size_t i = 0; i < moving_.size(); ++i) {
    const Aabb& a = s_->mb[i];
    const bool cull_i = cull && !a.plane;
    const Vec lo = a.c - a.h;
    const Vec hi = a.c + a.h;
    const unsigned char* kind = kind_.data() + i * n;
    for (const CloserBlock& b : t.blocks) {
      if (cull_i && b.fixed && Sep(lo, hi, b.lo, b.hi) >= beyond) continue;
      for (int k = b.begin; k < b.end; ++k) {
        const CloserKept& run = t.kept[k];
        if (cull_i && s_->run_fixed[run.run] &&
            Sep(lo, hi, s_->run_lo[run.run], s_->run_hi[run.run]) >= beyond) {
          continue;
        }
        for (int e = run.begin; e < run.end; ++e) {
          const int j = keep_[e];
          if (kind[j] == 0) continue;
          if (shows(static_cast<int>(i), j)) {
            last_i_ = static_cast<int>(i);
            last_j_ = j;
            return true;
          }
        }
      }
    }
  }
  return false;
}

}  // namespace cell::layout
