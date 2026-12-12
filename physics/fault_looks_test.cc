// The fault count's looks (task 431, physics/fault_looks.cc) on a made-up
// bay of two modules: a look missed on every try is a named, line-stopping
// fault that stops the modules it serves; one a retry saves is a recovered
// fault with its seconds. No physics.

#include <map>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "physics/fault_count.h"

namespace cell::layout {
namespace {

FaultTables Tables() {
  std::string error;
  const std::optional<FaultTables> t = ReadFaultTables("rover_cell/faults", &error);
  EXPECT_TRUE(t.has_value()) << error;
  return t.value_or(FaultTables{});
}

BayStep Step(int number, const std::string& kind, int index) {
  BayStep s;
  s.number = number;
  s.kind = kind;
  s.index = index;
  s.what = kind + " " + std::to_string(index);
  s.arm = "arm";
  return s;
}

// A bay of two modules on three rails, in two stops.
CheckReport TwoModules() {
  CheckReport r;
  r.steps = {Step(2, "clamp", -1),      Step(3, "rail_set", 0),   Step(4, "strap_bolt", 0),
             Step(5, "rail_set", 1),    Step(6, "strap_bolt", 1), Step(7, "rail_set", 2),
             Step(8, "strap_bolt", 2),  Step(10, "transfer", -1), Step(11, "module_take", 0),
             Step(12, "module_set", 0), Step(13, "rivet", 0),     Step(14, "rivet", 1),
             Step(15, "rivet", 2),      Step(16, "rivet", 3),     Step(17, "module_take", 1),
             Step(18, "module_set", 1), Step(19, "rivet", 4),     Step(20, "rivet", 5),
             Step(21, "rivet", 6),      Step(22, "rivet", 7)};
  // A take's index is its place on the pallet; its words name its module.
  r.steps[8].what = "take module 0";
  r.steps[14].what = "take module 1";
  r.steps[14].index = 0;
  return r;
}

std::map<std::string, double> Rates(double rate, const std::string& only = "") {
  std::map<std::string, double> r;
  for (const LookKind& k : LookKinds()) r[k.kind] = only.empty() || k.kind == only ? rate : 0.0;
  return r;
}

Fault Base(int module, int step, const std::string& kind, const std::string& outcome) {
  Fault f;
  f.module = module;
  f.step = step;
  f.kind = kind;
  f.outcome = outcome;
  return f;
}

TEST(FaultLooks, EveryLookKindIsRowsOfTheTableWithABasis) {
  const FaultTables t = Tables();
  ASSERT_EQ(LookKinds().size(), 6u);  // rail, module, rivet, nut, pallet, rover stop.
  for (const LookKind& k : LookKinds()) {
    const DisturbanceRow* miss = t.Row(k.miss_row);
    ASSERT_NE(miss, nullptr) << k.miss_row;
    EXPECT_EQ(miss->distribution, "bernoulli") << k.miss_row;
    EXPECT_EQ(miss->Target(), "look_miss") << k.miss_row;
    EXPECT_FALSE(miss->basis.empty());
    for (const std::string& id : k.camera_rows) {
      const DisturbanceRow* row = t.Row(id);
      ASSERT_NE(row, nullptr) << id;
      EXPECT_EQ(row->EntersKind(), "outcome") << id;
      EXPECT_GT(row->spread, 0.0) << id;
      EXPECT_EQ(LookOfCause(id + " (x)"), k.kind);
    }
  }
  for (const char* kind : {"look_retried", "look_missed", "coarse_look_off"}) {
    ASSERT_NE(t.Kind(kind), nullptr) << kind;
    EXPECT_EQ(t.Kind(kind)->status, "counted");
  }
  EXPECT_EQ(t.Kind("look_missed")->outcome, "line_stops");
  EXPECT_EQ(t.Kind("look_retried")->outcome, "recovered");
  EXPECT_NE(t.Capture("look_retries"), nullptr);
  EXPECT_NE(t.Capture("look_retry_s"), nullptr);
}

TEST(FaultLooks, ALookMissedPastItsRetriesIsANamedLineStoppingFault) {
  const FaultTables t = Tables();
  const Draws draws(t, 1, {}, false);
  const int retries = static_cast<int>(t.Capture("look_retries")->value);
  // Every try of a rivet look misses; no other look does.
  const std::vector<Fault> base = {Base(0, 12, "module_gate", "recovered"),
                                   Base(0, 15, "rivet_nose_miss", "line_stops"),
                                   Base(1, 21, "rivet_nose_miss", "line_stops")};
  const BayLooks looks = LooksOfBay(t, TwoModules(), "two", 2, 0, draws, base, Rates(1.0, "rivet"));
  ASSERT_EQ(looks.faults.size(), 2u);  // The first rivet of each module; the module then stops.
  for (const Fault& f : looks.faults) {
    EXPECT_EQ(f.kind, "look_missed");
    EXPECT_EQ(f.outcome, "line_stops");
    EXPECT_EQ(f.cause, "look_miss_rivet");
    EXPECT_EQ(f.value, retries + 1);
  }
  EXPECT_EQ(looks.faults[0].module, 0);
  EXPECT_EQ(looks.faults[0].step, 13);
  EXPECT_EQ(looks.faults[1].module, 1);
  EXPECT_EQ(looks.faults[1].step, 19);
  EXPECT_EQ(looks.stopped.at(0), 13);
  EXPECT_EQ(looks.tally.at("rivet").missed, 2);
  EXPECT_EQ(looks.tally.at("rivet").looks, 2);
  EXPECT_EQ(looks.tally.at("pallet").looks, 2);
  EXPECT_DOUBLE_EQ(looks.retry_s, 2 * retries * t.Capture("look_retry_s")->value);
  // The module's later faults are not counted; its earlier ones are.
  const std::vector<Fault> with = WithLooks(base, looks);
  ASSERT_EQ(with.size(), 3u);
  EXPECT_EQ(with[0].kind, "module_gate");
  EXPECT_EQ(with[1].kind, "look_missed");
  EXPECT_EQ(with[2].kind, "look_missed");
}

TEST(FaultLooks, ATakesLookServesTheModuleItsWordsName) {
  const FaultTables t = Tables();
  const Draws draws(t, 1, {}, false);
  // Module 1 slipped at its set (step 18): its take's look (step 17) is made, its rivets' are not.
  const std::vector<Fault> slip = {Base(1, 18, "grip_slip", "line_stops")};
  const BayLooks looks =
      LooksOfBay(t, TwoModules(), "two", 2, 0, draws, slip, Rates(1.0, "pallet"));
  ASSERT_EQ(looks.faults.size(), 2u);
  EXPECT_EQ(looks.faults[0].module, 0);
  EXPECT_EQ(looks.faults[1].module, 1);
  EXPECT_EQ(looks.faults[1].step, 17);
  const BayLooks none = LooksOfBay(t, TwoModules(), "two", 2, 0, draws, slip, Rates(0.0));
  EXPECT_EQ(none.tally.at("rivet").looks, 4);
  EXPECT_EQ(none.tally.at("pallet").looks, 2);
}

TEST(FaultLooks, AMissedRoverStopStopsTheModulesOfItsStage) {
  const FaultTables t = Tables();
  const Draws draws(t, 1, {}, false);
  const BayLooks looks = LooksOfBay(t, TwoModules(), "two", 2, 0, draws, {}, Rates(1.0));
  // The first stop's look misses: its rails serve both modules, which make no later look.
  ASSERT_EQ(looks.faults.size(), 1u);
  EXPECT_EQ(looks.faults[0].kind, "look_missed");
  EXPECT_EQ(looks.faults[0].cause, "look_miss_rover_stop");
  EXPECT_EQ(looks.faults[0].step, 2);
  EXPECT_EQ(looks.stopped.at(0), 2);
  EXPECT_EQ(looks.stopped.at(1), 2);
  EXPECT_EQ(looks.stopped_rails.at(2), 2);
}

TEST(FaultLooks, ARetriedLookIsRecoveredAndEveryFirstTryUnderTheRateIsAFault) {
  const FaultTables t = Tables();
  const Draws draws(t, 3, {}, false);
  const int retries = static_cast<int>(t.Capture("look_retries")->value);
  EXPECT_TRUE(LooksOfBay(t, TwoModules(), "two", 2, 0, draws, {}, Rates(0.0)).faults.empty());
  int retried = 0;
  for (const double rate : {0.05, 0.3, 0.6, 0.8}) {
    for (int bay = 0; bay < 20; ++bay) {
      const BayLooks looks = LooksOfBay(t, TwoModules(), "two", 2, bay, draws, {}, Rates(rate));
      for (const Fault& f : looks.faults) {
        if (f.kind == "look_retried") {
          ++retried;
          EXPECT_EQ(f.outcome, "recovered");
          EXPECT_GE(f.value, 1);
          EXPECT_LE(f.value, retries);
        }
      }
      // Every look made whose first try is under the rate is a look fault.
      int under = 0;
      for (const auto& [k, u] : looks.first_try) under += u < rate;
      EXPECT_EQ(static_cast<int>(looks.faults.size()), under);
    }
  }
  EXPECT_GT(retried, 0);
}

TEST(FaultLooks, TheTablesRatesAreThePlanningValue) {
  const FaultTables t = Tables();
  for (const LookKind& k : LookKinds())
    EXPECT_DOUBLE_EQ(t.Row(k.miss_row)->spread, 0.01) << k.miss_row;
  // --zero: no look misses.
  const Draws zero(t, 1, {}, true);
  EXPECT_TRUE(LooksOfBay(t, TwoModules(), "two", 2, 0, zero, {}, {}).faults.empty());
}

}  // namespace
}  // namespace cell::layout
