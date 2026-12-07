// Task 261: a bay's shared rail under two modules set on unclamped rails.
//
// Task 260 (UnclampedRailsTest in bay/locate_physics_test.cc) set one module
// on two rails held only by their tabs and saddles and located it. In a bay
// neighbours share a rail: module k and module k+1 both lie on rail k+1. This
// test builds the smallest scene with a shared rail, two modules on three
// free rails, and runs the plan's order: module 0 set and located 0, 2, 3, 1,
// its four noses left in as its pins, then module 1 set onto the shared rail
// and the third and located the same way. A second case withdraws module 0's
// noses before module 1 is set (a pin arm that leaves before the neighbour's
// set).
//
// The scene is 260's, part for part (bay/locate_scene.h): the tube fixed, each
// rail a free body with its saddle on the tube's capsule and its tab in the
// ring of the 14 mm hole, the modules' flanges and the rails' tops slotted,
// eight noses on floating mounts each driven to the tool's 300 N; contacts,
// timestep and friction unchanged. New here:
//   - the shared rail's top carries two rows of slots, one for each module,
//     the top split along the tube halfway between them.
//   - the world's origin is on the shared rail: rails at Y = -1.144, 0,
//     +1.144, module 0's centre at -0.572 and module 1's at +0.572.
//   - module 1 waits 0.6 m above its place, held still, until it is set.
//   - a module is set level along the tube, turned round the tube by the
//     mean roll of its two rails as they lie (a setter that sees the rails),
//     and let go 0.2 mm above the highest corner of their tops; on rails at
//     rest that is 260's start exactly.
//   - module 0's noses stay at full lift while module 1 is set and located
//     (as its pins), or are lowered at 20 mm/s and held 0.15 s before module
//     1 is set (the second case).
// Module 0 starts centred and from 3.5 across, +0.15 degrees, the worst of
// R6 with the hole's tolerance; module 1 from each of 260's five placements
// and from the mirror of the worst, -3.5 across, -0.15 degrees, the one that
// drives the shared rail the other way round the tube from module 0's.
//
// Task 263 holds the tube turned round its axis (the holder's angle, as
// gravity turned the other way in the tube's frame; rails on at the tube's
// angle, noses rising along the holes' axis) and adds a blind setter, which
// sets each module level in the world over the axis whatever the rails'
// roll; RunTurned prints one row a run.
//
// Task 265 tightens the straps (bay/strap_clamp.h) in the plan's order, rail
// 0, 1, 2, each bolt's force ramped from 0 to its preload in 0.4 s and held
// 0.2 s, once both modules are located (their noses in), or once module 0 is
// pinned (noses out, its four pins as stiff point joints to its rails) and
// module 1 located; RunClamped prints one row a run (weekly twin
// //bay:strap_clamp_physics_weekly_test).

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "bay/bay_hardware.h"
#include "bay/bay_model.h"
#include "bay/locate_scene.h"
#include "bay/strap_clamp.h"
#include "core/mj_handles.h"

namespace {

namespace bay = cell::bay;
using namespace cell::bay::locate_scene;  // NOLINT(google-build-using-namespace)

constexpr int kRails = 3;
constexpr int kModules = 2;
constexpr double kParkZ = 0.6;

// Nominal Y in the world of rail r and of module m's centre.
double RailY(int r) { return (r - 1) * bay::kModulePitch; }
double ModuleY(int m) { return (m - 0.5) * bay::kModulePitch; }

std::string Nose(int m, int h) {
  return "nose_" + std::to_string(m) + "_" + std::to_string(h);
}

std::string TwoModuleSceneXml(bool pins) {
  std::string xml = ScenePreamble() + "<frame pos=\"0 " +
                    Num(-(bay::kFirstRailY + bay::kModulePitch)) + " 0\">\n";
  xml += bay::TubeBodyXml();
  const double hy = bay::HolePlace(2).y();
  for (int r = 0; r < kRails; ++r) {
    const std::string name = "rail_" + std::to_string(r);
    // The rows of slots in the rail's frame: module r-1's holes 2 and 3,
    // module r's holes 0 and 1.
    std::vector<double> rows;
    if (r > 0) rows.push_back(ModuleY(r - 1) + hy - RailY(r));
    if (r < kModules) rows.push_back(ModuleY(r) - hy - RailY(r));
    std::string rail = bay::RailBodyXml(
        name, {0.0, bay::kFirstRailY + r * bay::kModulePitch, 0.0});
    rail.insert(rail.find('\n') + 1,
                "<freejoint name=\"" + name + "_free\"/>\n");
    rail.insert(rail.rfind("</body>"), FreeRailContacts(name, rows));
    xml += rail;
  }
  const double half_w = bay::kModuleWidth / 2.0;
  const double fz0 = -bay::kModuleThickness / 2.0;
  const double fz1 = fz0 + bay::kFlangeThickness;
  for (int m = 0; m < kModules; ++m) {
    const std::string name = "module_" + std::to_string(m);
    std::string module = bay::ModuleBodyXml(
        name, {0.0, bay::kFirstRailY + (m + 0.5) * bay::kModulePitch,
               kModuleZ});
    module.insert(module.find('\n') + 1,
                  "<freejoint name=\"" + name + "_free\"/>\n");
    std::string flanges;
    for (int side = 0; side < 2; ++side) {
      const double s = side == 0 ? -1.0 : 1.0;
      const double e0 = s * half_w;
      const double e1 = s * (half_w - bay::kFlangeWidthLongSide);
      flanges += SlottedPlate(
          name + "_flange_" + (side == 0 ? "a" : "b"), -0.26, 0.26,
          std::min(e0, e1), std::max(e0, e1), fz0, fz1, {-0.2, 0.2}, s * hy,
          bay::kModuleSlotAcrossTube / 2.0, bay::kModuleSlotAlongTube / 2.0,
          kModuleContact, true);
    }
    module.insert(module.rfind("</body>"), flanges);
    xml += module;
  }
  xml += "</frame>\n";
  for (int r = 0; r < kRails; ++r) xml += TubeContacts(RailY(r));
  for (int m = 0; m < kModules; ++m)
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d p = bay::HolePlace(h);
      xml += NoseBodyXml(Nose(m, h), p.x(), ModuleY(m) + p.y());
    }
  xml += "</worldbody>\n";
  // Task 265: module 0's pins, off until it is pinned.
  if (pins) {
    xml += "<equality>\n";
    for (int h = 0; h < 4; ++h)
      xml += "<connect name=\"pin_0_" + std::to_string(h) +
             "\" body1=\"module_0\" body2=\"rail_" + std::to_string(h / 2) +
             "\" anchor=\"0 0 0\" active=\"false\" solref=\"0.001 1\"/>\n";
    xml += "</equality>\n";
  }
  xml += "<actuator>\n";
  for (int m = 0; m < kModules; ++m)
    for (int h = 0; h < 4; ++h) xml += NoseActuatorXml(Nose(m, h));
  xml += "</actuator>\n</mujoco>\n";
  return xml;
}

