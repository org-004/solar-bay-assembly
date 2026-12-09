// The fault count's tables as physics/fault_table.h says (task 410): read,
// complete, and drawn the same way every time. No physics.

#include "physics/fault_table.h"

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
    if (r.what.find("Zivid 2+ M60") != std::string::npos) ++sensor;
    EXPECT_FALSE(r.source.empty()) << r.id;
  }
  EXPECT_GE(sensor, 4);
  EXPECT_NE(t.Capture("joint_along_7.0x9.0"), nullptr);
  EXPECT_NE(t.Capture("joint_along_7.1x13.5"), nullptr);
  EXPECT_NE(t.Capture("rivet_tip"), nullptr);
  // Every fault kind of R3 is counted or left out with what it would take.
  for (const char* kind : {"grip_failed", "grip_slip", "motor_clip", "collision", "clearance_c16",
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
  EXPECT_EQ(draws.Of("wind", 0, "bay"), 0.0);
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

TEST(FaultTable, CsvQuotes) {
  std::string error;
  const auto r = ParseCsv("a,\"b, \"\"c\"\"\"\nd,e\n", &error);
  ASSERT_TRUE(r.has_value());
  ASSERT_EQ(r->size(), 2u);
  EXPECT_EQ((*r)[0][1], "b, \"c\"");
  EXPECT_FALSE(ParseCsv("a,\"b\n", &error).has_value());
}

}  // namespace
}  // namespace cell::layout
