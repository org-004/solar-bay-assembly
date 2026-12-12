// The placement scene's geometry for the picture only; see placement_visual.h.
#include "field_placement/placement_visual.h"

#include <algorithm>
#include <array>
#include <cstdarg>
#include <cstdio>
#include <string>
#include <vector>

#include "field_placement/joint_model.h"
#include "field_placement/rover_machine.h"
#include "viewer/rover_look.h"

namespace cell::field_placement {
namespace {

// Neither contact nor mass: the picture's geometry is drawn and nothing else.
constexpr char kShown[] = "contype=\"0\" conaffinity=\"0\" mass=\"0\"";
constexpr double kShownTube = kTubeRadius + 0.0005;  // over the scene's own tube geoms
constexpr double kRailHalf[3] = {0.55, 0.03, 0.025};
constexpr double kModuleHalf[3] = {1.191, 0.567, 0.0175};

std::string Fmt(const char* format, ...) {
  va_list args;
  va_start(args, format);
  va_list copy;
  va_copy(copy, args);
  const int n = std::vsnprintf(nullptr, 0, format, copy);
  va_end(copy);
  std::vector<char> buffer(static_cast<size_t>(n) + 1);
  std::vsnprintf(buffer.data(), buffer.size(), format, args);
  va_end(args);
  return std::string(buffer.data(), static_cast<size_t>(n));
}

std::string Box(Vec3 centre, Vec3 half, const char* material) {
  return Fmt(
      "<geom type=\"box\" pos=\"%.5f %.5f %.5f\" size=\"%.5f %.5f %.5f\" material=\"%s\" %s/>\n",
      centre.x, centre.y, centre.z, half.x, half.y, half.z, material, kShown);
}

// A cylinder along the body's Y from y0 to y1 at height z.
std::string AlongY(double y0, double y1, double radius, double z, const char* material) {
  return Fmt(
      "<geom type=\"cylinder\" pos=\"0 %.5f %.5f\" size=\"%.5f %.5f\" zaxis=\"0 1 0\" "
      "material=\"%s\" %s/>\n",
      (y0 + y1) / 2.0, z, radius, (y1 - y0) / 2.0, material, kShown);
}

bool Within(double u, double lo, double hi) { return u >= lo - 1e-9 && u < hi - 1e-9; }

std::string LookXml(const std::vector<rover_look::Shape>& shapes) {
  std::string xml;
  for (const rover_look::Shape& s : shapes) {
    const char* axis = s.axis == 'x' ? " zaxis=\"1 0 0\"" : s.axis == 'y' ? " zaxis=\"0 1 0\"" : "";
    if (s.kind == rover_look::Kind::kCylinder) {
      xml += Fmt(
          "<geom type=\"cylinder\" pos=\"%.5f %.5f %.5f\" size=\"%.5f %.5f\"%s material=\"%s\" %s/>\n",
          s.pos[0], s.pos[1], s.pos[2], s.size[0], s.size[1], axis, rover_look::NameOf(s.material),
          kShown);
    } else {
      xml += Fmt(
          "<geom type=\"box\" pos=\"%.5f %.5f %.5f\" size=\"%.5f %.5f %.5f\"%s material=\"%s\" %s/>\n",
          s.pos[0], s.pos[1], s.pos[2], s.size[0], s.size[1], s.size[2], axis,
          rover_look::NameOf(s.material), kShown);
    }
  }
  return xml;
}

// The look's materials, named as its shapes' geoms take them.
std::string RoverMaterialsXml() {
  std::string xml;
  for (rover_look::Material m : rover_look::kMaterials) {
    const std::array<float, 4> c = rover_look::ColourOf(m);
    const bool shiny = m == rover_look::Material::kBody || m == rover_look::Material::kMast;
    xml += Fmt("<material name=\"%s\" rgba=\"%.3f %.3f %.3f %.3f\"%s/>\n", rover_look::NameOf(m),
               c[0], c[1], c[2], c[3], shiny ? " specular=\"0.3\"" : "");
  }
  return xml;
}

}  // namespace

std::string VisualHeadXml() {
  return "<visual>\n<global offwidth=\"1440\" offheight=\"900\" fovy=\"35\"/>\n"
         "<quality shadowsize=\"4096\" offsamples=\"8\"/>\n"
         "<headlight ambient=\"0.42 0.42 0.42\" diffuse=\"0.4 0.4 0.4\" specular=\"0.1 0.1 0.1\"/>\n"
         "<map znear=\"0.01\" zfar=\"200\" shadowclip=\"1.5\"/>\n</visual>\n"
         // The shadows' volume is the scene's extent: the rover and the two bays, not the ground's.
         "<statistic center=\"0 4 1\" extent=\"12\"/>\n";
}

std::string VisualAssetXml() {
  return std::string(
             "<texture name=\"sky\" type=\"skybox\" builtin=\"gradient\" rgb1=\"0.62 0.76 0.92\" "
             "rgb2=\"0.95 0.97 1\" width=\"256\" height=\"256\"/>\n"
             "<material name=\"ground\" rgba=\"0.72 0.67 0.54 1\" reflectance=\"0\"/>\n"
             "<material name=\"tube\" rgba=\"0.74 0.76 0.78 1\" specular=\"0.6\" shininess=\"0.6\"/>\n"
             "<material name=\"rail\" rgba=\"0.52 0.55 0.6 1\" specular=\"0.4\"/>\n"
             "<material name=\"frame\" rgba=\"0.62 0.64 0.67 1\" specular=\"0.5\"/>\n"
             "<material name=\"backsheet\" rgba=\"0.93 0.93 0.92 1\"/>\n"
             "<material name=\"cells\" rgba=\"0.10 0.17 0.36 1\" specular=\"0.8\" shininess=\"0.8\"/>\n"
             "<material name=\"pile\" rgba=\"0.55 0.57 0.6 1\" specular=\"0.3\"/>\n") +
         RoverMaterialsXml();
}

std::string BayVisualXml(const BayFigures& bay, double tube_end, bool neck, double origin,
                         double lo, double hi) {
  std::string xml;
  const double t0 = std::max(lo, 0.0), t1 = std::min(hi, tube_end);
  if (t1 > t0) xml += AlongY(t0 - origin, t1 - origin, kShownTube, 0, "tube");
  if (neck && hi >= tube_end - 1e-9 && bay.length > tube_end)
    xml += AlongY(tube_end - origin, bay.length - origin, kBoreRadius, 0, "tube");
  const double rail_z = kTubeRadius + kRailHalf[2];
  for (int k = 0; k <= bay.modules; ++k) {
    const double u = kFirstRail + kModulePitch * k;
    if (Within(u, lo, hi))
      xml += Box({0, u - origin, rail_z}, {kRailHalf[0], kRailHalf[1], kRailHalf[2]}, "rail");
  }
  const double module_z = kTubeRadius + 2 * kRailHalf[2] + kModuleHalf[2];
  for (int k = 0; k < bay.modules; ++k) {
    const double u = kFirstRail + kModulePitch * (k + 0.5);
    if (!Within(u, lo, hi)) continue;
    xml +=
        Box({0, u - origin, module_z}, {kModuleHalf[0], kModuleHalf[1], kModuleHalf[2]}, "frame");
    xml += Box({0, u - origin, module_z + 0.001},
               {kModuleHalf[0] - 0.02, kModuleHalf[1] - 0.02, kModuleHalf[2]}, "cells");
    xml += Box({0, u - origin, module_z - 0.001},
               {kModuleHalf[0] - 0.02, kModuleHalf[1] - 0.02, kModuleHalf[2]}, "backsheet");
  }
  return xml;
}

rover_look::Dims RoverLookDims() {
  const RoverMachine& r = Rover();
  rover_look::Dims d;
  d.width = r.width;
  d.length = r.length;
  d.body_bottom = r.ground_clearance;
  d.body_top = r.height;
  d.track = r.track;
  d.wheelbase = r.wheelbase;
  d.wheel_radius = rover_look::kWheelRadius;
  d.wheel_half_width = rover_look::kWheelHalfWidth;
  d.steer_lock = r.steering_lock;
  d.mast_y = {-HoldHalfSpan(), HoldHalfSpan()};
  return d;
}

std::string RoverWheelsXml() { return LookXml(rover_look::Wheels(RoverLookDims())); }

std::string RoverBodyXml() { return LookXml(rover_look::Chassis(RoverLookDims())); }

std::string CradlesXml() {
  std::string xml;
  for (int side = -1; side <= 1; side += 2) {
    std::vector<rover_look::Shape> cradle = rover_look::Cradle(kTubeRadius);
    for (rover_look::Shape& s : cradle) s.pos[1] += side * HoldHalfSpan();
    xml += LookXml(cradle);
  }
  return xml;
}

std::string WorldVisualXml(Vec3 seat_a, Vec3 seat_b, double seat_above_top) {
  std::string xml =
      Fmt("<light directional=\"true\" pos=\"0 0 30\" dir=\"0.35 0.25 -1\" castshadow=\"true\" "
          "diffuse=\"0.65 0.65 0.62\" specular=\"0.2 0.2 0.2\"/>\n"
          "<geom name=\"ground\" type=\"plane\" size=\"80 80 1\" material=\"ground\" %s/>\n",
          kShown);
  for (const Vec3& seat : {seat_a, seat_b}) {
    const double top = seat.z - seat_above_top;
    xml += Box({seat.x, seat.y, top / 2.0}, {0.075, 0.05, top / 2.0}, "pile");
    // The bearing's housing between the pile's top and the saddle's faces.
    xml += Box({seat.x, seat.y, top + 0.022}, {0.10, 0.075, 0.022}, "pile");
  }
  return xml;
}

}  // namespace cell::field_placement
