// See layout/layout_bays.h: bays planned back to back.

#include "layout/layout_bays.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <memory>
#include <set>
#include <utility>

#include "layout/layout_plan_stages.h"
#include "layout/layout_rover.h"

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

const BayEvent* FindEvent(const std::vector<BayEvent>& events,
                          const std::string& kind) {
  for (const BayEvent& e : events) {
    if (e.kind == kind) return &e;
  }
  return nullptr;
}

Eigen::Vector3d At(const std::vector<Vec3>& path, size_t i) {
  return {path[i][0], path[i][1], path[i][2]};
}

}  // namespace

// ------------------------------------------------------------ numbering

int ModulesPerBay(const CheckReport& report) {
  int n = 0;
  for (const BayStep& s : report.steps) n += s.kind == "module_take" ? 1 : 0;
  return n;
}

int StepNumberInBay(int number, int bay, int steps_per_bay) {
  return number > 0 ? number + bay * steps_per_bay : number;
}

int BayOfStep(int number, int steps_per_bay) {
  if (number <= 0 || steps_per_bay <= 0) return 0;
  return (number - 1) / steps_per_bay;
}

int StepOfBay(int number, int steps_per_bay) {
  if (number <= 0 || steps_per_bay <= 0) return number;
  return (number - 1) % steps_per_bay + 1;
}

int PointIndexInBay(const BayStep& step, int bay, int modules_per_bay) {
  return step.kind == "module_take" ? step.index + bay * modules_per_bay
                                    : step.index;
}

std::vector<StepInBay> StepsOfBays(const CheckReport& report, int bays) {
  const int n = static_cast<int>(report.steps.size());
  const int per_bay = ModulesPerBay(report);
  std::vector<StepInBay> out;
  out.reserve(static_cast<size_t>(std::max(0, bays)) * report.steps.size());
  for (int b = 0; b < bays; ++b) {
    for (const BayStep& s : report.steps) {
      StepInBay x{b, s};
      x.step.number = StepNumberInBay(s.number, b, n);
      x.step.index = PointIndexInBay(s, b, per_bay);
      out.push_back(std::move(x));
    }
  }
  return out;
}

Built BuiltInBay(Built bay0, int bay, int modules_per_bay) {
  return BuiltAfter(std::move(bay0), bay * modules_per_bay);
}

int PointIndexAfter(const BayStep& step, int taken) {
  return step.kind == "module_take" ? step.index + taken : step.index;
}

Built BuiltAfter(Built bay0, int taken) {
  bay0.on_pallets = std::max(0, bay0.on_pallets - taken);
  return bay0;
}

BayRun SameBays(const Layout& layout, const CheckReport& report, int bays) {
  const size_t n = static_cast<size_t>(std::max(1, bays));
  return BaysOf(std::vector<const Layout*>(n, &layout),
                std::vector<const CheckReport*>(n, &report));
}

BayRun BaysOf(const std::vector<const Layout*>& layouts,
              const std::vector<const CheckReport*>& reports) {
  BayRun run;
  run.layouts = layouts;
  run.reports = reports;
  int taken = 0;
  for (size_t b = 0; b < reports.size(); ++b) {
    run.stride = std::max(run.stride, static_cast<int>(reports[b]->steps.size()));
    const int takes = ModulesPerBay(*reports[b]);
    // Fewer modules left than the bay takes: a full set of pallets.
    if (b > 0 && taken + takes > PointCount(*layouts[b], "module_take")) taken = 0;
    run.taken.push_back(taken);
    taken += takes;
  }
  return run;
}

std::vector<StepInBay> StepsOfBays(const BayRun& run) {
  std::vector<StepInBay> out;
  for (int b = 0; b < run.Bays(); ++b) {
    for (const BayStep& s : run.reports[b]->steps) {
      StepInBay x{b, s};
      x.step.number = StepNumberInBay(s.number, b, run.stride);
      x.step.index = PointIndexAfter(s, run.taken[b]);
      out.push_back(std::move(x));
    }
  }
  return out;
}

// ---------------------------------------------------------------- the ways

