// The portal and the lane floor of base "rover_lane" (layout/layout_rover.h,
// "The portal" and "The lane floor"; run 115) on the committed
// rover_cell_v2: the portal's figures are the envelope's, read from
// interfaces/rover_envelope_105_portal.json (run 105's portal, superseded by
// run 145) and refused in the layout; its boxes are a
// portal (crossbeams beyond the bay's ends, legs and side members outside
// its inner width, C-arms from +X only, nothing over the bay or under the
// tube but the cradles); a thing on the lane floor travels on its platform
// moved by its shift and stays put when platform "b" moves; the transport
// rows pass with the shift and fail without it.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <numbers>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "interfaces/rover_envelope.h"
#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_rover.h"

namespace cell::layout {
namespace {

const char* kPortal = "rover_cell_v2";

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

Layout Load() {
  std::string error;
  const std::optional<Layout> l = LoadLayout(Dir() + "/" + kPortal + ".json", &error);
  EXPECT_TRUE(l.has_value()) << error;
  return l.value_or(Layout{});
}

// Loads the layout's text with `from` replaced by `to` (once); returns the
// error, empty when it loads.
std::string LoadEdited(const std::string& from, const std::string& to) {
  std::ifstream in(Dir() + "/" + kPortal + ".json");
  std::stringstream s;
  s << in.rdbuf();
  std::string text = s.str();
  const size_t at = text.find(from);
  EXPECT_NE(at, std::string::npos) << from;
  if (at != std::string::npos) text.replace(at, from.size(), to);
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path =
      std::string(tmp != nullptr ? tmp : "/tmp") + "/" + kPortal + ".json";
  std::ofstream(path) << text;
  std::string error;
  const std::optional<Layout> l = LoadLayout(path, &error);
  return l ? std::string() : error;
}

const ArmUse& Arm(const Layout& l, const std::string& name) {
  const ArmUse* a = FindArm(l, name);
  EXPECT_NE(a, nullptr) << name;
  static const ArmUse none;
  return a != nullptr ? *a : none;
}

TEST(Portal, FiguresAreTheEnvelopes) {
  const Layout l = Load();
  ASSERT_TRUE(l.rover.has_value());
  const Rover& r = *l.rover;
  EXPECT_TRUE(IsPortal(r));
  EXPECT_EQ(r.figures.size(), PortalFigureNames().size());
  const interfaces::RoverEnvelope env =
      interfaces::RoverEnvelope::Load(RoverEnvelopePath());
  for (const auto& [figure, field] : PortalEnvelopeFigures()) {
    const double want = figure == "rotation_max_deg"
                            ? env.value(field) * 180.0 / std::numbers::pi
                            : env.value(field);
    EXPECT_DOUBLE_EQ(RoverValue(r, figure), want) << figure;
  }
  // The rover's moves run at the envelope's cell speed.
  EXPECT_DOUBLE_EQ(RoverValue(r, "speed_bay_m_s"), env.value("speed_cell"));
}

TEST(Portal, RefusesAFigureTheEnvelopeGives) {
  const std::string from = "\"figures\": {";
  EXPECT_NE(LoadEdited(from, from + "\"width_m\": {\"value\": 3.5, \"basis\": "
                                    "\"ours\", \"source\": \"a copy\"},")
                .find("read from the portal's envelope (interfaces/rover_envelope_105_portal.json)"),
            std::string::npos);
  EXPECT_NE(LoadEdited("\"form\": \"portal\"", "\"form\": \"gantry\"").find("rover.form"),
            std::string::npos);
  EXPECT_NE(LoadEdited("\"crossbeam_depth_m\": {", "\"crossbeam_depth\": {")
                .find("crossbeam_depth"),
            std::string::npos);
  // A crossbeam so deep that it would stand over the bay.
  const std::string depth = "\"crossbeam_depth_m\": {\n        \"value\": 0.2";
  EXPECT_NE(LoadEdited(depth, "\"crossbeam_depth_m\": {\n        \"value\": 0.6")
                .find("over the bay"),
            std::string::npos);
}

TEST(Portal, BoxesAreAPortal) {
  const Layout l = Load();
  const Rover& r = *l.rover;
  const double outer = RoverValue(r, "width_m") / 2.0;
  const double inner = RoverValue(r, "inner_width_m") / 2.0;
  const double free = RoverValue(r, "free_height_m");
  const double bay_lo = l.tube.plain_end_y, bay_hi = bay_lo + bay::kBayLength;
  int crossbeams = 0, legs = 0, c_arms = 0;
  for (const Box& b : RoverBoxes(r, l.tube)) {
    const double x_lo = b.pos[0] - b.size[0] / 2.0, x_hi = b.pos[0] + b.size[0] / 2.0;
    const double y_lo = b.pos[1] - b.size[1] / 2.0, y_hi = b.pos[1] + b.size[1] / 2.0;
    const double z_lo = b.pos[2] - b.size[2] / 2.0;
    EXPECT_LE(x_hi, outer + 1e-9) << b.name;
    EXPECT_GE(x_lo, -outer - 1e-9) << b.name;
    if (b.name.rfind("portal_crossbeam", 0) == 0 || b.name.rfind("portal_leg", 0) == 0) {
      // Beyond the bay's ends.
      EXPECT_TRUE(y_hi <= bay_lo || y_lo >= bay_hi) << b.name;
      crossbeams += b.name.rfind("portal_crossbeam", 0) == 0;
      legs += b.name.rfind("portal_leg", 0) == 0;
      if (b.name.rfind("portal_crossbeam", 0) == 0) EXPECT_NEAR(z_lo, free, 1e-9);
    } else if (b.name.rfind("portal_c_arm", 0) == 0) {
      // From the +X side only, to the saddle's -X edge.
      ++c_arms;
      EXPECT_NEAR(x_hi, l.tube.axis_x + inner + kRoverMast, 1e-9) << b.name;
      EXPECT_NEAR(x_lo, l.tube.axis_x - kRoverSaddleWidth / 2.0, 1e-9) << b.name;
      EXPECT_LT(b.pos[2], l.tube.axis_z) << b.name;
    } else if (b.name.rfind("rover_", 0) == 0) {
      // The saddle and cheeks hold the tube from below.
      EXPECT_LT(z_lo, l.tube.axis_z) << b.name;
    } else {
      // Side members and C-arm posts stand outside the inner width, on +X
      // only for a post.
      EXPECT_GE(std::min(std::abs(x_lo), std::abs(x_hi)), inner - 1e-9) << b.name;
      if (b.name.rfind("portal_c_post", 0) == 0) EXPECT_GT(x_lo, 0.0) << b.name;
    }
  }
  EXPECT_EQ(crossbeams, 2);
  EXPECT_EQ(legs, 4);
  EXPECT_EQ(c_arms, static_cast<int>(r.grips.size()));
}

TEST(Portal, LaneFloorTravelsOnItsPlatform) {
  const Layout l = Load();
  const ArmUse& pin = Arm(l, "pin_arm_a");
  const ArmUse& bolt = Arm(l, "bolt_arm");
  ASSERT_TRUE(pin.lane_floor.has_value());
  ASSERT_TRUE(bolt.lane_floor.has_value());
  EXPECT_FALSE(Arm(l, "module_arm").lane_floor.has_value());
  const Layout t = InTransit(l);
  for (int k = 0; k < 3; ++k) {
    EXPECT_DOUBLE_EQ(Arm(t, "pin_arm_a").base_pos[k],
                     pin.base_pos[k] + pin.lane_floor->transit_shift_m[k]);
    EXPECT_DOUBLE_EQ(Arm(t, "bolt_arm").track->beam.pos[k],
                     bolt.track->beam.pos[k] + bolt.lane_floor->transit_shift_m[k]);
  }
  EXPECT_EQ(Arm(t, "module_arm").base_pos, Arm(l, "module_arm").base_pos);
  // Platform "b" moved: the module arm on it moves, the bolt arm on the
  // lane floor (which travels on "b") does not.
  const Layout m = MovedRackB(l, 0.02, 0.01);
  EXPECT_DOUBLE_EQ(Arm(m, "module_arm").base_pos[0], Arm(l, "module_arm").base_pos[0] + 0.02);
  EXPECT_EQ(Arm(m, "bolt_arm").base_pos, bolt.base_pos);
  // Refused off this base's things that travel: a stock outside.
  EXPECT_NE(LoadEdited("\"name\": \"rails\",",
                       "\"name\": \"rails\", \"lane_floor\": {\"transit_shift_m\": "
                       "[0, 0, 0], \"basis\": \"ours\"},")
                .find("lane_floor"),
            std::string::npos);
}

TEST(Portal, TransportRowsSeeTheShift) {
  CheckOptions options;
  options.checks = {"transport"};
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport ok = CheckLayout(Load(), paths, options);
  for (const CheckRow& row : ok.rows) EXPECT_TRUE(row.pass) << row.item << ": " << row.detail;
  Layout unshifted = Load();
  for (ArmUse& a : unshifted.arms) {
    if (a.lane_floor) a.lane_floor->transit_shift_m = {0.0, 0.0, 0.0};
  }
  const CheckReport bad = CheckLayout(unshifted, paths, options);
  int failing = 0;
  for (const CheckRow& row : bad.rows) failing += !row.pass;
  EXPECT_GT(failing, 0);
  bool gap = false;
  for (const CheckRow& row : bad.rows) {
    gap = gap || (row.item == "nothing spans the gap" && !row.pass);
  }
  EXPECT_TRUE(gap);
}

}  // namespace
}  // namespace cell::layout
