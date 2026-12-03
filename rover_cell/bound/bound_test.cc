// bound_test: the lower bound of rover_cell/bound/bound.md on v25's
// parameters (rover_cell/bound/v25.json), on the provisional rover cell's,
// on rover_cell_v1's, and on a small bay and a staged bay computed by hand.
// A plain test without googletest (P4.googletest may not grow): it prints
// each failed check and exits 1.

#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>

#include "rover_cell/bound/bound.h"

namespace {

int failures = 0;

void Check(bool ok, const std::string& what) {
  if (!ok) {
    std::printf("FAILED: %s\n", what.c_str());
    ++failures;
  }
}

void Near(double got, double want, const std::string& what) {
  Check(std::fabs(got - want) < 1e-3,
        what + ": got " + std::to_string(got) + ", want " + std::to_string(want));
}

double TermCycle(const bound::Result& r, const std::string& name) {
  for (const bound::Term& t : r.terms) {
    if (t.name == name) return t.cycle_s;
  }
  Check(false, "no term " + name);
  return 0.0;
}

// A bay of two rails and one module with one hole, worked by one group of
// `stations` stations, all legs and the settle zero.
std::string Small(int stations) {
  auto v = [](double x) { return "{\"value\": " + std::to_string(x) + ", \"basis\": \"test\"}"; };
  auto kind = [&](const char* name, double process_s, bool legs) {
    std::string k = std::string("\"") + name + "\": {\"station\": \"all\", \"process_s\": " +
                    v(process_s);
    if (legs) k += ", \"approach_m\": " + v(0) + ", \"retreat_m\": " + v(0);
    return k + "}";
  };
  return "{\"name\": \"small\", \"bay\": {\"bays\": " + v(2) + ", \"rails\": " + v(2) +
         ", \"modules\": " + v(1) + ", \"pins_per_module\": " + v(1) +
         ", \"rails_held\": " + v(2) + ", \"modules_held\": " + v(1) +
         ", \"pins_per_magazine\": " + v(36) + "}, \"time_model\": {\"settle_s\": " + v(0) +
         ", \"leg_speed\": " + v(0.25) + ", \"leg_accel\": " + v(1) +
         ", \"retreat_speed\": " + v(0.5) + ", \"retreat_accel\": " + v(3) +
         "}, \"exchange\": {\"first_in_s\": " + v(10) + ", \"between_s\": " + v(5) +
         ", \"last_out_s\": " + v(10) + "}, \"stations\": {\"all\": {\"count\": " +
         v(stations) + "}}, \"kinds\": {" + kind("rail_take", 2, true) + ", " +
         kind("rail_set", 3, true) + ", " + kind("strap_bolt", 6, true) + ", " +
         kind("module_take", 2, true) + ", " + kind("module_set", 3, true) + ", " +
         kind("locate", 3, true) + ", " + kind("pin", 2, false) + ", " +
         kind("swage", 3, false) + ", " + kind("pins_take", 4, true) + "}}";
}

void TestLegLaw() {
  // src/layout_replay.cc's law: max(1.5 L / v, sqrt(6 L / a)); the v25 plan's
  // rail_set approach is 1.200 s and its retreat 0.548 s.
  Near(bound::LegS(0.2, 0.25, 1.0), 1.2, "rail_set approach");
  Near(bound::LegS(0.15, 0.5, 3.0), std::sqrt(0.3), "rail_set retreat");
  Near(bound::LegS(0.0, 0.5, 3.0), 0.0, "a leg of zero length");
}

void TestSmallByHand() {
  // One station. Work a bay: rail_take 2 x 2 (one visit, the magazine holds
  // both), rail_set 2 x 3, strap_bolt 2 x 6, module_take 2, module_set 3,
  // locate 3, pin 2, swage 3, pins_take 4 x ceil(2 x 1 / 36) / 2 = 2.
  // Touching work 6 + 12 + 3 + 3 + 2 + 3 = 29; no take inside the window
  // (two rails held, one module); head 0 (rail_set), tail 0 (strap_bolt):
  // window >= 29. Exchanges (10 + 10 + 1 x 5) / 2 = 12.5; cycle >= 41.5.
  // Span: (4 + 29 + 2 + 2) / 1 = 37. Critical path 3 + 3 + 3 + 2 + 3 = 14.
  const bound::Result one = bound::Compute(bound::ParseParams(Small(1)));
  Near(one.work_s.at("pins_take"), 2.0, "small: pins_take");
  Near(one.exchange_s, 12.5, "small: exchange share");
  Near(TermCycle(one, "critical_path"), 12.5 + 14.0, "small: critical path");
  Near(TermCycle(one, "span:all"), 37.0, "small: span");
  Near(TermCycle(one, "group:all"), 41.5, "small: group");
  Near(one.bound_s, 41.5, "small: bound");
  Check(one.binding == "group:all", "small: binding is group:all, got " + one.binding);
  // Steady interval: the larger of between + window (34) and the span (37).
  Near(one.interval_s, 37.0, "small: steady interval");

  // Two stations: group 29 / 2 = 14.5; rail_set's tail is the longer of
  // strap_bolt 6 and module_set > locate > pin > swage 11, so kind:rail_set
  // is 0 + 6 / 2 + 11 = 14; kind:locate 6 + 3 / 2 + 5 = 12.5. Window 14.5,
  // cycle >= 12.5 + 14.5 = 27; span 37 / 2 = 18.5.
  const bound::Result two = bound::Compute(bound::ParseParams(Small(2)));
  Near(TermCycle(two, "kind:rail_set"), 12.5 + 14.0, "small 2: kind rail_set");
  Near(TermCycle(two, "kind:locate"), 12.5 + 12.5, "small 2: kind locate");
  Near(TermCycle(two, "span:all"), 18.5, "small 2: span");
  Near(two.bound_s, 27.0, "small 2: bound");
  Check(two.binding == "group:all", "small 2: binding is group:all, got " + two.binding);
}

// A staged bay by hand: four rails, three modules with one hole each, built
// in two stages (rails 0-2 and modules 0-1, then rail 3 and module 2), a
// transfer of 4 s between them. Three groups of one station: "placer" takes
// and sets rails and modules, "pinner" locates, pins and swages, "bolter"
// bolts straps. Legs and settle zero; the placer's moves are timed at 1 m/s
// with no acceleration limit, so a move of D metres takes D seconds: 0.5 m
// between two visits to the bay, 2 m between a take and the bay.
std::string Staged(bool module_before_rail) {
  auto v = [](double x) { return "{\"value\": " + std::to_string(x) + ", \"basis\": \"test\"}"; };
  auto list = [](const char* xs) {
    return std::string("{\"value\": [") + xs + "], \"basis\": \"test\"}";
  };
  auto kind = [&](const char* name, const char* group, double process_s, bool legs) {
    std::string k = std::string("\"") + name + "\": {\"station\": \"" + group +
                    "\", \"process_s\": " + v(process_s);
    if (legs) k += ", \"approach_m\": " + v(0) + ", \"retreat_m\": " + v(0);
    return k + "}";
  };
  const std::string reach = "\"reach\": {\"placer\": " + v(1) + ", \"pinner\": " + v(1) +
                            ", \"bolter\": " + v(1) + "}";
  return "{\"name\": \"staged\", \"bay\": {\"bays\": " + v(2) + ", \"rails\": " + v(4) +
         ", \"modules\": " + v(3) + ", \"pins_per_module\": " + v(1) +
         ", \"rails_held\": " + v(1) + ", \"modules_held\": " + v(1) +
         ", \"pins_per_magazine\": " + v(36) + "}, \"time_model\": {\"settle_s\": " + v(0) +
         ", \"leg_speed\": " + v(0.25) + ", \"leg_accel\": " + v(1) +
         ", \"retreat_speed\": " + v(0.25) + ", \"retreat_accel\": " + v(1) +
         "}, \"exchange\": {\"first_in_s\": " + v(10) + ", \"between_s\": " + v(5) +
         ", \"last_out_s\": " + v(10) + "}, \"stations\": {\"placer\": {\"count\": " + v(1) +
         ", \"motion\": {\"tool_speed_m_s\": " + v(1) + ", \"to_full_speed_s\": " + v(0) +
         ", \"track_speed_m_s\": " + v(0) + ", \"bay_bay_m\": " + v(0.5) +
         ", \"stock_bay_m\": " + v(2) + "}}, \"pinner\": {\"count\": " + v(1) +
         "}, \"bolter\": {\"count\": " + v(1) + "}}, \"staging\": {\"transfer_s\": " + v(4) +
         ", \"stages\": [{\"name\": \"A\", \"rails\": " + list("0, 1, 2") +
         ", \"modules\": " + list(module_before_rail ? "0, 1, 2" : "0, 1") + ", " + reach +
         "}, {\"name\": \"B\", \"rails\": " + list("3") + ", \"modules\": " +
         list(module_before_rail ? "" : "2") + ", " + reach + "}]}, \"kinds\": {" +
         kind("rail_take", "placer", 2, true) + ", " + kind("rail_set", "placer", 3, true) +
         ", " + kind("strap_bolt", "bolter", 6, true) + ", " +
         kind("module_take", "placer", 2, true) + ", " + kind("module_set", "placer", 3, true) +
         ", " + kind("locate", "pinner", 3, true) + ", " + kind("pin", "pinner", 2, false) +
         ", " + kind("swage", "pinner", 3, false) + ", " + kind("pins_take", "pinner", 4, true) +
         "}}";
}

void TestStagedByHand() {
  const bound::Result r = bound::Compute(bound::ParseParams(Staged(false)));
  // Exchange share (10 + 10 + 1 x 5) / 2 = 12.5.
  Near(r.exchange_s, 12.5, "staged: exchange share");
  Check(r.stages.size() == 2, "staged: two stages");
  if (r.stages.size() != 2) return;
  // Stage A (the clamp opens it: the placer may hold a rail and a module).
  // Placer: sets 3 x 3 + 2 x 3 = 15; takes inside 2 rails + 1 module = 6;
  // three take visits of two kinds are at least two runs, so at least
  // 2 x 2 - 2 = 2 moves between a take and the bay (2 s each) and
  // 5 - 2 - 1 = 2 between two visits to the bay (0.5 s each): 26. Head 0
  // (it takes inside the window); tail: after its last module set, that
  // module's hole, locate 3 + pin 2 + swage 3 = 8. Window 0 + 26 + 8 = 34.
  // Pinner: head 11.5 (rails 0, 1 and module 0, the take of rail 1, one
  // move between visits to the bay), work 2 x 8 = 16: 27.5. Bolter 3 + 18.
  Near(r.stages[0].window_s, 34.0, "staged: stage A");
  Check(r.stages[0].binding.name == "group:placer",
        "staged: stage A binds group:placer, got " + r.stages[0].binding.name);
  Near(r.stages[0].binding.moves_s, 5.0, "staged: stage A's moves");
  Near(r.stages[0].binding.tail_s, 8.0, "staged: stage A's tail");
  // Stage B (a transfer opens it: nothing held). Placer: rail 3 and
  // module 2, each taken inside: 3 + 3 + 2 + 2 = 10, one run, no move
  // counted; tail 8: 18. Pinner: head 10 + 8: 18. Bolter 3 + 6.
  Near(r.stages[1].window_s, 18.0, "staged: stage B");
  // Stages: 34 + 18 + 4 = 56; cycle >= 12.5 + 56 = 68.5. The whole bay's
  // placer term: sets 21, takes 3 rails + 2 modules 10, five take visits
  // are three runs: 4 moves of 2 s and 7 - 3 - 1 = 3 of 0.5 s, tail 8:
  // 48.5, cycle 61.
  Near(TermCycle(r, "stages"), 68.5, "staged: stage term");
  Near(TermCycle(r, "group:placer"), 12.5 + 48.5, "staged: whole-bay placer");
  Near(r.bound_s, 68.5, "staged: bound");
  Check(r.binding == "stages", "staged: binding is stages, got " + r.binding);

  // A stage that sets a module before one of its rails is refused.
  bool threw = false;
  try {
    bound::ParseParams(Staged(true));
  } catch (const std::runtime_error&) {
    threw = true;
  }
  Check(threw, "staged: a module before its rail is refused");
}

void TestMoveLaw() {
  // Tool 2 m/s reached in 0.5 s: 0.25 m in 0.5 s (T^2), 2 m in 1.5 s
  // (2 (T - 0.5)); with a track of 1 m/s at 1 m/s^2, 3 m in the root of
  // 2 T - 1 + T^2 / 4 = 3, T = -4 + sqrt(32).
  bound::Motion m;
  m.set = true;
  m.tool_speed = 2.0;
  m.to_full_speed_s = 0.5;
  Near(bound::MoveS(0.25, m), 0.5, "move law: short");
  Near(bound::MoveS(2.0, m), 1.5, "move law: long");
  m.track_speed = 1.0;
  m.track_accel = 1.0;
  Near(bound::MoveS(3.0, m), -4.0 + std::sqrt(32.0), "move law: with a track");
  Near(bound::MoveS(0.0, m), 0.0, "move law: no distance");
}

void TestV1() {
  // Run 116: v1 with its stages and moves, at most its planned 651.09 s.
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v1.json"));
  Check(r.bound_s <= 651.09, "v1: the bound exceeds 651.09 s");
  Check(r.binding == "stages", "v1: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v1: three stages");
}

void TestV2() {
  // Run 115: the portal's v2 with its stages and moves, at most its planned 647.58 s.
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2.json"));
  Check(r.bound_s <= 647.58, "v2: the bound exceeds 647.58 s");
  Check(r.binding == "stages", "v2: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v2: three stages");
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path);
  std::stringstream text;
  text << in.rdbuf();
  return text.str();
}