struct Start {
  const char* name;
  double dx, dy, yaw_deg;
};
const Start kCentred = {"centred", 0.0, 0.0, 0.0};
const Start kWorst = {"3.5 across, +0.15 deg", 0.0035, 0.0, 0.15};
const std::vector<Start>& ModuleOneStarts() {
  static const std::vector<Start> starts = {
      kCentred,
      {"3.0 across, +0.15 deg", 0.003, 0.0, 0.15},
      kWorst,
      {"3.0 along, +0.15 deg", 0.0, 0.003, 0.15},
      {"3.0 at 45 deg, -0.15 deg", 0.003 / std::sqrt(2.0),
       0.003 / std::sqrt(2.0), -0.15},
      {"-3.5 across, -0.15 deg (mirror)", -0.0035, 0.0, -0.15},
  };
  return starts;
}

// Module 0's starts, each with module 1's starts after it.
using Plan = std::vector<std::pair<Start, std::vector<Start>>>;

// Stages at whose end the rails are read.
enum Stage { kM0Set, kM0Located, kM0Withdrawn, kM1Set, kM1Located, kStages };
const char* const kStageName[kStages] = {
    "module 0 set", "module 0 located", "module 0's noses out",
    "module 1 set", "module 1 located"};

struct Pose {
  Eigen::Vector3d pos;
  Eigen::Matrix3d rot;
};

// What a run leaves. Rolls and yaws in radians, lengths in metres.
struct TwoRun {
  std::array<std::array<double, kRails>, kStages> roll{}, yaw{};
  // The largest roll difference of rails 0-1 from module 0's set on, of
  // rails 1-2 from module 1's set on, and of rails 1-2 before that.
  double diff01 = 0.0, diff12 = 0.0, diff12_before = 0.0;
  std::array<std::array<Eigen::Vector2d, 4>, kModules> err_end;
  std::array<Eigen::Vector2d, 4> err_m0_located;
  // Module 0's holes from module 1's set on: largest |across|, |along|, and
  // whether any left the pins' play at any step.
  double m0_across = 0.0, m0_along = 0.0;
  bool m0_left_play = false;
  std::array<std::array<double, 4>, kModules> peak{}, nose_z{};
  std::array<double, 4> m0_peak_late{};  // from module 1's set on
  std::array<double, kRails> tab_depth{1.0, 1.0, 1.0}, tab_shift{};
  std::array<double, kRails> peak_roll{};  // largest |roll| at any step
  bool aim_short = false;  // a hole left the tip less than it needs (263)
  bool TabOut(int r) const {
    return tab_depth[r] <= 0.0 ||
           tab_shift[r] > bay::kLocatingHoleDiameter / 2.0;
  }
  double MaxEndRoll() const {
    double a = 0.0;
    for (double v : roll[kM1Located]) a = std::max(a, std::abs(v));
    return a;
  }
};