Eigen::Vector3d WayOffsetAt(const std::vector<Vec3>& path, double u) {
  if (path.empty()) return Eigen::Vector3d::Zero();
  double total = 0.0;
  for (size_t i = 1; i < path.size(); ++i) total += (At(path, i) - At(path, i - 1)).norm();
  u = std::clamp(u, 0.0, 1.0);
  if (total <= 0.0) return At(path, path.size() - 1);
  double left = u * total;
  for (size_t i = 1; i < path.size(); ++i) {
    const double piece = (At(path, i) - At(path, i - 1)).norm();
    if (left <= piece && piece > 0.0) {
      return At(path, i - 1) + (At(path, i) - At(path, i - 1)) * (left / piece);
    }
    left -= piece;
  }
  return At(path, path.size() - 1);
}

double WayFraction(double t0, double span, double t) {
  return span > 0.0 ? (t - t0) / span : 1.0;
}

namespace {

// The rover's moves on "rover_lane", with the stages' offsets.
RoverMoves MovesOfTheRover(const Layout& layout) {
  std::vector<double> offsets = {0.0};
  if (layout.staging) {
    offsets.clear();
    for (const Stage& s : StagesOf(layout)) offsets.push_back(s.tube_offset_m);
  }
  return RoverMovesOf(*layout.rover, offsets);
}

// Of `u` of a way of `total` seconds whose path takes [from, to] of them.
double PartOf(double u, double total, double from, double to) {
  if (!(total > 0.0) || !(to > from)) return std::clamp(u, 0.0, 1.0);
  return std::clamp((u * total - from) / (to - from), 0.0, 1.0);
}

}  // namespace

double TubeInPathFraction(const Layout& layout, double u) {
  if (!OnRoverLane(layout) || !layout.rover) return u;
  const RoverMoves m = MovesOfTheRover(layout);
  const double grip = TwoRovers(layout) ? 0.0 : RoverValue(*layout.rover, "grip_close_s");
  return PartOf(u, m.tube_in_s, m.back_s + grip, m.tube_in_s);
}

double BayOutPathFraction(const Layout& layout, double u) {
  if (!OnRoverLane(layout) || !layout.rover) return u;
  const RoverMoves m = MovesOfTheRover(layout);
  const double release = TwoRovers(layout) ? 0.0 : RoverValue(*layout.rover, "grip_release_s");
  return PartOf(u, m.bay_out_s, 0.0, m.bay_out_s - release);
}

Eigen::Vector3d RoverOffsetInTubeIn(const Layout& layout, double u) {
  if (!OnRoverLane(layout) || !layout.rover) return Eigen::Vector3d::Zero();
  const RoverMoves m = MovesOfTheRover(layout);
  const Eigen::Vector3d feeder = WayOffsetAt(layout.tube_in.path, 0.0);
  if (u * m.tube_in_s < m.back_s) {
    const Eigen::Vector3d drop_off = WayOffsetAt(layout.bay_out.path, 1.0) +
                                     StageOffset(layout, StageCount(layout) - 1);
    const double v = m.back_s > 0.0 ? u * m.tube_in_s / m.back_s : 1.0;
    return drop_off + (feeder - drop_off) * std::clamp(v, 0.0, 1.0);
  }
  return WayOffsetAt(layout.tube_in.path, TubeInPathFraction(layout, u));
}

double NextTubeStart(const Layout& layout, const BayEvent& bay_out) {
  return TwoRovers(layout) ? bay_out.t0 : bay_out.t1;
}

double HolderEmptyAt(const Layout& layout, const BayEvent& bay_out) {
  const std::vector<Vec3>& path = layout.bay_out.path;
  if (path.size() < 2) return bay_out.t1;
  double total = 0.0;
  for (size_t i = 1; i < path.size(); ++i) total += (At(path, i) - At(path, i - 1)).norm();
  if (total <= 0.0) return bay_out.t1;
  const double lift = (At(path, 1) - At(path, 0)).norm();
  return bay_out.t0 + (bay_out.t1 - bay_out.t0) * lift / total;
}

// ------------------------------------------------------------ joining

// Two instants of one joint clock closer than this are the same.
constexpr double kJoinEps = 1e-6;

double ArmShift(double tube_start, double clamp_end, const BayEvent& last_out) {
  return tube_start + std::max(0.0, last_out.t1 - (tube_start + clamp_end));
}