void TestPinLevers() {
  // Run 131: the two pin-arm levers on v2_ma2. Pin arms that follow the
  // tube work module 2's holes in stage 2 and module 5's in stage 3
  // (stages' "holes"): only the pin arms' heads of stages 2 and 3 go.
  const bound::Result f =
      bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2_ma2_follow.json"));
  Near(f.bound_s, 237.029, "v2_ma2_follow: the bound");
  Check(f.binding == "stages", "v2_ma2_follow: binding is stages, got " + f.binding);
  Check(f.stages.size() == 3 && f.stages[1].binding.head_s == 0.0,
        "v2_ma2_follow: stage 2 has no head");
  // A third pin arm: each stage's holes over three.
  const bound::Result t =
      bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2_ma2_pin3.json"));
  Near(t.bound_s, 211.849, "v2_ma2_pin3: the bound (stage 3 by two)");
  Check(t.binding == "stages", "v2_ma2_pin3: binding is stages, got " + t.binding);
  // A hole before its module's stage is refused.
  bool refused = false;
  try {
    std::string text = ReadFile("rover_cell/bound/rover_cell_v2_ma2_follow.json");
    const std::string at = "\"holes\": {\n          \"value\": [\n            0,";
    const size_t k = text.find(at);
    Check(k != std::string::npos, "v2_ma2_follow: stage 1's holes in the file");
    text.replace(k, at.size(), at + "\n            3,");
    bound::ParseParams(text);
  } catch (const std::runtime_error&) {
    refused = true;
  }
  Check(refused, "a hole before its module's stage is refused");
}

