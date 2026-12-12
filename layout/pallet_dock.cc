// A pallet's dock (task 490): layout/pallet_dock.h.
#include "layout/pallet_dock.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "bay/bay_hardware.h"

namespace cell::layout {
namespace {

constexpr double kDeg = 3.14159265358979323846 / 180.0;

std::string Num(double x) {
  char b[40];
  std::snprintf(b, sizeof b, "%.9g", x);
  return b;
}

// The y of the plate's centre, on a level deck.
double PlateY(const Pallet& p) {
  return (p.modules - 1) / 2.0 * p.pitch + bay::kModuleThickness / 2.0 + kDockPlateGapM +
         kDockPlateM / 2.0;
}

}  // namespace

double DeckHalfY(const Pallet& p) { return (p.modules * p.pitch) / 2.0 + kDockDeckMarginM; }

namespace {

// The back edge of the tilting top: the deck's, or the plate's back if further.
double TopBackY(const Pallet& p) {
  return std::max(DeckHalfY(p),
                  p.dock && p.dock->plate_m > 0.0 ? PlateY(p) + kDockPlateM / 2.0 : 0.0);
}

}  // namespace

Eigen::Isometry3d DeckTurn(const Pallet& p) {
  Eigen::Isometry3d t = Eigen::Isometry3d::Identity();
  if (!p.dock) return t;
  const Eigen::Vector3d hinge(0.0, TopBackY(p), p.base_height);
  t.translate(hinge);
  t.rotate(Eigen::AngleAxisd(-p.dock->lean_deg * kDeg, Eigen::Vector3d::UnitX()));
  t.translate(-hinge + Eigen::Vector3d(0.0, 0.0, kDockTopM));
  return t;
}

void UprightTake(const Pallet& p, int j, Eigen::Vector3d* pos, Eigen::Vector3d* z) {
  // The pallet's x and y in the layout's frame, as the checker always took them.
  const double yaw = p.yaw_deg * kDeg;
  const Eigen::Vector3d px(std::cos(yaw), std::sin(yaw), 0.0),
      py(-std::sin(yaw), std::cos(yaw), 0.0);
  const double y = (j - (p.modules - 1) / 2.0) * p.pitch - bay::kModuleThickness / 2.0;
  const double h = p.base_height + bay::kModuleWidth / 2.0;
  if (!p.dock) {  // Bit for bit as before task 490.
    *pos = Eigen::Vector3d(p.pos[0], p.pos[1], p.pos[2]) + y * py;
    pos->z() = p.pos[2] + p.base_height + bay::kModuleWidth / 2.0;
    *z = py;
    return;
  }
  const Eigen::Isometry3d turn = DeckTurn(p);
  const Eigen::Vector3d local = turn * Eigen::Vector3d(0.0, y, h);
  const Eigen::Vector3d n = turn.linear() * Eigen::Vector3d::UnitY();
  *pos = Eigen::Vector3d(p.pos[0], p.pos[1], p.pos[2]) + local.x() * px + local.y() * py +
         Eigen::Vector3d(0.0, 0.0, local.z());
  *z = n.x() * px + n.y() * py + Eigen::Vector3d(0.0, 0.0, n.z());
}

std::string DockGeomsXml(const Pallet& p, const std::string& prefix, const std::string& cls) {
  if (!p.dock) return "";
  const double half_x = bay::kModuleLength / 2.0 + kDockDeckMarginM;
  const double front = -DeckHalfY(p);
  const double back = TopBackY(p);
  const double top_v = 2 * half_x * (back - front) * kDockTopM;
  const double plate_v = p.dock->plate_m > 0.0 ? 2 * half_x * kDockPlateM * p.dock->plate_m : 0.0;
  const double m = p.dock->mass_kg / (top_v + plate_v);
  // The top under the stack (the body's frame is the level deck's, lifted
  // by the top's thickness: the top lies just below z = base_height).
  std::string t = "      <geom name=\"" + prefix + "_top\" class=\"" + cls + "\" pos=\"0 " +
                  Num((front + back) / 2.0) + " " + Num(p.base_height - kDockTopM / 2.0) +
                  "\" size=\"" + Num(half_x) + " " + Num((back - front) / 2.0) + " " +
                  Num(kDockTopM / 2.0) + "\" mass=\"" + Num(m * top_v) + "\"/>\n";
  if (plate_v > 0.0) {
    t += "      <geom name=\"" + prefix + "_plate\" class=\"" + cls + "\" pos=\"0 " +
         Num(PlateY(p)) + " " + Num(p.base_height + p.dock->plate_m / 2.0) + "\" size=\"" +
         Num(bay::kModuleLength / 2.0) + " " + Num(kDockPlateM / 2.0) + " " +
         Num(p.dock->plate_m / 2.0) + "\" mass=\"" + Num(m * plate_v) + "\"/>\n";
  }
  return t;
}

double DockPlateLoadN(const Pallet& p, double module_kg) {
  if (!p.dock || p.dock->plate_m <= 0.0) return 0.0;
  return p.modules * module_kg * 9.81 * std::sin(p.dock->lean_deg * kDeg);
}

}  // namespace cell::layout
