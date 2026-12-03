// bound_test: the lower bound of rover_cell/bound/bound.md on v25's
// parameters (rover_cell/bound/v25.json), on the provisional rover cell's,
// and on a small bay computed by hand. A plain test without googletest
// (P4.googletest may not grow): it prints each failed check and exits 1.

#include <cmath>
#include <cstdio>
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
  TestV25();
  TestRover();
  TestRefusals();
  if (failures == 0) std::printf("bound_test: ok\n");
  return failures == 0 ? 0 : 1;
}