void TestV2Ma2() {
  // Run 125: v2 with a second module arm (rails by one KR 210, modules by
  // the other): below v2's 291.243 s, the pin arms binding every stage.
  const bound::Result r =
      bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2_ma2.json"));
  Near(r.bound_s, 252.029, "v2_ma2: the bound");
  Check(r.binding == "stages", "v2_ma2: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v2_ma2: three stages");
}

void TestV3() {
  // Run 118: v2 with its legs at 0.5 m/s and 3.0 m/s^2, at most its planned 556.67 s; the
  // quicker legs lower the floor below v2's, and the pin arms now bind each stage.
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v3.json"));
  Check(r.bound_s <= 556.67, "v3: the bound exceeds 556.67 s");
  const bound::Result v2 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2.json"));
  Check(r.bound_s < v2.bound_s, "v3: the bound is not below v2's");
  Check(r.binding == "stages", "v3: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v3: three stages");
}

void TestV25() {
  const bound::Params p = bound::ReadParams("rover_cell/bound/v25.json");
  const bound::Result r = bound::Compute(p);
  // R3: the bound may not exceed v25's committed cycle_s, 375.27 s.
  Check(r.bound_s <= 375.27, "v25: the bound exceeds 375.27 s");
  Near(r.bound_s, 207.052, "v25: bound_s");
  Check(r.binding == "group:pin_arms", "v25: binding is group:pin_arms, got " + r.binding);
  Near(r.exchange_s, (45.0 + 45.0 + 2.0 * (50.0 + 40.0 * 0.12 / 3.02)) / 3.0,
       "v25: exchange share");
  // One bay of the module arm: 10 rail sets of 3 + 1.2 + 0.548 + 0.3.
  Near(r.work_s.at("rail_set"), 10.0 * (3.0 + 1.2 + std::sqrt(0.3) + 0.3), "v25: rail_set");
}

