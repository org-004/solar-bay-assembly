// The cell's viewer draws the platforms as built (layout/view/view_platform.h) in
// place of the flat racks' members and the boxes of the pedestals,
// presenters and rail magazine, which stay in the model unchanged; what it
// draws outside every checked box (the controls stands) keeps clear of every
// checked box.
#include "layout/view/view_platform.h"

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

namespace cell::layout {
namespace {

// The chosen line and the line the controls' places were checked on
// (docs/rover-cell-look/README.md).
const char* const kLines[] = {"rover_cell_line_q_strap",
                              "rover_cell_line_q_shaded_dock_seat_rails_hover",
                              "rover_cell_line_q_shaded_dock_seat_rails_hover_held"};

struct Scene {
  std::optional<Layout> layout;
  ModelPtr model;
  DataPtr data;
  mjvScene scene;
  Scene() { mjv_defaultScene(&scene); }
  ~Scene() { mjv_freeScene(&scene); }
};

void Load(const std::string& name, Scene* s) {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string error;
  s->layout = LoadLayout(
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json", &error);
  ASSERT_TRUE(s->layout.has_value()) << error;
  LayoutState state;
  state.rails = BayRails(*s->layout);
  state.modules = BayModules(*s->layout);
  s->model = LoadLayoutModel(*s->layout, state, ModelPaths::FromEnvironment(), &error);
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

bool StartsWith(const std::string& s, const char* prefix) { return s.rfind(prefix, 0) == 0; }

TEST(ViewPlatform, DrawsTheLinesPlatformsInPlaceOfTheirBoxes) {
  for (const char* line : kLines) {
    SCOPED_TRACE(line);
    Scene s;
    Load(line, &s);
    const mjModel& m = *s.model;
    const PlatformPicture picture(*s.layout, m);
    ASSERT_TRUE(picture.active());
    // Hidden: every rack member, the ten pedestals, four presenters, two
    // magazine lanes; nothing else.
    int racks = 0, pedestals = 0, presenters = 0, lanes = 0;
    for (int g : picture.hidden()) {
      const std::string n = mj_id2name(&m, mjOBJ_GEOM, g);
      racks += StartsWith(n, "flat_rack_") ? 1 : 0;
      pedestals += StartsWith(n, "item_pedestal_") ? 1 : 0;
      presenters += StartsWith(n, "item_rivet_presenter_") ? 1 : 0;
      lanes += StartsWith(n, "stock_rails_") ? 1 : 0;
    }
    EXPECT_EQ(racks, 10);
    EXPECT_EQ(pedestals, static_cast<int>(s.layout->arms.size()));
    EXPECT_EQ(presenters, 4);
    EXPECT_EQ(lanes, 2);
    EXPECT_EQ(racks + pedestals + presenters + lanes, static_cast<int>(picture.hidden().size()));

    const int before = s.scene.ngeom;
    int shown = 0;
    for (int i = 0; i < before; ++i) {
      for (int h : picture.hidden()) {
        shown += s.scene.geoms[i].objtype == mjOBJ_GEOM && s.scene.geoms[i].objid == h ? 1 : 0;
      }
    }
    picture.Draw(m, *s.data, &s.scene);
    EXPECT_EQ(s.scene.ngeom - (before - shown), static_cast<int>(picture.fixed().size()));

    // Two controls stands, each 50 mm clear of every checked box but the
    // floor and the arms'.
    ASSERT_EQ(picture.unchecked().size(), 2u);
    for (const PlatformPicture::Unchecked& u : picture.unchecked()) {
      for (int g = 0; g < m.ngeom; ++g) {
        const char* raw = mj_id2name(&m, mjOBJ_GEOM, g);
        const std::string n = raw != nullptr ? raw : "";
        // Bodies straight under the world (racks, items, stocks, pallets, the
        // holder, the arms' bases); not the floor, not what moves (the plan's
        // verify on a copy covers the arms: docs/rover-cell-look/README.md).
        if (StartsWith(n, "flat_rack_")) continue;  // what the stand stands on
        if (m.geom_type[g] == mjGEOM_PLANE || m.geom_bodyid[g] == 0 ||
            m.body_parentid[m.geom_bodyid[g]] != 0) {
          continue;
        }
        bool apart = false;
        for (int k = 0; k < 3; ++k) {
          double extent = 0.0;
          for (int j = 0; j < 3; ++j) {
            extent += std::abs(s.data->geom_xmat[9 * g + 3 * k + j]) * m.geom_size[3 * g + j];
          }
          const double c = s.data->geom_xpos[3 * g + k];
          apart = apart || c + extent + 0.05 <= u.lo[k] || c - extent - 0.05 >= u.hi[k];
        }
        EXPECT_TRUE(apart) << u.name << " within 50 mm of " << n;
      }
    }
  }
}

}  // namespace
}  // namespace cell::layout
