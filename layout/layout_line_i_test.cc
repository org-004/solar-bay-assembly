// Line I's fields (run 303): line.rails_held and held_after_swing read and
// refused, a stock's pick_offsets (two lanes), HeldRailSetAfter, and the
// committed plan holding each rail at its work pose until its strap bolt's
// work ends.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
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

TEST(LineI, NoHoldDownsAndTwoLanes) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_i"), &error);
  ASSERT_TRUE(l) << error;
  EXPECT_TRUE(RailsHeld(*l));
  EXPECT_EQ(l->line->hold_down_s, 0.0);
  EXPECT_EQ(l->line->held_after_swing, (std::vector<std::string>{"rail_arm_0", "rail_arm_1"}));
  for (const Item& it : l->items) EXPECT_EQ(it.name.rfind("hold_down", 0), std::string::npos);
  for (const Work& w : l->work) {
    if (w.kind == "rail_set") {
      EXPECT_DOUBLE_EQ(w.process_s, 3.0) << w.arm;
    }
    if (w.kind == "strap_bolt") {
      EXPECT_DOUBLE_EQ(w.process_s, 6.0) << w.arm;
    }
  }
  // Rail k is picked in lane k % 2: the even rails 1.456 m toward -Y of the odd.
  const std::vector<WorkPoint> takes = WorkPoints(*l, "rail_take");
  ASSERT_EQ(takes.size(), 10u);
  for (size_t k = 0; k < takes.size(); ++k) {
    EXPECT_NEAR(takes[k].pos.y() - takes[k % 2].pos.y(), 0.0, 1e-12) << k;
    EXPECT_NEAR(takes[k].pos.x(), takes[0].pos.x(), 1e-12) << k;
  }
  EXPECT_NEAR(takes[1].pos.y() - takes[0].pos.y(), 1.456, 1e-9);
  // Line H keeps its hold-downs and one lane.
  const std::optional<Layout> h = LoadLayout(LayoutPath("rover_cell_line_h"), &error);
  ASSERT_TRUE(h) << error;
  EXPECT_FALSE(RailsHeld(*h));
  EXPECT_DOUBLE_EQ(h->line->hold_down_s, 0.3);
  EXPECT_NEAR(WorkPoints(*h, "rail_take")[1].pos.y(), WorkPoints(*h, "rail_take")[0].pos.y(),
              1e-12);
}

TEST(LineI, RefusesHoldDownSecondsAndSwingWithoutHolding) {
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_i"));
  const std::string dir = Dir("TEST_TMPDIR", "/tmp");
  std::string error;
  j["name"] = "held_and_down";
  j["line"]["hold_down_s"] = 0.3;
  std::ofstream(dir + "/held_and_down.json") << j.dump();
  EXPECT_FALSE(LoadLayout(dir + "/held_and_down.json", &error));
  EXPECT_NE(error.find("rails_held"), std::string::npos) << error;
  j["name"] = "swing_unheld";
  j["line"].erase("hold_down_s");
  j["line"]["rails_held"] = false;
  std::ofstream(dir + "/swing_unheld.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/swing_unheld.json", &error));
  EXPECT_NE(error.find("held_after_swing"), std::string::npos) << error;
}

// A stock's pick_x: the take's x is along the rail as it lies in its lane,
// as the set's is along the rail on the tube; without it the take is at any
// spin (line I as committed); a pick_x along the pick axis is refused.
TEST(LineI, PickXHoldsTheTakeAlongTheRail) {
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_i"));
  const std::string dir = Dir("TEST_TMPDIR", "/tmp");
  std::string error;
  const std::optional<Layout> free_spin = LoadLayout(LayoutPath("rover_cell_line_i"), &error);
  ASSERT_TRUE(free_spin) << error;
  for (const WorkPoint& p : WorkPoints(*free_spin, "rail_take")) EXPECT_FALSE(p.has_x) << p.item;
  j["name"] = "pick_x";
  j["stocks"][0]["pick_x"] = {1.0, 0.0, 0.0};
  std::ofstream(dir + "/pick_x.json") << j.dump();
  const std::optional<Layout> l = LoadLayout(dir + "/pick_x.json", &error);
  ASSERT_TRUE(l) << error;
  const std::vector<WorkPoint> takes = WorkPoints(*l, "rail_take");
  const std::vector<WorkPoint> sets = WorkPoints(*l, "rail_set");
  ASSERT_EQ(takes.size(), sets.size());
  for (size_t k = 0; k < takes.size(); ++k) {
    EXPECT_TRUE(takes[k].has_x) << k;
    EXPECT_NEAR(std::abs(takes[k].x.normalized().dot(sets[k].x.normalized())), 1.0, 1e-12) << k;
    EXPECT_NEAR(takes[k].x.dot(takes[k].z), 0.0, 1e-12) << k;
  }
  j["name"] = "pick_x_along_axis";
  j["stocks"][0]["pick_x"] = {0.0, 0.0, 1.0};
  std::ofstream(dir + "/pick_x_along_axis.json") << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(dir + "/pick_x_along_axis.json", &error));
  EXPECT_NE(error.find("pick_x"), std::string::npos) << error;
}

