// Line M (task 368, docs/rover-cell-line-m/): line L with four KR 10 R1100-2
// rivet arms carrying a twin battery head with an XY float in its mount
// (8.28 kg), and line.rivet_move_early: each rivet arm moves to its tack's
// approach pose while the module arm sets the pair, and rises into the hole
// when the set's work ends. Here: the field read, the head inside the KR 10's
// payload diagram, and the committed plans moving early but never rising
// into a hole before its module's set has ended.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <utility>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "arm/arm_catalog.h"
#include "layout/layout.h"
#include "layout/layout_line.h"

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

TEST(LineM, RivetMoveEarlyIsReadOnLineMOnly) {
  std::string error;
  const std::optional<Layout> m = LoadLayout(LayoutPath("rover_cell_line_m"), &error);
  ASSERT_TRUE(m) << error;
  EXPECT_TRUE(MovesEarly(*m, "rivet"));
  EXPECT_FALSE(MovesEarly(*m, "module_set"));
  const std::optional<Layout> l = LoadLayout(LayoutPath("rover_cell_line_l"), &error);
  ASSERT_TRUE(l) << error;
  EXPECT_FALSE(MovesEarly(*l, "rivet"));
  nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_m"));
  j["name"] = "bad_move_early";
  j["line"]["rivet_move_early"] = "yes";
  const std::string path = Dir("TEST_TMPDIR", "/tmp") + "/bad_move_early.json";
  std::ofstream(path) << j.dump();
  error.clear();
  EXPECT_FALSE(LoadLayout(path, &error));
  EXPECT_NE(error.find("rivet_move_early"), std::string::npos) << error;
}

// The head's centre of mass as the checker's load row takes it (the tool's
// boxes at uniform density): 8.28 kg at 0.103 m on the flange's axis, over
// the KR 10's rated 5 kg and its 8 kg curve, inside its 9 kg curve (Lz 0.133
// on the axis).
TEST(LineM, TwinHeadWithItsFloatIsInsideTheKr10sDiagram) {
  const nlohmann::json j = ReadJson(LayoutPath("rover_cell_line_m"));
  int arms = 0;
  for (const auto& a : j.at("arms")) {
    if (a.at("name").get<std::string>().rfind("rivet_arm_", 0) != 0) continue;
    ++arms;
    EXPECT_EQ(a.at("model"), "kr10_r1100_2");
    const auto& t = a.at("tools").at(0);
    double v = 0.0, vz = 0.0, vx = 0.0, vy = 0.0;
    for (const auto& b : t.at("boxes")) {
      const double vol = b.at("size")[0].get<double>() * b.at("size")[1].get<double>() *
                         b.at("size")[2].get<double>();
      v += vol;
      vx += vol * b.at("pos")[0].get<double>();
      vy += vol * b.at("pos")[1].get<double>();
      vz += vol * b.at("pos")[2].get<double>();
    }
    const double kg = t.at("mass_kg").get<double>();
    EXPECT_NEAR(kg, 8.28, 1e-9);
    const ArmModel* kr10 = FindArmModel("kr10_r1100_2");
    ASSERT_NE(kr10, nullptr);
    const PayloadCurve* c = CurveHolding(*kr10, kg, vz / v, std::hypot(vx / v, vy / v));
    ASSERT_NE(c, nullptr);
    EXPECT_DOUBLE_EQ(c->kg, 9.0);
    EXPECT_LT(vz / v, 0.11);
  }
  EXPECT_EQ(arms, 4);
}

// The committed plans (three bays a type): no rivet's approach starts before
// its module's set has ended its work (R21 counts a rivet from its approach),
// and the tack moves run during the set.
TEST(LineM, PlanMovesToTheTackDuringTheSet) {
  for (const char* name : {"rover_cell_line_m", "rover_cell_line_m_m8"}) {
    const nlohmann::json p = ReadJson(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json");
    std::map<int, std::string> what;
    std::map<int, int> bay;
    for (const auto& s : p.at("steps")) {
      what[s.at("number").get<int>()] = s.at("what").get<std::string>();
      bay[s.at("number").get<int>()] = s.value("bay", 0);
    }
    std::map<std::pair<int, int>, double> set_end;  // (bay, module) to its set's work end.
    for (const auto& a : p.at("arms")) {
      for (const auto& g : a.at("segments")) {
        const int n = g.at("step").get<int>();
        if (g.at("kind") == "work" && what[n].rfind("set module ", 0) == 0) {
          set_end[{bay[n], std::stoi(what[n].substr(11))}] = g.at("t1").get<double>();
        }
      }
    }
    int rivets = 0, early = 0;
    for (const auto& a : p.at("arms")) {
      const auto& segs = a.at("segments");
      for (size_t k = 0; k + 1 < segs.size(); ++k) {
        const int n = segs[k].at("step").get<int>();
        if (segs[k].at("kind") != "move" || segs[k + 1].at("kind") != "approach" ||
            what[n].rfind("rivet ", 0) != 0 || segs[k + 1].at("step").get<int>() != n) {
          continue;
        }
        const auto it = set_end.find({bay[n], std::stoi(what[n].substr(6))});
        ASSERT_NE(it, set_end.end()) << name << " " << what[n];
        ++rivets;
        EXPECT_GE(segs[k + 1].at("t0").get<double>(), it->second - 1e-6) << name << " " << what[n];
        if (segs[k].at("t0").get<double>() < it->second - 1e-6) ++early;
      }
    }
    EXPECT_EQ(rivets, 3 * 4 * (std::string(name).find("_m8") != std::string::npos ? 8 : 9)) << name;
    EXPECT_GT(early, 0) << name;
  }
}

}  // namespace
}  // namespace cell::layout
