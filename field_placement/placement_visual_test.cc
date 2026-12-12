// Task 432: the field's scene draws its rover with the rover's look
// (viewer/rover_look.h): the look's colours as its materials, and the look's
// shapes, in its order, as the geoms that wear them.
#include "field_placement/placement_visual.h"

#include <cmath>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "field_placement/joint_model.h"
#include "field_placement/placement_model.h"
#include "field_placement/rover_machine.h"
#include "viewer/rover_look.h"

namespace cell::field_placement {
namespace {

mjModel* CompileVisual() {
  ModelSettings settings;
  settings.visual = true;
  char error[1000] = "";
  mjSpec* spec =
      mj_parseXMLString(PlacementXml(Draw{}, settings).c_str(), nullptr, error, sizeof(error));
  EXPECT_NE(spec, nullptr) << error;
  if (spec == nullptr) return nullptr;
  mjModel* model = mj_compile(spec, nullptr);
  mj_deleteSpec(spec);
  return model;
}

TEST(PlacementVisual, TheRoverIsTheLooks) {
  mjModel* m = CompileVisual();
  ASSERT_NE(m, nullptr);
  std::vector<int> look_materials;
  for (rover_look::Material material : rover_look::kMaterials) {
    const int id = mj_name2id(m, mjOBJ_MATERIAL, rover_look::NameOf(material));
    ASSERT_GE(id, 0) << rover_look::NameOf(material);
    look_materials.push_back(id);
    const std::array<float, 4> c = rover_look::ColourOf(material);
    for (int i = 0; i < 4; ++i) {
      EXPECT_NEAR(m->mat_rgba[4 * id + i], c[i], 1e-3)
          << rover_look::NameOf(material) << " rgba " << i;
    }
  }
  // The look's shapes: wheels (drive), chassis (rover), a cradle at each mast.
  std::vector<rover_look::Shape> expected = rover_look::Wheels(RoverLookDims());
  for (const rover_look::Shape& s : rover_look::Chassis(RoverLookDims())) expected.push_back(s);
  for (int side = -1; side <= 1; side += 2) {
    for (rover_look::Shape s : rover_look::Cradle(kTubeRadius)) {
      s.pos[1] += side * HoldHalfSpan();
      expected.push_back(s);
    }
  }
  std::vector<int> drawn;
  for (int g = 0; g < m->ngeom; ++g) {
    for (int id : look_materials) {
      if (m->geom_matid[g] == id) drawn.push_back(g);
    }
  }
  ASSERT_EQ(drawn.size(), expected.size());
  for (size_t k = 0; k < drawn.size(); ++k) {
    const int g = drawn[k];
    const rover_look::Shape& s = expected[k];
    EXPECT_EQ(m->geom_matid[g], mj_name2id(m, mjOBJ_MATERIAL, rover_look::NameOf(s.material))) << k;
    EXPECT_EQ(m->geom_type[g], s.kind == rover_look::Kind::kBox ? mjGEOM_BOX : mjGEOM_CYLINDER)
        << k;
    const int sizes = s.kind == rover_look::Kind::kBox ? 3 : 2;
    for (int i = 0; i < sizes; ++i) EXPECT_NEAR(m->geom_size[3 * g + i], s.size[i], 1e-4) << k;
    for (int i = 0; i < 3; ++i) EXPECT_NEAR(m->geom_pos[3 * g + i], s.pos[i], 1e-4) << k;
    EXPECT_EQ(m->geom_contype[g], 0);
    EXPECT_EQ(m->geom_conaffinity[g], 0);
  }
  // The scene's own body, under the look.
  EXPECT_NEAR(RoverLookDims().width, Rover().width, 1e-12);
  EXPECT_NEAR(RoverLookDims().length, Rover().length, 1e-12);
  mj_deleteModel(m);
}

}  // namespace
}  // namespace cell::field_placement
