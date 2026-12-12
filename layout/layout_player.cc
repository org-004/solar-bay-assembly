// The player half of the replay (layout/layout_player.h): how an arm moves on
// a segment and the player that says where everything is at an instant. Moved
// out of layout_replay.cc (run 214) so that what only plays a plan does not
// depend on the planner, and an edit to the verifier or the planner does not
// rebuild or rerun what plays.

#include "layout/layout_player.h"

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

#include "arm/path_timing.h"
#include "arm/rrt.h"
#include "layout/layout_bays.h"
#include "layout/layout_least.h"
#include "layout/layout_line.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_rover.h"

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

std::optional<Trajectory> TrajectoryOf(const std::vector<Config>& path, const ArmMotion& motion,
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
      for (int j = 0; j < 7; ++j) {  // Peak speed 1.5 / t, acceleration 6 / t^2 (run 193).
        const double c = std::abs(path[i][j] - path[i - 1][j]) / share;
        t = std::max({t, 1.5 * c / motion.limits.velocity[j],
                      std::sqrt(6 * c / motion.limits.acceleration[j])});
      }
    }
  }
  return t;
}

}  // namespace

double LegDuration(const std::vector<Config>& path, double length_m, const ArmMotion& motion,
                   const PlanFigures& f) {
  return LegAt(path, length_m, motion, f.leg_speed, f.leg_accel);
}

double RetreatDuration(const std::vector<Config>& path, double length_m, const ArmMotion& motion,
                       const PlanFigures& f) {
  return LegAt(path, length_m, motion, f.retreat_speed, f.retreat_accel);
}

double LegToppDuration(const std::vector<double>& path_speed) {
  if (path_speed.size() != static_cast<size_t>(kLegToppIntervals) + 1) return -1.0;
  const double ds = 1.0 / kLegToppIntervals;
  double t = 0.0;
  for (size_t k = 0; k + 1 < path_speed.size(); ++k) {
    const double v = path_speed[k] + path_speed[k + 1];
    if (!(v > 0.0) || path_speed[k] < 0.0 || path_speed[k + 1] < 0.0) return -1.0;
    t += 2.0 * ds / v;
  }
  return t;
}

double LegToppFraction(const std::vector<double>& path_speed, double tau) {
  if (path_speed.size() != static_cast<size_t>(kLegToppIntervals) + 1 || tau <= 0.0) return 0.0;
  const double ds = 1.0 / kLegToppIntervals;
  for (size_t k = 0; k + 1 < path_speed.size(); ++k) {
    const double v0 = path_speed[k], v1 = path_speed[k + 1];
    if (!(v0 + v1 > 0.0)) return 0.0;
    const double dt = 2.0 * ds / (v0 + v1);
    if (tau < dt) {
      const double u = (v1 - v0) / dt;
      return std::min(1.0,
                      static_cast<double>(k) * ds + std::min(ds, v0 * tau + 0.5 * u * tau * tau));
    }
    tau -= dt;
  }
  return 1.0;
}

double LegSegmentDuration(const Segment& segment, double length_m, bool retreat,
                          const ArmMotion& motion, const PlanFigures& f) {
  if (!segment.path_speed.empty()) return LegToppDuration(segment.path_speed);
  const ArmMotion m = SegmentMotion(motion, segment);
  return retreat ? RetreatDuration(segment.path, length_m, m, f)
                 : LegDuration(segment.path, length_m, m, f);
}

std::string LegToppFault(const Segment& segment, double length_m, bool retreat, bool field,
                         const PlanFigures& f) {
  const std::vector<double>& v = segment.path_speed;
  if (v.empty()) return "";
  if (!field)
    return Fmt("its %s from %.3f s has path speeds without leg_time_optimal", segment.kind.c_str(),
               segment.t0);
  if (segment.speed_scale != 1.0)
    return Fmt("its %s from %.3f s has path speeds and speed_scale %.4f", segment.kind.c_str(),
               segment.t0, segment.speed_scale);
  if (!(LegToppDuration(v) > 0.0))
    return Fmt("its %s from %.3f s has path speeds that cannot be played", segment.kind.c_str(),
               segment.t0);
  const double cap_v = retreat ? f.retreat_speed : f.leg_speed,
               cap_a = retreat ? f.retreat_accel : f.leg_accel;
  const double ds = 1.0 / kLegToppIntervals;
  for (size_t k = 0; k < v.size(); ++k) {
    const double speed = length_m * v[k];
    const double accel = k + 1 < v.size()
                             ? length_m * std::abs(v[k + 1] * v[k + 1] - v[k] * v[k]) / (2.0 * ds)
                             : 0.0;
    if (speed > cap_v * (1.0 + 1e-3) || accel > cap_a * (1.0 + 1e-3)) {
      return Fmt(
          "its %s from %.3f s runs its working point at %.4f m/s, %.4f m/s^2 at knot %zu, over %.2f m/s, %.2f m/s^2",
          segment.kind.c_str(), segment.t0, speed, accel, k, cap_v, cap_a);
    }
  }
  return "";
}

