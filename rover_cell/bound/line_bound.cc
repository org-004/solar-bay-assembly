// line_bound.cc: the line's lower bound (line_bound.h; bound.md, "A line of
// fixed stations").

#include "rover_cell/bound/line_bound.h"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include <nlohmann/json.hpp>

namespace bound {
namespace {

using json = nlohmann::json;

double Value(const json& j, const std::string& key, const std::string& where) {
  if (!j.contains(key)) throw std::runtime_error(where + ": no field " + key);
  const json& v = j.at(key);
  if (!v.is_object() || !v.contains("value") || !v.at("value").is_number()) {
    throw std::runtime_error(where + "." + key + ": not {\"value\": number, \"basis\": ...}");
  }
  if (!v.contains("basis") || !v.at("basis").is_string()) {
    throw std::runtime_error(where + "." + key + ": no basis");
  }
  const double x = v.at("value").get<double>();
  if (!(x >= 0)) throw std::runtime_error(where + "." + key + ": must be >= 0");
  return x;
}

double Positive(const json& j, const std::string& key, const std::string& where) {
  const double x = Value(j, key, where);
  if (!(x > 0)) throw std::runtime_error(where + "." + key + ": must be > 0");
  return x;
}

std::vector<int> Ints(const json& j, const std::string& key, const std::string& where) {
  if (!j.contains(key) || !j.at(key).is_object() || !j.at(key).contains("value") ||
      !j.at(key).at("value").is_array() || !j.at(key).contains("basis")) {
    throw std::runtime_error(where + "." + key + ": not {\"value\": [...], \"basis\": ...}");
  }
  std::vector<int> out;
  for (const json& x : j.at(key).at("value")) out.push_back(x.get<int>());
  return out;
}

const std::vector<std::string>& LineKinds() {
  static const std::vector<std::string> kinds = {"rail_take", "rail_set", "strap_bolt",
                                                 "module_take", "module_set"};
  return kinds;
}

// The earliest schedule: each node's time is the largest of its
// predecessors' plus their floors; the binding predecessor is kept.
struct Node {
  double t = 0;
  int pred = -1;
  std::string what, category;
  double c = 0;  // The floor from the binding predecessor.
};

class Schedule {
 public:
  Schedule() { nodes_.push_back(Node{}); }  // Node 0: the start of bay 0's tube_in.
  struct In {
    int node;
    double c;
    std::string what, category;
  };
  int Add(const std::vector<In>& ins) {
    Node n;
    bool first = true;
    for (const In& in : ins) {
      if (in.node < 0) continue;
      const double t = nodes_[in.node].t + in.c;
      if (first || t > n.t + 1e-12) {
        n.t = t;
        n.pred = in.node;
        n.what = in.what;
        n.category = in.category;
        n.c = in.c;
        first = false;
      }
    }
    nodes_.push_back(n);
    return static_cast<int>(nodes_.size()) - 1;
  }
  double T(int i) const { return nodes_[i].t; }
  std::vector<LinePiece> Chain(int end) const {
    std::vector<LinePiece> out;
    for (int i = end; i > 0; i = nodes_[i].pred) {
      const Node& n = nodes_[i];
      if (n.c > 0 || n.category == "back_to_back") out.push_back({n.what, n.category, n.c});
    }
    std::reverse(out.begin(), out.end());
    return out;
  }

