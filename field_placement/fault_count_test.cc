// Task 414: fault_count's table, draws and committed record, without a
// placement: the table reads with every row R1 names; a reference row's
// cases are its shares; at zero spread a draw is the scene's (Draw{}, flat
// ground, the 1.47 m pile top, the envelope's 215 kN/m tyre on rigid ground,
// noiseless sensors); draws repeat with their seed, site rows are the site's;
// the undulation's draws keep the published shares; and the committed
// record's totals are its bay lines'.
#include <gtest/gtest.h>

#include <fstream>
#include <map>
#include <sstream>
#include <string>

#include "field_placement/fault_record.h"
#include "field_placement/fault_spreads.h"
#include "field_placement/placement_limits.h"

namespace cell::field_placement {
namespace {

std::vector<SpreadRow> Table() {
  std::string error;
  std::vector<SpreadRow> rows = ReadSpreads("field_placement/faults/spreads.csv", &error);
  EXPECT_FALSE(rows.empty()) << error;
  return rows;
}

TEST(FaultCount, TheTableHasEveryRowAndBasis) {
  const std::vector<SpreadRow> rows = Table();
  int ours = 0;
  for (const SpreadRow& r : rows) {
    EXPECT_FALSE(r.source.empty()) << r.id;
    ours += r.basis == "ours" ? 1 : 0;
    if (r.distribution == "uniform") EXPECT_LE(r.low, r.high) << r.id;
  }
  EXPECT_GT(ours, 0);
}

TEST(FaultCount, AReferenceRowIsItsShares) {
  const std::vector<SpreadRow> rows = Table();
  ASSERT_EQ(RowBays(rows), 10);
  std::map<std::string, int> n;
  for (int p = 0; p < 10; ++p) n[CaseOf(rows, p).name] += 1;
  EXPECT_EQ(n["drive_north"], 1);
  EXPECT_EQ(n["drive_south"], 1);
  EXPECT_EQ(n["interior_north"] + n["interior_south"], 6);
  EXPECT_EQ(n["row_end_north"] + n["row_end_south"], 2);
  EXPECT_TRUE(CaseOf(rows, 0).on_drive);
  EXPECT_TRUE(CaseOf(rows, 9).row_end);
}

TEST(FaultCount, AtZeroSpreadADrawIsTheScenes) {
  const std::vector<SpreadRow> rows = Table();
  SpreadScale zero;
  zero.all = 0;
  const BayDraw b = DrawBay(rows, 1, 3, 4, zero);
  const Draw d0;
  const Draw& d = b.draw;
  for (double v : {d.rover_x, d.rover_y, d.heading, d.pitch, d.pile_a_x, d.pile_a_y, d.pile_a_z, d.pile_b_x,
                   d.pile_b_y, d.pile_b_z, d.prev_x, d.prev_z, d.neck_roll, d.neck_hole_x, d.neck_hole_y, d.pin_x,
                   d.pin_y, d.pile_a_lean_along, d.pile_a_lean_across, d.pile_a_twist, d.pile_b_lean_along,
                   d.pile_b_lean_across, d.pile_b_twist})
    EXPECT_EQ(v, 0.0);
  EXPECT_NEAR(d.neck_hole_d, d0.neck_hole_d, 1e-12);
  EXPECT_EQ(b.grade, 0.0);
  EXPECT_EQ(b.cross, 0.0);
  EXPECT_EQ(b.crest_deg, 0.0);
  EXPECT_EQ(b.pile_top, 1.47);
  EXPECT_EQ(b.tyre_stiffness, 215e3);
  EXPECT_EQ(b.sensor.neck_sigma, 0.0);
  EXPECT_EQ(b.sensor.coarse_sigma, 0.0);
}

TEST(FaultCount, DrawsRepeatAndASiteKeepsItsGround) {
  const std::vector<SpreadRow> rows = Table();
  const SpreadScale one;
  const BayDraw a = DrawBay(rows, 1, 7, 2, one), b = DrawBay(rows, 1, 7, 2, one), c = DrawBay(rows, 1, 7, 5, one);
  const BayDraw e = DrawBay(rows, 1, 8, 2, one);
  EXPECT_EQ(a.draw.rover_x, b.draw.rover_x);
  EXPECT_EQ(a.crest_deg, b.crest_deg);
  EXPECT_EQ(a.tyre_stiffness, c.tyre_stiffness);  // per site
  EXPECT_NE(a.draw.rover_x, c.draw.rover_x);      // per bay
  EXPECT_NE(a.tyre_stiffness, e.tyre_stiffness);
  EXPECT_GT(a.tyre_stiffness, 120e3);
  EXPECT_LT(a.tyre_stiffness, 236e3);
  // Half the spread: the same draw nearer its centre.
  SpreadScale half;
  half.all = 0.5;
  const BayDraw h = DrawBay(rows, 1, 7, 2, half);
  EXPECT_NEAR(h.draw.rover_x, a.draw.rover_x / 2, 1e-12);
  EXPECT_NEAR(h.crest_deg, a.crest_deg / 2, 1e-12);
}

TEST(FaultCount, TheUndulationKeepsItsPublishedShares) {
  const std::vector<SpreadRow> rows = Table();
  const SpreadScale one;
  int past_03 = 0, past_094 = 0, dips = 0;
  const int n = 4000;
  for (int i = 0; i < n; ++i) {
    const double c = DrawBay(rows, 3, i / 10, i % 10, one).crest_deg;
    past_03 += std::abs(c) > 0.3 ? 1 : 0;
    past_094 += std::abs(c) > 0.94 ? 1 : 0;
    dips += c < 0 ? 1 : 0;
  }
  EXPECT_NEAR(past_03 / double(n), 0.115, 0.02);
  EXPECT_NEAR(past_094 / double(n), 0.0085, 0.006);
  EXPECT_NEAR(dips / double(n), 0.5, 0.04);
}

// Task 486: the record keeps every limit row placement_limits.h has (486
// added two, a fixed 17 dropped them; task 523 took them off again).
TEST(FaultCount, TheRecordKeepsEveryLimitRow) {
  EXPECT_EQ(LimitRows(NineModuleBay()).size(), static_cast<size_t>(kLimitCount));
  EXPECT_EQ(LimitRows(EightModuleBay()).size(), static_cast<size_t>(kLimitCount));
}

// Task 523: a cache line of task 486 (19 rows, J's and F's C16 last) is
// still read, without those two rows, and with its signals and judgings.
TEST(FaultCount, ReadsTask486sCacheLines) {
  Outcome o;
  o.site = 3, o.p = 4, o.type = 8, o.counts = true, o.stop_phase = 9, o.placed_s = 12.5, o.release_s = 10.25;
  for (int k = 0; k < kLimitCount; ++k) o.value[k] = 10.0 * k + 0.5, o.stage[k] = k % 3;
  o.signals = {1.5, 2.5}, o.cpu_s = 33.0, o.judged = {1, 2, 3, 4, 5, 6};
  const std::string line = CacheLine(o);
  std::istringstream w(line);
  std::string tok, old;
  for (int i = 0; w >> tok; ++i) {
    old += (i ? " " : "") + tok;
    if (i == 8 + 2 * kLimitCount) old += " 1000 2 98.5 7";  // 486's two rows
  }
  for (const std::string& l : {line, old}) {
    Outcome back;
    ASSERT_TRUE(ParseCacheLine(l, &back)) << l;
    EXPECT_EQ(back.value, o.value);
    EXPECT_EQ(back.stage, o.stage);
    EXPECT_EQ(back.signals, o.signals);
    EXPECT_EQ(back.cpu_s, o.cpu_s);
    EXPECT_EQ(back.judged, o.judged);
    EXPECT_EQ(CacheLine(back), line);
  }
}

TEST(FaultCount, TheCommittedRecordAddsUp) {
  std::ifstream f("field_placement/records/fault_count.txt");
  ASSERT_TRUE(f.good());
  std::stringstream ss;
  ss << f.rdbuf();
  const std::string text = ss.str();
  std::map<std::string, std::array<int, 2>> got;  // type -> bays, faults
  for (const auto& [key, line] : BayLines(text)) {
    auto& n = got[std::to_string(key[2])];
    n[0] += 1;
    n[1] += line.find(" fault ") != std::string::npos ? 1 : 0;
  }
  for (const char* t : {"9", "8"}) {
    const std::string want = "measure faults type " + std::string(t) + " bays " + std::to_string(got[t][0]) +
                             " faulted " + std::to_string(got[t][1]) + " ";
    EXPECT_NE(text.find(want), std::string::npos) << want;
    // 414's R3 asked 1,000 bays of each type; task 486's spec (R5) re-counts
    // the first 500 of each on 414's seeds, paired bay by bay with 414's.
    EXPECT_GE(got[t][0], 500) << "at least 500 bays of each type (task 486)";
  }
  EXPECT_NE(text.find("measure faults zero 0 scaled 0"), std::string::npos);
}

}  // namespace
}  // namespace cell::field_placement
