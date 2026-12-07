// Task 264's two opt-in fields (layout/layout_parts.h): an arm's
// move_servo_inertia, which makes ArmDynamics count h (kv + damping) qdd on
// each axis, the implicitfast integrator's share of a physics servo at the
// physics run's timestep; and a track's overtravel_m, the stops beyond its
// stroke in a physics model only. Absent, neither changes a figure.

#include <array>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <memory>
#include <optional>
#include <string>

#include <gtest/gtest.h>
#include <mujoco/mujoco.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_torque.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace {

std::string LayoutPath(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  return std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
}

Layout Load(const std::string& name) {
  std::string error;
  std::optional<Layout> layout = LoadLayout(LayoutPath(name), &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout ? *layout : Layout{};
}

int ArmIndex(const Layout& layout, const std::string& name) {
  for (size_t i = 0; i < layout.arms.size(); ++i) {
    if (layout.arms[i].name == name) return static_cast<int>(i);
  }
  return -1;
}

// The error LoadLayout gives for rover_cell_v14 with `edit` applied to arm
// pin_arm_b's JSON object ("" when it loads).
std::string LoadEdited(void (*edit)(nlohmann::json&)) {
  std::ifstream in(LayoutPath("rover_cell_v14"));
  nlohmann::json j = nlohmann::json::parse(in);
  for (auto& a : j["arms"]) {
    if (a["name"] == "pin_arm_b") edit(a);
  }
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/rover_cell_v14.json";
  std::ofstream(path) << j.dump();
  std::string error;
  LoadLayout(path, &error);
  return error;
}

TEST(ServoInertia, TheTimestepIsThePhysicsRuns) {
  EXPECT_EQ(kServoTimestep, PhysicsOptions{}.timestep);
}

TEST(ServoInertia, FieldsAreRead) {
  EXPECT_EQ(LoadEdited([](nlohmann::json& a) { a["move_servo_inertia"] = true; }), "");
  EXPECT_EQ(LoadEdited([](nlohmann::json& a) { a["track"]["overtravel_m"] = 0.01; }), "");
  EXPECT_NE(LoadEdited([](nlohmann::json& a) { a["track"]["overtravel_m"] = 0.2; }), "");
  EXPECT_NE(LoadEdited([](nlohmann::json& a) { a["track"]["overtravel_m"] = -0.01; }), "");
  EXPECT_NE(LoadEdited([](nlohmann::json& a) {
              a.erase("move_torque_limit");
              a.erase("move_time_optimal");
              a["move_servo_inertia"] = true;
            }),
            "");
  const Layout layout = Load("rover_cell_v14");
  for (const ArmUse& a : layout.arms) {
    EXPECT_FALSE(a.move_servo_inertia) << a.name;
    if (a.track) EXPECT_EQ(a.track->overtravel_m, 0.0) << a.name;
  }
}

// Each axis's force gains exactly h (kv + damping) times its acceleration, kv
// and damping as the physics model has them; the track's is h kTrackKv.
TEST(ServoInertia, InverseDynamicsCountTheServo) {
  Layout layout = Load("rover_cell_v14");
  const int i = ArmIndex(layout, "pin_arm_b");
  ASSERT_GE(i, 0);
  const ArmUse& arm = layout.arms[i];
  std::string error;
  std::unique_ptr<ArmDynamics> plain =
      ArmDynamics::Create(layout, ModelPaths::FromEnvironment(), arm.name, &error);
  ASSERT_TRUE(plain) << error;
  Layout opted = layout;
  opted.arms[i].move_servo_inertia = true;
  std::unique_ptr<ArmDynamics> servo =
      ArmDynamics::Create(opted, ModelPaths::FromEnvironment(), arm.name, &error);
  ASSERT_TRUE(servo) << error;

  // The model's own gains and damping, read here apart from ArmDynamics.
  LayoutState state;
  state.physics_arm = arm.name;
  state.carried_take = 0;
  ModelPtr model = LoadLayoutModel(layout, state, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(model) << error;
  const LayoutHandles h = FindHandles(*model, layout);
  const ArmHandle& handle = h.arms[i];
  std::array<double, 7> expected{};
  for (int j = 0; j < 7; ++j) {
    const int dof = j < 6 ? handle.dof[j] : handle.track_dof;
    const std::string motor = j < 6 ? arm.name + "_arm_motor_" + std::to_string(j + 1)
                                    : arm.name + "_track_motor";
    const int act = mj_name2id(model.get(), mjOBJ_ACTUATOR, motor.c_str());
    ASSERT_GE(act, 0) << motor;
    expected[j] =
        kServoTimestep * (-model->actuator_biasprm[mjNBIAS * act + 2] + model->dof_damping[dof]);
  }
  EXPECT_NEAR(expected[6], kServoTimestep * kTrackKv, 1e-9);
  EXPECT_GT(expected[0], 1.0);  // A KR 20's joint 1: kv of order 1e4 N m s.

  Config q{};
  for (int j = 0; j < 6; ++j) q[j] = arm.wait_joints_deg[j] * M_PI / 180.0;
  q[6] = arm.wait_track;
  const Config zero{};
  for (int j = 0; j < 7; ++j) {
    Config a{};
    a[j] = 2.0;
    std::array<double, 7> f0{}, f1{};
    ASSERT_TRUE(plain->Inverse(arm.first_tool, "", q, zero, a, &f0, &error)) << error;
    ASSERT_TRUE(servo->Inverse(arm.first_tool, "", q, zero, a, &f1, &error)) << error;
    for (int k = 0; k < 7; ++k) {
      const double want = k == j ? 2.0 * expected[j] : 0.0;
      EXPECT_NEAR(f1[k] - f0[k], want, 1e-6 * (1.0 + std::abs(f0[k]))) << j << " " << k;
    }
  }
}

// overtravel_m widens the slide's range in a physics model only; absent, the
// model's text is as before.
TEST(ServoInertia, OvertravelIsAPhysicsModelsOnly) {
  Layout layout = Load("rover_cell_v14");
  const int i = ArmIndex(layout, "pin_arm_b");
  ASSERT_GE(i, 0);
  const std::string arm = layout.arms[i].name;
  LayoutState physics;
  physics.physics_arm = arm;
  physics.carried_take = 0;
  const LayoutState check;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  std::string error;
  const std::string physics_before = BuildLayoutXml(layout, physics, paths, &error);
  const std::string check_before = BuildLayoutXml(layout, check, paths, &error);
  auto range = [&](const Layout& l, const LayoutState& s, double* lo, double* hi) {
    ModelPtr m = LoadLayoutModel(l, s, paths, &error);
    ASSERT_TRUE(m) << error;
    const int jnt = mj_name2id(m.get(), mjOBJ_JOINT, (arm + "_track").c_str());
    ASSERT_GE(jnt, 0);
    *lo = m->jnt_range[2 * jnt];
    *hi = m->jnt_range[2 * jnt + 1];
  };
  const Track t = *layout.arms[i].track;
  layout.arms[i].track->overtravel_m = 0.01;
  double lo = 0, hi = 0;
  range(layout, physics, &lo, &hi);
  EXPECT_NEAR(lo, t.lo - 0.01, 1e-12);
  EXPECT_NEAR(hi, t.hi + 0.01, 1e-12);
  range(layout, check, &lo, &hi);
  EXPECT_EQ(lo, t.lo);
  EXPECT_EQ(hi, t.hi);
  EXPECT_EQ(BuildLayoutXml(layout, check, paths, &error), check_before);
  EXPECT_NE(BuildLayoutXml(layout, physics, paths, &error), physics_before);
  layout.arms[i].track->overtravel_m = 0.0;
  EXPECT_EQ(BuildLayoutXml(layout, physics, paths, &error), physics_before);
}

}  // namespace
}  // namespace cell::layout
