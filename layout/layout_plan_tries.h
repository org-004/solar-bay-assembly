// A move's extra path tries (the layout's path_tries) on several threads:
// the same search from seeds 1 .. tries - 1 as the planner runs it from
// seed 0 (layout/layout_plan.cc, PlanOne), each path shortened, each try on
// its own free-test (its own mjData and MoveWorld), the results in seed
// order. Each try's answers depend only on its seed and the free-test's
// answers, which do not depend on the thread, so the paths and the queries
// counted are those of the tries run one after another.

#ifndef LAYOUT_LAYOUT_PLAN_TRIES_H_
#define LAYOUT_LAYOUT_PLAN_TRIES_H_

#include <cstdint>
#include <functional>
#include <optional>
#include <vector>

#include <Eigen/Core>

#include "arm/rrt.h"

namespace cell::layout {

// One extra try.
struct PathTry {
  std::optional<JointPath> path;  // Shortened; none if not found.
  int found_by = 0;               // The budget that found it (0: direct).
  std::int64_t queries = 0;       // Its free-test's calls.
};

// A free-test for one thread that counts its calls into *queries.
using MakeIsFree = std::function<IsFree(std::int64_t* queries)>;

// Tries k = 1 .. tries - 1 with seed `options.seed + 0x9e3779b9 * k` (and
// the shortening's seed the same), on at most `threads` threads; returns
// them in order of k.
std::vector<PathTry> ExtraPathTries(int tries, int threads, const Eigen::VectorXd& start,
                                    const Eigen::VectorXd& goal, const Eigen::VectorXd& lower,
                                    const Eigen::VectorXd& upper, const RrtOptions& options,
                                    const ShortenOptions& shorten,
                                    const std::vector<int>& budgets,
                                    const MakeIsFree& make_is_free);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLAN_TRIES_H_
