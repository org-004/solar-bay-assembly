// The replay half of src/layout_plan.h: how an arm moves on a segment, the
// player that says where everything is at an instant, the distances at an
// instant and the verifier of a whole plan. The plan as a file is
// src/layout_plan_file.cc's.

#include "src/layout_plan.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <functional>
#include <map>
#include <set>
#include <tuple>
#include <utility>

#include "src/layout_bays.h"
#include "src/layout_clear_out.h"
#include "src/layout_plan_stages.h"
#include "src/layout_rail_magazine.h"
#include "src/layout_rover.h"
#include "src/path_timing.h"
#include "src/rrt.h"

namespace cell::layout {

namespace {

constexpr double kPi = 3.14159265358979323846;

std::string Fmt(const char* format, ...) __attribute__((format(printf, 1, 2)));
std::string Fmt(const char* format, ...) {
  char buffer[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

Eigen::VectorXd ToVector(const Config& c) {
  Eigen::VectorXd v(7);
  for (int j = 0; j < 7; ++j) v[j] = c[j];
  return v;
}

Config ToConfig(const Eigen::VectorXd& v) {
  Config c{};
  for (int j = 0; j < 7 && j < v.size(); ++j) c[j] = v[j];
  return c;
}

double PieceNorm(const Config& a, const Config& b) {
  double s = 0.0;
  for (int j = 0; j < 7; ++j) s += (b[j] - a[j]) * (b[j] - a[j]);
  return std::sqrt(s);
}

// The joint-space length of a path: the sum of its pieces' norms.
double PathLength(const std::vector<Config>& path) {
  double length = 0.0;
  for (size_t i = 1; i < path.size(); ++i) length += PieceNorm(path[i - 1], path[i]);
  return length;
}

// The point at `fraction` (0..1) of a path's joint-space length.
Config AlongPath(const std::vector<Config>& path, double fraction) {
  if (path.empty()) return {};
  const double total = PathLength(path);
  if (total <= 0.0 || fraction <= 0.0) return path.front();
  if (fraction >= 1.0) return path.back();
  double left = fraction * total;
  for (size_t i = 1; i < path.size(); ++i) {
    const double piece = PieceNorm(path[i - 1], path[i]);
    if (left <= piece && piece > 0.0) {
      const double a = left / piece;
      Config c{};
      for (int j = 0; j < 7; ++j) {
        c[j] = path[i - 1][j] + a * (path[i][j] - path[i - 1][j]);
      }
      return c;
    }
    left -= piece;
  }
  return path.back();
}

// The leg's law: the fraction of the leg's length at time u of 1.
double LegFraction(double u) {
  u = std::clamp(u, 0.0, 1.0);
  return u * u * (3.0 - 2.0 * u);
}

std::optional<Trajectory> TrajectoryOf(const std::vector<Config>& path,
                                       const ArmMotion& motion,
                                       const PlanFigures& f) {
  if (path.empty()) return std::nullopt;
  std::vector<Eigen::VectorXd> waypoints;
  waypoints.reserve(path.size());
  for (const Config& c : path) waypoints.push_back(ToVector(c));
  PathTimingOptions options;
  options.max_deviation = f.max_deviation;
  return Trajectory::Plan(waypoints, motion.limits, options);
}

bool AllEqual(const std::vector<Config>& path) {
  for (const Config& c : path) {
    if (c != path.front()) return false;
  }
  return true;
}

}  // namespace

ArmMotion MotionOf(const LayoutScene& scene, int arm, const PlanFigures& f) {
  const SceneArm& a = scene.arm(arm);
  ArmMotion m;
  m.limits.velocity.resize(7);
  m.limits.acceleration.resize(7);
  m.limits.jerk.resize(7);
  m.weights.resize(7);
  m.lower.resize(7);
  m.upper.resize(7);
  const std::string model = a.use ? a.use->model : std::string();
  static const std::array<double, 6> kKukaWeights = {4.5, 4.2, 3.0, 1.8, 1.8, 1.3};
  static const std::array<double, 6> kUrWeights = {1.8, 1.6, 1.0, 0.6, 0.5, 0.4};
  for (int j = 0; j < 6; ++j) {
    const double v = a.cat->joint_speed_deg_s[j] * kPi / 180.0;
    m.limits.velocity[j] = v;
    m.limits.acceleration[j] = v / f.to_full_speed_s;
    m.limits.jerk[j] = m.limits.acceleration[j] / f.jerk_rise_s;
    if (model == "kr210_r2700_2") {
      m.weights[j] = kKukaWeights[j];
    } else if (model == "ur10e") {
      m.weights[j] = kUrWeights[j];
    } else {
      m.weights[j] = j < 3 ? a.cat->reach_m : 0.5 * a.cat->reach_m;
    }
    m.lower[j] = a.lo[j];
    m.upper[j] = a.hi[j];
  }
  const bool track = a.use && a.use->track.has_value();
  const double tv = track ? a.use->track->speed : 1.0;
  const double ta = track ? a.use->track->accel : tv / f.to_full_speed_s;
  m.limits.velocity[6] = tv;
  m.limits.acceleration[6] = ta;
  m.limits.jerk[6] = ta / f.jerk_rise_s;
  m.weights[6] = 1.0;
  m.lower[6] = track ? a.use->track->lo : 0.0;
  m.upper[6] = track ? a.use->track->hi : 0.0;
  return m;
}

double MoveDuration(const std::vector<Config>& path, const ArmMotion& motion,
                    const PlanFigures& f) {
  if (path.empty()) return -1.0;
  if (AllEqual(path)) return 0.0;
  const std::optional<Trajectory> t = TrajectoryOf(path, motion, f);
  if (!t) return -1.0;
  return t->duration();
}

int QuickestPath(const std::vector<std::vector<Config>>& paths, const ArmMotion& motion,
                 const PlanFigures& f) {
  int best = -1;
  double best_s = 0.0;
  for (size_t i = 0; i < paths.size(); ++i) {
    const double s = MoveDuration(paths[i], motion, f);
    if (s < 0.0) continue;
    if (best < 0 || s < best_s) {
      best = static_cast<int>(i);
      best_s = s;
    }
  }
  return best;
}

namespace {

double LegAt(const std::vector<Config>& path, double length_m, const ArmMotion& motion,
             double speed, double accel) {
  if (path.empty() || !(length_m >= 0.0)) return -1.0;
  if (length_m == 0.0) return 0.0;
  double t = std::max(1.5 * length_m / speed, std::sqrt(6.0 * length_m / accel));
  const double total = PathLength(path);
  if (total > 0.0) {
    for (size_t i = 1; i < path.size(); ++i) {
      const double share = PieceNorm(path[i - 1], path[i]) / total;
      if (share <= 0.0) continue;
      for (int j = 0; j < 7; ++j) {
        const double change = std::abs(path[i][j] - path[i - 1][j]);
        t = std::max(t, 1.5 * change / (share * motion.limits.velocity[j]));
      }
    }
  }
  return t;
}

}  // namespace

double LegDuration(const std::vector<Config>& path, double length_m,
                   const ArmMotion& motion, const PlanFigures& f) {
  return LegAt(path, length_m, motion, f.leg_speed, f.leg_accel);
}

double RetreatDuration(const std::vector<Config>& path, double length_m,
                       const ArmMotion& motion, const PlanFigures& f) {
  return LegAt(path, length_m, motion, f.retreat_speed, f.retreat_accel);
}

Config ConfigAt(const Segment& segment, const ArmMotion& motion,
                const PlanFigures& f, double t) {
  if (segment.path.empty()) return {};
  if (segment.kind == "move") {
    const std::optional<Trajectory> traj = TrajectoryOf(segment.path, motion, f);
    if (!traj) return t >= segment.t1 ? segment.path.back() : segment.path.front();
    return ToConfig(traj->At(std::max(0.0, t - segment.t0) / segment.time_scale).position);
  }
  if (segment.kind == "approach" || segment.kind == "retreat") {
    const double span = segment.t1 - segment.t0;
    if (t >= segment.t1) return segment.path.back();
    if (span <= 0.0 || t <= segment.t0) return segment.path.front();
    return AlongPath(segment.path, LegFraction((t - segment.t0) / span));
  }
  return segment.path.front();
}

// ----------------------------------------------------------------- player

struct PlanPlayer::Cache {
  std::vector<int> plan_arm;  // For each arm of the scene, its ArmPlan or -1.
  // For each ArmPlan, one trajectory per segment (set for moves only).
  std::vector<std::vector<std::optional<Trajectory>>> trajectories;
  std::vector<StepInBay> all;  // Every step of every bay (src/layout_bays.h).
  std::map<int, const StepInBay*> steps;
  // When each part is set or taken (the end of its work segment), and in
  // which bay; a take's point is the pallet's.
  struct Part {
    double t = 0.0;
    int index = 0, bay = 0;
  };
  std::vector<Part> rail_set, module_set, module_take, magazines;
  // Each bay's tube_in and bay_out.
  std::vector<const BayEvent*> tube_in, bay_out;
  int takes = 0;
  double duration = 0.0;
};

namespace {

Config ConfigOn(const Segment& segment, const ArmMotion& motion,
                const PlanFigures& f, double t, const Trajectory* trajectory) {
  if (segment.path.empty()) return {};
  if (segment.kind == "move") {
    if (trajectory == nullptr) {
      return t >= segment.t1 ? segment.path.back() : segment.path.front();
    }
    return ToConfig(trajectory->At(std::max(0.0, t - segment.t0) / segment.time_scale).position);
  }
  return ConfigAt(segment, motion, f, t);
}

}  // namespace

PlanPlayer::PlanPlayer(const LayoutScene& scene, const CheckReport& report,
                       const Plan& plan)
    : scene_(scene), report_(report), plan_(plan) {
  auto cache = std::make_shared<Cache>();
  for (int i = 0; i < scene.ArmCount(); ++i) {
    motions_.push_back(MotionOf(scene, i, plan.figures));
    int found = -1;
    for (size_t k = 0; k < plan.arms.size(); ++k) {
      if (plan.arms[k].name == scene.arm(i).use->name) found = static_cast<int>(k);
    }
    cache->plan_arm.push_back(found);
  }
  cache->all = StepsOfBays(report, std::max(1, plan.bays));
  for (const StepInBay& s : cache->all) cache->steps[s.step.number] = &s;
  cache->trajectories.resize(plan.arms.size());
  for (size_t k = 0; k < plan.arms.size(); ++k) {
    const ArmPlan& ap = plan.arms[k];
    const int arm = scene.ArmIndex(ap.name);
    auto& list = cache->trajectories[k];
    list.resize(ap.segments.size());
    for (size_t g = 0; g < ap.segments.size(); ++g) {
      const Segment& seg = ap.segments[g];
      cache->duration = std::max(cache->duration, seg.t1);
      if (seg.kind == "move" && arm >= 0) {
        list[g] = TrajectoryOf(seg.path, motions_[arm], plan.figures);
      }
      if (seg.kind != "work") continue;
      auto it = cache->steps.find(seg.step);
      if (it == cache->steps.end()) continue;
      const BayStep& s = it->second->step;
      const Cache::Part part{seg.t1, s.index, it->second->bay};
      if (s.kind == "rail_set") cache->rail_set.push_back(part);
      if (s.kind == "module_set") cache->module_set.push_back(part);
      if (s.kind == "module_take") cache->module_take.push_back(part);
      if (s.kind == "pins_take") cache->magazines.push_back(part);
    }
  }
  for (const BayEvent& e : plan.events) {
    const size_t b = static_cast<size_t>(std::max(0, e.bay));
    if (cache->tube_in.size() <= b) cache->tube_in.resize(b + 1, nullptr);
    if (cache->bay_out.size() <= b) cache->bay_out.resize(b + 1, nullptr);
    if (e.kind == "tube_in") cache->tube_in[b] = &e;
    if (e.kind == "bay_out") cache->bay_out[b] = &e;
    cache->duration = std::max(cache->duration, e.t1);
  }
  cache->takes = PointCount(scene.layout(), "module_take");
  cache_ = cache;
}

double PlanPlayer::duration() const { return cache_->duration; }

WorldAt PlanPlayer::At(double t) const {
  const Cache& c = *cache_;
  WorldAt w;
  w.t = t;
  for (int i = 0; i < scene_.ArmCount(); ++i) {
    const SceneArm& sa = scene_.arm(i);
    ArmAt a;
    const int k = c.plan_arm[i];
    if (k < 0 || plan_.arms[k].segments.empty()) {
      for (int j = 0; j < 6; ++j) a.config[j] = sa.wait[j];
      a.config[6] = sa.wait_track;
      a.tool = sa.use->first_tool;
      w.arms.push_back(a);
      continue;
    }
    const std::vector<Segment>& segs = plan_.arms[k].segments;
    auto it = std::upper_bound(segs.begin(), segs.end(), t,
                               [](double v, const Segment& s) { return v < s.t0; });
    int g = static_cast<int>(it - segs.begin()) - 1;
    g = std::clamp(g, 0, static_cast<int>(segs.size()) - 1);
    const Segment& seg = segs[g];
    const std::optional<Trajectory>& traj = c.trajectories[k][g];
    a.config = ConfigOn(seg, motions_[i], plan_.figures, t, traj ? &*traj : nullptr);
    a.tool = seg.tool;
    a.held = seg.held;
    a.segment = g;
    a.kind = seg.kind;
    a.step = seg.step;
    w.arms.push_back(a);
  }
  // The bay in the holder or going out.
  const int bays = static_cast<int>(c.bay_out.size());
  while (w.bay + 1 < bays && c.bay_out[w.bay] != nullptr && t >= c.bay_out[w.bay]->t1) ++w.bay;
  const BayEvent* in = w.bay < static_cast<int>(c.tube_in.size()) ? c.tube_in[w.bay] : nullptr;
  const BayEvent* out = w.bay < bays ? c.bay_out[w.bay] : nullptr;
  for (const Cache::Part& p : c.rail_set) {
    if (t >= p.t && p.bay == w.bay) w.rails.push_back(p.index);
  }
  for (const Cache::Part& p : c.module_set) {
    if (t >= p.t && p.bay == w.bay) w.modules.push_back(p.index);
  }
  for (const Cache::Part& p : c.module_take) {
    if (t >= p.t) w.pallet_taken.push_back(p.index);
  }
  for (const Cache::Part& p : c.magazines) w.magazines_taken += t >= p.t && p.bay == w.bay;
  std::sort(w.rails.begin(), w.rails.end());
  std::sort(w.modules.begin(), w.modules.end());
  std::sort(w.pallet_taken.begin(), w.pallet_taken.end());
  w.tube = in == nullptr || t >= in->t0;
  for (const BayEvent& e : plan_.events) {
    if (e.bay == w.bay && t >= e.t0 && t < e.t1) w.event = e.kind;
  }
  const Layout& L = scene_.layout();
  const StagePlace place = StagePlaceAt(L, plan_.events, w.bay, t);
  w.stage = place.stage;
  w.stage_offset = place.offset;
  // On "rover_lane" the rover moves with the tube and the bay; before the
  // first tube_in it is where it drives back from (run 107).
  const bool rover = OnRoverLane(L);
  if (rover) w.rover_offset = RoverOffsetInTubeIn(L, 0.0);
  if (in != nullptr && t >= in->t0 && t < in->t1) {
    const double u = WayFraction(in->t0, in->t1 - in->t0, t);
    w.way_offset = WayOffsetAt(L.tube_in.path, TubeInPathFraction(L, u));
    if (rover) w.rover_offset = RoverOffsetInTubeIn(L, u);
  } else if (out != nullptr && t >= out->t0) {
    // The last bay stays where its way ends once it is out.
    w.event = "bay_out";
    w.way_offset = WayOffsetAt(L.bay_out.path,
                               BayOutPathFraction(L, WayFraction(out->t0, out->t1 - out->t0, t)));
    if (rover) w.rover_offset = w.stage_offset + w.way_offset;
  } else if (rover && w.tube) {
    w.rover_offset = w.stage_offset;
  }
  return w;
}

const BayStep* PlanPlayer::Step(int number) const {
  auto it = cache_->steps.find(number);
  return it == cache_->steps.end() ? nullptr : &it->second->step;
}

void PlanPlayer::SetPoses(const WorldAt& w, mjData* d) const {
  for (int i = 0; i < scene_.ArmCount() && i < static_cast<int>(w.arms.size()); ++i) {
    ArmPose p;
    for (int j = 0; j < 6; ++j) p.q[j] = w.arms[i].config[j];
    p.track = w.arms[i].config[6];
    scene_.SetPose(d, i, p);
  }
}

Built PlanPlayer::BuiltAt(const WorldAt& w) const {
  Built b;
  b.rails = w.rails;
  b.modules = w.modules;
  b.on_pallets = std::max(0, cache_->takes - static_cast<int>(w.pallet_taken.size()));
  return b;
}

// -------------------------------------------------------------- distances

namespace {

void Merge(DesignPairs* into, const DesignPairs& p) {
  into->held_skip.insert(p.held_skip.begin(), p.held_skip.end());
  into->held_near.insert(p.held_near.begin(), p.held_near.end());
  into->last_near.insert(p.last_near.begin(), p.last_near.end());
  into->tool_near.insert(p.tool_near.begin(), p.tool_near.end());
}

// Measures the cell at instants, keeping the moving sets and the obstacle
// lists while nothing they depend on changes.
// R21 (run 029): the wait segs[g] stands at the pose of the work just
// before it and just after it, between two work steps at one pose (the
// locate, pin and swage of one hole): it is part of that work.
bool WaitAtItsWork(const std::vector<Segment>& segs, int g) {
  auto same = [](const Config& a, const Config& b) {
    double d = 0.0;
    for (size_t j = 0; j < a.size(); ++j) d = std::max(d, std::abs(a[j] - b[j]));
    return d <= 1e-6;
  };
  const int n = static_cast<int>(segs.size());
  if (g < 0 || g >= n || segs[g].kind != "wait" || segs[g].path.empty()) return false;
  int before = g - 1;
  while (before >= 0 && segs[before].kind == "wait") --before;
  int after = g + 1;
  while (after < n && segs[after].kind == "wait") ++after;
  return before >= 0 && after < n && segs[before].kind == "work" &&
         segs[after].kind == "work" && !segs[before].path.empty() &&
         !segs[after].path.empty() && same(segs[before].path.back(), segs[g].path.front()) &&
         same(segs[after].path.front(), segs[g].path.back());
}

class Measurer {
 public:
  Measurer(const LayoutScene& scene, const PlanPlayer& player)
      : scene_(scene), player_(player), arms_(scene.ArmCount()) {
    const LayoutHandles& H = scene.handles();
    way_geoms_.insert(H.tube_geoms.begin(), H.tube_geoms.end());
    for (const auto& r : H.rail_geoms) way_geoms_.insert(r.begin(), r.end());
    for (const auto& m : H.module_geoms) way_geoms_.insert(m.begin(), m.end());
  }

  std::vector<Closest> Measure(const WorldAt& w, mjData* d, std::int64_t* queries,
                               const std::function<void(mjData*)>& adjust = {}) {
    player_.SetPoses(w, d);
    mj_kinematics(&scene_.model(), d);
    if (adjust) adjust(d);
    const int n = scene_.ArmCount();
    std::vector<Closest> out;
    const Built built = player_.BuiltAt(w);
    const bool way = w.event == "tube_in" || w.event == "bay_out" || w.event == "transfer";
    // Along a way an arm at its wait pose is the checker's ways rows' to
    // hold, and the tube and the bay are left out; an arm that is not (an
    // early step, R10) is measured against them where they are on the way.
    bool along = false;
    for (int i = 0; i < n; ++i) {
      const ArmAt& a = w.arms[i];
      ArmCache& c = arms_[i];
      const SceneArm& sa = scene_.arm(i);
      bool at_wait = a.kind == "wait" && std::abs(a.config[6] - sa.wait_track) <= 1e-6;
      for (int j = 0; j < 6; ++j) at_wait = at_wait && std::abs(a.config[j] - sa.wait[j]) <= 1e-6;
      const bool against = way && !at_wait;
      along = along || against;
      std::string key = std::to_string(a.segment) + "|" + a.tool + "|" + a.held + "|" +
                        std::to_string(a.step) + "|" + a.kind + "|" +
                        std::to_string(built.rails.size()) + "|" +
                        std::to_string(built.modules.size()) + "|" +
                        std::to_string(built.on_pallets) + "|" + (way ? "w" : "") +
                        (against ? "a" : "");
      ObstacleOptions options;
      options.other_arms = false;
      for (int k = 0; k < n; ++k) {
        if (k == i) continue;
        options.tools[k] = w.arms[k].tool;
        key += "|" + w.arms[k].tool;
      }
      if (key != c.key) {
        c.key = key;
        c.moving = scene_.Moving(i, a.tool, a.held);
        c.obstacles = scene_.Obstacles(i, a.tool, built, PairsOf(i, a), options);
        if (way && !against) {
          std::vector<Obstacle> kept;
          for (const Obstacle& o : c.obstacles) {
            if (!way_geoms_.count(o.geom)) kept.push_back(o);
          }
          c.obstacles = kept;
        }
        c.plain = c.obstacles;
        for (Obstacle& o : c.plain) o.near = 0;
        c.as_obstacle.clear();
        for (const MovingGeom& g : c.moving) c.as_obstacle.push_back({g.geom, 0u, 0u});
      }
    }
    // The tube and the bay at their stage's place, and on their way.
    const Eigen::Vector3d shift =
        w.stage_offset + (along ? w.way_offset : Eigen::Vector3d::Zero().eval());
    if (shift != Eigen::Vector3d::Zero()) {
      for (int g : way_geoms_) {
        for (int k = 0; k < 3; ++k) d->geom_xpos[3 * g + k] += shift[k];
      }
    }
    // The rover where it is (run 107): with the tube at every stage, on
    // the ways and driving back between bays.
    if (w.rover_offset != Eigen::Vector3d::Zero()) {
      for (int g : scene_.handles().holder_geoms) {
        for (int k = 0; k < 3; ++k) d->geom_xpos[3 * g + k] += w.rover_offset[k];
      }
    }
    for (int i = 0; i < n; ++i) {
      ArmCache& c = arms_[i];
      Nearest nearest = scene_.LeastDistance(d, c.moving, c.obstacles);
      ++*queries;
      if (nearest.near) {
        out.push_back(ClosestOf(nearest, w, i, -1, true));
        nearest = scene_.LeastDistance(d, c.moving, c.plain);
        ++*queries;
      }
      out.push_back(ClosestOf(nearest, w, i, -1, false));
    }
    for (int i = 0; i < n; ++i) {
      for (int k = i + 1; k < n; ++k) {
        const Nearest nearest =
            scene_.LeastDistance(d, arms_[i].moving, arms_[k].as_obstacle);
        ++*queries;
        out.push_back(ClosestOf(nearest, w, i, k, false));
      }
    }
    return out;
  }

 private:
  struct ArmCache {
    std::string key = "none";
    std::vector<MovingGeom> moving;
    std::vector<Obstacle> obstacles, plain, as_obstacle;
  };

  Closest ClosestOf(const Nearest& nearest, const WorldAt& w, int arm, int other,
                    bool by_design) const {
    Closest c;
    c.distance = nearest.distance;
    c.t = w.t;
    c.step = w.arms[arm].step;
    c.arm = scene_.arm(arm).use->name;
    c.a = scene_.GeomName(nearest.moving);
    c.b = scene_.GeomName(nearest.obstacle);
    if (other >= 0) c.other_arm = scene_.arm(other).use->name;
    c.by_design = by_design;
    return c;
  }

  bool WaitAtWork(int i, int g) const {
    const std::string name = scene_.arm(i).use->name;
    for (const ArmPlan& a : player_.plan().arms) {
      if (a.name == name) return WaitAtItsWork(a.segments, g);
    }
    return false;
  }

  // The pairs near by design of arm i as it stands in a (a wait at its work,
  // WaitAtWork, has the work's).
  DesignPairs PairsOf(int i, const ArmAt& a) {
    DesignPairs pairs;
    const bool at_work = a.kind == "wait" && WaitAtWork(i, a.segment);
    if (a.kind != "approach" && a.kind != "retreat" && a.kind != "work" && !at_work) {
      return pairs;
    }
    // A later bay's step is bay 0's, but for a take at its own pallet point
    // (src/layout_bays.h): a take's pairs are the pallet's only.
    const BayStep* step = player_.Step(a.step);
    if (step == nullptr) return pairs;
    const BayStep& s = *step;
    if (s.index < 0) return pairs;
    auto pit = points_.find(s.kind);
    if (pit == points_.end()) {
      pit = points_.emplace(s.kind, WorkPoints(scene_.layout(), s.kind)).first;
    }
    if (s.index >= static_cast<int>(pit->second.size())) return pairs;
    const WorkPoint& p = pit->second[s.index];
    if (a.kind == "approach") return scene_.AtWorkPoint(p, Leg::kApproach).pairs;
    if (a.kind == "retreat") return scene_.AtWorkPoint(p, Leg::kRetreat).pairs;
    for (Leg leg : {Leg::kWork, Leg::kApproach, Leg::kRetreat}) {
      Merge(&pairs, scene_.AtWorkPoint(p, leg).pairs);
    }
    return pairs;
  }

  const LayoutScene& scene_;
  const PlanPlayer& player_;
  std::vector<ArmCache> arms_;
  std::map<std::string, std::vector<WorkPoint>> points_;
  std::set<int> way_geoms_;
};

}  // namespace

std::vector<Closest> InstantDistances(const LayoutScene& scene,
                                      const CheckReport& /*report*/,
                                      const PlanPlayer& player,
                                      const WorldAt& w, mjData* d,
                                      const std::function<void(mjData*)>& adjust) {
  Measurer m(scene, player);
  std::int64_t queries = 0;
  return m.Measure(w, d, &queries, adjust);
}

// ----------------------------------------------------------------- verify

namespace {

constexpr double kSameConfig = 1e-6;
constexpr double kInRange = 1e-9;

std::string StepName(const BayStep* s, int number) {
  if (s == nullptr) return Fmt("step %d", number);
  return Fmt("step %d (%s)", number, s->what.c_str());
}

double MaxDiff(const Config& a, const Config& b) {
  double m = 0.0;
  for (int j = 0; j < 7; ++j) m = std::max(m, std::abs(a[j] - b[j]));
  return m;
}

Config FromDeg(const std::array<double, 6>& deg, double track) {
  Config c{};
  for (int j = 0; j < 6; ++j) c[j] = deg[j] * kPi / 180.0;
  c[6] = track;
  return c;
}

Config FromRad(const std::array<double, 6>& rad, double track) {
  Config c{};
  for (int j = 0; j < 6; ++j) c[j] = rad[j];
  c[6] = track;
  return c;
}

Config SegmentStart(const Segment& s) { return s.path.front(); }
Config SegmentEnd(const Segment& s) {
  if (s.kind == "move" || s.kind == "approach" || s.kind == "retreat") return s.path.back();
  return s.path.front();
}

// A pose the steps give, to compare a stored configuration with.
struct PoseRef {
  std::string what;           // "the approach pose of module_set 3"
  Config c{};
  bool joints_only = false;   // The tool-change pose: the track is the stored one's.
  bool wait = false;          // Compared in joints and track.
  bool set = false;
};

class Verifier {
 public:
  Verifier(const Layout& layout, const Plan& plan, const CheckReport& report,
           const std::vector<std::unique_ptr<LayoutScene>>& scenes, const PlanPlayer& player,
           const VerifyOptions& options, VerifyReport* r)
      : L_(layout), plan_(plan), report_(report), scenes_(scenes), scene_(*scenes.front()),
        player_(player), o_(options), r_(r),
        f_(plan.figures), data_(scene_.MakeData()),
        n_(static_cast<int>(report.steps.size())), bays_(std::max(1, plan.bays)),
        all_(StepsOfBays(report, bays_)), events_(bays_) {
    for (const StepInBay& s : all_) steps_[s.step.number] = &s.step;
    for (const SolvedPoint& p : report.points) points_[{p.kind, p.index}] = &p;
    for (const BayEvent& e : plan.events) {
      if (e.bay >= 0 && e.bay < bays_) {
        events_[e.bay][e.kind] = &e;
      } else {
        Fault(Fmt("the event %s is of bay %d; the plan has %d bays", e.kind.c_str(), e.bay,
                  bays_));
      }
    }
  }

  void Fault(const std::string& s) { r_->faults.push_back(s); }

  void Run() {
    for (int b = 0; b < bays_; ++b) Events(b);
    const BayEvent* last = Event(bays_ - 1, "bay_out");
    bay_end_ = 0.0;
    if (last != nullptr) {
      bay_end_ = last->t1;
    } else {
      for (const ArmPlan& a : plan_.arms) {
        if (!a.segments.empty()) bay_end_ = std::max(bay_end_, a.segments.back().t1);
      }
    }
    for (int i = 0; i < scene_.ArmCount(); ++i) CheckArm(i);
    if (L_.bay_out_when_clear) {
      for (int b = 0; b < bays_; ++b) ClearOut(b);
    }
    // Run 053: where the ways do not share their zone, the next tube may come
    // in while the bay before goes out and an arm still finishes its work.
    if (!WaysShareZone(L_)) {
      for (int b = 1; b < bays_; ++b) TubeComingIn(b);
    }
    // Run 059: with first_bay_early an arm may do an early step through bay
    // 0's tube_in, held apart from the tube so.
    if (L_.first_bay_early) TubeComingIn(0);
    StepsAndPhases();
    for (int b = 0; b < bays_; ++b) Order(b);
    for (const std::string& f : BetweenBays(scene_, plan_, report_, o_.time_tolerance_s,
                                            o_.tolerance_m)) {
      Fault(f);
    }
    for (const std::string& f : StagedFaults(scene_, report_, plan_, o_)) Fault(f);
  }

  double bay_end() const { return bay_end_; }

 private:
  const BayStep* Step(int number) const {
    auto it = steps_.find(number);
    return it == steps_.end() ? nullptr : it->second;
  }
  const SolvedPoint* Point(const BayStep& s) const {
    auto it = points_.find({s.kind, s.index});
    return it == points_.end() ? nullptr : it->second;
  }
  std::string Arm(int i) const { return scene_.arm(i).use->name; }
  const BayEvent* Event(int bay, const std::string& kind) const {
    if (bay < 0 || bay >= bays_) return nullptr;
    auto it = events_[bay].find(kind);
    return it == events_[bay].end() ? nullptr : it->second;
  }
  // bay_out_when_clear (src/layout_clear_out.h): through bay b's bay_out
  // every arm that does not stand at its wait pose stays clearance_m (less
  // the tolerance) from the bay on its way, sampled as the planner samples.
  void ClearOut(int b) {
    const BayEvent* out = Event(b, "bay_out");
    if (out == nullptr || !(f_.sample_s > 0.0)) return;
    double cached_t = -1.0;
    WorldAt w;
    auto at = [&](int i, double t) {
      if (t != cached_t) {
        w = player_.At(t);
        cached_t = t;
      }
      ArmInstant x;
      if (i >= static_cast<int>(w.arms.size())) {
        x.at_wait = true;
        return x;
      }
      const ArmAt& a = w.arms[i];
      const SceneArm& sa = scene_.arm(i);
      x.config = a.config;
      x.tool = a.tool;
      x.held = a.held;
      bool still = a.kind == "wait" && std::abs(a.config[6] - sa.wait_track) <= 1e-6;
      for (int j = 0; j < 6; ++j) still = still && std::abs(a.config[j] - sa.wait[j]) <= 1e-6;
      x.at_wait = still;
      return x;
    };
    DataPtr d = scene_.MakeData();
    const ArmsPassing p =
        ArmsPassBay(scene_, d.get(), out->t0, out->t1 - out->t0, out->t1, f_.sample_s,
                    f_.clearance_m - o_.tolerance_m, at, false, kSceneFar);
    r_->bay_out_least_m = std::min(r_->bay_out_least_m, p.least_m);
    if (!p.clear) {
      Fault(Of(b) + Fmt("bay_out (%.3f to %.3f s) starts while an arm is too close: %s, below "
                        "%.4f m",
                        out->t0, out->t1, ArmsPassingText(scene_, p).c_str(), f_.clearance_m));
    }
  }

  // Run 053 (R3), where the ways do not share their zone: through bay b's
  // tube_in every arm that does not stand at its wait pose (an arm still
  // ending its work of bay b-1 while bay b-1 goes out, or an early step,
  // R10) stays clearance_m (less the tolerance) from the tube coming in,
  // where it is on its way, sampled as TubePassesBay samples: from the
  // tube_in's start in steps of sample_s and at the plan clock's k sample_s.
  // An arm at its wait pose is the checker's ways rows' to hold apart.
  void TubeComingIn(int b) {
    const BayEvent* in = Event(b, "tube_in");
    if (in == nullptr || !(f_.sample_s > 0.0) || !(in->t1 > in->t0)) return;
    std::vector<double> times;
    for (int k = 0; in->t0 + k * f_.sample_s < in->t1; ++k) times.push_back(in->t0 + k * f_.sample_s);
    for (long k = static_cast<long>(std::ceil(in->t0 / f_.sample_s)); k * f_.sample_s < in->t1;
         ++k) {
      times.push_back(static_cast<double>(k) * f_.sample_s);
    }
    std::sort(times.begin(), times.end());
    const double limit = f_.clearance_m - o_.tolerance_m;
    const mjModel& m = scene_.model();
    DataPtr d = scene_.MakeData();
    std::map<std::tuple<int, std::string, std::string>, std::vector<MovingGeom>> sets;
    for (double t : times) {
      const WorldAt w = player_.At(t);
      const double u = WayFraction(in->t0, in->t1 - in->t0, t);
      for (int i = 0; i < scene_.ArmCount() && i < static_cast<int>(w.arms.size()); ++i) {
        const ArmAt& a = w.arms[i];
        const SceneArm& sa = scene_.arm(i);
        bool still = a.kind == "wait" && std::abs(a.config[6] - sa.wait_track) <= 1e-6;
        for (int j = 0; j < 6; ++j) still = still && std::abs(a.config[j] - sa.wait[j]) <= 1e-6;
        if (still) continue;
        ArmPose p;
        for (int j = 0; j < 6; ++j) p.q[j] = a.config[j];
        p.track = a.config[6];
        scene_.SetPose(d.get(), i, p);
        mj_kinematics(&m, d.get());
        auto key = std::make_tuple(i, a.tool, a.held);
        auto it = sets.find(key);
        if (it == sets.end()) it = sets.emplace(key, scene_.Moving(i, a.tool, a.held)).first;
        const Nearest n = AgainstTheTubeComingIn(scene_, d.get(), it->second, u, kSceneFar);
        r_->tube_in_least_m = std::min(r_->tube_in_least_m, n.distance);
        if (n.distance < limit) {
          Fault(Of(b) + Fmt("arm %s at %.2f s, its %s of %s, is too close to the tube coming in "
                            "(tube_in %.3f to %.3f s): %s to %s at %.4f m, below %.4f m",
                            Arm(i).c_str(), t, a.kind.c_str(),
                            StepName(Step(a.step), a.step).c_str(), in->t0, in->t1,
                            scene_.GeomName(n.moving).c_str(),
                            scene_.GeomName(n.obstacle).c_str(), n.distance, f_.clearance_m));
          return;
        }
      }
    }
  }

  // "" for a plan of one bay, so that its faults read as they always have.
  std::string Of(int bay) const { return bays_ > 1 ? Fmt("bay %d: ", bay) : ""; }

  void Events(int b) {
    const std::vector<std::pair<std::string, double>> want = {
        {"tube_in", L_.tube_in.time_s},
        {"clamp", L_.holder.clamp_s},
        {"release", L_.holder.release_s},
        {"bay_out", L_.bay_out.time_s}};
    for (const auto& [kind, seconds] : want) {
      const BayEvent* e = Event(b, kind);
      if (e == nullptr) {
        Fault(Of(b) + "the plan has no event " + kind);
        continue;
      }
      if (std::abs((e->t1 - e->t0) - seconds) > o_.time_tolerance_s) {
        Fault(Of(b) + Fmt("the event %s takes %.3f s from %.3f s, the layout gives %.3f s",
                          kind.c_str(), e->t1 - e->t0, e->t0, seconds));
      }
      const BayStep* s = Step(e->step);
      if (s == nullptr || s->kind != kind || BayOfStep(e->step, n_) != b) {
        Fault(Of(b) + Fmt("the event %s names step %d, which is not the bay's %s step",
                          kind.c_str(), e->step, kind.c_str()));
      }
    }
    const BayEvent* in = Event(b, "tube_in");
    if (b == 0 && in != nullptr && std::abs(in->t0) > o_.time_tolerance_s) {
      Fault(Fmt("tube_in starts at %.3f s, not at 0", in->t0));
    }
    auto follows = [&](const char* a, const char* c) {
      const BayEvent* x = Event(b, a);
      const BayEvent* y = Event(b, c);
      if (x == nullptr || y == nullptr) return;
      if (y->t0 < x->t1 - o_.time_tolerance_s) {
        Fault(Of(b) + Fmt("%s starts at %.3f s, before %s ends at %.3f s", c, y->t0, a, x->t1));
      }
    };
    follows("tube_in", "clamp");
    follows("clamp", "release");
    follows("release", "bay_out");
  }

  // Forward kinematics of the arm's working point with `tool` at `c`.
  void Frame(int arm, const std::string& tool, const Config& c, Eigen::Vector3d* pos,
             Eigen::Matrix3d* rot) {
    const SceneArm& a = scene_.arm(arm);
    ArmPose p;
    for (int j = 0; j < 6; ++j) p.q[j] = c[j];
    p.track = c[6];
    scene_.SetPose(data_.get(), arm, p);
    mj_kinematics(&scene_.model(), data_.get());
    int site = a.h->flange_site;
    if (!tool.empty()) {
      auto it = a.h->work_site.find(tool);
      if (it != a.h->work_site.end()) site = it->second;
    }
    const mjData* d = data_.get();
    *pos = Eigen::Vector3d(d->site_xpos[3 * site], d->site_xpos[3 * site + 1],
                           d->site_xpos[3 * site + 2]);
    for (int r = 0; r < 3; ++r) {
      for (int k = 0; k < 3; ++k) (*rot)(r, k) = d->site_xmat[9 * site + 3 * r + k];
    }
  }

  // Empty if `c` is at the pose, else how far off it is.
  std::string Off(int arm, const std::string& tool, const Config& c, const PoseRef& ref) {
    if (ref.wait) {
      double deg = 0.0;
      for (int j = 0; j < 6; ++j) deg = std::max(deg, std::abs(c[j] - ref.c[j]) * 180.0 / kPi);
      const double m = std::abs(c[6] - ref.c[6]);
      if (deg <= o_.pose_tolerance_deg && m <= o_.pose_tolerance_m) return "";
      return Fmt("a joint %.3f deg and the track %.4f m off %s", deg, m, ref.what.c_str());
    }
    Config want = ref.c;
    if (ref.joints_only) want[6] = c[6];
    Eigen::Vector3d p1, p2;
    Eigen::Matrix3d r1, r2;
    Frame(arm, tool, c, &p1, &r1);
    Frame(arm, tool, want, &p2, &r2);
    const double mm = (p1 - p2).norm();
    double deg = 0.0;
    for (int k = 0; k < 3; ++k) {
      const double dot = std::clamp(r1.col(k).dot(r2.col(k)), -1.0, 1.0);
      deg = std::max(deg, std::acos(dot) * 180.0 / kPi);
    }
    if (mm <= o_.pose_tolerance_m && deg <= o_.pose_tolerance_deg) return "";
    return Fmt("the working point %.2f mm and the axes %.3f deg off %s", mm * 1000.0,
               deg, ref.what.c_str());
  }

  void CheckPose(int arm, const Segment& s, const Config& c, const PoseRef& ref,
                 const char* end) {
    if (!ref.set) return;
    const std::string off = Off(arm, s.tool, c, ref);
    if (!off.empty()) {
      Fault(Fmt("arm %s, %s, the %s %s at %.3f s: %s", Arm(arm).c_str(),
                StepName(Step(s.step), s.step).c_str(), s.kind.c_str(), end,
                std::strcmp(end, "ends") == 0 ? s.t1 : s.t0, off.c_str()));
    }
  }

  PoseRef WaitPose(int arm) const {
    PoseRef p;
    p.what = "the wait pose";
    p.c = FromRad(scene_.arm(arm).wait, scene_.arm(arm).wait_track);
    p.wait = true;
    p.set = true;
    return p;
  }
  PoseRef ToolChangePose(int arm) const {
    PoseRef p;
    for (const SolvedToolChange& tc : report_.tool_changes) {
      if (tc.arm == Arm(arm)) {
        p.what = "the tool-change pose";
        p.c = FromDeg(tc.deg, 0.0);
        p.joints_only = true;
        p.set = true;
      }
    }
    return p;
  }
  static PoseRef PointPose(const SolvedPoint* p, const char* which) {
    PoseRef r;
    if (p == nullptr) return r;
    const std::string w = which;
    const std::array<double, 6>& deg =
        w == "work" ? p->work_deg : w == "approach" ? p->approach_deg : p->retreat_deg;
    r.what = "the " + w + " pose of " + p->item;
    r.c = FromDeg(deg, p->track);
    r.set = true;
    return r;
  }

  void CheckArm(int i) {
    const std::string name = Arm(i);
    const ArmPlan* ap = nullptr;
    for (const ArmPlan& a : plan_.arms) {
      if (a.name == name) ap = &a;
    }
    if (ap == nullptr) {
      Fault("arm " + name + " has no plan");
      return;
    }
    const std::vector<Segment>& segs = ap->segments;
    if (segs.empty()) {
      Fault("arm " + name + " has no segments");
      return;
    }
    const ArmMotion motion = MotionOf(scene_, i, f_);
    const double tol = o_.time_tolerance_s;
    // Coverage and continuity.
    for (size_t g = 0; g < segs.size(); ++g) {
      const Segment& s = segs[g];
      const std::string where =
          Fmt("arm %s, %s, its %s from %.3f s", name.c_str(),
              StepName(Step(s.step), s.step).c_str(), s.kind.c_str(), s.t0);
      if (s.path.empty()) {
        Fault(where + " has no configuration");
        continue;
      }
      if (s.t1 < s.t0 - tol) Fault(where + Fmt(" ends before it starts (%.3f s)", s.t1));
      if (g == 0 && std::abs(s.t0) > tol) Fault(where + " is the first and does not start at 0");
      if (g > 0) {
        const Segment& p = segs[g - 1];
        if (s.t0 > p.t1 + tol) {
          Fault(where + Fmt(" leaves a gap of %.3f s after the one before, which ends at %.3f s",
                            s.t0 - p.t1, p.t1));
        } else if (s.t0 < p.t1 - tol) {
          Fault(where + Fmt(" overlaps the one before, which ends at %.3f s", p.t1));
        }
        if (!p.path.empty() && MaxDiff(SegmentEnd(p), SegmentStart(s)) > kSameConfig) {
          Fault(where + Fmt(" does not start where the one before ended (%.6f off)",
                            MaxDiff(SegmentEnd(p), SegmentStart(s))));
        }
      }
      if (s.kind == "wait") {
        if (s.reason.empty()) Fault(where + " is a wait with no reason");
        // R21: an arm waits at its wait pose, where its last retreat ended,
        // or at the tool-change pose where it has just changed its tool, or
        // (run 029) at its work pose between two work steps there.
        int before = static_cast<int>(g) - 1;
        while (before >= 0 && segs[before].kind == "wait") --before;
        const bool after_retreat = before >= 0 && segs[before].kind == "retreat" &&
                                   !segs[before].path.empty() &&
                                   MaxDiff(segs[before].path.back(), s.path.front()) <= kSameConfig;
        const BayStep* by = before >= 0 ? Step(segs[before].step) : nullptr;
        const bool after_tool_change = before >= 0 && segs[before].kind == "work" &&
                                       by != nullptr && by->kind == "tool_change" &&
                                       !segs[before].path.empty() &&
                                       MaxDiff(segs[before].path.back(), s.path.front()) <= kSameConfig;
        if (!after_retreat && !after_tool_change && !WaitAtItsWork(segs, static_cast<int>(g)) &&
            !Off(i, s.tool, s.path.front(), WaitPose(i)).empty()) {
          Fault(where + " stands neither at the arm's wait pose, where a retreat just before "
                        "it ended, nor where a tool change just before it ended");
        }
        if (s.t1 - s.t0 > tol) {
          ++r_->waits;
          r_->wait_s += s.t1 - s.t0;
        }
      } else if (s.kind != "move" && s.kind != "approach" && s.kind != "work" &&
                 s.kind != "retreat") {
        Fault(where + " is of no known kind");
      }
      if (s.kind == "move") MoveBuilt(s, where);
      if (s.kind == "move" && o_.edges) Edges(i, s, motion, where);
      if (s.kind == "approach" || s.kind == "retreat") Leg(i, s, where);
    }
    if (std::abs(segs.back().t1 - bay_end_) > tol) {
      Fault(Fmt("arm %s ends at %.3f s, the bay at %.3f s", name.c_str(), segs.back().t1,
                bay_end_));
    }
    // The arm at its wait pose during each bay's tube_in, clamp and bay_out,
    // with its first tool during tube_in and bay_out.
    for (const BayEvent& e : plan_.events) {
      const std::string kind = e.kind;
      if (kind != "tube_in" && kind != "clamp" && kind != "bay_out") continue;
      // bay_out_when_clear: ClearOut measures the arms against the bay going
      // out in place of this rule.
      if (kind == "bay_out" && L_.bay_out_when_clear) continue;
      // Run 053: where the ways do not share their zone, an arm may still end
      // its work of an earlier bay during this bay's tube_in; TubeComingIn
      // holds it apart from the tube coming in in place of this rule.
      const bool ending = kind == "tube_in" && e.bay > 0 && !WaysShareZone(L_);
      const bool first = kind != "clamp";
      for (const Segment& s : segs) {
        if (s.path.empty() || s.t1 <= e.t0 + tol || s.t0 >= e.t1 - tol) continue;
        // R10: in a later bay, before its clamp ends, an arm may do a step
        // that touches neither the tube nor the bay, and wait after it.
        if (ending && BayOfStep(s.step, n_) < e.bay) continue;
        const BayStep* own = Step(s.step);
        const bool early_bay = e.bay > 0 || L_.first_bay_early.has_value();
        if (early_bay && kind != "bay_out" && own != nullptr && BayOfStep(s.step, n_) == e.bay &&
            (s.kind == "wait" || !TouchesTheBay(own->kind))) {
          continue;
        }
        const bool still = s.kind == "wait";
        const std::string off = Off(i, s.tool, s.path.front(), WaitPose(i));
        const bool tool_ok =
            !first || (s.tool == scene_.arm(i).use->first_tool && s.held.empty());
        if (!still || !off.empty() || !tool_ok) {
          Fault(Of(e.bay) +
                Fmt("arm %s is not at its wait pose%s during %s (%.3f to %.3f s): its %s "
                    "of %s from %.3f s%s",
                    name.c_str(), first ? " with its first tool" : "",
                    kind.c_str(), e.t0, e.t1, s.kind.c_str(),
                    StepName(Step(s.step), s.step).c_str(), s.t0,
                    off.empty() ? (tool_ok ? "" : (", with tool \"" + s.tool + "\" holding \"" +
                                                   s.held + "\"").c_str())
                                : (": " + off).c_str()));
          break;
        }
      }
    }
    Sequence(i, segs, motion);
  }

  // The world a move was planned in holds at least the bay as it is while
  // the move runs: every rail and module there at its end, and at least the
  // pallet modules there at its start.
  void MoveBuilt(const Segment& s, const std::string& where) {
    const Built at_end = player_.BuiltAt(player_.At(s.t1));
    const Built at_start = player_.BuiltAt(player_.At(s.t0));
    std::string missing;
    for (int k : at_end.rails) {
      if (std::find(s.built.rails.begin(), s.built.rails.end(), k) == s.built.rails.end()) {
        missing += Fmt(" rail %d", k);
      }
    }
    for (int k : at_end.modules) {
      if (std::find(s.built.modules.begin(), s.built.modules.end(), k) == s.built.modules.end()) {
        missing += Fmt(" module %d", k);
      }
    }
    if (s.built.on_pallets < at_start.on_pallets) {
      missing += Fmt(" %d pallet modules (it has %d)", at_start.on_pallets, s.built.on_pallets);
    }
    if (!missing.empty()) {
      Fault(where + " was planned in a bay without what is there while it runs:" + missing);
    }
  }

  // A leg's samples: on the straight line between its ends, the tool's axes
  // those of the work pose, at most 5.5 mm and 10 degrees of any joint apart.
  void Leg(int arm, const Segment& s, const std::string& where) {
    const size_t n = s.path.size();
    if (n < 2) return;
    std::vector<Eigen::Vector3d> pos(n);
    std::vector<Eigen::Matrix3d> rot(n);
    for (size_t k = 0; k < n; ++k) Frame(arm, s.tool, s.path[k], &pos[k], &rot[k]);
    const Eigen::Matrix3d& work = s.kind == "approach" ? rot[n - 1] : rot[0];
    const Eigen::Vector3d a = pos[0], b = pos[n - 1];
    const double length = (b - a).norm();
    for (size_t k = 0; k < n; ++k) {
      double off = (pos[k] - a).norm();
      if (length > 0.0) {
        const double u = std::clamp((pos[k] - a).dot(b - a) / (length * length), 0.0, 1.0);
        off = (pos[k] - (a + u * (b - a))).norm();
      }
      double deg = 0.0;
      for (int c = 0; c < 3; ++c) {
        deg = std::max(deg, std::acos(std::clamp(rot[k].col(c).dot(work.col(c)), -1.0, 1.0)) *
                                180.0 / kPi);
      }
      std::string why;
      if (off > o_.pose_tolerance_m) {
        why = Fmt("its working point is %.2f mm off the leg's straight line", off * 1000.0);
      } else if (deg > o_.pose_tolerance_deg) {
        why = Fmt("its tool's axes are %.3f deg off the work pose's", deg);
      } else if (k > 0 && (pos[k] - pos[k - 1]).norm() > 0.0055) {
        why = Fmt("its working point is %.2f mm from the sample before",
                  (pos[k] - pos[k - 1]).norm() * 1000.0);
      } else if (k > 0) {
        for (int j = 0; j < 6 && why.empty(); ++j) {
          const double turn = std::abs(s.path[k][j] - s.path[k - 1][j]) * 180.0 / kPi;
          if (turn > 10.0) why = Fmt("joint %d turns %.2f deg from the sample before", j + 1, turn);
        }
      }
      if (!why.empty()) {
        Fault(where + Fmt(": at sample %zu of %zu ", k, n) + why);
        return;
      }
    }
  }

  void Edges(int arm, const Segment& s, const ArmMotion& motion, const std::string& where) {
    for (size_t k = 0; k < s.path.size(); ++k) {
      for (int j = 0; j < 7; ++j) {
        if (s.path[k][j] < motion.lower[j] - kInRange ||
            s.path[k][j] > motion.upper[j] + kInRange) {
          Fault(where + Fmt(": waypoint %zu has %s %.6f outside %.6f .. %.6f", k,
                            j < 6 ? ("joint " + std::to_string(j + 1)).c_str() : "the track",
                            s.path[k][j], motion.lower[j], motion.upper[j]));
          return;
        }
      }
    }
    // In the scene of the step's stage, as the planner.
    const size_t k = Step(s.step) != nullptr ? StageIndexOf(L_, *Step(s.step)) : 0;
    const LayoutScene& sc = *scenes_[k];
    if (k > 0 && stage_data_.size() <= k) stage_data_.resize(scenes_.size());
    if (k > 0 && !stage_data_[k]) stage_data_[k] = sc.MakeData();
    const MoveWorld world(sc, arm, s.tool, s.held, s.built, f_.clearance_m - o_.tolerance_m);
    mjData* d = k > 0 ? stage_data_[k].get() : data_.get();
    // As the planner: the other arms stand at their wait poses, whatever
    // this data was used for before.
    sc.AllAtWait(d);
    std::int64_t queries = 0;
    const IsFree is_free = [&](const Eigen::VectorXd& v) {
      return world.Free(d, ToConfig(v));
    };
    ++queries;
    if (!is_free(ToVector(s.path.front()))) {
      const Nearest n = world.Least(d, s.path.front(), kSceneFar);
      Fault(where + Fmt(": its first waypoint is not free: %s at %.4f m", sc.PairText(n).c_str(),
                        n.distance));
      r_->queries += queries;
      return;
    }
    for (size_t k = 1; k < s.path.size(); ++k) {
      if (!EdgeIsFree(ToVector(s.path[k - 1]), ToVector(s.path[k]), is_free,
                      f_.edge_resolution, motion.weights, EdgeOrder::kBisection,
                      &queries)) {
        Fault(where + Fmt(": the edge from waypoint %zu to %zu is not free by R16's test", k - 1,
                          k));
        break;
      }
    }
    r_->queries += queries;
  }

  // The segments of the arm against the bay's steps of the arm.
  void Sequence(int i, const std::vector<Segment>& segs, const ArmMotion& motion) {
    const std::string name = Arm(i);
    const SceneArm& sa = scene_.arm(i);
    std::vector<const BayStep*> mine;  // Bay by bay.
    for (const StepInBay& s : all_) {
      if (s.step.arm == name) mine.push_back(&s.step);
    }
    auto bay_of = [&](size_t k) { return BayOfStep(mine[k]->number, n_); };
    // Groups of the non-wait segments by step.
    struct Group {
      int step = 0;
      std::vector<int> segs;
    };
    std::vector<Group> groups;
    for (size_t g = 0; g < segs.size(); ++g) {
      if (segs[g].kind == "wait") continue;
      if (groups.empty() || groups.back().step != segs[g].step) groups.push_back({segs[g].step, {}});
      groups.back().segs.push_back(static_cast<int>(g));
    }
    size_t next = 0;  // Into `mine`.
    std::string tool = sa.use->first_tool;
    std::string held;
    int rails_left = 0;  // In its rail magazine.
    PoseRef at = WaitPose(i);
    std::map<int, int> group_of;  // Step number to group.
    for (size_t gi = 0; gi < groups.size(); ++gi) {
      const Group& grp = groups[gi];
      const BayStep* step = Step(grp.step);
      const Segment& first = segs[grp.segs.front()];
      if (step == nullptr || step->arm != name) {
        Fault(Fmt("arm %s has segments for step %d from %.3f s, which is not a step of this arm",
                  name.c_str(), grp.step, first.t0));
        continue;
      }
      if (group_of.count(grp.step)) {
        Fault(Fmt("arm %s: the segments of %s are not together (again from %.3f s)",
                  name.c_str(), StepName(step, grp.step).c_str(), first.t0));
        continue;
      }
      group_of[grp.step] = static_cast<int>(gi);
      // In the order of the bay's steps.
      size_t found = next;
      while (found < mine.size() && mine[found]->number != grp.step) ++found;
      if (found == mine.size()) {
        Fault(Fmt("arm %s does %s at %.3f s out of the order of the bay's steps", name.c_str(),
                  StepName(step, grp.step).c_str(), first.t0));
        // Its time still counts for R21's order of the steps.
        times_[grp.step] = {grp.step, step->what, name, first.t0, segs[grp.segs.back()].t1};
        continue;
      }
      for (size_t k = next; k < found; ++k) {
        Fault(Fmt("arm %s leaves out %s (before %s at %.3f s)", name.c_str(),
                  StepName(mine[k], mine[k]->number).c_str(),
                  StepName(step, grp.step).c_str(), first.t0));
      }
      next = found + 1;
      // The waits before the group: what the arm has and holds.
      for (int g = grp.segs.front() - 1; g >= 0 && segs[g].kind == "wait"; --g) {
        WaitHas(i, segs[g], tool, held);
      }
      // Parking is allowed directly after the arm's last step of phase
      // "rails", for an arm that does not lead the phase.
      bool park = false;
      if (found > 0 && mine[found - 1]->phase == "rails" && bay_of(found - 1) == bay_of(found)) {
        park = true;
        for (size_t k = found; k < mine.size() && bay_of(k) == bay_of(found); ++k) {
          if (mine[k]->phase == "rails") park = false;
        }
        const Work* lead = FindWork(L_, "rail_set");
        if (lead != nullptr && lead->arm == name) park = false;
      }
      // Staged work: an arm parks after its magazine take.
      park = park || (L_.staging && found > 0 && mine[found - 1]->kind == "pins_take" &&
                      bay_of(found - 1) == bay_of(found));
      const bool last = found + 1 == mine.size() || bay_of(found + 1) != bay_of(found);
      // A rail magazine (src/layout_rail_magazine.h): a take loads it, a set
      // uses a rail, and after a set's retreat the next rail is held.
      if (RailsPerTake(L_) > 1 && step->kind == "rail_take") {
        rails_left = RailsLoadedAt(L_, step->index);
      } else if (RailsPerTake(L_) > 1 && step->kind == "rail_set") {
        if (rails_left <= 0) {
          Fault(Fmt("arm %s, %s at %.3f s: its rail magazine is empty: it sets more rails than "
                    "the magazine holds (%d) since its last take",
                    name.c_str(), StepName(step, grp.step).c_str(), first.t0,
                    RailsPerTake(L_)));
        } else if (held.empty()) {
          held = "rail";
        }
        --rails_left;
      }
      StepSegments(i, *step, last, park, segs, grp.segs, motion, &tool, &held, &at);
    }
    for (size_t k = next; k < mine.size(); ++k) {
      Fault(Fmt("arm %s leaves out %s", name.c_str(), StepName(mine[k], mine[k]->number).c_str()));
    }
    for (int g = static_cast<int>(segs.size()) - 1; g >= 0 && segs[g].kind == "wait"; --g) {
      WaitHas(i, segs[g], tool, held);
    }
  }

  void WaitHas(int i, const Segment& s, const std::string& tool, const std::string& held) {
    if (s.tool != tool || s.held != held) {
      Fault(Fmt("arm %s, the wait of %s from %.3f s has tool \"%s\" holding \"%s\"; the steps "
                "give tool \"%s\" holding \"%s\"",
                Arm(i).c_str(), StepName(Step(s.step), s.step).c_str(), s.t0, s.tool.c_str(),
                s.held.c_str(), tool.c_str(), held.c_str()));
    }
  }

  void Timing(int i, const Segment& s, double want, const char* what) {
    if (want < 0.0) {
      Fault(Fmt("arm %s, %s: its %s from %.3f s cannot be timed", Arm(i).c_str(),
                StepName(Step(s.step), s.step).c_str(), s.kind.c_str(), s.t0));
      return;
    }
    if (std::abs((s.t1 - s.t0) - want) > o_.time_tolerance_s) {
      Fault(Fmt("arm %s, %s: its %s from %.3f s takes %.4f s, %s gives %.4f s", Arm(i).c_str(),
                StepName(Step(s.step), s.step).c_str(), s.kind.c_str(), s.t0, s.t1 - s.t0, what,
                want));
    }
  }

  // A move's duration at its time scale (src/layout_torque.h): at least 1,
  // and other than 1 only in a plan made with a torque_limit_scale.
  double ScaledDuration(int i, const Segment& s, const ArmMotion& motion) {
    const double d = MoveDuration(s.path, motion, f_);
    if (!(s.time_scale >= 1.0) || (s.time_scale != 1.0 && f_.torque_limit_scale == 0.0)) {
      Fault(Fmt("arm %s, %s: its move from %.3f s has time_scale %g, which %s",
                Arm(i).c_str(), StepName(Step(s.step), s.step).c_str(), s.t0, s.time_scale,
                s.time_scale < 1.0 ? "is below 1" : "a plan without torque_limit_scale cannot have"));
    }
    return d < 0.0 ? d : d * s.time_scale;
  }

  // `last`: the arm's last step of the bay. After its last tool change an
  // arm goes back to its wait pose, so that it stands there when the bay
  // goes out: that move is the tool change's.
  void StepSegments(int i, const BayStep& step, bool last, bool park,
                    const std::vector<Segment>& segs,
                    const std::vector<int>& idx, const ArmMotion& motion, std::string* tool,
                    std::string* held, PoseRef* at) {
    const std::string name = Arm(i);
    const std::string label = StepName(&step, step.number);
    // Parking: a step may begin with a move to the wait pose (and a wait,
    // which is not in `idx`) before the move to its goal.
    size_t own = 0;
    if (idx.size() >= 2 && segs[idx[0]].kind == "move" && segs[idx[1]].kind == "move") {
      const Segment& s = segs[idx[0]];
      if (!park) {
        Fault(Fmt("arm %s, %s: it parks at its wait pose from %.3f s, which only an arm that "
                  "follows the rails' leader may do, after its last step of the rails",
                  name.c_str(), label.c_str(), s.t0));
      }
      if (s.tool != *tool || s.held != *held) {
        Fault(Fmt("arm %s, %s: its move to park from %.3f s has tool \"%s\" holding \"%s\"; "
                  "the step gives tool \"%s\" holding \"%s\"",
                  name.c_str(), label.c_str(), s.t0, s.tool.c_str(), s.held.c_str(),
                  tool->c_str(), held->c_str()));
      }
      if (!s.path.empty()) {
        CheckPose(i, s, s.path.front(), *at, "starts");
        CheckPose(i, s, s.path.back(), WaitPose(i), "ends");
        const double d = ScaledDuration(i, s, motion);
        Timing(i, s, d < 0.0 ? d : d + f_.settle_s, "its path and settle_s");
        if (d >= 0.0 && std::abs(s.planned_s - d) > o_.time_tolerance_s) {
          Fault(Fmt("arm %s, %s: its move from %.3f s says planned_s %.4f s, its path gives "
                    "%.4f s",
                    name.c_str(), label.c_str(), s.t0, s.planned_s, d));
        }
      }
      *at = WaitPose(i);
      own = 1;
    }
    std::string kinds;
    for (size_t k = own; k < idx.size(); ++k) kinds += (kinds.empty() ? "" : ",") + segs[idx[k]].kind;
    const bool work_kind = step.index >= 0 && step.kind != "tool_change" &&
                           step.kind != "to_wait";
    bool pattern_ok = false;
    if (work_kind) {
      pattern_ok = kinds == "move,approach,work,retreat" || kinds == "move,approach,work" ||
                   kinds == "approach,work,retreat" || kinds == "approach,work" ||
                   kinds == "work,retreat" || kinds == "work";
    } else if (step.kind == "tool_change") {
      pattern_ok = kinds == "move,work" || kinds == "work" ||
                   (last && (kinds == "move,work,move" || kinds == "work,move"));
    } else if (step.kind == "to_wait") {
      pattern_ok = kinds == "move";
    }
    if (!pattern_ok) {
      Fault(Fmt("arm %s, %s from %.3f s has the segments %s, which a %s step cannot have",
                name.c_str(), label.c_str(), segs[idx.front()].t0, kinds.c_str(),
                step.kind.c_str()));
    }
    const SolvedPoint* p = work_kind ? Point(step) : nullptr;
    if (work_kind && p == nullptr) {
      Fault(Fmt("arm %s, %s: the checker has no pose for it", name.c_str(), label.c_str()));
    }
    if (work_kind && step.tool != *tool) {
      Fault(Fmt("arm %s, %s needs tool \"%s\" and the arm has \"%s\"", name.c_str(),
                label.c_str(), step.tool.c_str(), tool->c_str()));
    }
    const PoseRef work = step.kind == "tool_change" ? ToolChangePose(i) : PointPose(p, "work");
    const PoseRef approach =
        p != nullptr && !p->approach_leg_deg.empty() ? PointPose(p, "approach") : work;
    const PoseRef retreat =
        p != nullptr && !p->retreat_leg_deg.empty() ? PointPose(p, "retreat") : work;
    bool changed = false;  // The tool change's work is behind.
    for (size_t k = own; k < idx.size(); ++k) {
      const Segment& s = segs[idx[k]];
      std::string want_held = *held;
      if (p != nullptr && (s.kind == "approach" || s.kind == "work")) want_held = p->held_approach;
      if (p != nullptr && s.kind == "retreat") want_held = p->held_retreat;
      if (s.tool != *tool || s.held != want_held) {
        Fault(Fmt("arm %s, %s: its %s from %.3f s has tool \"%s\" holding \"%s\"; the step "
                  "gives tool \"%s\" holding \"%s\"",
                  name.c_str(), label.c_str(), s.kind.c_str(), s.t0, s.tool.c_str(),
                  s.held.c_str(), tool->c_str(), want_held.c_str()));
      }
      if (s.path.empty()) continue;
      if (s.kind == "move") {
        CheckPose(i, s, s.path.front(), *at, "starts");
        const PoseRef& to = step.kind == "to_wait" || changed ? WaitPose(i)
                            : step.kind == "tool_change"      ? work
                                                              : approach;
        CheckPose(i, s, s.path.back(), to, "ends");
        const double d = ScaledDuration(i, s, motion);
        Timing(i, s, d < 0.0 ? d : d + f_.settle_s, "its path and settle_s");
        if (d >= 0.0 && std::abs(s.planned_s - d) > o_.time_tolerance_s) {
          Fault(Fmt("arm %s, %s: its move from %.3f s says planned_s %.4f s, its path gives "
                    "%.4f s",
                    name.c_str(), label.c_str(), s.t0, s.planned_s, d));
        }
        *at = to;
      } else if (s.kind == "approach") {
        CheckPose(i, s, s.path.front(), approach, "starts");
        CheckPose(i, s, s.path.back(), work, "ends");
        Timing(i, s,
               LegDuration(s.path, p != nullptr ? p->approach_length_m : 0.0, motion, f_),
               "the leg's law");
        *at = work;
      } else if (s.kind == "work") {
        CheckPose(i, s, s.path.front(), work, "starts");
        double want = -1.0;
        if (step.kind == "tool_change") {
          want = scene_.arm(i).use->tool_change_s;
        } else if (const Work* w = FindWork(L_, step.kind, step.index)) {
          want = WorkSeconds(L_, *w, step.kind, step.index);
        }
        Timing(i, s, want,
               step.kind == "tool_change" ? "the arm's tool_change_s" : "the work's process_s");
        *at = work;
        if (step.kind == "tool_change") {
          *tool = step.tool_after.empty() ? step.tool : step.tool_after;
          changed = true;
        }
      } else if (s.kind == "retreat") {
        CheckPose(i, s, s.path.front(), work, "starts");
        CheckPose(i, s, s.path.back(), retreat, "ends");
        Timing(i, s,
               RetreatDuration(s.path, p != nullptr ? p->retreat_length_m : 0.0, motion, f_),
               "the retreat's law");
        *at = retreat;
      }
    }
    if (p != nullptr) *held = p->held_retreat;
    StepTime t;
    t.number = step.number;
    t.start = segs[idx.front()].t0;
    t.end = segs[idx.back()].t1;
    times_[step.number] = t;
    // R21's order counts a step from its own segments, after a park before
    // it: an arm that parks at its wait pose touches nothing of the bay.
    own_start_[step.number] = segs[idx[std::min(own, idx.size() - 1)]].t0;
  }

  void StepsAndPhases() {
    const double tol = o_.time_tolerance_s;
    for (const BayEvent& e : plan_.events) times_[e.step] = {e.step, "", "", e.t0, e.t1};
    if (plan_.steps.size() != all_.size()) {
      Fault(Fmt("the plan has %zu step times, the bay%s %zu steps", plan_.steps.size(),
                bays_ > 1 ? "s" : "", all_.size()));
    }
    for (size_t k = 0; k < plan_.steps.size() && k < all_.size(); ++k) {
      const StepTime& t = plan_.steps[k];
      const BayStep& s = all_[k].step;
      if (t.number != s.number || t.what != s.what || t.arm != s.arm ||
          (bays_ > 1 && t.bay != all_[k].bay)) {
        Fault(Fmt("the plan's step time %zu is \"%d %s %s\", the bay's step is \"%d %s %s\"",
                  k, t.number, t.what.c_str(), t.arm.c_str(), s.number, s.what.c_str(),
                  s.arm.c_str()));
        continue;
      }
      auto it = times_.find(s.number);
      if (it == times_.end()) {
        Fault(Fmt("%s has no segments and no event", StepName(&s, s.number).c_str()));
        continue;
      }
      if (std::abs(it->second.start - t.start) > tol || std::abs(it->second.end - t.end) > tol) {
        Fault(Fmt("%s runs from %.3f to %.3f s by the segments, the plan says %.3f to %.3f s",
                  StepName(&s, s.number).c_str(), it->second.start, it->second.end, t.start,
                  t.end));
      }
    }
    // The phases, five for each bay (six in staged work, with "transfer").
    last_strap_end_.assign(bays_, 0.0);
    last_modules_end_.assign(bays_, 0.0);
    const size_t per = L_.staging ? 6u : 5u;
    if (plan_.phases.size() != per * static_cast<size_t>(bays_)) {
      Fault(bays_ > 1 ? Fmt("the plan has %zu phases, not %s for each of %d bays",
                            plan_.phases.size(), per == 5u ? "five" : "six", bays_)
                      : Fmt("the plan has %zu phases, not %s", plan_.phases.size(),
                            per == 5u ? "five" : "six"));
    }
    for (int b = 0; b < bays_; ++b) {
      const BayEvent* clamp = Event(b, "clamp");
      const BayEvent* out = Event(b, "bay_out");
      const double clamp_end = clamp != nullptr ? clamp->t1 : 0.0;
      double rails_end = clamp_end, modules_end = 0.0;
      for (const StepInBay& x : all_) {
        const BayStep& s = x.step;
        auto it = times_.find(s.number);
        if (x.bay != b || it == times_.end() || s.arm.empty()) continue;
        if (s.kind == "strap_bolt") rails_end = std::max(rails_end, it->second.end);
        if (s.phase == "modules") modules_end = std::max(modules_end, it->second.end);
      }
      modules_end = std::max(modules_end, rails_end);
      last_strap_end_[b] = rails_end;
      last_modules_end_[b] = modules_end;
      auto event_span = [&](const char* k) {
        const BayEvent* e = Event(b, k);
        return e != nullptr ? e->t1 - e->t0 : 0.0;
      };
      const double end = bays_ > 1 && out != nullptr ? out->t1 : bay_end_;
      std::vector<std::pair<std::string, double>> want = {
          {"tube in", event_span("tube_in")},
          {"clamp", event_span("clamp")},
          {"rails", rails_end - clamp_end},
          {"modules", modules_end - rails_end},
          {"end", end - modules_end}};
      if (L_.staging) {
        want.clear();
        for (const PhaseTime& p : StagedPhases(L_, report_, b, times_, plan_.events, end)) {
          want.emplace_back(p.name, p.planned_s);
        }
      }
      double sum = 0.0;
      for (size_t k = 0; k < want.size(); ++k) {
        sum += want[k].second;
        const size_t at = per * static_cast<size_t>(b) + k;
        if (at >= plan_.phases.size()) continue;
        const PhaseTime& p = plan_.phases[at];
        if (p.name != want[k].first || std::abs(p.planned_s - want[k].second) > tol ||
            (bays_ > 1 && p.bay != b)) {
          Fault(Of(b) + Fmt("the phase \"%s\" says %.3f s; by the schedule \"%s\" takes %.3f s",
                            p.name.c_str(), p.planned_s, want[k].first.c_str(),
                            want[k].second));
        }
      }
      if (b == 0 && (std::abs(plan_.bay_planned_s - sum) > tol ||
                     std::abs(plan_.bay_planned_s - end) > tol)) {
        Fault(Fmt("bay_planned_s is %.3f s; the phases sum to %.3f s and the bay ends at %.3f s",
                  plan_.bay_planned_s, sum, end));
      }
    }
  }

  // R21's order, within bay b: the checker's steps of one bay, numbered in
  // the plan.
  void Order(int b) {
    const double tol = o_.time_tolerance_s;
    auto in_plan = [&](int number) { return StepNumberInBay(number, b, n_); };
    // The end of the work segment of each step.
    std::map<int, double> work_end;
    for (const ArmPlan& a : plan_.arms) {
      for (const Segment& s : a.segments) {
        if (s.kind == "work") work_end[s.step] = s.t1;
      }
    }
    std::map<std::pair<std::string, int>, int> number;  // (kind, index) to step.
    for (const BayStep& s : report_.steps) {
      if (s.index >= 0) number[{s.kind, s.index}] = in_plan(s.number);
    }
    auto start_of = [&](int n) {
      auto own = own_start_.find(n);
      if (own != own_start_.end()) return own->second;
      auto it = times_.find(n);
      return it == times_.end() ? -1.0 : it->second.start;
    };
    auto end_of_work = [&](const std::string& kind, int index) {
      auto it = number.find({kind, index});
      if (it == number.end()) return -1.0;
      auto w = work_end.find(it->second);
      return w == work_end.end() ? -1.0 : w->second;
    };
    std::map<int, int> last_hole;  // Module to the step before in its holes.
    std::map<int, int> last_pin;   // Module to its last pin so far.
    bool first_take = true;
    for (const BayStep& s : report_.steps) {
      const int n = in_plan(s.number);
      const double start = start_of(n);
      if (start < 0.0) continue;
      const std::string label = StepName(&s, n);
      auto before = [&](double t, const std::string& what) {
        if (t >= 0.0 && start < t - tol) {
          Fault(Fmt("arm %s starts %s at %.3f s, before %s at %.3f s", s.arm.c_str(),
                    label.c_str(), start, what.c_str(), t));
        }
      };
      if (s.kind == "strap_bolt") {
        before(end_of_work("rail_set", s.index), Fmt("rail %d's set has ended", s.index));
      }
      if (s.kind == "locate" || s.kind == "pin" || s.kind == "swage") {
        const int m = s.index / 4;
        before(end_of_work("module_set", m), Fmt("module %d's set has ended", m));
        // swage_after_pins (src/layout.h): a swage after the module's last
        // pin, not after the swage before it.
        const bool after_pins = L_.swage_after_pins && s.kind == "swage";
        auto it = after_pins ? last_pin.find(m) : last_hole.find(m);
        if (it != (after_pins ? last_pin.end() : last_hole.end())) {
          auto t = times_.find(it->second);
          if (t != times_.end()) {
            before(t->second.end, StepName(Step(it->second), it->second) + " has ended");
          }
        }
        last_hole[m] = n;
        if (s.kind == "pin") last_pin[m] = n;
      }
      if (s.kind == "module_take" && L_.order.modules_start == "after_their_rails") {
        // src/layout.h, WorkOrder: the take of module m after the bolts of
        // rails m and m+1.
        const std::vector<int> order = ModuleOrder(L_);
        if (s.index >= 0 && s.index < static_cast<int>(order.size())) {
          const int m = order[s.index];
          for (int rail : {m, m + 1}) {
            auto it = number.find({"strap_bolt", rail});
            if (it == number.end()) continue;
            auto t = times_.find(it->second);
            if (t != times_.end()) {
              before(t->second.end, Fmt("rail %d's strap bolt is driven", rail));
            }
          }
        }
      } else if (s.kind == "module_take" && first_take && !L_.staging) {  // Staged: StagedFaults.
        first_take = false;
        before(last_strap_end_[b], "the last strap bolt is driven");
      }
      if (s.kind == "release") before(last_modules_end_[b], "the last step of the modules has ended");
      if (s.kind == "bay_out" && Event(b, "release") != nullptr) {
        before(Event(b, "release")->t1, "release has ended");
      }
    }
  }

  const Layout& L_;
  const Plan& plan_;
  const CheckReport& report_;
  const std::vector<std::unique_ptr<LayoutScene>>& scenes_;  // Each stage's.
  const LayoutScene& scene_;                                  // The first's.
  std::vector<DataPtr> stage_data_;                           // For the later stages'.
  const PlanPlayer& player_;
  const VerifyOptions& o_;
  VerifyReport* r_;
  const PlanFigures& f_;
  DataPtr data_;
  const int n_;      // Steps of one bay.
  const int bays_;
  const std::vector<StepInBay> all_;  // Every step of every bay.
  std::map<int, const BayStep*> steps_;
  std::map<std::pair<std::string, int>, const SolvedPoint*> points_;
  std::vector<std::map<std::string, const BayEvent*>> events_;  // By bay, by kind.
  std::map<int, StepTime> times_;
  std::map<int, double> own_start_;  // A step's start after a park before it.
  double bay_end_ = 0.0;
  // Each bay's end of its last strap bolt and of its last step of the modules.
  std::vector<double> last_strap_end_, last_modules_end_;
};

// R22 along the schedule, and the least distances and joint margins.
void Schedule(const LayoutScene& scene, const CheckReport& report, const Plan& plan,
              const VerifyOptions& o, double end, VerifyReport* r) {
  const PlanPlayer player(scene, report, plan);
  Measurer measurer(scene, player);
  DataPtr data = scene.MakeData();
  const double sample = o.sample_s > 0.0                ? o.sample_s
                        : plan.figures.sample_s > 0.0 ? plan.figures.sample_s
                                                      : 0.05;
  const double clearance = plan.figures.clearance_m;
  std::map<std::string, Closest> least, arm_pairs;
  std::map<std::string, std::pair<int, int>> faults;  // Key to (shown, more).
  std::map<std::pair<int, int>, VerifyReport::JointMargin> margins;
  const long n = static_cast<long>(std::floor(end / sample + 1e-9));
  std::vector<double> times;
  for (long k = 0; k <= n; ++k) times.push_back(k * sample);
  if (times.empty() || times.back() < end - 1e-9) times.push_back(end);
  for (double t : times) {
    if (t < o.from_s - 1e-9 || (o.to_s >= 0.0 && t > o.to_s + 1e-9)) continue;
    const WorldAt w = player.At(t);
    for (int i = 0; i < scene.ArmCount(); ++i) {
      const SceneArm& a = scene.arm(i);
      for (int j = 0; j < 6; ++j) {
        const double q = w.arms[i].config[j];
        const double m = std::min(q - a.dlo[j], a.dhi[j] - q) * 180.0 / kPi;
        auto it = margins.find({i, j});
        if (it == margins.end() || m < it->second.margin_deg) {
          margins[{i, j}] = {m, a.use->name, a.cat->joint_names[j], w.arms[i].step, t};
        }
      }
    }
    const std::vector<Closest> measured = measurer.Measure(w, data.get(), &r->queries);
    if (o.on_sample) o.on_sample(t, measured);
    for (const Closest& c : measured) {
      const bool bad = c.by_design ? c.distance < -o.tolerance_m
                                   : c.distance < clearance - o.tolerance_m;
      if (bad) {
        const std::string key = c.other_arm.empty() ? c.arm : c.arm + "|" + c.other_arm;
        auto& [shown, more] = faults[key];
        if (shown < 3) {
          ++shown;
          r->faults.push_back(Fmt(
              "at %.2f s (step %d) arm %s%s%s: %s to %s at %.4f m%s, below %.4f m", c.t, c.step,
              c.arm.c_str(), c.other_arm.empty() ? "" : " and arm ",
              c.other_arm.c_str(), c.a.c_str(), c.b.c_str(), c.distance,
              c.by_design ? " (near by design, but into each other)" : "",
              c.by_design ? 0.0 : clearance));
        } else {
          ++more;
        }
      }
      if (c.by_design) continue;
      const std::string key = c.a + "|" + c.b;
      auto it = least.find(key);
      if (it == least.end() || c.distance < it->second.distance) least[key] = c;
      if (!c.other_arm.empty()) {
        const std::string pk = c.arm + "|" + c.other_arm;
        auto pt = arm_pairs.find(pk);
        if (pt == arm_pairs.end() || c.distance < pt->second.distance) arm_pairs[pk] = c;
      }
    }
  }
  for (const auto& [key, count] : faults) {
    if (count.second > 0) {
      r->faults.push_back(Fmt("and %d more samples below the clearance for %s", count.second,
                              key.c_str()));
    }
  }
  auto tighter = [](const Closest& a, const Closest& b) {
    if (a.distance != b.distance) return a.distance < b.distance;
    if (a.t != b.t) return a.t < b.t;
    return a.a + a.b < b.a + b.b;
  };
  for (const auto& [key, c] : least) r->least.push_back(c);
  std::sort(r->least.begin(), r->least.end(), tighter);
  if (static_cast<int>(r->least.size()) > o.keep) r->least.resize(o.keep);
  for (const auto& [key, c] : arm_pairs) r->arm_pairs.push_back(c);
  std::sort(r->arm_pairs.begin(), r->arm_pairs.end(), tighter);
  if (!r->least.empty()) r->least_clearance_m = r->least.front().distance;
  if (!r->arm_pairs.empty()) r->least_arm_to_arm_m = r->arm_pairs.front().distance;
  for (const auto& [key, m] : margins) r->joint_margins.push_back(m);
  std::sort(r->joint_margins.begin(), r->joint_margins.end(),
            [](const VerifyReport::JointMargin& a, const VerifyReport::JointMargin& b) {
              if (a.margin_deg != b.margin_deg) return a.margin_deg < b.margin_deg;
              return a.arm + a.joint < b.arm + b.joint;
            });
  if (r->joint_margins.size() > 5) r->joint_margins.resize(5);
  if (!r->joint_margins.empty()) r->least_joint_margin_deg = r->joint_margins.front().margin_deg;
}

}  // namespace

VerifyReport VerifyPlan(const Layout& layout, const ModelPaths& paths, const Plan& plan,
                        const std::string& layout_sha256, const VerifyOptions& options) {
  if (layout_sha256 != plan.layout_sha256) {
    return VerifyPlanWithReport(layout, paths, plan, layout_sha256, {}, options);
  }
  return VerifyPlanWithReport(layout, paths, plan, layout_sha256, CheckLayout(layout, paths),
                              options);
}

VerifyReport VerifyPlanWithReport(const Layout& layout, const ModelPaths& paths,
                                  const Plan& plan, const std::string& layout_sha256,
                                  const CheckReport& report, const VerifyOptions& options) {
  VerifyReport r;
  if (layout_sha256 != plan.layout_sha256) {
    r.faults.push_back("the plan was made for another version of the layout: its file's "
                       "sha256 is " + layout_sha256 + ", the plan's is " + plan.layout_sha256);
    r.ok = false;
    return r;
  }
  if (!report.error.empty()) {
    r.faults.push_back("the checker cannot build the layout's model: " + report.error);
    return r;
  }
  if (!report.pass) {
    std::string rows;
    int count = 0;
    for (const CheckRow& row : report.rows) {
      if (row.pass) continue;
      if (++count <= 3) rows += (rows.empty() ? "" : "; ") + row.check + "," + row.item;
    }
    r.faults.push_back(Fmt("the layout does not pass the checker: %d rows fail (%s)", count,
                           rows.c_str()));
  }
  if (std::abs(plan.figures.clearance_m - report.clearance_m) > 1e-12 ||
      std::abs(plan.figures.joint_margin_deg - report.joint_margin_deg) > 1e-12) {
    r.faults.push_back(Fmt("the plan's margins are %.4f m and %.2f deg, the checker's for the "
                           "layout %.4f m and %.2f deg",
                           plan.figures.clearance_m, plan.figures.joint_margin_deg,
                           report.clearance_m, report.joint_margin_deg));
  }
  if (!plan.complete) r.faults.push_back("the plan is not complete");
  // Every figure but the margins and the budgets is ours and fixed: a plan
  // that brings its own cannot loosen what is checked.
  {
    const PlanFigures d;
    const PlanFigures& f = plan.figures;
    const std::vector<std::tuple<const char*, double, double>> figures = {
        {"plan_pad_m", f.plan_pad_m, d.plan_pad_m},
        {"to_full_speed_s", f.to_full_speed_s, d.to_full_speed_s},
        {"jerk_rise_s", f.jerk_rise_s, d.jerk_rise_s},
        {"settle_s", f.settle_s, d.settle_s},
        {"leg_speed", f.leg_speed,
         layout.approach_legs ? layout.approach_legs->speed : d.leg_speed},
        {"leg_accel", f.leg_accel,
         layout.approach_legs ? layout.approach_legs->accel : d.leg_accel},
        {"retreat_speed", f.retreat_speed,
         layout.retreat_legs ? layout.retreat_legs->speed : d.leg_speed},
        {"retreat_accel", f.retreat_accel,
         layout.retreat_legs ? layout.retreat_legs->accel : d.leg_accel},
        {"max_deviation", f.max_deviation, d.max_deviation},
        {"edge_resolution", f.edge_resolution, d.edge_resolution},
        {"sample_s", f.sample_s, layout.sample_s ? *layout.sample_s : d.sample_s}};
    for (const auto& [name, value, want] : figures) {
      if (!(std::abs(value - want) <= 1e-12)) {
        r.faults.push_back(Fmt("the plan's figure %s is %.9g, not ours, %.9g", name, value, want));
      }
    }
    if (f.shorten_tries != d.shorten_tries) {
      r.faults.push_back(Fmt("the plan's figure shorten_tries is %d, not ours, %d",
                             f.shorten_tries, d.shorten_tries));
    }
    const double torque = layout.torque_limit_scale ? *layout.torque_limit_scale : d.torque_limit_scale;
    if (f.torque_limit_scale != torque) {
      r.faults.push_back(Fmt("the plan's figure torque_limit_scale is %g, not ours, %g",
                             f.torque_limit_scale, torque));
    }
    const int tries = layout.path_tries ? *layout.path_tries : d.path_tries;
    if (f.path_tries != tries) {
      r.faults.push_back(Fmt("the plan's figure path_tries is %d, not ours, %d",
                             f.path_tries, tries));
    }
    // The layout's plan_seed (src/layout.h), else ours.
    const std::uint32_t seed = layout.plan_seed ? static_cast<std::uint32_t>(*layout.plan_seed) : d.seed;
    if (f.seed != seed) {
      r.faults.push_back(Fmt("the plan's figure seed is %u, not ours, %u", f.seed, seed));
    }
  }
  if (plan.layout != layout.name) {
    r.faults.push_back("the plan is of layout " + plan.layout + ", not " + layout.name);
  }
  std::string error;
  // One scene for each stage (src/layout_plan_stages.h); the first's plays.
  const std::vector<std::unique_ptr<LayoutScene>> scenes =
      StageScenes(layout, paths, plan.figures.joint_margin_deg, &error);
  if (scenes.empty()) {
    r.faults.push_back("the layout's scene cannot be loaded: " + error);
    return r;
  }
  const LayoutScene* scene = scenes.front().get();
  const PlanPlayer player(*scene, report, plan);
  Verifier v(layout, plan, report, scenes, player, options, &r);
  v.Run();
  if (options.schedule) Schedule(*scene, report, plan, options, v.bay_end(), &r);
  r.ok = r.faults.empty();
  return r;
}

}  // namespace cell::layout
