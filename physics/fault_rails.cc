// The rails of the fault count against their tube's holes (task 428): the
// tab in its hole by the station's hold, and each module against its two
// rails across the tube and in roll. See physics/fault_count.h.

#include <cmath>
#include <numbers>
#include <string>

#include "bay/bay_hardware.h"
#include "bay/rivet.h"
#include "physics/fault_count.h"

namespace cell::layout {
namespace {

using fault_internal::Add;
using fault_internal::StepOf;
using fault_internal::Sum;
using Terms = std::vector<std::pair<std::string, double>>;

constexpr double kDeg = std::numbers::pi / 180.0;

std::string Rail(int k) { return "rail" + std::to_string(k); }

// `terms` scaled so that they add up to `of` (what the station's hold made
// of them), each labelled with the rail it is of.
Terms Share(const Terms& terms, double of, const std::string& suffix) {
  Terms out;
  const double total = Sum(terms);
  if (total == 0.0 || of == 0.0) return out;
  for (const auto& [id, v] : terms) out.emplace_back(id + suffix, v * of / total);
  return out;
}

void Append(Terms* into, const Terms& terms, double sign) {
  for (const auto& [id, v] : terms) into->emplace_back(id, sign * v);
}

}  // namespace

RailHole HoleOf(const Draws& draws, int bay, int rail) {
  RailHole h;
  const std::map<std::string, std::string> inst = {{"rail", Rail(rail)}, {"bay", "bay"}};
  h.round = draws.Terms("physics:tube_hole_round", bay, inst, 0);
  h.along = draws.Terms("physics:tube_hole_along", bay, inst, 1);
  h.round_mm = Sum(h.round);
  h.along_mm = Sum(h.along);
  return h;
}

RailOutcome RailFaults(const BayType& type, int bay, const Draws& draws,
                       const std::map<int, RailSetPose>& poses,
                       const std::map<int, std::string>& arms, std::vector<Fault>* out,
                       FaultMargins* margins) {
  const FaultTables& tables = draws.tables();
  const CheckReport& report = type.world->report;
  const RailHoldRule& rule = type.hold;
  const double play_x = rule.PlayAcrossMm(), play_y = rule.PlayAlongMm(),
               play_round = rule.PlayRoundDeg();
  const double play_yaw = RailPlay().yaw_deg;
  const double radius = bay::kTubeRadius * 1e3;
  const double lever = (bay::kRailTopHeight - bay::kTubeRadius) * 1e3;  // Tab to top.
  RailOutcome o;
  for (const auto& [k, pose] : poses) {
    const std::string arm = arms.count(k) ? arms.at(k) : "";
    const std::map<std::string, std::string> inst = {
        {"operation", Rail(k)}, {"arm_bay", arm}, {"rail", Rail(k)}};
    const Terms look_x = draws.Terms("outcome:rail_xy", bay, inst, 0);
    const Terms look_y = draws.Terms("outcome:rail_xy", bay, inst, 1);
    const Terms slot = draws.Terms("outcome:rail_slot", bay, inst, 1);
    const RailHole hole = HoleOf(draws, bay, k);
    const RailHold hold = HoldRail(rule, hole.round_mm, hole.along_mm);
    const std::string of = " (rail " + std::to_string(k) + ")";
    const double tab_x = pose.across_mm + Sum(look_x) - hole.round_mm;
    const double tab_y = pose.along_mm + Sum(look_y) - hole.along_mm;
    const double round_rad = pose.round_deg * kDeg;
    // Against its hole: a rail turned as its hole is has its tab centred.
    const double round_off_hole = pose.round_deg - hole.round_mm / radius / kDeg;
    // The outcome, and what made it: the station's hold (the hole's terms,
    // scaled to what the hold made of them), the rest physics', the looks'.
    o.y_mm[k] = pose.along_mm + Sum(look_y) + Sum(slot);
    o.yaw_rad[k] = pose.yaw_deg * kDeg;
    o.top_mm[k] = pose.across_mm + Sum(look_x) + lever * round_rad;
    o.round_deg[k] = pose.round_deg;
    Terms& yt = o.y_terms[k];
    yt.emplace_back("physics: rail " + std::to_string(k) + " along", pose.along_mm - hold.along_mm);
    Append(&yt, Share(hole.along, hold.along_mm, of), 1.0);
    for (const auto& t : look_y) yt.emplace_back(t.first + of, t.second);
    for (const auto& t : slot) yt.emplace_back(t.first + of, t.second);
    const double held_top = (radius + lever) * hold.round_rad;
    Terms& tt = o.top_terms[k];
    tt.emplace_back("physics: rail " + std::to_string(k) + " across at its top",
                    o.top_mm[k] - Sum(look_x) - held_top);
    Append(&tt, Share(hole.round, held_top, of), 1.0);
    for (const auto& t : look_x) tt.emplace_back(t.first + of, t.second);
    Terms& rt = o.round_terms[k];
    rt.emplace_back("physics: rail " + std::to_string(k) + " round",
                    pose.round_deg - hold.round_rad / kDeg);
    Append(&rt, Share(hole.round, hold.round_rad / kDeg, of), 1.0);

    const std::string where =
        type.name + " bay " + std::to_string(bay) + " rail " + std::to_string(k);
    NoteMargin(margins, "rail tab along", tab_y, play_y, play_y - std::abs(tab_y), "mm", where);
    NoteMargin(margins, "rail tab across", tab_x, play_x, play_x - std::abs(tab_x), "mm", where);
    NoteMargin(margins, "rail round against its hole", round_off_hole, play_round,
               play_round - std::abs(round_off_hole), "deg", where);
    NoteMargin(margins, "rail yaw", pose.yaw_deg, play_yaw, play_yaw - std::abs(pose.yaw_deg),
               "deg", where);
    Fault f;
    f.bay = bay;
    f.type = type.name;
    const BayStep* s = StepOf(report, "rail_set", k);
    f.step = s != nullptr ? s->number : 0;
    f.operation = s != nullptr ? s->what : "";
    f.arm = arm;
    f.rail = k;
    f.kind = "rail_tab_unseated";
    if (std::abs(tab_y) > play_y) {
      f.value = tab_y;
      f.limit = play_y;
      f.unit = "mm along the tube";
      f.terms.emplace_back("physics: rail along", pose.along_mm);
      for (const auto& t : look_y) f.terms.push_back(t);
      Append(&f.terms, hole.along, -1.0);
    } else if (std::abs(tab_x) > play_x) {
      f.value = tab_x;
      f.limit = play_x;
      f.unit = "mm across the tube";
      f.terms.emplace_back("physics: rail across", pose.across_mm);
      for (const auto& t : look_x) f.terms.push_back(t);
      Append(&f.terms, hole.round, -1.0);
    } else if (std::abs(round_off_hole) > play_round || std::abs(pose.yaw_deg) > play_yaw) {
      const bool round = std::abs(round_off_hole) > play_round;
      f.value = round ? round_off_hole : pose.yaw_deg;
      f.limit = round ? play_round : play_yaw;
      f.unit = round ? "deg round the tube against its hole" : "deg of yaw";
      f.terms.emplace_back(round ? "physics: rail round" : "physics: rail yaw",
                           round ? pose.round_deg : pose.yaw_deg);
      if (round) Append(&f.terms, Share(hole.round, hole.round_mm / radius / kDeg, ""), -1.0);
    } else {
      continue;
    }
    Add(tables, f, out);
  }
  return o;
}

void ModuleRailFaults(const BayType& type, int bay, const Draws& draws, const RailOutcome& rails,
                      const std::map<int, SetDown>& set_down,
                      const std::map<int, std::string>& module_arm, const std::set<int>& skip,
                      std::vector<Fault>* out, FaultMargins* margins) {
  const FaultTables& tables = draws.tables();
  const CheckReport& report = type.world->report;
  const double pins = bay::kModuleJointAcrossTube * 1e3;  // 1.95 (task 438).
  const double roll = CaptureOr(tables, "rail_relative_roll", 0.5);
  for (const auto& [m, sd] : set_down) {
    if (skip.count(m) || !rails.top_mm.count(m) || !rails.top_mm.count(m + 1)) continue;
    const std::string arm = module_arm.count(m) ? module_arm.at(m) : "";
    const std::string where =
        type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m);
    const std::map<std::string, std::string> inst = {{"operation", "set" + std::to_string(m)},
                                                     {"arm_bay", arm},
                                                     {"module", "m" + std::to_string(m)}};
    const Terms look_x = draws.Terms("outcome:set_xy", bay, inst, 0);
    const Terms look_yaw = draws.Terms("outcome:set_yaw", bay, inst, 0);
    // Fitted across to its two rails' tops as the set's look sees them: each
    // side's pins are off their rail by the module's own error (its place,
    // and its yaw at the hole row's distance along: task 438's closure across)
    // and half the two tops' difference.
    const double x = sd.across_mm + Sum(look_x);
    const double yaw = (sd.yaw_deg + Sum(look_yaw)) * kDeg;
    for (int side = 0; side < 2; ++side) {
      const int k = m + side, other = m + 1 - side;
      const double yh = bay::HolePlace(side * 2).y() * 1e3;
      const double e = x - yh * yaw + 0.5 * (rails.top_mm.at(other) - rails.top_mm.at(k));
      NoteMargin(margins, "pins across", e, pins, pins - std::abs(e), "mm",
                 where + " side " + std::to_string(side));
      if (std::abs(e) <= pins) continue;
      Fault f;
      f.bay = bay;
      f.type = type.name;
      const BayStep* s = StepOf(report, "rivet", 4 * m + 2 * side);
      f.step = s != nullptr ? s->number : 0;
      f.operation = s != nullptr ? s->what : "";
      f.arm = s != nullptr ? s->arm : arm;
      f.module = m;
      f.rail = k;
      f.hole = 4 * m + 2 * side;
      f.kind = "pins_across";
      f.value = e;
      f.limit = pins;
      f.unit = "mm across the tube, the module's pins to their rail's slots";
      f.terms.emplace_back("physics: module " + std::to_string(m) + " across", sd.across_mm);
      for (const auto& t : look_x) f.terms.push_back(t);
      f.terms.emplace_back("physics and set_yaw: module yaw x hole row", -yh * yaw);
      Append(&f.terms, rails.top_terms.at(other), 0.5);
      Append(&f.terms, rails.top_terms.at(k), -0.5);
      Add(tables, f, out);
    }
    const double d = rails.round_deg.at(m) - rails.round_deg.at(m + 1);
    NoteMargin(margins, "rails' relative roll", d, roll, roll - std::abs(d), "deg", where);
    if (std::abs(d) <= roll) continue;
    Fault f;
    f.bay = bay;
    f.type = type.name;
    const BayStep* s = StepOf(report, "module_set", m);
    f.step = s != nullptr ? s->number : 0;
    f.operation = s != nullptr ? s->what : "";
    f.arm = arm;
    f.module = m;
    f.rail = std::abs(rails.round_deg.at(m)) >= std::abs(rails.round_deg.at(m + 1)) ? m : m + 1;
    f.kind = "rail_roll";
    f.value = d;
    f.limit = roll;
    f.unit = "deg, its two rails' turns round the tube apart";
    Append(&f.terms, rails.round_terms.at(m), 1.0);
    Append(&f.terms, rails.round_terms.at(m + 1), -1.0);
    Add(tables, f, out);
  }
}

}  // namespace cell::layout
