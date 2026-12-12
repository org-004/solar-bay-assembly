// The fault count's looks (task 431): each look's miss, retries and coarse
// error, and their section of the text and the record. See
// physics/fault_count.h ("The looks").

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <nlohmann/json.hpp>

#include "physics/fault_count.h"

namespace cell::layout {
namespace {

using fault_internal::Add;

std::string Fmt(const char* format, ...) {
  char buf[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buf, sizeof buf, format, args);
  va_end(args);
  return buf;
}

double Round(double v) { return std::round(v * 1e6) / 1e6; }

// The modules a step serves: its module, its hole's, or its rail's two.
std::set<int> Serves(const BayStep& s, int modules) {
  std::set<int> out;
  auto add = [&](int m) {
    if (m >= 0 && m < modules) out.insert(m);
  };
  // A take's index is its place on the pallet; its module is in its words
  // ("take module 4", layout/layout_check.cc).
  if (s.kind == "module_take") {
    const std::string take = "take module ";
    add(s.what.rfind(take, 0) == 0 ? std::atoi(s.what.c_str() + take.size()) : s.index);
  }
  if (s.kind == "module_set") add(s.index);
  if (s.kind == "rivet") add(s.index / 4);
  if (s.kind == "rail_set" || s.kind == "strap_bolt") {
    add(s.index - 1);
    add(s.index);
  }
  return out;
}

bool IsStop(const BayStep& s) { return s.kind == "clamp" || s.kind == "transfer"; }

}  // namespace

const std::vector<LookKind>& LookKinds() {
  static const std::vector<LookKind> kinds = {
      {"rail", "rail_set", "look_miss_rail", {"rail_trueness", "rail_fit"}},
      {"module",
       "module_set",
       "look_miss_module",
       {"kr210_trueness", "kr210_fit", "kr210_look_yaw"}},
      {"rivet", "rivet", "look_miss_rivet", {"rivet_trueness", "rivet_fit"}},
      {"nut", "strap_bolt", "look_miss_nut", {"nut_trueness", "nut_fit"}},
      {"pallet", "module_take", "look_miss_pallet", {"pallet_look"}},
      {"rover_stop", "", "look_miss_rover_stop", {"rover_stop_look"}},
  };
  return kinds;
}

std::string LookOfCause(const std::string& cause) {
  const std::string row = cause.substr(0, cause.find(' '));
  for (const LookKind& k : LookKinds()) {
    if (row == k.miss_row) return k.kind;
    for (const std::string& c : k.camera_rows) {
      if (row == c) return k.kind;
    }
  }
  return "";
}

BayLooks LooksOfBay(const FaultTables& tables, const CheckReport& report, const std::string& type,
                    int modules, int bay, const Draws& draws, const std::vector<Fault>& faults,
                    const std::map<std::string, double>& rates, FaultMargins* margins,
                    const std::set<std::string>& skip, double repeat) {
  BayLooks out;
  const int retries = static_cast<int>(std::lround(CaptureOr(tables, "look_retries", 2.0)));
  const double retry_s = CaptureOr(tables, "look_retry_s", 1.0);
  // Where the line stopped at a module before (its first line-stopping fault).
  std::map<int, int> gone;
  for (const Fault& f : faults) {
    if (f.outcome != "line_stops" || f.module < 0) continue;
    const auto it = gone.find(f.module);
    if (it == gone.end() || f.step < it->second) gone[f.module] = f.step;
  }
  std::vector<const BayStep*> steps;
  for (const BayStep& s : report.steps) steps.push_back(&s);
  std::stable_sort(steps.begin(), steps.end(),
                   [](const BayStep* a, const BayStep* b) { return a->number < b->number; });
  for (size_t i = 0; i < steps.size(); ++i) {
    const BayStep& s = *steps[i];
    const LookKind* kind = nullptr;
    for (const LookKind& k : LookKinds()) {
      if (k.step_kind.empty() ? IsStop(s) : s.kind == k.step_kind) kind = &k;
    }
    if (kind == nullptr || skip.count(kind->kind)) continue;
    std::set<int> serves;
    std::set<int> rails;
    std::string inst;
    if (kind->kind == "rover_stop") {
      inst = "stop" + std::to_string(s.number);
      for (size_t j = i + 1; j < steps.size() && !IsStop(*steps[j]); ++j) {
        for (const int m : Serves(*steps[j], modules)) serves.insert(m);
        if (steps[j]->kind == "rail_set" || steps[j]->kind == "strap_bolt")
          rails.insert(steps[j]->index);
      }
    } else {
      serves = Serves(s, modules);
      inst =
          kind->kind +
          std::to_string(kind->kind == "pallet" && serves.size() == 1 ? *serves.begin() : s.index);
      if (kind->kind == "rail" || kind->kind == "nut") rails.insert(s.index);
    }
    // A look serving only modules the line has stopped at is not made.
    if (!serves.empty() && std::all_of(serves.begin(), serves.end(), [&](int m) {
          const auto g = gone.find(m);
          const auto st = out.stopped.find(m);
          return (g != gone.end() && g->second < s.number) ||
                 (st != out.stopped.end() && st->second <= s.number);
        })) {
      continue;
    }
    LookTally& tally = out.tally[kind->kind];
    ++tally.looks;
    const DisturbanceRow* row = tables.Row(kind->miss_row);
    const auto given = rates.find(kind->kind);
    const double rate = given != rates.end() ? given->second
                        : row != nullptr     ? row->spread * draws.Scale(row->id)
                                             : 0.0;
    int misses = 0;
    for (int a = 0; a <= retries; ++a) {
      const double u = 0.5 * (draws.Uniform(kind->miss_row, bay, inst, a) + 1.0);
      if (a == 0) out.first_try.emplace_back(kind->kind, u);
      // Task 499 (R3): after a miss, the cause stays with chance `repeat`.
      const bool again =
          a > 0 && repeat > 0.0 &&
          0.5 * (draws.Uniform(kind->miss_row, bay, inst + "/repeat", a) + 1.0) < repeat;
      if (!(u < rate) && !again) break;
      ++misses;
    }
    Fault f;
    f.bay = bay;
    f.type = type;
    f.step = s.number;
    f.operation = s.what;
    f.arm = s.arm;
    f.module = serves.size() == 1 ? *serves.begin() : -1;
    f.rail = rails.size() == 1 ? *rails.begin() : -1;
    f.hole = s.kind == "rivet" ? s.index : -1;
    bool stop = false;
    if (misses > 0) {
      const bool saved = misses <= retries;
      const int tried_again = saved ? misses : retries;
      tally.retries += tried_again;
      out.retry_s += tried_again * retry_s;
      f.kind = saved ? "look_retried" : "look_missed";
      f.value = misses;
      f.limit = retries + 1;
      f.unit = Fmt("tries without points, of %d (%s look)", retries + 1, kind->kind.c_str());
      f.terms = {{kind->miss_row, static_cast<double>(misses)}};
      Add(tables, f, &out.faults);
      (saved ? tally.retried : tally.missed) += 1;
      stop = !saved;
    }
    // A coarse look's error against its room (the look returned points).
    const std::string coarse = kind->kind == "pallet"       ? "pallet_look"
                               : kind->kind == "rover_stop" ? "rover_stop_look"
                                                            : "";
    const CaptureRow* room = coarse.empty() ? nullptr : tables.Capture(coarse + "_room");
    if (!stop && room != nullptr) {
      const auto ex = draws.Terms("outcome:" + coarse, bay, {{"operation", inst}}, 0);
      const auto ey = draws.Terms("outcome:" + coarse, bay, {{"operation", inst}}, 1);
      double x = 0.0, y = 0.0;
      for (const auto& t : ex) x += t.second;
      for (const auto& t : ey) y += t.second;
      const double e = std::hypot(x, y);
      NoteMargin(margins, coarse == "pallet_look" ? "pallet look" : "rover stop look", e,
                 room->value, room->value - e, "mm",
                 type + " bay " + std::to_string(bay) + " step " + std::to_string(s.number));
      if (e > room->value) {
        Fault c = f;
        c.kind = "coarse_look_off";
        c.value = e;
        c.limit = room->value;
        c.unit = "mm from where the look put it";
        c.terms.clear();
        for (const auto& t : ex) c.terms.emplace_back(t.first + " (x)", t.second);
        for (const auto& t : ey) c.terms.emplace_back(t.first + " (y)", t.second);
        Add(tables, c, &out.faults);
        ++tally.coarse_off;
        stop = true;
      }
    }
    if (stop) {
      for (const int m : serves) {
        if (!out.stopped.count(m)) out.stopped[m] = s.number;
      }
      for (const int r : rails) {
        if (!out.stopped_rails.count(r)) out.stopped_rails[r] = s.number;
      }
    }
  }
  return out;
}

std::vector<Fault> WithLooks(const std::vector<Fault>& faults, const BayLooks& looks) {
  std::vector<Fault> out;
  auto stopped = [](const std::map<int, int>& at, int i, int step) {
    const auto it = at.find(i);
    return it != at.end() && (step == 0 || step >= it->second);
  };
  for (const Fault& f : faults) {
    if (f.module >= 0 ? stopped(looks.stopped, f.module, f.step)
                      : f.rail >= 0 && stopped(looks.stopped_rails, f.rail, f.step)) {
      continue;
    }
    out.push_back(f);
  }
  out.insert(out.end(), looks.faults.begin(), looks.faults.end());
  return out;
}

LookSweep SumLooks(double rate, const std::vector<Fault>& faults,
                   const std::vector<BayLooks>& looks) {
  LookSweep out;
  out.rate = rate;
  for (const LookKind& k : LookKinds()) out.looks[k.kind];
  for (const Fault& f : faults) {
    ++out.faults;
    ++out.by_kind[f.kind];
    if (f.outcome == "line_stops") ++out.line_stops;
    if (f.outcome == "recovered") ++out.recovered;
    if (f.outcome == "spoilt") ++out.spoilt;
    const std::string look = LookOfCause(f.cause);
    const bool by_look =
        f.kind == "look_retried" || f.kind == "look_missed" || f.kind == "coarse_look_off";
    if (!look.empty() && !by_look) ++out.looks[look].camera;
  }
  for (const BayLooks& b : looks) {
    out.retry_s += b.retry_s;
    for (const auto& [k, t] : b.tally) {
      LookTally& o = out.looks[k];
      o.looks += t.looks;
      o.retried += t.retried;
      o.missed += t.missed;
      o.coarse_off += t.coarse_off;
      o.retries += t.retries;
    }
  }
  return out;
}

void SweepLooks(const FaultCountOptions& options, const LookEvaluate& evaluate, FaultCount* out) {
  auto every = [](double rate) {
    std::map<std::string, double> r;
    for (const LookKind& k : LookKinds()) r[k.kind] = rate;
    return r;
  };
  for (const double rate : options.look_miss) {
    const std::map<std::string, double> rates = every(rate);
    std::vector<BayLooks> looks;
    const std::vector<Fault> f = evaluate(&rates, &looks);
    out->look_sweep.push_back(SumLooks(rate, f, looks));
  }
  // R4: at rate 0, the looks made and each one's first try; a kind's looks
  // retried or missed at rate p are those whose first try is under p.
  const std::map<std::string, double> none = every(0.0);
  std::vector<BayLooks> looks;
  const LookSweep zero = SumLooks(0.0, evaluate(&none, &looks), looks);
  const int need =
      static_cast<int>(std::ceil(options.look_target_per_1000 * out->modules / 1000.0 - 1e-9));
  out->look_target_per_1000 = options.look_target_per_1000;
  std::vector<std::string> kinds;
  for (const LookKind& k : LookKinds()) kinds.push_back(k.kind);
  kinds.push_back("all");
  for (const std::string& kind : kinds) {
    std::vector<double> first;
    int already = 0;
    for (const BayLooks& b : looks) {
      for (const auto& [k, u] : b.first_try) {
        if (kind == "all" || k == kind) first.push_back(u);
      }
    }
    for (const auto& [k, t] : zero.looks) {
      if (kind == "all" || k == kind) already += t.camera + t.coarse_off;
    }
    std::sort(first.begin(), first.end());
    LookTarget t;
    t.kind = kind;
    t.looks = static_cast<int>(first.size());
    const int misses = need - already;
    if (misses <= 0) {
      t.rate = 0.0;
    } else if (misses <= static_cast<int>(first.size())) {
      t.rate = std::nextafter(first[misses - 1], 1.0);
    }
    if (t.rate >= 0.0) {
      std::map<std::string, double> rates = none;
      for (auto& [k, r] : rates) {
        if (kind == "all" || k == kind) r = t.rate;
      }
      std::vector<BayLooks> at;
      const LookSweep w = SumLooks(t.rate, evaluate(&rates, &at), at);
      for (const auto& [k, x] : w.looks) {
        if (kind == "all" || k == kind)
          t.sensing_faults += x.retried + x.missed + x.coarse_off + x.camera;
      }
    }
    out->look_targets.push_back(t);
  }
}

double ScoredCycleS(const std::string& name) {
  const char* dir = std::getenv("SCORES_DIR");
  const std::string path =
      std::string(dir != nullptr && dir[0] != '\0' ? dir : "rover_cell/scores") + "/" + name +
      ".json";
  std::ifstream in(path);
  if (!in) return 0.0;
  const nlohmann::json j = nlohmann::json::parse(in, nullptr, false);
  if (j.is_discarded() || !j.contains("measures") || !j["measures"].is_array()) return 0.0;
  for (const auto& m : j["measures"]) {
    if (m.value("name", "") == "cycle_s" && m.contains("value") && m["value"].is_number())
      return m["value"].get<double>();
  }
  return 0.0;
}

namespace {

int Sensing(const LookTally& t) { return t.retried + t.missed + t.coarse_off + t.camera; }

// Seconds a module over the mix as scored (0 when a type is unscored).
double ScoredPerModule(const FaultCount& c) {
  double s = 0.0;
  int modules = 0;
  for (size_t i = 0; i < c.types.size(); ++i) {
    if (i >= c.cycle_s.size() || !(c.cycle_s[i] > 0.0)) return 0.0;
    s += c.cycle_s[i];
    modules += c.types[i].second;
  }
  return modules > 0 ? s / modules : 0.0;
}

std::string RateText(double rate) {
  return rate < 0.0 ? std::string("table") : Fmt("%.3f %%", 100.0 * rate);
}

std::string SweepLine(const FaultCount& c, const LookSweep& w) {
  LookTally all;
  for (const auto& [k, t] : w.looks) {
    all.retried += t.retried;
    all.missed += t.missed;
    all.coarse_off += t.coarse_off;
    all.camera += t.camera;
  }
  const double per = c.modules > 0 ? w.retry_s / c.modules : 0.0;
  const double base = ScoredPerModule(c);
  std::string s =
      Fmt("  %-9s %5d %8.1f %6d %6d | %5d %8.1f  %5d %5d %5d %5d | %6.3f", RateText(w.rate).c_str(),
          w.faults, 1000.0 * w.faults / std::max(1, c.modules), w.line_stops, w.recovered,
          Sensing(all), 1000.0 * Sensing(all) / std::max(1, c.modules), all.retried, all.missed,
          all.coarse_off, all.camera, per);
  if (base > 0.0) s += Fmt("  %7.3f", base + per);
  return s + "\n";
}

}  // namespace

std::string LooksText(const FaultCount& c) {
  std::string s =
      "\nsensing (task 431): every look's camera error at the canopy's light, and its misses\n";
  s += Fmt(
      "  a missed try is tried again %d times, %.2f s each (on the critical path: an upper bound); "
      "a look missed on every try stops its modules\n",
      c.look_retries, c.look_retry_s);
  for (const std::string& k : c.skip_looks) {
    s += Fmt(
        "  the %s look is not made (task 499, --skip-look): its arm sets from the other looks' poses, "
        "the stack below\n",
        k.c_str());
  }
  if (c.look_retry_repeat > 0.0) {
    s += Fmt(
        "  a try after a miss misses again with chance %.3f whatever the rate (task 499, --look-retry-repeat)\n",
        c.look_retry_repeat);
  }
  const double base = ScoredPerModule(c);
  if (base > 0.0) {
    s += Fmt("  s a module over the mix as scored: %.3f (", base);
    for (size_t i = 0; i < c.types.size(); ++i) {
      s += Fmt("%s%s %.3f s", i ? ", " : "", c.types[i].first.c_str(), c.cycle_s[i]);
    }
    s += Fmt(" over %d modules); gate below 18.0\n", [&] {
      int m = 0;
      for (const auto& t : c.types) m += t.second;
      return m;
    }());
  } else {
    s += "  s a module over the mix: a type is not scored (rover_cell/scores)\n";
  }
  s += Fmt(
      "  over %d modules; sensing faults: a look retried or missed, a coarse look off its room, "
      "or a fault whose largest term is a look's camera row\n",
      c.modules);
  s +=
      "  miss rate   all  per 1,000  stops  recov | sensing per 1,000 retried missed coarse camera | +s a module  s a module\n";
  s += SweepLine(c, c.looks);
  for (const LookSweep& w : c.look_sweep) s += SweepLine(c, w);
  for (const LookSweep* w : [&] {
         std::vector<const LookSweep*> v = {&c.looks};
         for (const LookSweep& x : c.look_sweep) v.push_back(&x);
         return v;
       }()) {
    s += Fmt(
        "  by look kind at %s (looks / retried / missed / coarse off / camera-caused / retries):",
        RateText(w->rate).c_str());
    for (const auto& [k, t] : w->looks) {
      s += Fmt(" %s %d/%d/%d/%d/%d/%d;", k.c_str(), t.looks, t.retried, t.missed, t.coarse_off,
               t.camera, t.retries);
    }
    s += "\n";
    std::map<std::string, int> causes;
    for (const auto& [k, n] : w->by_kind) causes[k] = n;
    s += "    faults by kind:";
    for (const auto& [k, n] : causes) s += Fmt(" %s %d;", k.c_str(), n);
    s += "\n";
  }
  if (!c.look_targets.empty()) {
    s += Fmt(
        "  target (R4): the miss rate a try at which a kind's sensing faults reach %.1f per 1,000 modules "
        "(the kind alone, every other kind at 0)\n",
        c.look_target_per_1000);
    for (const LookTarget& t : c.look_targets) {
      if (t.rate < 0.0) {
        s += Fmt("    %-10s %6d looks (%.2f a module): not reached over the count's looks\n",
                 t.kind.c_str(), t.looks, static_cast<double>(t.looks) / std::max(1, c.modules));
      } else {
        s += Fmt(
            "    %-10s %6d looks (%.2f a module): %.4f %% a try (%d sensing faults, %.2f per 1,000)\n",
            t.kind.c_str(), t.looks, static_cast<double>(t.looks) / std::max(1, c.modules),
            100.0 * t.rate, t.sensing_faults, 1000.0 * t.sensing_faults / std::max(1, c.modules));
      }
    }
  }
  return s;
}

nlohmann::ordered_json LooksJson(const FaultCount& c) {
  using J = nlohmann::ordered_json;
  auto row = [&](const LookSweep& w) {
    J kinds = J::object();
    for (const auto& [k, t] : w.looks) {
      kinds[k] = {{"looks", t.looks},           {"retried", t.retried}, {"missed", t.missed},
                  {"coarse_off", t.coarse_off}, {"camera", t.camera},   {"retries", t.retries}};
    }
    J by = J::object();
    for (const auto& [k, n] : w.by_kind) by[k] = n;
    return J{{"rate", w.rate < 0.0 ? J("table") : J(Round(w.rate))},
             {"faults", w.faults},
             {"faults_per_1000", Round(1000.0 * w.faults / std::max(1, c.modules))},
             {"line_stops", w.line_stops},
             {"recovered", w.recovered},
             {"retry_s_a_module", Round(c.modules > 0 ? w.retry_s / c.modules : 0.0)},
             {"by_kind", by},
             {"looks", kinds}};
  };
  J sweep = J::array();
  for (const LookSweep& w : c.look_sweep) sweep.push_back(row(w));
  J targets = J::array();
  for (const LookTarget& t : c.look_targets) {
    targets.push_back({{"kind", t.kind},
                       {"looks", t.looks},
                       {"rate", t.rate < 0.0 ? J(nullptr) : J(Round(t.rate))},
                       {"sensing_faults", t.sensing_faults}});
  }
  J cycle = J::array();
  for (const double x : c.cycle_s) cycle.push_back(Round(x));
  J out{{"retries", c.look_retries},
        {"retry_s", Round(c.look_retry_s)},
        {"scored_cycle_s", cycle},
        {"s_a_module_scored", Round(ScoredPerModule(c))},
        {"at_table_rates", row(c.looks)},
        {"sweep", sweep},
        {"target_per_1000", Round(c.look_target_per_1000)},
        {"targets", targets}};
  if (!c.skip_looks.empty()) out["skip_looks"] = c.skip_looks;  // Task 499, only when given.
  if (c.look_retry_repeat > 0.0) out["retry_repeat"] = Round(c.look_retry_repeat);
  return out;
}

}  // namespace cell::layout
