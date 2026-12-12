// The physics state of the layout's model (layout/layout_model.h, Physics),
// on the chosen layout: what it adds and that it changes nothing else.
// Moved out of layout/layout_model_test.cc, which is at its size cap.

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>
#include <nlohmann/json.hpp>

#include "arm/arm_catalog.h"
#include "bay/bay_hardware.h"
#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_rover.h"

namespace cell::layout {
namespace {

std::string LayoutPath(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  return std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
}

std::string GeomName(const mjModel* m, int g) {
  const char* n = mj_id2name(m, mjOBJ_GEOM, g);
  if (n != nullptr) return n;
  const char* b = mj_id2name(m, mjOBJ_BODY, m->geom_bodyid[g]);
  return std::string("(geom ") + std::to_string(g) + " of " + (b != nullptr ? b : "?") + ")";
}

Eigen::Vector3d V(const mjtNum* p) { return {p[0], p[1], p[2]}; }
Eigen::Matrix3d M(const mjtNum* p) {
  Eigen::Matrix3d r;
  r << p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8];
  return r;
}

struct Built {
  ModelPtr model;
  DataPtr data;
  LayoutHandles handles;
};

Built Build(const Layout& layout, const LayoutState& state) {
  Built b;
  std::string error;
  b.model = LoadLayoutModel(layout, state, ModelPaths::FromEnvironment(), &error);
  EXPECT_TRUE(b.model) << error;
  if (!b.model) return b;
  b.data = MakeData(*b.model);
  EXPECT_EQ(b.model->nkey, 1);
  mj_resetDataKeyframe(b.model.get(), b.data.get(), 0);
  mj_forward(b.model.get(), b.data.get());
  b.handles = FindHandles(*b.model, layout);
  return b;
}

LayoutState Bay(int rails, int modules) {
  LayoutState s;
  s.rails = rails;
  s.modules = modules;
  return s;
}

// The physics state (layout/layout_model.h, Physics) adds the module arm's
// seven servos, the two welds and the free module, and changes nothing else:
// every geom and body of the plain state is there by name, of the same kind,
// size, mass and world pose, and the plain state has no motor, no weld and
// no free body, as before. Taken on the chosen flat rack layout with the bay
// as run 019 runs it: rails on, two modules set, two taken from the pallet.
TEST(Physics, AddsTheServosTheWeldsAndTheFreeModuleAndNothingElse) {
  std::string error;
  const std::optional<std::string> chosen = ReferenceLayout(VersionsPath(), &error);
  ASSERT_TRUE(chosen.has_value()) << error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(*chosen), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  LayoutState plain = Bay(10, 2);
  plain.pallet_modules = layout->pallets[0].modules - 2;
  LayoutState physics = plain;
  physics.physics_arm = layout->arms[0].name;
  physics.carried_take = 2;
  const std::string plain_text =
      BuildLayoutXml(*layout, plain, ModelPaths::FromEnvironment(), &error);
  EXPECT_EQ(plain_text.find("<actuator"), std::string::npos);
  EXPECT_EQ(plain_text.find("<equality"), std::string::npos);
  EXPECT_EQ(plain_text.find("freejoint"), std::string::npos);
  const Built a = Build(*layout, plain);
  const Built b = Build(*layout, physics);
  ASSERT_TRUE(a.model && b.model);
  const mjModel* ma = a.model.get();
  const mjModel* mb = b.model.get();
  EXPECT_EQ(ma->nu, 0);
  EXPECT_EQ(ma->neq, 0);
  ASSERT_EQ(mb->nu, 7);
  ASSERT_EQ(mb->neq, 2);
  const std::string arm = layout->arms[0].name;
  // models/arm.xml's gains, motor by motor (task 227: scaled with each
  // joint's inertia on KUKA's armature), and the track's.
  const double kp[6] = {6.66e6, 1.25e7, 8.9e6, 7.15e5, 8.62e5, 3.73e5};
  for (int k = 0; k < 6; ++k) {
    const std::string name = arm + "_arm_motor_" + std::to_string(k + 1);
    const int id = mj_name2id(mb, mjOBJ_ACTUATOR, name.c_str());
    ASSERT_GE(id, 0) << name;
    EXPECT_EQ(mb->actuator_gainprm[mjNGAIN * id], kp[k]) << name;
  }
  const int track = mj_name2id(mb, mjOBJ_ACTUATOR, (arm + "_track_motor").c_str());
  ASSERT_GE(track, 0);
  EXPECT_EQ(mb->actuator_gainprm[mjNGAIN * track], kTrackKp);
  EXPECT_EQ(mb->actuator_forcerange[2 * track + 1], TrackForce(*layout->arms[0].track));
  EXPECT_GE(mj_name2id(mb, mjOBJ_EQUALITY, "pallet_hold"), 0);
  EXPECT_GE(mj_name2id(mb, mjOBJ_EQUALITY, "suction"), 0);
  // The free module stands where the plain state's pallet module 2 stands,
  // with its mass.
  const int free_body = mj_name2id(mb, mjOBJ_BODY, "carried_module");
  const int pallet_body = mj_name2id(ma, mjOBJ_BODY, "pallet_module_2");
  ASSERT_GE(free_body, 0);
  ASSERT_GE(pallet_body, 0);
  EXPECT_EQ(mb->body_jntnum[free_body], 1);
  EXPECT_EQ(mb->jnt_type[mb->body_jntadr[free_body]], mjJNT_FREE);
  EXPECT_NEAR(mb->body_mass[free_body], ma->body_mass[pallet_body], 1e-9);
  EXPECT_LT((V(b.data->xpos + 3 * free_body) - V(a.data->xpos + 3 * pallet_body)).norm(), 1e-9);
  EXPECT_LT((M(b.data->xmat + 9 * free_body) - M(a.data->xmat + 9 * pallet_body)).norm(), 1e-9);
  // Everything else, by its body's name and its place among that body's
  // geoms (the KUKA's meshes have no names of their own).
  auto keys = [](const mjModel* m) {
    std::map<std::string, int> out;
    for (int g = 0; g < m->ngeom; ++g) {
      const int body = m->geom_bodyid[g];
      const char* n = mj_id2name(m, mjOBJ_BODY, body);
      out[std::string(n != nullptr ? n : "?") + "#" + std::to_string(g - m->body_geomadr[body])] =
          g;
    }
    return out;
  };
  const std::map<std::string, int> in_b = keys(mb);
  int geoms = 0;
  for (const auto& [key, g] : keys(ma)) {
    const std::string name = GeomName(ma, g) + " " + key;
    if (key.rfind("pallet_module_2#", 0) == 0) continue;
    auto it = in_b.find(key);
    ASSERT_NE(it, in_b.end()) << name;
    const int h = it->second;
    EXPECT_EQ(ma->geom_type[g], mb->geom_type[h]) << name;
    for (int i = 0; i < 3; ++i) {
      EXPECT_EQ(ma->geom_size[3 * g + i], mb->geom_size[3 * h + i]) << name;
    }
    EXPECT_LT((V(a.data->geom_xpos + 3 * g) - V(b.data->geom_xpos + 3 * h)).norm(), 1e-9) << name;
    ++geoms;
  }
  EXPECT_EQ(geoms + 9, mb->ngeom);  // The module's nine geoms are the free one's.
  for (int i = 1; i < ma->nbody; ++i) {
    const char* n = mj_id2name(ma, mjOBJ_BODY, i);
    if (n == nullptr || std::string(n).rfind("pallet_module_2", 0) == 0) continue;
    const int j = mj_name2id(mb, mjOBJ_BODY, n);
    ASSERT_GE(j, 0) << n;
    EXPECT_EQ(ma->body_mass[i], mb->body_mass[j]) << n;
  }
}

// A track's optional force_n and carriage_kg (task 255): absent, the servo's
// force range is kTrackForce and beam and carriage each carry half of
// mass_kg, as before; present, the servo's range is force_n and the carriage
// carries carriage_kg, the beam the rest. Nothing else changes.
TEST(Physics, ATracksForceAndCarriageMassAreItsOwn) {
  std::string error;
  std::optional<Layout> layout = LoadLayout(LayoutPath("rover_cell_v13"), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  Track& t = *layout->arms[0].track;
  ASSERT_EQ(t.force_n, 0.0);
  ASSERT_LT(t.carriage_kg, 0.0);
  LayoutState physics = Bay(10, 2);
  physics.pallet_modules = layout->pallets[0].modules - 2;
  physics.physics_arm = layout->arms[0].name;
  physics.carried_take = 2;
  const std::string arm = layout->arms[0].name;
  auto figures = [&](const Layout& l, double* force, double* carriage, double* beam) {
    const Built b = Build(l, physics);
    ASSERT_TRUE(b.model);
    const int motor = mj_name2id(b.model.get(), mjOBJ_ACTUATOR, (arm + "_track_motor").c_str());
    const int c = mj_name2id(b.model.get(), mjOBJ_BODY, (arm + "_carriage").c_str());
    const int w = mj_name2id(b.model.get(), mjOBJ_BODY, (arm + "_beam").c_str());
    ASSERT_GE(motor, 0);
    ASSERT_GE(c, 0);
    ASSERT_GE(w, 0);
    *force = b.model->actuator_forcerange[2 * motor + 1];
    EXPECT_EQ(b.model->actuator_forcerange[2 * motor], -*force);
    *carriage = b.model->body_mass[c];  // The carriage's own geom only (its arm is a child).
    *beam = b.model->body_mass[w];
  };
  const std::string before =
      BuildLayoutXml(*layout, physics, ModelPaths::FromEnvironment(), &error);
  double f0 = 0, c0 = 0, b0 = 0;
  figures(*layout, &f0, &c0, &b0);
  EXPECT_EQ(f0, kTrackForce);
  EXPECT_EQ(c0, t.mass_kg / 2.0);
  EXPECT_EQ(b0, t.mass_kg / 2.0);
  t.force_n = 10545.0;
  t.carriage_kg = 380.0;
  double f1 = 0, c1 = 0, b1 = 0;
  figures(*layout, &f1, &c1, &b1);
  EXPECT_EQ(f1, 10545.0);
  EXPECT_EQ(c1, 380.0);
  EXPECT_EQ(b1, t.mass_kg - 380.0);
  const std::string after = BuildLayoutXml(*layout, physics, ModelPaths::FromEnvironment(), &error);
  EXPECT_NE(before, after);
  t.force_n = 0.0;
  t.carriage_kg = -1.0;
  EXPECT_EQ(BuildLayoutXml(*layout, physics, ModelPaths::FromEnvironment(), &error), before);
}

// A line's arm stands on a fixed base and takes from its own pallet (run
// 291): on line F, module_arm_b's first take (module_take 2, the first point
// of the second pallet) has six motors and no track motor, and the free
// module stands where the second pallet's first place is.
TEST(Physics, ALineArmHasNoTrackAndTakesFromItsOwnPallet) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath("rover_cell_line_f"), &error);
  ASSERT_TRUE(layout.has_value()) << error;
  ASSERT_EQ(layout->pallets.size(), 2u);
  LayoutState physics = Bay(4, 1);
  physics.pallet_modules = layout->pallets[0].modules - 2;
  physics.physics_arm = "module_arm_b";
  physics.carried_take = 2;
  const Built b = Build(*layout, physics);
  ASSERT_TRUE(b.model);
  const mjModel* m = b.model.get();
  EXPECT_EQ(m->nu, 6);
  EXPECT_LT(mj_name2id(m, mjOBJ_ACTUATOR, "module_arm_b_track_motor"), 0);
  const int module = mj_name2id(m, mjOBJ_BODY, "carried_module");
  ASSERT_GE(module, 0);
  const Pallet& p = layout->pallets[1];
  const Eigen::Vector3d at = V(b.data->xpos + 3 * module);
  // The pallet's first place: its stack runs along its own y, turned by yaw.
  const double yaw = p.yaw_deg * 3.14159265358979 / 180.0;
  const double ly = (0 - (p.modules - 1) / 2.0) * p.pitch;
  EXPECT_NEAR(at.x(), p.pos[0] - ly * std::sin(yaw), 1e-6);
  EXPECT_NEAR(at.y(), p.pos[1] + ly * std::cos(yaw), 1e-6);
}

}  // namespace
}  // namespace cell::layout
