// A bay of 8 and of 10 modules beside the default of nine (run 141): the
// figures of src/bay_hardware.h that take a module count, the bay's model
// (src/bay_model.h) and a layout's "bay_modules" (src/layout.h) through the
// reader, the model of the layout and the checker's points and steps.
//   bazel test --config=opt //:layout_check_test

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <Eigen/Dense>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>

#include "src/bay_hardware.h"
#include "src/bay_model.h"
#include "src/layout.h"
#include "src/layout_check.h"
#include "src/layout_model.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "layouts";
}

int Count(const std::string& text, const std::string& what) {
  int n = 0;
  for (size_t at = text.find(what); at != std::string::npos;
       at = text.find(what, at + what.size())) {
    ++n;
  }
  return n;
}

// The reference layout ("below") with "bay_modules" put in as `field`;
// nothing put in when it is empty. Sets *error when it does not load.
std::optional<Layout> Below(const std::string& field, std::string* error) {
  std::ifstream in(Dir() + "/below.json");
  std::stringstream s;
  s << in.rdbuf();
  std::string text = s.str();
  if (!field.empty()) text.insert(text.find('{') + 1, "\n  \"bay_modules\": " + field + ",");
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/below.json";
  std::ofstream(path) << text;
  return LoadLayout(path, error);
}

Layout BelowWith(int modules) {
  std::string error;
  const std::optional<Layout> l = Below(std::to_string(modules), &error);
  EXPECT_TRUE(l.has_value()) << error;
  return l.value_or(Layout{});
}

class BayCount : public ::testing::TestWithParam<int> {};

INSTANTIATE_TEST_SUITE_P(EightNineTen, BayCount, ::testing::Values(8, 9, 10));

TEST_P(BayCount, HardwareFollowsTheCount) {
  const int n = GetParam();
  EXPECT_EQ(bay::RailCount(n), n + 1);
  EXPECT_EQ(bay::HoldCount(n), n + 2);
  // The tube: the joint and the first rail's margin, n pitches, the last
  // rail's margin; 9.372, 10.516 and 11.660 m, the section 0.1 m longer.
  const double tube = 0.100 + 0.060 + n * 1.144 + 0.060;
  EXPECT_NEAR(bay::TubeLength(n), tube, 1e-12);
  EXPECT_NEAR(bay::SectionLength(n), tube + 0.100, 1e-12);
  EXPECT_NEAR(bay::BayLength(n), tube + 0.100, 1e-12);
  // A module more is a rail, a module and a pitch of tube more.
  EXPECT_NEAR(bay::BayMass(n) - bay::BayMass(9),
              (n - 9) * (bay::kRailMass + bay::kModuleMass +
                         bay::kTubeMassPerMetre * bay::kModulePitch),
              1e-9);
  const std::vector<bay::Fastening> f = bay::Fastenings(n);
  ASSERT_EQ(static_cast<int>(f.size()), (n + 1) + 4 * n);
  // The rails' bolts at their rails, the last one a pitch beyond the one
  // before, inside the tube.
  for (int k = 0; k <= n; ++k) {
    EXPECT_EQ(f[k].name, "bay_fasten_rail_" + std::to_string(k) + "_0");
    EXPECT_NEAR(f[k].pose_b.translation().y(), bay::RailY(k), 1e-12);
  }
  EXPECT_LT(bay::RailY(n) + bay::kRailEndMargin, bay::TubeLength(n) + 1e-12);
  // The last module's four holes: on rails n - 1 and n, within its frame.
  for (int i = 0; i < bay::kPinsPerModule; ++i) {
    const bay::Fastening& h = f[(n + 1) + 4 * (n - 1) + i];
    EXPECT_EQ(h.name, "bay_fasten_module_" + std::to_string(n - 1) + "_" + std::to_string(i));
    EXPECT_EQ(h.part_a, bay::RailName(n - 1 + i / 2));
    const double dy = h.pose_b.translation().y() - bay::ModulePose(n - 1).translation().y();
    EXPECT_NEAR(std::abs(dy), bay::kModuleWidth / 2.0 - bay::kHoleFromLongEdge, 1e-12);
  }
  EXPECT_EQ(static_cast<int>(bay::Locators(n).size()), n + 1);
  const std::vector<bay::Hold> holds = bay::Holds(n);
  ASSERT_EQ(static_cast<int>(holds.size()), n + 2);
  // The last stretch is the neck; the rover's stretches 3 and 7 are the same
  // at every count.
  EXPECT_NEAR(holds.back().pose.translation().y(),
              bay::TubeLength(n) + bay::kNeckLength / 2.0, 1e-12);
  for (int k : {3, 7}) {
    EXPECT_NEAR(holds[k].pose.translation().y(), bay::Holds()[k].pose.translation().y(), 1e-12);
  }
}

