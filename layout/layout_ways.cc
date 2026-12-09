// See layout/layout_ways.h: first_rail_early and ways_when_clear (run 222).

#include "layout/layout_ways.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <set>

#include "layout/layout_bays.h"
#include "layout/layout_line.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_rover.h"
#include "layout/layout_stages.h"

namespace cell::layout {

namespace {

std::string Fmt(const char* format, ...) __attribute__((format(printf, 1, 2)));
std::string Fmt(const char* format, ...) {
  char buffer[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

void Shift(mjData* d, const std::vector<int>& geoms, const Eigen::Vector3d& by) {
  for (int g : geoms) {
    for (int k = 0; k < 3; ++k) d->geom_xpos[3 * g + k] += by[k];
  }
}

}  // namespace

Built UnionOfBuilt(const std::vector<Built>& states) {
  std::set<int> rails, modules;
  Built b;
  for (const Built& s : states) {
    rails.insert(s.rails.begin(), s.rails.end());
    modules.insert(s.modules.begin(), s.modules.end());
    b.on_pallets = std::max(b.on_pallets, s.on_pallets);
  }
  b.rails.assign(rails.begin(), rails.end());
  b.modules.assign(modules.begin(), modules.end());
  return b;
}

std::map<std::string, size_t> BesideModuleLatest(const std::vector<BayStep>& steps, int m,
                                                 const std::string& gate) {
  std::map<std::string, size_t> latest;
  auto note = [&](size_t k) {
    auto [it, fresh] = latest.emplace(steps[k].arm, k);
    if (!fresh) it->second = std::max(it->second, k);
  };
  for (size_t k = 0; k < steps.size(); ++k) {
    if (steps[k].kind != gate || (steps[k].index != m && steps[k].index != m + 1)) continue;
    note(k);
    for (size_t q = 0; q <= k; ++q) {
      if (steps[q].arm != steps[k].arm || steps[q].kind != gate) continue;
      for (size_t r = 0; r < steps.size(); ++r) {
        if (steps[r].kind == "rail_set" && steps[r].index == steps[q].index) note(r);
      }
    }
  }
  return latest;
}

std::vector<int> ModulesBeside(const Layout& layout, const std::vector<BayStep>& steps,
                               const std::string& arm, size_t si) {
  const std::string gate = RailStepBefore(layout);
  const bool sets = gate == "rail_set";
  const int stage = sets && si < steps.size() ? StageIndexOf(layout, steps[si]) : 0;
  auto stage_of_module = [&](int m) {
    for (const BayStep& s : steps) {
      if (s.kind == "module_set" && s.index == m) return StageIndexOf(layout, s);
    }
    return 0;
  };
  std::vector<int> out;
  for (int m : ModuleOrder(layout)) {
    const std::map<std::string, size_t> latest = BesideModuleLatest(steps, m, gate);
    auto it = latest.find(arm);
    if (it != latest.end() && it->second >= si) break;
    if (sets && stage_of_module(m) > stage) continue;
    out.push_back(m);
  }
  return out;
}

void LineBeside(const Layout& layout, const std::vector<BayStep>& steps, const ArmUse& arm,
                size_t si, int pallet_total, int taken, Built* b) {
  if (!layout.line) return;
  // takes_early (run 290): an arm that takes no module plans beside full
  // pallets, less what LineTaken counts as gone. The points are read where
  // the bay takes them, `taken` on (BuiltAfter takes `taken` off again).
  const int on = std::max(0, b->on_pallets - taken);
  b->on_pallets = LineTaken(layout, arm, 1, 0) == 0
                      ? pallet_total
                      : LineOnPallets(layout, arm, on, pallet_total) + b->on_pallets - on;
  const int stage = si < steps.size() ? StageIndexOf(layout, steps[si]) : 1 << 20;
  for (size_t k = 0; k < steps.size(); ++k) {
    const BayStep& s = steps[k];
    if ((s.kind != "module_set" && s.kind != "rail_set") || s.arm == arm.name) continue;
    if (k >= si && StageIndexOf(layout, s) > stage) continue;
    std::vector<int>& to = s.kind == "rail_set" ? b->rails : b->modules;
    if (std::find(to.begin(), to.end(), s.index) == to.end()) to.push_back(s.index);
  }
  std::sort(b->rails.begin(), b->rails.end());
  std::sort(b->modules.begin(), b->modules.end());
}

// ------------------------------------------------------------- the rules

bool TakesAhead(const Layout& layout, const BayStep& step) {
  return TakesEarly(layout) && step.kind == "module_take" && PairToolOf(layout, step.arm) != nullptr &&
         StageIndexOf(layout, step) > 0;
}

bool FirstRailEarly(const Layout& layout, const std::vector<BayStep>& steps,
                    const BayStep& step) {
  const int stage = StageIndexOf(layout, step);
  // takes_early (run 290): each arm's first take of the stage, rail or module.
  if (TakesEarly(layout) && (step.kind == "rail_take" || step.kind == "module_take")) {
    for (const BayStep& s : steps) {
      if (s.kind == step.kind && s.arm == step.arm && StageIndexOf(layout, s) == stage) {
        return s.number == step.number;
      }
    }
    return false;
  }
  if (!layout.first_rail_early || step.kind != "rail_take") return false;
  for (const BayStep& s : steps) {
    if (s.kind == "rail_take" && StageIndexOf(layout, s) == stage) return s.number == step.number;
  }
  return false;
}

int LineTaken(const Layout& layout, const ArmUse& arm, int taken, int before) {
  const bool takes = std::any_of(layout.work.begin(), layout.work.end(), [&](const Work& w) {
    return w.arm == arm.name && w.kind == "module_take";
  });
  if (!TakesEarly(layout) || takes) return taken;
  return std::max(0, before);
}

int LineSetBefore(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step) {
  if (!TakesEarly(layout) || step.kind != "module_set") return -1;
  const std::vector<int>& order = layout.order.modules;
  const auto at = std::find(order.begin(), order.end(), step.index);
  if (at == order.end() || at == order.begin()) return -1;
  const int stage = StageIndexOf(layout, step);
  for (const BayStep& q : steps) {
    if (q.kind == "module_set" && q.index == *(at - 1) && q.arm != step.arm &&
        StageIndexOf(layout, q) == stage) {
      return q.number;
    }
  }
  return -1;
}

int HeldRailSetAfter(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step) {
  if (!RailsHeld(layout) || step.kind != "rail_set") return -1;
  const std::vector<std::string>& arms = layout.line->held_after_swing;
  if (std::find(arms.begin(), arms.end(), step.arm) == arms.end()) return -1;
  const int stage = StageIndexOf(layout, step);
  int best = -1;
  size_t first = layout.order.modules.size();
  for (const BayStep& q : steps) {
    if (q.kind != "module_set" || StageIndexOf(layout, q) != stage) continue;
    const auto at = std::find(layout.order.modules.begin(), layout.order.modules.end(), q.index);
    const size_t k = static_cast<size_t>(at - layout.order.modules.begin());
    if (k < first) {
      first = k;
      best = q.number;
    }
  }
  return best;
}

std::vector<int> HeldUntil(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step) {
  std::vector<int> out;
  if (!HeldAtWorkStep(layout, step.kind, step.index)) return out;
  // A pair's second set holds both modules (layout/layout_pair.h, run 331).
  const int other = step.kind == "module_set" ? PairPartner(layout, step.index) : -1;
  for (const BayStep& q : steps) {
    const int qm = q.index / bay::kPinsPerModule;
    if (step.kind == "rail_set" ? q.kind == "strap_bolt" && q.index == step.index
                                : q.kind == "rivet" && (qm == step.index || qm == other) &&
                                      RivetHeld(layout, qm, q.index % bay::kPinsPerModule)) {
      out.push_back(q.number);
    }
  }
  return out;
}

bool BackThroughWay(const Layout& layout, const BayStep& step) {
  return layout.ways_when_clear && step.kind == "to_wait";
}

BayWhere InTransfer(const Layout& layout, int from, double u, const Built& built) {
  BayWhere w;
  w.built = built;
  const Eigen::Vector3d a = StageOffset(layout, from), b = StageOffset(layout, from + 1);
  w.bay = a + std::clamp(u, 0.0, 1.0) * (b - a);
  if (OnRoverLane(layout)) w.rover = w.bay;
  return w;
}

BayWhere GoingOut(const Layout& layout, double u, const Built& built) {
  BayWhere w;
  w.built = built;
  const Eigen::Vector3d way = WayOffsetAt(layout.bay_out.path, BayOutPathFraction(layout, u));
  w.bay = StageOffset(layout, StageCount(layout) - 1) + way;
  if (OnRoverLane(layout)) w.rover = w.bay;
  return w;
}

BayWhere ComingIn(const Layout& layout, double u) {
  BayWhere w;
  w.bay = WayOffsetAt(layout.tube_in.path, TubeInPathFraction(layout, u));
  if (OnRoverLane(layout)) w.rover = RoverOffsetInTubeIn(layout, u);
  return w;
}

Nearest AgainstTheBay(const LayoutScene& scene, mjData* d, const std::vector<MovingGeom>& moving,
                      const BayWhere& w, double far) {
  const LayoutHandles& H = scene.handles();
  std::vector<int> bay = H.tube_geoms;
  for (int r : w.built.rails) {
    if (r >= 0 && r < static_cast<int>(H.rail_geoms.size())) {
      bay.insert(bay.end(), H.rail_geoms[r].begin(), H.rail_geoms[r].end());
    }
  }
  for (int m : w.built.modules) {
    if (m >= 0 && m < static_cast<int>(H.module_geoms.size())) {
      bay.insert(bay.end(), H.module_geoms[m].begin(), H.module_geoms[m].end());
    }
  }
  const bool rover = OnRoverLane(scene.layout());
  std::vector<Obstacle> obstacles;
  for (int g : bay) obstacles.push_back({g, 0u, 0u});
  if (rover) {
    for (int g : H.holder_geoms) obstacles.push_back({g, 0u, 0u});
  }
  Shift(d, bay, w.bay);
  if (rover) Shift(d, H.holder_geoms, w.rover);
  const Nearest n = scene.LeastDistance(d, moving, obstacles, far);
  Shift(d, bay, -w.bay);
  if (rover) Shift(d, H.holder_geoms, -w.rover);
  return n;
}

// ------------------------------------------------------------ planning

Nearest AgainstWays(const LayoutScene& scene, mjData* d, const std::vector<MovingGeom>& moving,
                    const std::vector<WayWindow>& ways, double t, double far) {
  const Layout& L = scene.layout();
  for (const WayWindow& w : ways) {
    if (t < w.t0 || t >= w.t1) continue;
    const double u = w.still ? 0.0 : (t - w.t0) / (w.t1 - w.t0);
    return AgainstTheBay(scene, d, moving,
                         w.from < 0 ? ComingIn(L, u) : InTransfer(L, w.from, u, w.built), far);
  }
  return Nearest{};
}

double WaysHorizon(const std::vector<WayWindow>& ways, double end) {
  for (const WayWindow& w : ways) {
    if (!w.still && end >= w.t0 && end < w.t1) return w.t1;
  }
  return end;
}

WayWindow AheadWay(const Layout& layout, int stage, double from, double moved, const Built& built) {
  const double to = moved >= 0.0 && layout.staging ? moved - layout.staging->transfer_s : 1e9;
  return WayWindow{from, to, stage - 1, built, true};
}

ClearWays::ClearWays(const Layout& layout, const LayoutScene& scene, const PlanFigures& f,
                     double shift)
    : layout_(layout), scene_(scene), apart_(f.clearance_m + f.plan_pad_m),
      step_(f.sample_s), shift_(shift), data_(scene.MakeData()) {}

double ClearWays::Start(int from, const Built& built, double ready, double home,
                        const std::vector<ArmBack>& back, const PoseAtFn& pose) {
  const double span = from < 0 ? layout_.bay_out.time_s
                               : (layout_.staging ? layout_.staging->transfer_s : 0.0);
  if (from < 0) ready = std::max(ready, home - span);
  if (back.empty() || ready >= home) return std::max(ready, home);
  std::vector<double> key{static_cast<double>(from), ready, home};
  for (const ArmBack& b : back) key.insert(key.end(), {static_cast<double>(b.arm), b.t0, b.t1});
  auto it = cache_.find(key);
  if (it != cache_.end()) return it->second;
  double T = ready;
  while (T < home && !Clear(from, built, T, home, back, pose)) T += step_;
  return cache_[key] = std::min(T, home);
}

bool ClearWays::Clear(int from, const Built& built, double T, double home,
                      const std::vector<ArmBack>& back, const PoseAtFn& pose) {
  const double span = from < 0 ? layout_.bay_out.time_s
                               : (layout_.staging ? layout_.staging->transfer_s : 0.0);
  const double end = std::min(home, T + span);
  // The next tube comes in from NextTubeStart of this bay_out.
  const double next = from < 0 ? NextTubeStart(layout_, BayEvent{"bay_out", 0, T, T + span}) : 1e300;
  std::vector<double> times;
  for (double t = T; t < end; t += step_) times.push_back(t);
  for (long k = static_cast<long>(std::ceil((T + shift_) / step_));
       static_cast<double>(k) * step_ - shift_ < end; ++k) {
    times.push_back(static_cast<double>(k) * step_ - shift_);
  }
  std::sort(times.begin(), times.end());
  mjData* d = data_.get();
  for (double t : times) {
    const double u = span > 0.0 ? (t - T) / span : 1.0;
    const BayWhere w = from < 0 ? GoingOut(layout_, u, built) : InTransfer(layout_, from, u, built);
    const bool coming = t >= next && layout_.tube_in.time_s > 0.0;
    for (const ArmBack& b : back) {
      if (t >= b.t1 || t < b.t0) continue;
      const std::vector<MovingGeom>& set = pose(b.arm, t, d);
      mj_kinematics(&scene_.model(), d);
      if (AgainstTheBay(scene_, d, set, w, apart_).distance < apart_) return false;
      if (coming) {
        const double v = std::min(1.0, (t - next) / layout_.tube_in.time_s);
        if (AgainstTheBay(scene_, d, set, ComingIn(layout_, v), apart_).distance < apart_) {
          return false;
        }
      }
    }
  }
  return true;
}

// ------------------------------------------------------------ verifying

namespace {

// The bay of a plan's step number and the step, nullptr if none.
const BayStep* StepOf(const BayRun& run, int number, int* bay) {
  *bay = BayOfStep(number, run.stride);
  if (*bay < 0 || *bay >= run.Bays()) return nullptr;
  const int local = StepOfBay(number, run.stride);
  for (const BayStep& s : run.reports[*bay]->steps) {
    if (s.number == local) return &s;
  }
  return nullptr;
}

}  // namespace

bool OffWaitInWay(const BayRun& run, const Plan& plan, const BayEvent& e,
                  const std::vector<Segment>& segs, const Segment& s) {
  (void)plan;
  int bay = 0;
  const BayStep* own = StepOf(run, s.step, &bay);
  if (own == nullptr || e.bay < 0 || e.bay >= run.Bays()) return false;
  // A line's rovers back to back (layout/layout_line.h): an arm that works
  // the other bay in the lane is not held to this bay's ways; the verifier
  // measures it against both bays.
  if (BackToBack(*run.layouts[e.bay]) && bay != e.bay) return true;
  // R2: a to_wait step of the bay going out, through its bay_out and the
  // next bay's tube_in beside it (two rovers).
  if ((e.kind == "bay_out" && bay == e.bay) || (e.kind == "tube_in" && bay == e.bay - 1)) {
    if (BackThroughWay(*run.layouts[bay], *own)) return true;
  }
  if (bay != e.bay) return false;
  const Layout& L = *run.layouts[e.bay];
  // R10: in a later bay, before its clamp ends, a step that touches neither
  // the tube nor the bay, and a wait after it.
  if (e.bay > 0 && e.kind != "bay_out" && (s.kind == "wait" || !TouchesTheBay(own->kind))) {
    return true;
  }
  if (e.kind == "bay_out") return BackThroughWay(L, *own);
  if (e.bay != 0 || !AnyEarlyTake(L)) return false;
  // R1 in bay 0: from the start of the first stage's first rail take on.
  const std::vector<BayStep>& steps = run.reports[0]->steps;
  for (const BayStep& q : steps) {
    if (!FirstRailEarly(L, steps, q) || StageIndexOf(L, q) != 0) continue;
    const int number = StepNumberInBay(q.number, 0, run.stride);
    for (const Segment& g : segs) {
      if (g.step == number && g.kind != "wait") return s.t0 >= g.t0 - 1e-9;
    }
  }
  return false;
}

std::vector<std::string> WaysFaults(const LayoutScene& scene,
                                    const std::vector<const std::vector<std::unique_ptr<LayoutScene>>*>& bay_scenes,
                                    const BayRun& run, const Plan& plan, const VerifyOptions& options,
                                    std::string* least) {
  std::vector<std::string> out;
  bool any = false;
  for (const Layout* L : run.layouts) any = any || AnyEarlyTake(*L) || L->ways_when_clear;
  if (!any || plan.figures.sample_s <= 0.0) return out;
  const PlanPlayer player(scene, run, plan);
  DataPtr data = scene.MakeData();
  std::map<const LayoutScene*, DataPtr> twin_data;  // A mixed run's other layout (task 267).
  const double floor = plan.figures.clearance_m - options.tolerance_m;
  struct Least {
    double m = 1e300;
    std::string at;
  } held, back;
  const double dt = plan.figures.sample_s;
  // TakesAhead: each stage before a transfer, for the pair's takes of the stage after.
  std::vector<BayEvent> events = plan.events;
  for (const BayEvent& e : plan.events) {
    if (e.kind != "transfer" || e.bay < 0 || e.bay >= run.Bays()) continue;
    const Layout& L = *run.layouts[e.bay];
    if (!TakesEarly(L) || std::none_of(L.arms.begin(), L.arms.end(), [&](const ArmUse& a) {
          return PairToolOf(L, a.name) != nullptr;
        })) {
      continue;
    }
    BayEvent x = e;
    x.kind = "stage before its transfer";
    x.t1 = e.t0;
    for (const BayEvent& q : plan.events) {
      if (q.bay == e.bay && ((q.kind == "transfer" && q.to_stage == e.from_stage) ||
                             (q.kind == "clamp" && e.from_stage == 1))) {
        x.t0 = q.t1;
      }
    }
    events.push_back(x);
  }
  for (const BayEvent& e : events) {
    if (e.bay < 0 || e.bay >= run.Bays()) continue;
    const Layout& L = *run.layouts[e.bay];
    const bool ahead = e.kind == "stage before its transfer";
    const bool open = ahead || (e.kind == "transfer" && (AnyEarlyTake(L) || L.ways_when_clear)) ||
                      (e.kind == "bay_out" && L.ways_when_clear) ||
                      (e.bay == 0 && AnyEarlyTake(L) && (e.kind == "tube_in" || e.kind == "clamp"));
    if (!open) continue;
    const BayEvent* next_in = nullptr;
    for (const BayEvent& x : plan.events) {
      if (e.kind == "bay_out" && x.kind == "tube_in" && x.bay == e.bay + 1) next_in = &x;
    }
    std::set<std::string> said;
    const bool own = e.bay < static_cast<int>(bay_scenes.size()) && bay_scenes[e.bay] != nullptr &&
                     !bay_scenes[e.bay]->empty();
    const LayoutScene& sc = own ? *bay_scenes[e.bay]->front() : scene;
    if (&sc != &scene && !twin_data.count(&sc)) twin_data[&sc] = sc.MakeData();
    mjData* d = &sc != &scene ? twin_data[&sc].get() : data.get();
    for (long k = static_cast<long>(std::ceil(e.t0 / dt)); static_cast<double>(k) * dt < e.t1; ++k) {
      const double t = static_cast<double>(k) * dt;
      const WorldAt w = player.At(t);
      if (&sc == &scene) {
        player.SetPoses(w, d);
      } else {
        for (int i = 0; i < sc.ArmCount() && i < static_cast<int>(w.arms.size()); ++i) {
          ArmPose p;
          for (int j = 0; j < 6; ++j) p.q[j] = w.arms[i].config[j];
          p.track = w.arms[i].config[6];
          sc.SetPose(d, i, p);
        }
      }
      mj_kinematics(&sc.model(), d);
      BayWhere where;
      where.built = player.BuiltAt(w);
      where.bay = w.stage_offset + w.way_offset;
      where.rover = w.rover_offset;
      for (int i = 0; i < sc.ArmCount(); ++i) {
        const ArmAt& a = w.arms[i];
        const SceneArm& sa = sc.arm(i);
        bool at_wait = a.kind == "wait" && std::abs(a.config[6] - sa.wait_track) <= 1e-6;
        for (int j = 0; j < 6; ++j) at_wait = at_wait && std::abs(a.config[j] - sa.wait[j]) <= 1e-6;
        if (at_wait) continue;
        if (ahead) {  // Only a take of the stage after, ahead of its transfer.
          int sb = 0;
          const BayStep* q = StepOf(run, a.step, &sb);
          if (q == nullptr || sb != e.bay || !TakesAhead(L, *q) || StageIndexOf(L, *q) != e.to_stage - 1) continue;
        }
        const std::vector<MovingGeom> set = sc.Moving(i, a.tool, a.held);
        std::vector<std::pair<Nearest, std::string>> found;
        if (w.tube) found.push_back({AgainstTheBay(sc, d, set, where, 5.0), "the bay"});
        if (next_in != nullptr && t >= next_in->t0 && t < next_in->t1) {
          const double u = WayFraction(next_in->t0, next_in->t1 - next_in->t0, t);
          found.push_back({AgainstTheBay(sc, d, set, ComingIn(L, u), 5.0),
                           "the next tube coming in"});
        }
        for (const auto& [n, what] : found) {
          const std::string at = Fmt("%.4f m, bay %d, %s at %.3f s, arm %s %s, %s", n.distance,
                                     e.bay, e.kind.c_str(), t, sa.use->name.c_str(),
                                     a.held.empty() ? "holding nothing" : ("holding " + a.held).c_str(),
                                     sc.PairText(n).c_str());
          Least& l = a.held.empty() ? back : held;
          if (n.distance < l.m) l = {n.distance, at};
          if (n.distance < floor && said.insert(sa.use->name).second) {
            out.push_back(Fmt("arm %s, off its wait pose during %s of bay %d (%.3f to %.3f s), "
                              "comes within %.4f m of %s at %.3f s (%s), under clearance_m",
                              sa.use->name.c_str(), e.kind.c_str(), e.bay, e.t0, e.t1, n.distance,
                              what.c_str(), t, sc.PairText(n).c_str()));
          }
        }
      }
    }
  }
  if (least != nullptr) {
    *least = "held " + (held.at.empty() ? std::string("none") : held.at) + "; holding nothing " +
             (back.at.empty() ? std::string("none") : back.at);
  }
  return out;
}

}  // namespace cell::layout
