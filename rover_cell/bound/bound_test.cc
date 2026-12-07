// bound_test: the lower bound of rover_cell/bound/bound.md on v25's
// parameters (rover_cell/bound/v25.json), on the provisional rover cell's,
// on rover_cell_v1's, and on a small bay, a staged bay and a bay whose
// module's chain of holes binds, computed by hand.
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
  // layout/layout_replay.cc's law: max(1.5 L / v, sqrt(6 L / a)); the v25 plan's
  // rail_set approach is 1.200 s and its retreat 0.548 s.
  Near(bound::LegS(0.2, 0.25, 1.0), 1.2, "rail_set approach");
  Near(bound::LegS(0.15, 0.5, 3.0), std::sqrt(0.3), "rail_set retreat");
  Near(bound::LegS(0.0, 0.5, 3.0), 0.0, "a leg of zero length");
}

void TestLegTopp() {
  // Task 273: a leg timed by TOPP within the law's caps (leg_time_optimal, task 268) is floored
  // bang-bang. Speed cap reached: sqrt(0.2 x 3) = 0.775 > 0.5, 0.2 / 0.5 + 0.5 / 3; the law
  // gives sqrt(0.4) = 0.632. Not reached: sqrt(0.05 x 3) = 0.387 <= 0.5, 2 sqrt(0.05 / 3);
  // the law sqrt(0.1) = 0.316.
  Near(bound::LegToppS(0.2, 0.5, 3.0), 0.4 + 0.5 / 3.0, "TOPP leg, speed cap reached");
  Near(bound::LegToppS(0.05, 0.5, 3.0), 2.0 * std::sqrt(0.05 / 3.0), "TOPP leg, cap not reached");
  Near(bound::LegToppS(0.0, 0.5, 3.0), 0.0, "TOPP leg of zero length");
  for (int i = 1; i <= 400; ++i) {
    const double l = 0.005 * i;
    Check(bound::LegToppS(l, 0.5, 3.0) < bound::LegS(l, 0.5, 3.0), "TOPP leg below the law");
  }
  // In a bound: the small bay's rail_set with a 0.2 m approach (caps 0.25 m/s, 1 m/s^2: the
  // speed cap reached, 0.8 + 0.25 = 1.05 s, the law 1.2) and a 0.05 m retreat (caps 0.5, 3:
  // not reached, 0.258 s, the law 0.316), two rails a bay, the settle 0.
  std::string text = Small(1);
  text.insert(text.find("}}, \"kinds\""),
              ", \"leg_time_optimal\": {\"value\": 0.86, \"basis\": \"test\"}");
  bound::Params on = bound::ParseParams(text);
  Check(on.leg_time_optimal.at("all"), "leg_time_optimal read from stations.all");
  bound::Params off = bound::ParseParams(Small(1));
  Check(off.leg_time_optimal.empty(), "no leg_time_optimal without the field");
  for (bound::Params* p : {&on, &off}) {
    p->kinds["rail_set"].approach_m = 0.2;
    p->kinds["rail_set"].retreat_m = 0.05;
  }
  Near(bound::Compute(on).work_s.at("rail_set"), 2.0 * (3.0 + 1.05 + 2.0 * std::sqrt(0.05 / 3.0)),
       "rail_set, legs timed by TOPP");
  Near(bound::Compute(off).work_s.at("rail_set"), 2.0 * (3.0 + 1.2 + std::sqrt(0.1)),
       "rail_set, legs by the law");
  // v44 (rover_cell_v15_legs, leg_time_optimal on every arm) and its twin: 171.657 and 162.277
  // by the law, 168.067 and 159.163 floored bang-bang; v43 (rover_cell_v15) unchanged.
  const auto b = [](const char* n) {
    return bound::Compute(bound::ReadParams(std::string("rover_cell/bound/") + n + ".json")).bound_s;
  };
  Near(b("rover_cell_v15_legs"), 168.067, "v44: the bound");
  Near(b("rover_cell_v15_legs_m8"), 159.163, "v44_m8: the bound");
  Near(b("rover_cell_v15"), 171.657, "v43: the bound");
  Near(b("rover_cell_v15_m8"), 162.277, "v43_m8: the bound");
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

// A bay of two rails and one module with four holes (run 138): "placer"
// (one station) takes and sets the rails and the module, "bolter" (one)
// bolts the straps and takes the pins, "pinner" (`pinners` stations)
// locates, pins and swages. Legs and settle zero; the placer holds both
// rails and the module when the window opens, so no take is inside it.
std::string Chain(int pinners) {
  auto v = [](double x) { return "{\"value\": " + std::to_string(x) + ", \"basis\": \"test\"}"; };
  auto kind = [&](const char* name, const char* group, double process_s, bool legs) {
    std::string k = std::string("\"") + name + "\": {\"station\": \"" + group +
                    "\", \"process_s\": " + v(process_s);
    if (legs) k += ", \"approach_m\": " + v(0) + ", \"retreat_m\": " + v(0);
    return k + "}";
  };
  return "{\"name\": \"chain\", \"bay\": {\"bays\": " + v(2) + ", \"rails\": " + v(2) +
         ", \"modules\": " + v(1) + ", \"pins_per_module\": " + v(4) +
         ", \"rails_held\": " + v(2) + ", \"modules_held\": " + v(1) +
         ", \"pins_per_magazine\": " + v(36) + "}, \"time_model\": {\"settle_s\": " + v(0) +
         ", \"leg_speed\": " + v(0.25) + ", \"leg_accel\": " + v(1) +
         ", \"retreat_speed\": " + v(0.5) + ", \"retreat_accel\": " + v(3) +
         "}, \"exchange\": {\"first_in_s\": " + v(10) + ", \"between_s\": " + v(5) +
         ", \"last_out_s\": " + v(10) + "}, \"stations\": {\"placer\": {\"count\": " + v(1) +
         "}, \"bolter\": {\"count\": " + v(1) + "}, \"pinner\": {\"count\": " + v(pinners) +
         "}}, \"kinds\": {" + kind("rail_take", "placer", 2, true) + ", " +
         kind("rail_set", "placer", 3, true) + ", " + kind("strap_bolt", "bolter", 1, true) +
         ", " + kind("module_take", "placer", 2, true) + ", " +
         kind("module_set", "placer", 3, true) + ", " + kind("locate", "pinner", 3, true) +
         ", " + kind("pin", "pinner", 2, false) + ", " + kind("swage", "pinner", 3, false) +
         ", " + kind("pins_take", "bolter", 4, true) + "}}";
}

void TestChainByHand() {
  // The module's holes are one chain: (locate 3 > pin 2) x 4, then the four
  // swages of 3, each after the fourth pin: 23 s after the module's set,
  // whoever works it. Four pinners share the chain's 32 s of work, 8 s
  // each, so the work over the stations binds nothing: the chain does.
  //   critical path: rail_set 3 + module_set 3 + 20 + swage 3 = 29.
  //   group:placer: head 0 + work (2 rail_sets 6 + module_set 3) 9 + tail
  //     23 (the chain after its module_set, longer than the pinners'
  //     32 / 4 = 8) = 32. The plan the bound allows: rails 0-6, module
  //     6-9, the chain 9-32.
  //   kind:swage: head 26 (the path to it) + 12 / 4 + 0 = 29.
  //   group:pinner: head 9 (the placer's 9 before any locate) + 8 + 0 = 17.
  // Exchanges (10 + 10 + 5) / 2 = 12.5; bound 12.5 + 32 = 44.5. Without the
  // chain (each swage after its own pin, each locate after the set only)
  // the placer's tail is 8 and the bound 12.5 + 17 = 29.5.
  for (int pinners : {4, 8}) {
    const std::string at = "chain " + std::to_string(pinners) + ": ";
    const bound::Result r = bound::Compute(bound::ParseParams(Chain(pinners)));
    Near(TermCycle(r, "critical_path"), 12.5 + 29.0, at + "critical path");
    Near(TermCycle(r, "group:placer"), 12.5 + 32.0, at + "group:placer");
    Near(TermCycle(r, "kind:swage"), 12.5 + 26.0 + 12.0 / pinners, at + "kind:swage");
    Near(TermCycle(r, "group:pinner"), 12.5 + 9.0 + 32.0 / pinners, at + "group:pinner");
    Near(r.bound_s, 44.5, at + "bound");
    Check(r.binding == "group:placer", at + "binding is group:placer, got " + r.binding);
    for (const bound::Term& t : r.terms) {
      if (t.name == "group:placer") {
        Near(t.tail_s, 23.0, at + "the placer's tail is the chain");
        Check(t.tail_by == "path", at + "the placer's tail by path, got " + t.tail_by);
      }
    }
  }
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
  Near(r.bound_s, 306.275, "v1: the bound with the module's chain (run 138)");
  Check(r.binding == "stages", "v1: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v1: three stages");
}

void TestV2() {
  // Run 115: the portal's v2 with its stages and moves, at most its planned 647.58 s.
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2.json"));
  Check(r.bound_s <= 647.58, "v2: the bound exceeds 647.58 s");
  Near(r.bound_s, 306.108, "v2: the bound with the module's chain (run 138)");
  Check(r.binding == "stages", "v2: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v2: three stages");
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path);
  std::stringstream text;
  text << in.rdbuf();
  return text.str();
}

