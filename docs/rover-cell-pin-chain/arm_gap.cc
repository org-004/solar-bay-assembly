// Task 251, R5: the least distance between two pin arms, each at a given pose, measured by the
// checker's own scene and distance function (layout/layout_scene.h: LayoutScene, Moving,
// MovesWith, LeastDistance; mj_geomDistance on the arms' link, carriage and pin-tool geoms).
// Nothing else of the cell is measured.
//
//   arm_gap <layout.json>  < lines "armA a1..a6 trackA armB b1..b6 trackB tag" (deg, m)
//
// Prints per line: tag, distance (m; 1.000 = nothing within a metre), the nearest pair.
// Build: bazel build --config=agent --check_visibility=false //docs/rover-cell-pin-chain:arm_gap
// (layout_check is visible only to //physics; nothing under layout/ is changed). Run from
// bazel-bin/layout/check_layout.runfiles/_main so that models/ resolves.
#include <cmath>
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>

#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_scene.h"

namespace L = cell::layout;

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: arm_gap <layout.json> < poses\n");
    return 2;
  }
  std::string error;
  const auto layout = L::LoadLayout(argv[1], &error);
  if (!layout) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 1;
  }
  const auto scene = L::LayoutScene::Load(*layout, L::ModelPaths::FromEnvironment(), 0.0, &error);
  if (!scene) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 1;
  }
  const mjModel& m = scene->model();
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    std::string an[2], tag;
    L::ArmPose pose[2];
    for (int k = 0; k < 2; ++k) {
      in >> an[k];
      for (int j = 0; j < 6; ++j) {
        double deg;
        in >> deg;
        pose[k].q[j] = deg * M_PI / 180.0;
      }
      in >> pose[k].track;
    }
    std::getline(in, tag);
    const int a = scene->ArmIndex(an[0]), b = scene->ArmIndex(an[1]);
    if (a < 0 || b < 0) {
      std::fprintf(stderr, "no arm in: %s\n", line.c_str());
      return 1;
    }
    auto d = scene->MakeData();
    scene->SetPose(d.get(), a, pose[0]);
    scene->SetPose(d.get(), b, pose[1]);
    mj_kinematics(&m, d.get());
    const auto moving = scene->Moving(a, "pin_tool", "");
    const std::vector<bool> with_b = scene->MovesWith(b);
    std::vector<L::Obstacle> obstacles;
    for (const L::MovingGeom& g : scene->Moving(b, "pin_tool", "")) {
      if (with_b[m.geom_bodyid[g.geom]]) obstacles.push_back({.geom = g.geom});
    }
    const L::Nearest n = scene->LeastDistance(d.get(), moving, obstacles);
    std::printf("%s\t%.4f\t%s\n", tag.c_str(), n.distance, scene->PairText(n).c_str());
  }
  return 0;
}
