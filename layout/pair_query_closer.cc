// PairQuery::Closer (layout/layout_scene.h), moved out of
// layout/layout_scene.cc in run 316 to pass over obstacles per moving geom:
// each moving geom's box is tried against the box around each block of
// kBlock runs and each run of kRun fixed obstacles, and a block or run that
// cannot hold a pair nearer than `far` for that geom is passed over whole. Closer's answer is whether any pair shows
// a distance below `far`, a pure function of each pair, so neither which
// pairs are passed over by their boxes nor the order in which the others
// are tried changes it (layout_scene_test compares it with LeastDistance).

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
using pair_query::CloserRun;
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

void Build(const std::vector<MovingGeom>& moving, const std::vector<Obstacle>& obstacles,
           const std::vector<unsigned char>& kind, CloserTables* t) {
  const size_t n = obstacles.size();
  t->blocks.assign(moving.size(), {});
  t->runs.clear();
  t->j.clear();
  for (size_t i = 0; i < moving.size(); ++i) {
    for (size_t b = 0; b * kBlock * kRun < n; ++b) {
      CloserRun block;
      block.run = static_cast<int>(b);
      block.begin = static_cast<int>(t->runs.size());
      block.least_relief = kInf;
      for (size_t r = b * kBlock; r < (b + 1) * kBlock && r * kRun < n; ++r) {
        CloserRun run;
        run.run = static_cast<int>(r);
        run.begin = static_cast<int>(t->j.size());
        run.least_relief = kInf;
        for (size_t j = r * kRun; j < std::min(n, (r + 1) * kRun); ++j) {
          const unsigned char k = kind[i * n + j];
          if (k == 0) continue;
          if (k == 1) {
            run.least_relief = std::min(run.least_relief, Relief(moving[i], obstacles[j]));
          } else {
            run.near = true;
          }
          t->j.push_back(static_cast<int>(j));
        }
        run.end = static_cast<int>(t->j.size());
        if (run.end == run.begin) continue;
        block.least_relief = std::min(block.least_relief, run.least_relief);
        block.near = block.near || run.near;
        t->runs.push_back(run);
      }
      block.end = static_cast<int>(t->runs.size());
      if (block.end > block.begin) t->blocks[i].push_back(block);
    }
  }
  t->built = true;
}

// The blocks' boxes from the runs' (PairQuery::Place): a block is fixed when
// all its runs are.
void BlockBoxes(const std::vector<bool>& run_fixed, const std::vector<Vec>& run_lo,
                const std::vector<Vec>& run_hi, CloserTables* t) {
  const size_t runs = run_fixed.size();
  const size_t blocks = (runs + kBlock - 1) / kBlock;
  t->block_fixed.assign(blocks, true);
  t->block_lo.assign(blocks, Vec::Constant(kInf));
  t->block_hi.assign(blocks, Vec::Constant(-kInf));
  for (size_t r = 0; r < runs; ++r) {
    const size_t b = r / kBlock;
    if (!run_fixed[r]) t->block_fixed[b] = false;
    t->block_lo[b] = t->block_lo[b].cwiseMin(run_lo[r]);
    t->block_hi[b] = t->block_hi[b].cwiseMax(run_hi[r]);
  }
}

// Whether every pair under a box `sep` apart (to rounding far below
// kCullSlack) is too far to show: a measured pair shows only below
// far - relief, a pair near by design only at a gap of 0.
bool Beyond(const CloserRun& c, double far, const Vec& lo, const Vec& hi, const Vec& blo,
            const Vec& bhi) {
  double below = c.least_relief < kInf ? far - c.least_relief : -kInf;
  if (c.near) below = std::max(below, 0.0);
  double sep = -kInf;
  for (int k = 0; k < 3; ++k) {
    sep = std::max(sep, lo[k] - bhi[k]);
    sep = std::max(sep, blo[k] - hi[k]);
  }
  return sep >= below + kCullSlack;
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
  if (t.boxes_of != s_->placed_all) {
    BlockBoxes(s_->run_fixed, s_->run_lo, s_->run_hi, &t);
    t.boxes_of = s_->placed_all;
  }
  const bool cull = far > 0.0 && std::isfinite(far);
  for (size_t i = 0; i < moving_.size(); ++i) {
    const Aabb& a = s_->mb[i];
    const bool cull_i = cull && !a.plane;
    const Vec lo = a.c - a.h;
    const Vec hi = a.c + a.h;
    for (const CloserRun& block : t.blocks[i]) {
      if (cull_i && t.block_fixed[block.run] &&
          Beyond(block, far, lo, hi, t.block_lo[block.run], t.block_hi[block.run])) {
        continue;
      }
      for (int r = block.begin; r < block.end; ++r) {
        const CloserRun& run = t.runs[r];
        if (cull_i && s_->run_fixed[run.run] &&
            Beyond(run, far, lo, hi, s_->run_lo[run.run], s_->run_hi[run.run])) {
          continue;
        }
        for (int e = run.begin; e < run.end; ++e) {
          const int j = t.j[e];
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