void TestRover() {
  const bound::Params p = bound::ReadParams("rover_cell/bound/rover_provisional.json");
  bound::Params q = p;
  double last = 1e300;
  for (int n = 1; n <= 4; ++n) {
    q.stations["fastening"] = n;
    const double b = bound::Compute(q).bound_s;
    Check(b <= last, "rover: more fastening stations never raise the bound");
    last = b;
  }
  Near(bound::Compute(p).bound_s, 229.326, "rover: bound_s at three fastening stations");
}

void TestRefusals() {
  std::string s = Small(1);
  const std::string basis = ", \"basis\": \"test\"";
  s.erase(s.find(basis), basis.size());  // bay.bays without its basis.
  bool threw = false;
  try {
    bound::ParseParams(s);
  } catch (const std::runtime_error&) {
    threw = true;
  }
  Check(threw, "a value without its basis is refused");
}

}  // namespace

int main() {
  TestLegLaw();
  TestSmallByHand();
  TestStagedByHand();
  TestMoveLaw();
  TestV25();
  TestRover();
  TestV1();
  TestV2();
  TestV2Ma2();
  TestV3();
  TestPinLevers();
  TestRefusals();
  if (failures == 0) std::printf("bound_test: ok\n");
  return failures == 0 ? 0 : 1;
}
