#include "layout/layout_canopy.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace cell::layout {

namespace {

}  // namespace

CanopyMargins CanopyMarginsOf(const LayoutScene& scene, const PlanPlayer& player,
                              double sample_s) {
  CanopyMargins out;
  const Layout& layout = scene.layout();
  if (!layout.canopy) return out;
  out.has_canopy = true;
  std::vector<Obstacle> canopy, ceiling;
  for (const auto& [name, geoms] : scene.handles().canopy_geoms) {
    for (int g : geoms) (name == "ceiling" ? ceiling : canopy).push_back({g, 0u, 0u});
  }
  out.roof_underside_m = layout.canopy->ceiling_m;
  for (const CanopyPart& p : layout.canopy->parts) {
    for (const Box& b : p.deployed) {
      if (b.name != "roof") continue;
      out.roof_underside_m = std::min(out.roof_underside_m, b.pos[2] - b.size[2] / 2.0);
    }
  }
  const mjModel& m = scene.model();
  if (ceiling.empty()) return out;
  DataPtr d = scene.MakeData();
  const double end = player.duration();
  const int n = static_cast<int>(std::ceil(end / sample_s));
  for (int k = 0; k <= n; ++k) {
    const double t = std::min(end, k * sample_s);
    const WorldAt w = player.At(t);
    player.SetPoses(w, d.get());
    mj_kinematics(&m, d.get());
    ++out.instants;
    for (int i = 0; i < scene.ArmCount() && i < static_cast<int>(w.arms.size()); ++i) {
      const std::vector<MovingGeom> moving = scene.Moving(i, w.arms[i].tool, w.arms[i].held);
      for (const std::vector<Obstacle>* what : {&canopy, &ceiling}) {
        const Nearest near = scene.LeastDistance(d.get(), moving, *what);
        if (near.distance < out.least_m) {
          out.least_m = near.distance;
          out.least_pair = scene.PairText(near);
          out.least_t = t;
        }
      }
      // The highest point: the ceiling's height less the distance to it,
      // measured as every distance is (the geoms' hulls, layout_scene.h).
      const Nearest up = scene.LeastDistance(d.get(), moving, ceiling, 2.0 * kSceneFar);
      const double top = layout.canopy->ceiling_m - up.distance;
      if (up.moving >= 0 && top > out.highest_m) {
        out.highest_m = top;
        out.highest_geom = scene.GeomName(up.moving);
        out.highest_t = t;
      }
    }
  }
  return out;
}

std::string CanopyFault(const Layout& layout, const CanopyMargins& m, double tolerance_m) {
  if (!m.has_canopy) return "";
  const double c = layout.margins.clearance_m;
  char text[512];
  if (m.least_m < c - tolerance_m) {
    std::snprintf(text, sizeof(text), "%.4f m to the canopy at t %.2f s (%s), under %.3f", m.least_m,
                  m.least_t, m.least_pair.c_str(), c);
    return text;
  }
  if (m.highest_m > m.roof_underside_m - c + tolerance_m) {
    std::snprintf(text, sizeof(text),
                  "highest arm point %.4f m at t %.2f s (%s), over the roof's underside %.3f less %.3f",
                  m.highest_m, m.highest_t, m.highest_geom.c_str(), m.roof_underside_m, c);
    return text;
  }
  return "";
}

}  // namespace cell::layout
