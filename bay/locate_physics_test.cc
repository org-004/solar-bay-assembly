// R8: the locating move on one module, in physics.
//
// bay/sources.md, "Locating a module before pinning", designs a tapered
// nose that rises from below through a rail's slot into the frame's slot and
// slides the module until a pin can go in, hole by hole in the order 0, 2, 3,
// 1. This test builds that scene in MuJoCo and runs it from several
// placements the gate accepts, the worst of R6 among them. A second case
// (task 256) locates holes 0 and 2 the same way and then holes 3 and 1 at
// once, and with 0.2 s between them either way, beside the sequence.
// Task 260 sets the module on rails that are not clamped (UnclampedRailsTest
// at the end of this file says what it models) and locates it in the same
// sequence.
//
// The scene, made as text here:
//   - the tube and the two rails of one module from bay/bay_model.h's
//     emitters, at the bay's spacing (rails 1.144 m apart), fixed to the
//     world. Their geoms are drawn and carry no contacts: the emitted rail
//     top is a solid sheet without slots.
//   - the module from the same emitter as a FREE body (its nine geoms give
//     the 32.4 kg and the inertia), with no contacts on those geoms either.
//   - what touches: each rail's top over its full 460 x 100 mm, 2.0 mm thick,
//     and each of the module's long flanges over the rails' reach, 28 mm wide
//     and 1.7 mm thick, each built from boxes that leave the slots open:
//     7.1 x 13 in the rail, 10 x 7 in the frame. The slots are RECTANGLES,
//     not the document's obrounds; that leaves more opening at the corners
//     and changes nothing on the straight sides, where all four holes of the
//     cases below are worked.
//   - four noses, one under each hole, each a body on three slide joints:
//     X and Y with a spring of 300 N/m and damping (the floating mount) and
//     Z driven by a position actuator whose force is limited to the tool's
//     rated 300 N (kNoseToolThrust). No arm. The nose is the document's: a
//     ball tip 2.0 across, a taper 8.6 long to 6.6, a land 6.0 long (one
//     convex mesh of three rings, with a sphere for the tip).
//
// What is not the document's move:
//   - the tip's search loop. Each nose's float is centred (its spring's rest)
//     under the opening the two slots leave, computed from the module's true
//     pose once it has settled on its rails; the test reads that pose, as a
//     test may. The nose then rises straight up.
//   - the loose pins. A nose that is in stays in while the next one rises: it
//     stands for the pin, and at 6.6 mm it is stricter than the pin's 6.35.
//   - the holes' own tolerance. The model's frame slots are at their nominal
//     places. One case starts 3.5 mm across, beyond the gate's 3.0: its hole
//     0 is 4.935 mm out, the error the worst of R6 has once the 0.5 mm of
//     hole tolerance is against it.
//
// Contacts, after models/pallet.xml's reasoning: a timestep of 0.25 ms and
// solref 0.001 1 (four timesteps: the 2 mm sheets want a contact that gives
// microns, not tenths), solimp 0.95 0.99 0.0005, elliptic cones so that the
// friction of 0.61 (kLocateFriction) is a circle, not a pyramid, condim 3,
// margin and gap zero. The noses touch only the slot pieces; the module only
// the rails and the noses.

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "bay/bay_hardware.h"
#include "bay/bay_model.h"
#include "core/mj_handles.h"

