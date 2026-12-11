// The fault count's tables as physics/fault_table.h says (task 410): read,
// complete, and drawn the same way every time. No physics.

#include "physics/fault_table.h"
#include "physics/fault_count.h"

#include <algorithm>
#include <cmath>
#include <set>

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

FaultTables Tables() {
  std::string error;
  const std::optional<FaultTables> t = ReadFaultTables("rover_cell/faults", &error);
  EXPECT_TRUE(t.has_value()) << error;
  return t.value_or(FaultTables{});
}

TEST(FaultTable, TheTableHoldsTheRowsTheTaskNames) {
  const FaultTables t = Tables();
  // R2: module hole rows and outline, the pallet's stance, each platform's
  // tilt and settlement, the rover's stop along and across, the tube's
  // holes, each arm's repeatability and calibration, a named sensor's noise.
  for (const char* id : {"module_hole_rows", "module_outline", "pallet_tilt", "pallet_place",
                         "module_lie", "platform_tilt", "platform_settlement", "rover_stop_along",
                         "rover_stop_across", "tube_hole_along", "kr210_repeatability",
                         "rail_repeatability", "rivet_repeatability", "rail_hand_eye",
                         "rivet_hand_eye", "kr210_fit", "rail_fit", "rivet_fit"}) {
    EXPECT_NE(t.Row(id), nullptr) << id;
  }
  int sensor = 0;
  for (const DisturbanceRow& r : t.rows) {
    // A named sensor: the Zivid's hand-eye rows (398), the looks' cameras (task 431).
    for (const char* name : {"Zivid 2+ M60", "Mech-Eye PRO S", "ZED X Mini", "IDS uEye"}) {
      if (r.what.find(name) != std::string::npos) ++sensor;
    }
    EXPECT_FALSE(r.source.empty()) << r.id;
  }
  EXPECT_GE(sensor, 4);
  EXPECT_NE(t.Capture("joint_along_7.0x9.0"), nullptr);
  EXPECT_NE(t.Capture("joint_along_7.1x13.5"), nullptr);
  EXPECT_NE(t.Capture("rivet_tip"), nullptr);
  // Every fault kind of R3 is counted or left out with what it would take.
  for (const char* kind : {"grip_failed", "grip_slip", "motor_clip", "collision", "clearance_c16", "seat_clearance",
                           "module_gate", "joint_closed", "rivet_nose_miss", "rail_tab_unseated"}) {
    EXPECT_NE(t.Kind(kind), nullptr) << kind;
  }
}

TEST(FaultTable, DrawsAreTheSameEveryTimeAndWithinTheirSpread) {
  const FaultTables t = Tables();
  const Draws draws(t, 7, {}, false);
  const DisturbanceRow* rows = t.Row("module_hole_rows");
  ASSERT_NE(rows, nullptr);
  double sum = 0.0, sq = 0.0;
  for (int bay = 0; bay < 200; ++bay) {
    const double v = draws.Of("module_hole_rows", bay, "m3");
    EXPECT_EQ(v, draws.Of("module_hole_rows", bay, "m3"));
    EXPECT_LE(std::abs(v), rows->spread);
    sum += v;
    sq += v * v;
  }
  // Uniform over +/-2: mean near 0, standard deviation near 2 / sqrt(3).
  EXPECT_NEAR(sum / 200.0, 0.0, 0.3);
  EXPECT_NEAR(std::sqrt(sq / 200.0), 2.0 / std::sqrt(3.0), 0.2);
  // Another instance, axis, bay or seed draws anew.
  EXPECT_NE(draws.Of("module_hole_rows", 0, "m3"), draws.Of("module_hole_rows", 0, "m4"));
  EXPECT_NE(draws.Of("rail_fit", 0, "rail1", 0), draws.Of("rail_fit", 0, "rail1", 1));
  EXPECT_NE(draws.Of("rail_fit", 0, "rail1"), Draws(t, 8, {}, false).Of("rail_fit", 0, "rail1"));
  // A corrected or left-out row is never drawn.
  EXPECT_EQ(draws.Of("rover_stop_along", 0, "bay"), 0.0);
  EXPECT_EQ(draws.Of("dust_packaging", 0, "bay"), 0.0);
}

TEST(FaultTable, ZeroAndScaleTouchOnlyWhatTheySay) {
  const FaultTables t = Tables();
  const Draws plain(t, 1, {}, false);
  const Draws zero(t, 1, {}, true);
  const Draws twice(t, 1, {{"rail_fit", 2.0}}, false);
  const std::map<std::string, std::string> inst = {{"operation", "rail3"}, {"arm_bay", "rail_arm_0"}};
  for (const auto& [id, v] : zero.Terms("outcome:rail_xy", 0, inst, 1)) EXPECT_EQ(v, 0.0) << id;
  const auto a = plain.Terms("outcome:rail_xy", 0, inst, 1);
  const auto b = twice.Terms("outcome:rail_xy", 0, inst, 1);
  ASSERT_EQ(a.size(), b.size());
  ASSERT_GE(a.size(), 5u);
  for (size_t i = 0; i < a.size(); ++i) {
    EXPECT_EQ(b[i].second, a[i].first == "rail_fit" ? 2.0 * a[i].second : a[i].second) << a[i].first;
  }
}

