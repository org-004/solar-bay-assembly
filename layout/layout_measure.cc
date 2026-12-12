// See layout/layout_measure.h: the distances at an instant and along a
// plan's schedule.

#include "layout/layout_measure.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <functional>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <utility>

#include "layout/layout_bays.h"
#include "layout/layout_least.h"
#include "layout/layout_line.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_rover.h"
#include "layout/layout_seat.h"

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

}  // namespace

bool WaitAtItsWork(const std::vector<Segment>& segs, int g, bool retreat_held) {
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
  // Or, where the step holds its part at its work (HeldAtWork; runs 303, 304),
  // between its work and its retreat: `retreat_held`.
  return before >= 0 && after < n && segs[before].kind == "work" &&
         (segs[after].kind == "work" || (retreat_held && segs[after].kind == "retreat")) &&
         !segs[before].path.empty() && !segs[after].path.empty() &&
         same(segs[before].path.back(), segs[g].path.front()) &&
         same(segs[after].path.front(), segs[g].path.back());
}

namespace {

// Measures the cell at instants, keeping the moving sets and the obstacle
// lists while nothing they depend on changes.
class Measurer {
 public:
  // `exact` (task 473): every Measure gives what a new Measurer's first
  // would (InstantDistances): the obstacle lists are kept only while
  // everything they are made from is the same (the bay's parts by index, not
  // their counts), and the queries forget their last answers and boxes.
  Measurer(const LayoutScene& scene, const PlanPlayer& player, bool exact = false)
      : scene_(scene), player_(player), arms_(scene.ArmCount()), exact_(exact) {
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
      std::string key =
          std::to_string(a.segment) + "|" + a.tool + "|" + a.held + "|" + std::to_string(a.step) +
          "|" + a.kind + "|" + std::to_string(built.rails.size()) + "|" +
          std::to_string(built.modules.size()) + "|" + std::to_string(built.on_pallets) + "|" +
          (way ? "w" : "") + (against ? "a" : "");
      ObstacleOptions options;
      options.other_arms = false;
      for (int k = 0; k < n; ++k) {
        if (k == i) continue;
        options.tools[k] = w.arms[k].tool;
        key += "|" + w.arms[k].tool;
      }
      if (exact_) {
        key += "|r";
        for (int r : built.rails) key += "," + std::to_string(r);
        key += "|m";
        for (int k : built.modules) key += "," + std::to_string(k);
      }
      if (key != c.key) {
        c.key = key;
        c.moving = scene_.Moving(i, a.tool, a.held);
        c.obstacles = scene_.Obstacles(i, a.tool, built, PairsOf(i, a), options);
        if (way && !against) {
          std::erase_if(c.obstacles,
                        [&](const Obstacle& o) { return way_geoms_.count(o.geom) > 0; });
        }
        c.zone = SplitZone(&c.obstacles);  // C16: zone pairs on their own.
        c.plain = c.obstacles;
        for (Obstacle& o : c.plain) o.near = 0;
        c.as_obstacle.clear();
        for (const MovingGeom& g : c.moving) c.as_obstacle.push_back({g.geom, 0u, 0u});
        c.q.Clear();  // Kept from instant to instant until here (run 186).
        between_.Clear();
      }
    }
    if (exact_) {
      for (ArmCache& c : arms_) c.q.Forget();
      between_.Forget();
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
      Nearest nearest = c.q.Least(0, scene_, d, c.moving, c.obstacles);
      ++*queries;
      if (nearest.near) {
        out.push_back(ClosestOf(nearest, w, i, -1, true));
        nearest = c.q.Least(1, scene_, d, c.moving, c.plain);
        ++*queries;
      }
      out.push_back(ClosestOf(nearest, w, i, -1, false));
      if (!c.zone.empty()) {  // C16: the zone's pairs on their own.
        out.push_back(ClosestOf(c.q.Least(2, scene_, d, c.moving, c.zone), w, i, -1, false, true));
        ++*queries;
      }
    }
    std::vector<SeatArm> seats;  // Empty without fasten_at_seat.
    for (int i = 0; FastensAtSeat(scene_.layout()) && i < n; ++i)
      seats.push_back(SeatOf(i, w.arms[i]));
    for (int i = 0; i < n; ++i) {
      for (int k = i + 1; k < n; ++k) {
        const int seat = seats.empty() ? 0 : SeatPair(scene_.layout(), seats[i], seats[k]);
        if (seat != 0) {
          // fasten_at_seat (layout/layout_seat.h): a fastener at its work
          // point and the part that comes down onto it, with the pairs the
          // tool has with that part once it is set, each kind measured on
          // its own; the rest of the two arms as ever. The queries are kept
          // while neither arm's segment changes (between_ is cleared then).
          std::vector<Obstacle> all =
              SeatObstacles(scene_, k, w.arms[k].tool, w.arms[k].held, seat == 1);
          const std::vector<Obstacle> zone = SplitZone(&all);
          const size_t first = out.size();
          Nearest nearest = between_.Least(i * n + k, scene_, d, arms_[i].moving, all);
          ++*queries;
          if (nearest.near) {
            out.push_back(ClosestOf(nearest, w, i, k, true));
            for (Obstacle& o : all) o.near = 0;
            nearest = between_.Least(n * n + i * n + k, scene_, d, arms_[i].moving, all);
            ++*queries;
          }
          out.push_back(ClosestOf(nearest, w, i, k, false));
          if (!zone.empty()) {
            out.push_back(
                ClosestOf(between_.Least(2 * n * n + i * n + k, scene_, d, arms_[i].moving, zone),
                          w, i, k, false, true));
            ++*queries;
          }
          for (size_t c = first; c < out.size(); ++c) out[c].seat = true;
          continue;
        }
        const Nearest nearest =
            between_.Least(i * n + k, scene_, d, arms_[i].moving, arms_[k].as_obstacle);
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
    std::vector<Obstacle> obstacles, plain, as_obstacle, zone;
    LeastQueries q;  // LeastDistance of moving against obstacles, plain, zone.
  };

  Closest ClosestOf(const Nearest& nearest, const WorldAt& w, int arm, int other, bool by_design,
                    bool zone = false) const {
    Closest c;
    c.zone = zone;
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

  // A wait at the work pose: between two works there or before a held step's
  // retreat (WaitAtItsWork), or before the work (WaitBeforeItsWork).
  bool WaitAtWork(int i, int g, bool before_work = false) const {
    const std::string name = scene_.arm(i).use->name;
    for (const ArmPlan& a : player_.plan().arms) {
      if (a.name != name) continue;
      return before_work ? WaitBeforeItsWork(a.segments, g) : WaitAtItsWork(a.segments, g);
    }
    return false;
  }

  // Arm i for SeatPair (layout/layout_seat.h): a wait before its work counts
  // as the work; the bays of a plan are told apart by their step numbers.
  SeatArm SeatOf(int i, const ArmAt& a) const {
    SeatArm s;
    s.step = player_.Step(a.step);
    s.kind = a.kind == "wait" && WaitAtWork(i, a.segment, true) ? "work" : a.kind;
    s.held = a.held;
    s.bay = s.step != nullptr ? a.step - s.step->number : 0;
    return s;
  }

  // The pairs near by design of arm i as it stands in a (a wait at its work,
  // WaitAtWork, has the work's).
  DesignPairs PairsOf(int i, const ArmAt& a) {
    DesignPairs pairs;
    const bool at_work =
        a.kind == "wait" && (WaitAtWork(i, a.segment) || WaitAtWork(i, a.segment, true));
    if (a.kind != "approach" && a.kind != "retreat" && a.kind != "work" && !at_work) {
      return pairs;
    }
    // A later bay's step is bay 0's, but for a take at its own pallet point
    // (layout/layout_bays.h): a take's pairs are the pallet's only.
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
      MergePairs(&pairs, scene_.AtWorkPoint(p, leg).pairs);
    }
    return pairs;
  }

  const LayoutScene& scene_;
  const PlanPlayer& player_;
  std::vector<ArmCache> arms_;
  LeastQueries between_;  // Arm i's moving geoms against arm k's, at i * n + k.
  std::map<std::string, std::vector<WorkPoint>> points_;
  std::set<int> way_geoms_;
  bool exact_ = false;
};

}  // namespace

class InstantMeasurer::Impl {
 public:
  Impl(const LayoutScene& scene, const PlanPlayer& player, bool exact)
      : measurer_(scene, player, exact) {}
  Measurer measurer_;
};

InstantMeasurer::InstantMeasurer(const LayoutScene& scene, const PlanPlayer& player, bool exact)
    : impl_(std::make_unique<Impl>(scene, player, exact)) {}

InstantMeasurer::~InstantMeasurer() = default;

std::vector<Closest> InstantMeasurer::Measure(const WorldAt& w, mjData* d,
                                              const std::function<void(mjData*)>& adjust) {
  std::int64_t queries = 0;
  return impl_->measurer_.Measure(w, d, &queries, adjust);
}

std::vector<Closest> InstantDistances(const LayoutScene& scene, const CheckReport& /*report*/,
                                      const PlanPlayer& player, const WorldAt& w, mjData* d,
                                      const std::function<void(mjData*)>& adjust) {
  Measurer m(scene, player);
  std::int64_t queries = 0;
  return m.Measure(w, d, &queries, adjust);
}

void ScheduleDistances(const std::vector<const LayoutScene*>& scene_of, const BayRun& run,
                       const Plan& plan, const VerifyOptions& o, double end, VerifyReport* r) {
  struct Kind {
    std::unique_ptr<PlanPlayer> player;
    std::unique_ptr<Measurer> measurer;
    DataPtr data;
  };
  std::map<const LayoutScene*, Kind> kinds;
  for (const LayoutScene* s : scene_of) {
    if (kinds[s].player) continue;
    kinds[s].player = std::make_unique<PlanPlayer>(*s, run, plan);
    kinds[s].measurer = std::make_unique<Measurer>(*s, *kinds[s].player);
    kinds[s].data = s->MakeData();
  }
  const LayoutScene& scene = *scene_of.front();
  const PlanPlayer& player = *kinds[&scene].player;
  const double sample = o.sample_s > 0.0              ? o.sample_s
                        : plan.figures.sample_s > 0.0 ? plan.figures.sample_s
                                                      : 0.05;
  const double clearance = plan.figures.clearance_m;
  const double work_clearance = clearance - ZoneRelief(scene.layout().margins);  // C16
  std::map<std::string, Closest> least, least_zone, arm_pairs;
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
    Kind& kind = kinds[scene_of[std::clamp(w.bay, 0, static_cast<int>(scene_of.size()) - 1)]];
    std::vector<Closest> measured = kind.measurer->Measure(w, kind.data.get(), &r->queries);
    // A line's rovers back to back (layout/layout_line.h): the next bay is in
    // the lane from its tube_in on; every arm is measured against it too.
    const int next = w.bay + 1;
    if (BackToBack(scene.layout()) && next < static_cast<int>(scene_of.size())) {
      const BayEvent* in = nullptr;
      for (const BayEvent& e : plan.events) in = e.bay == next && e.kind == "tube_in" ? &e : in;
      if (in != nullptr && t >= in->t0) {
        const WorldAt w2 = player.At(t, next);
        Kind& k2 = kinds[scene_of[static_cast<size_t>(next)]];
        const std::vector<Closest> more = k2.measurer->Measure(w2, k2.data.get(), &r->queries);
        measured.insert(measured.end(), more.begin(), more.end());
      }
    }
    if (o.on_sample) o.on_sample(t, measured);
    for (const Closest& c : measured) {
      const double limit = c.by_design ? 0.0 : c.zone ? work_clearance : clearance;
      const bool bad = c.distance < limit - o.tolerance_m;
      if (bad) {
        const std::string key = c.other_arm.empty() ? c.arm : c.arm + "|" + c.other_arm;
        auto& [shown, more] = faults[key];
        if (shown < 3) {
          ++shown;
          r->faults.push_back(
              Fmt("at %.2f s (step %d) arm %s%s%s: %s to %s at %.4f m%s, below %.4f m", c.t, c.step,
                  c.arm.c_str(), c.other_arm.empty() ? "" : " and arm ", c.other_arm.c_str(),
                  c.a.c_str(), c.b.c_str(), c.distance,
                  c.by_design ? " (near by design, but into each other)"
                  : c.zone    ? " (in a zone)"
                              : "",
                  limit));
        } else {
          ++more;
        }
      }
      if (c.by_design) continue;
      const std::string key = c.a + "|" + c.b;
      std::map<std::string, Closest>& in = c.zone ? least_zone : least;
      auto it = in.find(key);
      if (it == in.end() || c.distance < it->second.distance) in[key] = c;
      if (!c.other_arm.empty() && !c.zone) {
        const std::string pk = c.arm + "|" + c.other_arm;
        auto pt = arm_pairs.find(pk);
        if (pt == arm_pairs.end() || c.distance < pt->second.distance) arm_pairs[pk] = c;
      }
    }
  }
  for (const auto& [key, count] : faults) {
    if (count.second > 0) {
      r->faults.push_back(
          Fmt("and %d more samples below the clearance for %s", count.second, key.c_str()));
    }
  }
  auto tighter = [](const Closest& a, const Closest& b) {
    if (a.distance != b.distance) return a.distance < b.distance;
    if (a.t != b.t) return a.t < b.t;
    return a.a + a.b < b.a + b.b;
  };
  for (auto [from, to, at] :
       {std::tuple{&least, &r->least, &r->least_clearance_m},
        std::tuple{&least_zone, &r->least_zone, &r->least_work_clearance_m}}) {
    for (const auto& [key, c] : *from) to->push_back(c);
    std::sort(to->begin(), to->end(), tighter);
    if (static_cast<int>(to->size()) > o.keep) to->resize(o.keep);
    if (!to->empty()) *at = to->front().distance;
  }
  for (const auto& [key, c] : arm_pairs) r->arm_pairs.push_back(c);
  std::sort(r->arm_pairs.begin(), r->arm_pairs.end(), tighter);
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

}  // namespace cell::layout