 private:
  std::vector<Node> nodes_;
};

std::string Part(const std::string& kind, int part) {
  return kind + (kind == "module_set" ? " module " : " rail ") + std::to_string(part);
}

}  // namespace

bool IsLineFile(const std::string& json_text) {
  const json j = json::parse(json_text, nullptr, false);
  return j.is_object() && j.contains("form") && j.at("form") == "line";
}

LineParams ParseLineParams(const std::string& json_text) {
  const json j = json::parse(json_text);
  if (!j.contains("form") || j.at("form") != "line") throw std::runtime_error("not a line file");
  LineParams p;
  p.name = j.value("name", std::string("unnamed"));
  if (j.contains("reference_cycle_s")) p.reference_cycle_s = Value(j, "reference_cycle_s", "file");
  const json& bay = j.at("bay");
  p.bays = static_cast<int>(Positive(bay, "bays", "bay"));
  p.modules = static_cast<int>(Positive(bay, "modules", "bay"));
  const json& t = j.at("time_model");
  p.settle_s = Value(t, "settle_s", "time_model");
  p.leg_speed = Positive(t, "leg_speed", "time_model");
  p.leg_accel = Positive(t, "leg_accel", "time_model");
  p.retreat_speed = Positive(t, "retreat_speed", "time_model");
  p.retreat_accel = Positive(t, "retreat_accel", "time_model");
  const json& e = j.at("exchange");
  p.tube_in_s = Value(e, "tube_in_s", "exchange");
  p.align_s = Value(e, "align_s", "exchange");
  p.index_s = Value(e, "index_s", "exchange");
  p.bay_out_s = Value(e, "bay_out_s", "exchange");
  for (const std::string& k : LineKinds()) {
    const json& kj = j.at("kinds").at(k);
    Kind kind;
    kind.process_s = Value(kj, "process_s", "kinds." + k);
    kind.approach_m = Value(kj, "approach_m", "kinds." + k);
    kind.retreat_m = Value(kj, "retreat_m", "kinds." + k);
    p.kinds[k] = kind;
  }
  for (const json& a : j.at("arms")) {
    LineArm arm;
    arm.name = a.at("name").get<std::string>();
    const std::string where = "arms." + arm.name;
    arm.sets = a.at("sets").get<std::string>();
    arm.takes = a.value("takes", std::string());
    if (arm.sets != "rail_set" && arm.sets != "strap_bolt" && arm.sets != "module_set") {
      throw std::runtime_error(where + ".sets: rail_set, strap_bolt or module_set");
    }
    if (!arm.takes.empty() && !p.kinds.count(arm.takes)) {
      throw std::runtime_error(where + ".takes: " + arm.takes);
    }
    arm.parts = Ints(a, "parts", where);
    arm.leg_time_optimal = Value(a, "leg_time_optimal", where) > 0;
    const json& m = a.at("motion");
    arm.motion.set = true;
    arm.motion.tool_speed = Positive(m, "tool_speed_m_s", where + ".motion");
    arm.motion.to_full_speed_s = Value(m, "to_full_speed_s", where + ".motion");
    arm.motion.stock_bay_m = Value(m, "stock_bay_m", where + ".motion");
    p.arms.push_back(arm);
  }
  for (const json& s : j.at("stops")) {
    LineStop stop;
    stop.name = s.at("name").get<std::string>();
    stop.rails = Ints(s, "rails", "stops." + stop.name);
    stop.modules = Ints(s, "modules", "stops." + stop.name);
    p.stops.push_back(stop);
  }
  if (p.stops.empty()) throw std::runtime_error("stops: none");
  // Each rail set and bolted once, each module set once, by one arm.
  for (const std::string& kind : {"rail_set", "strap_bolt", "module_set"}) {
    const int n = kind == std::string("module_set") ? p.modules : p.modules + 1;
    std::vector<int> count(n, 0), at_stop(n, 0);
    for (const LineArm& a : p.arms) {
      if (a.sets != kind) continue;
      for (const int part : a.parts) {
        if (part < 0 || part >= n) throw std::runtime_error(a.name + ": no " + Part(kind, part));
        ++count[part];
      }
    }
    for (const LineStop& s : p.stops) {
      for (const int part : kind == std::string("module_set") ? s.modules : s.rails) {
        if (part < 0 || part >= n) throw std::runtime_error("stop " + s.name + ": " + Part(kind, part));
        ++at_stop[part];
      }
    }
    for (int i = 0; i < n; ++i) {
      if (count[i] != 1 || at_stop[i] != 1) {
        throw std::runtime_error(Part(kind, i) + ": not done once by one arm at one stop");
      }
    }
  }
  return p;
}

LineParams ReadLineParams(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("cannot read " + path);
  std::stringstream s;
  s << in.rdbuf();
  return ParseLineParams(s.str());
}

LineResult ComputeLine(const LineParams& p) {
  LineResult r;
  auto approach = [&](const std::string& k, bool topp) {
    const double l = p.kinds.at(k).approach_m;
    return topp ? LegToppS(l, p.leg_speed, p.leg_accel) : LegS(l, p.leg_speed, p.leg_accel);
  };
  auto retreat = [&](const std::string& k, bool topp) {
    const double l = p.kinds.at(k).retreat_m;
    return topp ? LegToppS(l, p.retreat_speed, p.retreat_accel)
                : LegS(l, p.retreat_speed, p.retreat_accel);
  };
  // Per arm: its legs, the take's visit and the moves of a round trip.
  struct ArmFloors {
    double a = 0, work = 0, ret = 0, trip = 0, first = 0;
  };
  std::map<std::string, ArmFloors> floors;
  std::map<std::pair<std::string, int>, int> arm_of;  // (kind, part) -> arm index.
  for (size_t i = 0; i < p.arms.size(); ++i) {
    const LineArm& arm = p.arms[i];
    ArmFloors f;
    f.a = approach(arm.sets, arm.leg_time_optimal);
    f.work = p.kinds.at(arm.sets).process_s;
    f.ret = retreat(arm.sets, arm.leg_time_optimal);
    r.visit_s[arm.sets] = f.a + f.work + f.ret;
    if (!arm.takes.empty()) {
      const double move = MoveS(arm.motion.stock_bay_m, arm.motion) + p.settle_s;
      const double take = approach(arm.takes, arm.leg_time_optimal) +
                          p.kinds.at(arm.takes).process_s + retreat(arm.takes, arm.leg_time_optimal);
      r.visit_s[arm.takes] = take;
      f.trip = move + take + move;
      f.first = p.settle_s + take + move;
    } else {
      f.trip = p.settle_s;
    }
    r.round_trip_s[arm.name] = f.ret + f.trip;
    floors[arm.name] = f;
    for (const int part : arm.parts) arm_of[{arm.sets, part}] = static_cast<int>(i);
  }

  Schedule s;
  const int S = static_cast<int>(p.stops.size());
  std::vector<int> free(p.arms.size(), -1);  // Node from which each arm may approach.
  int last_arrival = -1, last_out = -1, prev_out = -1;
  for (int b = 0; b < p.bays; ++b) {
    const std::string bay = "bay " + std::to_string(b) + " ";
    const int tube = b == 0 ? 0 : s.Add({{last_arrival, 0.0, bay + "tube_in once bay " +
                                          std::to_string(b - 1) + " is at its last stop",
                                          "back_to_back"}});
    int arrival = s.Add({{tube, p.tube_in_s + p.align_s, bay + "tube_in and align", "exchange"}});
    if (b == 0) {
      for (size_t i = 0; i < p.arms.size(); ++i) {
        const double first = floors[p.arms[i].name].first;
        free[i] = s.Add({{arrival, first, bay + p.arms[i].name + " first take", "round_trip"}});
      }
    }
    std::map<int, int> bolted;  // Rail -> its bolt's work end.
    for (int k = 0; k < S; ++k) {
      const LineStop& stop = p.stops[k];
      const std::string at = bay + "stop " + stop.name + " ";
      std::vector<Schedule::In> leave = {{arrival, 0.0, at + "arrival", "index"}};
      auto visit = [&](const std::string& kind, int part,
                       std::vector<Schedule::In> also) -> int {
        const int ai = arm_of.at({kind, part});
        const LineArm& arm = p.arms[ai];
        const ArmFloors& f = floors[arm.name];
        also.push_back({arrival, 0.0, at + "arrival", "index"});
        also.push_back({free[ai], 0.0, at + arm.name + " free", "round_trip"});
        const int start = s.Add(also);
        const std::string cat = kind == "module_set" ? "module_set" : "rail_chain";
        const std::string what = at + Part(kind, part) + " (" + arm.name + ")";
        const int work_end = s.Add({{start, f.a + f.work, what + " approach and work", cat}});
        const int ret_end = s.Add({{work_end, f.ret, what + " retreat", cat}});
        free[ai] = s.Add({{work_end, f.ret + f.trip,
                           what + (arm.takes.empty() ? " retreat and move" : " round trip"),
                           arm.takes.empty() ? cat : "round_trip"}});
        leave.push_back({ret_end, 0.0, what + " retreated", cat});
        return work_end;
      };
      for (const int rail : stop.rails) {
        const int set_end = visit("rail_set", rail, {});
        bolted[rail] = visit("strap_bolt", rail, {{set_end, p.settle_s,
                                                   at + "move into the bolt", "rail_chain"}});
      }
      for (const int m : stop.modules) {
        std::vector<Schedule::In> rails;
        for (const int rail : {m, m + 1}) {
          if (bolted.count(rail)) rails.push_back({bolted[rail], 0.0, at + "rails bolted", "rail_chain"});
        }
        visit("module_set", m, rails);
      }
      if (k == 0 && b > 0) leave.push_back({prev_out, 0.0, at + "bay before out", "back_to_back"});
      const int depart = s.Add(leave);
      if (b == 0) r.stop_s.push_back(s.T(depart) - s.T(arrival));
      if (k + 1 < S) {
        arrival = s.Add({{depart, p.index_s, at + "index", "index"}});
      } else {
        last_arrival = arrival;
        const int out = s.Add({{depart, p.bay_out_s, bay + "bay_out", "exchange"}});
        if (b == 0) r.one_bay_s = s.T(out);
        if (b > 0) r.interval_s = s.T(out) - s.T(last_out);
        last_out = prev_out = out;
      }
    }
  }
  r.span_s = s.T(last_out);
  r.bound_s = r.span_s / p.bays;
  r.chain = s.Chain(last_out);
  for (const LinePiece& piece : r.chain) r.by_category[piece.category] += piece.s;
  return r;
}

double BoundOfFile(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("cannot read " + path);
  std::stringstream text;
  text << in.rdbuf();
  if (IsLineFile(text.str())) return ComputeLine(ParseLineParams(text.str())).bound_s;
  return Compute(ParseParams(text.str())).bound_s;
}

}  // namespace bound
