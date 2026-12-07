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

#include "layout/pin_chain.h"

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

std::vector<int> IntList(const json& j, const std::string& key, const std::string& where) {
  if (!j.contains(key)) throw std::runtime_error(where + ": no field " + key);
  const json& v = j.at(key);
  if (!v.is_object() || !v.contains("value") || !v.at("value").is_array() ||
      !v.contains("basis") || !v.at("basis").is_string()) {
    throw std::runtime_error(where + "." + key + ": not {\"value\": [...], \"basis\": ...}");
  }
  std::vector<int> out;
  for (const json& x : v.at("value")) out.push_back(x.get<int>());
  return out;
}

// One step of a window's precedence graph: a step that touches the bay,
// with the steps of the same window it waits for.
struct Node {
  std::string kind;
  std::vector<int> preds;
  int part = 0;  // The rail (rail_set, strap_bolt) or module (the others).
};

// The window graph of the given rails and modules (a stage, or the whole
// bay). A module's rail set in an earlier stage is no step of this window.
std::vector<Node> WindowGraph(const Params& p, const std::vector<int>& rails,
                              const std::vector<int>& modules,
                              const std::vector<int>& holes) {
  std::vector<Node> g;
  std::map<int, int> rail_set;
  for (int r : rails) {
    rail_set[r] = static_cast<int>(g.size());
    g.push_back({"rail_set", {}, r});
  }
  for (int r : rails) g.push_back({"strap_bolt", {rail_set[r]}, r});
  // A module's holes are one chain (bound.md, "The module's chain"): the
  // holes are located one after another, each pinned before the next is
  // located (bay/bay_hardware.h, kLocateOrder), and each collar is swaged
  // once all the module's pins are in. The planner and the verifier hold
  // both (layout/layout_plan.cc and layout/layout_replay.cc: a hole step waits for
  // the module's hole step before it, a swage under swage_after_pins for the
  // module's last pin), whichever station works each step. The order of the
  // swages among themselves is not held under swage_after_pins: none here.
  // Under the pin chain V1 (Params::pin_chain, layout/pin_chain.h) the
  // locates wait for the pins V1LocateAfter names and the swages for those
  // V1SwageAfter names, as the planner's and the verifier's.
  const bool v1 = p.pin_chain == cell::layout::kPinChainV1;
  auto add_holes = [&](int m, const std::vector<int>& after) {
    std::vector<int> before = after;
    std::vector<int> pins;  // Node of the pin at each position of the locate order.
    for (int k = 0; k < p.pins_per_module; ++k) {
      const int locate = static_cast<int>(g.size());
      if (v1 && k > 0) {
        before.clear();
        for (int q : cell::layout::V1LocateAfter(k, p.pins_per_module)) before.push_back(pins[q]);
      }
      g.push_back({"locate", before, m});
      g.push_back({"pin", {locate}, m});
      pins.push_back(locate + 1);
      before = {locate + 1};
    }
    if (v1) {
      before.clear();
      for (int q : cell::layout::V1SwageAfter(p.pins_per_module)) before.push_back(pins[q]);
    }
    for (int k = 0; k < p.pins_per_module; ++k) g.push_back({"swage", before, m});
  };
  auto has = [](const std::vector<int>& v, int x) {
    return std::find(v.begin(), v.end(), x) != v.end();
  };
  for (int m : modules) {
    const int set = static_cast<int>(g.size());
    Node n{"module_set", {}, m};
    for (int r : {m, m + 1}) {
      if (rail_set.count(r) != 0) n.preds.push_back(rail_set[r]);
    }
    g.push_back(n);
    if (has(holes, m)) add_holes(m, {set});
  }
  // The holes of an earlier window's modules: they wait for nothing here.
  for (int m : holes) {
    if (!has(modules, m)) add_holes(m, {});
  }
  return g;
}

// The terms of one window: a stage's or the whole bay's.
class Window {
 public:
  Window(const Params& p, std::vector<Node> g, std::map<std::string, int> n, bool held)
      : p_(p), g_(std::move(g)), n_(std::move(n)), held_(held) {}

  std::vector<Term> Terms();