class SharedRailTest : public ::testing::Test {
 protected:
  void SetUp() override {
    const std::string xml = TwoModuleSceneXml(with_pins_);
    char error[1000] = "";
    mjSpec* spec =
        mj_parseXMLString(xml.c_str(), nullptr, error, sizeof(error));
    ASSERT_NE(spec, nullptr) << error;
    model_.reset(mj_compile(spec, nullptr));
    if (!model_) std::printf("%s\n", mjs_getError(spec));
    mj_deleteSpec(spec);
    ASSERT_TRUE(model_);
    gravity_ = model_->opt.gravity[2];
    data_ = cell::MakeData(*model_);
    saved_ = cell::MakeData(*model_);
    for (int r = 0; r < kRails; ++r) {
      rail_body_[r] = mj_name2id(model_.get(), mjOBJ_BODY,
                                 ("rail_" + std::to_string(r)).c_str());
      ASSERT_GE(rail_body_[r], 0);
      rail_qpos_[r] = model_->jnt_qposadr[model_->body_jntadr[rail_body_[r]]];
    }
    for (int h = 0; h < 4 && with_pins_; ++h)
      pin_eq_[h] = mj_name2id(model_.get(), mjOBJ_EQUALITY,
                              ("pin_0_" + std::to_string(h)).c_str());
    for (int m = 0; m < kModules; ++m) {
      module_body_[m] = mj_name2id(model_.get(), mjOBJ_BODY,
                                   ("module_" + std::to_string(m)).c_str());
      ASSERT_GE(module_body_[m], 0);
      const int j = model_->body_jntadr[module_body_[m]];
      module_qpos_[m] = model_->jnt_qposadr[j];
      module_dof_[m] = model_->jnt_dofadr[j];
      for (int h = 0; h < 4; ++h) {
        nose_body_[m][h] =
            mj_name2id(model_.get(), mjOBJ_BODY, Nose(m, h).c_str());
        nose_act_[m][h] = mj_name2id(model_.get(), mjOBJ_ACTUATOR,
                                     (Nose(m, h) + "_lift").c_str());
        const int jz = mj_name2id(model_.get(), mjOBJ_JOINT,
                                  (Nose(m, h) + "_z").c_str());
        ASSERT_GE(jz, 0);
        nose_z_qpos_[m][h] = model_->jnt_qposadr[jz];
      }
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
  double RailRoll(int r) const {
    const Pose p = BodyPose(rail_body_[r]);
    return std::atan2(p.rot(0, 2), p.rot(2, 2));
  }
  double RailYaw(int r) const {
    const Pose p = BodyPose(rail_body_[r]);
    return std::atan2(p.rot(1, 0), p.rot(0, 0));
  }
  // The centre of module m's hole h's rail slot on its rail's top, in the
  // world, and the rail's pose.
  Eigen::Vector3d RailSlot(int m, int h, Pose* rail) const {
    *rail = BodyPose(rail_body_[m + h / 2]);
    const Eigen::Vector2d place = bay::HolePlace(h);
    return rail->pos +
           rail->rot * Eigen::Vector3d(
                           place.x(), ModuleY(m) + place.y() - RailY(m + h / 2),
                           kRailTop);
  }
  // Module m's hole h: its frame slot's centre less the rail slot's, in the
  // rail's frame.
  Eigen::Vector2d HoleErr(int m, int h) const {
    const Pose mp = BodyPose(module_body_[m]);
    const Eigen::Vector2d place = bay::HolePlace(h);
    const Eigen::Vector3d w =
        mp.pos + mp.rot * Eigen::Vector3d(place.x(), place.y(),
                                          -bay::kModuleThickness / 2.0);
    Pose rp;
    const Eigen::Vector3d slot = RailSlot(m, h, &rp);
    return (rp.rot.transpose() * (w - slot)).head<2>();
  }

  // Lets module m go from `start`: level along the tube, turned round it by
  // its rails' mean roll, 0.2 mm above the highest corner of their tops.
  void SetModule(int m, const Start& start) {
    const double t = blind_ ? -tube_turn_
                            : (RailRoll(m) + RailRoll(m + 1)) / 2.0;
    const Eigen::Matrix3d turn =
        Eigen::AngleAxisd(t, Eigen::Vector3d::UnitY()).toRotationMatrix();
    const Eigen::Vector3d n = turn.col(2);
    double top = -1.0;
    for (int r = m; r <= m + 1; ++r) {
      const Pose p = BodyPose(rail_body_[r]);
      for (const double sx : {-1.0, 1.0})
        for (const double sy : {-1.0, 1.0})
          top = std::max(top, n.dot(p.pos + p.rot * Eigen::Vector3d(
                                                    sx * bay::kRailLength / 2,
                                                    sy * bay::kRailTopWidth / 2,
                                                    kRailTop)));
    }
    const Eigen::Vector3d c =
        turn * Eigen::Vector3d(start.dx, ModuleY(m) + start.dy, 0.0) +
        n * (top + 0.0002 + bay::kModuleThickness / 2.0);
    const Eigen::Quaterniond q =
        Eigen::Quaterniond(turn) *
        Eigen::Quaterniond(Eigen::AngleAxisd(start.yaw_deg * kPi / 180.0,
                                             Eigen::Vector3d::UnitZ()));
    double* a = data_->qpos + module_qpos_[m];
    a[0] = c.x(); a[1] = c.y(); a[2] = c.z();
    a[3] = q.w(); a[4] = q.x(); a[5] = q.y(); a[6] = q.z();
    for (int i = 0; i < 6; ++i) data_->qvel[module_dof_[m] + i] = 0.0;
    mj_forward(model_.get(), data_.get());
  }
  void ParkModuleOne() {
    double* a = data_->qpos + module_qpos_[1];
    a[0] = 0.0; a[1] = ModuleY(1); a[2] = kParkZ;
    a[3] = 1.0; a[4] = a[5] = a[6] = 0.0;
    for (int i = 0; i < 6; ++i) data_->qvel[module_dof_[1] + i] = 0.0;
  }

  // One step, with the run's figures updated; `stage` is the stage under
  // way (module 1 parked before kM1Set).
  void Step(Stage stage, TwoRun& run) {
    if (stage < kM1Set) ParkModuleOne();
    if (clamping_) ApplyClamps();
    mj_step(model_.get(), data_.get());
    if (stage < kM1Set) ParkModuleOne();
    const double r0 = RailRoll(0), r1 = RailRoll(1), r2 = RailRoll(2);
    for (int r = 0; r < kRails; ++r)
      run.peak_roll[r] = std::max(run.peak_roll[r], std::abs(RailRoll(r)));
    run.diff01 = std::max(run.diff01, std::abs(r0 - r1));
    if (stage >= kM1Set) {
      run.diff12 = std::max(run.diff12, std::abs(r1 - r2));
      for (int h = 0; h < 4; ++h) {
        const Eigen::Vector2d e = HoleErr(0, h);
        run.m0_across = std::max(run.m0_across, std::abs(e.x()));
        run.m0_along = std::max(run.m0_along, std::abs(e.y()));
        if (!bay::InsidePinPlay(e.x(), e.y())) run.m0_left_play = true;
        run.m0_peak_late[h] =
            std::max(run.m0_peak_late[h],
                     std::abs(data_->actuator_force[nose_act_[0][h]]));
      }
    } else {
      run.diff12_before = std::max(run.diff12_before, std::abs(r1 - r2));
    }
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h)
        run.peak[m][h] =
            std::max(run.peak[m][h],
                     std::abs(data_->actuator_force[nose_act_[m][h]]));
    for (int r = 0; r < kRails; ++r) {
      const Pose p = BodyPose(rail_body_[r]);
      const Eigen::Vector3d bottom =
          p.pos + p.rot * Eigen::Vector3d(0.0, bay::kTabOffsetY,
                                          bay::kTubeRadius - bay::kTabLength);
      const double surface = std::sqrt(
          bay::kTubeRadius * bay::kTubeRadius - bottom.x() * bottom.x());
      run.tab_depth[r] = std::min(run.tab_depth[r], surface - bottom.z());
      run.tab_shift[r] = std::max(
          run.tab_shift[r],
          std::hypot(bottom.x(), bottom.y() - RailY(r) - bay::kTabOffsetY));
    }
  }
  void Record(Stage s, TwoRun& run) const {
    for (int r = 0; r < kRails; ++r) {
      run.roll[s][r] = RailRoll(r);
      run.yaw[s][r] = RailYaw(r);
    }
  }

  // Lets module m settle 0.3 s, aims its floats under the openings its
  // settled pose leaves (260's aim) and raises its noses 0, 2, 3, 1.
  void SettleAndLocate(int m, Stage set, TwoRun& run) {
    for (int i = 0; i < static_cast<int>(0.3 / kTimestep); ++i)
      Step(set, run);
    Record(set, run);
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector2d e = HoleErr(m, h);
      const double ax0 = std::max(-bay::kRailSlotAcrossTube / 2.0,
                                  e.x() - bay::kModuleSlotAcrossTube / 2.0);
      const double ax1 = std::min(bay::kRailSlotAcrossTube / 2.0,
                                  e.x() + bay::kModuleSlotAcrossTube / 2.0);
      const double ay0 = std::max(-bay::kRailSlotAlongTube / 2.0,
                                  e.y() - bay::kModuleSlotAlongTube / 2.0);
      const double ay1 = std::min(bay::kRailSlotAlongTube / 2.0,
                                  e.y() + bay::kModuleSlotAlongTube / 2.0);
      if (!strict_) {
        run.aim_short |= ax1 - ax0 <= bay::TipNeeds() ||
                         ay1 - ay0 <= bay::TipNeeds();
      } else {
        EXPECT_GT(ax1 - ax0, bay::TipNeeds()) << "module " << m << " hole " << h;
        EXPECT_GT(ay1 - ay0, bay::TipNeeds()) << "module " << m << " hole " << h;
      }
      Pose rp;
      const Eigen::Vector3d c = RailSlot(m, h, &rp);
      const Eigen::Vector3d o =
          c + rp.rot * Eigen::Vector3d((ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0,
                                       0.0);
      double* bp = model_->body_pos + 3 * nose_body_[m][h];
      bp[0] = o.x();
      bp[1] = o.y();
      bp[2] = kNoseStartZ + c.z() - kRailTop;
    }
    mj_forward(model_.get(), data_.get());
    const Stage located = set == kM0Set ? kM0Located : kM1Located;
    for (int k = 0; k < 4; ++k) {
      // Task 263's R4: module 1's holes on +X first, the order mirrored.
      const int h = bay::kLocateOrder[k] ^ (m == 1 && plus_x_first_ ? 1 : 0);
      for (int i = 0; i < kPhaseSteps; ++i) {
        data_->ctrl[nose_act_[m][h]] =
            kRise * std::min(1.0, static_cast<double>(i) / kRiseSteps);
        Step(located, run);
      }
      run.nose_z[m][h] = data_->qpos[nose_z_qpos_[m][h]];
    }
    Record(located, run);
  }

  // Module 0 from `start0`, set and located; its state kept in saved_.
  void RunModuleZero(const Start& start0, bool withdraw) {
    base_ = TwoRun{};
    mj_resetData(model_.get(), data_.get());
    // Task 263: the tube turned by tube_turn_ round its axis (Y), the scene
    // in the tube's frame, so the world's gravity turned by -tube_turn_.
    model_->opt.gravity[0] = -gravity_ * std::sin(tube_turn_);
    model_->opt.gravity[2] = gravity_ * std::cos(tube_turn_);
    const double drop = bay::kSaddleRadius - bay::kTubeRadius;
    for (int r = 0; r < kRails; ++r) {
      double* q = data_->qpos + rail_qpos_[r];
      q[0] = 0.0; q[1] = RailY(r); q[2] = -drop;
      q[3] = 1.0; q[4] = q[5] = q[6] = 0.0;
    }
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h) {
        const Eigen::Vector2d p = bay::HolePlace(h);
        double* bp = model_->body_pos + 3 * nose_body_[m][h];
        bp[0] = p.x();
        bp[1] = ModuleY(m) + p.y();
        bp[2] = kNoseStartZ - 0.006;
        data_->ctrl[nose_act_[m][h]] = 0.0;
      }
    ParkModuleOne();
    mj_forward(model_.get(), data_.get());
    SetModule(0, start0);
    SettleAndLocate(0, kM0Set, base_);
    for (int h = 0; h < 4; ++h) base_.err_m0_located[h] = HoleErr(0, h);
    if (withdraw) {
      for (int i = 0; i < kRiseSteps + kHoldSteps; ++i) {
        const double f =
            std::max(0.0, 1.0 - static_cast<double>(i) / kRiseSteps);
        for (int h = 0; h < 4; ++h) data_->ctrl[nose_act_[0][h]] = kRise * f;
        Step(kM0Withdrawn, base_);
      }
      Record(kM0Withdrawn, base_);
    }
    if (pin_m0_) PinModuleZero();
    mj_copyData(saved_.get(), model_.get(), data_.get());
    for (int h = 0; h < 4; ++h)
      for (int i = 0; i < 3; ++i)
        saved_nose_pos_[h][i] = model_->body_pos[3 * nose_body_[0][h] + i];
  }
  // Module 1 from `start1` after RunModuleZero.
  TwoRun RunModuleOne(const Start& start1) {
    TwoRun run = base_;
    mj_copyData(data_.get(), model_.get(), saved_.get());
    for (int h = 0; h < 4; ++h) {
      for (int i = 0; i < 3; ++i)
        model_->body_pos[3 * nose_body_[0][h] + i] = saved_nose_pos_[h][i];
      const Eigen::Vector2d p = bay::HolePlace(h);
      double* bp = model_->body_pos + 3 * nose_body_[1][h];
      bp[0] = p.x();
      bp[1] = ModuleY(1) + p.y();
      bp[2] = kNoseStartZ - 0.006;
    }
    mj_forward(model_.get(), data_.get());
    SetModule(1, start1);
    SettleAndLocate(1, kM1Set, run);
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h) run.err_end[m][h] = HoleErr(m, h);
    return run;
  }

  static double Deg(double rad) { return rad * 180.0 / kPi; }
  static void Print(const std::string& name, const TwoRun& run,
                    bool withdrawn) {
    std::printf("%s\n  rail roll / yaw deg:", name.c_str());
    for (int s = 0; s < kStages; ++s) {
      if (s == kM0Withdrawn && !withdrawn) continue;
      std::printf("\n    %-22s", kStageName[s]);
      for (int r = 0; r < kRails; ++r)
        std::printf("  rail %d %+.4f / %+.4f", r, Deg(run.roll[s][r]),
                    Deg(run.yaw[s][r]));
    }
    std::printf(
        "\n  largest roll difference (reference 1 deg): rails 0-1 %.4f from "
        "module 0's set on, rails 1-2 %.4f from module 1's set on (%.4f "
        "before it)\n",
        Deg(run.diff01), Deg(run.diff12), Deg(run.diff12_before));
    for (int r = 0; r < kRails; ++r)
      std::printf("  rail %d tab depth least %.3f mm, off axis at most %.3f "
                  "mm  %s; |roll| at most %.4f deg\n",
                  r, 1e3 * run.tab_depth[r], 1e3 * run.tab_shift[r],
                  run.TabOut(r) ? "TAB OUT" : "tab in",
                  Deg(run.peak_roll[r]));
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h) {
        const Eigen::Vector2d e = run.err_end[m][h];
        std::printf(
            "  module %d hole %d  end across %7.3f along %7.3f mm (play "
            "2.200 / 3.650)  %-7s  nose peak %6.1f N",
            m, h, 1e3 * e.x(), 1e3 * e.y(),
            bay::InsidePinPlay(e.x(), e.y()) ? "inside" : "OUTSIDE",
            run.peak[m][h]);
        if (m == 0)
          std::printf("  (located %7.3f %7.3f; after module 1's set %6.1f N)",
                      1e3 * run.err_m0_located[h].x(),
                      1e3 * run.err_m0_located[h].y(), run.m0_peak_late[h]);
        std::printf("\n");
      }
    std::printf(
        "  module 0's holes from module 1's set on: |across| <= %.3f, "
        "|along| <= %.3f mm, %s; rails' largest end roll %.4f deg\n",
        1e3 * run.m0_across, 1e3 * run.m0_along,
        run.m0_left_play ? "LEFT THE PLAY" : "always in play",
        Deg(run.MaxEndRoll()));
  }

  // 260's "works", for both modules and all three rails.
  static void ExpectWorks(const TwoRun& run) {
    EXPECT_LT(run.diff01, kPi / 180.0);
    EXPECT_LT(run.diff12, kPi / 180.0);
    EXPECT_FALSE(run.m0_left_play);
    for (int r = 0; r < kRails; ++r) {
      EXPECT_FALSE(run.TabOut(r)) << "rail " << r;
      EXPECT_LT(std::abs(run.yaw[kM1Located][r]), bay::kRailPlayYaw)
          << "rail " << r;
    }
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h) {
        EXPECT_GT(run.nose_z[m][h], kRise - 0.0005)
            << "module " << m << " nose " << h;
        const Eigen::Vector2d e = run.err_end[m][h];
        EXPECT_TRUE(bay::InsidePinPlay(e.x(), e.y()))
            << "module " << m << " hole " << h << " at " << 1e3 * e.x()
            << ", " << 1e3 * e.y();
      }
  }

  // Module 0 from each of `plan`'s firsts, module 1 from each of its
  // seconds after it.
  void RunAll(const Plan& plan, bool withdraw) {
    double largest_turn = 0.0;
    for (const auto& [start0, starts1] : plan) {
      const Start* s0 = &start0;
      RunModuleZero(*s0, withdraw);
      for (const Start& s1 : starts1) {
        const std::string name = std::string("module 0 ") + s0->name +
                                 ", module 1 " + s1.name +
                                 (withdraw ? ", module 0's noses out" : "");
        SCOPED_TRACE(name);
        const TwoRun run = RunModuleOne(s1);
        Print(name, run, withdraw);
        ExpectWorks(run);
        largest_turn = std::max(largest_turn, run.MaxEndRoll());
      }
    }
    std::printf("largest common turn of the rails at the end: %.4f deg\n",
                Deg(largest_turn));
  }

  // Task 263: 261's verdict as a value: every hole of both modules within
  // the pins' play (module 0's at every step from module 1's set on), each
  // module's two rails within 1 degree of each other from its set on, the
  // tabs in, every nose fully in (its 300 N enough). The tip's aim (an
  // opening of at least tip and clearance at each hole once the module has
  // settled, which 261 expected) is printed, not counted: the noses enter
  // regardless.
  static bool Passes(const TwoRun& run) {
    bool ok = run.diff01 < kPi / 180.0 && run.diff12 < kPi / 180.0 &&
              !run.m0_left_play;
    for (int r = 0; r < kRails; ++r)
      ok = ok && !run.TabOut(r) &&
           std::abs(run.yaw[kM1Located][r]) < bay::kRailPlayYaw;
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h)
        ok = ok && run.nose_z[m][h] > kRise - 0.0005 &&
             bay::InsidePinPlay(run.err_end[m][h].x(), run.err_end[m][h].y());
    return ok;
  }
  // The rails' common turn at the end, relative to the tube: their mean roll.
  static double CommonTurn(const TwoRun& run) {
    double t = 0.0;
    for (int r = 0; r < kRails; ++r) t += run.roll[kM1Located][r] / kRails;
    return t;
  }
  // One row: tube, setter, starts, common turn (tube / world), worst hole,
  // the roll difference under each module, tabs, nose peak, verdict.
  void PrintRow(const Start& s0, const Start& s1, const TwoRun& run,
                bool pass) const {
    double across = run.m0_across, along = run.m0_along, nose = 0.0;
    double depth = 1.0, shift = 0.0, lo = 1.0, hi = -1.0;
    for (int m = 0; m < kModules; ++m)
      for (int h = 0; h < 4; ++h) {
        across = std::max(across, std::abs(run.err_end[m][h].x()));
        along = std::max(along, std::abs(run.err_end[m][h].y()));
        nose = std::max(nose, run.peak[m][h]);
      }
    for (int r = 0; r < kRails; ++r) {
      depth = std::min(depth, run.tab_depth[r]);
      shift = std::max(shift, run.tab_shift[r]);
      lo = std::min(lo, run.roll[kM1Located][r]);
      hi = std::max(hi, run.roll[kM1Located][r]);
    }
    bool tabs = true;
    for (int r = 0; r < kRails; ++r) tabs = tabs && !run.TabOut(r);
    std::printf(
        "tube %+.1f deg  %-10s  module 0 %-22s  module 1 %-32s  common turn "
        "%+.3f tube %+.3f world (spread %.3f)  worst hole %.3f across %.3f "
        "along mm  roll diff %.3f / %.3f deg  tabs %s (depth >= %.2f, off "
        "axis <= %.2f mm)  nose peak %.0f N%s  %s\n",
        Deg(tube_turn_), blind_ ? "blind" : "sees rails", s0.name, s1.name,
        Deg(CommonTurn(run)), Deg(CommonTurn(run) + tube_turn_), Deg(hi - lo),
        1e3 * across, 1e3 * along, Deg(run.diff01), Deg(run.diff12),
        tabs ? "in" : "OUT", 1e3 * depth, 1e3 * shift, nose,
        run.aim_short ? "  AIM SHORT" : "", pass ? "PASS" : "FAIL");
  }
  // Every run of `plan` with the tube turned `deg` and the given setter,
  // module 0's pins in; one PASS/FAIL per run in the plan's order.
  std::vector<bool> RunTurned(double deg, bool blind, const Plan& plan) {
    tube_turn_ = deg * kPi / 180.0;
    blind_ = blind;
    strict_ = false;
    std::vector<bool> out;
    for (const auto& [start0, starts1] : plan) {
      RunModuleZero(start0, false);
      for (const Start& s1 : starts1) {
        const TwoRun run = RunModuleOne(s1);
        out.push_back(Passes(run));
        PrintRow(start0, s1, run, out.back());
      }
    }
    return out;
  }

  // Task 265. Module 0's pins in where its holes lie now: each pin a point
  // joint between the frame's hole and the rail's, at no strain.
  void PinModuleZero() {
    for (int h = 0; h < 4; ++h) {
      const Pose mp = BodyPose(module_body_[0]), rp = BodyPose(rail_body_[h / 2]);
      const Eigen::Vector2d place = bay::HolePlace(h);
      const Eigen::Vector3d a(place.x(), place.y(),
                              -bay::kModuleThickness / 2.0);
      const Eigen::Vector3d b =
          rp.rot.transpose() * (mp.pos + mp.rot * a - rp.pos);
      double* e = model_->eq_data + mjNEQDATA * pin_eq_[h];
      for (int i = 0; i < 3; ++i) e[i] = a[i], e[3 + i] = b[i];
      data_->eq_active[pin_eq_[h]] = 1;
    }
    mj_forward(model_.get(), data_.get());
  }
  // Each strap's pull on its rail at the bolt force clamp_f_[r].
  void ApplyClamps() {
    for (int r = 0; r < kRails; ++r) {
      double* x = data_->xfrc_applied + 6 * rail_body_[r];
      for (int i = 0; i < 6; ++i) x[i] = 0.0;
      if (clamp_f_[r] <= 0.0) continue;
      const Pose p = BodyPose(rail_body_[r]);
      const auto load = bay::strap_clamp::PinLoads(
          p.pos, p.rot, clamp_f_[r], clamp_offset_, clamp_mu_);
      const Eigen::Vector3d c(data_->xipos + 3 * rail_body_[r]);
      for (int i = 0; i < 2; ++i) {
        const Eigen::Vector3d t = (load.point[i] - c).cross(load.force[i]);
        for (int k = 0; k < 3; ++k) x[k] += load.force[i][k], x[3 + k] += t[k];
      }
    }
  }
  // The largest shear (in the rail's top plane) on module 0's pins now.
  double PinShear() const {
    std::array<Eigen::Vector3d, 4> f;
    f.fill(Eigen::Vector3d::Zero());
    std::array<int, 4> n{};
    for (int i = 0; i < data_->nefc; ++i) {
      if (data_->efc_type[i] != mjCNSTR_EQUALITY) continue;
      for (int h = 0; h < 4; ++h)
        if (data_->efc_id[i] == pin_eq_[h] && n[h] < 3)
          f[h][n[h]++] = data_->efc_force[i];
    }
    double s = 0.0;
    for (int h = 0; h < 4; ++h) {
      const Eigen::Vector3d z = BodyPose(rail_body_[h / 2]).rot.col(2);
      s = std::max(s, (f[h] - f[h].dot(z) * z).norm());
    }
    return s;
  }
  struct Clamped {
    TwoRun during;  // the clamp alone (Step's figures from its start)
    std::array<double, kRails> droll{}, dyaw{}, droll_peak{};
    std::array<Eigen::Vector3d, kRails> dpos;
    std::array<double, 2> tension{};  // rail 1's, -X and +X, at the end
    double across = 0.0, along = 0.0, shear = 0.0;
    double across0 = 0.0, along0 = 0.0;  // before the clamp
    bool left_play = false, noses_in = true, pass = false;
  };
  // Module 0 from `s0`, pinned if `pinned` (else its noses stay in), module
  // 1 from `s1` located, then the straps tightened, rail 0, 1, 2.
  Clamped RunClamped(const Start& s0, const Start& s1, bool pinned) {
    pin_m0_ = pinned;
    RunModuleZero(s0, pinned);
    pin_m0_ = false;
    RunModuleOne(s1);
    Clamped c;
    std::array<Pose, kRails> before;
    std::array<double, kRails> roll0{}, yaw0{};
    for (int r = 0; r < kRails; ++r)
      before[r] = BodyPose(rail_body_[r]), roll0[r] = RailRoll(r),
      yaw0[r] = RailYaw(r);
    for (int k = 0; k < 4 * kModules; ++k)
      c.across0 = std::max(c.across0, std::abs(HoleErr(k / 4, k % 4).x())),
      c.along0 = std::max(c.along0, std::abs(HoleErr(k / 4, k % 4).y()));
    const int ramp = static_cast<int>(0.4 / kTimestep);
    const int hold = static_cast<int>(0.2 / kTimestep);
    clamping_ = true;
    for (int r = 0; r < kRails; ++r)
      for (int i = 1; i <= ramp + hold; ++i) {
        clamp_f_[r] = clamp_scale_ * bay::strap_clamp::kPreload *
                      std::min(1.0, static_cast<double>(i) / ramp);
        Step(kM1Located, c.during);
        for (int m = 0; m < kModules; ++m)
          for (int h = 0; h < 4; ++h) {
            const Eigen::Vector2d e = HoleErr(m, h);
            c.across = std::max(c.across, std::abs(e.x()));
            c.along = std::max(c.along, std::abs(e.y()));
            c.left_play |= !bay::InsidePinPlay(e.x(), e.y());
          }
        for (int k = 0; k < kRails; ++k)
          c.droll_peak[k] =
              std::max(c.droll_peak[k], std::abs(RailRoll(k) - roll0[k]));
        if (pinned) c.shear = std::max(c.shear, PinShear());
      }
    const Pose p1 = BodyPose(rail_body_[1]);
    c.tension = bay::strap_clamp::PinLoads(p1.pos, p1.rot, clamp_f_[1],
                                           clamp_offset_, clamp_mu_).tension;
    clamping_ = false;
    clamp_f_.fill(0.0);
    for (int r = 0; r < kRails; ++r) {
      for (int i = 0; i < 6; ++i) data_->xfrc_applied[6 * rail_body_[r] + i] = 0.0;
      c.droll[r] = RailRoll(r) - roll0[r];
      c.dyaw[r] = RailYaw(r) - yaw0[r];
      c.dpos[r] = BodyPose(rail_body_[r]).pos - before[r].pos;
    }
    for (int k = pinned ? 4 : 0; k < 4 * kModules; ++k)
      c.noses_in &= data_->qpos[nose_z_qpos_[k / 4][k % 4]] > kRise - 0.0005;
    bool ok = !c.left_play && c.noses_in && c.during.diff01 < kPi / 180.0 &&
              c.during.diff12 < kPi / 180.0 &&
              c.shear < bay::strap_clamp::kPinShearRating;
    for (int r = 0; r < kRails; ++r)
      ok = ok && !c.during.TabOut(r) &&
           std::abs(RailYaw(r)) < bay::kRailPlayYaw;
    c.pass = ok;
    return c;
  }
  void PrintClamped(const Start& s0, const Start& s1, bool pinned,
                    const Clamped& c) const {
    double nose = 0.0, depth = 1.0, shift = 0.0;
    for (int k = 0; k < 4 * kModules; ++k)
      nose = std::max(nose, c.during.peak[k / 4][k % 4]);
    for (int r = 0; r < kRails; ++r)
      depth = std::min(depth, c.during.tab_depth[r]),
      shift = std::max(shift, c.during.tab_shift[r]);
    std::printf("clamp  tube %+.1f deg  %s  module 0 %-22s module 1 %-32s "
                "bolt x%.2f offset %+.1f mm mu %.2f\n",
                Deg(tube_turn_), pinned ? "(b) m0 pinned" : "(a) located  ",
                s0.name, s1.name, clamp_scale_, 1e3 * clamp_offset_,
                clamp_mu_);
    for (int r = 0; r < kRails; ++r)
      std::printf("  rail %d  droll %+.4f deg (peak %.4f)  dyaw %+.4f deg  "
                  "dpos x %+.4f y %+.4f z %+.4f mm\n",
                  r, Deg(c.droll[r]), Deg(c.droll_peak[r]), Deg(c.dyaw[r]),
                  1e3 * c.dpos[r].x(), 1e3 * c.dpos[r].y(),
                  1e3 * c.dpos[r].z());
    std::printf("  worst hole %.3f across %.3f along mm (play 2.200 / 3.650; "
                "%.3f / %.3f before) %s  roll diff m0 %.3f m1 %.3f deg  tabs %s (depth >= %.2f, "
                "off axis <= %.2f mm)  nose peak %.0f N %s  pin shear %.0f N "
                "(rating %.0f)  rail 1 tension %.0f / %.0f N  %s\n",
                1e3 * c.across, 1e3 * c.along, 1e3 * c.across0, 1e3 * c.along0,
                c.left_play ? "OUTSIDE" : "inside", Deg(c.during.diff01),
                Deg(c.during.diff12),
                c.during.TabOut(0) || c.during.TabOut(1) || c.during.TabOut(2)
                    ? "OUT" : "in",
                1e3 * depth, 1e3 * shift, nose,
                c.noses_in ? "in" : "NOT IN", c.shear,
                bay::strap_clamp::kPinShearRating, c.tension[0],
                c.tension[1], c.pass ? "PASS" : "FAIL");
  }

  // Task 265: the clamp; module 0's pins (with_pins_ builds them).
  bool with_pins_ = false, pin_m0_ = false, clamping_ = false;
  std::array<double, kRails> clamp_f_{};
  double clamp_scale_ = 1.0, clamp_offset_ = 0.0,
         clamp_mu_ = bay::kLocateFriction;
  std::array<int, 4> pin_eq_{-1, -1, -1, -1};

  // Task 263: the tube's turn round its axis (radians, + turns the holes
  // towards +X), the blind setter (a module set level in the world, centred
  // over the axis, whatever the rails' roll), the aim's shortfall recorded
  // rather than expected, and module 1 located +X first.
  double tube_turn_ = 0.0, gravity_ = 0.0;
  bool blind_ = false, strict_ = true, plus_x_first_ = false;

  cell::ModelPtr model_;
  cell::DataPtr data_, saved_;
  TwoRun base_;
  std::array<std::array<double, 3>, 4> saved_nose_pos_{};
  std::array<int, kRails> rail_body_{}, rail_qpos_{};
  std::array<int, kModules> module_body_{}, module_qpos_{}, module_dof_{};
  std::array<std::array<int, 4>, kModules> nose_body_{}, nose_act_{},
      nose_z_qpos_{};
};

