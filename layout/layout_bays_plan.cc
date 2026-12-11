// See layout/layout_plan.h (PlanBays, PlanRun): bays planned back to back,
// split out of layout_bays.cc (run 214) because they call the planner and the
// verifier, which the rest of layout_bays.cc, the player's, must not.

#include <algorithm>
#include <chrono>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <utility>

#include "layout/layout_line.h"
#include "layout/layout_plan.h"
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

}  // namespace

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
  std::vector<double> shifts;  // Each bay's arms' (a line's rovers back to back).
  std::vector<double> busy(layout.arms.size(), 0.0);  // Each arm's work's end, joint clock.
  double last_stage = 0.0;     // When the bay before reached its last stage.
  const bool line = BackToBack(layout);
  BayEvent last_out;
  for (int b = 0; b < bays; ++b) {
    // Where the bay's arms start on the joint clock, so that its schedule
    // is sampled at the instants the verifier samples.
    double start = 0.0;
    BayClock clock;
    if (b > 0 && line) {
      // A line (layout/layout_line.h): the next tube comes up once the bay
      // before is at its last stage; its arms are put off once it is
      // planned (LineShift), by whole samples, so the grid holds.
      start = last_stage;
      clock.shift = start;
      clock.tube_start = 0.0;
      clock.early = false;
    } else if (b > 0) {
      // The next tube once the bay before is out (one rover takes both
      // ways), or with it when a second rover follows the first in.
      start = NextTubeStart(layout, last_out);
      clock.shift = ArmShift(start, clamp_end, last_out);
      clock.tube_start = start - clock.shift;
      clock.early = options.early_steps;
      clock.early_from = std::max(start, last_out.t1) - clock.shift;
    }
    clock.taken = run.taken[b];
    clock.taken_before = b > 0 && run.taken[b] > 0 ? run.taken[b - 1] : 0;
    double shift = clock.shift;
    PlanResult r = plan_bay(b, *run.layouts[b], *run.reports[b], clock);
    if (b > 0 && line && r.plan.complete) {
      shift = LineShift(r.plan, start, busy, last_out, layout.sample_s.value_or(0.05));
    }
    shifts.push_back(shift);
    if (line && r.plan.complete) {
      last_stage = LastTransferEnd(r.plan, -1) + shift;
      for (size_t a = 0; a < r.plan.arms.size() && a < busy.size(); ++a) {
        for (const Segment& g : r.plan.arms[a].segments) {
          if (g.kind != "wait") busy[a] = std::max(busy[a], g.t1 + shift);
        }
      }
    }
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
  out.plan = JoinBays(plans, n, [&](const BayEvent&) { return starts[next++]; },
                     line ? &shifts : nullptr);
  if (line) {
    out.bay_plans = std::move(plans);
    out.bay_starts = std::move(starts);
    out.bay_shifts = std::move(shifts);
    out.bay_stride = n;
  }
  return out;
}

namespace {

// A line back to back (run 290): LineShift puts each bay's arms off until
// each arm's own work on the bay before has ended, not until the other arms'
// work there is clear of them; a bay's first rails may then pass a module arm
// still at the bay before's last stop. When the verifier finds two arms
// closer than the clearance at an instant of a later bay's step, that bay and
// every bay after it are put off by kLineDelayS and joined again (the bays'
// plans hold: they move by whole samples), at most kLineDelayTries times.
// 80 since task 500: a module arm that holds its module until all four of its
// rivets are set keeps the next tube waiting 19-20 s (38 tries on seed 1, past
// 40 on seed 2); a plan that verified within 40 tries is unchanged.
constexpr double kLineDelayS = 0.5;
constexpr int kLineDelayTries = 80;

// The bay (>= 1) of the first fault of two arms too close, or -1.
int LineClashBay(const std::vector<std::string>& faults, int steps_per_bay) {
  for (const std::string& f : faults) {
    const size_t at = f.find("(step ");
    if (at == std::string::npos || f.find(" and arm ") == std::string::npos ||
        f.find("below") == std::string::npos) {
      continue;
    }
    const int step = std::atoi(f.c_str() + at + 6);
    const int bay = BayOfStep(step, steps_per_bay);
    return std::max(bay, 1);
  }
  return -1;
}

// The later bay (>= 1) whose tube an arm of the bay before comes too near
// once that tube has started in (run 303: module_arm_b swinging its last
// module over the rail station, where the next tube lies), or -1. That bay is
// put off whole, its tube and its arms, by kLineDelayS.
int LineTubeBay(const std::vector<std::string>& faults, const Plan& plan, int steps_per_bay) {
  for (const std::string& f : faults) {
    const size_t at = f.find("(step ");
    if (at == std::string::npos || f.find(" to bay_tube at ") == std::string::npos ||
        f.find(" and arm ") != std::string::npos || f.rfind("at ", 0) != 0) {
      continue;
    }
    const double t = std::atof(f.c_str() + 3);
    const int later = BayOfStep(std::atoi(f.c_str() + at + 6), steps_per_bay) + 1;
    for (const BayEvent& e : plan.events) {
      if (e.kind == "tube_in" && e.bay == later && t >= e.t0) return later;
    }
  }
  return -1;
}

}  // namespace

