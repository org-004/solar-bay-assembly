// ExtraPathTries (layout/layout_plan_tries.h): on several threads the same
// paths, budgets and query counts as on one, on a toy world.

#include "layout/layout_plan_tries.h"

#include <cstdint>
#include <vector>

#include <Eigen/Core>
#include <gtest/gtest.h>

#include "arm/rrt.h"

namespace cell::layout {
namespace {

// A square with a wall across its middle and a gap at one end.
bool Free(const Eigen::VectorXd& v) {
  return !(v[0] > 0.45 && v[0] < 0.55 && v[1] < 0.8);
}

std::vector<PathTry> Tries(int threads) {
  Eigen::VectorXd start(2), goal(2), lower(2), upper(2);
  start << 0.1, 0.1;
  goal << 0.9, 0.1;
  lower << 0.0, 0.0;
  upper << 1.0, 1.0;
  RrtOptions ro;
  ro.edge_resolution = 0.01;
  ro.max_seconds = 1e12;
  ro.seed = 7;
  ShortenOptions so;
  so.max_iterations = 50;
  so.max_seconds = 1e12;
  so.edge_resolution = 0.01;
  const MakeIsFree make = [](std::int64_t* count) -> IsFree {
    return [count](const Eigen::VectorXd& v) {
      ++*count;
      return Free(v);
    };
  };
  return ExtraPathTries(6, threads, start, goal, lower, upper, ro, so, {200, 5000}, make);
}

TEST(ExtraPathTries, ThreadsChangeNothing) {
  const std::vector<PathTry> one = Tries(1);
  ASSERT_EQ(one.size(), 5u);
  int found = 0;
  for (const PathTry& t : one) found += t.path ? 1 : 0;
  EXPECT_GT(found, 0);
  for (int threads : {2, 3, 8}) {
    const std::vector<PathTry> many = Tries(threads);
    ASSERT_EQ(many.size(), one.size());
    for (size_t k = 0; k < one.size(); ++k) {
      EXPECT_EQ(many[k].queries, one[k].queries) << threads << " threads, try " << k + 1;
      EXPECT_EQ(many[k].found_by, one[k].found_by);
      ASSERT_EQ(many[k].path.has_value(), one[k].path.has_value());
      if (!one[k].path) continue;
      ASSERT_EQ(many[k].path->size(), one[k].path->size());
      for (size_t i = 0; i < one[k].path->size(); ++i) {
        EXPECT_EQ((*many[k].path)[i], (*one[k].path)[i]);
      }
    }
  }
}

}  // namespace
}  // namespace cell::layout
