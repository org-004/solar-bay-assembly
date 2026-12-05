// See layout/layout_plan.h (PlanBays, PlanRun): bays planned back to back,
// split out of layout_bays.cc (run 214) because they call the planner and the
// verifier, which the rest of layout_bays.cc, the player's, must not.

#include <chrono>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <utility>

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