// Task 263's grid: module 0 centred and from the worst, module 1 centred,
// from the worst and from its mirror after each, module 0's pins in.
const Plan& TurnPlan() {
  const Start& mirror = ModuleOneStarts().back();
  static const Plan plan = {{kCentred, {kCentred, kWorst, mirror}},
                            {kWorst, {kCentred, kWorst, mirror}}};
  return plan;
}

// By hand: the grid at each tube angle of SBA_TUBE_TURN_DEG (degrees, comma
// separated), with the setter SBA_SETTER ("sees", "blind"; both if unset),
// module 1 located +X first if SBA_PLUS_X_FIRST is set:
//   bazel-bin/bay/locate_physics_test --gtest_also_run_disabled_tests \
//     --gtest_filter='*TubeTurnSweep'
TEST_F(SharedRailTest, DISABLED_TubeTurnSweep) {
  const char* degs = std::getenv("SBA_TUBE_TURN_DEG");
  const char* setter = std::getenv("SBA_SETTER");
  plus_x_first_ = std::getenv("SBA_PLUS_X_FIRST") != nullptr;
  std::string list = degs ? degs : "0.8,-0.8";
  for (size_t at = 0; at < list.size();) {
    size_t end = list.find(',', at);
    if (end == std::string::npos) end = list.size();
    const double deg = std::atof(list.substr(at, end - at).c_str());
    for (const bool blind : {false, true}) {
      if (setter && std::string(setter) != (blind ? "blind" : "sees")) continue;
      const std::vector<bool> pass = RunTurned(deg, blind, TurnPlan());
      std::printf("tube %+.1f deg %s: %d of %zu pass\n", deg,
                  blind ? "blind" : "sees rails",
                  static_cast<int>(std::count(pass.begin(), pass.end(), true)),
                  pass.size());
    }
    at = end + 1;
  }
}

