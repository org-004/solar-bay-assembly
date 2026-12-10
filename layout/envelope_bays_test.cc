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
    EXPECT_NEAR(holds[b.near_hold].pose.translation().y() - centre, e.cradle_y_near(m), 0.0005) << m;
    EXPECT_NEAR(holds[b.far_hold].pose.translation().y() - centre, e.cradle_y_far(m), 0.0005) << m;
  }
}

TEST(EnvelopeBays, EveryRoverBeneathLayoutGripsItsBaysHolds) {
  const interfaces::RoverEnvelope e = Envelope();
  std::set<int> counts;
  int layouts = 0;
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
    EXPECT_EQ(grips[0], e.bay(m).near_hold) << name;
    EXPECT_EQ(grips[1], e.bay(m).far_hold) << name;
    counts.insert(m);
    ++layouts;
  }
  // The chosen cell's 9- and 8-module layouts are among them (v8, v8_m8, v8_ta, v8_ta_m8).
  EXPECT_GE(layouts, 4);
  EXPECT_EQ(counts, (std::set<int>{8, 9}));
}

}  // namespace
}  // namespace cell::layout
