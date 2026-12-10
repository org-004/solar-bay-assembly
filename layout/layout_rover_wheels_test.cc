// The checked rover outline over its wheels (task 436): the chosen rover-cell (a line)
// layout and its 8-module twin hold, in the holder's boxes the checker checks,
// four wheel boxes read from the envelope (interfaces/rover_envelope.json), so
// that the outline is at least wheelbase + tyre outside diameter long and at
// each wheel reaches the tyre's top; the body box is the layout's own; a
// layout that writes a wheel figure is refused.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "interfaces/rover_envelope.h"
#include "layout/layout.h"
#include "layout/layout_rover.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

std::vector<std::string> ChosenPair() {
  std::string error;
  const std::optional<std::string> chosen = ChosenLayout(VersionsPath(), &error);
  EXPECT_TRUE(chosen.has_value()) << error;
  if (!chosen) return {};
  return {*chosen, *chosen + "_m8"};
}

Layout Load(const std::string& name) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(l.has_value()) << name << ": " << error;
  return l.value_or(Layout{});
}

// Whether a box covers the point (x, y) in plan, and its top.
bool Covers(const Box& b, double x, double y) {
  return std::abs(b.pos[0] - x) <= b.size[0] / 2.0 + 1e-9 &&
         std::abs(b.pos[1] - y) <= b.size[1] / 2.0 + 1e-9;
}

double TopAt(const std::vector<Box>& boxes, double x, double y) {
  double top = 0.0;
  for (const Box& b : boxes) {
    if (Covers(b, x, y)) top = std::max(top, b.pos[2] + b.size[2] / 2.0);
  }
  return top;
}

TEST(RoverWheels, OutlineIsTheEnvelopesWheels) {
  const interfaces::RoverEnvelope env = interfaces::RoverEnvelope::Load(BodyEnvelopePath());
  const double base = env.value("wheelbase"), track = env.value("track");
  const double d = env.value("tyre_outside_diameter");
  // Today's envelope: 4.60 + 0.728 = 5.328 m over the wheels.
  EXPECT_NEAR(base + d, 5.328, 1e-9);
  const std::vector<std::string> names = ChosenPair();
  ASSERT_EQ(names.size(), 2u);
  for (const std::string& name : names) {
    SCOPED_TRACE(name);
    const Layout l = Load(name);
    ASSERT_TRUE(l.rover.has_value());
    ASSERT_FALSE(IsPortal(*l.rover));
    EXPECT_TRUE(l.rover->wheels);  // a line's rover
    const std::vector<Box>& boxes = l.holder.boxes;
    const Box* body = nullptr;
    double lo = 1e9, hi = -1e9;
    int wheels = 0;
    for (const Box& b : boxes) {
      if (b.name == "rover_body") body = &b;
      if (b.name.rfind("rover_wheel_", 0) == 0) ++wheels;
      lo = std::min(lo, b.pos[1] - b.size[1] / 2.0);
      hi = std::max(hi, b.pos[1] + b.size[1] / 2.0);
    }
    ASSERT_NE(body, nullptr);
    EXPECT_EQ(wheels, 4);
    // The body box is the layout's: length, width and height as written.
    EXPECT_DOUBLE_EQ(body->size[0], RoverValue(*l.rover, "width_m"));
    EXPECT_DOUBLE_EQ(body->size[1], RoverValue(*l.rover, "length_m"));
    EXPECT_DOUBLE_EQ(body->size[2], RoverValue(*l.rover, "height_m"));
    // Not shorter than wheelbase + tyre outside diameter.
    EXPECT_GE(hi - lo, base + d - 1e-9);
    // At each wheel's centre and at its ends along, the outline is not lower
    // than the tyre's top (the centre) and is there (the ends).
    const double x0 = body->pos[0], y0 = body->pos[1];
    for (double along : {-1.0, 1.0}) {
      for (double across : {-1.0, 1.0}) {
        const double x = x0 + across * track / 2.0, y = y0 + along * base / 2.0;
        EXPECT_GE(TopAt(boxes, x, y), d - 1e-9) << along << " " << across;
        EXPECT_GT(TopAt(boxes, x, y + along * d / 2.0), 0.0) << along << " " << across;
      }
    }
  }
}

TEST(RoverWheels, AWheelFigureInTheLayoutIsRefused) {
  const std::vector<std::string> names = ChosenPair();
  ASSERT_FALSE(names.empty());
  std::ifstream in(Dir() + "/" + names[0] + ".json");
  std::stringstream s;
  s << in.rdbuf();
  std::string text = s.str();
  const std::string from = "\"figures\": {";
  const size_t at = text.find(from);
  ASSERT_NE(at, std::string::npos);
  text.replace(at, from.size(),
               from + "\"wheelbase_m\": {\"value\": 4.0, \"basis\": \"ours\", \"source\": \"x\"}, ");
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/wheels.json";
  std::ofstream(path) << text;
  std::string error;
  EXPECT_FALSE(LoadLayout(path, &error).has_value());
  EXPECT_NE(error.find("wheelbase_m: read from the rover's envelope"), std::string::npos) << error;
}

}  // namespace
}  // namespace cell::layout
