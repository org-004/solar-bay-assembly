// Task 499's options of the fault count, without physics: --skip-look (the
// rivet and nut looks not made, the tip's and socket's stack without them,
// physics/fault_blind.h) and --look-retry-repeat (a try after a miss missing
// again), and that neither changes the count when not given.

#include "physics/fault_blind.h"

#include <map>
#include <set>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "physics/fault_count.h"

namespace cell::layout {
namespace {

FaultTables Tables(bool blind) {
  std::string error;
  std::optional<FaultTables> t = ReadFaultTables("rover_cell/faults", &error);
  EXPECT_TRUE(t.has_value()) << error;
  if (t && blind) {
    EXPECT_TRUE(AddBlindRows("rover_cell/faults", &*t, &error)) << error;
  }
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

// A bay of one module on two rails, in two stops.
CheckReport OneModule() {
  CheckReport r;
  r.steps = {Step(2, "clamp", -1),       Step(3, "rail_set", 0),    Step(4, "strap_bolt", 0),
             Step(5, "rail_set", 1),     Step(6, "strap_bolt", 1),  Step(10, "transfer", -1),
             Step(11, "module_take", 0), Step(12, "module_set", 0), Step(13, "rivet", 0),
             Step(14, "rivet", 1),       Step(15, "rivet", 2),      Step(16, "rivet", 3)};
  r.steps[6].what = "take module 0";
  return r;
}

std::map<std::string, double> Rates(double rate) {
  std::map<std::string, double> r;
  for (const LookKind& k : LookKinds()) r[k.kind] = rate;
  return r;
}

bool Has(const BlindTerms& t, const std::string& prefix) {
  for (const auto& [id, v] : t) {
    if (id.rfind(prefix, 0) == 0) return true;
  }
  return false;
}

double Of(const BlindTerms& t, const std::string& prefix) {
  for (const auto& [id, v] : t) {
    if (id.rfind(prefix, 0) == 0) return v;
  }
  return 0.0;
}

TEST(FaultBlind, TheStacksRowsAreOutsideTheDefaultTablesEachWithItsBasis) {
  const FaultTables plain = Tables(false);
  const FaultTables blind = Tables(true);
  int added = 0;
  for (const DisturbanceRow& r : blind.rows) {
    if (plain.Row(r.id) != nullptr) continue;
    ++added;
    EXPECT_TRUE(r.basis == "published" || r.basis == "derived" || r.basis == "ours") << r.id;
    EXPECT_FALSE(r.source.empty()) << r.id;
    EXPECT_EQ(r.EntersKind(), "outcome") << r.id;
    EXPECT_GT(r.spread, 0.0) << r.id;
  }
  EXPECT_EQ(added, 8);
  EXPECT_EQ(blind.rows.size(), plain.rows.size() + 8);
  // Not read again on top of themselves.
  FaultTables twice = blind;
  std::string error;
  EXPECT_FALSE(AddBlindRows("rover_cell/faults", &twice, &error));
}

TEST(FaultBlind, SkipLookParses) {
  std::set<std::string> s;
  EXPECT_TRUE(ParseSkipLooks("rivet", &s));
  EXPECT_EQ(s, (std::set<std::string>{"rivet"}));
  EXPECT_TRUE(ParseSkipLooks("nut", &s));
  EXPECT_EQ(s, (std::set<std::string>{"nut"}));
  EXPECT_TRUE(ParseSkipLooks("rivet,nut", &s));
  EXPECT_EQ(s, (std::set<std::string>{"rivet", "nut"}));
  EXPECT_TRUE(ParseSkipLooks("both", &s));
  EXPECT_EQ(s.size(), 2u);
  EXPECT_FALSE(ParseSkipLooks("rail", &s));
  EXPECT_FALSE(ParseSkipLooks("", &s));
}

TEST(FaultBlind, ASkippedLookIsNotMadeAndTheOthersAreUnchanged) {
  const FaultTables t = Tables(true);
  const Draws draws(t, 1, {}, false);
  for (const double rate : {0.0, 0.3, 1.0}) {
    const BayLooks all = LooksOfBay(t, OneModule(), "one", 1, 0, draws, {}, Rates(rate));
    const BayLooks no_rivet =
        LooksOfBay(t, OneModule(), "one", 1, 0, draws, {}, Rates(rate), nullptr, {"rivet"});
    const BayLooks neither =
        LooksOfBay(t, OneModule(), "one", 1, 0, draws, {}, Rates(rate), nullptr, {"rivet", "nut"});
    if (rate == 0.0) {
      EXPECT_EQ(all.tally.at("rivet").looks, 4);
    }
    EXPECT_EQ(no_rivet.tally.count("rivet"), 0u);
    EXPECT_EQ(neither.tally.count("rivet") + neither.tally.count("nut"), 0u);
    for (const char* kind : {"rail", "rover_stop"}) {
      const LookTally a = all.tally.count(kind) ? all.tally.at(kind) : LookTally{};
      const LookTally b = no_rivet.tally.count(kind) ? no_rivet.tally.at(kind) : LookTally{};
      EXPECT_EQ(b.looks, a.looks) << kind;
      EXPECT_EQ(b.retried, a.retried) << kind;
      EXPECT_EQ(b.missed, a.missed) << kind;
    }
    for (const Fault& f : no_rivet.faults) EXPECT_NE(f.cause, "look_miss_rivet");
  }
}

TEST(FaultBlind, NeitherOptionGivenTheLooksAreAsBefore) {
  const FaultTables t = Tables(false);
  const Draws draws(t, 3, {}, false);
  for (const double rate : {0.05, 0.3, 0.6}) {
    for (int bay = 0; bay < 10; ++bay) {
      const BayLooks before = LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(rate));
      const BayLooks now =
          LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(rate), nullptr, {}, 0.0);
      ASSERT_EQ(before.faults.size(), now.faults.size());
      for (size_t i = 0; i < now.faults.size(); ++i) {
        EXPECT_EQ(before.faults[i].kind, now.faults[i].kind);
        EXPECT_EQ(before.faults[i].value, now.faults[i].value);
      }
      EXPECT_EQ(before.retry_s, now.retry_s);
      EXPECT_EQ(before.first_try, now.first_try);
    }
  }
}

TEST(FaultBlind, ARepeatedCauseMissesTheRetriesItsShareOfTimes) {
  const FaultTables t = Tables(false);
  const Draws draws(t, 1, {}, false);
  const int retries = static_cast<int>(t.Capture("look_retries")->value);
  int first = 0, missed_always = 0, missed_none = 0, missed_quarter = 0, missed_zero = 0;
  for (int bay = 0; bay < 200; ++bay) {
    const BayLooks zero =
        LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(0.1), nullptr, {}, 0.0);
    const BayLooks quarter =
        LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(0.1), nullptr, {}, 0.25);
    const BayLooks always =
        LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(0.1), nullptr, {}, 1.0);
    const BayLooks none =
        LooksOfBay(t, OneModule(), "one", 1, bay, draws, {}, Rates(0.0), nullptr, {}, 1.0);
    for (const auto& [k, u] : always.first_try) first += u < 0.1;
    for (const Fault& f : always.faults) {
      missed_always += f.kind == "look_missed";
      EXPECT_EQ(f.kind, "look_missed");  // A cause that always stays: every retry misses.
      EXPECT_EQ(f.value, retries + 1);
    }
    for (const auto* b : {&zero, &quarter, &none}) {
      int m = 0;
      for (const Fault& f : b->faults) m += f.kind == "look_missed";
      (b == &zero ? missed_zero : b == &quarter ? missed_quarter : missed_none) += m;
    }
    // The first tries do not depend on the repeat (a line stopped sooner makes fewer looks).
    ASSERT_LE(quarter.first_try.size(), zero.first_try.size());
    for (size_t i = 0; i < quarter.first_try.size(); ++i)
      EXPECT_EQ(zero.first_try[i], quarter.first_try[i]);
  }
  EXPECT_GT(first, 0);
  EXPECT_EQ(missed_none, 0);  // No first miss, nothing to repeat.
  EXPECT_GT(missed_quarter, missed_zero);
  EXPECT_LT(missed_quarter, missed_always);
}

