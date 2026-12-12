// The shade canopy (task 430; layout/layout_parts.h, Canopy; layout/layout_canopy.h):
// line Q's committed plans of both bay types keep every arm, its tool and its
// held module C16's 50 mm from the canopy and under the roof less 50 mm, and
// the same plans against the same layout with its roof lowered 0.5 m fail:
// an arm path into the canopy's clearance is found. A layout with a canopy
// puts it in the model deployed (obstacles to every arm) and stowed (in the
// transport rows), and a layout without one has none.

#include <cstdlib>
#include <fstream>
#include <iterator>
#include <memory>
#include <optional>
#include <string>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_canopy.h"
#include "layout/layout_check.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

std::string Dir(const char* env, const char* fallback) {
  const char* dir = std::getenv(env);
  return dir != nullptr ? dir : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

Layout Named(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(LayoutPath(name), &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

std::optional<Plan> PlanOf(const std::string& name) {
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
  const std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
  std::string error;
  std::optional<Plan> plan = PlanFromJson(text, &error);
  EXPECT_TRUE(plan.has_value()) << name << ": " << error;
  return plan;
}

// The canopy's margins of `layout` (named `name` on disk: its report) over
// the committed plan of `name`.
CanopyMargins MarginsOf(const Layout& layout, const std::string& name) {
  std::string error;
  const std::optional<CheckReport> report =
      CheckReportOf(Named(name), Sha256OfFile(LayoutPath(name)), ModelPaths::FromEnvironment(),
                    ReportDir(), &error);
  EXPECT_TRUE(report.has_value()) << error;
  const std::optional<Plan> plan = PlanOf(name);
  auto scene = LayoutScene::Load(layout, ModelPaths::FromEnvironment(), 5.0, &error);
  EXPECT_NE(scene, nullptr) << error;
  if (!report || !plan || !scene) return {};
  const PlanPlayer player(*scene, *report, *plan);
  return CanopyMarginsOf(*scene, player, plan->figures.sample_s);
}

constexpr const char* kLines[] = {"rover_cell_line_q",      "rover_cell_line_q_m8",
                                  "rover_cell_line_q_saxm", "rover_cell_line_q_saxm_m8",
                                  "rover_cell_line_q_dock", "rover_cell_line_q_dock_m8"};

TEST(Canopy, LineQKeepsEveryArmUnderItsRoofAndClearOfIt) {
  for (const char* name : kLines) {
    const Layout layout = Named(name);
    ASSERT_TRUE(layout.canopy.has_value()) << name;
    const CanopyMargins m = MarginsOf(layout, name);
    ASSERT_TRUE(m.has_canopy);
    EXPECT_GT(m.instants, 10000) << name;
    EXPECT_DOUBLE_EQ(m.roof_underside_m, 3.45) << name;
    EXPECT_EQ(CanopyFault(layout, m), "") << name;
    EXPECT_GE(m.least_m, layout.margins.clearance_m) << name << ": " << m.least_pair;
    EXPECT_LE(m.highest_m, m.roof_underside_m - layout.margins.clearance_m)
        << name << ": " << m.highest_geom;
    EXPECT_GT(m.highest_m, 2.0) << name << ": the module arms' swings reach above the bay";
    std::printf(
        "%s: least to the canopy %.4f m (%s); highest arm point %.4f m (%s), ceiling %.3f\n", name,
        m.least_m, m.least_pair.c_str(), m.highest_m, m.highest_geom.c_str(),
        m.roof_underside_m - layout.margins.clearance_m);
  }
}

// The same plan, the roof 0.5 m lower: its arms' paths go into the canopy's
// clearance, and the check says so.
TEST(Canopy, AnArmPathIntoTheCanopysClearanceFails) {
  const char* name = kLines[1];
  Layout low = Named(name);
  ASSERT_TRUE(low.canopy.has_value());
  int roofs = 0;
  for (CanopyPart& p : low.canopy->parts) {
    for (Box& b : p.deployed) {
      if (b.name == "roof") {
        b.pos[2] -= 0.5;
        ++roofs;
      }
    }
  }
  ASSERT_EQ(roofs, 2);
  const CanopyMargins m = MarginsOf(low, name);
  EXPECT_DOUBLE_EQ(m.roof_underside_m, 2.95);
  EXPECT_LT(m.least_m, low.margins.clearance_m);
  EXPECT_NE(CanopyFault(low, m), "");
}

// Deployed, the canopy is an obstacle of every arm; a layout without one has
// no canopy geoms.
TEST(Canopy, TheDeployedCanopyIsAnObstacleOfEveryArm) {
  const Layout layout = Named(kLines[0]);
  std::string error;
  auto scene = LayoutScene::Load(layout, ModelPaths::FromEnvironment(), 5.0, &error);
  ASSERT_NE(scene, nullptr) << error;
  ASSERT_EQ(scene->handles().canopy_geoms.size(), 3u);  // canopy_a, canopy_b, the ceiling.
  for (int arm = 0; arm < scene->ArmCount(); ++arm) {
    int found = 0;
    for (const Obstacle& o : scene->Obstacles(arm, "", Built{}, DesignPairs{})) {
      for (const auto& [part, geoms] : scene->handles().canopy_geoms) {
        for (int g : geoms) found += g == o.geom && o.skip == 0u ? 1 : 0;
      }
    }
    // A roof, a side skirt, an end skirt and two masts a platform, and the ceiling.
    EXPECT_GE(found, 11) << arm;
  }
  const Layout plain = Named("rover_cell_line_p");
  EXPECT_FALSE(plain.canopy.has_value());
  auto p = LayoutScene::Load(plain, ModelPaths::FromEnvironment(), 5.0, &error);
  ASSERT_NE(p, nullptr) << error;
  EXPECT_TRUE(p->handles().canopy_geoms.empty());
}

// Stowed, the canopy travels on its platform: the transport rows count its
// mass and hold its stowed boxes inside the envelope.
TEST(Canopy, TheStowedCanopyIsInTheTransportRows) {
  const Layout layout = Named(kLines[0]);
  CheckOptions options;
  options.checks = {"transport"};
  const CheckReport report = CheckLayout(layout, ModelPaths::FromEnvironment(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  int mass_rows = 0, canopy_rows = 0;
  for (const CheckRow& r : report.rows) {
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    if (r.item == "rack a mass" || r.item == "rack b mass") {
      ++mass_rows;
      EXPECT_NE(r.detail.find("canopy stowed 1550"), std::string::npos) << r.detail;
    }
    if (r.item.rfind("on the deck canopy ", 0) == 0) ++canopy_rows;
  }
  EXPECT_EQ(mass_rows, 2);
  EXPECT_EQ(canopy_rows, 2);
}

}  // namespace
}  // namespace cell::layout