void TestPinChainV1() {
  // Task 277: bay.pin_chain "h0_h2_then_h3_h1" (layout/pin_chain.h). On v44's
  // file the module's chain loses one locate and pin (3 + 2 s) from the path
  // tail of stages 2 and 3 at both types; absent, the file's bound is v44's.
  for (const std::string t : {"", "_m8"}) {
    const std::string text = ReadFile("rover_cell/bound/rover_cell_v15_legs" + t + ".json");
    const bound::Params serial = bound::ParseParams(text);
    Check(serial.pin_chain == "serial", "v44" + t + ": the chain is serial without the field");
    std::string v1 = text;
    const std::string at = "\"bay\": {";
    v1.replace(v1.find(at), at.size(),
               at + "\"pin_chain\": {\"value\": \"h0_h2_then_h3_h1\", \"basis\": \"test\"}, ");
    const bound::Params p = bound::ParseParams(v1);
    Check(p.pin_chain == "h0_h2_then_h3_h1", "v44" + t + ": V1 read");
    Near(bound::Compute(serial).bound_s - bound::Compute(p).bound_s, 10.0, "v44" + t + ": V1's gain");
    std::string bad = text;
    bad.replace(bad.find(at), at.size(), at + "\"pin_chain\": {\"value\": \"h3_first\", \"basis\": \"t\"}, ");
    bool threw = false;
    try {
      bound::ParseParams(bad);
    } catch (const std::runtime_error&) {
      threw = true;
    }
    Check(threw, "v44" + t + ": an unknown pin_chain is refused");
  }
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
  // Run 138: with the module's chain the rail arm binds stages 1 and 2
  // (its tail is the chain after its last rail's module), 211.849 before.
  Near(t.bound_s, 232.211, "v2_ma2_pin3: the bound (stage 3 by two)");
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
  // Run 138: the module's chain makes the module arm's tail 22.452 s (the
  // chain after its last module set): it binds each stage, 255.439 before.
  Near(r.bound_s, 267.242, "v3: the bound with the module's chain");
  const bound::Result v2 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v2.json"));
  Check(r.bound_s < v2.bound_s, "v3: the bound is not below v2's");
  Check(r.binding == "stages", "v3: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v3: three stages");
}

