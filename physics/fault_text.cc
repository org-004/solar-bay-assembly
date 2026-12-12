// The fault count's record and text. See physics/fault_count.h.

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <map>
#include <regex>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <nlohmann/json.hpp>

#include "physics/fault_blind.h"
#include "physics/fault_count.h"

namespace cell::layout {
namespace {

double Round(double v) {
  const double r = std::round(v * 1e4) / 1e4;
  return r == 0.0 ? 0.0 : r;  // No -0.
}

std::string Fmt(const char* format, ...) {
  char buffer[2048];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

// A closure's terms, the largest first, those under 0.00005 mm left out.
std::vector<std::pair<std::string, double>> ClosureTerms(const JointClosure& k) {
  std::vector<std::pair<std::string, double>> t;
  for (const auto& x : k.terms) {
    if (std::abs(x.second) >= 5e-5) t.push_back(x);
  }
  std::stable_sort(t.begin(), t.end(), [](const auto& a, const auto& b) {
    return std::abs(a.second) > std::abs(b.second);
  });
  return t;
}

// A cause without its instance: "physics: module 3 along" and "rail_xy (rail
// 4)" are counted as one cause each over every module and rail.
std::string CauseOf(const std::string& term) {
  std::string s =
      std::regex_replace(term, std::regex(R"( \((rail \d+|x|y|about x|about y)\))"), "");
  return std::regex_replace(s, std::regex(R"( \d+)"), "");
}

struct Totals {
  int faults = 0, line_stops = 0, recovered = 0, spoilt = 0;
};

Totals TotalsOf(const FaultCount& c) {
  Totals t;
  for (const Fault& f : c.faults) {
    ++t.faults;
    if (f.outcome == "line_stops") ++t.line_stops;
    if (f.outcome == "recovered") ++t.recovered;
    if (f.outcome == "spoilt") ++t.spoilt;
  }
  return t;
}

std::vector<std::pair<std::string, int>> Ranked(const std::map<std::string, int>& m) {
  std::vector<std::pair<std::string, int>> v(m.begin(), m.end());
  std::stable_sort(v.begin(), v.end(),
                   [](const auto& a, const auto& b) { return a.second > b.second; });
  return v;
}

std::map<std::string, int> Causes(const FaultCount& c) {
  std::map<std::string, int> out;
  for (const Fault& f : c.faults) ++out[f.cause.empty() ? "(none)" : CauseOf(f.cause)];
  return out;
}

struct MostSensitive {
  std::string kind, row;
  int half = 0, nominal = 0, twice = 0;
};

std::vector<MostSensitive> MostSensitiveOf(const FaultCount& c) {
  std::set<std::string> kinds;
  for (const auto& [k, n] : c.by_kind) kinds.insert(k);
  for (const Sensitivity& s : c.sensitivity) {
    for (const auto& [k, n] : s.half) kinds.insert(k);
    for (const auto& [k, n] : s.twice) kinds.insert(k);
  }
  std::vector<MostSensitive> out;
  for (const std::string& k : kinds) {
    MostSensitive best;
    best.kind = k;
    const auto nominal = c.by_kind.find(k);
    best.nominal = nominal == c.by_kind.end() ? 0 : nominal->second;
    int spread = -1;
    for (const Sensitivity& s : c.sensitivity) {
      const auto h = s.half.find(k);
      const auto t = s.twice.find(k);
      const int half = h == s.half.end() ? 0 : h->second;
      const int twice = t == s.twice.end() ? 0 : t->second;
      if (twice - half > spread) {
        spread = twice - half;
        best.row = s.row;
        best.half = half;
        best.twice = twice;
      }
    }
    if (!c.sensitivity.empty()) out.push_back(best);
  }
  return out;
}

// The tacked stage (task 454): each module's figures, the worst first; the
// record keeps a module a row.
const char* const kTackColumns[] = {
    "bay",     "layout",        "module",        "tacks",  "gust_mps",  "mu",        "clamp_n",
    "lift_mm", "lift_rigid_mm", "lift_twist_mm", "pull_n", "bearing_n", "moved_mm",  "after_mm",
    "slip_mm", "rail_lift_mm",  "neighbour_n",   "side_n", "up_n",      "impulse_ns"};
struct TackRow {
  std::string tacks;
  double lift = 0, rigid = 0, twist = 0, pull = 0, bearing = 0, moved = 0, after = 0, side = 0,
         up = 0, kick = 0;
};
TackRow TackRowOf(const TackFigure& f) {
  TackRow r;
  for (const TackHoleFigures& h : f.stage.holes) {
    if (h.tack) r.tacks += std::to_string(h.hole);
    if (h.lift_mm > r.lift) {
      r.lift = h.lift_mm;
      r.rigid = h.lift_rigid_mm;
      r.twist = h.lift_twist_mm;
    }
    r.pull = std::max(r.pull, h.pull_n);
    r.bearing = std::max(r.bearing, h.bearing_n);
    r.moved = std::max(r.moved, std::hypot(h.entry_dx_mm, h.entry_dy_mm));
    r.after = std::max(r.after, h.after_mm);
    r.side = std::max(r.side, h.side_n);
    r.up = std::max(r.up, h.up_n);
    r.kick = std::max(r.kick, h.impulse_ns);
  }
  return r;
}

nlohmann::ordered_json TackJson(const FaultCount& c) {
  using J = nlohmann::ordered_json;
  J rows = J::array();
  for (const TackFigure& f : c.tack) {
    const TackRow r = TackRowOf(f);
    rows.push_back(J::array({f.bay,
                             f.type,
                             f.module,
                             r.tacks,
                             Round(f.gust),
                             Round(f.mu),
                             Round(f.clamp_n),
                             Round(r.lift),
                             Round(r.rigid),
                             Round(r.twist),
                             Round(r.pull),
                             Round(r.bearing),
                             Round(r.moved),
                             Round(r.after),
                             Round(f.stage.slip_mm),
                             Round(f.stage.rail_lift_mm),
                             Round(f.stage.neighbour_n),
                             Round(r.side),
                             Round(r.up),
                             Round(r.kick)}));
  }
  J columns = J::array();
  for (const char* col : kTackColumns) columns.push_back(col);
  return {
      {"what",
       "each module's tacked stage in physics, from its arm's release to its last rivet "
       "(physics/physics_tack.h): gust at the module, the clips' friction, the clamp; the most "
       "lift of a finish hole while its rivet is in it (rigid and by twist), pull and bearing on "
       "a set rivet, the hole's move from the look to the entry and after, the module's slip, a "
       "rail's lift, a neighbour's push, and the capture and break loads"},
      {"columns", columns},
      {"modules", rows}};
}

std::string TackText(const FaultCount& c) {
  if (c.tack.empty()) return "";
  std::string s;
  TackRow worst;
  for (const TackFigure& f : c.tack) {
    const TackRow r = TackRowOf(f);
    worst.lift = std::max(worst.lift, r.lift);
    worst.pull = std::max(worst.pull, r.pull);
    worst.moved = std::max(worst.moved, r.moved);
    worst.after = std::max(worst.after, r.after);
    worst.bearing = std::max(worst.bearing, r.bearing);
  }
  s += Fmt(
      "tacked stage: %zu modules run from release to their last rivet; most lift of a finish hole %.4f mm, "
      "pull on a set rivet %.1f N, bearing %.1f N, a hole's move to its tip %.4f mm, after it %.4f mm\n",
      c.tack.size(), worst.lift, worst.pull, worst.bearing, worst.moved, worst.after);
  if (!c.zero) return s;
  s +=
      "tacked stage by module (as planned): bay layout module tacks | lift mm (rigid + twist) | pull N | "
      "bearing N | moved mm | after mm | slip mm | rail lift mm | neighbour N | capture side/up N | kick N s\n";
  for (const TackFigure& f : c.tack) {
    const TackRow r = TackRowOf(f);
    s += Fmt(
        "  %d %s %d %s | %.4f (%.4f + %.4f) | %.1f | %.1f | %.4f | %.4f | %.4f | %.4f | %.1f | %.1f/%.1f | %.2f\n",
        f.bay, f.type.c_str(), f.module, r.tacks.c_str(), r.lift, r.rigid, r.twist, r.pull,
        r.bearing, r.moved, r.after, f.stage.slip_mm, f.stage.rail_lift_mm, f.stage.neighbour_n,
        r.side, r.up, r.kick);
  }
  return s;
}

std::string ZeroFigure(const FaultCount& c) { return Fmt("fewer than 3 in %d modules", c.modules); }

}  // namespace

namespace {

// The faults whose largest term is a tube hole's row (task 428), by kind.
std::map<std::string, int> HoleScatter(const FaultCount& c) {
  std::map<std::string, int> out;
  for (const Fault& f : c.faults) {
    if (f.cause.rfind("tube_hole_", 0) == 0 || f.cause.rfind("tube_roll_held", 0) == 0)
      ++out[f.kind];
  }
  return out;
}

}  // namespace

std::string FaultRecordJson(const FaultCount& c, const FaultTables& tables) {
  using J = nlohmann::ordered_json;
  const Totals t = TotalsOf(c);
  J j;
  j["what"] =
      "faults physics shows over the bays of a layout's two types with the world disturbed "
      "(physics/fault_count.h; rover_cell/faults/)";
  j["layout"] = c.layout;
  J types = J::array();
  for (size_t i = 0; i < c.types.size(); ++i) {
    types.push_back({{"layout", c.types[i].first},
                     {"modules_a_bay", c.types[i].second},
                     {"layout_sha256", c.layout_sha256[i]},
                     {"plan_sha256", c.plan_sha256[i]}});
  }
  j["types"] = types;
  j["command"] = c.command;
  j["seed"] = c.seed;
  j["zero"] = c.zero;
  J scale = J::object();
  for (const auto& [id, k] : c.scale) scale[id] = Round(k);
  j["scale"] = scale;
  if (!c.fixed.empty()) {
    J fixed = J::object();
    for (const auto& [id, v] : c.fixed) fixed[id] = Round(v);
    j["fixed"] = fixed;
  }
  {
    J holes = J::object();
    for (const auto& [kind, n] : HoleScatter(c)) holes[kind] = n;
    j["hole_scatter_faults"] = holes;
  }
  j["tables_sha256"] = c.tables_sha256;
  j["rail_hold"] = RailHoldName(c.hold.policy);
  j["tab_mm"] = Round(c.hold.tab_mm);
  j["rail_hold_keep_mm"] = Round(c.hold.keep_mm);
  j["slots"] = c.slots;
  j["joint_capture_mm"] = Round(c.joint_capture_mm);
  j["reuse"] = c.reuse;
  j["bays"] = c.bays;
  j["modules"] = c.modules;
  j["faults_total"] = t.faults;
  j["faults_per_1000"] = Round(1000.0 * t.faults / std::max(1, c.modules));
  j["if_none"] = t.faults == 0 ? J(ZeroFigure(c)) : J(nullptr);
  j["line_stops"] = t.line_stops;
  j["line_stops_share"] = Round(t.faults == 0 ? 0.0 : static_cast<double>(t.line_stops) / t.faults);
  j["recovered"] = t.recovered;
  j["spoilt"] = t.spoilt;
  J kinds = J::array();
  for (const auto& [kind, n] : Ranked(c.by_kind)) {
    const FaultKindRow* row = tables.Kind(kind);
    kinds.push_back({{"kind", kind},
                     {"outcome", row != nullptr ? row->outcome : ""},
                     {"faults", n},
                     {"per_1000", Round(1000.0 * n / std::max(1, c.modules))}});
  }
  j["by_kind"] = kinds;
  J causes = J::array();
  for (const auto& [cause, n] : Ranked(Causes(c)))
    causes.push_back({{"cause", cause}, {"faults", n}});
  j["causes"] = causes;
  J most = J::array();
  for (const MostSensitive& m : MostSensitiveOf(c)) {
    most.push_back({{"kind", m.kind},
                    {"row", m.row},
                    {"at_half", m.half},
                    {"at_1", m.nominal},
                    {"at_twice", m.twice}});
  }
  j["most_sensitive"] = most;
  J sens = J::array();
  for (const Sensitivity& s : c.sensitivity) {
    J half = J::object(), twice = J::object(), zero = J::object();
    for (const auto& [k, n] : s.zero) zero[k] = n;
    for (const auto& [k, n] : s.half) half[k] = n;
    for (const auto& [k, n] : s.twice) twice[k] = n;
    sens.push_back({{"row", s.row},
                    {"physics", s.physics},
                    {"at_zero", zero},
                    {"at_half", half},
                    {"at_twice", twice}});
  }
  j["sensitivity"] = sens;
  j["agreement"] = c.agreement;
  if (c.joints.joints > 0) {
    j["joints"] = {
        {"joints", c.joints.joints},
        {"worst_mm", Round(c.joints.worst_mm)},
        {"worst_at",
         {{"bay", c.joints.bay}, {"layout", c.joints.type}, {"module", c.joints.module}}},
        {"capture_mm", Round(c.joint_capture_mm)},
        {"tube_bow_largest_mm", Round(c.joints.bow_largest_mm)}};
  }
  if (!c.grips.empty()) {
    // Each take's grip, the most friction needed first.
    std::vector<FaultCount::GripRow> g = c.grips;
    std::stable_sort(g.begin(), g.end(),
                     [](const auto& a, const auto& b) { return a.friction > b.friction; });
    J rows = J::array();
    for (const auto& r : g) {
      rows.push_back(J::array(
          {r.bay, r.type, r.module, Round(r.friction), Round(r.peel), Round(r.gust), r.wet}));
    }
    j["grips"] = {{"columns", J::array({"bay", "layout", "module", "friction_needed", "peel",
                                        "gust_10m_mps", "wet"})},
                  {"takes", rows}};
  }
  if (!c.tack.empty()) j["tack"] = TackJson(c);
  for (const auto& [key, k] :
       {std::pair<const char*, const JointClosure*>{"largest_joint_closure", &c.closure},
        {"largest_joint_closure_across", &c.closure_across}}) {
    if (k->bay < 0) continue;
    J terms = J::array();
    for (const auto& [id, v] : ClosureTerms(*k)) terms.push_back({{"term", id}, {"mm", Round(v)}});
    j[key] = {{"bay", k->bay},
              {"type", k->type},
              {"module", k->module},
              {"rail", k->rail},
              {"hole", k->hole},
              {"mm", Round(k->value)},
              {"capture_mm", Round(k->limit)},
              {"fraction", Round(std::abs(k->value) / k->limit)},
              {"terms", terms}};
  }
  J ours = J::array(), left_rows = J::array(), left_kinds = J::array();
  for (const DisturbanceRow& r : tables.rows) {
    if (r.EntersKind() == "left_out") {
      left_rows.push_back(r.id);
    } else if (r.basis == "ours") {
      ours.push_back(r.id);
    }
  }
  for (const FaultKindRow& k : tables.kinds) {
    if (k.status == "left_out") left_kinds.push_back(k.kind);
  }
  j["assumed_spreads"] = {{"rows_ours", ours.size()},
                          {"rows", tables.rows.size() - left_rows.size()},
                          {"ours", ours},
                          {"left_out_rows", left_rows},
                          {"left_out_kinds", left_kinds}};
  J faults = J::array();
  for (const Fault& f : c.faults) {
    J draw = J::object();
    for (const auto& [id, v] : f.terms) draw[id] = Round(v);
    faults.push_back({{"bay", f.bay},
                      {"layout", f.type},
                      {"kind", f.kind},
                      {"outcome", f.outcome},
                      {"step", f.step},
                      {"operation", f.operation},
                      {"arm", f.arm},
                      {"module", f.module},
                      {"rail", f.rail},
                      {"hole", f.hole},
                      {"value", Round(f.value)},
                      {"limit", Round(f.limit)},
                      {"unit", f.unit},
                      {"cause", f.cause},
                      {"draw", draw}});
  }
  j["looks"] = LooksJson(c);
  j["faults"] = faults;
  return j.dump(1) + "\n";
}

// The pallets' stacks (task 487): takes and their pallet faults against the
// take's gust at 10 m and against the modules on the pallet at the take.
std::string PalletText(const FaultCount& c) {
  if (c.pallet.empty()) return "";
  std::string s =
      Fmt("\npallets (task 487): %d pallets emptied in physics, hold %s%s\n", c.pallet_lives,
          c.pallet_hold.c_str(), c.pallet_only ? "; pallets only: no other kind counted" : "");
  const double gusts[] = {0, 2, 4, 6, 8, 10, 12.0001};
  s += "  gust at 10 m (m/s)   takes  pallet faults\n";
  for (int g = 0; g + 1 < 7; ++g) {
    int takes = 0, faults = 0;
    for (const auto& r : c.pallet) {
      if (r.gust >= gusts[g] && r.gust < gusts[g + 1]) {
        ++takes;
        faults += r.faults;
      }
    }
    s += Fmt("  %4.0f to %-4.0f          %5d  %5d\n", gusts[g], std::min(12.0, gusts[g + 1]), takes,
             faults);
  }
  const int lefts[] = {37, 28, 19, 10, 5, 3, 1};
  s += "  modules left         takes  pallet faults\n";
  for (int k = 0; k + 1 < 7; ++k) {
    int takes = 0, faults = 0;
    for (const auto& r : c.pallet) {
      if (r.left < lefts[k] && r.left >= lefts[k + 1]) {
        ++takes;
        faults += r.faults;
      }
    }
    s += Fmt("  %2d to %-2d             %5d  %5d\n", lefts[k] - 1, lefts[k + 1], takes, faults);
  }
  double take_turn = 0.0;
  for (const auto& r : c.pallet) take_turn = std::max(take_turn, r.take_turn_deg);
  s += Fmt("  the next module's turn after a take's retreat, at most %.4f deg\n", take_turn);
  if (!c.sweep.empty()) {
    s += Fmt(
        "\npallet sweep: each hold and gust at 10 m over the count's %d takes (per 1,000 takes; "
        "faults by modules left 36-28 / 27-19 / 18-10 / 9-5 / 4-3 / 2-1)\n",
        c.sweep.front().takes);
    s +=
        "  hold                         gust    fallen  moved  per 1,000   by modules left            next turn deg\n";
    for (const auto& r : c.sweep) {
      s += Fmt("  %-28s %-7s %6d %6d %9.1f   %3d %3d %3d %3d %3d %3d   %8.4f\n", r.hold.c_str(),
               r.gust < 0.0 ? "drawn" : Fmt("%.1f", r.gust).c_str(), r.fallen, r.moved,
               1000.0 * (r.fallen + r.moved) / std::max(1, r.takes), r.by_left[0], r.by_left[1],
               r.by_left[2], r.by_left[3], r.by_left[4], r.by_left[5], r.take_turn_deg);
    }
  }
  return s;
}

std::string FaultText(const FaultCount& c, const FaultTables& tables) {
  const Totals t = TotalsOf(c);
  std::string s;
  s += Fmt("fault count of %s: %d bays (", c.layout.c_str(), c.bays);
  for (size_t i = 0; i < c.types.size(); ++i) {
    s += Fmt("%s%s, %d modules a bay", i ? "; " : "", c.types[i].first.c_str(), c.types[i].second);
  }
  if (c.reuse > 1) s += Fmt("; each bay's physics serving %d bays of draws", c.reuse);
  s += Fmt("), seed %d%s; the rail's slots %s, the joint takes +/-%.2f mm\n", c.seed,
           c.zero ? ", every spread 0" : "", c.slots.c_str(), c.joint_capture_mm);
  s += Fmt(
      "rail station: %s (task 428), tab %.1f mm (play +/-%.3f across, +/-%.3f along), keeps %.2f mm\n",
      RailHoldName(c.hold.policy).c_str(), c.hold.tab_mm, c.hold.PlayAcrossMm(),
      c.hold.PlayAlongMm(), c.hold.keep_mm);
  s += Fmt("modules run %d, faults %d, faults per 1,000 modules %.1f%s\n", c.modules, t.faults,
           1000.0 * t.faults / std::max(1, c.modules),
           t.faults == 0 ? (" (" + ZeroFigure(c) + ")").c_str() : "");
  s += Fmt("line stops %d (share %.3f), recovered %d, bay spoilt %d\n", t.line_stops,
           t.faults ? static_cast<double>(t.line_stops) / t.faults : 0.0, t.recovered, t.spoilt);
  if (!c.agreement.empty()) s += "as planned: " + c.agreement + "\n";
  for (const auto& [way, k] : {std::pair<const char*, const JointClosure*>{"along", &c.closure},
                               {"across", &c.closure_across}}) {
    if (k->bay < 0) continue;
    s +=
        Fmt("the joint %s the tube nearest to closing: %+.4f mm of +/-%.2f (%.3f of the capture), "
            "bay %d %s module %d rail %d hole %d; terms (mm):",
            way, k->value, k->limit, std::abs(k->value) / k->limit, k->bay, k->type.c_str(),
            k->module, k->rail, k->hole);
    for (const auto& [id, v] : ClosureTerms(*k)) s += Fmt(" %s %+.4f;", id.c_str(), v);
    s += "\n";
  }
  for (const std::string& line : c.set_down_along) {
    s += "as planned, set-down along the tube by module (mm): " + line + "\n";
  }
  s += TackText(c);
  s += "\nby kind\n";
  for (const auto& [kind, n] : Ranked(c.by_kind)) {
    const FaultKindRow* row = tables.Kind(kind);
    s += Fmt("  %-18s %5d  %8.1f per 1,000  %s\n", kind.c_str(), n,
             1000.0 * n / std::max(1, c.modules), row != nullptr ? row->outcome.c_str() : "");
  }
  {
    // Task 428: the faults a tube's hole scatter shows, by kind, and how
    // many of them a tube hole row is the largest term of.
    const std::map<std::string, int> holes = HoleScatter(c);
    s +=
        "\ntube hole scatter (task 428): faults of its kinds, and those whose largest term is a hole's\n";
    for (const char* kind : {"pins_across", "joint_closed", "rail_roll", "rail_tab_unseated"}) {
      const auto all = c.by_kind.find(kind);
      const auto by = holes.find(kind);
      s += Fmt("  %-18s %5d  by a hole %5d\n", kind, all == c.by_kind.end() ? 0 : all->second,
               by == holes.end() ? 0 : by->second);
    }
  }
  if (!c.margins.empty()) {
    s += "\nmargins (each check's least room over the count; below 0 a fault)\n";
    for (const auto& [check, m] : c.margins) {
      s += Fmt("  %-26s %10.4f against %8.4f %-20s room %9.4f  %5d checks  %s\n", check.c_str(),
               m.value, m.limit, m.unit.c_str(), m.room, m.checks, m.where.c_str());
    }
  }
  s += "\ncauses (the largest term of each fault)\n";
  for (const auto& [cause, n] : Ranked(Causes(c))) s += Fmt("  %5d  %s\n", n, cause.c_str());
  s += PalletText(c);
  s += LooksText(c);
  if (!c.skip_looks.empty()) s += BlindStackText(tables, c.skip_looks);
  if (!c.sensitivity.empty()) {
    s += "\nmost sensitive to (one row at a time, half and twice its spread)\n";
    for (const MostSensitive& m : MostSensitiveOf(c)) {
      s += Fmt("  %-18s %-22s %4d / %4d / %4d\n", m.kind.c_str(), m.row.c_str(), m.half, m.nominal,
               m.twice);
    }
    s += "\neach row: faults at 0, half and twice its spread (nominal " + std::to_string(t.faults) +
         ")\n";
    for (const Sensitivity& r : c.sensitivity) {
      int zero = 0, half = 0, twice = 0;
      for (const auto& [k, n] : r.zero) zero += n;
      for (const auto& [k, n] : r.half) half += n;
      for (const auto& [k, n] : r.twice) twice += n;
      s += Fmt("  %-22s %-8s %5d %5d %5d\n", r.row.c_str(), r.physics ? "physics" : "outcome", zero,
               half, twice);
    }
  }
  s += "\nfaults\n";
  for (const Fault& f : c.faults) {
    s += Fmt("  bay %2d %-24s %-18s %-10s step %3d %-22s %-14s %9.4f / %.4f %s; cause %s\n", f.bay,
             f.type.c_str(), f.kind.c_str(), f.outcome.c_str(), f.step, f.operation.c_str(),
             f.arm.c_str(), f.value, f.limit, f.unit.c_str(), f.cause.c_str());
  }
  int ours = 0, drawn = 0;
  std::string left;
  for (const DisturbanceRow& r : tables.rows) {
    if (r.EntersKind() == "left_out") {
      left += " " + r.id;
      continue;
    }
    ++drawn;
    if (r.basis == "ours") ++ours;
  }
  for (const FaultKindRow& k : tables.kinds) {
    if (k.status == "left_out") left += " " + k.kind;
  }
  s += Fmt("\nassumed spreads: %d of %d rows are ours; left out:%s\n", ours, drawn, left.c_str());
  return s;
}

}  // namespace cell::layout
