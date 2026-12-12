// The rover beneath the modules on main (run 173, rover_cell_v6 from runs
// 163 and 166's rover_cell_r1h): the heading error in the checker's rover
// rows and variants (layout/layout_rover_rows.h), and a second rover in the
// time model (layout/layout_rover.h, "Two rovers"; layout/layout_bays.h,
// NextTubeStart). No MuJoCo: the rows and times here are arithmetic.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_rover.h"
#include "layout/layout_rover_rows.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

std::string Text(const std::string& name) {
  std::ifstream in(Dir() + "/" + name + ".json");
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// The layout `name` with each {from, to} replaced once; the error goes to
// `error` (empty when it loads).
std::optional<Layout> Edited(const std::string& name,
                             const std::vector<std::pair<std::string, std::string>>& edits,
                             std::string* error) {
  std::string text = Text(name);
  for (const auto& [from, to] : edits) {
    const size_t at = text.find(from);
    EXPECT_NE(at, std::string::npos) << from;
    if (at != std::string::npos) text.replace(at, from.size(), to);
  }
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/" + name + ".json";
  std::ofstream(path) << text;
  return LoadLayout(path, error);
}

Layout Named(const std::string& name) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(l.has_value()) << error;
  return l.value_or(Layout{});
}

const CheckRow* Find(const std::vector<CheckRow>& rows, const std::string& item) {
  for (const CheckRow& r : rows) {
    if (r.check == "rover" && r.item == item) return &r;
  }
  return nullptr;
}

constexpr double kPi = 3.14159265358979323846;
constexpr char kOne[] = "rover_cell_v6";
constexpr char kTwo[] = "rover_cell_v6_two";

// ------------------------------------------------------------- the heading

TEST(Heading, CheckedOnlyOnTheBodyFormUnderC16) {
  EXPECT_TRUE(HeadingChecked(Named(kOne)));
  EXPECT_FALSE(HeadingChecked(Named("rover_cell_v5_c16")));  // The portal.
  EXPECT_FALSE(HeadingChecked(Named("rover_cell_first")));   // 15 mm everywhere.
  EXPECT_FALSE(HeadingChecked(Named("rover_cell_r1h")));     // As run 166 left it.
}

// r1h's lane (1.841 m) holds the turned body 0.050 m or more from both
// platforms; r1's 1.750 m, which counted the across error alone, passes the
// lane row and fails the heading row (run 166: 0.0047 m to platform b).
TEST(Heading, ALaneThatLeavesOutTheHeadingFails) {
  const Layout l = Named(kOne);
  const std::vector<CheckRow> rows = RoverRows(l, l.margins.clearance_m);
  const CheckRow* lane = Find(rows, "lane");
  const CheckRow* heading = Find(rows, "lane, heading");
  ASSERT_NE(lane, nullptr);
  ASSERT_NE(heading, nullptr);
  EXPECT_TRUE(heading->pass) << heading->detail;
  EXPECT_LT(heading->figure, lane->figure);
  // The body's corners: (W cos h + L sin h - W) / 2 a side.
  const double h = 1.0 * kPi / 180.0;
  EXPECT_NEAR(lane->figure - heading->figure,
              (1.40 * std::cos(h) + 5.20 * std::sin(h) - 1.40) / 2.0, 1e-9);

  std::string error;
  const std::optional<Layout> narrow = Edited(kOne,
                                              {{"\"width_m\": 1.841", "\"width_m\": 1.75"},
                                               {"\"width_lo_m\": 1.816", "\"width_lo_m\": 1.725"},
                                               {"\"width_hi_m\": 1.866", "\"width_hi_m\": 1.775"}},
                                              &error);
  ASSERT_TRUE(narrow.has_value()) << error;
  const std::vector<CheckRow> r1 = RoverRows(*narrow, narrow->margins.clearance_m);
  ASSERT_NE(Find(r1, "lane"), nullptr);
  ASSERT_NE(Find(r1, "lane, heading"), nullptr);
  EXPECT_TRUE(Find(r1, "lane")->pass) << Find(r1, "lane")->detail;
  EXPECT_FALSE(Find(r1, "lane, heading")->pass) << Find(r1, "lane, heading")->detail;
  EXPECT_NEAR(Find(r1, "lane, heading")->figure, 0.0047, 0.0005);
}