std::optional<Trajectory> SegmentTrajectory(const Segment& segment, const ArmMotion& motion,
                                            const PlanFigures& f) {
  std::optional<Trajectory> t = segment.rounding > 0.0
                                    ? TrajectoryOf(segment.path, SegmentMotion(motion, segment),
                                                   RoundedFigures(f, segment.rounding))
                                    : TrajectoryOf(segment.path, SegmentMotion(motion, segment), f);
  if (!t || segment.path_speed.empty()) return t;
  return t->WithPathSpeed(t->Knots(kToppLineStep, kToppBlendIntervals, nullptr),
                          segment.path_speed);
}

double SegmentMoveDuration(const Segment& segment, const ArmMotion& motion, const PlanFigures& f) {
  if (segment.path_speed.empty() && segment.rounding > 0.0) {
    return MoveDuration(segment.path, SegmentMotion(motion, segment),
                        RoundedFigures(f, segment.rounding));
  }
  if (segment.path_speed.empty())
    return MoveDuration(segment.path, SegmentMotion(motion, segment), f);
  const std::optional<Trajectory> t = SegmentTrajectory(segment, motion, f);
  return t ? t->duration() : -1.0;
}

Config ConfigAt(const Segment& segment, const ArmMotion& motion, const PlanFigures& f, double t) {
  if (segment.path.empty()) return {};
  if (segment.kind == "move") {
    const std::optional<Trajectory> traj = SegmentTrajectory(segment, motion, f);
    if (!traj) return t >= segment.t1 ? segment.path.back() : segment.path.front();
    return ToConfig(traj->At(std::max(0.0, t - segment.t0)).position);
  }
  if (segment.kind == "approach" || segment.kind == "retreat") {
    const double span = segment.t1 - segment.t0;
    if (t >= segment.t1) return segment.path.back();
    if (span <= 0.0 || t <= segment.t0) return segment.path.front();
    if (!segment.path_speed.empty()) {  // Timed time-optimally (task 268).
      return AlongPath(segment.path, LegToppFraction(segment.path_speed, t - segment.t0));
    }
    return AlongPath(segment.path, LegFraction((t - segment.t0) / span));
  }
  return segment.path.front();
}

// ----------------------------------------------------------------- player

struct PlanPlayer::Cache {
  std::vector<int> plan_arm;  // For each arm of the scene, its ArmPlan or -1.
  // For each ArmPlan, one trajectory per segment (set for moves only).
  std::vector<std::vector<std::optional<Trajectory>>> trajectories;
  std::vector<StepInBay> all;  // Every step of every bay (layout/layout_bays.h).
  std::map<int, const StepInBay*> steps;
  // When each part is set or taken (the end of its work segment), and in
  // which bay; a take's point is the pallet's.
  struct Part {
    double t = 0.0;
    int index = 0, bay = 0;
    int pallets = 0;  // A take's set of pallets: one more at each exchange (BayRun::taken).
  };
  std::vector<Part> rail_set, module_set, module_take, magazines;
  // Each bay's tube_in and bay_out.
  std::vector<const BayEvent*> tube_in, bay_out;
  std::vector<int> pallets;  // Each bay's set of pallets.
  int takes = 0;
  double duration = 0.0;
  // On "rover_lane": the rover's moves and its offset at the start of a
  // tube_in, made once rather than at every At (task 473).
  std::optional<RoverMoves> rover_moves;
  Eigen::Vector3d rover_at_start = Eigen::Vector3d::Zero();
};

namespace {

Config ConfigOn(const Segment& segment, const ArmMotion& motion, const PlanFigures& f, double t,
                const Trajectory* trajectory) {
  if (segment.path.empty()) return {};
  if (segment.kind == "move") {
    if (trajectory == nullptr) {
      return t >= segment.t1 ? segment.path.back() : segment.path.front();
    }
    return ToConfig(trajectory->At(std::max(0.0, t - segment.t0)).position);
  }
  return ConfigAt(segment, motion, f, t);
}

}  // namespace

PlanPlayer::PlanPlayer(const LayoutScene& scene, const CheckReport& report, const Plan& plan)
    : PlanPlayer(scene, SameBays(scene.layout(), report, plan.bays), plan) {}