// The default is nine: every constant is the function's at nine.
TEST(BayCountDefault, ConstantsAreNine) {
  EXPECT_EQ(bay::kModuleCount, 9);
  EXPECT_EQ(bay::kRailCount, bay::RailCount(9));
  EXPECT_EQ(bay::kHoldCount, bay::HoldCount(9));
  EXPECT_EQ(bay::kTubeLength, bay::TubeLength(9));
  EXPECT_EQ(bay::kSectionLength, bay::SectionLength(9));
  EXPECT_EQ(bay::kBayMass, bay::BayMass(9));
  EXPECT_EQ(bay::Fastenings().size(), bay::Fastenings(9).size());
  EXPECT_FALSE(bay::ModuleCountAllowed(7));
  EXPECT_FALSE(bay::ModuleCountAllowed(11));
}

TEST_P(BayCount, BayModelHasTheCountsParts) {
  const int n = GetParam();
  bay::BayModelOptions options;
  options.bay_modules = n;
  options.rails = n + 1;
  options.modules = n;
  const std::string xml = bay::BayModelXml(options);
  EXPECT_EQ(Count(xml, "<body name=\"bay_rail_"), n + 1);
  EXPECT_EQ(Count(xml, "<body name=\"bay_module_"), n);
  EXPECT_EQ(Count(xml, "<site name=\"bay_hold_"), n + 2);
  EXPECT_EQ(Count(xml, "<site name=\"bay_locate_"), 2 * (n + 1));
  EXPECT_EQ(Count(xml, "<site name=\"bay_fasten_module_"), 2 * 4 * n);
  EXPECT_EQ(Count(xml, "<site name=\"bay_fasten_rail_"), 2 * (n + 1));
  options.rails = n + 2;
  EXPECT_THROW(bay::BayModelXml(options), std::invalid_argument);
  options.rails = n + 1;
  options.bay_modules = 11;
  EXPECT_THROW(bay::BayModelXml(options), std::invalid_argument);
}

TEST(BayCountLayout, AbsentIsNineAndOutsideIsRefused) {
  std::string error;
  const std::optional<Layout> plain = Below("", &error);
  ASSERT_TRUE(plain.has_value()) << error;
  EXPECT_EQ(plain->bay_modules, 9);
  for (const char* bad : {"7", "11", "9.5", "\"ten\""}) {
    error.clear();
    EXPECT_FALSE(Below(bad, &error).has_value()) << bad;
    EXPECT_NE(error.find("bay_modules"), std::string::npos) << bad << ": " << error;
  }
}

