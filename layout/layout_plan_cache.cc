// See layout/layout_plan_cache.h.

#include "layout/layout_plan_cache.h"

#include <algorithm>
#include <cstring>

#include <Eigen/Core>

#include "layout/layout_player.h"

namespace cell::layout {

namespace {

std::uint64_t Bits(double v) {
  std::uint64_t u = 0;
  std::memcpy(&u, &v, sizeof u);
  return u;
}

// As layout/layout_player.cc's ToConfig.
Config ToConfig(const Eigen::VectorXd& v) {
  Config c{};
  for (int j = 0; j < 7 && j < v.size(); ++j) c[j] = v[j];
  return c;
}

}  // namespace

Config MoveTrajectoryCache::At(int arm, const Segment& segment, const ArmMotion& motion,
                               const PlanFigures& f, double t) {
  if (segment.kind != "move" || segment.path.empty()) return ConfigAt(segment, motion, f, t);
  key_.clear();
  key_.push_back(static_cast<std::uint64_t>(arm));
  key_.push_back(Bits(segment.speed_scale));
  key_.push_back(Bits(segment.rounding));
  key_.push_back(segment.path.size());
  for (const Config& c : segment.path) {
    for (double q : c) key_.push_back(Bits(q));
  }
  for (double v : segment.path_speed) key_.push_back(Bits(v));
  auto it = trajectories_.find(key_);
  if (it == trajectories_.end()) {
    it = trajectories_.emplace(key_, SegmentTrajectory(segment, motion, f)).first;
  }
  // As ConfigAt plays a move (layout/layout_player.cc).
  const std::optional<Trajectory>& traj = it->second;
  if (!traj) return t >= segment.t1 ? segment.path.back() : segment.path.front();
  return ToConfig(traj->At(std::max(0.0, t - segment.t0)).position);
}

}  // namespace cell::layout