PlanResult PlanRun(const Layout& layout, const Layout* twin, const ModelPaths& paths,
                   const std::string& layout_sha256, const std::string& twin_sha256,
                   const PlanOptions& options) {
  const auto t0 = std::chrono::steady_clock::now();
  std::vector<CheckReport> reports;
  // A line's mixed run (run 295): its bays are planned on the layouts with
  // their pallets' points named in the run's order (NameLineRunPoints). The
  // checker's reports are the layouts' as read (their steps, whose takes are
  // each bay's own), with the work points solved on the named layouts (a
  // take's pose at its point); the verifier names the layouts again.
  Layout named = layout, named_twin = twin != nullptr ? *twin : Layout{};
  const bool renamed = twin != nullptr && !options.bay_modules.empty() &&
                       NameLineRunPoints(options.bay_modules, &named, &named_twin);
  if (renamed) {
    reports.push_back(CheckLayout(layout, paths));
    reports.back().points = CheckLayout(named, paths).points;
    reports.push_back(CheckLayout(*twin, paths));
    reports.back().points = CheckLayout(named_twin, paths).points;
  }
  PlanResult r = PlanBays(
      renamed ? named : layout, renamed ? &named_twin : twin, paths, options,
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
  const int n = r.bay_stride;
  for (int tries = 0; n > 0 && tries < kLineDelayTries; ++tries) {
    const int arms_bay = LineClashBay(r.verify.faults, n);
    const int tube_bay = arms_bay < 1 ? LineTubeBay(r.verify.faults, r.plan, n) : -1;
    const int bay = arms_bay >= 1 ? arms_bay : tube_bay;
    if (bay < 1 || bay >= static_cast<int>(r.bay_plans.size())) break;
    for (size_t b = static_cast<size_t>(bay); b < r.bay_plans.size(); ++b) {
      r.bay_shifts[b] += kLineDelayS;
      if (b > static_cast<size_t>(bay) || tube_bay == bay) r.bay_starts[b] += kLineDelayS;
    }
    size_t next = 1;
    Plan again = JoinBays(r.bay_plans, n, [&](const BayEvent&) { return r.bay_starts[next++]; },
                          &r.bay_shifts);
    again.layout = r.plan.layout;
    again.layout_sha256 = r.plan.layout_sha256;
    again.bays = r.plan.bays;
    again.bay_modules = r.plan.bay_modules;
    again.twin = r.plan.twin;
    again.twin_sha256 = r.plan.twin_sha256;
    r.plan = std::move(again);
    r.faults.push_back(Fmt(tube_bay == bay ? "line: bay %d put off %.2f s more, its tube too close to the bay before's arms"
                                           : "line: bay %d put off %.2f s more, its arms too close to the bay before's",
                           bay, kLineDelayS));
    r.verify = VerifyRunWithReports(layout, twin, paths, r.plan, layout_sha256, twin_sha256,
                                    reports.front(), reports.size() > 1 ? &reports.back() : nullptr);
  }
  for (const std::string& v : r.verify.faults) r.faults.push_back("verify: " + v);
  r.plan.complete = r.verify.ok && r.verify.faults.empty();
  return r;
}

}  // namespace cell::layout
