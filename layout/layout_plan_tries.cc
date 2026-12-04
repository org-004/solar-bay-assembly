// See layout/layout_plan_tries.h.

#include "layout/layout_plan_tries.h"

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <thread>
#include <vector>

namespace cell::layout {

std::vector<PathTry> ExtraPathTries(int tries, int threads, const Eigen::VectorXd& start,
                                    const Eigen::VectorXd& goal, const Eigen::VectorXd& lower,
                                    const Eigen::VectorXd& upper, const RrtOptions& options,
                                    const ShortenOptions& shorten,
                                    const std::vector<int>& budgets,
                                    const MakeIsFree& make_is_free) {
  const int n = std::max(0, tries - 1);
  std::vector<PathTry> out(n);
  std::atomic<int> next{0};
  auto worker = [&]() {
    for (;;) {
      const int i = next.fetch_add(1);
      if (i >= n) break;
      const int k = i + 1;
      PathTry& t = out[i];
      const IsFree is_free = make_is_free(&t.queries);
      RrtOptions rk = options;
      rk.seed = options.seed + 0x9e3779b9u * static_cast<std::uint32_t>(k);
      std::vector<RrtReport> reports;
      std::optional<JointPath> path =
          PlanRrtConnectBudgets(start, goal, lower, upper, is_free, rk, budgets, &reports);
      if (!path) continue;
      ShortenOptions sk = shorten;
      sk.seed = rk.seed;
      if (std::optional<JointPath> s = ShortenPath(*path, is_free, sk)) path = s;
      t.path = std::move(path);
      const RrtReport& last = reports.back();
      t.found_by = last.iterations == 0
                       ? 0
                       : budgets[std::min(reports.size(), budgets.size()) - 1];
    }
  };
  const int pool_size = std::clamp(threads, 1, std::max(1, n));
  if (pool_size == 1) {
    worker();
  } else {
    std::vector<std::thread> pool;
    for (int i = 0; i < pool_size; ++i) pool.emplace_back(worker);
    for (std::thread& t : pool) t.join();
  }
  return out;
}

}  // namespace cell::layout