// The variants: the across and along ends as before, then the heading
// alone with every kind and at the ends of the across error with the ways.
TEST(Heading, VariantsTurnTheRover) {
  const std::vector<GapVariant> v = RoverVariants(Named(kOne));
  int alone = 0, corners = 0;
  for (const GapVariant& g : v) {
    if (g.item.rfind("heading", 0) != 0) {
      EXPECT_EQ(g.yaw, 0.0) << g.item;
      continue;
    }
    EXPECT_NEAR(std::abs(g.yaw), kPi / 180.0, 1e-12) << g.item;
    if (g.kinds.empty()) {
      ++alone;
      EXPECT_EQ(g.dx, 0.0);
    } else {
      ++corners;
      EXPECT_EQ(g.kinds, std::vector<std::string>{"ways"});
      EXPECT_NEAR(std::abs(g.dx), 0.10, 1e-12);
    }
  }
  EXPECT_EQ(alone, 2);
  EXPECT_EQ(corners, 4);
  for (const GapVariant& g : RoverVariants(Named("rover_cell_r1h"))) {
    EXPECT_EQ(g.item.rfind("heading", 0), std::string::npos) << g.item;
  }
}

// MovedRover turns the bay about the body's centre: a point of the bay at
// the centre stays, one a metre along the tube from it moves sin h across.
// At no yaw every point is where it was, bit for bit.
TEST(Heading, MovedRoverTurnsTheBayAboutTheBody) {
  const Layout l = Named(kOne);
  const double h = 1.0 * kPi / 180.0;
  const Layout t = MovedRover(l, 0.0, 0.0, h);
  const Layout same = MovedRover(l, 0.0, 0.0, 0.0);
  const Eigen::Vector3d c(0.0, t.tube.yaw_centre_y, 0.0);
  EXPECT_NEAR((BayPoint(t, c) - BayPoint(l, c)).norm(), 0.0, 1e-12);
  const Eigen::Vector3d p = c + Eigen::Vector3d(0.0, 1.0, 0.0);
  EXPECT_NEAR(BayPoint(t, p).x() - BayPoint(l, p).x(), -std::sin(h), 1e-12);
  EXPECT_EQ(BayPoint(same, p), BayPoint(l, p));
}

// ------------------------------------------------------------- two rovers

TEST(TwoRovers, ReadAndRefused) {
  EXPECT_FALSE(TwoRovers(Named(kOne)));
  EXPECT_TRUE(TwoRovers(Named(kTwo)));
  std::string error;
  EXPECT_FALSE(Edited(kTwo, {{"\"count\": 2", "\"count\": 3"}}, &error).has_value());
  EXPECT_NE(error.find("rovers.count"), std::string::npos) << error;
  EXPECT_FALSE(Edited(kTwo, {{"\"count\": 2,", "\"count\": 2, \"speed\": 1,"}}, &error));
  EXPECT_NE(error.find("rovers"), std::string::npos) << error;
}

// The exchange: from bay b's bay_out start to bay b+1's clamp end.
double Exchange(const Layout& l) {
  BayEvent out;
  out.t0 = 100.0;
  out.t1 = 100.0 + l.bay_out.time_s;
  return NextTubeStart(l, out) + l.tube_in.time_s + l.holder.clamp_s - out.t0;
}

