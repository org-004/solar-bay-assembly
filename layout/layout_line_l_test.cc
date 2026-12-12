// Line L's two-module gripper (run 331, layout/layout_pair.h): the tool's
// "pair" and a pallet's "frame" read and refused, the pair's partners, frames
// and takes, and the committed plans setting each stop's two modules as one
// load: both taken (frame 1's, then frame 2's spread), one work pose for both
// sets, the second set of no time, the pair held until the tack rivets of
// both modules end and the finish rivets after.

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
#include "layout/layout_pair.h"
#include "layout/layout_ways.h"  // TakesAhead, AheadWay.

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

TEST(LineL, PairPartnersFramesAndTakes) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_l"), &error);
  ASSERT_TRUE(l) << error;
  ASSERT_NE(PairToolOf(*l, "module_arm"), nullptr);
  EXPECT_NEAR(PairToolOf(*l, "module_arm")->pair_pitch_m, 1.144, 1e-9);
  EXPECT_EQ(PairToolOf(*l, "rail_arm_0"), nullptr);
  EXPECT_EQ(PairToolFor(*l, "module_set", 4), PairToolOf(*l, "module_arm"));
  // Stops: 0 alone, then 1-2, 3-4, 5-6, 7-8; the order 0,2,1,4,3,6,5,8,7.
  EXPECT_EQ(PairPartner(*l, 0), -1);
  EXPECT_EQ(PairPartner(*l, 1), 2);
  EXPECT_EQ(PairPartner(*l, 2), 1);
  EXPECT_EQ(PairPartner(*l, 8), 7);
  EXPECT_TRUE(PairFirst(*l, 0));
  EXPECT_TRUE(PairFirst(*l, 2));
  EXPECT_FALSE(PairFirst(*l, 1));
  EXPECT_TRUE(PairSecond(*l, "module_set", 1));
  EXPECT_FALSE(PairSecond(*l, "module_set", 2));
  EXPECT_FALSE(PairSecond(*l, "module_take", 1));
  EXPECT_EQ(PairSetPoint(*l, "module_set", 1), 2);
  EXPECT_EQ(PairSetPoint(*l, "module_set", 2), 2);
  EXPECT_EQ(PairSetPoint(*l, "module_set", 0), 0);
  // The first set of a pair lets go at once (the second holds); the second
  // and a lone module hold for their tacks.
  EXPECT_FALSE(HeldAtWorkStep(*l, "module_set", 2));
  EXPECT_TRUE(HeldAtWorkStep(*l, "module_set", 1));
  EXPECT_TRUE(HeldAtWorkStep(*l, "module_set", 0));
  EXPECT_EQ(HeldAfter(kHeldPairOpen), kHeldPair);
  EXPECT_EQ(HeldAfter("module"), "module");
  // Takes: take k = 0 (module 0) alone; k = 1 (module 2) with k = 2 (module 1).
  const std::vector<int> order = ModuleOrder(*l);
  EXPECT_EQ(PairTakes(*l, order, 0), (std::vector<int>{0}));
  EXPECT_EQ(PairTakes(*l, order, 1), (std::vector<int>{1, 2}));
  EXPECT_EQ(PairTakes(*l, order, 2), (std::vector<int>{}));
  // Points 0 and 1 (modules 0 and 2) from frame 1's pallet, 2 (module 1) frame 2's.
  EXPECT_EQ(PairFrameOfTake(*l, 0), 1);
  EXPECT_EQ(PairFrameOfTake(*l, 1), 1);
  EXPECT_EQ(PairFrameOfTake(*l, 2), 2);
  // Line K has no pair: every function falls back.
  const std::optional<Layout> k = LoadLayout(LayoutPath("rover_cell_line_k"), &error);
  ASSERT_TRUE(k) << error;
  EXPECT_EQ(PairToolOf(*k, "module_arm_a"), nullptr);
  EXPECT_EQ(PairPartner(*k, 1), -1);
  EXPECT_FALSE(PairSecond(*k, "module_set", 1));
  EXPECT_EQ(PairSetPoint(*k, "module_set", 1), 1);
  EXPECT_EQ(PairTakes(*k, ModuleOrder(*k), 2), (std::vector<int>{2}));
  EXPECT_EQ(HeldAtWorkStep(*k, "module_set", 1), HeldAtWork(*k, "module_set"));
  // Takes ahead: a pair arm's takes of a stage after the first; no other arm's.
  BayStep take;
  take.kind = "module_take";
  take.arm = "module_arm";
  take.index = 2;  // Module 1, stop 3.
  take.number = 1;
  take.stage = "3";
  EXPECT_TRUE(TakesAhead(*l, take));
  take.stage = "1";  // The first stage has none before it.
  EXPECT_FALSE(TakesAhead(*l, take));
  take.stage = "3";
  take.arm = "module_arm_a";
  EXPECT_FALSE(TakesAhead(*k, take));
  // The still window: open for good while the transfer is unknown.
  const WayWindow w = AheadWay(*l, 2, 30.0, -1.0, Built{});
  EXPECT_TRUE(w.still);
  EXPECT_EQ(w.from, 1);
  EXPECT_GT(w.t1, 1e8);
  EXPECT_NEAR(AheadWay(*l, 2, 30.0, 50.0, Built{}).t1, 50.0 - l->staging->transfer_s, 1e-12);
  EXPECT_EQ(WaysHorizon({w}, 40.0), 40.0);  // A still window keeps no block standing.
}