 private:
  struct Load {
    double work = 0, moves = 0;
  };
  double Visit(const std::string& kind) const {
    return ApproachS(p_, kind) + RetreatS(p_, kind) + p_.settle_s;
  }
  bool HasVisit(const std::string& kind) const { return kind != "pin" && kind != "swage"; }
  double Pre(const std::string& kind) const {
    return HasVisit(kind) ? p_.settle_s + ApproachS(p_, kind) : 0.0;
  }
  double Post(const std::string& kind) const {
    return HasVisit(kind) ? RetreatS(p_, kind) : 0.0;
  }
  double Full(const std::string& kind) const {
    return p_.kinds.at(kind).process_s + (HasVisit(kind) ? Visit(kind) : 0.0);
  }
  const std::string& Group(int i) const { return p_.kinds.at(g_[i].kind).station; }
  int Stations(const std::string& group) const {
    const auto it = n_.find(group);
    return it == n_.end() ? 0 : it->second;
  }
  // The work of group h's steps in `set` (with the takes the window must
  // hold when `takes`) and the floor on the moves between their visits,
  // done by `n` stations. Lowered by the first move-in and approach and
  // the last retreat of each station when `trim`.
  Load LoadOf(const std::string& h, const std::vector<int>& set, int n, bool takes,
              bool trim) const;
  double MoveOf(const std::string& h, bool stock) const {
    const auto it = p_.motion.find(h);
    if (it == p_.motion.end() || !it->second.set) return 0.0;
    return MoveS(stock ? it->second.stock_bay_m : it->second.bay_bay_m, it->second);
  }
  // Floors on the time from the window's opening to the start of node i's
  // process (head) and from its end to the window's closing (tail), with
  // the group that makes each.
  // The group of node i itself is left out: its own work is the term's.
  std::pair<double, std::string> Head(int i) const;
  std::pair<double, std::string> Tail(int i) const;
  void Closures();

  const Params& p_;
  std::vector<Node> g_;
  std::map<std::string, int> n_;
  bool held_;  // Stations may hold parts when the window opens.
  std::vector<std::vector<int>> anc_, desc_;
  std::vector<double> path_head_, path_tail_;
};

Window::Load Window::LoadOf(const std::string& h, const std::vector<int>& set, int n,
                            bool takes, bool trim) const {
  Load l;
  int bay_visits = 0, rails = 0, modules = 0;
  double pre = 0.0, post = 0.0;
  for (int i : set) {
    if (Group(i) != h) continue;
    const std::string& k = g_[i].kind;
    l.work += Full(k);
    if (HasVisit(k)) ++bay_visits;
    rails += k == "rail_set" ? 1 : 0;
    modules += k == "module_set" ? 1 : 0;
    pre = std::max(pre, Pre(k));
    post = std::max(post, Post(k));
  }
  if (bay_visits == 0 && l.work == 0.0) return l;
  int take_visits = 0, take_kinds = 0;
  if (takes) {
    const std::pair<const char*, int> take_set[] = {{"rail_take", rails},
                                                    {"module_take", modules}};
    for (const auto& [take, parts] : take_set) {
      const Kind& tk = p_.kinds.at(take);
      if (tk.station != h || parts == 0) continue;
      const bool rail = std::string(take) == "rail_take";
      const int held = rail ? p_.rails_held : p_.modules_held;
      const int inside = std::max(0, parts - (held_ ? n * held : 0));
      if (inside == 0) continue;
      const int visits = CeilDiv(inside, held);
      l.work += inside * tk.process_s + visits * Visit(take);
      take_visits += visits;
      ++take_kinds;
      pre = std::max(pre, Pre(take));
      if (n > 1) post = std::max(post, Post(take));
    }
  }
  // Each station's visits: runs of takes split its visits to the bay; a
  // run holds at most one visit of each take kind (a visit fills what the
  // station holds of that part).
  const int runs = take_kinds == 0 ? 0 : CeilDiv(take_visits, take_kinds);
  const int stock_moves = std::max(0, 2 * runs - 2 * n);
  const int bay_moves = std::max(0, bay_visits - runs - n);
  l.moves = stock_moves * MoveOf(h, true) + bay_moves * MoveOf(h, false);
  if (trim) l.work = std::max(0.0, l.work - n * (pre + post));
  return l;
}

