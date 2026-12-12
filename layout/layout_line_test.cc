// Line G's fields (run 290): the line's "rail" and "takes_early" read and
// refused, RailMassOf, each arm's first take of a stop made early, and
// LineSetBefore putting a stop's module sets in the layout's order; a mixed
// run's pallet points named in the run's order (NameLineRunPoints, run 295).

#include "layout/layout_line.h"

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
  const std::string dir =
      std::getenv("TEST_TMPDIR") != nullptr ? std::getenv("TEST_TMPDIR") : "/tmp";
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
  const std::vector<BayStep> steps = {Step(10, "rail_take", "rail_arm_0", 4, "3"),
                                      Step(11, "rail_take", "rail_arm_1", 5, "3"),
                                      Step(12, "module_take", "module_arm_b", 2, "3"),
                                      Step(13, "module_take", "module_arm_a", 3, "3"),
                                      Step(14, "module_set", "module_arm_b", 2, "3"),
                                      Step(15, "module_set", "module_arm_a", 1, "3"),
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

// Where a run's take `taken + i` lies, against where it must: on the pallet
// its own layout puts take i on, below every module the run took from that
// pallet before. Returns the takes that lie elsewhere.
int TakesMisplaced(const Layout& g, const Layout& m8, const Layout& named_g, const Layout& named_m8,
                   const std::vector<int>& counts) {
  std::vector<int> from(g.pallets.size(), 0);
  int taken = 0, wrong = 0;
  for (int n : counts) {
    const Layout& own = n == BayModules(g) ? g : m8;
    const Layout& named = n == BayModules(g) ? named_g : named_m8;
    for (int i = 0; i < n; ++i) {
      int p0 = -1, s0 = -1, p = -1, s = -1;
      PalletPlaceOf(own, i, &p0, &s0);
      PalletPlaceOf(named, taken + i, &p, &s);
      const Work* w0 = FindWork(own, "module_take", i);
      const Work* w = FindWork(named, "module_take", taken + i);
      const bool same_arm = w0 != nullptr && w != nullptr && w0->arm == w->arm;
      wrong += p != p0 || p0 < 0 || s != from[static_cast<size_t>(p0)] || !same_arm ? 1 : 0;
      if (p0 >= 0) ++from[static_cast<size_t>(p0)];
    }
    taken += n;
  }
  return wrong;
}

TEST(LineG, MixedRunTakesEachPalletInTurn) {
  std::string error;
  const std::optional<Layout> g = LoadLayout(LayoutPath("rover_cell_line_g"), &error);
  ASSERT_TRUE(g) << error;
  const std::optional<Layout> m8 = LoadLayout(LayoutPath("rover_cell_line_g_m8"), &error);
  ASSERT_TRUE(m8) << error;
  for (const std::vector<int>& counts :
       {std::vector<int>{9, 9, 9, 8, 8, 8}, std::vector<int>{8, 8, 8, 9, 9, 9},
        std::vector<int>{9, 8, 9, 8}}) {
    // The points as read hold for bays of one count only: the twin's bays
    // after the layout's take modules no longer on their pallets.
    EXPECT_GT(TakesMisplaced(*g, *m8, *g, *m8, counts), 0) << counts.size();
    Layout a = *g, b = *m8;
    ASSERT_TRUE(NameLineRunPoints(counts, &a, &b));
    EXPECT_EQ(TakesMisplaced(*g, *m8, a, b, counts), 0) << counts.front();
    // Every point once, each pallet its own count.
    std::vector<int> seen(72, 0);
    for (const Layout* l : {&a, &b}) {
      for (size_t k = 0; k < l->pallets.size(); ++k) {
        EXPECT_EQ(static_cast<int>(l->pallets[k].points.size()), l->pallets[k].modules);
        for (int n : l->pallets[k].points) ++seen.at(static_cast<size_t>(n));
      }
    }
    for (int n : seen) EXPECT_EQ(n, 2);
  }
  // A run of one count names the points as they were read.
  Layout a = *g, b = *m8;
  ASSERT_TRUE(NameLineRunPoints({9, 9, 9}, &a, &b));
  EXPECT_EQ(TakesMisplaced(*g, *m8, a, b, {9, 9, 9}), 0);
  for (int i = 0; i < 27; ++i) {
    int p = -1, s = -1, p0 = -1, s0 = -1;
    PalletPlaceOf(a, i, &p, &s);
    PalletPlaceOf(*g, i, &p0, &s0);
    EXPECT_EQ(p, p0) << i;
    EXPECT_EQ(s, s0) << i;
  }
  // Not a line: nothing named.
  const std::optional<Layout> v13 = LoadLayout(LayoutPath("rover_cell_v13"), &error);
  const std::optional<Layout> v13_m8 = LoadLayout(LayoutPath("rover_cell_v13_m8"), &error);
  ASSERT_TRUE(v13 && v13_m8) << error;
  Layout c = *v13, d = *v13_m8;
  EXPECT_FALSE(NameLineRunPoints({9, 8}, &c, &d));
}

}  // namespace
}  // namespace cell::layout
