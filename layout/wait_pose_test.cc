// Each arm's tool at its wait pose against the arm's own links (run 173).
// The checker measures a held part against its own arm's links, never the
// tool; run 154 found rover_cell_v4's pin arms waiting with the pin tool
// 0.034 to 0.138 m inside their base and link 1, and folded them in
// rover_cell_v5. This test holds that finding: v4's fault is seen, v5 and
// the rover-beneath cell rover_cell_v6 keep every waiting tool clear of its
// own arm's links but the wrist that carries it (LayoutScene::LinksForHeld,
// and link 5, beside the tool at any pose) by kOwnArm: an arm and its tool
// are one machine, so C16's 0.050 m between two objects is not the limit
// (the bolt arm's nutrunner waits 0.044 m from its link 4 in v5 and v6).

#include <cstdlib>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

constexpr double kOwnArm = 0.015;

struct Least {
  std::string arm;
  double distance = 1e9;
};

// The least distance over the arms of `name` from the first tool on the
// flange, every arm at its wait pose, to the arm's own links.
Least ToolToOwnLinks(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  if (!layout) return {};
  auto scene = LayoutScene::Load(*layout, ModelPaths::FromEnvironment(), 5.0, &error);
  EXPECT_NE(scene, nullptr) << error;
  if (!scene) return {};
  DataPtr d = scene->MakeData();
  Least least;
  for (int i = 0; i < scene->ArmCount(); ++i) {
    const ArmHandle& h = scene->handles().arms[i];
    const auto tool = h.tool_geoms.find(layout->arms[i].first_tool);
    if (tool == h.tool_geoms.end()) continue;
    std::vector<MovingGeom> moving;
    for (int g : tool->second) moving.push_back({g, 0u});
    std::vector<Obstacle> links;
    for (int g : scene->LinksForHeld(i)) {
      // Link 5 carries joint 6 and the flange: the tool is beside it at any
      // pose, so the pose cannot move the tool into it.
      const char* n = mj_id2name(&scene->model(), mjOBJ_GEOM, g);
      if (n == nullptr || std::string(n).find("link_5") == std::string::npos) {
        links.push_back({g, 0u, 0u});
      }
    }
    const Nearest n = scene->LeastDistance(d.get(), moving, links, 1.0);
    const char* g = n.obstacle >= 0 ? mj_id2name(&scene->model(), mjOBJ_GEOM, n.obstacle) : nullptr;
    std::printf("%s %s: tool %s %.4f m from its own links (%s)\n", name.c_str(),
                h.name.c_str(), tool->first.c_str(), n.distance, g != nullptr ? g : "?");
    if (n.distance < least.distance) least = {h.name, n.distance};
  }
  return least;
}

TEST(WaitPose, V4sPinToolIsInsideItsOwnArm) {
  const Least l = ToolToOwnLinks("rover_cell_v4");
  EXPECT_LT(l.distance, 0.0) << l.arm;
}

TEST(WaitPose, EveryToolIsClearOfItsOwnArm) {
  for (const char* name : {"rover_cell_v5", "rover_cell_v6"}) {
    const Least l = ToolToOwnLinks(name);
    EXPECT_GE(l.distance, kOwnArm) << name << ": " << l.arm;
  }
}

}  // namespace
}  // namespace cell::layout