void Window::Closures() {
  const size_t n = g_.size();
  anc_.assign(n, {});
  desc_.assign(n, {});
  std::vector<std::vector<char>> a(n, std::vector<char>(n, 0));
  for (size_t i = 0; i < n; ++i) {  // Preds come before their steps.
    for (int q : g_[i].preds) {
      a[i][q] = 1;
      for (size_t k = 0; k < n; ++k) a[i][k] |= a[q][k];
    }
  }
  for (size_t i = 0; i < n; ++i) {
    for (size_t k = 0; k < n; ++k) {
      if (a[i][k] != 0) {
        anc_[i].push_back(static_cast<int>(k));
        desc_[k].push_back(static_cast<int>(i));
      }
    }
  }
  path_head_.assign(n, 0.0);
  path_tail_.assign(n, 0.0);
  for (size_t i = 0; i < n; ++i) {
    for (int q : g_[i].preds) {
      path_head_[i] = std::max(path_head_[i], path_head_[q] + p_.kinds.at(g_[q].kind).process_s);
    }
  }
  for (size_t i = n; i-- > 0;) {
    for (int q : g_[i].preds) {
      path_tail_[q] = std::max(path_tail_[q], path_tail_[i] + p_.kinds.at(g_[i].kind).process_s);
    }
  }
}

std::pair<double, std::string> Window::Head(int i) const {
  std::pair<double, std::string> best = {path_head_[i], "path"};
  for (const auto& [h, n] : n_) {
    if (n == 0 || h == Group(i)) continue;
    const Load l = LoadOf(h, anc_[i], n, true, true);
    const double v = (l.work + l.moves) / n;
    if (v > best.first) best = {v, h};
  }
  return best;
}

std::pair<double, std::string> Window::Tail(int i) const {
  std::pair<double, std::string> best = {path_tail_[i], "path"};
  for (const auto& [h, n] : n_) {
    if (n == 0 || h == Group(i)) continue;
    const Load l = LoadOf(h, desc_[i], n, false, true);
    const double v = (l.work + l.moves) / n;
    if (v > best.first) best = {v, h};
  }
  return best;
}

