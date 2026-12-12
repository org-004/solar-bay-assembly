// The rover cell's layouts against the envelope's bays (run 194, R3): every
// layout on the rover beneath the modules (not the portal's) grips the holds
// the envelope gives its bay of `bay_modules` (hold_3/hold_7 at 9 and, since
// task 464, at 8: hold_2/hold_6 from the neck; hold_2/hold_6 from the plain
// end before it, task 196's rover_cell_v8_m8 and run 192's rover_cell_v8_ta_m8),
// and bay::Holds puts those holds where the envelope's cradles are, from the
// bay's centre, so the cell's rover body stands between the same cradles as
// field placement's.
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "bay/bay_hardware.h"
#include "interfaces/rover_envelope.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

interfaces::RoverEnvelope Envelope() {
  const char* path = std::getenv("ENVELOPE_PATH");
  return interfaces::RoverEnvelope::Load(path != nullptr ? path : "interfaces/rover_envelope.json");
}

TEST(EnvelopeBays, HoldsAreWhereTheEnvelopesCradlesAre) {
  const interfaces::RoverEnvelope e = Envelope();
  for (const interfaces::EnvelopeBay& b : e.bays()) {
    const int m = b.modules;
    const std::vector<bay::Hold> holds = bay::Holds(m);
    ASSERT_LT(b.far_hold, static_cast<int>(holds.size())) << m;
    const double centre = bay::SectionLength(m) / 2.0;
    EXPECT_NEAR(bay::SectionLength(m), e.bay_value(m, "length"), 1e-6) << m;
    EXPECT_NEAR(holds[b.near_hold].pose.translation().y() - centre, e.cradle_y_near(m), 0.0005)
        << m;
    EXPECT_NEAR(holds[b.far_hold].pose.translation().y() - centre, e.cradle_y_far(m), 0.0005) << m;
  }
}

TEST(EnvelopeBays, EveryRoverBeneathLayoutGripsItsBaysHolds) {
  const interfaces::RoverEnvelope e = Envelope();
  std::set<int> counts;
  int layouts = 0, kept = 0;
  for (const auto& entry : std::filesystem::directory_iterator(Dir())) {
    if (entry.path().extension() != ".json") continue;
    std::ifstream in(entry.path());
    const nlohmann::json j = nlohmann::json::parse(in);
    if (!j.contains("rover") || j["rover"].value("form", std::string()) == "portal") continue;
    const int m = j.value("bay_modules", 9);
    const std::string name = entry.path().stem().string();
    ASSERT_TRUE(e.has_bay(m)) << name << ": no bay of " << m << " modules in the envelope";
    const std::vector<int> grips = j["rover"]["grips"].get<std::vector<int>>();
    ASSERT_EQ(grips.size(), 2u) << name;
    // Task 464: the twins of 8 registered before it keep the envelope's grips
    // of then, hold_2/hold_6 (rover_cell/bay_count/README.md); the chosen
    // cell's are held below.
    if (m == 8 && grips == std::vector<int>{2, 6}) {
      ++kept;
      continue;
    }
    EXPECT_EQ(grips[0], e.bay(m).near_hold) << name;
    EXPECT_EQ(grips[1], e.bay(m).far_hold) << name;
    counts.insert(m);
    ++layouts;
  }
  // The chosen cell's 9- and 8-module layouts are among them (v8, v8_m8, v8_ta, v8_ta_m8).
  EXPECT_GE(layouts, 4);
  EXPECT_EQ(counts, (std::set<int>{8, 9}));
  EXPECT_GE(layouts - kept, 2);
}

// Task 464: the chosen rover-cell version grips both its bays where the
// envelope says: the 8 at hold_3/hold_7. Read from the registry's sources
// (rover_cell/versions/NAME.json, task 452): a promotion reaches the derived
// rover_cell/versions.json on main only after it lands.
TEST(EnvelopeBays, TheChosenCellGripsTheEnvelopesHolds) {
  const interfaces::RoverEnvelope e = Envelope();
  const char* dir = std::getenv("VERSIONS_DIR");
  std::vector<nlohmann::json> sources;
  for (const auto& entry :
       std::filesystem::directory_iterator(dir != nullptr ? dir : "rover_cell/versions")) {
    if (entry.path().extension() != ".json" || entry.path().filename() == "directions.json")
      continue;
    std::ifstream in(entry.path());
    sources.push_back(nlohmann::json::parse(in));
  }
  const nlohmann::json* chosen = nullptr;
  int n_chosen = 0;
  for (const nlohmann::json& x : sources) {
    if (x.value("direction", "") == "rover-cell" && x.value("status", "") == "chosen")
      chosen = &x, ++n_chosen;
  }
  EXPECT_EQ(n_chosen, 1);
  ASSERT_NE(chosen, nullptr);
  ASSERT_TRUE(chosen->contains("m8"));
  for (const nlohmann::json* rec : {&(*chosen)["layout"], &(*chosen)["m8"]["layout"]}) {
    const std::string file = (*rec)["path"].get<std::string>();
    std::ifstream lin(Dir() + "/" + std::filesystem::path(file).filename().string());
    const nlohmann::json j = nlohmann::json::parse(lin);
    const int m = j.value("bay_modules", 9);
    const std::vector<int> grips = j["rover"]["grips"].get<std::vector<int>>();
    EXPECT_EQ(grips, (std::vector<int>{e.bay(m).near_hold, e.bay(m).far_hold})) << file;
  }
}

}  // namespace
}  // namespace cell::layout