// Task 419: the site's gust under its limit, wet glass a share of bays, and a
// row fixed for a case.
TEST(FaultTable, GustWetGlassAndFixedRows) {
  const FaultTables t = Tables();
  for (const char* id : {"wind_gust", "wind_direction", "glass_wet", "cup_friction_wet", "tube_bow"}) {
    ASSERT_NE(t.Row(id), nullptr) << id;
  }
  for (const char* id : {"cup_force", "cups_long", "cups_short", "cup_friction_dry", "cup_friction_wet",
                         "wind_height_factor", "wind_cn_broadside", "tube_bow_length"}) {
    EXPECT_NE(t.Capture(id), nullptr) << id;
  }
  EXPECT_EQ(t.Row("wind_gust")->distribution, "weibull");
  const Draws draws(t, 3, {}, false);
  const Draws twice(t, 3, {{"wind_gust", 2.0}, {"glass_wet", 2.0}}, false);
  int over10 = 0, wet = 0, wet_twice = 0;
  const int n = 2000;
  for (int bay = 0; bay < n; ++bay) {
    const double g = draws.Of("wind_gust", bay, "take0");
    EXPECT_GE(g, 0.0);
    EXPECT_LE(g, 12.0);
    EXPECT_EQ(twice.Of("wind_gust", bay, "take0"), 2.0 * g);
    if (g > 10.0) ++over10;
    const double w = draws.Of("glass_wet", bay, "bay");
    EXPECT_TRUE(w == 0.0 || w == 1.0);
    wet += w > 0.5 ? 1 : 0;
    wet_twice += twice.Of("glass_wet", bay, "bay") > 0.5 ? 1 : 0;
  }
  // The site's hours under 12 m/s: (7.9 % - ... ) about 10 % of them over 10 m/s.
  EXPECT_NEAR(over10 / static_cast<double>(n), 0.104, 0.025);
  // glass_wet's share (task 471: 0.1214 from ERA5) and twice it.
  EXPECT_NEAR(wet / static_cast<double>(n), t.Row("glass_wet")->spread, 0.025);
  EXPECT_NEAR(t.Row("glass_wet")->spread, 0.1214, 1e-9);
  EXPECT_NEAR(wet_twice / static_cast<double>(n), 2.0 * t.Row("glass_wet")->spread, 0.03);
  const Draws fixed(t, 3, {}, false, {{"wind_gust", 15.0}, {"tube_bow", 22.1}});
  EXPECT_EQ(fixed.Of("wind_gust", 5, "take2"), 15.0);
  EXPECT_EQ(fixed.Of("tube_bow", 5, "tube"), 22.1);
  // A direction drawn beside a fixed row is still drawn.
  EXPECT_EQ(fixed.Uniform("tube_bow", 5, "tube", 1), draws.Uniform("tube_bow", 5, "tube", 1));
  EXPECT_LE(std::abs(draws.Uniform("tube_bow", 5, "tube", 1)), 1.0);
}

// Task 484: a gripper's own cups take the place of captures.csv's; without
// them the captures' 16 SAB 100 are used, as before.
TEST(FaultTable, TheGrippersOwnCupsComeBeforeTheCaptures) {
  const FaultTables t = Tables();
  const Draws draws(t, 1, {}, false);
  std::vector<std::pair<std::string, double>> used;
  PhysicsOptions table;
  WindAndCups(draws, 0, "take0", nullptr, &table, &used);
  ASSERT_EQ(table.cups.size(), 16u);
  EXPECT_EQ(table.cup_force_n, t.Capture("cup_force")->value);
  Tool gripper;
  gripper.cups_along = 4;
  gripper.cups_across = 4;
  gripper.cup_pitch_along_m = 0.297;
  gripper.cup_pitch_across_m = 0.112;
  gripper.cup_force_n = 412.0;
  PhysicsOptions own;
  WindAndCups(draws, 0, "take0", &gripper, &own, &used);
  ASSERT_EQ(own.cups.size(), 16u);
  EXPECT_EQ(own.cup_force_n, 412.0);
  double most_across = 0.0, most_along = 0.0;
  for (const auto& c : own.cups) {
    most_along = std::max(most_along, std::abs(c[0]));
    most_across = std::max(most_across, std::abs(c[1]));
  }
  EXPECT_NEAR(most_along, 1.5 * 0.297, 1e-12);
  EXPECT_NEAR(most_across, 1.5 * 0.112, 1e-12);
  EXPECT_EQ(own.grip_window_s, table.grip_window_s);
}

TEST(FaultTable, CsvQuotes) {
  std::string error;
  const auto r = ParseCsv("a,\"b, \"\"c\"\"\"\nd,e\n", &error);
  ASSERT_TRUE(r.has_value());
  ASSERT_EQ(r->size(), 2u);
  EXPECT_EQ((*r)[0][1], "b, \"c\"");
  EXPECT_FALSE(ParseCsv("a,\"b\n", &error).has_value());
}

// Task 490: the count's pallets are held as their layout docks them unless
// told otherwise ("layout", the default); a pallet without a dock has none.
TEST(FaultTable, ThePalletHoldComesFromTheLayoutsDock) {
  StackHold h;
  std::string error;
  ASSERT_TRUE(ParsePalletHold("layout", &h, &error)) << error;
  EXPECT_TRUE(h.from_layout);
  EXPECT_EQ(FaultCountOptions().pallet_hold, "layout");
  Pallet p;
  EXPECT_EQ(LayoutHold(p).name, "none");
  EXPECT_FALSE(LayoutHold(p).backstop);
  EXPECT_EQ(LayoutHold(p).back_tilt_deg, 0.0);
  p.dock = PalletDock{};
  p.dock->lean_deg = 15.0;
  p.dock->plate_m = 1.134;
  const StackHold d = LayoutHold(p);
  EXPECT_TRUE(d.backstop);
  EXPECT_EQ(d.back_tilt_deg, 15.0);
  EXPECT_EQ(d.backstop_m, 1.134);
  EXPECT_EQ(d.name, "backstop:15,plate:1.134");
  ASSERT_TRUE(ParsePalletHold("none", &h, &error));
  EXPECT_FALSE(h.from_layout);
}

}  // namespace
}  // namespace cell::layout