void TestV4() {
  // Run 130: v2_ma2's file with v3's legs and v4's plan: at most its planned 536.72 s, below
  // v3's, the pin arms' own work binding every stage (run 138's chain binds none).
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v4.json"));
  Near(r.bound_s, 234.873, "v4: the bound");
  Check(r.bound_s <= 536.72, "v4: the bound exceeds 536.72 s");
  const bound::Result v3 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v3.json"));
  Check(r.bound_s < v3.bound_s, "v4: the bound is not below v3's");
  Check(r.binding == "stages", "v4: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v4: three stages");
}

void TestV5() {
  // Run 154: v4's file with v5's layout and plan. v5 keeps v4's arms, stations and stages and
  // only slows the module arms, whose terms take the datasheet's speeds: the bound is v4's, at
  // most v5's planned 553.98 s.
  const bound::Result r = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v5.json"));
  Near(r.bound_s, 234.873, "v5: the bound");
  Check(r.bound_s <= 553.98, "v5: the bound exceeds 553.98 s");
  Check(r.binding == "stages", "v5: binding is stages, got " + r.binding);
  Check(r.stages.size() == 3, "v5: three stages");
}

void TestV6() {
  // Run 173: the rover beneath the modules (rover_cell_r1h under C16). Its stations and stages
  // give v5's terms (the same arms, process times and stages; the bound reads no geometry but
  // reach and moves); one rover's exchange is the plan's, as v5's: the floor is v5's. With a
  // second rover following in (run 163's case (b)) the exchange share falls 29.073 -> 9.556 s.
  const bound::Result one = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v6.json"));
  Near(one.bound_s, 234.873, "v6: the bound");
  Check(one.bound_s <= 569.64, "v6: the bound exceeds 569.64 s");
  Check(one.binding == "stages", "v6: binding is stages, got " + one.binding);
  const bound::Result two =
      bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v6_two.json"));
  Near(two.bound_s, 215.355, "v6_two: the bound");
  Check(two.bound_s <= 551.42, "v6_two: the bound exceeds 551.42 s");
  Near(one.bound_s - two.bound_s, 29.073 - 9.556, "v6: the second rover's share of the floor");
}