#if defined(SBA_TUBE_TURN_WEEKLY)
// Task 263's weekly twin (//bay:tube_turn_physics_weekly_test): the grid with
// the tube held turned +0.8 and -0.8 degrees (the holder's limit), rails on
// at the tube's angle, for each setter; then R4 on a level tube.
TEST_F(SharedRailTest, TubeAtTheHoldersLimitSetterSeesTheRails) {
  for (const double deg : {0.8, -0.8}) {
    const std::vector<bool> pass = RunTurned(deg, false, TurnPlan());
    EXPECT_EQ(std::count(pass.begin(), pass.end(), false), 0) << deg;
  }
}

// The blind setter fails at the holder's limit: module 1 lands on rails
// that module 0 left apart and turns them more than 1 degree apart, and at
// +0.8 its holes leave the pins' play from the mirror start.
TEST_F(SharedRailTest, TubeAtTheHoldersLimitBlindSetter) {
  EXPECT_EQ(RunTurned(0.8, true, TurnPlan()),
            std::vector<bool>({true, true, false, false, false, false}));
  EXPECT_EQ(RunTurned(-0.8, true, TurnPlan()),
            std::vector<bool>({true, true, true, false, false, false}));
}

// R4: on a level tube, module 1 located +X first (the order mirrored, so
// the two modules alternate). The order sets the sign: after module 0
// centred, module 1 turns the rails - instead of +; after module 0 from the
// worst (rails turned +), module 1 from the worst turns them back against
// it, 1.52 degrees apart, and a hole leaves the pins' play.
TEST_F(SharedRailTest, LevelTubeModuleOneLocatedPlusXFirst) {
  plus_x_first_ = true;
  EXPECT_EQ(RunTurned(0.0, false, TurnPlan()),
            std::vector<bool>({true, true, true, true, false, true}));
}
#elif defined(SBA_STRAP_CLAMP_WEEKLY)
// Task 265 (//bay:strap_clamp_physics_weekly_test): the scene with module 0's
// pins built in.
class StrapClampTest : public SharedRailTest {
 protected:
  void SetUp() override {
    with_pins_ = true;
    SharedRailTest::SetUp();
  }
  // 263's two tightest starts at `deg`, clamped at (a) and (b).
  std::vector<bool> Grid(double deg) {
    tube_turn_ = deg * kPi / 180.0;
    blind_ = false;
    strict_ = false;
    const Start& mirror = ModuleOneStarts().back();
    std::vector<bool> out;
    for (const bool pinned : {false, true})
      for (const auto& [s0, s1] : {std::pair{kWorst, kWorst},
                                   std::pair{kCentred, mirror}}) {
        const Clamped c = RunClamped(s0, s1, pinned);
        PrintClamped(s0, s1, pinned, c);
        out.push_back(c.pass);
      }
    return out;
  }
};

