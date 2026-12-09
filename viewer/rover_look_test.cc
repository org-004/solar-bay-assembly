// Tests of the rover's look (viewer/rover_look.h, task 432): the field film's
// colours, the overall size equal to the scene's rover, and wheels at the
// corners that clear the chassis at every steer within the lock.
#include "viewer/rover_look.h"

#include <cmath>
#include <vector>

#include <gtest/gtest.h>

namespace cell::rover_look {
namespace {

constexpr double kPi = 3.14159265358979323846;

// The two scenes' rovers today: the field's (body 0.20-0.85 m) and the cell's
// (its checked box 0.70 m tall); both 1.40 x 5.20 m on the envelope's track,
// wheelbase and lock.
std::vector<Dims> Scenes() {
  Dims field;
  field.width = 1.40;
  field.length = 5.20;
  field.body_bottom = 0.20;
  field.body_top = 0.85;
  field.track = 1.10;
  field.wheelbase = 4.60;
  field.wheel_radius = kWheelRadius;
  field.wheel_half_width = kWheelHalfWidth;
  field.steer_lock = 35.0 * kPi / 180.0;
  field.mast_y = {-2.288, 2.288};
  Dims cell = field;
  cell.body_top = 0.70;
  return {field, cell};
}

TEST(RoverLook, ColoursAreTheFieldFilms) {
  const auto near = [](std::array<float, 4> a, std::array<float, 4> b) {
    for (int i = 0; i < 4; ++i) {
      if (std::abs(a[i] - b[i]) > 1e-6) return false;
    }
    return true;
  };
  EXPECT_TRUE(near(ColourOf(Material::kBody), {0.95f, 0.68f, 0.12f, 1.0f}));
  EXPECT_TRUE(near(ColourOf(Material::kMast), {0.28f, 0.33f, 0.42f, 1.0f}));
  EXPECT_TRUE(near(ColourOf(Material::kCradle), {0.15f, 0.15f, 0.17f, 1.0f}));
  EXPECT_TRUE(near(ColourOf(Material::kTyre), {0.08f, 0.08f, 0.08f, 1.0f}));
  EXPECT_TRUE(near(ColourOf(Material::kHub), {0.6f, 0.6f, 0.6f, 1.0f}));
  EXPECT_STREQ(NameOf(Material::kBody), "rover");
  EXPECT_STREQ(NameOf(Material::kMast), "mast");
}

TEST(RoverLook, OverallSizeIsTheScenesRover) {
  for (const Dims& d : Scenes()) {
    double x = 0.0, y = 0.0;
    std::vector<Shape> shapes = Wheels(d);
    for (const Shape& s : Chassis(d)) shapes.push_back(s);
    for (const Shape& s : shapes) {
      const double hx = s.kind == Kind::kBox ? s.size[0] : s.size[1];  // a wheel's axis is X
      const double hy = s.kind == Kind::kBox ? s.size[1] : s.size[0];
      x = std::max(x, std::abs(s.pos[0]) + hx);
      y = std::max(y, std::abs(s.pos[1]) + hy);
    }
    EXPECT_NEAR(2.0 * x, d.width, 1e-9);
    EXPECT_NEAR(2.0 * y, d.length, 1e-9);
  }
}

TEST(RoverLook, WheelsStandAtTheCornersBesideTheChassis) {
  for (const Dims& d : Scenes()) {
    const std::vector<Shape> wheels = Wheels(d);
    ASSERT_EQ(wheels.size(), 8u);
    for (const Shape& w : wheels) {
      if (w.material != Material::kTyre) continue;
      // Wholly outside the chassis's narrow part, and in its end beyond the middle.
      EXPECT_GT(std::abs(w.pos[0]) - w.size[1], InnerHalfWidthAtWheels(d));
      EXPECT_GT(std::abs(w.pos[1]) - w.size[0], MiddleHalfLength(d));
      EXPECT_NEAR(std::abs(w.pos[0]), d.track / 2.0, 1e-12);
      EXPECT_NEAR(std::abs(w.pos[1]), d.wheelbase / 2.0, 1e-12);
    }
  }
}

// A steered wheel's plan (a 2R x 2w rectangle turned by t about its centre)
// against an upright box's: the separating axes of the two rectangles.
bool PlansOverlap(const Shape& wheel, double t, const Shape& box) {
  const double c = std::cos(t), s = std::sin(t);
  const double r = wheel.size[0], w = wheel.size[1];
  const double dx = box.pos[0] - wheel.pos[0], dy = box.pos[1] - wheel.pos[1];
  const double bx = box.size[0], by = box.size[1];
  // The wheel's rolling direction is (-s, c), its axle (c, s).
  const double axes[4][2] = {{1, 0}, {0, 1}, {c, s}, {-s, c}};
  for (const auto& a : axes) {
    const double wheel_half = w * std::abs(a[0] * c + a[1] * s) + r * std::abs(-a[0] * s + a[1] * c);
    const double box_half = bx * std::abs(a[0]) + by * std::abs(a[1]);
    if (std::abs(dx * a[0] + dy * a[1]) >= wheel_half + box_half) return false;
  }
  return true;
}

TEST(RoverLook, AWheelAtItsLockClearsTheChassis) {
  for (const Dims& d : Scenes()) {
    const std::vector<Shape> chassis = Chassis(d);
    int boxes_below_wheel_top = 0;
    for (const Shape& wheel : Wheels(d)) {
      if (wheel.material != Material::kTyre) continue;
      for (const Shape& box : chassis) {
        if (box.material != Material::kBody) continue;
        const bool level = box.pos[2] - box.size[2] < 2.0 * wheel.size[0];
        if (!level) continue;  // an arch, over the wheel's top
        ++boxes_below_wheel_top;
        for (int k = -70; k <= 70; ++k) {
          const double t = d.steer_lock * k / 70.0;
          EXPECT_FALSE(PlansOverlap(wheel, t, box)) << "wheel at " << wheel.pos[0] << ", " << wheel.pos[1]
                                                    << " steered " << t << " rad";
        }
      }
    }
    EXPECT_EQ(boxes_below_wheel_top, 4 * 3);  // the middle and both ends, a wheel
  }
}

TEST(RoverLook, EveryMastHasAFixedAndAMovingStage) {
  const Dims d = Scenes()[0];
  int fixed = 0;
  for (const Shape& s : Chassis(d)) fixed += s.material == Material::kMast ? 1 : 0;
  EXPECT_EQ(fixed, 2);
  int moving = 0;
  for (const Shape& s : Cradle(0.062)) moving += s.material == Material::kMast ? 1 : 0;
  EXPECT_EQ(moving, 1);
  EXPECT_EQ(Rover(d, 0.062).size(), Wheels(d).size() + Chassis(d).size() + 2 * Cradle(0.062).size());
}

}  // namespace
}  // namespace cell::rover_look