Plan JoinBays(const std::vector<Plan>& bays, int steps_per_bay,
              const NextTubeStartFn& next_start) {
  if (bays.size() <= 1) return bays.empty() ? Plan{} : bays.front();
  Plan out = bays.front();
  out.bays = static_cast<int>(bays.size());
  out.events.clear();
  out.steps.clear();
  out.phases.clear();
  for (ArmPlan& a : out.arms) a.segments.clear();
  BayEvent last_out;
  for (size_t bi = 0; bi < bays.size(); ++bi) {
    const int b = static_cast<int>(bi);
    const Plan& p = bays[bi];
    out.complete = out.complete && p.complete;
    // The tube's and the clamp's offset, and the arms' (with release and
    // bay_out): no arm starts before the previous bay has gone out.
    double start = 0.0, shift = 0.0;
    if (b > 0) {
      start = next_start(last_out);
      const BayEvent* clamp = FindEvent(p.events, "clamp");
      shift = ArmShift(start, clamp != nullptr ? clamp->t1 : 0.0, last_out);
    }
    std::set<int> early;  // The steps of tube_in and clamp.
    for (BayEvent e : p.events) {
      const bool first = e.kind == "tube_in" || e.kind == "clamp";
      if (first) early.insert(e.step);
      const double by = first ? start : shift;
      e.t0 += by;
      e.t1 += by;
      e.step = StepNumberInBay(e.step, b, steps_per_bay);
      e.bay = b;
      if (e.kind == "bay_out") last_out = e;
      out.events.push_back(e);
    }
    for (StepTime s : p.steps) {
      const double by = s.arm.empty() && early.count(s.number) ? start : shift;
      s.start += by;
      s.end += by;
      s.number = StepNumberInBay(s.number, b, steps_per_bay);
      s.bay = b;
      out.steps.push_back(s);
    }
    for (PhaseTime ph : p.phases) {
      ph.bay = b;
      // The arms' wait for the bay before to be out counts in the rails.
      if (ph.name == "rails") ph.planned_s += shift - start;
      out.phases.push_back(ph);
    }
    for (size_t a = 0; a < out.arms.size() && a < p.arms.size(); ++a) {
      std::vector<Segment>& row = out.arms[a].segments;
      for (size_t k = 0; k < p.arms[a].segments.size(); ++k) {
        Segment g = p.arms[a].segments[k];
        g.t0 += shift;
        g.t1 += shift;
        g.step = StepNumberInBay(g.step, b, steps_per_bay);
        if (k == 0 && !row.empty() && g.t0 < row.back().t1 - kJoinEps &&
            (g.kind != "wait" || g.t1 < row.back().t1 - kJoinEps)) {
          // The arm starts bay b before its row of bay b-1 ends; that row's
          // trailing waits end where bay b starts.
          while (row.size() > 1 && row.back().kind == "wait" && row.back().t0 >= g.t0 - kJoinEps) {
            row.pop_back();
          }
          if (row.back().kind == "wait") row.back().t1 = std::max(row.back().t0, g.t0);
          if (std::abs(row.back().t1 - g.t0) <= kJoinEps) g.t0 = row.back().t1;
        }
        if (k == 0 && !row.empty()) {
          const double end = row.back().t1;
          if (g.t0 < end && g.kind == "wait") {
            g.t0 = end;
          } else if (g.t0 > end) {
            if (row.back().kind == "wait") {
              row.back().t1 = g.t0;
            } else {
              Segment w;
              w.kind = "wait";
              w.step = g.step;
              w.t0 = end;
              w.t1 = g.t0;
              w.tool = row.back().tool;
              w.held = row.back().held;
              w.path = {row.back().path.back()};
              w.reason = "for the next bay";
              row.push_back(w);
            }
          }
        }
        row.push_back(std::move(g));
      }
    }
  }
  return out;
}

CycleFigures CycleFiguresOf(const Plan& plan) {
  CycleFigures c;
  const BayEvent* first_in = nullptr;
  std::vector<const BayEvent*> outs;  // Each bay's bay_out, by bay.
  for (const BayEvent& e : plan.events) {
    if (e.kind == "tube_in" && e.bay == 0 && first_in == nullptr) first_in = &e;
    if (e.kind != "bay_out" || e.bay < 0) continue;
    if (outs.size() <= static_cast<size_t>(e.bay)) outs.resize(e.bay + 1, nullptr);
    outs[e.bay] = &e;
  }
  if (first_in == nullptr || outs.empty() || outs.front() == nullptr) return c;
  for (const BayEvent* e : outs) {
    if (e == nullptr) return c;
  }
  c.bays = static_cast<int>(outs.size());
  c.one_bay_s = outs.front()->t1 - first_in->t0;
  c.cycle_s = (outs.back()->t1 - first_in->t0) / c.bays;
  c.interval_s = c.bays > 1 ? outs.back()->t1 - outs[outs.size() - 2]->t1 : 0.0;
  return c;
}