// R2: the straps tightened after both modules are located and after module 0
// is pinned, the tube level and at the holder's +/-0.8 degrees.
TEST_F(StrapClampTest, StrapsTightenedUnderTheModules) {
  for (const double deg : {0.0, 0.8, -0.8})
    EXPECT_EQ(Grid(deg), std::vector<bool>(4, true)) << deg;
}

// By hand (R4): the grid at each SBA_CLAMP_TUBE_DEG (comma separated,
// default 0) with the bolt's offset in its hole SBA_CLAMP_OFFSET_MM, its
// torque scaled by SBA_CLAMP_TORQUE and the band's friction SBA_CLAMP_MU:
//   bazel-bin/bay/strap_clamp_physics_weekly_test \
//     --gtest_also_run_disabled_tests --gtest_filter='*ClampSweep'
TEST_F(StrapClampTest, DISABLED_ClampSweep) {
  const auto env = [](const char* n, double d) {
    const char* v = std::getenv(n);
    return v ? std::atof(v) : d;
  };
  clamp_offset_ = env("SBA_CLAMP_OFFSET_MM", 0.0) / 1e3;
  clamp_scale_ = env("SBA_CLAMP_TORQUE", 1.0);
  clamp_mu_ = env("SBA_CLAMP_MU", bay::kLocateFriction);
  const char* degs = std::getenv("SBA_CLAMP_TUBE_DEG");
  const std::string list = degs ? degs : "0";
  for (size_t at = 0; at < list.size();) {
    size_t end = list.find(',', at);
    if (end == std::string::npos) end = list.size();
    const std::vector<bool> pass =
        Grid(std::atof(list.substr(at, end - at).c_str()));
    std::printf("%d of %zu pass\n",
                static_cast<int>(std::count(pass.begin(), pass.end(), true)),
                pass.size());
    at = end + 1;
  }
}
#elif defined(SBA_SHARED_RAIL_WEEKLY)
// The weekly twin (//bay:shared_rail_physics_weekly_test, 260 s): module 0
// centred and from the worst, module 1 from each of the six after each.
const Plan& Full() {
  static const Plan plan = {{kCentred, ModuleOneStarts()},
                            {kWorst, ModuleOneStarts()}};
  return plan;
}