TEST(LineI, HeldRailSetWaitsForTheStopsFirstModuleSet) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_i"), &error);
  ASSERT_TRUE(l) << error;
  // Stop 3: rails 4 and 5, modules 2 (place 0, first in the order) and 1.
  const std::vector<BayStep> steps = {
      Step(10, "rail_set", "rail_arm_0", 4, "3"), Step(11, "rail_set", "rail_arm_1", 5, "3"),
      Step(12, "module_set", "module_arm_a", 1, "3"),
      Step(13, "module_set", "module_arm_b", 2, "3"), Step(14, "strap_bolt", "nut_arm_0", 4, "3")};
  EXPECT_EQ(HeldRailSetAfter(*l, steps, steps[0]), 13);
  EXPECT_EQ(HeldRailSetAfter(*l, steps, steps[1]), 13);
  EXPECT_EQ(HeldRailSetAfter(*l, steps, steps[4]), -1);
  const std::optional<Layout> h = LoadLayout(LayoutPath("rover_cell_line_h"), &error);
  ASSERT_TRUE(h) << error;
  EXPECT_EQ(HeldRailSetAfter(*h, steps, steps[0]), -1);
}

// Each rail set of the committed plan (three bays): its work, a wait at the
// work pose that ends where its rail's strap bolt's work ends, its retreat.
TEST(LineI, PlanHoldsEachRailUntilItsBoltEnds) {
  for (const char* name : {"rover_cell_line_i", "rover_cell_line_i_m8"}) {
    const nlohmann::json p = ReadJson(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
    std::map<int, std::string> what;
    std::map<int, int> bay;
    for (const auto& s : p.at("steps")) {
      what[s.at("number").get<int>()] = s.at("what").get<std::string>();
      bay[s.at("number").get<int>()] = s.value("bay", 0);
    }
    std::map<std::pair<int, std::string>, double> bolt_end;  // (bay, "rail k") -> work end.
    for (const auto& a : p.at("arms")) {
      for (const auto& g : a.at("segments")) {
        const int n = g.at("step").get<int>();
        if (g.at("kind") == "work" && what[n].rfind("bolt ", 0) == 0) {
          bolt_end[{bay[n], what[n].substr(5)}] = g.at("t1").get<double>();
        }
      }
    }
    int held = 0;
    for (const auto& a : p.at("arms")) {
      const auto& segs = a.at("segments");
      for (size_t k = 0; k + 2 < segs.size(); ++k) {
        const int n = segs[k].at("step").get<int>();
        if (segs[k].at("kind") != "work" || what[n].rfind("set rail ", 0) != 0) continue;
        ASSERT_EQ(segs[k + 1].at("kind"), "wait") << name << " " << what[n];
        ASSERT_EQ(segs[k + 2].at("kind"), "retreat") << name << " " << what[n];
        EXPECT_EQ(segs[k + 1].at("held"), "") << name << " " << what[n];
        const double end = bolt_end.at({bay[n], what[n].substr(4)});
        EXPECT_NEAR(segs[k + 1].at("t1").get<double>(), end, 1e-6) << name << " " << what[n];
        ++held;
      }
    }
    EXPECT_EQ(held, std::string(name).find("_m8") != std::string::npos ? 27 : 30)
        << name;  // 3 bays.
  }
}

}  // namespace
}  // namespace cell::layout