// Run 163's derivation (docs/rover-cell-r1/bound_r1.py, case (b), from
// the layout's figures: 3.0 m/s and 2.0 m/s^2 on the cell floor,
// interfaces/rover_envelope.json's speed_cell and accel_cell; grip, release
// and align 5 s each, ours; 5.75 m paths; stages at 0 and -5.72 m): the
// second rover follows the bay out on the same profile, so the exchange is
// the 5.75 m in (5.75 / 3 + 3 / 2 = 3.4167 s) and the align, 8.417 s
// (bound_r1.out: "two: 13.417 / 8.417 / 3.417"). With one rover it is the
// bay out with its release, the drive back empty 5.75 + 5.72 + 5.75 =
// 17.22 m (17.22 / 3 + 1.5 = 7.24 s), the grip, the way in and the align:
// it shortens by release + back + grip + way in = 20.657 s.
TEST(TwoRovers, TheExchangeShortensByTheDerivation) {
  constexpr double kTolerance = 0.001;  // s; the derivation's own rounding.
  const double path = 5.75 / 3.0 + 3.0 / 2.0;
  const double back = 17.22 / 3.0 + 3.0 / 2.0;
  const Layout one = Named(kOne), two = Named(kTwo);
  EXPECT_NEAR(Exchange(two), 8.417, kTolerance);
  EXPECT_NEAR(Exchange(two), path + 5.0, 1e-9);
  EXPECT_NEAR(Exchange(one) - Exchange(two), 5.0 + back + 5.0 + path, 1e-9);
  EXPECT_NEAR(Exchange(one) - Exchange(two), 20.657, kTolerance);
  // The ways: no drive back, no grip, no release.
  EXPECT_NEAR(two.tube_in.time_s, path, 1e-9);
  EXPECT_NEAR(two.bay_out.time_s, path, 1e-9);
  EXPECT_NEAR(one.tube_in.time_s, back + 5.0 + path, 1e-9);
}

// JoinBays with NextTubeStart puts bay 1's tube in with bay 0's bay out and
// its clamp's end the exchange after the bay out's start.
TEST(TwoRovers, JoinedBaysFollowIn) {
  for (const char* name : {kOne, kTwo}) {
    const Layout l = Named(name);
    Plan p;
    p.complete = true;
    const double in = l.tube_in.time_s, clamp = l.holder.clamp_s;
    p.events = {{"tube_in", 1, 0.0, in},
                {"clamp", 1, in, in + clamp},
                {"bay_out", 1, 200.0, 200.0 + l.bay_out.time_s}};
    const Plan j = JoinBays({p, p}, 1, [&](const BayEvent& out) { return NextTubeStart(l, out); });
    double out0 = -1.0, clamp1 = -1.0, in1 = -1.0;
    for (const BayEvent& e : j.events) {
      if (e.bay == 0 && e.kind == "bay_out") out0 = e.t0;
      if (e.bay == 1 && e.kind == "clamp") clamp1 = e.t1;
      if (e.bay == 1 && e.kind == "tube_in") in1 = e.t0;
    }
    EXPECT_NEAR(clamp1 - out0, Exchange(l), 1e-9) << name;
    EXPECT_NEAR(in1, TwoRovers(l) ? out0 : out0 + l.bay_out.time_s, 1e-9) << name;
  }
}

// The second rover's row: the next tube trails the bay going out by the
// derivation's 0.854 m all the way (equal paths, equal speeds), so the row
// passes at C16's 0.050 m; with one rover there is no such row.
TEST(TwoRovers, TheSecondRoverTrailsTheBay) {
  const Layout two = Named(kTwo);
  const CheckRow* r = Find(RoverRows(two, two.margins.clearance_m), "second rover");
  ASSERT_NE(r, nullptr);
  EXPECT_TRUE(r->pass) << r->detail;
  EXPECT_NEAR(r->figure, 0.854, 0.001) << r->detail;
  const Layout one = Named(kOne);
  EXPECT_EQ(Find(RoverRows(one, one.margins.clearance_m), "second rover"), nullptr);
}

}  // namespace
}  // namespace cell::layout
