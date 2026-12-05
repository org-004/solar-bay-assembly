// The placement scene's geometry for the picture only; see placement_visual.h.
#include "field_placement/placement_visual.h"

#include <algorithm>
#include <cstdarg>
#include <cstdio>
#include <string>
#include <vector>

#include "field_placement/joint_model.h"
#include "field_placement/rover_machine.h"

namespace cell::field_placement {
namespace {

// Neither contact nor mass: the picture's geometry is drawn and nothing else.
constexpr char kShown[] = "contype=\"0\" conaffinity=\"0\" mass=\"0\"";
constexpr double kShownTube = kTubeRadius + 0.0005;  // over the scene's own tube geoms
constexpr double kRailHalf[3] = {0.55, 0.03, 0.025};
constexpr double kModuleHalf[3] = {1.191, 0.567, 0.0175};
constexpr double kWheelRadius = 0.29, kWheelHalfWidth = 0.085;
constexpr double kMastFixedTop = 0.45;  // the fixed stage over the body's top
constexpr double kMastStage = 0.80;     // the moving stage under the cradle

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
  return Fmt("<geom type=\"box\" pos=\"%.5f %.5f %.5f\" size=\"%.5f %.5f %.5f\" material=\"%s\" %s/>\n",
             centre.x, centre.y, centre.z, half.x, half.y, half.z, material, kShown);
}

// A cylinder along the body's Y from y0 to y1 at height z.
std::string AlongY(double y0, double y1, double radius, double z, const char* material) {
  return Fmt("<geom type=\"cylinder\" pos=\"0 %.5f %.5f\" size=\"%.5f %.5f\" zaxis=\"0 1 0\" "
             "material=\"%s\" %s/>\n",
             (y0 + y1) / 2.0, z, radius, (y1 - y0) / 2.0, material, kShown);
}

bool Within(double u, double lo, double hi) { return u >= lo - 1e-9 && u < hi - 1e-9; }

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
  return "<texture name=\"sky\" type=\"skybox\" builtin=\"gradient\" rgb1=\"0.62 0.76 0.92\" "
         "rgb2=\"0.95 0.97 1\" width=\"256\" height=\"256\"/>\n"
         "<material name=\"ground\" rgba=\"0.72 0.67 0.54 1\" reflectance=\"0\"/>\n"
         "<material name=\"tube\" rgba=\"0.74 0.76 0.78 1\" specular=\"0.6\" shininess=\"0.6\"/>\n"
         "<material name=\"rail\" rgba=\"0.52 0.55 0.6 1\" specular=\"0.4\"/>\n"
         "<material name=\"frame\" rgba=\"0.62 0.64 0.67 1\" specular=\"0.5\"/>\n"
         "<material name=\"backsheet\" rgba=\"0.93 0.93 0.92 1\"/>\n"
         "<material name=\"cells\" rgba=\"0.10 0.17 0.36 1\" specular=\"0.8\" shininess=\"0.8\"/>\n"
         "<material name=\"pile\" rgba=\"0.55 0.57 0.6 1\" specular=\"0.3\"/>\n"
         "<material name=\"rover\" rgba=\"0.95 0.68 0.12 1\" specular=\"0.3\"/>\n"
         "<material name=\"tyre\" rgba=\"0.08 0.08 0.08 1\"/>\n"
         "<material name=\"hub\" rgba=\"0.6 0.6 0.6 1\"/>\n"
         "<material name=\"mast\" rgba=\"0.28 0.33 0.42 1\" specular=\"0.3\"/>\n"
         "<material name=\"cradle\" rgba=\"0.15 0.15 0.17 1\"/>\n";
}

std::string BayVisualXml(const BayFigures& bay, double tube_end, bool neck, double origin, double lo,
                         double hi) {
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
    xml += Box({0, u - origin, module_z}, {kModuleHalf[0], kModuleHalf[1], kModuleHalf[2]}, "frame");
    xml += Box({0, u - origin, module_z + 0.001},
               {kModuleHalf[0] - 0.02, kModuleHalf[1] - 0.02, kModuleHalf[2]}, "cells");
    xml += Box({0, u - origin, module_z - 0.001},
               {kModuleHalf[0] - 0.02, kModuleHalf[1] - 0.02, kModuleHalf[2]}, "backsheet");
  }
  return xml;
}

std::string RoverWheelsXml() {
  const RoverMachine& r = Rover();
  std::string xml;
  for (int a = -1; a <= 1; a += 2) {
    for (int b = -1; b <= 1; b += 2) {
      const double x = a * r.track / 2.0, y = b * r.wheelbase / 2.0;
      xml += Fmt("<geom type=\"cylinder\" pos=\"%.4f %.4f %.4f\" size=\"%.4f %.4f\" zaxis=\"1 0 0\" "
                 "material=\"tyre\" %s/>\n",
                 x, y, kWheelRadius, kWheelRadius, kWheelHalfWidth, kShown);
      xml += Fmt("<geom type=\"cylinder\" pos=\"%.4f %.4f %.4f\" size=\"0.13 %.4f\" zaxis=\"1 0 0\" "
                 "material=\"hub\" %s/>\n",
                 x + a * 0.005, y, kWheelRadius, kWheelHalfWidth, kShown);
    }
  }
  return xml;
}

std::string RoverBodyXml() {
  const RoverMachine& r = Rover();
  const double h = r.height - r.ground_clearance;
  std::string xml = Box({0, 0, r.ground_clearance + h / 2.0}, {r.width / 2.0, r.length / 2.0, h / 2.0}, "rover");
  for (int side = -1; side <= 1; side += 2)
    xml += Box({0, side * HoldHalfSpan(), r.height + kMastFixedTop / 2.0}, {0.12, 0.10, kMastFixedTop / 2.0},
               "mast");
  return xml;
}

std::string CradlesXml() {
  std::string xml;
  const double under = -kTubeRadius - 0.03;
  for (int side = -1; side <= 1; side += 2) {
    const double y = side * HoldHalfSpan();
    xml += Box({0, y, under}, {0.13, 0.15, 0.03}, "cradle");
    for (int s = -1; s <= 1; s += 2) xml += Box({s * 0.085, y, -0.03}, {0.015, 0.15, 0.06}, "cradle");
    xml += Box({0, y, under - 0.03 - kMastStage / 2.0}, {0.09, 0.08, kMastStage / 2.0}, "mast");
  }
  return xml;
}

std::string WorldVisualXml(Vec3 seat_a, Vec3 seat_b, double seat_above_top) {
  std::string xml = Fmt("<light directional=\"true\" pos=\"0 0 30\" dir=\"0.35 0.25 -1\" castshadow=\"true\" "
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