Changeover ChangeoverOf(const Layout& layout, const Plan& plan, int upto) {
  Changeover c;
  const int bays = std::max(1, plan.bays);
  std::vector<const BayEvent*> in(bays, nullptr), out(bays, nullptr);
  for (const BayEvent& e : plan.events) {
    if (e.bay < 0 || e.bay >= bays) continue;
    if (e.kind == "tube_in") in[e.bay] = &e;
    if (e.kind == "bay_out") out[e.bay] = &e;
  }
  for (int b = 0; b < bays; ++b) {
    if (in[b] == nullptr || out[b] == nullptr) return Changeover{};
    c.modules.push_back(plan.bay_modules.empty() ? BayModules(layout) : plan.bay_modules[b]);
    const double next = b + 1 < bays ? in[b + 1]->t0 : NextTubeStart(layout, *out[b]);
    c.interval_s.push_back(next - in[b]->t0);
  }
  std::map<int, std::pair<double, int>> sum;  // By count: steady intervals and how many.
  for (int b = 1; b < bays; ++b) {
    if (c.modules[b] != c.modules[b - 1]) continue;
    sum[c.modules[b]].first += c.interval_s[b];
    sum[c.modules[b]].second += 1;
  }
  for (const auto& [m, s] : sum) c.steady_s[m] = s.first / s.second;
  for (int b = 1; b < bays; ++b) {
    const std::pair<int, int> key{c.modules[b - 1], c.modules[b]};
    if (key.first == key.second || c.changeover_s.count(key) || !c.steady_s.count(key.second)) {
      continue;
    }
    c.changeover_s[key] = c.interval_s[b] - c.steady_s[key.second];
  }
  const int last = upto < 0 || upto >= bays ? bays - 1 : upto;
  c.span_s = out[last]->t1 - in[0]->t0;
  for (int b = 0; b <= last; ++b) c.span_modules += c.modules[b];
  return c;
}

// ------------------------------------------------------------ early steps

bool TouchesTheBay(const std::string& kind) {
  return kind != "rail_take" && kind != "module_take" && kind != "pins_take" &&
         kind != "tool_change";
}

Nearest AgainstTheTubeComingIn(const LayoutScene& scene, mjData* d,
                               const std::vector<MovingGeom>& moving, double u, double far) {
  const std::vector<int>& tube = scene.handles().tube_geoms;
  const Eigen::Vector3d off = WayOffsetAt(scene.layout().tube_in.path, u);
  std::vector<Obstacle> obstacles;
  for (int g : tube) {
    obstacles.push_back({g, 0u, 0u});
    for (int c = 0; c < 3; ++c) d->geom_xpos[3 * g + c] += off[c];
  }
  const Nearest n = scene.LeastDistance(d, moving, obstacles, far);
  for (int g : tube) {
    for (int c = 0; c < 3; ++c) d->geom_xpos[3 * g + c] -= off[c];
  }
  return n;
}

// ------------------------------------------------------------ checking

std::vector<std::string> BetweenBays(const LayoutScene& scene, const Plan& plan,
                                     const CheckReport& report, double tolerance_s,
                                     double tolerance_m) {
  return BetweenBays(scene, plan, SameBays(scene.layout(), report, plan.bays), tolerance_s,
                     tolerance_m);
}

