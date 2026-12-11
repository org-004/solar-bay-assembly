// The locating scene's parts, shared by bay/locate_physics_test.cc (one
// module, tasks 256 and 260) and bay/shared_rail_physics_test.cc (two
// modules on three rails, task 261): contact settings, the slotted plates,
// the nose, a free rail's contacts and the tube's under it, as MuJoCo XML
// text. locate_physics_test.cc's opening comment says what each stands for.

#ifndef BAY_LOCATE_SCENE_H_
#define BAY_LOCATE_SCENE_H_

#include <array>
#include <cmath>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

#include "bay/bay_hardware.h"
#include "bay/bay_model.h"

namespace cell::bay::locate_scene {

inline constexpr double kPi = 3.14159265358979323846;
inline constexpr double kTimestep = 0.00025;

// Rail tops at Z = 0.124 in the tube's frame; a module resting on them.
inline constexpr double kRailTop = bay::kRailTopHeight;
inline constexpr double kModuleZ = kRailTop + bay::kModuleThickness / 2.0;

// Contact bits: rails 1, module 2, noses 4.
inline constexpr char kRailContact[] = "contype=\"1\" conaffinity=\"6\"";
inline constexpr char kModuleContact[] = "contype=\"2\" conaffinity=\"5\"";
inline constexpr char kNoseContact[] = "contype=\"4\" conaffinity=\"0\"";
// Task 260's free rails add: tube 8 against saddle 16, hole 32 against tab
// 64. The rail's top keeps the rails' bits.
inline constexpr char kTubeContact[] = "contype=\"8\" conaffinity=\"16\"";
inline constexpr char kSaddleContact[] = "contype=\"16\" conaffinity=\"8\"";
inline constexpr char kHoleContact[] = "contype=\"32\" conaffinity=\"64\"";
inline constexpr char kTabContact[] = "contype=\"64\" conaffinity=\"32\"";

// Z of the nose body's origin (the land's upper end) at the start, with the
// tip's top 1 mm under the rail sheet, and fully in, the land 1 mm above the
// flange's top face.
inline constexpr double kNoseTipAboveOrigin =
    bay::kNoseTaperLength + bay::kNoseTipDiameter / 2.0;
inline constexpr double kNoseStartZ =
    kRailTop - bay::kRailSheet - 0.001 - kNoseTipAboveOrigin;
inline constexpr double kNoseInZ =
    kRailTop + bay::kFlangeThickness + bay::kNoseOverTravel;

inline std::string Num(double v) {
  char b[32];
  std::snprintf(b, sizeof(b), "%.6g", v);
  return b;
}

// A box from its extents.
inline std::string Box(const std::string& name, double x0, double x1, double y0,
                double y1, double z0, double z1, const char* contact,
                bool massless) {
  return "<geom name=\"" + name + "\" type=\"box\" " + contact +
         " pos=\"" + Num((x0 + x1) / 2) + " " + Num((y0 + y1) / 2) + " " +
         Num((z0 + z1) / 2) + "\" size=\"" + Num((x1 - x0) / 2) + " " +
         Num((y1 - y0) / 2) + " " + Num((z1 - z0) / 2) + "\"" +
         (massless ? " mass=\"0\"" : "") + " rgba=\"0.9 0.6 0.2 1\"/>\n";
}

// A plate over [x0, x1] x [y0, y1] x [z0, z1] with rectangular openings of
// half sizes (hx, hy) at (holes_x[i], hole_y), the holes sorted by X.
inline std::string SlottedPlate(const std::string& name, double x0, double x1,
                         double y0, double y1, double z0, double z1,
                         const std::vector<double>& holes_x, double hole_y,
                         double hx, double hy, const char* contact,
                         bool massless) {
  std::string out;
  double x = x0;
  int k = 0;
  for (double hxc : holes_x) {
    out += Box(name + "_" + std::to_string(k++), x, hxc - hx, y0, y1, z0, z1,
               contact, massless);
    out += Box(name + "_" + std::to_string(k++), hxc - hx, hxc + hx, y0,
               hole_y - hy, z0, z1, contact, massless);
    out += Box(name + "_" + std::to_string(k++), hxc - hx, hxc + hx,
               hole_y + hy, y1, z0, z1, contact, massless);
    x = hxc + hx;
  }
  out += Box(name + "_" + std::to_string(k++), x, x1, y0, y1, z0, z1, contact,
             massless);
  return out;
}

// The nose as a convex mesh: the land (two rings of 6.6) and the taper to a
// ring of the tip's 2.0, the origin at the land's upper end.
inline std::string NoseMesh() {
  std::string v;
  const int n = 24;
  const double r_full = bay::kNoseDiameter / 2.0;
  const double r_tip = bay::kNoseTipDiameter / 2.0;
  const std::array<std::pair<double, double>, 3> rings = {
      std::pair{-bay::kNoseLandLength, r_full}, std::pair{0.0, r_full},
      std::pair{bay::kNoseTaperLength, r_tip}};
  for (const auto& [z, r] : rings) {
    for (int i = 0; i < n; ++i) {
      const double a = 2.0 * kPi * i / n;
      v += Num(r * std::cos(a)) + " " + Num(r * std::sin(a)) + " " + Num(z) +
           "  ";
    }
  }
  return "<mesh name=\"nose\" vertex=\"" + v + "\"/>\n";
}

// Task 260: the parts a rail that is not clamped needs, in the rail's frame
// (origin on the tube's axis): its top with the slots (a row at each Y of
// `slot_rows`, in the rail's frame), its saddle and its tab. The saddle is each web's arc of kSaddleRadius as 61 flat pieces 1.5
// degrees apart, each face tangent to the arc, 2 deep and the web's 2.0
// along the tube. The tab is a box 12 x 2 x 6 hanging from web a's middle
// piece: 260-263's unclamped rails were studied on the 12 mm tab. Task 489
// made the rail's tab 10 mm (bay::kTabWidth), for lines whose rail station
// holds each rail until its strap is run; a rail let go before its strap has
// only its tab's stop round the tube (1.78 degrees at 10 mm), so these scenes
// keep the tab the study found to work.
inline constexpr double kUnclampedTabWidth = 0.012;
inline constexpr double kUnclampedTabPlayRound = 0.000928 / bay::kTubeRadius;  // 0.86 deg
inline std::string FreeRailContacts(const std::string& name,
                                    const std::vector<double>& slot_rows) {
  // One row of slots (a rail at the bay's end, or a module's rail alone):
  // one plate. Two rows (task 261, a rail shared by two modules), sorted by
  // Y: the top split along the tube halfway between them, a row in each half.
  std::string out;
  if (slot_rows.size() == 1) {
    out = SlottedPlate(name + "_top", -bay::kRailLength / 2.0,
                       bay::kRailLength / 2.0, -bay::kRailTopWidth / 2.0,
                       bay::kRailTopWidth / 2.0, kRailTop - bay::kRailSheet,
                       kRailTop, {-0.2, 0.2}, slot_rows[0],
                       bay::kRailSlotAcrossTube / 2.0,
                       bay::kRailSlotAlongTube / 2.0, kRailContact, true);
  } else {
    const double mid = (slot_rows[0] + slot_rows[1]) / 2.0;
    for (int k = 0; k < 2; ++k)
      out += SlottedPlate(
          name + "_top" + std::to_string(k), -bay::kRailLength / 2.0,
          bay::kRailLength / 2.0, k == 0 ? -bay::kRailTopWidth / 2.0 : mid,
          k == 0 ? mid : bay::kRailTopWidth / 2.0, kRailTop - bay::kRailSheet,
          kRailTop, {-0.2, 0.2}, slot_rows[k], bay::kRailSlotAcrossTube / 2.0,
          bay::kRailSlotAlongTube / 2.0, kRailContact, true);
  }
  const double web_y = (bay::kRailTopWidth - bay::kRailSheet) / 2.0;
  const double half_arc = std::asin(0.0445 / bay::kSaddleRadius);
  const int pieces = 61;
  const double step = 2.0 * half_arc / (pieces - 1);
  const double half_t = bay::kSaddleRadius * std::tan(step / 2.0) * 1.05;
  for (const double wy : {-web_y, web_y}) {
    for (int i = 0; i < pieces; ++i) {
      const double a = -half_arc + i * step;  // from +Z towards +X
      const double rc = bay::kSaddleRadius + 0.001;
      out += "<geom name=\"" + name + "_saddle_" + (wy < 0 ? "a" : "b") +
             std::to_string(i) + "\" type=\"box\" " + kSaddleContact +
             " pos=\"" + Num(rc * std::sin(a)) + " " + Num(wy) + " " +
             Num(rc * std::cos(a)) + "\" euler=\"0 " + Num(a * 180.0 / kPi) +
             " 0\" size=\"" + Num(half_t) + " " + Num(bay::kRailSheet / 2.0) +
             " 0.001\" mass=\"0\" rgba=\"0.9 0.6 0.2 1\"/>\n";
    }
  }
  out += Box(name + "_tab", -kUnclampedTabWidth / 2.0, kUnclampedTabWidth / 2.0,
             bay::kTabOffsetY - bay::kTabThickness / 2.0,
             bay::kTabOffsetY + bay::kTabThickness / 2.0,
             bay::kTubeRadius - bay::kTabLength, bay::kTubeRadius,
             kTabContact, true);
  return out;
}

// What the tube offers a rail that is not clamped, in the world: the tube
// under the rail as a capsule of its radius (the saddle's contact), and the
// edge of the 14 mm hole as a ring of 48 capsules 3 across, the wall's
// thickness, centred in the wall; the ring's inside is 7.000 mm from the
// hole's axis at each capsule's middle and 7.018 at its ends.
inline std::string TubeContacts(double yr) {
  std::string out = "<geom name=\"tube_at_" + Num(yr) +
                    "\" type=\"capsule\" " + kTubeContact + " size=\"" +
                    Num(bay::kTubeRadius) + "\" fromto=\"0 " +
                    Num(yr - 0.06) + " 0 0 " + Num(yr + 0.06) +
                    " 0\" rgba=\"0.6 0.6 0.6 0.2\"/>\n";
  const int n = 48;
  const double rho = bay::kTubeWall / 2.0;
  const double rv =
      (bay::kLocatingHoleDiameter / 2.0 + rho) / std::cos(kPi / n);
  const double hy = yr + bay::kTabOffsetY;
  const double z = bay::kTubeRadius - rho;
  for (int i = 0; i < n; ++i) {
    const double a0 = 2.0 * kPi * i / n, a1 = 2.0 * kPi * (i + 1) / n;
    out += "<geom type=\"capsule\" " + std::string(kHoleContact) +
           " size=\"" + Num(rho) + "\" fromto=\"" + Num(rv * std::cos(a0)) +
           " " + Num(hy + rv * std::sin(a0)) + " " + Num(z) + " " +
           Num(rv * std::cos(a1)) + " " + Num(hy + rv * std::sin(a1)) + " " +
           Num(z) + "\" rgba=\"0.3 0.3 0.3 1\"/>\n";
  }
  return out;
}

// The scene's opening, up to and including <worldbody>: the options and
// contact defaults above, the bay's classes, the nose's mesh.
inline std::string ScenePreamble() {
  return "<mujoco model=\"locate\">\n"
         "<option timestep=\"" + Num(kTimestep) +
         "\" cone=\"elliptic\" integrator=\"implicitfast\"/>\n"
         "<default>\n"
         "  <geom condim=\"3\" friction=\"" + Num(bay::kLocateFriction) +
         " 0.005 0.0001\" solref=\"0.001 1\" solimp=\"0.95 0.99 0.0005\""
         " margin=\"0\" gap=\"0\"/>\n"
         "  <default class=\"bay_steel\"><geom type=\"box\" contype=\"0\""
         " conaffinity=\"0\" rgba=\"0.62 0.64 0.66 0.3\"/></default>\n"
         "  <default class=\"bay_aluminium\"><geom type=\"box\" contype=\"0\""
         " conaffinity=\"0\" rgba=\"0.8 0.82 0.85 0.3\"/></default>\n"
         "  <default class=\"bay_laminate\"><geom type=\"box\" contype=\"0\""
         " conaffinity=\"0\" rgba=\"0.08 0.12 0.32 0.3\"/></default>\n"
         "  <default class=\"bay_site_a\"><site size=\"0.004\"/></default>\n"
         "  <default class=\"bay_site_b\"><site size=\"0.004\"/></default>\n"
         "  <default class=\"bay_site_locate\"><site size=\"0.004\"/></default>\n"
         "  <default class=\"bay_site_hold\"><site type=\"cylinder\""
         " group=\"3\"/></default>\n"
         "</default>\n"
         "<asset>\n" + NoseMesh() + "</asset>\n"
         "<worldbody>\n";
}

// A nose named `n` at (x, y, kNoseStartZ) in the world: a floating mount on
// X and Y (300 N/m), Z driven by NoseActuatorXml's position actuator.
inline std::string NoseBodyXml(const std::string& n, double x, double y) {
  return "<body name=\"" + n + "\" pos=\"" + Num(x) + " " + Num(y) + " " +
         Num(kNoseStartZ) + "\">\n"
         "  <inertial pos=\"0 0 0\" mass=\"0.5\" diaginertia=\"1e-4 1e-4 "
         "1e-4\"/>\n"
         "  <joint name=\"" + n + "_x\" type=\"slide\" axis=\"1 0 0\""
         " stiffness=\"300\" damping=\"20\" limited=\"true\""
         " range=\"-0.006 0.006\"/>\n"
         "  <joint name=\"" + n + "_y\" type=\"slide\" axis=\"0 1 0\""
         " stiffness=\"300\" damping=\"20\" limited=\"true\""
         " range=\"-0.008 0.008\"/>\n"
         "  <joint name=\"" + n + "_z\" type=\"slide\" axis=\"0 0 1\""
         " damping=\"500\" limited=\"true\" range=\"-0.005 0.03\"/>\n"
         "  <geom name=\"" + n + "_body\" type=\"mesh\" mesh=\"nose\" " +
         kNoseContact + " rgba=\"0.2 0.2 0.2 1\"/>\n"
         "  <geom name=\"" + n + "_tip\" type=\"sphere\" size=\"" +
         Num(bay::kNoseTipDiameter / 2.0) + "\" pos=\"0 0 " +
         Num(bay::kNoseTaperLength) + "\" " + kNoseContact +
         " rgba=\"0.2 0.2 0.2 1\"/>\n"
         "</body>\n";
}
// The tool's lift: force limited to its rated thrust (kNoseToolThrust).
inline std::string NoseActuatorXml(const std::string& n) {
  return "<position name=\"" + n + "_lift\" joint=\"" + n +
         "_z\" kp=\"300000\" forcelimited=\"true\" forcerange=\"-" +
         Num(bay::kNoseToolThrust) + " " + Num(bay::kNoseToolThrust) +
         "\"/>\n";
}

// The move's timing: each nose rises at 20 mm/s and then holds for 0.15 s,
// one phase of kPhaseSteps; a nose that is in stays in.
inline constexpr double kRiseSpeed = 0.020;  // m/s
inline constexpr double kRise = kNoseInZ - kNoseStartZ;
inline const int kRiseSteps = static_cast<int>(kRise / kRiseSpeed / kTimestep);
inline const int kHoldSteps = static_cast<int>(0.15 / kTimestep);
inline const int kPhaseSteps = kRiseSteps + kHoldSteps + 1;

}  // namespace cell::bay::locate_scene

#endif  // BAY_LOCATE_SCENE_H_
