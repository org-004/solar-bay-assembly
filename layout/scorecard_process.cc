// Process seconds of a bay and its critical path (layout/scorecard_process.h,
// task 205): run 198's count by hand, as code over the committed plan and the
// layout's work rows.
#include "layout/scorecard_process.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_plan.h"

namespace cell::layout {

namespace {

constexpr double kEps = 1e-6;  // The plan's times hold 6 decimals.
constexpr char kRover[] = "rover";

double Round6(double v) { return std::round(v * 1e6) / 1e6; }

struct Activity {
  std::string resource, kind, reason;
  int step = 0;
  double t0 = 0.0, t1 = 0.0;
  bool wait = false;
};

// Every arm segment and every rover event of nonzero length, arms in the
// plan's order, the rover last.
std::vector<Activity> Activities(const Plan& plan) {
  std::vector<Activity> out;
  for (const ArmPlan& a : plan.arms) {
    for (const Segment& s : a.segments) {
      if (s.t1 - s.t0 <= kEps) continue;
      out.push_back({a.name, s.kind, s.reason, s.step, s.t0, s.t1, s.kind == "wait"});
    }
  }
  for (const BayEvent& e : plan.events) {
    if (e.t1 - e.t0 <= kEps) continue;
    out.push_back({kRover, e.kind, "", e.step, e.t0, e.t1, false});
  }
  return out;
}

const BayEvent* Event(const Plan& plan, const std::string& kind, int bay) {
  for (const BayEvent& e : plan.events) {
    if (e.kind == kind && e.bay == bay) return &e;
  }
  return nullptr;
}

// "X" of a wait "for X to pass: ...", else "".
std::string PassOf(const std::string& reason) {
  const std::string head = "for ";
  const size_t to = reason.find(" to pass");
  if (reason.rfind(head, 0) != 0 || to == std::string::npos) return "";
  const std::string x = reason.substr(head.size(), to - head.size());
  return x.find(' ') == std::string::npos ? x : "";
}

// The resource a wait's reason names: an arm passing, an arm whose step it
// waits for ("... by <arm>"), or the rover (the tube, a transfer, the bay out).
std::string NamedBy(const std::string& reason, const Plan& plan) {
  std::string x = PassOf(reason);
  if (x.empty()) {
    const size_t by = reason.rfind(" by ");
    if (by != std::string::npos) {
      x = reason.substr(by + 4);
      x = x.substr(0, x.find_first_of(" ,;:)"));
    }
  }
  for (const ArmPlan& a : plan.arms) {
    if (a.name == x) return x;
  }
  if (reason.find("tube") != std::string::npos || reason.find("transfer") != std::string::npos ||
      reason.find("bay out") != std::string::npos) {
    return kRover;
  }
  return "";
}

std::string Fixed(double v, int decimals) {
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%.*f", decimals, v);
  return buf;
}

// The kind of work of a step's text; "" for none.
std::string KindOf(const std::string& what) {
  static const std::vector<std::pair<std::string, std::string>> heads = {
      {"take rail ", "rail_take"},
      {"set rail ", "rail_set"},
      {"bolt rail ", "strap_bolt"},
      {"take module ", "module_take"},
      {"set module ", "module_set"},
      {"locate ", "locate"},
      {"pin ", "pin"},
      {"swage ", "swage"},
      {"take a pin magazine", "pins_take"},
      {"tool change", "tool_change"},
      {"rivet ", "rivet"}};
  for (const auto& [head, kind] : heads) {
    if (what.rfind(head, 0) == 0) return kind;
  }
  return "";
}

// The basis word of a kind done by an arm: its rows' word, "mixed" when they
// differ, "" when there is no row.
std::string BasisOf(const Layout& layout, const std::string& kind, const std::string& arm) {
  std::string word;
  for (const Work& w : layout.work) {
    if (w.kind != kind || w.arm != arm) continue;
    if (word.empty()) {
      word = w.basis;
    } else if (word != w.basis) {
      return "mixed";
    }
  }
  return word;
}

std::string ClampBasis(const Layout& layout) {
  if (layout.rover) {
    auto it = layout.rover->figures.find("align_s");
    if (it != layout.rover->figures.end()) return it->second.basis;
  }
  return "ours";
}

}  // namespace

std::optional<std::vector<PathLink>> CriticalPath(const Plan& plan, int bay, std::string* error) {
  const BayEvent* in = Event(plan, "tube_in", bay);
  if (in == nullptr) {
    *error = "the plan has no tube_in of bay " + std::to_string(bay);
    return std::nullopt;
  }
  const BayEvent* next = Event(plan, "tube_in", bay + 1);
  const BayEvent* out = Event(plan, "bay_out", bay);
  if (next == nullptr && out == nullptr) {
    *error = "the plan has no bay_out of bay " + std::to_string(bay);
    return std::nullopt;
  }
  const double start = in->t0;
  double t = next != nullptr ? next->t0 : out->t0;
  const std::vector<Activity> acts = Activities(plan);
  std::vector<PathLink> path;
  std::string res;
  while (t > start + kEps) {
    if (path.size() > acts.size()) {
      *error = "the walk does not end";
      return std::nullopt;
    }
    // The resource's wait that ends here, if any.
    const Activity* wait = nullptr;
    for (const Activity& a : acts) {
      if (a.wait && std::abs(a.t1 - t) < kEps && (res.empty() || a.resource == res)) wait = &a;
    }
    const std::string named = wait != nullptr ? NamedBy(wait->reason, plan) : "";
    const Activity* take = nullptr;
    int rank = 3;  // 0 the same resource, 1 the named one, 2 any.
    for (const Activity& a : acts) {
      if (a.wait || std::abs(a.t1 - t) >= kEps) continue;
      const int r = a.resource == res ? 0 : a.resource == named ? 1 : 2;
      if (r < rank) {
        rank = r;
        take = &a;
      }
    }
    // A rivet arm's move run during its module's set (line.rivet_move_early, task 368) starts
    // where nothing ends: the walk then goes on from the set's work, which ends here too.
    auto dead_end = [&](const Activity& c) {
      for (const Activity& a : acts) {
        if (!a.wait && std::abs(a.t1 - c.t0) < kEps) return false;
        if (a.wait && std::abs(a.t1 - c.t0) < kEps && a.resource == c.resource &&
            !PassOf(a.reason).empty())
          return false;
        if (a.resource == kRover && std::abs(a.t0 - c.t0) < kEps) return false;
      }
      return c.t0 > start + kEps;
    };
    if (take != nullptr && take->kind == "move" && dead_end(*take)) {
      for (const Activity& a : acts) {
        if (!a.wait && &a != take && a.kind == "work" && std::abs(a.t1 - t) < kEps) take = &a;
      }
    }
    if (take != nullptr) {
      path.push_back({take->resource, take->kind, take->step, take->t0, take->t1, false});
      res = take->resource;
      t = take->t0;
      continue;
    }
    const std::string x = wait != nullptr ? PassOf(wait->reason) : "";
    for (const Activity& a : acts) {
      if (!a.wait && a.resource == x && a.t0 < t - kEps && a.t1 > t + kEps) take = &a;
    }
    // The arm to pass may itself be waiting there for another's step (task 510: a rail arm holding
    // its rail while the strap is tightened): the path goes on through the step it waits for.
    for (const Activity& w : acts) {
      if (take != nullptr || !w.wait || x.empty() || w.resource != x || w.t0 >= t - kEps ||
          w.t1 <= t + kEps)
        continue;
      const std::string y = NamedBy(w.reason, plan);
      for (const Activity& a : acts) {
        if (!a.wait && !y.empty() && a.resource == y && a.t0 < t - kEps && a.t1 > t + kEps)
          take = &a;
      }
    }
    // ways_when_clear (layout/layout_ways.h, task 248): a way of the rover
    // that starts here started once the arms still going back to wait were
    // clear of it; as the planner's chain (layout_critical.cc), the one of
    // them that ends last.
    bool way = false;
    for (const Activity& a : acts) way = way || (a.resource == kRover && std::abs(a.t0 - t) < kEps);
    const Activity* back = nullptr;
    for (const Activity& a : acts) {
      if (!way || a.wait || a.t0 >= t - kEps || a.t1 <= t + kEps) continue;
      for (const StepTime& s : plan.steps) {
        if (s.number != a.step || s.what != "back to wait") continue;
        if (back == nullptr || a.t1 > back->t1) back = &a;
      }
    }
    if (take == nullptr) take = back;
    if (take == nullptr) {
      *error = "the critical path of bay " + std::to_string(bay) + " stops at " + Fixed(t, 6) +
               " s: nothing of " + (res.empty() ? std::string("any arm") : res) +
               " ends there and no wait for an arm to pass does";
      return std::nullopt;
    }
    path.push_back({take->resource, take->kind, take->step, take->t0, t, true});
    res = take->resource;
    t = take->t0;
  }
  std::reverse(path.begin(), path.end());
  return path;
}

std::optional<ProcessSeconds> ComputeProcessSeconds(const Layout& layout, const Plan& plan, int bay,
                                                    std::string* error) {
  const std::optional<std::vector<PathLink>> path = CriticalPath(plan, bay, error);
  if (!path) return std::nullopt;
  std::map<int, const StepTime*> steps;
  for (const StepTime& s : plan.steps) steps[s.number] = &s;
  std::map<std::string, ProcessKind> kinds;
  // The kind of an arm's work segment of step `step`, with its class.
  auto work_kind = [&](const std::string& arm, int step) -> ProcessKind* {
    auto it = steps.find(step);
    const std::string kind = it == steps.end() ? "" : KindOf(it->second->what);
    if (kind.empty()) {
      *error = "work of " + arm + " in step " + std::to_string(step) + " (\"" +
               (it == steps.end() ? std::string("?") : it->second->what) +
               "\") maps to no kind of process";
      return nullptr;
    }
    std::string basis = kind == "tool_change" ? "ours" : BasisOf(layout, kind, arm);
    if (basis.empty()) {
      *error = "work of " + arm + " in step " + std::to_string(step) + " is a " + kind +
               ", and the layout has no work row of that kind for " + arm;
      return nullptr;
    }
    ProcessKind& k = kinds[kind];
    if (k.kind.empty()) {
      k.kind = kind;
      k.basis = basis;
    } else if (k.basis != basis) {
      k.basis = "mixed";
    }
    k.backed = IsBackedBasis(k.basis);
    return &k;
  };
  auto clamp_kind = [&]() -> ProcessKind* {
    ProcessKind& k = kinds["clamp"];
    k.kind = "clamp";
    k.basis = ClampBasis(layout);
    k.backed = IsBackedBasis(k.basis);
    return &k;
  };
  for (const ArmPlan& a : plan.arms) {
    for (const Segment& s : a.segments) {
      auto it = steps.find(s.step);
      if (s.kind != "work" || it == steps.end() || it->second->bay != bay) continue;
      ProcessKind* k = work_kind(a.name, s.step);
      if (k == nullptr) return std::nullopt;
      k->all_s += s.t1 - s.t0;
    }
  }
  const BayEvent* clamp = Event(plan, "clamp", bay);
  if (clamp != nullptr) clamp_kind()->all_s += clamp->t1 - clamp->t0;
  ProcessSeconds p;
  p.bay = bay;
  for (const PathLink& l : *path) {
    p.span_s += l.t1 - l.t0;
    if (l.pass) ++p.pass_links;
    ProcessKind* k = nullptr;
    if (l.resource == kRover && l.kind == "clamp") {
      k = clamp_kind();
    } else if (l.resource != kRover && l.kind == "work") {
      k = work_kind(l.resource, l.step);
      if (k == nullptr) return std::nullopt;
    }
    if (k != nullptr) k->critical_s += l.t1 - l.t0;
  }
  std::vector<std::string> order = WorkKinds();
  order.push_back("tool_change");
  order.push_back("clamp");
  for (const std::string& name : order) {
    auto it = kinds.find(name);
    if (it == kinds.end()) continue;
    ProcessKind k = it->second;
    k.all_s = Round6(k.all_s);
    k.critical_s = Round6(k.critical_s);
    p.all_s += k.all_s;
    p.critical_s += k.critical_s;
    (k.backed ? p.all_backed_s : p.all_assumed_s) += k.all_s;
    (k.backed ? p.critical_backed_s : p.critical_assumed_s) += k.critical_s;
    p.kinds.push_back(k);
  }
  for (double* v : {&p.span_s, &p.all_s, &p.all_assumed_s, &p.all_backed_s, &p.critical_s,
                    &p.critical_assumed_s, &p.critical_backed_s}) {
    *v = Round6(*v);
  }
  return p;
}

std::string ProcessText(const ProcessSeconds& p, const std::string& title) {
  std::string out = "# process seconds of bay " + std::to_string(p.bay) + ", " + title +
                    " (layout/scorecard.md, \"Process seconds\")\n";
  out += "all " + Fixed(p.all_s, 3) + " s: assumed " + Fixed(p.all_assumed_s, 3) + ", backed " +
         Fixed(p.all_backed_s, 3) + "\n";
  out += "critical " + Fixed(p.critical_s, 3) + " s of a path of " + Fixed(p.span_s, 3) + " s (" +
         std::to_string(p.pass_links) + " pass links): assumed " + Fixed(p.critical_assumed_s, 3) +
         ", backed " + Fixed(p.critical_backed_s, 3) + "\n";
  size_t width = 0;
  for (const ProcessKind& k : p.kinds) width = std::max(width, k.kind.size());
  for (const ProcessKind& k : p.kinds) {
    out += "  " + k.kind + std::string(width - k.kind.size() + 2, ' ') + Fixed(k.all_s, 3) +
           " all, " + Fixed(k.critical_s, 3) + " critical  " + (k.backed ? "backed" : "assumed") +
           " (" + k.basis + ")\n";
  }
  return out;
}

}  // namespace cell::layout
