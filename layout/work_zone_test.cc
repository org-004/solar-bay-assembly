// C16's working zone (layout/layout_parts.h, Margins; layout/layout_scene.h):
// a pair in a zone is held to work_clearance_m, so it passes between 15 and
// 50 mm; the same pair outside a zone is held to clearance_m and fails; a
// layout without the field has no zone, so every distance is today's.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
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

// rover_cell_v5 under C16 (it checks clean and does not plan, run 149) and
// rover_cell_v5 itself.
constexpr const char* kZoned = "rover_cell_v5_c16";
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

// The C16 layout's zone at a hole: the tube, the module's two rails and the module with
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
  const auto it =
      std::find_if(pins.begin(), pins.end(), [](const WorkPoint& p) { return p.module == 4; });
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

// The checker at the C16 layout's locate points: every row passes, and the
// rows in a working zone are held to 15 mm. At the pose the checker chose,
// the pair a zone row names is between 15 and 50 mm; measured at that pose
// with the zone taken away (the same obstacles, no pair in a zone), the same
// pair is the nearest, at the same distance, and fails 50 mm.
TEST(WorkZone, APairInAZonePassesBetween15And50mmAndFailsOutsideIt) {
  const Layout zoned = Named(kZoned);
  CheckOptions options;
  options.checks = {"clearance", "approach"};
  options.work_kinds = {"locate"};
  const CheckReport report = CheckLayout(zoned, ModelPaths::FromEnvironment(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  int in_zone_rows = 0;
  for (const CheckRow& r : report.rows) {
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    if (r.detail.find("in a working zone") == std::string::npos) continue;
    ++in_zone_rows;
    EXPECT_DOUBLE_EQ(r.limit, 0.015) << r.item;
  }
  EXPECT_GT(in_zone_rows, 0);
  auto scene = Scene(zoned);
  ASSERT_NE(scene, nullptr);
  const std::vector<WorkPoint> points = WorkPoints(zoned, "locate");
  DataPtr d = scene->MakeData();
  int fails_outside = 0, seen = 0, zoned_nearest = 0;
  double least_own = 1.0;
  for (const SolvedPoint& sp : report.points) {
    if (sp.kind != "locate" || !sp.work_reached) continue;
    ASSERT_LT(sp.index, static_cast<int>(points.size()));
    // Stage 1's modules: the tube where the layout has it.
    if (points[sp.index].module > 2) continue;
    ++seen;
    const StepScene sc = scene->AtWorkPoint(points[sp.index], Leg::kWork);
    ASSERT_TRUE(sc.error.empty()) << sc.error;
    ArmPose pose;
    for (int j = 0; j < 6; ++j) pose.q[j] = sp.work_deg[j] * M_PI / 180.0;
    pose.track = sp.track;
    scene->AllAtWait(d.get());
    scene->SetPose(d.get(), sc.arm, pose);
    mj_kinematics(&scene->model(), d.get());
    DesignPairs no_zone = sc.pairs;
    no_zone.zone.clear();
    const auto moving = scene->Moving(sc.arm, sc.tool, sc.held);
    for (const Built& b : sc.built) {
      const Nearest z =
          scene->LeastDistance(d.get(), moving, scene->Obstacles(sc.arm, sc.tool, b, sc.pairs));
      const Nearest o =
          scene->LeastDistance(d.get(), moving, scene->Obstacles(sc.arm, sc.tool, b, no_zone));
      if (z.relief <= 0.0) continue;  // Its nearest is outside the zone.
      const double own = z.distance - z.relief;
      ++zoned_nearest;
      least_own = std::min(least_own, own);
      EXPECT_GE(own, 0.015) << sp.item;
      EXPECT_GE(z.distance, 0.05) << sp.item;  // Passes: held to 15 mm.
      if (own >= 0.05) continue;
      ++fails_outside;
      EXPECT_EQ(o.moving, z.moving) << sp.item << ": " << scene->PairText(o);
      EXPECT_EQ(o.obstacle, z.obstacle) << sp.item << ": " << scene->PairText(o);
      EXPECT_NEAR(o.distance, own, 1e-12) << sp.item;
      EXPECT_LT(o.distance, 0.05) << sp.item;  // Fails: held to 50 mm.
    }
  }
  EXPECT_GT(fails_outside, 0) << report.points.size() << " solved, " << seen << " points, "
                              << zoned_nearest << " with the nearest pair in the zone, least "
                              << least_own;
}

// The verifier's measuring (InstantDistances, which VerifyPlan and physics
// use): rover_cell_v5's committed plan played in v5 and in v5 with C16's
// margins (the same geometry). With a pin arm at its work in bay 0, the least
// of C16's two figures (outside and inside the zone) is v5's pair at v5's
// distance; where that pair is the workpiece or its neighbour and nearer
// than 50 mm (which 50 mm would fail), C16 measures it in the zone, held to
// 15 mm, and it passes.
TEST(WorkZone, TheVerifierMeasuresAZonesPairOnItsOwn) {
  const Layout plain = Named(kPlain);
  Layout zoned = plain;
  zoned.margins.clearance_m = 0.05;
  zoned.margins.work_clearance_m = 0.015;
  std::string why;
  const std::string path = Dir() + "/" + kPlain + ".json";
  const std::optional<CheckReport> report =
      CheckReportOf(plain, Sha256OfFile(path), ModelPaths::FromEnvironment(), ReportDir(), &why);
  ASSERT_TRUE(report.has_value()) << why;
  const char* plans = std::getenv("PLAN_DIR");
  std::ifstream in(std::string(plans != nullptr ? plans : "rover_cell/plans") + "/" + kPlain +
                   ".json");
  const std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
  const std::optional<Plan> plan = PlanFromJson(text, &why);
  ASSERT_TRUE(plan.has_value()) << why;
  auto scene_plain = Scene(plain);
  auto scene_zoned = Scene(zoned);
  ASSERT_NE(scene_plain, nullptr);
  ASSERT_NE(scene_zoned, nullptr);
  const PlanPlayer player_plain(*scene_plain, *report, *plan);
  const PlanPlayer player_zoned(*scene_zoned, *report, *plan);
  DataPtr d_plain = scene_plain->MakeData();
  DataPtr d_zoned = scene_zoned->MakeData();
  int instants = 0;
  for (const ArmPlan& a : plan->arms) {
    if (a.name.rfind("pin_arm", 0) != 0) continue;
    for (const Segment& s : a.segments) {
      if (s.kind != "work" || s.t0 > plan->bay_planned_s) continue;
      const double t = (s.t0 + s.t1) / 2.0;
      const std::vector<Closest> p =
          InstantDistances(*scene_plain, *report, player_plain, player_plain.At(t), d_plain.get());
      const std::vector<Closest> z =
          InstantDistances(*scene_zoned, *report, player_zoned, player_zoned.At(t), d_zoned.get());
      const Closest* mine = nullptr;
      for (const Closest& c : p) {
        if (c.arm == a.name && c.other_arm.empty() && !c.by_design) mine = &c;
      }
      ASSERT_NE(mine, nullptr);
      EXPECT_FALSE(mine->zone);
      const Closest *in_zone = nullptr, *outside = nullptr;
      for (const Closest& c : z) {
        if (c.arm != a.name || !c.other_arm.empty() || c.by_design) continue;
        (c.zone ? in_zone : outside) = &c;
      }
      ASSERT_NE(outside, nullptr);
      if (in_zone == nullptr) {  // A magazine's take: its stock has no boxes.
        EXPECT_EQ(outside->a + "|" + outside->b, mine->a + "|" + mine->b) << t;
        continue;
      }
      // The least of the two is v5's pair, at its distance.
      const Closest& least = in_zone->distance <= outside->distance ? *in_zone : *outside;
      EXPECT_EQ(least.a + "|" + least.b, mine->a + "|" + mine->b) << t;
      EXPECT_NEAR(least.distance, mine->distance, 1e-12) << t;
      // A pair in the zone that 50 mm would fail: in the zone it is held
      // to 15 mm, and it passes.
      if (&least != in_zone || mine->distance >= 0.05) continue;
      ++instants;
      EXPECT_GE(in_zone->distance, 0.015) << mine->a << " to " << mine->b << " at " << t;
    }
  }
  EXPECT_GT(instants, 10);
}

}  // namespace
}  // namespace cell::layout