PlanPlayer::PlanPlayer(const LayoutScene& scene, const BayRun& run, const Plan& plan)
    : scene_(scene), plan_(plan) {
  auto cache = std::make_shared<Cache>();
  for (int i = 0; i < scene.ArmCount(); ++i) {
    motions_.push_back(MotionOf(scene, i, plan.figures));
    int found = -1;
    for (size_t k = 0; k < plan.arms.size(); ++k) {
      if (plan.arms[k].name == scene.arm(i).use->name) found = static_cast<int>(k);
    }
    cache->plan_arm.push_back(found);
  }
  cache->all = StepsOfBays(run);
  for (int b = 0; b < run.Bays(); ++b) {
    cache->pallets.push_back(b == 0 ? 0 : cache->pallets.back() + (run.taken[b] == 0 ? 1 : 0));
  }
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
        list[g] = SegmentTrajectory(seg, motions_[arm], plan.figures);
      }
      if (seg.kind != "work") continue;
      auto it = cache->steps.find(seg.step);
      if (it == cache->steps.end()) continue;
      const BayStep& s = it->second->step;
      const int bay = it->second->bay;
      const Cache::Part part{seg.t1, s.index, bay, cache->pallets.at(static_cast<size_t>(bay))};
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
  if (OnRoverLane(scene.layout()) && scene.layout().rover) {
    cache->rover_moves = RoverMovesOfLayout(scene.layout());
    cache->rover_at_start = RoverOffsetInTubeIn(scene.layout(), *cache->rover_moves, 0.0);
  }
  cache_ = cache;
}

double PlanPlayer::duration() const { return cache_->duration; }

WorldAt PlanPlayer::At(double t) const { return At(t, -1); }

ArmAt PlanPlayer::ArmAtTime(double t, int i) const {
  const Cache& c = *cache_;
  const int k = c.plan_arm.at(static_cast<size_t>(i));  // As At(t).arms.at(i): out_of_range.
  const SceneArm& sa = scene_.arm(i);
  ArmAt a;
  if (k < 0 || plan_.arms[k].segments.empty()) {
    for (int j = 0; j < 6; ++j) a.config[j] = sa.wait[j];
    a.config[6] = sa.wait_track;
    a.tool = sa.use->first_tool;
    return a;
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
  return a;
}

WorldAt PlanPlayer::At(double t, int forced) const {
  const Cache& c = *cache_;
  if (!BackToBack(scene_.layout())) forced = -1;
  WorldAt w;
  w.t = t;
  for (int i = 0; i < scene_.ArmCount(); ++i) w.arms.push_back(ArmAtTime(t, i));
  // The bay in the holder or going out.
  const int bays = static_cast<int>(c.bay_out.size());
  while (forced < 0 && w.bay + 1 < bays && c.bay_out[w.bay] != nullptr && t >= c.bay_out[w.bay]->t1)
    ++w.bay;
  if (forced >= 0) w.bay = std::min(forced, std::max(0, bays - 1));
  const BayEvent* in = w.bay < static_cast<int>(c.tube_in.size()) ? c.tube_in[w.bay] : nullptr;
  const BayEvent* out = w.bay < bays ? c.bay_out[w.bay] : nullptr;
  for (const Cache::Part& p : c.rail_set) {
    if (t >= p.t && p.bay == w.bay) w.rails.push_back(p.index);
  }
  for (const Cache::Part& p : c.module_set) {
    if (t >= p.t && p.bay == w.bay) w.modules.push_back(p.index);
  }
  int pallets = 0;  // The takes of the last set of pallets a take has begun.
  for (const Cache::Part& p : c.module_take)
    pallets = t >= p.t ? std::max(pallets, p.pallets) : pallets;
  for (const Cache::Part& p : c.module_take) {
    if (t >= p.t && p.pallets == pallets) w.pallet_taken.push_back(p.index);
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
  // The rover's moves of the cache: the values RoverOffsetInTubeIn(L, u) and
  // the path fractions give, without making them again at every instant.
  const RoverMoves* moves = c.rover_moves ? &*c.rover_moves : nullptr;
  if (rover) w.rover_offset = moves != nullptr ? c.rover_at_start : RoverOffsetInTubeIn(L, 0.0);
  if (in != nullptr && t >= in->t0 && t < in->t1) {
    const double u = WayFraction(in->t0, in->t1 - in->t0, t);
    w.way_offset = WayOffsetAt(L.tube_in.path, moves != nullptr ? TubeInPathFraction(L, *moves, u)
                                                                : TubeInPathFraction(L, u));
    if (rover)
      w.rover_offset =
          moves != nullptr ? RoverOffsetInTubeIn(L, *moves, u) : RoverOffsetInTubeIn(L, u);
  } else if (out != nullptr && t >= out->t0) {
    // The last bay stays where its way ends once it is out.
    w.event = "bay_out";
    const double u = WayFraction(out->t0, out->t1 - out->t0, t);
    w.way_offset = WayOffsetAt(L.bay_out.path, moves != nullptr ? BayOutPathFraction(L, *moves, u)
                                                                : BayOutPathFraction(L, u));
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
  // A line (layout/layout_line.h): two arms take from their own pallets at
  // once and either may grip first, so the points taken need not be the
  // first ones. The world is a count of the last points; it keeps those
  // after the last taken: a point before it not yet taken is the module the
  // other arm is taking from its own pallet, which no other arm comes near.
  if (IsLine(scene_.layout()) && !w.pallet_taken.empty()) {
    b.on_pallets = std::max(0, cache_->takes - (w.pallet_taken.back() + 1));
  }
  return b;
}

}  // namespace cell::layout
