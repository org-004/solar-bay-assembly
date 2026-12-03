// The transport rows "rack a stowed apart" and "rack b stowed apart": the
// rule is in src/layout_stowed.h.
#include "src/layout_stowed.h"

#include <cstdio>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "src/layout_scene.h"

namespace cell::layout {
namespace {

std::string NameOf(const mjModel& m, int g) {
  if (g < 0) return "nothing";
  const char* name = mj_id2name(&m, mjOBJ_GEOM, g);
  if (name != nullptr && name[0] != '\0') return name;
  const char* body = mj_id2name(&m, mjOBJ_BODY, m.geom_bodyid[g]);
  return std::string(body != nullptr ? body : "body") + "/geom" + std::to_string(g);
}

}  // namespace

std::vector<StowedThing> StowedThings(const Layout& layout, const LayoutHandles& h,
                                      const std::string& rack) {
  std::vector<StowedThing> out;
  auto add = [](std::vector<int>* to, const std::vector<int>& g) {
    to->insert(to->end(), g.begin(), g.end());
  };
  for (size_t i = 0; i < layout.arms.size() && i < h.arms.size(); ++i) {
    if (layout.arms[i].rack != rack) continue;
    const ArmHandle& a = h.arms[i];
    StowedThing t{"arm " + a.name, {}};
    add(&t.geoms, a.link_geoms);
    add(&t.geoms, a.carriage_geoms);
    add(&t.geoms, a.beam_geoms);
    for (const auto& [name, g] : a.tool_geoms) add(&t.geoms, g);
    for (const auto& [name, g] : a.waiting_tool_geoms) add(&t.geoms, g);
    for (const auto& [name, g] : a.held_geoms) add(&t.geoms, g);
    out.push_back(t);
  }
  if (layout.holder.travels_inside && layout.holder.rack == rack && !h.holder_geoms.empty()) {
    out.push_back({"holder", h.holder_geoms});
  }
  for (const Stock& st : layout.stocks) {
    auto it = h.stock_geoms.find(st.name);
    if (st.rack == rack && !st.outside && it != h.stock_geoms.end() && !it->second.empty()) {
      out.push_back({"stock " + st.name, it->second});
    }
  }
  for (const Item& item : layout.items) {
    auto it = h.item_geoms.find(item.name);
    if (item.rack == rack && item.travels_inside && it != h.item_geoms.end() &&
        !it->second.empty()) {
      out.push_back({"item " + item.name, it->second});
    }
  }
  return out;
}

CheckRow StowedApartRow(const Layout& layout, const mjModel& m, mjData* d,
                        const LayoutHandles& h, const std::string& rack) {
  const std::vector<StowedThing> things = StowedThings(layout, h, rack);
  Nearest best;
  std::string pair = "nothing within 1 m";
  for (size_t i = 0; i < things.size(); ++i) {
    std::vector<MovingGeom> moving;
    for (int g : things[i].geoms) moving.push_back({g, kLinks});
    for (size_t j = i + 1; j < things.size(); ++j) {
      std::vector<Obstacle> obstacles;
      for (int g : things[j].geoms) obstacles.push_back({g, 0u, 0u});
      const Nearest n = LeastDistanceIn(m, d, moving, obstacles, best.distance);
      if (n.moving >= 0 && n.distance < best.distance) {
        best = n;
        pair = things[i].name + " (" + NameOf(m, n.moving) + ") to " + things[j].name + " (" +
               NameOf(m, n.obstacle) + ")";
      }
    }
  }
  char head[160];
  std::snprintf(head, sizeof(head), "things stowed on it: %zu; least distance %.4f m: ",
                things.size(), best.distance);
  CheckRow row;
  row.check = "transport";
  row.item = "rack " + rack + " stowed apart";
  row.figure = best.distance;
  row.unit = "m";
  row.limit = 0.0;
  row.pass = best.distance >= -1e-6;
  row.detail = std::string(head) + pair;
  return row;
}

}  // namespace cell::layout
