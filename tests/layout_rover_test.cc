// Base "rover_lane" (src/layout_rover.h): the committed rover layout is read
// with the rover giving the holder, the ways and the transfer time; a
// malformed rover, lane or staging is refused naming the field; and each
// new row (src/layout_rover_rows.h, the hold row "angle pin" on this base)
// passes on the layout and fails when its figure is pushed past its limit.
// Only the kinds each test needs are made.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "src/layout.h"
#include "src/layout_check.h"
#include "src/layout_model.h"
#include "src/layout_rover.h"
#include "src/layout_rover_rows.h"

namespace cell::layout {
namespace {

const char* kRover = "rover_cell_first";

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "layouts";
}

Layout LoadRover() {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Dir() + "/" + kRover + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

std::string Text() {
  std::ifstream in(Dir() + "/" + kRover + ".json");
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// Loads the layout's text with `from` replaced by `to` (once); returns the
// error, empty when it loads.
std::string LoadEdited(const std::string& from, const std::string& to) {
  std::string text = Text();
  const size_t at = text.find(from);
  EXPECT_NE(at, std::string::npos) << from;
  if (at != std::string::npos) text.replace(at, from.size(), to);
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path =
      std::string(tmp != nullptr ? tmp : "/tmp") + "/" + kRover + ".json";
  std::ofstream(path) << text;
  std::string error;
  const std::optional<Layout> l = LoadLayout(path, &error);
  return l ? std::string() : error;
}

CheckReport Checked(const Layout& layout, std::vector<std::string> checks) {
  CheckOptions options;
  options.checks = std::move(checks);
  return CheckLayout(layout, ModelPaths::FromEnvironment(), options);
}

const CheckRow* Find(const std::vector<CheckRow>& rows, const std::string& check,
                     const std::string& item) {
  for (const CheckRow& r : rows) {
    if (r.check == check && r.item == item) return &r;
  }
  return nullptr;
}

TEST(RoverLane, ReadsTheLayout) {
  const Layout l = LoadRover();
  ASSERT_TRUE(l.rover.has_value());
  EXPECT_EQ(l.base, "rover_lane");
  EXPECT_TRUE(OnRoverLane(l));
  EXPECT_TRUE(OnTwoPlatforms(l));
  EXPECT_TRUE(OnFlatRacks(l));
  const Rover& r = *l.rover;
  // Every figure, each with a basis and a source; a provisional one names
  // run 088's proposal.
  ASSERT_EQ(r.figures.size(), RoverFigureNames().size());
  for (const auto& [name, f] : r.figures) {
    EXPECT_FALSE(f.basis.empty()) << name;
    EXPECT_FALSE(f.source.empty()) << name;
    if (f.basis.rfind("provisional", 0) == 0) {
      EXPECT_NE(f.basis.find("088"), std::string::npos) << name;
    }
  }
  // The lane is the gap; the rover is the holder, on no platform.
  EXPECT_DOUBLE_EQ(l.two_flat_racks.gap_m, l.lane.width_m);
  EXPECT_DOUBLE_EQ(l.two_flat_racks.gap_lo_m, l.lane.width_lo_m);
  ASSERT_EQ(l.holder.grips.size(), 2u);
  EXPECT_EQ(l.holder.grips[0].hold, 3);
  EXPECT_EQ(l.holder.grips[1].hold, 7);
  EXPECT_EQ(l.holder.angle_pin_hold, 3);
  EXPECT_FALSE(l.holder.travels_inside);
  EXPECT_TRUE(l.holder.rack.empty());
  EXPECT_DOUBLE_EQ(l.holder.resists_nm, RoverValue(r, "resists_nm"));
  EXPECT_DOUBLE_EQ(l.holder.clamp_s, RoverValue(r, "align_s"));
  const std::vector<Box> boxes = RoverBoxes(r, l.tube);
  ASSERT_EQ(l.holder.boxes.size(), boxes.size());
  EXPECT_EQ(boxes.size(), 9u);  // Body, and a mast, saddle, two cheeks a grip.
  EXPECT_EQ(boxes[0].name, "rover_body");
  // The ways and the transfer are the rover's moves.
  std::vector<double> offsets;
  for (const Stage& s : StagesOf(l)) offsets.push_back(s.tube_offset_m);
  const RoverMoves m = RoverMovesOf(r, offsets);
  EXPECT_DOUBLE_EQ(l.tube_in.time_s, m.tube_in_s);
  EXPECT_DOUBLE_EQ(l.bay_out.time_s, m.bay_out_s);
  ASSERT_TRUE(l.staging.has_value());
  EXPECT_DOUBLE_EQ(l.staging->transfer_s, m.transfer_s);
  // One rover: the tube in starts with the drive back from the last bay.
  EXPECT_GT(m.back_m, 0.0);
  EXPECT_GT(l.tube_in.time_s, m.back_s + RoverValue(r, "grip_close_s"));
  for (const Stage& s : StagesOf(l)) {
    ASSERT_EQ(s.grips.size(), 2u);
    EXPECT_EQ(s.angle_pin_by, "holder");
  }
  // The rover drives the tube: at a stage its boxes move with the tube.
  const Stage last = StagesOf(l).back();
  const Layout at = AtStage(l, last);
  EXPECT_NEAR(at.holder.boxes[0].pos[1] - l.holder.boxes[0].pos[1],
              last.tube_offset_m, 1e-12);
  const Layout moved = MovedRover(l, 0.02, -0.03);
  EXPECT_NEAR(moved.tube.axis_x - l.tube.axis_x, 0.02, 1e-12);
  EXPECT_NEAR(moved.holder.boxes[3].pos[1] - l.holder.boxes[3].pos[1], -0.03, 1e-12);
  // Rack b moved leaves the rover where it is.
  const Layout b = MovedRackB(l, 0.02, 0.02);
  EXPECT_DOUBLE_EQ(b.holder.boxes[0].pos[0], l.holder.boxes[0].pos[0]);
}

TEST(RoverLane, DriveSeconds) {
  EXPECT_DOUBLE_EQ(DriveSeconds(0.0, 1.0, 0.5), 0.0);
  EXPECT_DOUBLE_EQ(DriveSeconds(4.0, 1.0, 0.5), 4.0 + 2.0);  // Top speed reached.
  EXPECT_DOUBLE_EQ(DriveSeconds(1.0, 1.0, 0.5), 2.0 * std::sqrt(2.0));  // Not.
}

TEST(RoverLane, RefusesMalformed) {
  struct Case {
    std::string from, to, error;
  };
  const std::vector<Case> cases = {
      {"\"rover\": {", "\"holder\": {}, \"rover\": {", "holder: unknown field"},
      {"\"rover\": {", "\"tube_in\": {}, \"rover\": {", "tube_in: unknown field"},
      {"\"rover\": {", "\"two_flat_racks\": {}, \"rover\": {",
       "two_flat_racks: unknown field"},
      {"\"rover\": {", "\"roverx\": {", "rover: missing field"},
      {"\"width_lo_m\": 1.475", "\"width_lo_m\": 1.6", "rover_lane.width_m"},
      {"\"width_m\": {", "\"widthx_m\": {", "rover.figures.widthx_m: unknown field"},
      {"\"value\": 450.0", "\"value\": -1.0",
       "rover.figures.payload_kg.value: must be above zero"},
      {"\"basis\": \"provisional: run 088's proposal, row 6",
       "\"basis\": \"guessed, row 6", "rover.figures.payload_kg.basis"},
      {"\"value\": 4.8", "\"value\": 4.0", "shorter than the spread of its masts"},
      {"\"grips\": [3, 7]", "\"grips\": [3, 11]", "rover.grips[1]"},
      {"\"grips\": [3, 7]", "\"grips\": [3, 3]", "bay_hold_3 twice"},
      {"\"angle_pin_hold\": 3", "\"angle_pin_hold\": 5",
       "rover.angle_pin_hold"},
      {"\"grip_length_m\": 0.3", "\"grip_length_m\": 0.0",
       "rover.grip_length_m"},
      {"\"tube_in_path\": [[0.0, 5.75, 0.0], [0.0, 0.0, 0.0]]",
       "\"tube_in_path\": [[0.0, 5.75, 0.0], [0.0, 0.1, 0.0]]",
       "rover.tube_in_path: does not end at [0, 0, 0]"},
      {"\"bay_out_path\": [[0.0, 0.0, 0.0],", "\"bay_out_path\": [[0.0, 0.2, 0.0],",
       "rover.bay_out_path: does not start at [0, 0, 0]"},
      {"\"bay_out_path\": [[0.0, 0.0, 0.0], [0.0, -5.75, 0.0]]",
       "\"bay_out_path\": [[0.0, 0.0, 0.0]]", "at least two points"},
      {"\"stages\": [", "\"transfer_s\": 30.0, \"stages\": [",
       "staging.transfer_s: unknown field"},
      {"\"name\": \"1\",", "\"name\": \"1\", \"grips\": [],",
       "staging.stages[0].grips: unknown field"},
  };
  for (const Case& c : cases) {
    const std::string error = LoadEdited(c.from, c.to);
    EXPECT_NE(error.find(c.error), std::string::npos)
        << c.to << " gave \"" << error << "\", wanted \"" << c.error << "\"";
  }
  EXPECT_EQ(LoadEdited("\"rover\": {", "\"rover\": {"), "");
}

TEST(RoverLane, RoverRowsPassAndFail) {
  const Layout l = LoadRover();
  const std::vector<CheckRow> ok = RoverRows(l, l.margins.clearance_m);
  for (const char* item : {"lane", "payload", "tube axis height", "deck below the tube"}) {
    const CheckRow* r = Find(ok, "rover", item);
    ASSERT_NE(r, nullptr) << item;
    EXPECT_TRUE(r->pass) << item << ": " << r->detail;
  }
  EXPECT_NEAR(Find(ok, "rover", "payload")->figure, 410.3, 0.05);
  auto fails = [&](Layout bad, const char* item) {
    const CheckRow* r = Find(RoverRows(bad, bad.margins.clearance_m), "rover", item);
    ASSERT_NE(r, nullptr) << item;
    EXPECT_FALSE(r->pass) << item << ": " << r->detail;
  };
  Layout narrow = l;
  narrow.lane.width_lo_m = 1.2;
  fails(narrow, "lane");
  Layout weak = l;
  weak.rover->figures["payload_kg"].value = 400.0;
  fails(weak, "payload");
  Layout high = l;
  high.tube.axis_z = RoverValue(*l.rover, "tube_axis_max_m") + 0.01;
  fails(high, "tube axis height");
  Layout tall = l;
  tall.rover->figures["height_m"].value = l.tube.axis_z - 0.3;
  fails(tall, "deck below the tube");
  // On other bases there are none.
  Layout other = l;
  other.base = "two_flat_racks";
  EXPECT_TRUE(RoverRows(other, 0.015).empty());
}

TEST(RoverLane, AnglePinIsTheRoversRollLock) {
  Layout l = LoadRover();
  const CheckReport ok = Checked(l, {"hold"});
  int pins = 0;
  for (const CheckRow& r : ok.rows) {
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    if (r.item.find(": angle pin") != std::string::npos && r.item.find("bay_hold") == std::string::npos) {
      ++pins;
      EXPECT_NE(r.detail.find("roll lock"), std::string::npos);
    }
  }
  EXPECT_EQ(pins, 3);  // One a stage.
  for (Stage& s : l.staging->stages) s.angle_pin_hold = 5;  // No cradle there.
  const CheckReport bad = Checked(l, {"hold"});
  EXPECT_FALSE(bad.pass);
  const CheckRow* r = Find(bad.rows, "hold", "stage 1: angle pin");
  ASSERT_NE(r, nullptr);
  EXPECT_FALSE(r->pass);
}

TEST(RoverLane, WaysAreTheRoversMoves) {
  const Layout l = LoadRover();
  const CheckReport ok = Checked(l, {"ways"});
  for (const char* item :
       {"tube in", "stage 1: rover at rest", "stage 1 to 2", "stage 2: rover at rest",
        "stage 2 to 3", "stage 3: rover at rest", "bay out", "rover back",
        "stage 1: tube at rest"}) {
    const CheckRow* r = Find(ok.rows, "ways", item);
    ASSERT_NE(r, nullptr) << item;
    EXPECT_TRUE(r->pass) << item << ": " << r->detail;
  }
  // A rover too wide for the lane: its body into the platforms.
  Layout wide = l;
  wide.rover->figures["width_m"].value = 1.8;
  wide.holder.boxes = RoverBoxes(*wide.rover, wide.tube);
  const CheckReport bad = Checked(wide, {"ways"});
  for (const char* item : {"tube in", "stage 1: rover at rest", "bay out", "rover back"}) {
    const CheckRow* r = Find(bad.rows, "ways", item);
    ASSERT_NE(r, nullptr) << item;
    EXPECT_FALSE(r->pass) << item << ": " << r->detail;
    EXPECT_NE(r->detail.find("rover_body"), std::string::npos) << r->detail;
  }
  EXPECT_FALSE(Find(RoverRows(wide, 0.015), "rover", "lane")->pass);
}

TEST(RoverLane, PositionErrorVariantsPassAndFail) {
  // Across only, so that two variants run.
  Layout l = LoadRover();
  l.rover->figures["position_error_along_m"].value = 0.0;
  const CheckReport ok = Checked(l, {"rover"});
  const double e = RoverValue(*l.rover, "position_error_across_m");
  ASSERT_GT(e, 0.0);
  int variants = 0;
  for (const CheckRow& r : ok.rows) {
    EXPECT_EQ(r.check, "rover");
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    variants += r.item.rfind("across", 0) == 0;
  }
  EXPECT_EQ(variants, 2);
  EXPECT_EQ(ok.rows.size(), 6u);
  // Moved 0.3 m across, the tube is out of the arms' clearances.
  l.rover->figures["position_error_across_m"].value = 0.3;
  const CheckReport bad = Checked(l, {"rover"});
  const CheckRow* r = Find(bad.rows, "rover", "across +300 mm");
  ASSERT_NE(r, nullptr);
  EXPECT_FALSE(r->pass) << r->detail;
  EXPECT_FALSE(Find(bad.rows, "rover", "across -300 mm")->pass);
  EXPECT_FALSE(Find(bad.rows, "rover", "lane")->pass);
}

}  // namespace
}  // namespace cell::layout
