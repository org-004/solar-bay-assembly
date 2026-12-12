// Line J's fields (run 304): line.rivet_arms read and refused, the "rivet"
// kind (four holes a module at the rail's span, each given to one arm),
// HeldUntil, and the committed plan holding each module at its set pose until
// its four rivets' work has ended.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_ways.h"

namespace cell::layout {
namespace {

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

nlohmann::json ReadJson(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return nlohmann::json::parse(s.str());
}

BayStep Step(int number, const std::string& kind, int index) {
  BayStep s;
  s.number = number;
  s.kind = kind;
  s.index = index;
  return s;
}

TEST(LineJ, RivetArmsAndNoUnits) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_j"), &error);
  ASSERT_TRUE(l) << error;
  EXPECT_TRUE(ModulesHeld(*l));
  EXPECT_TRUE(RailsHeld(*l));
  EXPECT_TRUE(HeldAtWork(*l, "module_set"));
  EXPECT_EQ(RivetSeconds(*l->line), 0.0);
  for (const Item& it : l->items) EXPECT_EQ(it.name.rfind("rivet_frame", 0), std::string::npos);
  for (const Item& it : l->items) EXPECT_EQ(it.name.rfind("rivet_heads", 0), std::string::npos);
  ASSERT_EQ(PointCount(*l, "rivet"), 36);
  EXPECT_EQ(PointCount(*l, "locate"), 0);
  // Each hole of each module to one of eight arms, the arm's place's modules.
  std::set<std::string> arms;
  for (const Work& w : l->work) {
    if (w.kind == "module_set") {
      EXPECT_DOUBLE_EQ(w.process_s, 3.0) << w.arm;  // No rivet seconds added.
    }
    if (w.kind != "rivet") continue;
    arms.insert(w.arm);
    EXPECT_DOUBLE_EQ(w.process_s, 3.0) << w.arm;
    const std::vector<int> pts = PointsOf(*l, w);
    ASSERT_FALSE(pts.empty()) << w.arm;
    for (int p : pts) {
      EXPECT_EQ(p % 4, pts[0] % 4) << w.arm;
      EXPECT_EQ(p / 4 % 2, pts[0] / 4 % 2) << w.arm;
    }
  }
  EXPECT_EQ(arms.size(), 8u);
  // The holes at the rail's 790 mm span, from below.
  const std::vector<WorkPoint> holes = WorkPoints(*l, "rivet");
  ASSERT_EQ(holes.size(), 36u);
  for (const WorkPoint& h : holes) {
    EXPECT_NEAR(std::abs(h.pos.x() - l->tube.axis_x), 0.395, 1e-9) << h.item;
    EXPECT_NEAR(h.z.z(), 1.0, 1e-9) << h.item;
  }
  // Line I has no rivet work.
  const std::optional<Layout> i = LoadLayout(LayoutPath("rover_cell_line_i"), &error);
  ASSERT_TRUE(i) << error;
  EXPECT_FALSE(ModulesHeld(*i));
  EXPECT_EQ(PointCount(*i, "rivet"), 0);
}

TEST(LineJ, RefusesHeadsWithRivetArms) {
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_j"));
  const std::string dir = Dir("TEST_TMPDIR", "/tmp");
  std::string error;
  j["name"] = "arms_and_heads";
  j["line"]["rivet_set_s"] = 3.0;
  std::ofstream(dir + "/arms_and_heads.json") << j.dump();
  EXPECT_FALSE(LoadLayout(dir + "/arms_and_heads.json", &error));
  EXPECT_NE(error.find("rivet_set_s"), std::string::npos) << error;
  j["name"] = "two_rivets";
  j["line"].erase("rivet_set_s");
  j["line"]["rivets_a_module"] = 2;
  std::ofstream(dir + "/two_rivets.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/two_rivets.json", &error));
  EXPECT_NE(error.find("rivets_a_module"), std::string::npos) << error;
}

TEST(LineJ, HeldUntilTheModulesRivets) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_j"), &error);
  ASSERT_TRUE(l) << error;
  const std::vector<BayStep> steps = {Step(5, "rail_set", 2),   Step(6, "strap_bolt", 2),
                                      Step(7, "module_set", 1), Step(8, "rivet", 4),
                                      Step(9, "rivet", 5),      Step(10, "rivet", 8),
                                      Step(11, "rivet", 6),     Step(12, "rivet", 7)};
  EXPECT_EQ(HeldUntil(*l, steps, steps[2]), (std::vector<int>{8, 9, 11, 12}));
  EXPECT_EQ(HeldUntil(*l, steps, steps[0]), (std::vector<int>{6}));
  EXPECT_TRUE(HeldUntil(*l, steps, steps[3]).empty());
}

// Each module set of the committed plan (three bays): its work, a wait at the
// work pose that ends where the last of its four rivets' work ends, its retreat.
TEST(LineJ, PlanHoldsEachModuleUntilItsRivetsEnd) {
  for (const char* name : {"rover_cell_line_j", "rover_cell_line_j_m8"}) {
    const nlohmann::json p = ReadJson(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
    std::map<int, std::string> what;
    std::map<int, int> bay;
    for (const auto& s : p.at("steps")) {
      what[s.at("number").get<int>()] = s.at("what").get<std::string>();
      bay[s.at("number").get<int>()] = s.value("bay", 0);
    }
    std::map<std::pair<int, int>, double> rivets_end;  // (bay, module) -> last rivet's work end.
    std::map<std::pair<int, int>, int> rivets;
    for (const auto& a : p.at("arms")) {
      for (const auto& g : a.at("segments")) {
        const int n = g.at("step").get<int>();
        if (g.at("kind") != "work" || what[n].rfind("rivet ", 0) != 0) continue;
        const std::pair<int, int> key{bay[n], std::stoi(what[n].substr(6))};
        rivets_end[key] = std::max(rivets_end[key], g.at("t1").get<double>());
        ++rivets[key];
      }
    }
    int held = 0;
    for (const auto& a : p.at("arms")) {
      const auto& segs = a.at("segments");
      for (size_t k = 0; k + 2 < segs.size(); ++k) {
        const int n = segs[k].at("step").get<int>();
        if (segs[k].at("kind") != "work" || what[n].rfind("set module ", 0) != 0) continue;
        ASSERT_EQ(segs[k + 1].at("kind"), "wait") << name << " " << what[n];
        ASSERT_EQ(segs[k + 2].at("kind"), "retreat") << name << " " << what[n];
        const std::pair<int, int> key{bay[n], std::stoi(what[n].substr(11))};
        EXPECT_EQ(rivets[key], 4) << name << " " << what[n];
        EXPECT_NEAR(segs[k + 1].at("t1").get<double>(), rivets_end.at(key), 1e-6)
            << name << " " << what[n];
        ++held;
      }
    }
    EXPECT_EQ(held, std::string(name).find("_m8") != std::string::npos ? 24 : 27)
        << name;  // 3 bays.
  }
}

}  // namespace
}  // namespace cell::layout