void TestV4ModuleCounts() {
  // Run 141: v4 with a bay of 8 and of 10 modules (rover_cell/layouts/rover_cell_v4_m8.json, _m10.json):
  // the third stage has one module fewer or more, and so does the pin arms' window there.
  const bound::Result v4 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v4.json"));
  const bound::Result m8 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v4_m8.json"));
  const bound::Result m10 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v4_m10.json"));
  Near(m8.bound_s, 216.217, "v4_m8: the bound");
  Near(m10.bound_s, 253.528, "v4_m10: the bound");
  Check(m8.bound_s < v4.bound_s && v4.bound_s < m10.bound_s, "v4: the bound grows with the modules");
  Check(m8.binding == "stages" && m10.binding == "stages", "v4_m8, v4_m10: binding is stages");
  Check(m8.stages.size() == 3 && m10.stages.size() == 3, "v4_m8, v4_m10: three stages");
}

void TestV8ModuleCounts() {
  // Task 196: the chosen cell (rover_cell_v8) and its 8-module variant (rover_cell_v8_m8, made by
  // rover_cell/bay_count/make_m8.py): the third stage loses a module, its pin arms' window shrinks.
  const bound::Result v8 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v8.json"));
  const bound::Result m8 = bound::Compute(bound::ReadParams("rover_cell/bound/rover_cell_v8_m8.json"));
  Near(v8.bound_s, 215.355, "v8: the bound");
  Near(m8.bound_s, 196.700, "v8_m8: the bound");
  Check(v8.binding == "stages" && m8.binding == "stages", "v8, v8_m8: binding is stages");
  Check(m8.stages.size() == 3, "v8_m8: three stages");
}

void TestV25() {
  const bound::Params p = bound::ReadParams("rover_cell/bound/v25.json");
  const bound::Result r = bound::Compute(p);
  // R3: the bound may not exceed v25's committed cycle_s, 375.27 s.
  Check(r.bound_s <= 375.27, "v25: the bound exceeds 375.27 s");
  // Run 138: with the module's chain the module arm's tail binds (207.052
  // and group:pin_arms before).
  Near(r.bound_s, 216.080, "v25: bound_s");
  Check(r.binding == "group:module_arm", "v25: binding is group:module_arm, got " + r.binding);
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
  // Run 138: 229.326 before the module's chain.
  Near(bound::Compute(p).bound_s, 238.353, "rover: bound_s at three fastening stations");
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
  TestLegTopp();
  TestSmallByHand();
  TestStagedByHand();
  TestChainByHand();
  TestMoveLaw();
  TestV25();
  TestRover();
  TestV1();
  TestV2();
  TestV2Ma2();
  TestV3();
  TestPinLevers();
  TestPinChainV1();
  TestV4();
  TestV5();
  TestV6();
  TestV4ModuleCounts();
  TestV8ModuleCounts();
  TestRefusals();
  if (failures == 0) std::printf("bound_test: ok\n");
  return failures == 0 ? 0 : 1;
}
