// shade_envelope (task 493): what the site's shade must clear over a layout's
// committed plan. The cell is assumed to work in shade set up on site, which is
// not part of the product (the owner, 2026-12-10); this gives the highest point
// any arm reaches (its links, carriage, the tool on its flange and the part it
// holds) and the plan-view extent of the arms' sweeps, as a whole, by platform
// (rack) and by arm. Each geom is bounded by its world box: a box or an
// ellipsoid by its rotated half sizes, a capsule or cylinder by its axis and
// radius, a sphere by its radius, a mesh by its vertices, so the figures are
// the geoms' own or above them (never under). Played at every
// multiple of the plan's sample_s and its end. Exit 0, 2 on an error.
//   bazel run //layout:shade_envelope -- <name> [--plan PATH]
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr ? v : fallback;
}

struct Extent {
  std::array<double, 3> lo{kBig, kBig, kBig}, hi{-kBig, -kBig, -kBig};
  double top_t = 0.0;
  std::string top_geom;
  static constexpr double kBig = std::numeric_limits<double>::max();
  void Add(const std::array<double, 3>& a, const std::array<double, 3>& b, double t,
           const std::string& geom) {
    for (int i = 0; i < 3; ++i) lo[i] = std::min(lo[i], a[i]);
    if (b[2] > hi[2]) {
      top_t = t;
      top_geom = geom;
    }
    for (int i = 0; i < 3; ++i) hi[i] = std::max(hi[i], b[i]);
  }
  void Add(const Extent& e) {
    if (e.hi[2] > hi[2]) {
      top_t = e.top_t;
      top_geom = e.top_geom;
    }
    for (int i = 0; i < 3; ++i) {
      lo[i] = std::min(lo[i], e.lo[i]);
      hi[i] = std::max(hi[i], e.hi[i]);
    }
  }
};

// The geom's world half extents along x, y, z.
std::array<double, 3> HalfExtents(const mjModel& m, const mjData& d, int g) {
  const mjtNum* s = m.geom_size + 3 * g;
  const mjtNum* r = d.geom_xmat + 9 * g;  // Row-major: world = R * local.
  std::array<double, 3> h{};
  for (int i = 0; i < 3; ++i) {
    switch (m.geom_type[g]) {
      case mjGEOM_BOX:
      case mjGEOM_ELLIPSOID:
        h[i] = std::abs(r[3 * i]) * s[0] + std::abs(r[3 * i + 1]) * s[1] +
               std::abs(r[3 * i + 2]) * s[2];
        break;
      case mjGEOM_CAPSULE:
      case mjGEOM_CYLINDER:
        h[i] = std::abs(r[3 * i + 2]) * s[1] + s[0];
        break;
      case mjGEOM_SPHERE:
        h[i] = s[0];
        break;
      default:  // A mesh without vertices (MeshBounds takes the rest): its bounding sphere.
        h[i] = m.geom_rbound[g];
    }
  }
  return h;
}

// A mesh geom's world box from its vertices (in the geom's frame once compiled);
// false when the geom is not a mesh with vertices.
bool MeshBounds(const mjModel& m, const mjData& d, int g, std::array<double, 3>* lo,
                std::array<double, 3>* hi) {
  const int mesh = m.geom_dataid[g];
  if (m.geom_type[g] != mjGEOM_MESH || mesh < 0 || m.mesh_vertnum[mesh] <= 0) return false;
  const mjtNum* r = d.geom_xmat + 9 * g;
  const mjtNum* p = d.geom_xpos + 3 * g;
  *lo = {Extent::kBig, Extent::kBig, Extent::kBig};
  *hi = {-Extent::kBig, -Extent::kBig, -Extent::kBig};
  const float* v = m.mesh_vert + 3 * m.mesh_vertadr[mesh];
  for (int k = 0; k < m.mesh_vertnum[mesh]; ++k, v += 3) {
    for (int i = 0; i < 3; ++i) {
      const double w = p[i] + r[3 * i] * v[0] + r[3 * i + 1] * v[1] + r[3 * i + 2] * v[2];
      (*lo)[i] = std::min((*lo)[i], w);
      (*hi)[i] = std::max((*hi)[i], w);
    }
  }
  return true;
}