// A mixed run (run 295): the pallets' points named in the run's order
// (NameLineRunPoints) keep the pair's one take row over both pallets, and each
// take of every bay finds its module on the pallet of its frame.
TEST(LineL, MixedRunTakesEachFrameFromItsPallet) {
  std::string error;
  const std::optional<Layout> l9 = LoadLayout(LayoutPath("rover_cell_line_l"), &error);
  const std::optional<Layout> l8 = LoadLayout(LayoutPath("rover_cell_line_l_m8"), &error);
  ASSERT_TRUE(l9 && l8) << error;
  for (const std::vector<int>& counts :
       {std::vector<int>{9, 9, 9, 8, 8, 8}, std::vector<int>{8, 8, 8, 9, 9, 9}}) {
    Layout a = *l9, b = *l8;
    ASSERT_TRUE(NameLineRunPoints(counts, &a, &b));
    int taken = 0;
    for (int n : counts) {
      const Layout& x = n == 9 ? a : b;
      const std::vector<int> order = ModuleOrder(x);
      for (int k = 0; k < n; ++k) {
        EXPECT_EQ(PairFrameOfTake(x, taken + k), PairFirst(x, order[k]) ? 1 : 2)
            << n << " " << taken + k;
      }
      taken += n;
    }
    for (const Layout* x : {&a, &b}) {
      for (const Work& w : x->work) {
        if (w.kind == "module_take") EXPECT_EQ(PointsOf(*x, w).size(), 72u);
      }
    }
  }
}

TEST(LineL, PairAndFrameReadAndRefused) {
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_l"));
  const std::string dir = Dir("TEST_TMPDIR", "/tmp");
  auto load = [&](const std::string& name, std::string* error) {
    j["name"] = name;
    std::ofstream(dir + "/" + name + ".json") << j.dump();
    return LoadLayout(dir + "/" + name + ".json", error);
  };
  nlohmann::json* tool = nullptr;
  for (auto& a : j["arms"]) {
    for (auto& t : a["tools"]) {
      if (t.contains("pair")) tool = &t;
    }
  }
  ASSERT_NE(tool, nullptr);
  const nlohmann::json pair = (*tool)["pair"];
  std::string error;
  for (const auto& [key, bad] :
       std::vector<std::pair<std::string, double>>{{"pitch_m", 0.0}, {"open_m", -0.01}}) {
    (*tool)["pair"] = pair;
    (*tool)["pair"][key] = bad;
    error.clear();
    EXPECT_FALSE(load("bad_pair", &error)) << key;
    EXPECT_NE(error.find("pair"), std::string::npos) << error;
  }
  (*tool)["pair"] = pair;
  (*tool)["pair"].erase("note");
  error.clear();
  EXPECT_FALSE(load("pair_without_note", &error));
  (*tool)["pair"] = pair;
  j["pallets"][0]["frame"] = 3;
  error.clear();
  EXPECT_FALSE(load("bad_frame", &error));
  EXPECT_NE(error.find("frame"), std::string::npos) << error;
  j["pallets"][0]["frame"] = 1;
  error.clear();
  EXPECT_TRUE(load("good_pair", &error)) << error;
}

