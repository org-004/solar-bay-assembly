// bound.cc: the lower bound of rover_cell/bound/bound.md (see bound.h).

#include "rover_cell/bound/bound.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>

#include <nlohmann/json.hpp>

namespace bound {

namespace {

using nlohmann::json;

std::string Fmt(double x) {
  char buf[64];
  std::snprintf(buf, sizeof buf, "%.3f", x);
  return buf;
}

double Value(const json& j, const std::string& key, const std::string& where) {
  if (!j.contains(key)) throw std::runtime_error(where + ": no field " + key);
  const json& v = j.at(key);
  if (!v.is_object() || !v.contains("value") || !v.at("value").is_number()) {
    throw std::runtime_error(where + "." + key + ": not {\"value\": number, \"basis\": ...}");
  }
  if (!v.contains("basis") || !v.at("basis").is_string()) {
    throw std::runtime_error(where + "." + key + ": no basis");
  }
  return v.at("value").get<double>();
}

int Count(const json& j, const std::string& key, const std::string& where) {
  const double x = Value(j, key, where);
  if (x < 1 || x != std::floor(x)) {
    throw std::runtime_error(where + "." + key + ": must be a whole number >= 1");
  }
  return static_cast<int>(x);
}

double NonNegative(const json& j, const std::string& key, const std::string& where) {
  const double x = Value(j, key, where);
  if (!(x >= 0)) throw std::runtime_error(where + "." + key + ": must be >= 0");
  return x;
}

double Positive(const json& j, const std::string& key, const std::string& where) {
  const double x = Value(j, key, where);
  if (!(x > 0)) throw std::runtime_error(where + "." + key + ": must be > 0");
  return x;
}

int CeilDiv(int a, int b) { return (a + b - 1) / b; }

// The window's precedence graph of one bay: every step that touches the bay,
// each with the steps it waits for. Durations are process times only.
struct Node {
  std::string kind;
  std::vector<int> preds;
};

std::vector<Node> WindowGraph(const Params& p) {
  std::vector<Node> g;
  std::vector<int> rail_set(p.rails), module_set(p.modules);
  for (int r = 0; r < p.rails; ++r) {
    rail_set[r] = static_cast<int>(g.size());
    g.push_back({"rail_set", {}});
  }
  for (int r = 0; r < p.rails; ++r) g.push_back({"strap_bolt", {rail_set[r]}});
  for (int m = 0; m < p.modules; ++m) {
    module_set[m] = static_cast<int>(g.size());
    g.push_back({"module_set", {rail_set[m], rail_set[m + 1]}});
  }
  for (int m = 0; m < p.modules; ++m) {
    for (int k = 0; k < p.pins_per_module; ++k) {
      const int locate = static_cast<int>(g.size());
      g.push_back({"locate", {module_set[m]}});
      g.push_back({"pin", {locate}});
      g.push_back({"swage", {locate + 1}});
    }
  }
  return g;
}

}  // namespace

const std::vector<std::string>& KindNames() {
  static const std::vector<std::string> k = {"rail_take", "rail_set",   "strap_bolt",
                                             "module_take", "module_set", "locate",
                                             "pin",       "swage",      "pins_take"};
  return k;
}

bool TouchesTheBay(const std::string& kind) {
  return kind != "rail_take" && kind != "module_take" && kind != "pins_take";
}

double LegS(double length_m, double speed, double accel) {
  if (length_m <= 0) return 0;
  return std::max(1.5 * length_m / speed, std::sqrt(6.0 * length_m / accel));
}

Params ParseParams(const std::string& json_text) {
  const json j = json::parse(json_text);
  Params p;
  p.name = j.value("name", std::string("unnamed"));
  const json& bay = j.at("bay");
  p.bays = Count(bay, "bays", "bay");
  p.rails = Count(bay, "rails", "bay");
  p.modules = Count(bay, "modules", "bay");
  p.pins_per_module = Count(bay, "pins_per_module", "bay");
  if (p.rails != p.modules + 1) throw std::runtime_error("bay: rails must be modules + 1");
  p.rails_held = Count(bay, "rails_held", "bay");
  p.modules_held = Count(bay, "modules_held", "bay");
  p.pins_per_magazine = Count(bay, "pins_per_magazine", "bay");
  const json& t = j.at("time_model");
  p.settle_s = NonNegative(t, "settle_s", "time_model");
  p.leg_speed = Positive(t, "leg_speed", "time_model");
  p.leg_accel = Positive(t, "leg_accel", "time_model");
  p.retreat_speed = Positive(t, "retreat_speed", "time_model");
  p.retreat_accel = Positive(t, "retreat_accel", "time_model");
  const json& e = j.at("exchange");
  p.first_in_s = NonNegative(e, "first_in_s", "exchange");
  p.between_s = NonNegative(e, "between_s", "exchange");
  p.last_out_s = NonNegative(e, "last_out_s", "exchange");
  for (const auto& [name, s] : j.at("stations").items()) {
    p.stations[name] = Count(s, "count", "stations." + name);
  }
  const json& kinds = j.at("kinds");
  for (const std::string& name : KindNames()) {
    const std::string w = "kinds." + name;
    if (!kinds.contains(name)) throw std::runtime_error("no " + w);
    const json& k = kinds.at(name);
    Kind kind;
    kind.station = k.at("station").get<std::string>();
    if (p.stations.count(kind.station) == 0) {
      throw std::runtime_error(w + ": no station group " + kind.station);
    }
    kind.able = k.contains("able") ? Count(k, "able", w) : 0;
    kind.process_s = NonNegative(k, "process_s", w);
    // pin and swage share the locate's visit at their hole: no legs of their own.
    if (name != "pin" && name != "swage") {
      kind.approach_m = NonNegative(k, "approach_m", w);
      kind.retreat_m = NonNegative(k, "retreat_m", w);
    }
    p.kinds[name] = kind;
  }
  for (const auto& [name, k] : kinds.items()) {
    if (p.kinds.count(name) == 0) throw std::runtime_error("unknown kind " + name);
  }
  return p;
}

Params ReadParams(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("cannot read " + path);
  std::stringstream s;
  s << in.rdbuf();
  return ParseParams(s.str());
}

Result Compute(const Params& p) {
  Result res;
  const int holes = p.modules * p.pins_per_module;
  auto visit_s = [&](const std::string& kind) {
    const Kind& k = p.kinds.at(kind);
    return LegS(k.approach_m, p.leg_speed, p.leg_accel) +
           LegS(k.retreat_m, p.retreat_speed, p.retreat_accel) + p.settle_s;
  };
  auto able = [&](const std::string& kind) {
    const Kind& k = p.kinds.at(kind);
    const int n = p.stations.at(k.station);
    return k.able == 0 ? n : std::min(k.able, n);
  };
  // Parts and visits a bay, per kind. pins_take: magazines over the run of
  // bays, rounded up, shared out per bay.
  const double magazines =
      static_cast<double>(CeilDiv(p.bays * holes, p.pins_per_magazine)) / p.bays;
  const std::map<std::string, std::pair<double, double>> parts_visits = {
      {"rail_take", {p.rails, CeilDiv(p.rails, p.rails_held)}},
      {"rail_set", {p.rails, p.rails}},
      {"strap_bolt", {p.rails, p.rails}},
      {"module_take", {p.modules, CeilDiv(p.modules, p.modules_held)}},
      {"module_set", {p.modules, p.modules}},
      {"locate", {holes, holes}},
      {"pin", {holes, 0}},
      {"swage", {holes, 0}},
      {"pins_take", {magazines, magazines}},
  };
  for (const std::string& k : KindNames()) {
    const auto [parts, visits] = parts_visits.at(k);
    res.work_s[k] = parts * p.kinds.at(k).process_s + visits * visit_s(k);
  }

  // Heads and tails in the window graph (longest paths, process times).
  const std::vector<Node> g = WindowGraph(p);
  const size_t n = g.size();
  std::vector<double> dur(n), head(n, 0.0), tail(n, 0.0);
  for (size_t i = 0; i < n; ++i) dur[i] = p.kinds.at(g[i].kind).process_s;
  for (size_t i = 0; i < n; ++i) {
    for (int q : g[i].preds) head[i] = std::max(head[i], head[q] + dur[q]);
  }
  for (size_t i = n; i-- > 0;) {
    for (int q : g[i].preds) tail[q] = std::max(tail[q], tail[i] + dur[i]);
  }
  // A station's step begins with the move and the approach of its visit,
  // which may overlap the steps it waits for, and ends with its retreat,
  // which may overlap the steps that wait for it: a kind's head and tail
  // are what is left of the longest paths once those are taken off.
  auto pre_s = [&](const std::string& k) {
    const double visits = parts_visits.at(k).second;
    return visits > 0 ? p.settle_s + LegS(p.kinds.at(k).approach_m, p.leg_speed, p.leg_accel)
                      : 0.0;
  };
  auto post_s = [&](const std::string& k) {
    const double visits = parts_visits.at(k).second;
    return visits > 0 ? LegS(p.kinds.at(k).retreat_m, p.retreat_speed, p.retreat_accel) : 0.0;
  };
  double cp = 0.0;
  std::map<std::string, double> kind_head, kind_tail;
  for (size_t i = 0; i < n; ++i) {
    cp = std::max(cp, head[i] + dur[i] + tail[i]);
    const std::string& k = g[i].kind;
    const double h = std::max(0.0, head[i] - pre_s(k));
    const double t = std::max(0.0, tail[i] - post_s(k));
    kind_head[k] = kind_head.count(k) ? std::min(kind_head[k], h) : h;
    kind_tail[k] = kind_tail.count(k) ? std::min(kind_tail[k], t) : t;
  }

  res.exchange_s = (p.first_in_s + p.last_out_s + (p.bays - 1) * p.between_s) / p.bays;
  auto window_term = [&](const std::string& name, double w, const std::string& detail) {
    res.terms.push_back({name, detail, true, w, res.exchange_s + w});
  };
  window_term("critical_path", cp,
              "rail_set > module_set > locate > pin > swage, process times only");

  for (const auto& [group, count] : p.stations) {
    double work = 0.0, h = std::numeric_limits<double>::infinity(), tl = h;
    std::string kinds;
    for (const std::string& k : KindNames()) {
      if (p.kinds.at(k).station != group || !TouchesTheBay(k)) continue;
      work += res.work_s.at(k);
      h = std::min(h, kind_head.at(k));
      tl = std::min(tl, kind_tail.at(k));
      kinds += (kinds.empty() ? "" : "+") + k;
    }
    if (kinds.empty()) continue;
    // Takes the group must make inside the window: parts it sets beyond what
    // its stations can hold when its first set of that part begins.
    const std::pair<const char*, const char*> take_set[] = {{"rail_take", "rail_set"},
                                                            {"module_take", "module_set"}};
    for (const auto& [take, set] : take_set) {
      const Kind& tk = p.kinds.at(take);
      if (tk.station != group || p.kinds.at(set).station != group) continue;
      const bool rails = std::string(take) == "rail_take";
      const int parts = rails ? p.rails : p.modules;
      const int held = rails ? p.rails_held : p.modules_held;
      const int inside = std::max(0, parts - count * held);
      if (inside == 0) continue;
      work += inside * tk.process_s + CeilDiv(inside, held) * visit_s(take);
      kinds += "+" + std::string(take) + " x" + std::to_string(inside);
    }
    window_term("group:" + group, h + work / count + tl,
                "head " + Fmt(h) + " + (" + kinds + ") " + Fmt(work) + " / " +
                    std::to_string(count) + " + tail " + Fmt(tl));
  }
  for (const std::string& k : KindNames()) {
    if (!TouchesTheBay(k)) continue;
    const int a = able(k);
    window_term("kind:" + k, kind_head.at(k) + res.work_s.at(k) / a + kind_tail.at(k),
                "head " + Fmt(kind_head.at(k)) + " + " + Fmt(res.work_s.at(k)) + " / " +
                    std::to_string(a) + " + tail " + Fmt(kind_tail.at(k)));
  }
  for (const auto& [group, count] : p.stations) {
    double work = 0.0;
    for (const std::string& k : KindNames()) {
      if (p.kinds.at(k).station == group) work += res.work_s.at(k);
    }
    if (work == 0.0) continue;
    res.terms.push_back({"span:" + group,
                         "all its work " + Fmt(work) + " / " + std::to_string(count), false,
                         0.0, work / count});
  }
  for (const Term& t : res.terms) {
    if (t.window) res.window_s = std::max(res.window_s, t.window_s);
    if (t.cycle_s > res.bound_s || res.binding.empty()) {
      res.bound_s = t.cycle_s;
      res.binding = t.name;
    }
  }
  res.interval_s = p.between_s + res.window_s;
  for (const Term& t : res.terms) {
    if (!t.window) res.interval_s = std::max(res.interval_s, t.cycle_s);
  }
  return res;
}

}  // namespace bound