// The layout's model with the whole bay: its rails, modules and holds, and the
// tube as long as the count makes it.
TEST_P(BayCount, LayoutModelBuildsTheBay) {
  const int n = GetParam();
  const Layout layout = BelowWith(n);
  EXPECT_EQ(BayRails(layout), n + 1);
  LayoutState finished;
  finished.rails = n + 1;
  finished.modules = n;
  std::string error;
  ModelPtr model = LoadLayoutModel(layout, finished, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(model) << error;
  auto has = [&](mjtObj type, const std::string& name) {
    return mj_name2id(model.get(), type, name.c_str()) >= 0;
  };
  EXPECT_TRUE(has(mjOBJ_BODY, bay::RailName(n)));
  EXPECT_FALSE(has(mjOBJ_BODY, bay::RailName(n + 1)));
  EXPECT_TRUE(has(mjOBJ_BODY, bay::ModuleName(n - 1)));
  EXPECT_FALSE(has(mjOBJ_BODY, bay::ModuleName(n)));
  EXPECT_TRUE(has(mjOBJ_SITE, "bay_hold_" + std::to_string(n + 1)));
  EXPECT_FALSE(has(mjOBJ_SITE, "bay_hold_" + std::to_string(n + 2)));
  EXPECT_TRUE(has(mjOBJ_SITE, "bay_fasten_module_" + std::to_string(n - 1) + "_3_b"));
  const int tube = mj_name2id(model.get(), mjOBJ_GEOM, bay::TubeName().c_str());
  ASSERT_GE(tube, 0);
  EXPECT_NEAR(2.0 * model->geom_size[3 * tube + 1], bay::TubeLength(n), 1e-6);
  LayoutState too_many = finished;
  too_many.modules = n + 1;
  too_many.rails = n + 2;
  EXPECT_FALSE(LoadLayoutModel(layout, too_many, ModelPaths::FromEnvironment(), &error));
}

// The checker's points and steps: n + 1 rails, n modules, 4n holes; the rail
// and hole points where the bay has them.
TEST_P(BayCount, CheckerPointsAndSteps) {
  const int n = GetParam();
  const Layout layout = BelowWith(n);
  EXPECT_EQ(WorkPoints(layout, "rail_set").size(), static_cast<size_t>(n + 1));
  EXPECT_EQ(WorkPoints(layout, "strap_bolt").size(), static_cast<size_t>(n + 1));
  EXPECT_EQ(WorkPoints(layout, "module_set").size(), static_cast<size_t>(n));
  EXPECT_EQ(WorkPoints(layout, "pin").size(), static_cast<size_t>(4 * n));
  const Eigen::Vector3d frame(layout.tube.axis_x, layout.tube.plain_end_y, layout.tube.axis_z);
  const WorkPoint last_rail = WorkPoints(layout, "rail_set").back();
  EXPECT_NEAR(last_rail.pos.y(), frame.y() + bay::RailY(n), 1e-9);
  const WorkPoint last_hole = WorkPoints(layout, "locate").back();
  EXPECT_EQ(last_hole.item, "locate " + std::to_string(n - 1) + "/3");
  EXPECT_EQ(last_hole.rail, n);
  CheckOptions options;
  options.checks = {"time"};
  const CheckReport report = CheckLayout(layout, ModelPaths::FromEnvironment(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  std::map<std::string, int> kinds;
  for (const BayStep& s : report.steps) ++kinds[s.kind];
  EXPECT_EQ(kinds["rail_set"], n + 1);
  EXPECT_EQ(kinds["strap_bolt"], n + 1);
  EXPECT_EQ(kinds["module_take"], n);
  EXPECT_EQ(kinds["module_set"], n);
  for (const char* k : {"locate", "pin", "swage"}) EXPECT_EQ(kinds[k], 4 * n) << k;
  std::printf("%d modules: %zu steps, bay %.2f s\n", n, report.steps.size(), report.bay_time_s);
}

// The committed variants of the chosen layout (tools/r1_141/mk_variants.py).
TEST(BayCountLayout, ChosenLayoutsVariantsLoad) {
  for (const auto& [name, n] : std::map<std::string, int>{{"rover_cell_v4_m8", 8},
                                                          {"rover_cell_v4_m10", 10}}) {
    std::string error;
    const std::optional<Layout> l = LoadLayout(Dir() + "/" + name + ".json", &error);
    ASSERT_TRUE(l.has_value()) << error;
    EXPECT_EQ(l->bay_modules, n);
    EXPECT_EQ(PointCount(*l, "rail_set"), n + 1);
    EXPECT_EQ(PointCount(*l, "swage"), 4 * n);
    EXPECT_EQ(StageModules(StagesOf(*l).back(), n).back(), n - 1);
    EXPECT_EQ(StageRails(StagesOf(*l).back(), n).back(), n);
  }
}

}  // namespace
}  // namespace cell::layout