// The committed plans (three bays): at each stop of two modules the module
// arm takes the first (held "module"), then the second (frame 2 spread,
// "module pair open", closed to "module pair" after the take's retreat),
// sets the first with its work row's seconds and the second at the same
// pose in no time, waits until the later tack rivet of the two modules ends,
// and retreats; both modules' finish rivets start after the first set's work.
TEST(LineL, PlanSetsEachStopsModulesAsOneLoad) {
  for (const char* name : {"rover_cell_line_l", "rover_cell_line_l_m8"}) {
    const nlohmann::json p = ReadJson(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
    std::string error;
    const std::optional<Layout> l = LoadLayout(LayoutPath(name), &error);
    ASSERT_TRUE(l) << error;
    std::map<int, std::string> what;
    std::map<int, int> bay;
    for (const auto& s : p.at("steps")) {
      what[s.at("number").get<int>()] = s.at("what").get<std::string>();
      bay[s.at("number").get<int>()] = s.value("bay", 0);
    }
    std::map<std::pair<int, int>, double> tack_end, finish_start;
    for (const auto& a : p.at("arms")) {
      for (const auto& g : a.at("segments")) {
        const int n = g.at("step").get<int>();
        if (g.at("kind") != "work" || what[n].rfind("rivet ", 0) != 0) continue;
        const int m = std::stoi(what[n].substr(6));
        const int hole = std::stoi(what[n].substr(what[n].find('/') + 1));
        const std::pair<int, int> key{bay[n], m};
        if (RivetHeld(*l, m, hole)) {  // A tack (line.rivets_held).
          tack_end[key] = std::max(tack_end[key], g.at("t1").get<double>());
        } else {
          const double t0 = g.at("t0").get<double>();
          finish_start[key] = finish_start.count(key) ? std::min(finish_start[key], t0) : t0;
        }
      }
    }
    int pairs = 0;
    for (const auto& a : p.at("arms")) {
      if (a.at("name") != "module_arm") continue;
      const auto& segs = a.at("segments");
      for (size_t k = 0; k + 3 < segs.size(); ++k) {
        const auto& first = segs[k];
        const auto& second = segs[k + 1];
        const int n1 = first.at("step").get<int>(), n2 = second.at("step").get<int>();
        if (first.at("kind") != "work" || second.at("kind") != "work" ||
            what[n1].rfind("set module ", 0) != 0 || what[n2].rfind("set module ", 0) != 0) {
          continue;
        }
        const int m1 = std::stoi(what[n1].substr(11)), m2 = std::stoi(what[n2].substr(11));
        EXPECT_EQ(std::abs(m1 - m2), 1) << name << " " << what[n1];
        EXPECT_EQ(first.value("held", ""), kHeldPair) << name << " " << what[n1];
        EXPECT_EQ(second.value("held", ""), kHeldPair) << name << " " << what[n2];
        EXPECT_NEAR(first.at("t1").get<double>() - first.at("t0").get<double>(), 3.0, 1e-6) << name;
        EXPECT_NEAR(second.at("t1").get<double>(), second.at("t0").get<double>(), 1e-9) << name;
        EXPECT_EQ(first.at("to"), second.at("from")) << name << " " << what[n1];
        EXPECT_EQ(second.at("from"), second.at("to")) << name << " " << what[n2];
        ASSERT_EQ(segs[k + 2].at("kind"), "wait") << name << " " << what[n2];
        ASSERT_EQ(segs[k + 3].at("kind"), "retreat") << name << " " << what[n2];
        const double release = segs[k + 2].at("t1").get<double>();
        const int b = bay[n1];
        EXPECT_NEAR(release, std::max(tack_end.at({b, m1}), tack_end.at({b, m2})), 1e-6)
            << name << " " << what[n1];
        for (int m : {m1, m2})
          EXPECT_GT(finish_start.at({b, m}), first.at("t1").get<double>()) << name << " " << m;
        // The take before: frame 2's spread pair, closed after its retreat.
        ASSERT_GE(k, 3u);
        EXPECT_EQ(segs[k - 3].at("kind"), "retreat") << name;
        EXPECT_EQ(segs[k - 3].value("held", ""), kHeldPairOpen) << name << " " << what[n1];
        ++pairs;
      }
    }
    // Four pairs a bay at 9, three at 8 (its last stop sets module 7 alone).
    EXPECT_EQ(pairs, std::string(name).find("_m8") != std::string::npos ? 9 : 12) << name;
    // Takes ahead: before each transfer to a stop of modules, the arm has
    // started the takes of that stop's modules, set only after the transfer.
    int ahead = 0, transfers = 0;
    for (const auto& e : p.at("events")) {
      if (e.at("kind") != "transfer") continue;
      ++transfers;
      for (const auto& a : p.at("arms")) {
        if (a.at("name") != "module_arm") continue;
        const auto& segs = a.at("segments");
        for (size_t k = 0; k < segs.size(); ++k) {
          const int n = segs[k].at("step").get<int>();
          if (segs[k].at("kind") != "move" || what[n].rfind("take module ", 0) != 0 ||
              segs[k].at("t0").get<double>() >= e.at("t0").get<double>()) {
            continue;
          }
          size_t j = k;
          while (j < segs.size() &&
                 !(segs[j].at("kind") == "work" &&
                   what[segs[j].at("step").get<int>()].rfind("set module ", 0) == 0)) {
            ++j;
          }
          if (j < segs.size() && segs[j].at("t0").get<double>() >= e.at("t1").get<double>()) {
            ++ahead;
            break;
          }
        }
      }
    }
    EXPECT_GE(ahead, 3) << name << ": " << transfers << " transfers";  // At least one a bay.
  }
}

}  // namespace
}  // namespace cell::layout
