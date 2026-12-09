// PairQuery's state (layout/layout_scene.h): the boxes and pairs shared by
// layout/layout_scene.cc (Place, Keep, Least) and layout/pair_query_closer.cc
// (Closer, run 316). Private to those two files.

#ifndef LAYOUT_PAIR_QUERY_STATE_H_
#define LAYOUT_PAIR_QUERY_STATE_H_

#include <vector>

#include <Eigen/Core>

#include "layout/layout_scene.h"

namespace cell::layout::pair_query {

using Vec = Eigen::Vector3d;

struct Aabb {
  Vec c = Vec::Zero();
  Vec h = Vec::Zero();
  bool plane = false;
};

// The gap between two world boxes (0 if either is a plane); one function,
// not inlined, so that LeastDistance and PairQuery agree to the bit.
double AabbGap(const Aabb& a, const Aabb& b);

struct Pair {
  double gap;
  int i, j;
};

// The margin against rounding when obstacles are passed over by a box: far
// below any distance that matters, far above the rounding of coordinates
// of some metres.
constexpr double kCullSlack = 1e-9;  // m

// Obstacles are passed over in runs of this many (consecutive in the list,
// so mostly of one item), by the box around the run, before one by one.
constexpr int kRun = 8;

// Runs are passed over in blocks of this many, by the box around the block.
constexpr int kBlock = 8;

// A run of obstacles that Keep kept: entries [begin, end) of keep_.
struct CloserKept {
  int run = 0;
  int begin = 0, end = 0;
};

// Kept runs [begin, end) of CloserTables::kept, whether all are fixed, and
// the box around them.
struct CloserBlock {
  int begin = 0, end = 0;
  bool fixed = true;
  Vec lo, hi;
};

// Closer's bound (the least relief of the measured pairs, +inf without
// any, and whether any pair is near by design) and its kept runs and
// blocks of one query.
struct CloserTables {
  bool built = false;
  double least_relief = 0.0;
  bool near = false;
  std::vector<CloserKept> kept;
  std::vector<CloserBlock> blocks;
};

}  // namespace cell::layout::pair_query

namespace cell::layout {

struct PairQuery::State {
  std::vector<pair_query::Aabb> mb, ob;
  std::vector<pair_query::Pair> pairs, near;
  // Per run of kRun obstacles: whether none moves with the arm and none is
  // a plane, and the box around them.
  std::vector<bool> run_fixed;
  std::vector<pair_query::Vec> run_lo, run_hi;
  pair_query::CloserTables closer;  // Made on the first Closer.
};

}  // namespace cell::layout

#endif  // LAYOUT_PAIR_QUERY_STATE_H_