std::vector<std::string> BetweenBays(const LayoutScene& scene, const Plan& plan,
                                     const BayRun& run, double tolerance_s,
                                     double tolerance_m) {
  std::vector<std::string> out;
  if (plan.bays <= 1) return out;
  const int steps_per_bay = run.stride;
  std::vector<std::map<int, std::string>> kind_of(run.reports.size());  // By bay, by number.
  for (size_t b = 0; b < run.reports.size(); ++b) {
    for (const BayStep& s : run.reports[b]->steps) kind_of[b][s.number] = s.kind;
  }
  auto touches = [&](int number) {
    const size_t b = static_cast<size_t>(BayOfStep(number, steps_per_bay));
    if (b >= kind_of.size()) return true;
    auto it = kind_of[b].find(StepOfBay(number, steps_per_bay));
    return it == kind_of[b].end() || TouchesTheBay(it->second);
  };
  auto event = [&](int bay, const char* kind) -> const BayEvent* {
    for (const BayEvent& e : plan.events) {
      if (e.bay == bay && e.kind == kind) return &e;
    }
    return nullptr;
  };
  const Layout& L = scene.layout();
  for (int b = 1; b < plan.bays; ++b) {
    const BayEvent* last = event(b - 1, "bay_out");
    const BayEvent* in = event(b, "tube_in");
    const BayEvent* clamp = event(b, "clamp");
    if (last == nullptr || in == nullptr || clamp == nullptr) continue;  // The verifier says so.
    if (TwoRovers(L)) {
      // A second rover brings the tube: it follows the bay out, never
      // ahead of it (layout/layout_rover.h, "Two rovers").
      if (in->t0 < last->t0 - tolerance_s) {
        out.push_back(Fmt("bay %d: tube_in starts at %.3f s, before bay %d's bay_out starts at "
                          "%.3f s (the second rover follows the first in)",
                          b, in->t0, b - 1, last->t0));
      }
    }
    const double empty = HolderEmptyAt(L, *last);
    if (!TwoRovers(L) && in->t0 < empty - tolerance_s) {
      out.push_back(Fmt("bay %d: tube_in starts at %.3f s, before the holder is empty at %.3f s "
                        "(bay %d lifted out of the saddles)",
                        b, in->t0, empty, b - 1));
    }
    if (!TwoRovers(L) && in->t0 < last->t1 - tolerance_s) {
      out.push_back(Fmt("bay %d: tube_in starts at %.3f s, before bay %d's bay_out ends at "
                        "%.3f s, and the ways share their zone or unit",
                        b, in->t0, b - 1, last->t1));
    }
    for (const ArmPlan& a : plan.arms) {
      // R10: no arm starts a step of bay b before bay b-1's bay_out ends.
      for (const Segment& g : a.segments) {
        if (g.kind == "wait" || BayOfStep(g.step, steps_per_bay) != b ||
            g.t0 >= last->t1 - tolerance_s) {
          continue;
        }
        out.push_back(Fmt("bay %d: arm %s starts its %s of step %d at %.3f s, before bay %d's "
                          "bay_out ends at %.3f s",
                          b, a.name.c_str(), g.kind.c_str(), g.step, g.t0, b - 1, last->t1));
        break;
      }
      for (const Segment& g : a.segments) {
        if (g.kind == "wait" || BayOfStep(g.step, steps_per_bay) != b ||
            g.t0 >= clamp->t1 - tolerance_s || !touches(g.step)) {
          continue;
        }
        out.push_back(Fmt("bay %d: arm %s starts its %s of step %d at %.3f s, before the "
                          "bay's clamp ends at %.3f s",
                          b, a.name.c_str(), g.kind.c_str(), g.step, g.t0, clamp->t1));
        break;
      }
    }
  }
  return out;
}

// ------------------------------------------------------------ planning