TEST_F(SharedRailTest, SecondModuleOnTheSharedRailWithTheFirstPinned) {
  RunAll(Full(), false);
}

// R3: module 0's noses withdrawn before module 1 is set.
TEST_F(SharedRailTest, SecondModuleOnTheSharedRailWithTheFirstUnpinned) {
  RunAll(Full(), true);
}
#else
// On a push (in //bay:locate_physics_test), the three runs that set the
// weekly twin's tightest margins, module 0's pins in: the shared rail's
// largest difference from the third and the largest common turn (module 0
// from the worst, module 1 from 3.5 across and its mirror) and the largest
// hole error across (module 0 centred, module 1 from the mirror).
TEST_F(SharedRailTest, SecondModuleOnTheSharedRailWithTheFirstPinned) {
  const Start& mirror = ModuleOneStarts().back();
  RunAll({{kWorst, {kWorst, mirror}}, {kCentred, {mirror}}}, false);
}

// Task 263 on a push: the two runs of the tube at the holder's limit with
// the tightest margins, setter that sees the rails: the largest difference
// between module 1's rails (+0.8, both from the worst) and the largest hole
// error across (-0.8, module 0 centred, module 1 from the mirror).
TEST_F(SharedRailTest, TubeAtTheHoldersLimitTightestRuns) {
  const Start& mirror = ModuleOneStarts().back();
  EXPECT_EQ(RunTurned(0.8, false, {{kWorst, {kWorst}}}),
            std::vector<bool>({true}));
  EXPECT_EQ(RunTurned(-0.8, false, {{kCentred, {mirror}}}),
            std::vector<bool>({true}));
}
#endif

}  // namespace