TEST(FaultBlind, TheRivetsStackCarriesWhatItsLookTookOut) {
  const FaultTables t = Tables(true);
  const Draws draws(t, 1, {}, false);
  const BlindTerms look_x = {{"kr210_repeatability", 0.01}, {"kr210_fit", 0.02}};
  const BlindTerms look_y = {{"kr210_approach", 0.03}, {"kr210_trueness", 0.04}};
  const BlindTerms rows = {{"module_hole_rows", 1.6}};
  const BlindTerms edge = {{"module_hole_edge", 0.05}};
  BlindHole h;
  h.set_mm[0] = 0.2;
  h.set_mm[1] = -0.3;
  h.set[0] = &look_x;
  h.set[1] = &look_y;
  h.row_share = 0.5;
  h.rows = &rows;
  h.edge = &edge;
  h.hole_to_slot_mm = 0.6;
  const std::map<std::string, std::string> inst = {{"operation", "rivet3"},
                                                   {"arm_bay", "rivet_arm_0"}};
  const BlindTerms along = RivetBlindTerms(draws, 1, inst, h, 1);
  const BlindTerms across = RivetBlindTerms(draws, 1, inst, h, 0);
  EXPECT_DOUBLE_EQ(Of(along, "module_hole_rows"), 0.8);
  EXPECT_DOUBLE_EQ(Of(along, "physics: module set-down along"), -0.3);
  EXPECT_DOUBLE_EQ(Of(across, "passage across"), -0.3);
  EXPECT_TRUE(Has(across, "module_hole_span"));
  EXPECT_FALSE(Has(along, "module_hole_span"));
  for (const BlindTerms* t2 : {&along, &across}) {
    for (const char* id :
         {"rivet_crosstalk", "rivet_in_nose", "rivet_blind_thermal", "rivet_blind_registration"}) {
      EXPECT_TRUE(Has(*t2, id)) << id;
    }
    for (const auto& [id, v] : *t2) EXPECT_FALSE(IsLookRow(id.substr(0, id.find(' ')))) << id;
  }
  EXPECT_TRUE(Has(along, "kr210_approach"));
  EXPECT_TRUE(Has(across, "kr210_repeatability"));
}

