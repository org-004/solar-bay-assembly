// Line K's field (run 319): line.rivets_held read and refused, RivetHeld and
// RivetOrder by module place, HeldUntil holding a module only for its tack
// rivets, four rivet arms with two holes each, and the committed plans
// holding each module until its tack rivets end and setting the other two
// after it lets go.

#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <utility>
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

TEST(LineK, FourArmsTwoHolesEach) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_k"), &error);
  ASSERT_TRUE(l) << error;
  ASSERT_EQ(PointCount(*l, "rivet"), 36);
  std::map<std::string, std::set<int>> holes;  // By arm: hole numbers within a module.
  for (const Work& w : l->work) {
    if (w.kind != "rivet") continue;
    const std::vector<int> pts = PointsOf(*l, w);
    for (int p : pts) {
      holes[w.arm].insert(p % 4);
      EXPECT_EQ(p / 4 % 2, pts[0] / 4 % 2) << w.arm;  // One module place.
    }
  }
  ASSERT_EQ(holes.size(), 4u);
  for (const auto& [arm, h] : holes) {
    EXPECT_EQ(h.size(), 2u) << arm;
    EXPECT_EQ(*h.begin() % 2, *h.rbegin() % 2) << arm;  // One side: x -0.395 or +0.395.
  }
  // The held (tack) rivets: the outer rail's, by place.
  EXPECT_TRUE(RivetHeld(*l, 0, 2));
  EXPECT_TRUE(RivetHeld(*l, 0, 3));
  EXPECT_FALSE(RivetHeld(*l, 0, 0));
  EXPECT_TRUE(RivetHeld(*l, 1, 0));
  EXPECT_FALSE(RivetHeld(*l, 1, 3));
  EXPECT_TRUE(RivetHeld(*l, 8, 2));
  EXPECT_EQ(RivetOrder(*l, 4), (std::vector<int>{2, 3, 0, 1}));
  EXPECT_EQ(RivetOrder(*l, 5), (std::vector<int>{0, 1, 2, 3}));
  // Line J holds for all four.
  const std::optional<Layout> j = LoadLayout(LayoutPath("rover_cell_line_j"), &error);
  ASSERT_TRUE(j) << error;
  for (int h = 0; h < 4; ++h) EXPECT_TRUE(RivetHeld(*j, 3, h));
  EXPECT_EQ(RivetOrder(*j, 3), (std::vector<int>{0, 1, 2, 3}));
}

TEST(LineK, HeldUntilTheTackRivets) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_k"), &error);
  ASSERT_TRUE(l) << error;
  const std::vector<BayStep> steps = {Step(7, "module_set", 1), Step(8, "rivet", 4),
                                      Step(9, "rivet", 5),      Step(10, "rivet", 6),
                                      Step(11, "rivet", 7),     Step(12, "module_set", 2),
                                      Step(13, "rivet", 10),    Step(14, "rivet", 11),
                                      Step(15, "rivet", 8),     Step(16, "rivet", 9)};
  EXPECT_EQ(HeldUntil(*l, steps, steps[0]), (std::vector<int>{8, 9}));    // Place 1: holes 0/1.
  EXPECT_EQ(HeldUntil(*l, steps, steps[5]), (std::vector<int>{13, 14}));  // Place 0: holes 2/3.
}

TEST(LineK, RivetsHeldReadAndRefused) {
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_k"));
  const std::string dir = Dir("TEST_TMPDIR", "/tmp");
  auto load = [&](const std::string& name, std::string* error) {
    j["name"] = name;
    std::ofstream(dir + "/" + name + ".json") << j.dump();
    return LoadLayout(dir + "/" + name + ".json", error);
  };
  std::string error;
  j["line"]["rivets_held"] = {0, 3};  // One list: every module.
  std::optional<Layout> l = load("flat_held", &error);
  ASSERT_TRUE(l) << error;
  EXPECT_TRUE(RivetHeld(*l, 0, 0));
  EXPECT_TRUE(RivetHeld(*l, 1, 3));
  EXPECT_FALSE(RivetHeld(*l, 1, 1));
  EXPECT_EQ(RivetOrder(*l, 1), (std::vector<int>{0, 3, 1, 2}));
  for (const nlohmann::json& bad :
       {nlohmann::json{0, 4}, nlohmann::json{1, 1}, nlohmann::json::array(),
        nlohmann::json{{0}, {1}, {2}}, nlohmann::json{{0}, nlohmann::json::array()}}) {
    j["line"]["rivets_held"] = bad;
    error.clear();
    EXPECT_FALSE(load("bad_held", &error)) << bad.dump();
    EXPECT_NE(error.find("rivets_held"), std::string::npos) << error;
  }
  j["line"]["rivets_held"] = {0, 3};
  j["line"].erase("rivet_arms");
  error.clear();
  EXPECT_FALSE(load("held_without_arms", &error));
}

// Each module set of the committed plans (three bays): its work, a wait at the
// work pose that ends where the later of its two tack rivets' work ends, its
// retreat; the module's other two rivets start after that release.
TEST(LineK, PlanHoldsEachModuleForItsTackRivets) {
  for (const char* name : {"rover_cell_line_k", "rover_cell_line_k_m8"}) {
    const nlohmann::json p = ReadJson(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
    std::map<int, std::string> what;
    std::map<int, int> bay;
    for (const auto& s : p.at("steps")) {
      what[s.at("number").get<int>()] = s.at("what").get<std::string>();
      bay[s.at("number").get<int>()] = s.value("bay", 0);
    }
    // (bay, module) -> the tack rivets' last work end; the finish rivets' first work start.
    std::map<std::pair<int, int>, double> tack_end, finish_start;
    std::map<std::pair<int, int>, int> rivets;
    for (const auto& a : p.at("arms")) {
      for (const auto& g : a.at("segments")) {
        const int n = g.at("step").get<int>();
        if (g.at("kind") != "work" || what[n].rfind("rivet ", 0) != 0) continue;
        const int m = std::stoi(what[n].substr(6));
        const int hole = std::stoi(what[n].substr(what[n].find('/') + 1));
        const std::pair<int, int> key{bay[n], m};
        const bool outer = m % 2 == 0 ? hole >= 2 : hole < 2;
        if (outer) {
          tack_end[key] = std::max(tack_end[key], g.at("t1").get<double>());
        } else {
          const double t0 = g.at("t0").get<double>();
          finish_start[key] = finish_start.count(key) ? std::min(finish_start[key], t0) : t0;
        }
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
        const double release = segs[k + 1].at("t1").get<double>();
        EXPECT_NEAR(release, tack_end.at(key), 1e-6) << name << " " << what[n];
        EXPECT_GT(finish_start.at(key), segs[k].at("t1").get<double>()) << name << " " << what[n];
        ++held;
      }
    }
    EXPECT_EQ(held, std::string(name).find("_m8") != std::string::npos ? 24 : 27)
        << name;  // 3 bays.
  }
}

}  // namespace
}  // namespace cell::layout