PlanResult PlanBays(const Layout& layout, const Layout* twin, const ModelPaths& paths,
                    const PlanOptions& options, const PlanOneBayFn& plan_bay,
                    std::vector<CheckReport>* reports) {
  if (reports->empty()) reports->push_back(CheckLayout(layout, paths));
  if (!reports->front().error.empty() || !reports->front().pass) {
    return plan_bay(0, layout, reports->front(), BayClock{});
  }
  PlanResult out;
  const std::vector<int>& counts = options.bay_modules;
  const int bays = counts.empty() ? std::max(1, options.bays) : static_cast<int>(counts.size());
  std::vector<const Layout*> layouts;
  for (int b = 0; b < bays; ++b) {
    const bool own = counts.empty() || counts[b] == BayModules(layout);
    if (!own && (twin == nullptr || BayModules(*twin) != counts[b])) {
      out.faults.push_back(Fmt("bay %d: no layout of %d modules: the layout's bay has %d%s", b,
                               counts[b], BayModules(layout),
                               twin == nullptr ? " and there is no twin" : ", its twin's another"));
      return out;
    }
    layouts.push_back(own ? &layout : twin);
  }
  if (std::find(layouts.begin(), layouts.end(), twin) != layouts.end()) {
    if (reports->size() < 2) reports->push_back(CheckLayout(*twin, paths));
    if (!reports->back().error.empty() || !reports->back().pass) {
      return plan_bay(0, *twin, reports->back(), BayClock{});
    }
  }
  std::vector<const CheckReport*> of;
  for (const Layout* l : layouts) of.push_back(l == &layout ? &reports->front() : &reports->back());
  const BayRun run = BaysOf(layouts, of);
  std::string error;
  const std::unique_ptr<LayoutScene> scene = LayoutScene::Load(
      LayoutOfStage(layout, 0), paths, reports->front().joint_margin_deg, &error);
  if (!scene) {
    out.faults.push_back("the scene could not be loaded: " + error);
    return out;
  }
  const int n = run.stride;
  const double clamp_end = layout.tube_in.time_s + layout.holder.clamp_s;
  std::vector<Plan> plans;
  std::vector<double> starts;  // Each bay's tube_in on the joint clock.
  BayEvent last_out;
  for (int b = 0; b < bays; ++b) {
    // Where the bay's arms start on the joint clock, so that its schedule
    // is sampled at the instants the verifier samples.
    double start = 0.0;
    BayClock clock;
    if (b > 0) {
      // The next tube once the bay before is out (one rover takes both
      // ways), or with it when a second rover follows the first in.
      start = NextTubeStart(layout, last_out);
      clock.shift = ArmShift(start, clamp_end, last_out);
      clock.tube_start = start - clock.shift;
      clock.early = options.early_steps;
      clock.early_from = std::max(start, last_out.t1) - clock.shift;
    }
    clock.taken = run.taken[b];
    const double shift = clock.shift;
    PlanResult r = plan_bay(b, *run.layouts[b], *run.reports[b], clock);
    for (MoveRow row : r.rows) {
      row.step = StepNumberInBay(row.step, b, n);
      out.rows.push_back(std::move(row));
    }
    out.queries += r.queries;
    for (const std::string& f : r.faults) out.faults.push_back(Fmt("bay %d: %s", b, f.c_str()));
    if (!r.plan.complete) {
      out.plan = std::move(r.plan);
      return out;
    }
    const BayEvent* bay_out = FindEvent(r.plan.events, "bay_out");
    if (bay_out != nullptr) {
      last_out = *bay_out;
      last_out.t0 += shift;
      last_out.t1 += shift;
    }
    starts.push_back(start);
    plans.push_back(std::move(r.plan));
  }
  size_t next = 1;
  out.plan = JoinBays(plans, n, [&](const BayEvent&) { return starts[next++]; });
  return out;
}

PlanResult PlanRun(const Layout& layout, const Layout* twin, const ModelPaths& paths,
                   const std::string& layout_sha256, const std::string& twin_sha256,
                   const PlanOptions& options) {
  const auto t0 = std::chrono::steady_clock::now();
  std::vector<CheckReport> reports;
  PlanResult r = PlanBays(
      layout, twin, paths, options,
      [&](int bay, const Layout& l, const CheckReport& report, const BayClock& clock) {
        return PlanOneBay(l, paths, layout_sha256, options, bay, report, clock);
      },
      &reports);
  r.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (!options.bay_modules.empty()) {
    // A mixed run is the layout's plan, whatever its first bay, and names its twin.
    r.plan.layout = layout.name;
    r.plan.layout_sha256 = layout_sha256;
    r.plan.bays = static_cast<int>(options.bay_modules.size());
    r.plan.bay_modules = options.bay_modules;
    r.plan.twin = twin != nullptr ? twin->name : "";
    r.plan.twin_sha256 = twin != nullptr ? twin_sha256 : "";
  }
  if (!r.plan.complete) return r;
  const char* skip = std::getenv("PLAN_SKIP_VERIFY");
  if (skip != nullptr && std::string(skip) == "1") {
    r.faults.push_back("not verified (PLAN_SKIP_VERIFY=1)");
    r.plan.complete = false;
    return r;
  }
  r.verify = VerifyRunWithReports(layout, twin, paths, r.plan, layout_sha256, twin_sha256,
                                  reports.front(), reports.size() > 1 ? &reports.back() : nullptr);
  for (const std::string& v : r.verify.faults) r.faults.push_back("verify: " + v);
  r.plan.complete = r.verify.ok && r.verify.faults.empty();
  return r;
}

}  // namespace cell::layout
