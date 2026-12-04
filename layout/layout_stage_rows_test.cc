// The ways rows of a staged layout (layout/layout_stage_rows.h), on the chosen
// rover layout: an item box on the tube at rest fails "tube at rest"; and
// the holes a stage names (staging.stages[].holes). Only the kinds the
// checks need are made ({"ways"}: no pose is solved). The rover's own ways
// rows are layout/layout_rover_test.cc's.

#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_stages.h"

namespace cell::layout {
namespace {

Layout Load() {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string error;
  const std::optional<std::string> name = ChosenLayout(VersionsPath(), &error);
  EXPECT_TRUE(name.has_value()) << error;
  const std::optional<Layout> layout = LoadLayout(
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name.value_or("") + ".json",
      &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

CheckReport RunChecks(const Layout& layout, std::vector<std::string> checks) {
  CheckOptions options;
  options.checks = std::move(checks);
  return CheckLayout(layout, ModelPaths::FromEnvironment(), options);
}

const CheckRow* Find(const CheckReport& r, const std::string& check,
                     const std::string& item) {
  for (const CheckRow& row : r.rows) {
    if (row.check == check && row.item == item) return &row;
  }
  return nullptr;
}

bool Contains(const std::string& s, const std::string& what) {
  return s.find(what) != std::string::npos;
}

// The tube at rest at each stage is held to every item's boxes: a new item
// with a box on the tube's axis at its stage 2 place fails "stage 2: tube at
// rest", naming the box.
TEST(LayoutStageRows, TheTubeAtRestIsHeldToEveryItemsBoxes) {
  const Layout layout = Load();
  ASSERT_TRUE(layout.staging.has_value());
  {
    const CheckReport r = RunChecks(layout, {"ways"});
    for (const char* item : {"stage 1: tube at rest", "stage 2: tube at rest"}) {
      const CheckRow* ok = Find(r, "ways", item);
      ASSERT_NE(ok, nullptr) << item;
      EXPECT_TRUE(ok->pass) << item << ": " << ok->detail;
    }
  }
  Layout on = layout;
  Item stand;
  stand.name = "stand";
  stand.does = "Stands on the tube, for the test.";
  Box block;
  block.name = "block";
  block.size = {0.1, 0.1, 0.1};
  const double offset = layout.staging->stages[1].tube_offset_m;
  block.pos = {layout.tube.axis_x, layout.tube.plain_end_y + offset + 1.0,
               layout.tube.axis_z};
  stand.boxes.push_back(block);
  on.items.push_back(stand);
  const CheckReport a = RunChecks(on, {"ways"});
  const CheckRow* rest2 = Find(a, "ways", "stage 2: tube at rest");
  ASSERT_NE(rest2, nullptr);
  EXPECT_FALSE(rest2->pass) << rest2->detail;
  EXPECT_LT(rest2->figure, 0.0);
  EXPECT_TRUE(Contains(rest2->detail, "item_stand_block")) << rest2->detail;
}

// staging.stages[].holes (run 131): pin arms that follow the tube work
// the holes of an earlier stage's module at a later stage.
std::string LayoutPath(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  return std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
}

bool Has(const std::vector<int>& v, int x) { return std::find(v.begin(), v.end(), x) != v.end(); }

TEST(StageHoles, AHoleIsWorkedAtTheStageThatNamesIt) {
  std::string error;
  const std::optional<Layout> follow = LoadLayout(LayoutPath("rover_cell_v2_ma2_follow"), &error);
  ASSERT_TRUE(follow.has_value()) << error;
  // Module 2 is set at stage 1 (index 0) and its holes worked at stage 2.
  EXPECT_EQ(StageOfPoint(*follow, "module_set", 2), 0);
  for (const char* kind : {"locate", "pin", "swage"}) {
    EXPECT_EQ(StageOfPoint(*follow, kind, 8), 1) << kind;
    EXPECT_EQ(StageOfPoint(*follow, kind, 20), 2) << kind;  // Module 5's.
    EXPECT_EQ(StageOfPoint(*follow, kind, 0), 0) << kind;
  }
  const StageScope one = ScopeOfStage(*follow, 0);
  const StageScope two = ScopeOfStage(*follow, 1);
  EXPECT_FALSE(Has(one.points.at("locate"), 8));
  EXPECT_TRUE(Has(two.points.at("locate"), 8));
  EXPECT_TRUE(Has(two.points.at("swage"), 11));
  EXPECT_EQ(two.points.at("locate").size(), 12u);
  EXPECT_EQ(ScopeOfStage(*follow, 2).points.at("pin").size(), 16u);
  // Without the field a hole goes with its module, as before.
  const std::optional<Layout> ma2 = LoadLayout(LayoutPath("rover_cell_v2_ma2"), &error);
  ASSERT_TRUE(ma2.has_value()) << error;
  EXPECT_EQ(StageOfPoint(*ma2, "locate", 8), 0);
  EXPECT_EQ(ScopeOfStage(*ma2, 0).points.at("locate").size(), 12u);
}

TEST(StageHoles, HolesBeforeTheirModuleAreRefused) {
  std::ifstream in(LayoutPath("rover_cell_v2_ma2"));
  std::stringstream text;
  text << in.rdbuf();
  std::string json = text.str();
  const std::string at = "\"modules\": \"0-2\",";
  const size_t k = json.find(at);
  ASSERT_NE(k, std::string::npos);
  // Module 3's holes at stage 1, before module 3 is set at stage 2.
  json.replace(k, at.size(), at + " \"holes\": \"0-3\",");
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/holes_early.json";
  std::ofstream(path) << json;
  std::string error;
  EXPECT_FALSE(LoadLayout(path, &error).has_value());
  EXPECT_NE(error.find("holes"), std::string::npos) << error;
}

}  // namespace
}  // namespace cell::layout
