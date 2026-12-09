// The rover's look (task 432); see viewer/rover_look.h.
#include "viewer/rover_look.h"

#include <algorithm>
#include <cmath>

namespace cell::rover_look {
namespace {

Shape Box(std::array<double, 3> half, std::array<double, 3> pos, Material material, Frame frame) {
  return {Kind::kBox, half, pos, 'z', material, frame};
}

}  // namespace

std::array<float, 4> ColourOf(Material material) {
  switch (material) {
    case Material::kBody:
      return {0.95f, 0.68f, 0.12f, 1.0f};
    case Material::kMast:
      return {0.28f, 0.33f, 0.42f, 1.0f};
    case Material::kCradle:
      return {0.15f, 0.15f, 0.17f, 1.0f};
    case Material::kTyre:
      return {0.08f, 0.08f, 0.08f, 1.0f};
    case Material::kHub:
      return {0.6f, 0.6f, 0.6f, 1.0f};
  }
  return {1.0f, 0.0f, 1.0f, 1.0f};
}

const char* NameOf(Material material) {
  switch (material) {
    case Material::kBody:
      return "rover";
    case Material::kMast:
      return "mast";
    case Material::kCradle:
      return "cradle";
    case Material::kTyre:
      return "tyre";
    case Material::kHub:
      return "hub";
  }
  return "";
}

std::array<double, 2> WheelReach(const Dims& dims) {
  // A wheel's plan is a 2R x 2w rectangle turned by the steer t: it reaches
  // R sin t + w cos t across, R cos t + w sin t along; the latter is largest
  // at tan t = w / R when that is within the lock.
  const double r = dims.wheel_radius, w = dims.wheel_half_width, lock = std::abs(dims.steer_lock);
  const double across = r * std::sin(lock) + w * std::cos(lock);
  const double along = std::atan2(w, r) <= lock ? std::hypot(r, w)
                                                : r * std::cos(lock) + w * std::sin(lock);
  return {std::max(across, w), along};
}

double InnerHalfWidthAtWheels(const Dims& dims) {
  return std::max(0.05, dims.track / 2.0 - WheelReach(dims)[0] - kWheelGap);
}

double MiddleHalfLength(const Dims& dims) {
  return std::max(0.10, dims.wheelbase / 2.0 - WheelReach(dims)[1] - kWheelGap);
}

std::vector<Shape> Wheels(const Dims& dims) {
  const double r = dims.wheel_radius, w = dims.wheel_half_width;
  std::vector<Shape> out;
  for (int a = -1; a <= 1; a += 2) {
    for (int b = -1; b <= 1; b += 2) {
      const double x = a * dims.track / 2.0, y = b * dims.wheelbase / 2.0;
      out.push_back({Kind::kCylinder, {r, w, 0.0}, {x, y, r}, 'x', Material::kTyre, Frame::kGround});
      out.push_back({Kind::kCylinder,
                     {0.45 * r, w, 0.0},
                     {x + a * 0.005, y, r},
                     'x',
                     Material::kHub,
                     Frame::kGround});
    }
  }
  return out;
}

std::vector<Shape> Chassis(const Dims& dims) {
  const double inner = InnerHalfWidthAtWheels(dims), middle = MiddleHalfLength(dims);
  const double half_w = dims.width / 2.0, half_l = dims.length / 2.0;
  const double lo = dims.body_bottom, hi = dims.body_top, z = (lo + hi) / 2.0, hz = (hi - lo) / 2.0;
  const double end_half = (half_l - middle) / 2.0, end_y = (half_l + middle) / 2.0;
  std::vector<Shape> out;
  // Full width between the axles; narrower beside the wheels.
  out.push_back(Box({half_w, middle, hz}, {0.0, 0.0, z}, Material::kBody, Frame::kBody));
  for (int b = -1; b <= 1; b += 2) {
    out.push_back(Box({inner, end_half, hz}, {0.0, b * end_y, z}, Material::kBody, Frame::kBody));
  }
  // An arch over each wheel, clear of its top, out to the chassis's width.
  const double arch_lo = std::max(lo, 2.0 * dims.wheel_radius + kWheelGap);
  if (hi - arch_lo > 0.02 && half_w > inner) {
    for (int a = -1; a <= 1; a += 2) {
      for (int b = -1; b <= 1; b += 2) {
        out.push_back(Box({(half_w - inner) / 2.0, end_half, (hi - arch_lo) / 2.0},
                          {a * (half_w + inner) / 2.0, b * end_y, (hi + arch_lo) / 2.0},
                          Material::kBody, Frame::kBody));
      }
    }
  }
  for (double y : dims.mast_y) {
    out.push_back(Box({0.12, 0.10, kMastFixedTop / 2.0}, {0.0, y, hi + kMastFixedTop / 2.0},
                      Material::kMast, Frame::kBody));
  }
  return out;
}

std::vector<Shape> Cradle(double tube_radius) {
  const double under = -tube_radius - 0.03;
  std::vector<Shape> out;
  out.push_back(Box({0.13, 0.15, 0.03}, {0.0, 0.0, under}, Material::kCradle, Frame::kCradle));
  for (int s = -1; s <= 1; s += 2) {
    out.push_back(Box({0.015, 0.15, 0.06}, {s * (tube_radius + 0.023), 0.0, -0.03},
                      Material::kCradle, Frame::kCradle));
  }
  out.push_back(Box({0.09, 0.08, kMastStage / 2.0}, {0.0, 0.0, under - 0.03 - kMastStage / 2.0},
                    Material::kMast, Frame::kCradle));
  return out;
}

std::vector<Shape> Rover(const Dims& dims, double tube_radius) {
  std::vector<Shape> out = Wheels(dims);
  for (const Shape& s : Chassis(dims)) out.push_back(s);
  for (size_t k = 0; k < dims.mast_y.size(); ++k) {
    for (const Shape& s : Cradle(tube_radius)) out.push_back(s);
  }
  return out;
}

}  // namespace cell::rover_look
