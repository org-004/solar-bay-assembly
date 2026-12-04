// C16's working zone (layout/layout_parts.h, Margins; layout/layout_scene.h):
// a pair in a zone is held to work_clearance_m, so it passes between 15 and
// 50 mm; the same pair outside a zone is held to clearance_m and fails; a
// layout without the field has no zone, so every distance is today's.

#include <algorithm>
#include <cstdlib>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

Layout Named(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

std::unique_ptr<LayoutScene> Scene(const Layout& layout) {
  std::string error;
  auto scene = LayoutScene::Load(layout, ModelPaths::FromEnvironment(), 5.0, &error);
  EXPECT_NE(scene, nullptr) << error;
  return scene;
}

// The first layout under C16 and the one it was made from.
constexpr const char* kZoned = "rover_cell_v6";
constexpr const char* kPlain = "rover_cell_v5";

// Without work_clearance_m no work point of any kind, on any leg, has a zone,
// and no obstacle is relieved: every distance is measured as before.
TEST(WorkZone, ALayoutWithoutTheFieldHasNoZone) {
  const Layout layout = Named(kPlain);
  ASSERT_EQ(layout.margins.work_clearance_m, 0.0);
  EXPECT_EQ(ZoneRelief(layout.margins), 0.0);
  auto scene = Scene(layout);
  ASSERT_NE(scene, nullptr);
  int points = 0;
  for (const std::string& kind : WorkKinds()) {
    for (const WorkPoint& p : WorkPoints(layout, kind)) {
      for (Leg leg : {Leg::kWork, Leg::kApproach, Leg::kRetreat}) {
        const StepScene s = scene->AtWorkPoint(p, leg);
        if (!s.error.empty()) continue;
        ++points;
        EXPECT_TRUE(s.pairs.zone.empty()) << p.item;
        for (const Built& b : s.built) {
          for (const Obstacle& o : scene->Obstacles(s.arm, s.tool, b, s.pairs)) {
            ASSERT_EQ(o.zone, 0u) << p.item;
            ASSERT_EQ(o.relief, 0.0) << p.item;
          }
        }
      }
    }
  }
  EXPECT_GT(points, 100);
}

// v6's zone at a hole: the tube, the module's two rails and the module with
// its neighbours, on the work and on both legs, for the tool and the held
// part only; the rover's holder and every arm are outside it.
TEST(WorkZone, AHolesZoneIsItsModuleItsNeighboursTheirRailsAndTheTube) {
  const Layout layout = Named(kZoned);
  ASSERT_DOUBLE_EQ(layout.margins.clearance_m, 0.05);
  ASSERT_DOUBLE_EQ(layout.margins.work_clearance_m, 0.015);
  auto scene = Scene(layout);
  ASSERT_NE(scene, nullptr);
  const LayoutHandles& H = scene->handles();
  const std::vector<WorkPoint> pins = WorkPoints(layout, "pin");
  const auto it = std::find_if(pins.begin(), pins.end(),
                               [](const WorkPoint& p) { return p.module == 4; });
  ASSERT_NE(it, pins.end());
  std::set<int> want(H.tube_geoms.begin(), H.tube_geoms.end());
  for (int k : {4, 5}) want.insert(H.rail_geoms[k].begin(), H.rail_geoms[k].end());
  for (int m : {3, 4, 5}) want.insert(H.module_geoms[m].begin(), H.module_geoms[m].end());
  const std::set<int> holder(H.holder_geoms.begin(), H.holder_geoms.end());
  for (Leg leg : {Leg::kWork, Leg::kApproach, Leg::kRetreat}) {
    const StepScene s = scene->AtWorkPoint(*it, leg);
    ASSERT_TRUE(s.error.empty()) << s.error;
    EXPECT_EQ(s.pairs.zone, want) << it->item;
    for (const Built& b : s.built) {
      for (const Obstacle& o : scene->Obstacles(s.arm, s.tool, b, s.pairs)) {
        if (want.count(o.geom) && o.zone != 0) {
          EXPECT_EQ(o.zone & (kLinks | kCarriage), 0u);
          EXPECT_DOUBLE_EQ(o.relief, 0.035);
        } else {
          EXPECT_EQ(o.zone, 0u) << scene->GeomName(o.geom);
          EXPECT_EQ(o.relief, 0.0);
        }
        if (holder.count(o.geom)) {
          EXPECT_EQ(o.zone, 0u);
        }
      }
    }
  }
  // A free-air move (the planner's world: no pair by design) has no zone.
  const StepScene s = scene->AtWorkPoint(*it, Leg::kWork);
  for (const Obstacle& o : scene->Obstacles(s.arm, s.tool, s.built.front(), DesignPairs{})) {
    EXPECT_EQ(o.zone, 0u);
  }
}

// The checker at v6's locate points: rows in a working zone pass between
// 15 and 50 mm; with the zone taken away (the same layout without
// work_clearance_m) the same point's row is held to 50 mm and fails, with
// the same pair.
TEST(WorkZone, APairInAZonePassesBetween15And50mmAndFailsOutsideIt) {
  const Layout zoned = Named(kZoned);
  Layout plain = zoned;
  plain.margins.work_clearance_m = 0.0;
  CheckOptions options;
  options.checks = {"clearance", "approach"};
  options.work_kinds = {"locate"};
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport with = CheckLayout(zoned, paths, options);
  const CheckReport without = CheckLayout(plain, paths, options);
  ASSERT_TRUE(with.error.empty()) << with.error;
  ASSERT_TRUE(without.error.empty()) << without.error;
  auto pair = [](const CheckRow& r) { return r.detail.substr(0, r.detail.find(" (")); };
  std::map<std::string, const CheckRow*> rows_without;
  for (const CheckRow& r : without.rows) rows_without[r.check + "|" + r.item] = &r;
  int in_zone = 0, same_pair_fails = 0;
  for (const CheckRow& r : with.rows) {
    if (r.detail.find("in a working zone") == std::string::npos) continue;
    ++in_zone;
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    EXPECT_DOUBLE_EQ(r.limit, 0.015) << r.item;
    if (!(r.figure >= 0.015 && r.figure < 0.05)) continue;
    const auto it = rows_without.find(r.check + "|" + r.item);
    ASSERT_NE(it, rows_without.end()) << r.item;
    const CheckRow& o = *it->second;
    EXPECT_DOUBLE_EQ(o.limit, 0.05);
    if (pair(o) == pair(r)) {
      ++same_pair_fails;
      EXPECT_FALSE(o.pass) << o.item << ": " << o.detail;
      EXPECT_NEAR(o.figure, r.figure, 1e-9) << o.item;
    }
  }
  EXPECT_GT(in_zone, 0);
  EXPECT_GT(same_pair_fails, 0);
  for (const CheckRow& r : with.rows) EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
}

}  // namespace
}  // namespace cell::layout