namespace {

namespace bay = cell::bay;

constexpr double kPi = 3.14159265358979323846;
constexpr double kTimestep = 0.00025;

// The world is the tube's frame shifted along Y so that the module's centre
// is at the origin: rails at Y = -/+0.572, rail tops at Z = 0.124.
constexpr double kFrameY = -(bay::kFirstRailY + bay::kModulePitch / 2.0);
constexpr double kRailTop = bay::kRailTopHeight;
constexpr double kModuleZ = kRailTop + bay::kModuleThickness / 2.0;

// Contact bits: rails 1, module 2, noses 4.
constexpr char kRailContact[] = "contype=\"1\" conaffinity=\"6\"";
constexpr char kModuleContact[] = "contype=\"2\" conaffinity=\"5\"";
constexpr char kNoseContact[] = "contype=\"4\" conaffinity=\"0\"";
// Task 260's free rails add: tube 8 against saddle 16, hole 32 against tab
// 64. The rail's top keeps the rails' bits.
constexpr char kTubeContact[] = "contype=\"8\" conaffinity=\"16\"";
constexpr char kSaddleContact[] = "contype=\"16\" conaffinity=\"8\"";
constexpr char kHoleContact[] = "contype=\"32\" conaffinity=\"64\"";
constexpr char kTabContact[] = "contype=\"64\" conaffinity=\"32\"";

// Z of the nose body's origin (the land's upper end) at the start, with the
// tip's top 1 mm under the rail sheet, and fully in, the land 1 mm above the
// flange's top face.
constexpr double kNoseTipAboveOrigin =
    bay::kNoseTaperLength + bay::kNoseTipDiameter / 2.0;
constexpr double kNoseStartZ =
    kRailTop - bay::kRailSheet - 0.001 - kNoseTipAboveOrigin;
constexpr double kNoseInZ =
    kRailTop + bay::kFlangeThickness + bay::kNoseOverTravel;

std::string Num(double v) {
  char b[32];
  std::snprintf(b, sizeof(b), "%.6g", v);
  return b;
}

// A box from its extents.
std::string Box(const std::string& name, double x0, double x1, double y0,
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
std::string SlottedPlate(const std::string& name, double x0, double x1,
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
std::string NoseMesh() {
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
// (origin on the tube's axis): its top with the slots, its saddle and its
// tab. The saddle is each web's arc of kSaddleRadius as 61 flat pieces 1.5
// degrees apart, each face tangent to the arc, 2 deep and the web's 2.0
// along the tube. The tab is a box 12 x 2 x 6 hanging from web a's
// middle piece.
std::string FreeRailContacts(const std::string& name, double s) {
  const double yr = s * bay::kModulePitch / 2.0;
  std::string out = SlottedPlate(
      name + "_top", -bay::kRailLength / 2.0, bay::kRailLength / 2.0,
      -bay::kRailTopWidth / 2.0, bay::kRailTopWidth / 2.0,
      kRailTop - bay::kRailSheet, kRailTop, {-0.2, 0.2},
      s * bay::HolePlace(2).y() - yr, bay::kRailSlotAcrossTube / 2.0,
      bay::kRailSlotAlongTube / 2.0, kRailContact, true);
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
  out += Box(name + "_tab", -bay::kTabWidth / 2.0, bay::kTabWidth / 2.0,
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
std::string TubeContacts(double yr) {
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

// The scene. With `free_rails` (task 260) each rail is a free body on the
// tube, held only by its tab in the tube's hole and its saddle under
// gravity; the tube stays fixed, as the rover holds it.
std::string SceneXml(bool free_rails) {
  std::string xml =
      "<mujoco model=\"locate\">\n"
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
      "<worldbody>\n"
      "<frame pos=\"0 " + Num(kFrameY) + " 0\">\n";
  xml += bay::TubeBodyXml();
  const double rail_y0 = bay::kFirstRailY;
  const double rail_y1 = bay::kFirstRailY + bay::kModulePitch;
  for (int side = 0; side < 2 && free_rails; ++side) {
    const std::string name = side == 0 ? "rail_a" : "rail_b";
    std::string rail = bay::RailBodyXml(
        name, {0.0, side == 0 ? rail_y0 : rail_y1, 0.0});
    rail.insert(rail.find('\n') + 1,
                "<freejoint name=\"" + name + "_free\"/>\n");
    rail.insert(rail.rfind("</body>"),
                FreeRailContacts(name, side == 0 ? -1.0 : 1.0));
    xml += rail;
  }
  if (!free_rails) {
    xml += bay::RailBodyXml("rail_a", {0.0, rail_y0, 0.0});
    xml += bay::RailBodyXml("rail_b", {0.0, rail_y1, 0.0});
  }
  std::string module = bay::ModuleBodyXml(
      "module", {0.0, rail_y0 + bay::kModulePitch / 2.0, kModuleZ});
  // The free joint goes after the body's opening line; the contact geoms of
  // the flanges before its end. Both in the module's frame.
  const size_t first_line = module.find('\n') + 1;
  module.insert(first_line, "<freejoint name=\"module_free\"/>\n");
  std::string flanges;
  const double hy = bay::HolePlace(2).y();  // 0.548
  const double half_w = bay::kModuleWidth / 2.0;
  const double fz0 = -bay::kModuleThickness / 2.0;
  const double fz1 = fz0 + bay::kFlangeThickness;
  for (int side = 0; side < 2; ++side) {
    const double s = side == 0 ? -1.0 : 1.0;
    const double e0 = s * half_w;
    const double e1 = s * (half_w - bay::kFlangeWidthLongSide);
    flanges += SlottedPlate(
        std::string("module_flange_") + (side == 0 ? "a" : "b"), -0.26, 0.26,
        std::min(e0, e1), std::max(e0, e1), fz0, fz1, {-0.2, 0.2}, s * hy,
        bay::kModuleSlotAcrossTube / 2.0, bay::kModuleSlotAlongTube / 2.0,
        kModuleContact, true);
  }
  module.insert(module.rfind("</body>"), flanges);
  xml += module;
  xml += "</frame>\n";
  // The rails' tops with their slots, in the world.
  for (int side = 0; side < 2 && free_rails; ++side)
    xml += TubeContacts((side == 0 ? -1.0 : 1.0) * bay::kModulePitch / 2.0);
  for (int side = 0; side < 2 && !free_rails; ++side) {
    const double s = side == 0 ? -1.0 : 1.0;
    const double yr = s * bay::kModulePitch / 2.0;
    xml += SlottedPlate(std::string("rail_top_") + (side == 0 ? "a" : "b"),
                        -bay::kRailLength / 2.0, bay::kRailLength / 2.0,
                        yr - bay::kRailTopWidth / 2.0,
                        yr + bay::kRailTopWidth / 2.0,
                        kRailTop - bay::kRailSheet, kRailTop, {-0.2, 0.2},
                        s * hy, bay::kRailSlotAcrossTube / 2.0,
                        bay::kRailSlotAlongTube / 2.0, kRailContact, false);
  }
  // The noses, placed for each case by the test (body_pos).
  for (int h = 0; h < 4; ++h) {
    const std::string n = "nose_" + std::to_string(h);
    const Eigen::Vector2d p = bay::HolePlace(h);
    xml += "<body name=\"" + n + "\" pos=\"" + Num(p.x()) + " " + Num(p.y()) +
           " " + Num(kNoseStartZ) + "\">\n"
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
  xml += "</worldbody>\n<actuator>\n";
  for (int h = 0; h < 4; ++h) {
    const std::string n = "nose_" + std::to_string(h);
    xml += "<position name=\"" + n + "_lift\" joint=\"" + n +
           "_z\" kp=\"300000\" forcelimited=\"true\" forcerange=\"-" +
           Num(bay::kNoseToolThrust) + " " + Num(bay::kNoseToolThrust) +
           "\"/>\n";
  }
  xml += "</actuator>\n</mujoco>\n";
  return xml;
}

struct Start {
  const char* name;
  double dx, dy, yaw_deg;
};

// The placements the gate accepts that both cases run, the worst of R6 among
// them.
const std::vector<Start>& Starts() {
  static const std::vector<Start> starts = {
      {"centred", 0.0, 0.0, 0.0},
      {"3.0 across, +0.15 deg (R6 worst, nominal holes)", 0.003, 0.0, 0.15},
      {"3.5 across, +0.15 deg (worst with hole tolerance)", 0.0035, 0.0, 0.15},
      {"3.0 along, +0.15 deg", 0.0, 0.003, 0.15},
      {"3.0 at 45 deg, -0.15 deg", 0.003 / std::sqrt(2.0),
       0.003 / std::sqrt(2.0), -0.15},
  };
  return starts;
}

// The move's timing: each nose rises at 20 mm/s and then holds for 0.15 s,
// one phase of `phase_steps`; a nose that is in stays in.
constexpr double kRiseSpeed = 0.020;  // m/s
constexpr double kRise = kNoseInZ - kNoseStartZ;
const int kRiseSteps = static_cast<int>(kRise / kRiseSpeed / kTimestep);
const int kHoldSteps = static_cast<int>(0.15 / kTimestep);
const int kPhaseSteps = kRiseSteps + kHoldSteps + 1;

// When each nose starts to rise, in steps from the end of the settle.
using Schedule = std::array<int, 4>;
// 0, 2, 3, 1, one after another (bay::kLocateOrder).
Schedule Sequential() {
  Schedule s{};
  for (int k = 0; k < 4; ++k) s[bay::kLocateOrder[k]] = k * kPhaseSteps;
  return s;
}
// 0 then 2 as in sequence, then 3 and 1 together, hole 1 `skew_s` after
// hole 3 (negative: before).
Schedule H3AndH1Together(double skew_s) {
  const int skew = static_cast<int>(std::lround(skew_s / kTimestep));
  Schedule s{};
  s[bay::kLocateOrder[0]] = 0;
  s[bay::kLocateOrder[1]] = kPhaseSteps;
  s[3] = 2 * kPhaseSteps + std::max(0, -skew);
  s[1] = 2 * kPhaseSteps + std::max(0, skew);
  return s;
}

// What a run from one placement leaves.
struct LocateRun {
  std::array<Eigen::Vector2d, 4> err_before, err_after;
  std::array<double, 4> peak_force{};  // N, each nose's largest
  std::array<double, 4> nose_z{};      // at the end of its own phase
  double max_force = 0.0, max_lift = 0.0, dz = 0.0;
  double yaw_before = 0.0, yaw_after = 0.0;
  // Free rails only (task 260): each rail's roll round the tube and yaw
  // after the set and after locating, radians; the largest difference of
  // the two rails' roll from the end of the set on; the least depth of each
  // tab below the tube's surface and its largest distance from the hole's
  // axis over the whole run, and the largest gap between the module's
  // underside and its rail's top at a hole while locating, metres.
  std::array<double, 2> roll_set{}, yaw_set{}, roll_end{}, yaw_end{};
  double max_roll_diff = 0.0, max_gap = 0.0;
  std::array<double, 2> tab_depth{1.0, 1.0}, tab_shift{};
  bool TabOut(int r) const {
    return tab_depth[r] <= 0.0 ||
           tab_shift[r] > bay::kLocatingHoleDiameter / 2.0;
  }
};

struct Pose {
  Eigen::Vector3d pos;
  Eigen::Matrix3d rot;
};

class LocatePhysicsTest : public ::testing::Test {
 protected:
  virtual bool FreeRails() const { return false; }
  void SetUp() override {
    free_rails_ = FreeRails();
    const std::string xml = SceneXml(free_rails_);
    char error[1000] = "";
    mjSpec* spec =
        mj_parseXMLString(xml.c_str(), nullptr, error, sizeof(error));
    ASSERT_NE(spec, nullptr) << error;
    model_.reset(mj_compile(spec, nullptr));
    if (!model_) std::printf("%s\n", mjs_getError(spec));
    mj_deleteSpec(spec);
    ASSERT_TRUE(model_);
    data_ = cell::MakeData(*model_);
    module_body_ = mj_name2id(model_.get(), mjOBJ_BODY, "module");
    ASSERT_GE(module_body_, 0);
    module_qpos_ = model_->jnt_qposadr[model_->body_jntadr[module_body_]];
    for (int r = 0; r < 2; ++r) {
      rail_body_[r] = mj_name2id(model_.get(), mjOBJ_BODY,
                                 r == 0 ? "rail_a" : "rail_b");
      ASSERT_GE(rail_body_[r], 0);
      if (free_rails_)
        rail_qpos_[r] = model_->jnt_qposadr[model_->body_jntadr[rail_body_[r]]];
    }
    for (int h = 0; h < 4; ++h) {
      const std::string n = "nose_" + std::to_string(h);
      nose_body_[h] = mj_name2id(model_.get(), mjOBJ_BODY, n.c_str());
      nose_act_[h] =
          mj_name2id(model_.get(), mjOBJ_ACTUATOR, (n + "_lift").c_str());
      const int jz = mj_name2id(model_.get(), mjOBJ_JOINT, (n + "_z").c_str());
      ASSERT_GE(jz, 0);
      nose_z_qpos_[h] = model_->jnt_qposadr[jz];
    }
  }

  Pose BodyPose(int body) const {
    Pose p;
    for (int i = 0; i < 3; ++i) p.pos[i] = data_->xpos[3 * body + i];
    for (int r = 0; r < 3; ++r)
      for (int c = 0; c < 3; ++c)
        p.rot(r, c) = data_->xmat[9 * body + 3 * r + c];
    return p;
  }
  Pose ModulePose() const { return BodyPose(module_body_); }

  // Free rails: the rail under hole h (0 and 1 on rail a), its nominal Y
  // in the world, and the centre of hole h's rail slot on the rail's top in
  // the world.
  static int RailOf(int h) { return h / 2; }
  static double RailY(int r) {
    return (r == 0 ? -1.0 : 1.0) * bay::kModulePitch / 2.0;
  }
  Eigen::Vector3d RailSlot(int h) const {
    const Pose rp = BodyPose(rail_body_[RailOf(h)]);
    const Eigen::Vector2d place = bay::HolePlace(h);
    return rp.pos + rp.rot * Eigen::Vector3d(place.x(),
                                             place.y() - RailY(RailOf(h)),
                                             kRailTop);
  }
  // Roll round the tube (about +Y) and yaw (about +Z) of a rail.
  double RailRoll(int r) const {
    const Pose p = BodyPose(rail_body_[r]);
    return std::atan2(p.rot(0, 2), p.rot(2, 2));
  }
  double RailYaw(int r) const { return Yaw(BodyPose(rail_body_[r])); }
  // Updates the run's free-rail figures from the present state.
  void TrackRails(LocateRun& run) const {
    run.max_roll_diff =
        std::max(run.max_roll_diff, std::abs(RailRoll(0) - RailRoll(1)));
    const Pose mp = ModulePose();
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d place = bay::HolePlace(h);
      const Eigen::Vector3d w =
          mp.pos + mp.rot * Eigen::Vector3d(place.x(), place.y(),
                                            -bay::kModuleThickness / 2.0);
      const Pose rp = BodyPose(rail_body_[RailOf(h)]);
      run.max_gap = std::max(run.max_gap,
                             (rp.rot.transpose() * (w - RailSlot(h))).z());
    }
    for (int r = 0; r < 2; ++r) {
      const Pose p = BodyPose(rail_body_[r]);
      const Eigen::Vector3d bottom =
          p.pos + p.rot * Eigen::Vector3d(0.0, bay::kTabOffsetY,
                                          bay::kTubeRadius - bay::kTabLength);
      const double surface =
          std::sqrt(bay::kTubeRadius * bay::kTubeRadius -
                    bottom.x() * bottom.x());
      run.tab_depth[r] = std::min(run.tab_depth[r], surface - bottom.z());
      run.tab_shift[r] = std::max(
          run.tab_shift[r],
          std::hypot(bottom.x(), bottom.y() - RailY(r) - bay::kTabOffsetY));
    }
  }

  // Hole h's error: the frame slot's centre less the rail slot's, in the
  // rails' plane, metres.
  // With free rails, the frame slot's centre less the rail slot's in the
  // rail's frame.
  Eigen::Vector2d HoleErr(const Pose& p, int h) const {
    const Eigen::Vector2d place = bay::HolePlace(h);
    if (free_rails_) {
      const Eigen::Vector3d w =
          p.pos + p.rot * Eigen::Vector3d(place.x(), place.y(),
                                          -bay::kModuleThickness / 2.0);
      const Pose rp = BodyPose(rail_body_[RailOf(h)]);
      return (rp.rot.transpose() * (w - RailSlot(h))).head<2>();
    }
    const Eigen::Vector3d w =
        p.pos + p.rot * Eigen::Vector3d(place.x(), place.y(), 0.0);
    return w.head<2>() - place;
  }
  double HoleZ(const Pose& p, int h) const {
    const Eigen::Vector2d place = bay::HolePlace(h);
    return (p.pos + p.rot * Eigen::Vector3d(place.x(), place.y(),
                                            -bay::kModuleThickness / 2.0))
        .z();
  }
  static double Yaw(const Pose& p) {
    return std::atan2(p.rot(1, 0), p.rot(0, 0));
  }

  // Settles the module at `start`, aims each float under its opening and
  // raises the noses on `schedule`.
  // With free rails, rail a starts turned `rail_a_roll` round the tube; the
  // rails start on their saddles at rest and the module 0.2 mm above the
  // highest point of their tops.
  LocateRun RunFrom(const Start& start, const Schedule& schedule,
                    double rail_a_roll = 0.0) {
    LocateRun run;
    mj_resetData(model_.get(), data_.get());
    // Put the noses back under their rail slots before the module settles;
    // under free rails 6 mm lower, clear of a rail that is turned.
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d place = bay::HolePlace(h);
      model_->body_pos[3 * nose_body_[h] + 0] = place.x();
      model_->body_pos[3 * nose_body_[h] + 1] = place.y();
      if (free_rails_)
        model_->body_pos[3 * nose_body_[h] + 2] = kNoseStartZ - 0.006;
      data_->ctrl[nose_act_[h]] = 0.0;
    }
    double module_z = kModuleZ + 0.0002;
    if (free_rails_) {
      // The saddle's arc is 0.5 mm larger than the tube: a rail at rest on
      // the tube's top is 0.5 mm below the concentric place.
      const double drop = bay::kSaddleRadius - bay::kTubeRadius;
      for (int r = 0; r < 2; ++r) {
        const double t = r == 0 ? rail_a_roll : 0.0;
        double* q = data_->qpos + rail_qpos_[r];
        q[0] = -drop * std::sin(t);
        q[1] = RailY(r);
        q[2] = -drop * std::cos(t);
        q[3] = std::cos(t / 2.0);
        q[4] = 0.0;
        q[5] = std::sin(t / 2.0);
        q[6] = 0.0;
      }
      module_z += -drop + kRailTop * (std::cos(rail_a_roll) - 1.0) +
                  bay::kRailLength / 2.0 * std::abs(std::sin(rail_a_roll));
    }
    const double yaw = start.yaw_deg * kPi / 180.0;
    double* m = data_->qpos + module_qpos_;
    m[0] = start.dx;
    m[1] = start.dy;
    m[2] = module_z;
    m[3] = std::cos(yaw / 2.0);
    m[4] = 0.0;
    m[5] = 0.0;
    m[6] = std::sin(yaw / 2.0);
    const int settle_steps = static_cast<int>(0.3 / kTimestep);
    for (int i = 0; i < settle_steps; ++i) {
      mj_step(model_.get(), data_.get());
      if (free_rails_) TrackRails(run);
    }
    if (free_rails_) {
      for (int r = 0; r < 2; ++r) {
        run.roll_set[r] = RailRoll(r);
        run.yaw_set[r] = RailYaw(r);
      }
      run.max_roll_diff = std::abs(run.roll_set[0] - run.roll_set[1]);
      run.max_gap = 0.0;
    }

    const Pose before = ModulePose();
    for (int h = 0; h < 4; ++h) run.err_before[h] = HoleErr(before, h);
    // Aim each float under the opening the two slots leave at the settled
    // pose (the true pose: this stands for the tip's search loop). Both
    // slots taken as rectangles; the opening is their overlap.
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d place = bay::HolePlace(h);
      const Eigen::Vector2d e = run.err_before[h];
      const double ax0 = std::max(-bay::kRailSlotAcrossTube / 2.0,
                                  e.x() - bay::kModuleSlotAcrossTube / 2.0);
      const double ax1 = std::min(bay::kRailSlotAcrossTube / 2.0,
                                  e.x() + bay::kModuleSlotAcrossTube / 2.0);
      const double ay0 = std::max(-bay::kRailSlotAlongTube / 2.0,
                                  e.y() - bay::kModuleSlotAlongTube / 2.0);
      const double ay1 = std::min(bay::kRailSlotAlongTube / 2.0,
                                  e.y() + bay::kModuleSlotAlongTube / 2.0);
      EXPECT_GT(ax1 - ax0, bay::TipNeeds()) << "hole " << h;
      EXPECT_GT(ay1 - ay0, bay::TipNeeds()) << "hole " << h;
      if (free_rails_) {
        // The opening's centre, from the rail's frame to the world; the
        // nose 1 mm under the rail's sheet there, as on fixed rails.
        const Eigen::Vector3d c = RailSlot(h);
        const Pose rp = BodyPose(rail_body_[RailOf(h)]);
        const Eigen::Vector3d o =
            c + rp.rot * Eigen::Vector3d((ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0,
                                         0.0);
        model_->body_pos[3 * nose_body_[h] + 0] = o.x();
        model_->body_pos[3 * nose_body_[h] + 1] = o.y();
        model_->body_pos[3 * nose_body_[h] + 2] = kNoseStartZ + c.z() - kRailTop;
        continue;
      }
      model_->body_pos[3 * nose_body_[h] + 0] = place.x() + (ax0 + ax1) / 2.0;
      model_->body_pos[3 * nose_body_[h] + 1] = place.y() + (ay0 + ay1) / 2.0;
    }
    mj_forward(model_.get(), data_.get());

    std::array<double, 4> hole_z0;
    for (int h = 0; h < 4; ++h) hole_z0[h] = HoleZ(before, h);
    const int total = *std::max_element(schedule.begin(), schedule.end()) +
                      kPhaseSteps;
    for (int g = 0; g < total; ++g) {
      for (int h = 0; h < 4; ++h) {
        const int i = g - schedule[h];
        data_->ctrl[nose_act_[h]] =
            i < 0 ? 0.0
                  : kRise * std::min(1.0, static_cast<double>(i) / kRiseSteps);
      }
      mj_step(model_.get(), data_.get());
      if (free_rails_) TrackRails(run);
      for (int k = 0; k < 4; ++k)
        run.peak_force[k] = std::max(
            run.peak_force[k], std::abs(data_->actuator_force[nose_act_[k]]));
      const Pose p = ModulePose();
      for (int k = 0; k < 4; ++k)
        run.max_lift = std::max(run.max_lift, HoleZ(p, k) - hole_z0[k]);
      for (int h = 0; h < 4; ++h)
        if (g == schedule[h] + kPhaseSteps - 1)
          run.nose_z[h] = data_->qpos[nose_z_qpos_[h]];
    }
    run.max_force =
        *std::max_element(run.peak_force.begin(), run.peak_force.end());
    const Pose after = ModulePose();
    for (int h = 0; h < 4; ++h) run.err_after[h] = HoleErr(after, h);
    run.dz = after.pos.z() - before.pos.z();
    run.yaw_before = Yaw(before);
    run.yaw_after = Yaw(after);
    if (free_rails_) {
      for (int r = 0; r < 2; ++r) {
        run.roll_end[r] = RailRoll(r);
        run.yaw_end[r] = RailYaw(r);
      }
    }
    return run;
  }

  // What the sequential case asserts, for any run.
  static void ExpectLocated(const LocateRun& run) {
    for (int h = 0; h < 4; ++h) {
      EXPECT_GT(run.nose_z[h], kRise - 0.0005)
          << "nose " << h << " did not get fully in";
      const Eigen::Vector2d e = run.err_after[h];
      EXPECT_TRUE(bay::InsidePinPlay(e.x(), e.y()))
          << "hole " << h << " at " << 1e3 * e.x() << ", " << 1e3 * e.y();
    }
    EXPECT_LT(std::abs(run.dz), 0.0003);
    EXPECT_LT(run.max_lift, 0.0003);
    EXPECT_LT(std::abs(run.yaw_after), 0.25 * kPi / 180.0);
  }

  cell::ModelPtr model_;
  cell::DataPtr data_;
  bool free_rails_ = false;
  int module_body_ = -1;
  int module_qpos_ = 0;
  std::array<int, 2> rail_body_{}, rail_qpos_{};
  std::array<int, 4> nose_body_{};
  std::array<int, 4> nose_act_{};
  std::array<int, 4> nose_z_qpos_{};
};

TEST_F(LocatePhysicsTest, NosesBringEveryHoleIntoThePinsPlay) {
  for (const Start& start : Starts()) {
    SCOPED_TRACE(start.name);
    const LocateRun run = RunFrom(start, Sequential());
    std::printf("%s\n  hole  before (across, along) mm   after mm\n",
                start.name);
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d b = run.err_before[h];
      const Eigen::Vector2d e = run.err_after[h];
      std::printf("  %d    %7.3f %7.3f            %7.3f %7.3f  %s\n", h,
                  1e3 * b.x(), 1e3 * b.y(), 1e3 * e.x(), 1e3 * e.y(),
                  bay::InsidePinPlay(e.x(), e.y()) ? "inside" : "OUTSIDE");
    }
    std::printf(
        "  yaw %.4f -> %.4f deg, centre dz %.4f mm, largest rise of a hole "
        "%.4f mm, largest nose force %.1f N (document: 248 N)\n",
        run.yaw_before * 180.0 / kPi, run.yaw_after * 180.0 / kPi,
        1e3 * run.dz, 1e3 * run.max_lift, run.max_force);
    ExpectLocated(run);
  }
}

// Task 256: holes 3 and 1 located at the same time once 0 and 2 have
// located the module (run 251's V1). Noses 0 and 2 rise in sequence as above,
// then noses 3 and 1 are commanded in the same step; and again with nose 1
// 0.2 s after nose 3 and 0.2 s before it (two arms are not synchronised).
// Each run is held to what the sequential case asserts, and its figures are
// printed beside the sequential run's from the same placement.
TEST_F(LocatePhysicsTest, NosesAtHoles3And1TogetherBringEveryHoleIntoPlay) {
  struct Variant {
    const char* name;
    Schedule schedule;
  };
  const std::vector<Variant> variants = {
      {"sequential 0,2,3,1", Sequential()},
      {"3 and 1 together", H3AndH1Together(0.0)},
      {"1 0.2 s after 3", H3AndH1Together(0.2)},
      {"1 0.2 s before 3", H3AndH1Together(-0.2)},
  };
  for (const Start& start : Starts()) {
    SCOPED_TRACE(start.name);
    std::printf(
        "%s\n  %-20s hole  after across, along mm  nose peak N\n",
        start.name, "run");
    for (const Variant& v : variants) {
      SCOPED_TRACE(v.name);
      const LocateRun run = RunFrom(start, v.schedule);
      for (int h = 0; h < 4; ++h) {
        const Eigen::Vector2d e = run.err_after[h];
        std::printf("  %-20s %d     %7.3f %7.3f  %-7s  %6.1f\n", v.name, h,
                    1e3 * e.x(), 1e3 * e.y(),
                    bay::InsidePinPlay(e.x(), e.y()) ? "inside" : "OUTSIDE",
                    run.peak_force[h]);
      }
      std::printf(
          "  %-20s yaw %.4f -> %.4f deg, centre dz %.4f mm, largest rise of "
          "a hole %.4f mm\n",
          v.name, run.yaw_before * 180.0 / kPi, run.yaw_after * 180.0 / kPi,
          1e3 * run.dz, 1e3 * run.max_lift);
      ExpectLocated(run);
    }
  }
}

// Task 260: the module set on rails that are not clamped, then located in
// sequence as above. Each rail is a free body on the fixed tube, held only by
// its tab in the 14 mm hole and its saddle under gravity, both as contacts
// with the test's settings (FreeRailContacts, TubeContacts): contacts, not
// joints with limits, because the rail's hold round the tube is friction on
// its saddle, which grows with the load on it, and the tab's stop and the
// saddle's yaw then come from bay/sources.md's geometry itself. The rail's
// top carries the rails' contacts as before, now on the rail. The strap is
// drawn closed and carries nothing: its bolt is not in. The rail starts as a
// rail setter leaves it, nominal and at rest on the tube's top (0.5 mm below
// the concentric place, the saddle's play on the radius); the module is let
// go 0.2 mm above it, as on fixed rails. The noses are aimed and started
// from the rails' settled pose, 1 mm under each rail's sheet as before. Printed for each placement: each rail's roll and yaw after
// the set and after locating, the largest difference of the two rails' roll
// (the reference's 1 degree), each hole's final offset against the pin's
// play, each nose's peak force and whether a tab left its hole.
class UnclampedRailsTest : public LocatePhysicsTest {
 protected:
  bool FreeRails() const override { return true; }

  static double Deg(double rad) { return rad * 180.0 / kPi; }
  static void Print(const char* name, const LocateRun& run) {
    std::printf("%s\n", name);
    for (int r = 0; r < 2; ++r)
      std::printf(
          "  rail %c  roll %+.4f -> %+.4f deg  yaw %+.4f -> %+.4f deg  tab "
          "depth least %.3f mm, off the hole's axis at most %.3f mm  %s\n",
          r == 0 ? 'a' : 'b', Deg(run.roll_set[r]), Deg(run.roll_end[r]),
          Deg(run.yaw_set[r]), Deg(run.yaw_end[r]), 1e3 * run.tab_depth[r],
          1e3 * run.tab_shift[r], run.TabOut(r) ? "TAB OUT" : "tab in");
    std::printf(
        "  rails' roll difference: after set %.4f, after locating %.4f, "
        "largest from the set on %.4f deg (reference: 1)\n",
        Deg(std::abs(run.roll_set[0] - run.roll_set[1])),
        Deg(std::abs(run.roll_end[0] - run.roll_end[1])),
        Deg(run.max_roll_diff));
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d e = run.err_after[h];
      std::printf(
          "  hole %d  after across %7.3f along %7.3f mm (play 2.200 / "
          "3.650)  %-7s  nose peak %6.1f N\n",
          h, 1e3 * e.x(), 1e3 * e.y(),
          bay::InsidePinPlay(e.x(), e.y()) ? "inside" : "OUTSIDE",
          run.peak_force[h]);
    }
    std::printf(
        "  module yaw %.4f -> %.4f deg, centre dz %.4f mm, largest gap "
        "between the module and a rail's top at a hole while locating %.4f "
        "mm\n",
        Deg(run.yaw_before), Deg(run.yaw_after), 1e3 * run.dz,
        1e3 * run.max_gap);
  }
  // What "works" means (bay/sources.md, "Holding the tube"): the rails
  // within 1 degree of each other throughout, each within its play round
  // the tube, every nose in, every hole within the pin's play, no tab out.
  static void ExpectWorks(const LocateRun& run) {
    EXPECT_LT(run.max_roll_diff, kPi / 180.0);
    for (int r = 0; r < 2; ++r) {
      EXPECT_FALSE(run.TabOut(r)) << "rail " << r;
      EXPECT_LT(std::abs(run.yaw_end[r]), bay::kRailPlayYaw) << "rail " << r;
    }
    for (int h = 0; h < 4; ++h) {
      EXPECT_GT(run.nose_z[h], kRise - 0.0005) << "nose " << h;
      const Eigen::Vector2d e = run.err_after[h];
      EXPECT_TRUE(bay::InsidePinPlay(e.x(), e.y()))
          << "hole " << h << " at " << 1e3 * e.x() << ", " << 1e3 * e.y();
    }
  }
};

TEST_F(UnclampedRailsTest, ModuleSetOnUnclampedRailsIsLocated) {
  for (const Start& start : Starts()) {
    SCOPED_TRACE(start.name);
    const LocateRun run = RunFrom(start, Sequential());
    Print(start.name, run);
    ExpectWorks(run);
  }
}

// R4: rail a starts turned round the tube to the end of its play, +0.86 and
// then -0.86 degrees, as a rail setter could leave it.
TEST_F(UnclampedRailsTest, RailAtTheEndOfItsPlay) {
  for (const double sign : {1.0, -1.0}) {
    for (const Start& start : Starts()) {
      const std::string name = std::string(start.name) + ", rail a at " +
                               (sign > 0 ? "+" : "-") + "0.86 deg";
      SCOPED_TRACE(name);
      const LocateRun run =
          RunFrom(start, Sequential(), sign * bay::kRailPlayRound);
      Print(name.c_str(), run);
      ExpectWorks(run);
    }
  }
}

}  // namespace
