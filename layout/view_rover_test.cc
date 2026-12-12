// Task 432: the cell's viewer draws the rover with the rover's look
// (viewer/rover_look.h) in place of its checked boxes, which stay in the
// model unchanged: the look's shapes in its order and its colours, the
// chassis on rover_body's footprint, a cradle at each saddle.
#include "layout/view_rover.h"

#include <cmath>
#include <cstdlib>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "viewer/rover_look.h"

namespace cell::layout {
namespace {

constexpr char kChosen[] = "rover_cell_line_o";

struct Scene {
  ModelPtr model;
  DataPtr data;
  mjvScene scene;
  Scene() { mjv_defaultScene(&scene); }
  ~Scene() { mjv_freeScene(&scene); }
};

void Load(const std::string& name, Scene* s) {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string error;
  const std::optional<Layout> layout = LoadLayout(
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json", &error);
  ASSERT_TRUE(layout.has_value()) << error;
  LayoutState state;
  state.rails = BayRails(*layout);
  state.modules = BayModules(*layout);
  s->model = LoadLayoutModel(*layout, state, ModelPaths::FromEnvironment(), &error);
  ASSERT_NE(s->model, nullptr) << error;
  s->data = MakeData(*s->model);
  mj_forward(s->model.get(), s->data.get());
  mjv_makeScene(s->model.get(), &s->scene, 20000);
  mjvOption option;
  mjv_defaultOption(&option);
  mjvCamera camera;
  mjv_defaultCamera(&camera);
  mjvPerturb perturb;
  mjv_defaultPerturb(&perturb);
  mjv_updateScene(s->model.get(), s->data.get(), &option, &perturb, &camera, mjCAT_ALL, &s->scene);
}

int Named(const mjModel& m, const char* name) { return mj_name2id(&m, mjOBJ_GEOM, name); }

TEST(ViewRover, TheChosenCellsRoverIsTheLooks) {
  Scene s;
  Load(kChosen, &s);
  const mjModel& m = *s.model;
  const RoverPicture picture(m);
  ASSERT_TRUE(picture.active());
  const int body = Named(m, "holder_rover_body");
  ASSERT_GE(body, 0);
  // The model keeps its checked boxes; the picture takes them from the scene.
  const int before = s.scene.ngeom;
  int shown_before = 0;
  for (int i = 0; i < s.scene.ngeom; ++i) {
    const mjvGeom& g = s.scene.geoms[i];
    for (int h : picture.hidden()) shown_before += g.objtype == mjOBJ_GEOM && g.objid == h ? 1 : 0;
  }
  EXPECT_EQ(shown_before, static_cast<int>(picture.hidden().size()));
  picture.Draw(m, *s.data, &s.scene);

  const rover_look::Dims& d = picture.dims();
  EXPECT_NEAR(d.width, 2.0 * m.geom_size[3 * body], 1e-12);
  EXPECT_NEAR(d.length, 2.0 * m.geom_size[3 * body + 1], 1e-12);
  // The drawn wheel is the checked one (task 436): the envelope's 0.728 m tyre.
  const int wheel = Named(m, "holder_rover_wheel_ylo_neg");
  ASSERT_GE(wheel, 0);
  EXPECT_NEAR(d.wheel_radius, m.geom_size[3 * wheel + 2], 1e-12);
  EXPECT_NEAR(d.wheel_half_width, m.geom_size[3 * wheel], 1e-12);
  EXPECT_NEAR(2.0 * d.wheel_radius, 0.728, 1e-9);
  ASSERT_EQ(d.mast_y.size(), 2u);
  const std::vector<rover_look::Shape> expected = rover_look::Rover(d, 0.062);

  std::vector<const mjvGeom*> drawn;
  for (int i = 0; i < s.scene.ngeom; ++i) {
    const mjvGeom& g = s.scene.geoms[i];
    if (g.objtype != mjOBJ_GEOM) continue;
    for (int h : picture.hidden()) {
      if (g.objid == h && h != body) ADD_FAILURE() << "a checked rover box is still drawn: " << h;
    }
    if (g.objid == body) drawn.push_back(&g);
  }
  ASSERT_EQ(drawn.size(), expected.size());
  EXPECT_EQ(s.scene.ngeom, before - shown_before + static_cast<int>(expected.size()));
  const mjtNum* centre = s.data->geom_xpos + 3 * body;
  for (size_t k = 0; k < drawn.size(); ++k) {
    const mjvGeom& g = *drawn[k];
    const rover_look::Shape& e = expected[k];
    const std::array<float, 4> c = rover_look::ColourOf(e.material);
    for (int i = 0; i < 4; ++i) EXPECT_FLOAT_EQ(g.rgba[i], c[i]) << "shape " << k << " rgba " << i;
    EXPECT_EQ(g.type, e.kind == rover_look::Kind::kBox ? mjGEOM_BOX : mjGEOM_CYLINDER) << k;
    if (e.frame == rover_look::Frame::kCradle) continue;
    const double size[3] = {e.size[0], e.kind == rover_look::Kind::kBox ? e.size[1] : e.size[0],
                            e.kind == rover_look::Kind::kBox ? e.size[2] : e.size[1]};
    for (int i = 0; i < 3; ++i) EXPECT_NEAR(g.size[i], size[i], 1e-5) << "shape " << k;
    // The model's rover stands axis-aligned: the look's place is the body's centre on the floor
    // plus its own.
    EXPECT_NEAR(g.pos[0], centre[0] + e.pos[0], 1e-4) << k;
    EXPECT_NEAR(g.pos[1], centre[1] + e.pos[1], 1e-4) << k;
    EXPECT_NEAR(g.pos[2], e.pos[2], 1e-4) << k;
  }
  // Each cradle sits under the tube at its saddle, at the tube's axis height.
  int cradles = 0;
  for (size_t k = 0; k < drawn.size(); ++k) {
    if (expected[k].frame != rover_look::Frame::kCradle ||
        expected[k].material != rover_look::Material::kCradle || expected[k].pos[0] != 0.0) {
      continue;
    }
    const int saddle =
        Named(m, ("holder_rover_saddle_" + std::to_string(cradles < 1 ? 3 : 7)).c_str());
    ASSERT_GE(saddle, 0);
    EXPECT_NEAR(drawn[k]->pos[1], s.data->geom_xpos[3 * saddle + 1], 1e-4);
    EXPECT_NEAR(drawn[k]->pos[2], 1.85 - 0.062 - 0.03, 1e-3);  // the layout's tube axis, 1.85 m
    ++cradles;
  }
  EXPECT_EQ(cradles, 2);
}

}  // namespace
}  // namespace cell::layout
