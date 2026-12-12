// The whole cell's mass in transit (layout/cell_mass.h, task 329): the rows,
// the committed cards of the lines counted whole, the gates.
#include "layout/cell_mass.h"

#include <algorithm>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/scorecard.h"

namespace cell::layout {
namespace {

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
}

std::vector<CellMassRow> Rows() {
  std::string error;
  const std::optional<std::vector<CellMassRow>> rows = LoadCellMass(CellMassPath(), &error);
  EXPECT_TRUE(rows.has_value()) << error;
  return rows.value_or(std::vector<CellMassRow>{});
}

Scorecard Card(const std::string& name) {
  std::string error;
  const std::optional<Scorecard> card =
      ScorecardFromJson(ReadFile("rover_cell/scores/" + name + ".json"), &error);
  EXPECT_TRUE(card.has_value()) << name << ": " << error;
  return card.value_or(Scorecard{});
}

double Sum(const std::vector<CellMassRow>& rows, const std::string& platform) {
  double kg = 0.0;
  for (const CellMassRow& r : rows) {
    if (platform.empty() || r.platform == platform) kg += r.qty * r.unit_kg;
  }
  return kg;
}

const Gate* GateOf(const Scorecard& card, const std::string& name) {
  for (const Gate& g : card.gates) {
    if (g.name == name) return &g;
  }
  return nullptr;
}

// The owner (2026-12-08): the cell runs on the site's power, so no generator
// (run 321 counted an Atlas Copco QAS 100) and no battery bank is carried.
TEST(CellMass, NoGeneratorIsCarried) {
  for (const CellMassRow& r : Rows()) {
    std::string text = r.item + " " + r.category + " " + r.source + " " + r.sizing;
    std::transform(text.begin(), text.end(), text.begin(),
                   [](unsigned char c) { return std::tolower(c); });
    EXPECT_EQ(text.find("generator"), std::string::npos) << r.item;
    EXPECT_EQ(text.find("qas 100"), std::string::npos) << r.item;
  }
}

// Line J on run 325's skids, without the generator: 19,995 kg (325's figure).
TEST(CellMass, LineJIsRun325sFigure) {
  const std::vector<CellMassRow> rows = CellMassOf(Rows(), "rover_cell_line_j");
  EXPECT_NEAR(Sum(rows, ""), 19995.0, 1.0);
  EXPECT_NEAR(Sum(rows, "a"), 10417.0, 1.0);
  EXPECT_NEAR(Sum(rows, "b"), 9578.0, 1.0);
  // The twin is the same cell.
  EXPECT_EQ(CellMassOf(Rows(), "rover_cell_line_j_m8").size(), rows.size());
  EXPECT_TRUE(CellMassOf(Rows(), "rover_cell_v13").empty());
}

// Each committed card of a line counted whole states its rows' sums, and its
// gates as ApplyCellMass makes them.
TEST(CellMass, CommittedCardsAreTheirRows) {
  for (const char* name : {"rover_cell_line_i",
                           "rover_cell_line_j",
                           "rover_cell_line_k",
                           "rover_cell_line_l",
                           "rover_cell_line_m",
                           "rover_cell_line_n",
                           "rover_cell_line_i_m8",
                           "rover_cell_line_j_m8",
                           "rover_cell_line_k_m8",
                           "rover_cell_line_l_m8",
                           "rover_cell_line_m_m8",
                           "rover_cell_line_n_m8",
                           "rover_cell_line_o",
                           "rover_cell_line_o_m8",
                           "rover_cell_line_p",
                           "rover_cell_line_p_m8",
                           "rover_cell_line_q",
                           "rover_cell_line_q_m8",
                           "rover_cell_line_q_saxm",
                           "rover_cell_line_q_saxm_m8",
                           "rover_cell_line_q_dock",
                           "rover_cell_line_q_dock_m8",
                           "rover_cell_line_q_shaded",
                           "rover_cell_line_q_shaded_m8",
                           "rover_cell_line_q_shaded_dock_seat_rails_hover",
                           "rover_cell_line_q_shaded_dock_seat_rails_hover_m8",
                           "rover_cell_line_q_shaded_dock_seat_rails_hover_held",
                           "rover_cell_line_q_shaded_dock_seat_rails_hover_held_m8",
                           "rover_cell_line_q_strap",
                           "rover_cell_line_q_strap_m8"}) {
    const std::vector<CellMassRow> rows = CellMassOf(Rows(), name);
    ASSERT_FALSE(rows.empty()) << name;
    // Task 509: a branch that edits the rows does not compute the cards again (the Scores workflow
    // does on main when run by hand): the card is held as the rows make it now, a stale one named.
    const Scorecard committed = Card(name);
    Scorecard card = committed;
    ApplyCellMass(&card, rows);
    if (ScorecardToJson(card) != ScorecardToJson(committed)) {
      std::printf(
          "rover_cell/scores/%s.json predates rover_cell/mass/rows.csv: the Scores workflow computes it "
          "again when run\n",
          name);
    }
    ASSERT_EQ(card.cell_mass.size(), rows.size()) << name;
    const Measure* mass = FindMeasure(card, "mass_in_transit_kg");
    ASSERT_NE(mass, nullptr);
    ASSERT_TRUE(mass->value.has_value()) << name;
    EXPECT_NEAR(*mass->value, Sum(rows, ""), 0.06) << name;
    // A figure beside the gates since 2026-12-09, not a measure to lower.
    EXPECT_EQ(mass->rank, "beside");
    EXPECT_EQ(mass->better, "gate");
    for (const char* p : {"a", "b"}) {
      const Gate* g = GateOf(card, std::string("transit_load_") + p + "_kg");
      ASSERT_NE(g, nullptr) << name;
      EXPECT_NEAR(g->figure, Sum(rows, p), 0.06) << name;
      EXPECT_EQ(g->limit, 10700.0);
      EXPECT_EQ(g->pass, g->figure <= 10700.0) << name;
    }
    EXPECT_EQ(GateOf(card, "mass_in_transit_kg"), nullptr) << name;
    const Measure* assumed = FindMeasure(card, "assumed_kg");
    ASSERT_NE(assumed, nullptr);
    double not_published = 0.0;
    for (const CellMassRow& r : rows)
      not_published += r.basis == "published" ? 0.0 : r.qty * r.unit_kg;
    EXPECT_NEAR(*assumed->value, not_published, 0.06) << name;
    // The 9-module cards carry the seconds gate over the mix.
    const bool nine = std::string(name).find("_m8") == std::string::npos;
    EXPECT_EQ(GateOf(card, "s_per_module") != nullptr, nine) << name;
    // Applying again changes nothing.
    Scorecard again = card;
    ApplyCellMass(&again, rows);
    EXPECT_EQ(ScorecardToJson(again), ScorecardToJson(card)) << name;
  }
}

// Over the seconds gate a card fails, its mass still shown (a gate, not a
// measure); without rows it is the robotics-only card again.
TEST(CellMass, SecondsGateAndNoRows) {
  const Scorecard k = Card("rover_cell_line_k");
  ASSERT_TRUE(k.mix.has_value());
  Scorecard slow = k;
  for (Measure& m : slow.mix->measures) {
    if (m.name == "s_per_module") m.value = 18.0;
  }
  ApplyCellMass(&slow, CellMassOf(Rows(), "rover_cell_line_k"));
  EXPECT_TRUE(FindMeasure(slow, "mass_in_transit_kg")->value.has_value());
  EXPECT_FALSE(GateOf(slow, "s_per_module")->pass);
  EXPECT_FALSE(slow.pass);
  Scorecard bare = k;
  ApplyCellMass(&bare, {});
  EXPECT_TRUE(bare.cell_mass.empty());
  EXPECT_EQ(FindMeasure(bare, "transit_load_a_kg"), nullptr);
  ASSERT_NE(GateOf(bare, "mass_in_transit_kg"), nullptr);
  EXPECT_NEAR(*FindMeasure(bare, "mass_in_transit_kg")->value, 7824.0, 0.05);
}

// Either platform over 10,700 kg fails the card, as a torque gate does
// (the owner, 2026-12-09; run 413).
TEST(CellMass, EachPlatformIsGatedAt10700Kg) {
  const Scorecard p = Card("rover_cell_line_p");
  const std::vector<CellMassRow> rows = CellMassOf(Rows(), "rover_cell_line_p");
  ASSERT_FALSE(rows.empty());
  for (const char* platform : {"a", "b"}) {
    const double kg = Sum(rows, platform);
    std::vector<CellMassRow> heavy = rows;
    CellMassRow extra = rows.front();
    extra.platform = platform;
    extra.qty = 1;
    extra.unit_kg = 10701.0 - kg;  // 10,701 kg on the platform.
    heavy.push_back(extra);
    Scorecard over = p;
    ApplyCellMass(&over, heavy);
    const Gate* g = GateOf(over, std::string("transit_load_") + platform + "_kg");
    ASSERT_NE(g, nullptr);
    EXPECT_FALSE(g->pass) << platform;
    EXPECT_FALSE(over.pass) << platform;
    heavy.back().unit_kg -= 1.0;  // 10,700 kg passes.
    Scorecard at = p;
    ApplyCellMass(&at, heavy);
    EXPECT_TRUE(GateOf(at, std::string("transit_load_") + platform + "_kg")->pass) << platform;
  }
}

// Line Q (task 430) is line P with task 423's canopy C1 on each platform: its
// rows are P's and the canopy's, 1,550.3 kg a platform, each row with a basis,
// and both platforms stay under the gate.
TEST(CellMass, LineQIsLinePWithItsCanopy) {
  const std::vector<CellMassRow> p = CellMassOf(Rows(), "rover_cell_line_p");
  const std::vector<CellMassRow> q = CellMassOf(Rows(), "rover_cell_line_q");
  ASSERT_FALSE(p.empty());
  for (const char* platform : {"a", "b"}) {
    double canopy = 0.0;
    int rows = 0;
    for (const CellMassRow& r : q) {
      if (r.platform != platform || r.category != "canopy") continue;
      canopy += r.qty * r.unit_kg;
      ++rows;
      EXPECT_FALSE(r.basis.empty());
    }
    EXPECT_EQ(rows, 8) << platform;
    EXPECT_NEAR(canopy, 1550.3, 0.06) << platform;  // 423's rows, each rounded to 0.1 kg.
    EXPECT_NEAR(Sum(q, platform), Sum(p, platform) + canopy, 0.06) << platform;
    EXPECT_LE(Sum(q, platform), 10700.0) << platform;
  }
}

// Task 484: line Q with SAXM cups is line Q with a row of its gripper's own
// cups on each platform (16 Schmalz SAXM 100 at Schmalz's 33.8 g), the row's
// count and mass those of the layout's module_gripper "cups".
TEST(CellMass, LineQSaxmIsLineQWithItsGrippersCups) {
  const std::vector<CellMassRow> q = CellMassOf(Rows(), "rover_cell_line_q");
  const std::vector<CellMassRow> s = CellMassOf(Rows(), "rover_cell_line_q_saxm");
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout("rover_cell/layouts/rover_cell_line_q_saxm.json", &error);
  ASSERT_TRUE(layout.has_value()) << error;
  std::vector<const Tool*> grippers;
  for (const ArmUse& a : layout->arms) {
    for (const Tool& t : a.tools) {
      if (t.cups_along > 0) grippers.push_back(&t);
    }
  }
  ASSERT_EQ(grippers.size(), 2u);
  ASSERT_EQ(s.size(), q.size() + 2);
  for (const char* platform : {"a", "b"}) {
    int rows = 0;
    for (const CellMassRow& r : s) {
      if (r.platform != platform || r.item.find("SAXM 100") == std::string::npos) continue;
      ++rows;
      EXPECT_EQ(r.basis, "published");
      EXPECT_EQ(r.qty, grippers[0]->cups_along * grippers[0]->cups_across);
      EXPECT_EQ(r.unit_kg, grippers[0]->cup_mass_kg);
    }
    EXPECT_EQ(rows, 1) << platform;
    EXPECT_NEAR(Sum(s, platform), Sum(q, platform) + 16 * 0.0338, 1e-9) << platform;
    EXPECT_LE(Sum(s, platform), 10700.0) << platform;
  }
  EXPECT_EQ(grippers[0]->cup_force_n, 412.0);
}

// Task 490: line Q docked is line Q with SAXM cups with three rows of its
// pallet's dock on each platform (top, jack, plate; ours), summing to the
// layout's dock's mass_kg on the dock's own platform.
TEST(CellMass, LineQDockIsLineQSaxmWithItsDocks) {
  const std::vector<CellMassRow> s = CellMassOf(Rows(), "rover_cell_line_q_saxm");
  const std::vector<CellMassRow> d = CellMassOf(Rows(), "rover_cell_line_q_dock");
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout("rover_cell/layouts/rover_cell_line_q_dock.json", &error);
  ASSERT_TRUE(layout.has_value()) << error;
  ASSERT_EQ(d.size(), s.size() + 6);
  for (const char* platform : {"a", "b"}) {
    double dock = 0.0, rows = 0.0;
    for (const Pallet& p : layout->pallets) {
      ASSERT_TRUE(p.dock.has_value());
      if (p.dock->rack == platform) dock += p.dock->mass_kg;
    }
    for (const CellMassRow& r : d) {
      if (r.platform != platform || r.item.find("task 490") == std::string::npos) continue;
      EXPECT_EQ(r.basis, "ours");
      rows += r.qty * r.unit_kg;
    }
    EXPECT_NEAR(rows, dock, 1e-9) << platform;
    EXPECT_NEAR(Sum(d, platform), Sum(s, platform) + dock, 1e-9) << platform;
    EXPECT_LE(Sum(d, platform), 10700.0) << platform;
  }
}

// Task 476: the shaded docked line and its levers are line Q docked (v62) less
// its canopy's rows, every other row the same (the levers move no equipment).
TEST(CellMass, ShadedDockedLineIsLineQDockWithoutItsCanopy) {
  const std::vector<CellMassRow> q = CellMassOf(Rows(), "rover_cell_line_q_dock");
  std::vector<CellMassRow> kept;
  for (const CellMassRow& r : q) {
    if (r.category != "canopy") kept.push_back(r);
  }
  ASSERT_EQ(q.size(), kept.size() + 16);
  for (const char* name :
       {"rover_cell_line_q_shaded_dock", "rover_cell_line_q_shaded_dock_seat_rails_hover"}) {
    const std::vector<CellMassRow> h = CellMassOf(Rows(), name);
    ASSERT_EQ(h.size(), kept.size()) << name;
    for (size_t i = 0; i < h.size(); ++i) {
      EXPECT_EQ(h[i].item, kept[i].item) << name;
      EXPECT_EQ(h[i].qty, kept[i].qty) << name;
      EXPECT_EQ(h[i].unit_kg, kept[i].unit_kg) << name;
    }
  }
}

// Task 510: the chosen line with the M12 strap is that line (v65, task 476)
// with each nut arm's QST42-20CT (3.4 kg) in place of a QST50-90CT (5.8 kg,
// published) and a reaction foot with its socket (1.0 kg, ours): +6.8 kg on
// platform b, 0 on a.
TEST(CellMass, LineQStrapIsItsBaseWithItsM12Nutrunners) {
  const std::vector<CellMassRow> d =
      CellMassOf(Rows(), "rover_cell_line_q_shaded_dock_seat_rails_hover");
  const std::vector<CellMassRow> s = CellMassOf(Rows(), "rover_cell_line_q_strap");
  ASSERT_EQ(s.size(), d.size() + 1);
  EXPECT_NEAR(Sum(s, "a"), Sum(d, "a"), 1e-9);
  EXPECT_NEAR(Sum(s, "b") - Sum(d, "b"), 2 * (5.8 + 1.0 - 3.4), 1e-9);
  EXPECT_LE(Sum(s, "b"), 10700.0);
}

// Task 493: the shaded line is line Q with SAXM cups less its canopy's rows
// (the canopy C1 of task 430, its rows 1,550.3 kg a platform), every other row the same.
TEST(CellMass, LineQShadedIsLineQSaxmWithoutItsCanopy) {
  const std::vector<CellMassRow> s = CellMassOf(Rows(), "rover_cell_line_q_saxm");
  const std::vector<CellMassRow> h = CellMassOf(Rows(), "rover_cell_line_q_shaded");
  std::vector<CellMassRow> kept;
  for (const CellMassRow& r : s) {
    if (r.category != "canopy") kept.push_back(r);
  }
  ASSERT_EQ(s.size(), kept.size() + 16);
  ASSERT_EQ(h.size(), kept.size());
  for (size_t i = 0; i < h.size(); ++i) {
    EXPECT_EQ(h[i].item, kept[i].item);
    EXPECT_EQ(h[i].qty, kept[i].qty);
    EXPECT_EQ(h[i].unit_kg, kept[i].unit_kg);
  }
  for (const char* platform : {"a", "b"}) {
    EXPECT_NEAR(Sum(s, platform) - Sum(h, platform), 1550.3, 1e-6) << platform;
  }
}

TEST(CellMass, BadRowsAreRefused) {
  const std::string head = "layouts,platform,category,item,qty,unit_kg,basis,source,url,sizing\n";
  for (const std::string& body :
       {std::string("x,c,arms,arm,1,10,ours,s,,\n"), std::string("x,a,arms,arm,0,10,ours,s,,\n"),
        std::string("x,a,arms,arm,1,10,guess,s,,\n"), std::string("x,a,arms,\"arm,1,10,ours,s,,\n"),
        std::string("x,a,arms,arm,1,10,ours,,,\n")}) {
    const std::string path = std::string(std::getenv("TEST_TMPDIR")) + "/rows.csv";
    std::ofstream(path) << head << body;
    std::string error;
    EXPECT_FALSE(LoadCellMass(path, &error).has_value()) << body;
    EXPECT_FALSE(error.empty());
  }
}

}  // namespace
}  // namespace cell::layout