std::string Line(const char* what, const Extent& e) {
  char text[400];
  std::snprintf(text, sizeof(text),
                "%s: x %.4f .. %.4f, y %.4f .. %.4f (%.3f x %.3f m), top %.4f m at %.2f s (%s)",
                what, e.lo[0], e.hi[0], e.lo[1], e.hi[1], e.hi[0] - e.lo[0], e.hi[1] - e.lo[1],
                e.hi[2], e.top_t, e.top_geom.c_str());
  return text;
}

int Main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: shade_envelope <name> [--plan PATH]\n");
    return 2;
  }
  const std::string name = argv[1];
  std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  for (int i = 2; i + 1 < argc; i += 2) {
    if (std::string(argv[i]) == "--plan") plan_path = argv[i + 1];
  }
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  if (!layout) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  const std::optional<CheckReport> report = CheckReportOf(
      *layout, Sha256OfFile(layout_path), ModelPaths::FromEnvironment(), ReportDir(), &error);
  if (!report) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  std::ifstream in(plan_path);
  const std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
  const std::optional<Plan> plan = PlanFromJson(text, &error);
  if (!plan) {
    std::fprintf(stderr, "%s: %s\n", plan_path.c_str(), error.c_str());
    return 2;
  }
  auto scene = LayoutScene::Load(*layout, ModelPaths::FromEnvironment(), 5.0, &error);
  if (!scene) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  const PlanPlayer player(*scene, *report, *plan);
  const double sample = plan->figures.sample_s > 0.0 ? plan->figures.sample_s : 0.01;
  const mjModel& m = scene->model();
  DataPtr d = scene->MakeData();
  const double end = player.duration();
  const int n = static_cast<int>(std::ceil(end / sample));
  std::vector<Extent> arms(scene->ArmCount());
  for (int k = 0; k <= n; ++k) {
    const double t = std::min(end, k * sample);
    const WorldAt w = player.At(t);
    player.SetPoses(w, d.get());
    mj_kinematics(&m, d.get());
    for (int i = 0; i < scene->ArmCount() && i < static_cast<int>(w.arms.size()); ++i) {
      for (const MovingGeom& g : scene->Moving(i, w.arms[i].tool, w.arms[i].held)) {
        std::array<double, 3> lo{}, hi{};
        if (!MeshBounds(m, *d, g.geom, &lo, &hi)) {
          const std::array<double, 3> h = HalfExtents(m, *d, g.geom);
          for (int j = 0; j < 3; ++j) {
            lo[j] = d->geom_xpos[3 * g.geom + j] - h[j];
            hi[j] = d->geom_xpos[3 * g.geom + j] + h[j];
          }
        }
        arms[i].Add(lo, hi, t, scene->GeomName(g.geom));
      }
    }
  }
  Extent all;
  std::map<std::string, Extent> racks;
  for (int i = 0; i < scene->ArmCount(); ++i) {
    all.Add(arms[i]);
    racks[scene->arm(i).use->rack].Add(arms[i]);
  }
  std::printf("layout: %s\nplan: %s\ninstants: %d at %.3f s\n", name.c_str(), plan_path.c_str(),
              n + 1, sample);
  std::printf("highest_arm_point_m: %.4f at %.2f s: %s\n", all.hi[2], all.top_t,
              all.top_geom.c_str());
  std::printf("%s\n", Line("arms_plan_view", all).c_str());
  for (const auto& [rack, e] : racks)
    std::printf("%s\n", Line(("rack " + rack).c_str(), e).c_str());
  for (int i = 0; i < scene->ArmCount(); ++i) {
    std::printf("%s\n", Line(("arm " + scene->arm(i).use->name).c_str(), arms[i]).c_str());
  }
  return 0;
}

}  // namespace
}  // namespace cell::layout

int main(int argc, char** argv) { return cell::layout::Main(argc, argv); }
