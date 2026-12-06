// See layout/layout_timed.h: moves_against_motion's free-test and planning,
// and MoveWorld (layout/layout_plan.h).

#include "layout/layout_timed.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <utility>

#include "arm/rrt.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_tries.h"

namespace cell::layout {

namespace {

ArmPose PoseOf(const Config& c) {
  ArmPose p;
  for (int j = 0; j < 6; ++j) p.q[j] = c[j];
  p.track = c[6];
  return p;
}

PairQuery MoveQuery(const LayoutScene& scene, int arm, const std::string& tool,
                    const std::string& held, const Built& built) {
  // The other arms where the data has them (at their wait poses, with
  // their first tools), so that no move passes through an arm that stands
  // at its wait pose.
  ObstacleOptions options;
  options.other_arms = true;
  return PairQuery(scene, arm, scene.Moving(arm, tool, held),
                   scene.Obstacles(arm, tool, built, DesignPairs{}, options));
}

}  // namespace

// ------------------------------------------------------------- MoveWorld

MoveWorld::MoveWorld(const LayoutScene& scene, int arm, const std::string& tool,
                     const std::string& held, const Built& built,
                     double clearance_m)
    : scene_(scene),
      arm_(arm),
      clearance_m_(clearance_m),
      query_(MoveQuery(scene, arm, tool, held, built)) {}

Nearest MoveWorld::Least(mjData* d, const Config& c, double far) const {
  scene_.SetPose(d, arm_, PoseOf(c));
  query_.Place(d);
  return query_.Least(d, far);
}

bool MoveWorld::Free(mjData* d, const Config& c) const {
  scene_.SetPose(d, arm_, PoseOf(c));
  query_.Place(d);
  return !query_.Closer(d, clearance_m_);
}

// ----------------------------------------------------------- MotionWorld

struct MotionWorld::World {
  DataPtr d;
  PairQuery query;
  // The scene with the other arms at their wait poses.
  World(const LayoutScene& scene, int arm, const std::string& tool, const std::string& held,
        const Built& built)
      : d(scene.MakeData()), query(MoveQuery(scene, arm, tool, held, built)) {}
  // The other arms alone, where `at` has them.
  World(const LayoutScene& scene, int arm, const std::string& tool, const std::string& held,
        const ArmsAt& at)
      : d(scene.MakeData()),
        query(scene, arm, scene.Moving(arm, tool, held), OthersOf(scene, arm, at)) {
    for (int o = 0; o < scene.ArmCount(); ++o) {
      if (o != arm) scene.SetPose(d.get(), o, PoseOf(at.poses[o]));
    }
    mj_kinematics(&scene.model(), d.get());
  }
  static std::vector<Obstacle> OthersOf(const LayoutScene& scene, int arm, const ArmsAt& at) {
    std::vector<Obstacle> out;
    for (int o = 0; o < scene.ArmCount(); ++o) {
      if (o == arm) continue;
      for (const MovingGeom& g : scene.Moving(o, at.tools[o], at.held[o])) {
        out.push_back({g.geom, 0u, 0u});
      }
    }
    return out;
  }
};

MotionWorld::MotionWorld(const LayoutScene& scene, int arm, const std::string& tool,
                         const std::string& held, const Built& built, double clearance_m,
                         const std::vector<ArmsAt>& instants)
    : scene_(scene), arm_(arm), clearance_m_(clearance_m) {
  worlds_.push_back(std::make_unique<World>(scene, arm, tool, held, built));
  for (const ArmsAt& at : instants) {
    worlds_.push_back(std::make_unique<World>(scene, arm, tool, held, at));
  }
}

MotionWorld::~MotionWorld() = default;

bool MotionWorld::Free(const Config& c) {
  for (const auto& w : worlds_) {
    scene_.SetPose(w->d.get(), arm_, PoseOf(c));
    w->query.Place(w->d.get());
    if (w->query.Closer(w->d.get(), clearance_m_)) return false;
  }
  return true;
}

// ----------------------------------------------------- PlanAgainstMotion

bool PlanAgainstMotion(const LayoutScene& scene, const ArmMotion& motion,
                       const PlanFigures& f, const std::vector<int>& budgets, int threads,
                       const std::vector<ArmsAt>& instants, MotionMove* move) {
  const double clear = f.clearance_m + f.plan_pad_m;
  MotionWorld world(scene, move->arm, move->tool, move->held, move->built, clear, instants);
  std::int64_t queries = 2;
  const bool debug = std::getenv("PLAN_DEBUG") != nullptr;
  if (!world.Free(move->from) || !world.Free(move->to)) {
    if (debug) {
      std::fprintf(stderr, "against motion step %d arm %d, %zu instants: %s not free\n", move->step,
                   move->arm, instants.size(), world.Free(move->from) ? "goal" : "start");
    }
    move->queries = queries;
    return false;
  }
  // As PlanOne (layout/layout_plan.cc): six coordinates when the track
  // stays, seven when it moves.
  const bool fixed = std::abs(move->from[6] - move->to[6]) <= 1e-12;
  const int dims = fixed ? 6 : 7;
  const double track = move->from[6];
  auto to_config = [dims, fixed, track](const Eigen::VectorXd& v) {
    Config c{};
    for (int j = 0; j < dims; ++j) c[j] = v[j];
    if (fixed) c[6] = track;
    return c;
  };
  const IsFree is_free = [&](const Eigen::VectorXd& v) {
    ++queries;
    return world.Free(to_config(v));
  };
  Eigen::VectorXd start(dims), goal(dims);
  for (int j = 0; j < dims; ++j) {
    start[j] = move->from[j];
    goal[j] = move->to[j];
  }
  RrtOptions ro;
  ro.try_direct_first = true;
  ro.edge_resolution = f.edge_resolution;
  ro.weights = motion.weights.head(dims);
  ro.max_seconds = 1e12;
  ro.seed = move->seed;
  const Eigen::VectorXd lower = motion.lower.head(dims), upper = motion.upper.head(dims);
  std::vector<RrtReport> reports;
  std::optional<JointPath> path =
      PlanRrtConnectBudgets(start, goal, lower, upper, is_free, ro, budgets, &reports);
  for (size_t k = 0; k + 1 < reports.size(); ++k) queries += reports[k].collision_queries;
  if (!path) {
    if (debug) {
      std::fprintf(stderr, "against motion step %d arm %d, %zu instants: not found\n", move->step,
                   move->arm, instants.size());
    }
    move->queries = queries;
    return false;
  }
  const int found_by =
      reports.empty() || reports.back().iterations == 0 ? 0 : budgets[reports.size() - 1];
  ShortenOptions so;
  so.max_iterations = f.shorten_tries;
  so.max_seconds = 1e12;
  so.edge_resolution = f.edge_resolution;
  so.weights = ro.weights;
  so.seed = move->seed;
  if (std::optional<JointPath> shortened = ShortenPath(*path, is_free, so)) path = shortened;
  auto configs = [&](const JointPath& p) {  // The ends exactly as asked.
    std::vector<Config> c;
    for (const Eigen::VectorXd& v : p) c.push_back(to_config(v));
    c.front() = move->from;
    c.back() = move->to;
    return c;
  };
  std::vector<std::vector<Config>> paths = {configs(*path)};
  std::vector<int> by = {found_by};
  if (f.path_tries > 1) {
    const MakeIsFree make_is_free = [&](std::int64_t* count) -> IsFree {
      auto w = std::make_shared<MotionWorld>(scene, move->arm, move->tool, move->held,
                                             move->built, clear, instants);
      return [w, count, to_config](const Eigen::VectorXd& v) {
        ++*count;
        return w->Free(to_config(v));
      };
    };
    for (PathTry& t : ExtraPathTries(f.path_tries, threads, start, goal, lower, upper, ro, so,
                                     budgets, make_is_free)) {
      queries += t.queries;
      if (!t.path) continue;
      paths.push_back(configs(*t.path));
      by.push_back(t.found_by);
    }
  }
  const int best = std::max(0, QuickestPath(paths, motion, f));
  move->path = paths[best];
  move->budget = by[best];
  move->queries = queries;
  if (debug) {
    std::fprintf(stderr, "against motion step %d arm %d, %zu instants: found, %.2f s, %lld queries\n",
                 move->step, move->arm, instants.size(), MoveDuration(move->path, motion, f),
                 static_cast<long long>(queries));
  }
  return true;
}

}  // namespace cell::layout
