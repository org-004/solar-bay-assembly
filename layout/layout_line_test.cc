// Line G's fields (run 290): the line's "rail" and "takes_early" read and
// refused, RailMassOf, each arm's first take of a stop made early, and
// LineSetBefore putting a stop's module sets in the layout's order.

#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_ways.h"

namespace cell::layout {
namespace {

std::string LayoutPath(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  return std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

BayStep Step(int number, const std::string& kind, const std::string& arm, int index,
             const std::string& stage) {
  BayStep s;
  s.number = number;
  s.kind = kind;
  s.arm = arm;
  s.index = index;
  s.stage = stage;
  return s;
}

TEST(LineG, RailAndTakesEarlyRead) {
  std::string error;
  const std::optional<Layout> g = LoadLayout(LayoutPath("rover_cell_line_g"), &error);
  ASSERT_TRUE(g) << error;
  ASSERT_TRUE(g->line.has_value());
  EXPECT_TRUE(TakesEarly(*g));
  EXPECT_TRUE(AnyEarlyTake(*g));
  EXPECT_DOUBLE_EQ(g->line->rail_length_m, 0.85);
  EXPECT_DOUBLE_EQ(g->line->rail_span_m, 0.79);
  EXPECT_DOUBLE_EQ(RailMassOf(*g), 5.12);
  // Line F keeps today's rail and its takes after the index.
  const std::optional<Layout> f = LoadLayout(LayoutPath("rover_cell_line_f"), &error);
  ASSERT_TRUE(f) << error;
  EXPECT_FALSE(TakesEarly(*f));
  EXPECT_DOUBLE_EQ(RailMassOf(*f), bay::kRailMass);
  // A rivet span beyond the rail is refused, and so is an unknown key.
  nlohmann::json j = nlohmann::json::parse(ReadFile(LayoutPath("rover_cell_line_g")));
  const std::string dir = std::getenv("TEST_TMPDIR") != nullptr ? std::getenv("TEST_TMPDIR") : "/tmp";
  j["name"] = "bad_span";
  j["line"]["rail"]["rivet_span_m"] = 0.9;
  std::ofstream(dir + "/bad_span.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/bad_span.json", &error));
  EXPECT_NE(error.find("rivet_span_m"), std::string::npos) << error;
  j["name"] = "bad_key";
  j["line"]["rail"]["rivet_span_m"] = 0.79;
  j["line"]["rail"]["colour"] = "zinc";
  std::ofstream(dir + "/bad_key.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/bad_key.json", &error));
}

TEST(LineG, EachArmsFirstTakeOfAStopIsEarly) {
  std::string error;
  const std::optional<Layout> g = LoadLayout(LayoutPath("rover_cell_line_g"), &error);
  ASSERT_TRUE(g) << error;
  // Stop 3: rails 4 and 5, modules 2 (place 0, module_arm_b) and 1 (place 1,
  // module_arm_a); a second rail take of rail_arm_0 is not its first.
  const std::vector<BayStep> steps = {
      Step(10, "rail_take", "rail_arm_0", 4, "3"),    Step(11, "rail_take", "rail_arm_1", 5, "3"),
      Step(12, "module_take", "module_arm_b", 2, "3"), Step(13, "module_take", "module_arm_a", 3, "3"),
      Step(14, "module_set", "module_arm_b", 2, "3"),  Step(15, "module_set", "module_arm_a", 1, "3"),
      Step(16, "rail_take", "rail_arm_0", 6, "3")};
  for (int k = 0; k < 4; ++k) EXPECT_TRUE(FirstRailEarly(*g, steps, steps[k])) << k;
  EXPECT_FALSE(FirstRailEarly(*g, steps, steps[4]));
  EXPECT_FALSE(FirstRailEarly(*g, steps, steps[6]));
  // Place 1's set waits for place 0's (order 0, 2, 1, 4, 3, ...); not the
  // other way round, and not on line F.
  EXPECT_EQ(LineSetBefore(*g, steps, steps[5]), 14);
  EXPECT_EQ(LineSetBefore(*g, steps, steps[4]), -1);
  const std::optional<Layout> f = LoadLayout(LayoutPath("rover_cell_line_f"), &error);
  ASSERT_TRUE(f) << error;
  EXPECT_EQ(LineSetBefore(*f, steps, steps[5]), -1);
  EXPECT_FALSE(FirstRailEarly(*f, steps, steps[2]));
}

}  // namespace
}  // namespace cell::layout
