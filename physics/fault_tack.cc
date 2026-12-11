// The tacked stage in the fault count (task 454): each module, from its arm's
// release to its last rivet, run in physics (physics/physics_tack.h) with the
// plan's times and the count's draws, and its faults. See TackFaults in
// physics/fault_count.h.

#include <algorithm>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <mutex>
#include <numbers>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include "bay/bay_hardware.h"
#include "physics/fault_count.h"

namespace cell::layout {
namespace {

const BayStep* StepIn(const CheckReport& report, const std::string& kind, int index) {
  for (const BayStep& s : report.steps) {
    if (s.kind == kind && s.index == index) return &s;
  }
  return nullptr;
}

// As fault_count.cc's Add: a counted kind only, its terms the largest first.
void AddTack(const FaultTables& tables, Fault f, std::vector<Fault>* out) {
  const FaultKindRow* k = tables.Kind(f.kind);
  if (k == nullptr || k->status != "counted") return;
  f.outcome = k->outcome;
  std::vector<std::pair<std::string, double>> terms;
  for (const auto& t : f.terms) {
    if (t.second != 0.0) terms.push_back(t);
  }
  std::stable_sort(terms.begin(), terms.end(),
                   [](const auto& a, const auto& b) { return std::abs(a.second) > std::abs(b.second); });
  f.terms = terms;
  f.cause = terms.empty() ? "" : terms.front().first;
  out->push_back(std::move(f));
}

struct Span {
  double t0 = 0.0, t1 = 0.0;
  bool found = false;
};

// The plan's segment of `kind` of step `step` (bay 0).
Span SegmentOf(const Plan& plan, int step, const std::string& kind) {
  Span s;
  for (const ArmPlan& a : plan.arms) {
    for (const Segment& g : a.segments) {
      if (g.step == step && g.kind == kind) {
        s.t0 = g.t0;
        s.t1 = g.t1;
        s.found = true;
        return s;
      }
    }
  }
  return s;
}

// The stage is the same for the same input (one thread, fixed steps): a
// sensitivity's rerun of a row that does not enter it reuses it.
TackStageResult RunTackStageOnce(const TackStageInput& in) {
  static std::mutex mutex;
  static std::map<std::string, TackStageResult> done;
  const std::string key = TackInputToJson(in);
  {
    std::lock_guard<std::mutex> lock(mutex);
    const auto it = done.find(key);
    if (it != done.end()) return it->second;
  }
  TackStageResult r = RunTackStage(in);
  std::lock_guard<std::mutex> lock(mutex);
  if (done.size() > 20000) done.clear();
  done.emplace(key, r);
  return r;
}

}  // namespace

std::vector<TackPlan> TackPlans(const Layout& layout, const Plan& plan, const CheckReport& report) {
  std::vector<TackPlan> out;
  const int modules = BayModules(layout);
  double approach_m = 0.1;
  for (const Approach& a : layout.approaches) {
    if (a.kind == "module_set") approach_m = a.approach_m;
  }
  for (int m = 0; m < modules; ++m) {
    TackPlan p;
    p.module = m;
    p.approach_m = approach_m;
    const BayStep* set = StepIn(report, "module_set", m);
    if (set == nullptr) continue;
    p.set_step = set->number;
    const Span approach = SegmentOf(plan, set->number, "approach");
    const Span work = SegmentOf(plan, set->number, "work");
    const Span retreat = SegmentOf(plan, set->number, "retreat");
    if (!work.found) continue;
    p.down_t0 = approach.found ? approach.t0 : work.t0;
    p.down_t1 = work.t0;
    p.release = retreat.found ? retreat.t0 : work.t1;
    for (int i = 0; i < 4; ++i) {
      const BayStep* r = StepIn(report, "rivet", 4 * m + i);
      if (r == nullptr) continue;
      const Span ra = SegmentOf(plan, r->number, "approach");
      const Span rw = SegmentOf(plan, r->number, "work");
      if (!rw.found) continue;
      TackPlan::Rivet v;
      v.hole = i;
      v.step = r->number;
      v.look = ra.found ? ra.t0 : rw.t0;
      v.entry = rw.t0;
      v.set = rw.t1;
      v.tack = rw.t1 <= p.release + 1e-6;
      p.rivets.push_back(v);
    }
    out.push_back(p);
  }
  return out;
}

void TackFaults(const BayType& type, int bay, const std::vector<FaultRun>& runs, const Draws& draws,
                const std::map<int, SetDown>& set_down, const std::set<int>& skip,
                const std::map<int, TackHoleOutcome>& holes, double joint_capture_mm, FaultMargins* margins,
                std::vector<Fault>* out, std::vector<TackFigure>* figures) {
  const FaultTables& tables = draws.tables();
  const CheckReport& report = type.world->report;
  const double span = (type.layout.line && type.layout.line->rail_span_m > 0.0 ? type.layout.line->rail_span_m
                                                                                : bay::kHolePairSpacing);
  std::map<int, const TackPlan*> plans;
  for (const TackPlan& p : type.tack_plans) plans[p.module] = &p;
  std::map<int, int> take_of;  // Module: its take's run.
  for (const FaultRun& run : runs) {
    for (const PhysicsTake& t : run.record.takes) take_of[t.module] = run.take;
  }
  const double gate = CaptureOr(tables, "tack_lift_gap", 0.67);
  const double pull_out = CaptureOr(tables, "tack_pull_out", 1000.0);
  const CaptureRow* tip = tables.Capture("rivet_tip");
  const double float_mm = CaptureOr(tables, "rivet_float", 4.0);
  for (const auto& [m, sd] : set_down) {
    if (skip.count(m) || !plans.count(m) || !take_of.count(m)) continue;
    const TackPlan& p = *plans[m];
    const std::string mm = "m" + std::to_string(m);
    TackStageInput in;
    for (int i = 0; i < 4; ++i) {
      in.holes[i] = {(i % 2 == 0 ? -0.5 : 0.5) * span, bay::HolePlace(i).y()};
    }
    in.rail_y = (bay::kModuleWidth + bay::kModuleGap) / 2.0;
    in.module_mass = bay::kModuleMass;
    in.module_length = bay::kModuleLength;
    in.module_width = bay::kModuleWidth;
    in.module_gap = bay::kModuleGap;
    if (type.layout.line && type.layout.line->rail_mass_kg > 0.0) in.rail_mass = type.layout.line->rail_mass_kg;
    in.release = p.release;
    in.end = p.release;
    in.along_mm = sd.along_mm;
    in.across_mm = sd.across_mm;
    in.yaw_deg = sd.yaw_deg;
    double mu_tip = 0.0;
    for (int side = 0; side < 2; ++side) {
      const std::string ms = mm + "s" + std::to_string(side);
      const double al = CaptureOr(tables, "mu_al_ss", 0.26) + draws.Of("mu_al_ss", bay, ms);
      const double sg = CaptureOr(tables, "mu_ss_galv", 0.25) + draws.Of("mu_ss_galv", bay, ms);
      in.mu[side] = std::min(al, sg);  // 443 R2: the cheaper slip path.
      mu_tip = std::max(mu_tip, al);
    }
    in.mu_tip = mu_tip;
    in.clamp_n = std::max(0.0, CaptureOr(tables, "tack_clamp", 0.0) + draws.Of("tack_clamp", bay, mm));
    in.room_along_mm = CaptureOr(tables, "tack_room_along", in.room_along_mm);
    in.room_across_mm = CaptureOr(tables, "tack_room_across", in.room_across_mm);
    in.rivet_radius_mm = CaptureOr(tables, "rivet_body", 6.60) / 2.0;
    in.strap_preload_n = CaptureOr(tables, "strap_preload", 11.0) * 1e3;
    in.strap_stiffness_n_per_mm = CaptureOr(tables, "strap_stiffness", 80.0) * 1e3;
    in.twist_n_per_mm = CaptureOr(tables, "module_twist", 5.5) + draws.Of("module_twist", bay, mm);
    in.pull_window_s = CaptureOr(tables, "tack_pull_window", in.pull_window_s);
    std::vector<std::pair<std::string, double>> used;
    const PhysicsOptions o = RunOptions(type, draws, bay, take_of[m], -1, &used);
    in.wind = PhysicsOptions{};
    in.wind.wind_mps = o.wind_mps;
    in.wind.wind_azimuth = o.wind_azimuth;
    in.wind.wind_flat_sign = o.wind_flat_sign;
    in.wind.wind_cn = o.wind_cn;
    in.wind.wind_cn_down = o.wind_cn_down;
    in.wind.wind_cn_up = o.wind_cn_up;
    in.wind.wind_cp_chord = o.wind_cp_chord;
    auto kick = [&](int module, int hole, double t, int side, int own) {
      const std::string op = "rivet" + std::to_string(4 * module + hole);
      TackStageInput::Break b;
      b.side = side;
      b.hole = own;
      b.t = t;
      b.impulse_ns = std::max(0.0, CaptureOr(tables, "tack_break_impulse", 2.5) +
                                       draws.Of("tack_break_impulse", bay, op));
      b.duration_s = std::max(1e-4, (CaptureOr(tables, "tack_break_time", 1.25) +
                                     draws.Of("tack_break_time", bay, op)) * 1e-3);
      // Task 515's variant, on its branch only: SBA_515_BREAK_PEAK_KN=LO,HI ties
      // the kick's duration to its impulse through the break load, the kick's
      // peak: F_b drawn LO..HI from the duration's own draw, time 2 J / F_b.
      if (const char* peak = std::getenv("SBA_515_BREAK_PEAK_KN")) {
        double lo = 0.0, hi = 0.0;
        if (std::sscanf(peak, "%lf,%lf", &lo, &hi) == 2 && lo > 0.0 && hi >= lo) {
          const double u = std::clamp(draws.Of("tack_break_time", bay, op) / 0.75, -1.0, 1.0);
          const double fb = (lo + (hi - lo) * (u + 1.0) / 2.0) * 1e3;
          b.duration_s = std::max(2e-4, 2.0 * b.impulse_ns / fb);  // Two of the stage's steps.
        }
      }
      in.breaks.push_back(b);
    };
    for (const TackPlan::Rivet& r : p.rivets) {
      in.tack[r.hole] = r.tack;
      if (r.tack) continue;
      const int hole = 4 * m + r.hole;
      const std::string op = "rivet" + std::to_string(hole);
      TackStageInput::Finish f;
      f.hole = r.hole;
      f.look = std::max(r.look, p.release);
      f.entry = std::max(r.entry, p.release);
      f.set = std::max(r.set, f.entry);
      f.side_n = std::max(0.0, CaptureOr(tables, "tack_capture_side", 12.5) +
                                   draws.Of("tack_capture_side", bay, op));
      // The float pushes the flange the way its tip was off (the tip's error
      // as the count drew it), else a direction drawn with the side force.
      const auto h = holes.find(hole);
      if (h != holes.end() && std::hypot(h->second.tip_x, h->second.tip_y) > 1e-9) {
        f.side_dir = std::atan2(h->second.tip_y, h->second.tip_x);
      } else {
        f.side_dir = std::numbers::pi * draws.Uniform("tack_capture_side", bay, op, 1);
      }
      // 443 R1: the 45 deg tip's upward force with it, (1 + mu) / (1 - mu).
      const double mu = CaptureOr(tables, "mu_al_ss", 0.26) + draws.Of("mu_al_ss", bay, mm + "s" + std::to_string(r.hole / 2));
      f.up_n = f.side_n * (1.0 + mu) / (1.0 - mu);
      in.finishes.push_back(f);
      in.end = std::max(in.end, f.set);
      kick(m, r.hole, f.set, r.hole / 2, r.hole);
    }
    if (in.finishes.empty()) continue;  // Every rivet set while held: no stage.
    in.end += 0.05;
    // The neighbours on our rails: their set comes down beside us, and their
    // rivets on the rail we share break into it.
    for (const int side : {0, 1}) {
      const int n = side == 0 ? m - 1 : m + 1;
      if (!plans.count(n)) continue;
      const TackPlan& q = *plans[n];
      TackStageInput::Neighbour nb;
      nb.side = side;
      nb.down_t0 = q.down_t0;
      nb.down_t1 = q.down_t1;
      nb.approach_m = q.approach_m;
      const auto it = set_down.find(n);
      if (it != set_down.end()) {
        nb.along_mm = it->second.along_mm;
        nb.across_mm = it->second.across_mm;
        nb.yaw_deg = it->second.yaw_deg;
      }
      if (q.down_t0 < in.end) in.neighbours.push_back(nb);
      for (const TackPlan::Rivet& r : q.rivets) {
        const bool shared = side == 0 ? r.hole / 2 == 1 : r.hole / 2 == 0;
        if (shared && r.set > in.release && r.set < in.end) kick(n, r.hole, r.set, side, -1);
      }
    }
    if (const char* dump = std::getenv("SBA_TACK_DUMP")) {  // For tack_stage_replay.
      std::ofstream(dump, std::ios::app) << bay << '\t' << type.name << '\t' << m << '\t' << TackInputToJson(in)
                                         << '\n';
    }
    const TackStageResult res = RunTackStageOnce(in);
    if (!res.ok) {
      Fault f;
      f.bay = bay;
      f.type = type.name;
      f.module = m;
      f.kind = "run_failed";
      f.outcome = "line_stops";
      f.cause = "tacked stage: " + res.error;
      out->push_back(f);
      continue;
    }
    // The wind's share of a fault: the stage again without it.
    std::optional<TackStageResult> calm;
    auto without_wind = [&]() -> const TackStageResult& {
      if (!calm) {
        TackStageInput still = in;
        still.wind.wind_mps = 0.0;
        calm = RunTackStageOnce(still);
      }
      return *calm;
    };
    const std::string where = type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m);
    for (const TackPlan::Rivet& r : p.rivets) {
      const int hole = 4 * m + r.hole;
      const TackHoleFigures& hf = res.holes[r.hole];
      const BayStep* s = StepIn(report, "rivet", hole);
      Fault f;
      f.bay = bay;
      f.type = type.name;
      f.step = s != nullptr ? s->number : 0;
      f.operation = s != nullptr ? s->what : "";
      f.arm = s != nullptr ? s->arm : "";
      f.module = m;
      f.rail = m + r.hole / 2;
      f.hole = hole;
      const std::string at = where + " hole " + std::to_string(hole) + (r.tack ? " (tack)" : "");
      NoteMargin(margins, "tack pull", hf.pull_n, pull_out, pull_out - hf.pull_n, "N", at);
      if (hf.pull_n > pull_out) {
        Fault g = f;
        g.kind = "tack_pulled";
        g.value = hf.pull_n;
        g.limit = pull_out;
        g.unit = "N pull on a set rivet, against its pull-out";
        const double still = without_wind().holes[r.hole].pull_n;
        g.terms = {{"physics: the tacked stage without wind (captures, breaks, neighbours)", still},
                   {"wind_gust (in the tacked stage)", hf.pull_n - still}};
        AddTack(tables, g, out);
      }
      if (r.tack) continue;
      // The corner's lift while the rivet is in its hole.
      NoteMargin(margins, "tack lift", hf.lift_mm, gate, gate - hf.lift_mm, "mm", at);
      if (hf.lift_mm > gate) {
        Fault g = f;
        g.kind = "tack_corner_lift";
        g.value = hf.lift_mm;
        g.limit = gate;
        g.unit = "mm, the finish hole's clip off its rail while its rivet is in it";
        const TackHoleFigures& c = without_wind().holes[r.hole];
        g.terms = {{"physics: the tacked stage without wind (the tip's push up)", c.lift_mm},
                   {"wind_gust (in the tacked stage)", hf.lift_mm - c.lift_mm}};
        AddTack(tables, g, out);
        continue;
      }
      // The hole's movement: before the tip's entry against the tip's
      // capture (with the tip's own error), and the joint's passage; after
      // it, against the float's travel.
      const auto h = holes.find(hole);
      const TackHoleOutcome o2 = h != holes.end() ? h->second : TackHoleOutcome{};
      if (tip != nullptr && o2.has_tip) {
        const double miss = std::hypot(o2.tip_x - hf.entry_dx_mm, o2.tip_y - hf.entry_dy_mm) + o2.tracking;
        NoteMargin(margins, "tack hole at the tip", miss, tip->value, tip->value - miss, "mm", at);
        if (miss > tip->value) {
          Fault g = f;
          g.kind = "tack_hole_moved";
          g.value = miss;
          g.limit = tip->value;
          g.unit = "mm, tip to passage after the hole moved from the look to the tip's entry";
          g.terms = {{"physics: the tacked stage, the hole from the look to the entry",
                      std::hypot(hf.entry_dx_mm, hf.entry_dy_mm)},
                     {"the rivet's own error (rivet_xy rows and its work point)",
                      std::hypot(o2.tip_x, o2.tip_y) + o2.tracking}};
          AddTack(tables, g, out);
          continue;
        }
      }
      const double along = o2.along_mm + hf.moved_dy_mm;
      NoteMargin(margins, "tack joint along", along, joint_capture_mm, joint_capture_mm - std::abs(along), "mm", at);
      NoteMargin(margins, "tack float", hf.after_mm, float_mm, float_mm - hf.after_mm, "mm", at);
      if (std::abs(along) > joint_capture_mm && std::abs(o2.along_mm) <= joint_capture_mm) {
        Fault g = f;
        g.kind = "tack_hole_moved";
        g.value = along;
        g.limit = joint_capture_mm;
        g.unit = "mm along the tube, hole row to rail slot, after the tacked stage's slip";
        g.terms = {{"physics: the joint at the release (set-down, rows, looks)", o2.along_mm},
                   {"physics: the tacked stage's slip to the tip's entry", hf.moved_dy_mm}};
        AddTack(tables, g, out);
      } else if (hf.after_mm > float_mm) {
        Fault g = f;
        g.kind = "tack_hole_moved";
        g.value = hf.after_mm;
        g.limit = float_mm;
        g.unit = "mm, the hole's movement with the tip in it, against the float's travel";
        g.terms = {{"physics: the tacked stage, the hole from the entry to the break", hf.after_mm}};
        AddTack(tables, g, out);
      }
    }
    if (figures != nullptr) {
      TackFigure tf;
      tf.bay = bay;
      tf.type = type.name;
      tf.module = m;
      tf.gust = o.wind_mps;
      tf.mu = std::min(in.mu[0], in.mu[1]);
      tf.clamp_n = in.clamp_n;
      tf.input_side_n = 0.0;
      for (const auto& f : in.finishes) tf.input_side_n = std::max(tf.input_side_n, f.side_n);
      tf.stage = res;
      figures->push_back(tf);
    }
  }
}

}  // namespace cell::layout