TEST(FaultBlind, TheNutsStackIsTheRailArmsAimAndTheBoltInItsHole) {
  const FaultTables t = Tables(true);
  const Draws draws(t, 1, {}, false);
  const BlindTerms rail = {{"physics: rail 0 along", 0.1},
                           {"tube_hole_along (rail 0)", 0.3},
                           {"rail_arm_error (rail 0)", 0.2},
                           {"rail_fit (rail 0)", 0.05},
                           {"rail_slot (rail 0)", 0.01}};
  const std::map<std::string, std::string> inst = {{"operation", "nut0"}, {"arm_bay", "nut_arm"}};
  const BlindTerms along = NutBlindTerms(draws, 1, inst, rail, 1);
  const BlindTerms vertical = NutBlindTerms(draws, 1, inst, rail, 0);
  EXPECT_TRUE(Has(along, "physics: rail 0 along"));
  EXPECT_TRUE(Has(along, "rail_arm_error"));
  EXPECT_FALSE(Has(along, "rail_fit"));
  EXPECT_TRUE(Has(vertical, "rail_fit"));
  EXPECT_FALSE(Has(vertical, "rail_arm_error"));
  for (const BlindTerms* s : {&along, &vertical}) {
    EXPECT_FALSE(Has(*s, "tube_hole_along"));
    EXPECT_FALSE(Has(*s, "rail_slot"));
    EXPECT_FALSE(Has(*s, "nut_fit"));
    EXPECT_TRUE(Has(*s, "nut_repeatability"));
    EXPECT_TRUE(Has(*s, "nut_blind_bolt"));
  }
}

TEST(FaultBlind, TheStacksTableNamesItsTightestTerm) {
  const FaultTables t = Tables(true);
  const std::string rivet = BlindStackText(t, {"rivet"});
  EXPECT_NE(rivet.find("tightest term: module_hole_rows"), std::string::npos) << rivet;
  EXPECT_EQ(rivet.find("nut look skipped"), std::string::npos);
  const std::string nut = BlindStackText(t, {"nut"});
  EXPECT_NE(nut.find("tightest term: nut_blind_bolt"), std::string::npos) << nut;
}

}  // namespace
}  // namespace cell::layout