std::vector<Term> Window::Terms() {
  Closures();
  std::vector<Term> terms;
  if (g_.empty()) return terms;
  double cp = 0.0;
  for (size_t i = 0; i < g_.size(); ++i) {
    cp = std::max(cp, path_head_[i] + p_.kinds.at(g_[i].kind).process_s + path_tail_[i]);
  }
  Term c;
  c.name = "critical_path";
  c.detail = "rail_set > module_set > (locate > pin) x " + std::to_string(p_.pins_per_module) +
             " > swage, process times only";
  c.window = true;
  c.window_s = c.work_s = cp;
  terms.push_back(c);

  // A step of a group starts with its move-in and approach and ends with its
  // retreat; each may overlap the steps around it.
  struct Edge {
    double v = std::numeric_limits<double>::infinity();
    std::string by;
  };
  std::map<std::string, Edge> group_head, group_tail, kind_head, kind_tail;
  std::vector<double> heads(g_.size()), tails(g_.size());
  for (size_t i = 0; i < g_.size(); ++i) {
    const std::string& k = g_[i].kind;
    const auto [h, hb] = Head(static_cast<int>(i));
    const auto [t, tb] = Tail(static_cast<int>(i));
    const double hv = std::max(0.0, h - Pre(k)), tv = std::max(0.0, t - Post(k));
    auto lower = [](Edge& e, double v, const std::string& by) {
      if (v < e.v) e = {v, by};
    };
    lower(group_head[Group(static_cast<int>(i))], hv, hb);
    lower(group_tail[Group(static_cast<int>(i))], tv, tb);
    lower(kind_head[k], hv, hb);
    lower(kind_tail[k], tv, tb);
  }
  std::vector<int> all(g_.size());
  for (size_t i = 0; i < g_.size(); ++i) all[i] = static_cast<int>(i);
  auto term = [&](const std::string& name, const Edge& h, const Load& l, int n,
                  const Edge& t, const std::string& what) {
    Term w;
    w.name = name;
    w.window = true;
    w.head_s = h.v;
    w.head_by = h.by;
    w.work_s = l.work / n;
    w.moves_s = l.moves / n;
    w.tail_s = t.v;
    w.tail_by = t.by;
    w.window_s = w.head_s + w.work_s + w.moves_s + w.tail_s;
    w.detail = "head " + Fmt(w.head_s) + " (" + w.head_by + ") + (" + what + " " +
               Fmt(l.work) + " + moves " + Fmt(l.moves) + ") / " + std::to_string(n) +
               " + tail " + Fmt(w.tail_s) + " (" + w.tail_by + ")";
    terms.push_back(w);
  };
  for (const auto& [group, count] : n_) {
    if (group_head.count(group) == 0 || count == 0) continue;
    std::string kinds;
    for (const std::string& k : KindNames()) {
      if (p_.kinds.at(k).station == group && TouchesTheBay(k)) {
        bool here = false;
        for (const Node& nd : g_) here |= nd.kind == k;
        if (here) kinds += (kinds.empty() ? "" : "+") + k;
      }
    }
    // A station whose first step in the window is a take starts at the
    // opening: no head when the group takes inside the window.
    const Load l = LoadOf(group, all, count, true, false);
    const Load no_takes = LoadOf(group, all, count, false, false);
    Edge h = group_head[group];
    if (l.work > no_takes.work) h = {0.0, "takes"};
    term("group:" + group, h, l, count, group_tail[group], kinds + " and takes");
  }
  for (const std::string& k : KindNames()) {
    if (kind_head.count(k) == 0) continue;
    const Kind& kd = p_.kinds.at(k);
    const int n = Stations(kd.station);
    if (n == 0) continue;
    const int a = kd.able == 0 ? n : std::min(kd.able, n);
    std::vector<int> mine;
    for (int i : all) {
      if (g_[i].kind == k) mine.push_back(i);
    }
    Load l;
    l.work = static_cast<double>(mine.size()) * Full(k);
    // Each visit but a station's last is followed by a move to another visit.
    const int visits = HasVisit(k) ? static_cast<int>(mine.size()) : 0;
    // The next visit is to the bay, or a take if the group takes.
    double least = MoveOf(kd.station, false);
    for (const char* take : {"rail_take", "module_take"}) {
      if (p_.kinds.at(take).station == kd.station) {
        least = std::min(least, MoveOf(kd.station, true));
      }
    }
    l.moves = std::max(0, visits - a) * least;
    term("kind:" + k, kind_head[k], l, a, kind_tail[k], k);
  }
  return terms;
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

double LegToppS(double length_m, double speed, double accel) {
  if (length_m <= 0) return 0;
  if (std::sqrt(length_m * accel) <= speed) return 2.0 * std::sqrt(length_m / accel);
  return length_m / speed + speed / accel;
}

namespace {
bool LegTopp(const Params& p, const std::string& kind) {
  const auto it = p.leg_time_optimal.find(p.kinds.at(kind).station);
  return it != p.leg_time_optimal.end() && it->second;
}
}  // namespace

double ApproachS(const Params& p, const std::string& kind) {
  const double l = p.kinds.at(kind).approach_m;
  return LegTopp(p, kind) ? LegToppS(l, p.leg_speed, p.leg_accel)
                          : LegS(l, p.leg_speed, p.leg_accel);
}

double RetreatS(const Params& p, const std::string& kind) {
  const double l = p.kinds.at(kind).retreat_m;
  return LegTopp(p, kind) ? LegToppS(l, p.retreat_speed, p.retreat_accel)
                          : LegS(l, p.retreat_speed, p.retreat_accel);
}

double MoveS(double distance_m, const Motion& m) {
  if (!m.set || distance_m <= 0) return 0.0;
  auto g = [](double t, double rise) {
    if (rise <= 0) return t;
    return t >= 2 * rise ? t - rise : t * t / (4 * rise);
  };
  auto reach = [&](double t) {
    double d = m.tool_speed * g(t, m.to_full_speed_s);
    if (m.track_speed > 0) d += m.track_speed * g(t, m.track_speed / m.track_accel);
    return d;
  };
  double lo = 0.0, hi = 1.0;
  while (reach(hi) < distance_m) hi *= 2;
  for (int i = 0; i < 100; ++i) {
    const double mid = 0.5 * (lo + hi);
    (reach(mid) < distance_m ? lo : hi) = mid;
  }
  return hi;
}

Params ParseParams(const std::string& json_text) {
  const json j = json::parse(json_text);
  Params p;
  p.name = j.value("name", std::string("unnamed"));
  for (const auto& [key, field] : {std::pair<const char*, double*>{"reference_cycle_s",
                                                                  &p.reference_cycle_s},
                                   {"reference_bound_s", &p.reference_bound_s}}) {
    if (j.contains(key)) *field = NonNegative(j, key, "file");
  }
  const json& bay = j.at("bay");
  p.bays = Count(bay, "bays", "bay");
  p.rails = Count(bay, "rails", "bay");
  p.modules = Count(bay, "modules", "bay");
  p.pins_per_module = Count(bay, "pins_per_module", "bay");
  if (p.rails != p.modules + 1) throw std::runtime_error("bay: rails must be modules + 1");
  p.rails_held = Count(bay, "rails_held", "bay");
  p.modules_held = Count(bay, "modules_held", "bay");
  p.pins_per_magazine = Count(bay, "pins_per_magazine", "bay");
  if (bay.contains("pin_chain")) {  // Task 277: {"value": "serial" | V1, "basis": ...}.
    const json& c = bay.at("pin_chain");
    if (!c.is_object() || !c.contains("value") || !c.at("value").is_string() ||
        !c.contains("basis") || !c.at("basis").is_string()) {
      throw std::runtime_error("bay.pin_chain: not {\"value\": \"...\", \"basis\": ...}");
    }
    p.pin_chain = c.at("value").get<std::string>();
    if (p.pin_chain != cell::layout::kPinChainSerial && p.pin_chain != cell::layout::kPinChainV1) {
      throw std::runtime_error("bay.pin_chain: not \"serial\" or \"h0_h2_then_h3_h1\"");
    }
  }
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
    const std::string w = "stations." + name;
    p.stations[name] = Count(s, "count", w);
    if (s.contains("leg_time_optimal")) {
      p.leg_time_optimal[name] = NonNegative(s, "leg_time_optimal", w) > 0;
    }
    if (s.contains("motion")) {
      const json& mj = s.at("motion");
      Motion m;
      m.set = true;
      m.tool_speed = Positive(mj, "tool_speed_m_s", w + ".motion");
      m.to_full_speed_s = NonNegative(mj, "to_full_speed_s", w + ".motion");
      m.track_speed = NonNegative(mj, "track_speed_m_s", w + ".motion");
      m.track_accel = m.track_speed > 0 ? Positive(mj, "track_accel_m_s2", w + ".motion") : 0.0;
      m.bay_bay_m = NonNegative(mj, "bay_bay_m", w + ".motion");
      m.stock_bay_m = NonNegative(mj, "stock_bay_m", w + ".motion");
      p.motion[name] = m;
    }
  }
  if (j.contains("staging")) {
    const json& st = j.at("staging");
    p.transfer_s = NonNegative(st, "transfer_s", "staging");
    std::vector<int> rail_stage(p.rails, -1), module_stage(p.modules, -1);
    for (const json& sj : st.at("stages")) {
      Stage stage;
      stage.name = sj.at("name").get<std::string>();
      const std::string w = "staging.stages." + stage.name;
      const int index = static_cast<int>(p.stages.size());
      stage.rails = IntList(sj, "rails", w);
      stage.modules = IntList(sj, "modules", w);
      stage.holes = sj.contains("holes") ? IntList(sj, "holes", w) : stage.modules;
      for (int r : stage.rails) {
        if (r < 0 || r >= p.rails || rail_stage[r] >= 0) throw std::runtime_error(w + ": rail");
        rail_stage[r] = index;
      }
      for (int m : stage.modules) {
        if (m < 0 || m >= p.modules || module_stage[m] >= 0) {
          throw std::runtime_error(w + ": module");
        }
        module_stage[m] = index;
      }
      for (const auto& [group, count] : p.stations) {
        if (!sj.at("reach").contains(group)) throw std::runtime_error(w + ": no reach of " + group);
        const double x = Value(sj.at("reach"), group, w + ".reach");
        if (x < 0 || x > count || x != std::floor(x)) {
          throw std::runtime_error(w + ".reach." + group + ": 0 to the group's count");
        }
        stage.reach[group] = static_cast<int>(x);
      }
      p.stages.push_back(stage);
    }
    for (int r = 0; r < p.rails; ++r) {
      if (rail_stage[r] < 0) throw std::runtime_error("staging: rail in no stage");
    }
    // Each module's holes in one stage, at or after the module's.
    std::vector<int> hole_stage(p.modules, -1);
    for (size_t s = 0; s < p.stages.size(); ++s) {
      for (int m : p.stages[s].holes) {
        if (m < 0 || m >= p.modules || hole_stage[m] >= 0 ||
            (module_stage[m] >= 0 && module_stage[m] > static_cast<int>(s))) {
          throw std::runtime_error("staging.stages." + p.stages[s].name + ": holes");
        }
        hole_stage[m] = static_cast<int>(s);
      }
    }
    for (int m = 0; m < p.modules; ++m) {
      if (hole_stage[m] < 0) {
        throw std::runtime_error("staging: holes of module " + std::to_string(m) +
                                 " in no stage");
      }
    }
    for (int m = 0; m < p.modules; ++m) {
      // A module is set on its two rails, set in its stage or an earlier one.
      if (module_stage[m] < 0 || rail_stage[m] > module_stage[m] ||
          rail_stage[m + 1] > module_stage[m]) {
        throw std::runtime_error("staging: module " + std::to_string(m) +
                                 " in no stage or before a rail of its own");
      }
    }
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
    return ApproachS(p, kind) + RetreatS(p, kind) + p.settle_s;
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

  res.exchange_s = (p.first_in_s + p.last_out_s + (p.bays - 1) * p.between_s) / p.bays;
  auto add = [&](Term t) {
    t.cycle_s = res.exchange_s + t.window_s;
    res.terms.push_back(t);
  };
  // The whole bay's window: every touching step, every station.
  std::vector<int> all_rails(p.rails), all_modules(p.modules);
  for (int r = 0; r < p.rails; ++r) all_rails[r] = r;
  for (int m = 0; m < p.modules; ++m) all_modules[m] = m;
  Window bay(p, WindowGraph(p, all_rails, all_modules, all_modules), p.stations, true);
  for (const Term& t : bay.Terms()) add(t);
  // Stages: each stage's window holds the steps on its parts; the windows
  // follow one another with a transfer between two.
  if (!p.stages.empty()) {
    Term st;
    st.name = "stages";
    st.window = true;
    std::string detail;
    for (size_t s = 0; s < p.stages.size(); ++s) {
      const Stage& stage = p.stages[s];
      std::vector<Node> g = WindowGraph(p, stage.rails, stage.modules, stage.holes);
      if (s + 1 < p.stages.size()) {
        // A following group's steps may wait for a later window: left out.
        std::vector<int> keep(g.size(), -1);
        std::vector<Node> h;
        for (size_t i = 0; i < g.size(); ++i) {
          const std::string& grp = p.kinds.at(g[i].kind).station;
          if (p.follows.count(grp) != 0 && p.follows.at(grp)) continue;
          keep[i] = static_cast<int>(h.size());
          Node nd = g[i];
          nd.preds.clear();
          for (int q : g[i].preds) {
            if (keep[q] >= 0) nd.preds.push_back(keep[q]);
          }
          h.push_back(nd);
        }
        g = h;
      }
      StageResult sr;
      sr.name = stage.name;
      // Stations hold nothing when a transfer opens a stage (every arm ends
      // the stage before at its wait pose, layout/layout_plan_stages.h).
      sr.terms = Window(p, g, stage.reach, s == 0).Terms();
      for (const Term& t : sr.terms) {
        if (t.window_s > sr.window_s || sr.binding.name.empty()) {
          sr.window_s = t.window_s;
          sr.binding = t;
        }
      }
      st.window_s += sr.window_s;
      st.head_s += sr.binding.head_s;
      st.work_s += sr.binding.work_s;
      st.moves_s += sr.binding.moves_s;
      st.tail_s += sr.binding.tail_s;
      detail += (detail.empty() ? "" : " + ") + std::string("stage ") + stage.name + " " +
                Fmt(sr.window_s) + " (" + sr.binding.name + ")";
      res.stages.push_back(sr);
    }
    const double transfers = (static_cast<double>(p.stages.size()) - 1) * p.transfer_s;
    st.window_s += transfers;
    st.detail = detail + " + transfers " + Fmt(transfers);
    add(st);
  }

  for (const auto& [group, count] : p.stations) {
    double work = 0.0;
    for (const std::string& k : KindNames()) {
      if (p.kinds.at(k).station == group) work += res.work_s.at(k);
    }
    if (work == 0.0) continue;
    Term t;
    t.name = "span:" + group;
    t.detail = "all its work " + Fmt(work) + " / " + std::to_string(count);
    t.cycle_s = work / count;
    res.terms.push_back(t);
  }
  for (const Term& t : res.terms) {
    if (t.window) res.window_s = std::max(res.window_s, t.window_s);
    if (t.cycle_s > res.bound_s || res.binding.empty()) {
      res.bound_s = t.cycle_s;
      res.binding = t.name;
      res.moves_s = t.moves_s;
    }
  }
  res.interval_s = p.between_s + res.window_s;
  for (const Term& t : res.terms) {
    if (!t.window) res.interval_s = std::max(res.interval_s, t.cycle_s);
  }
  return res;
}

}  // namespace bound
