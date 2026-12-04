// Run 163's probe (branch org/163-the-rover-cell-re-based-on, not for main):
// the laden rover's drive-out along the lane against each station.
//
//   bazel run --config=agent //layout:drive_out_r1 -- rover_cell_r1 [step_m]
//
// The finished bay (the scene's bay_out set: tube, rails, modules) and the
// rover (body, masts, cradles) move together along -Y from the last stage's
// place along the layout's bay_out path; every other geom is grouped by its
// owner (an arm's links, carriage, beam and tools; an item; a platform) and
// the least distance from the moving set to each group is printed, with
// every arm at its wait pose and again at its stow pose. Also at the rover's
// position error across (+-position_error_across_m). One CSV row per
// (pose, across, group): pose,across_m,group,least_m,pair.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <set>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_rover.h"
#include "layout/layout_scene.h"

namespace {

using cell::layout::LayoutScene;
using cell::layout::MovingGeom;
using cell::layout::Obstacle;
constexpr double kDeg = 3.14159265358979323846 / 180.0;

std::string Owner(const LayoutScene& s, const std::string& name) {
  std::string best;  // The longest arm name that prefixes it (module_arm_a over module_arm).
  for (int i = 0; i < s.ArmCount(); ++i) {
    const std::string& a = s.arm(i).use->name;
    if (name.rfind(a + "_", 0) == 0 && a.size() > best.size()) best = a;
  }
  if (!best.empty()) return best;
  if (name.rfind("item_", 0) == 0) {
    const std::string rest = name.substr(5);
    return "item " + rest.substr(0, rest.rfind('_'));
  }
  if (name.rfind("flat_rack_a", 0) == 0) return "platform a";
  if (name.rfind("flat_rack_b", 0) == 0) return "platform b";
  return "other " + name.substr(0, name.find('_'));
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: drive_out_r1 <layout> [step_m]\n");
    return 2;
  }
  const char* dir_env = std::getenv("LAYOUT_DIR");
  const std::string dir = dir_env ? dir_env : "rover_cell/layouts";
  const double step = argc > 2 ? std::atof(argv[2]) : 0.025;
  std::string error;
  auto layout = cell::layout::LoadLayout(dir + "/" + argv[1] + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  auto scene = LayoutScene::Load(*layout, cell::layout::ModelPaths::FromEnvironment(),
                                 layout->margins.joint_margin_deg, &error);
  if (!scene) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  const mjModel& m = scene->model();
  auto data = scene->MakeData();
  mjData* d = data.get();
  const auto& H = scene->handles();
  // What moves: the finished bay and the rover that carries it.
  std::vector<MovingGeom> moving =
      scene->WayMoving(cell::layout::WayKind::kBayOut);
  std::set<int> mov;
  for (const auto& g : moving) mov.insert(g.geom);
  for (int g : H.holder_geoms) {
    if (!mov.count(g)) moving.push_back({g, cell::layout::kHeld});
    mov.insert(g);
  }
  // The obstacles, grouped by owner.
  std::map<std::string, std::vector<Obstacle>> groups;
  for (int g = 0; g < m.ngeom; ++g) {
    if (mov.count(g)) continue;
    const std::string name = scene->GeomName(g);
    if (name.empty() || name.rfind("tube", 0) == 0 || name.rfind("bay", 0) == 0 ||
        name.rfind("pallet", 0) == 0 || name.rfind("probe", 0) == 0 ||
        name.rfind("floor", 0) == 0 || name.rfind("ground", 0) == 0)
      continue;
    groups[Owner(*scene, name)].push_back({g, 0u, 0u});
  }
  // The path: from the last stage's place along bay_out's offsets.
  double y0 = 0.0;
  if (layout->staging && !layout->staging->stages.empty())
    y0 = layout->staging->stages.back().tube_offset_m;
  std::vector<double> ys;
  const auto& path = layout->bay_out.path;
  for (size_t i = 0; i + 1 < path.size(); ++i) {
    const double a = path[i][1], b = path[i + 1][1];
    const int n = std::max(1, (int)std::ceil(std::fabs(b - a) / step));
    for (int k = (i == 0 ? 0 : 1); k <= n; ++k) ys.push_back(y0 + a + (b - a) * k / n);
  }
  const double err = cell::layout::RoverValue(*layout->rover, "position_error_across_m");
  std::printf("pose,across_m,group,least_m,at_y_offset,pair\n");
  for (const char* pose : {"wait", "stow"}) {
    for (int i = 0; i < scene->ArmCount(); ++i) {
      const auto* u = scene->arm(i).use;
      cell::layout::ArmPose p;
      const bool stow = std::string(pose) == "stow";
      for (int j = 0; j < 6; ++j)
        p.q[j] = (stow ? u->stow_joints_deg[j] : u->wait_joints_deg[j]) * kDeg;
      p.track = stow ? u->stow_track : u->wait_track;
      scene->SetPose(d, i, p);
    }
    mj_kinematics(&m, d);
    std::vector<std::array<double, 3>> orig;
    for (const auto& g : moving)
      orig.push_back({d->geom_xpos[3 * g.geom], d->geom_xpos[3 * g.geom + 1],
                      d->geom_xpos[3 * g.geom + 2]});
    for (double dx : {-err, 0.0, err}) {
      for (const auto& [name, obs] : groups) {
        double least = 1e9, at = 0.0;
        std::string pair;
        for (double y : ys) {
          for (size_t k = 0; k < moving.size(); ++k) {
            d->geom_xpos[3 * moving[k].geom] = orig[k][0] + dx;
            d->geom_xpos[3 * moving[k].geom + 1] = orig[k][1] + y;
          }
          const auto n = scene->LeastDistance(d, moving, obs, 2.0);
          if (n.distance < least) {
            least = n.distance;
            at = y;
            pair = scene->PairText(n);
          }
        }
        for (size_t k = 0; k < moving.size(); ++k) {
          d->geom_xpos[3 * moving[k].geom] = orig[k][0];
          d->geom_xpos[3 * moving[k].geom + 1] = orig[k][1];
        }
        std::printf("%s,%.3f,%s,%.4f,%.3f,\"%s\"\n", pose, dx, name.c_str(), least, at,
                    pair.c_str());
      }
    }
  }
  return 0;
}
