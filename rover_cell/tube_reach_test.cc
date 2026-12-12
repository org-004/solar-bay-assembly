// The rover cell's first use of the shared envelope: an answer with set
// figures, a refusal while the figures are not set, and the answer of the
// committed envelope (the rover beneath the modules: 0.912 to
// 2.262 m).
#include "rover_cell/tube_reach.h"

#include <cstdlib>
#include <string>

#include <gtest/gtest.h>

#include "interfaces/rover_envelope.h"

namespace cell::rover_cell {
namespace {

TEST(TubeReach, InsideTheRangeEndsIncluded) {
  const interfaces::RoverEnvelope envelope = interfaces::RoverEnvelope::Parse(R"({
      "status": "set", "fields": [
      {"name": "tube_axis_height_min", "unit": "m", "what": "low", "value": 0.8},
      {"name": "tube_axis_height_max", "unit": "m", "what": "high", "value": 1.6}]})");
  EXPECT_TRUE(TubeAxisReachable(envelope, 0.8));
  EXPECT_TRUE(TubeAxisReachable(envelope, 1.2));
  EXPECT_TRUE(TubeAxisReachable(envelope, 1.6));
  EXPECT_FALSE(TubeAxisReachable(envelope, 0.79));
  EXPECT_FALSE(TubeAxisReachable(envelope, 1.61));
}

TEST(TubeReach, RefusesWhileTheEnvelopeIsNotSet) {
  const interfaces::RoverEnvelope envelope = interfaces::RoverEnvelope::Parse(R"({
      "status": "not set", "fields": [
      {"name": "tube_axis_height_min", "unit": "m", "what": "low", "value": 0.8},
      {"name": "tube_axis_height_max", "unit": "m", "what": "high", "value": null}]})");
  EXPECT_THROW(TubeAxisReachable(envelope, 1.2), interfaces::NotSet);
}

// The committed envelope holds rover_cell_first's tube axis, 1.85 m.
TEST(TubeReach, TheCommittedEnvelopeHoldsTheCellsAxis) {
  const char* path = std::getenv("ENVELOPE_PATH");
  const interfaces::RoverEnvelope envelope =
      interfaces::RoverEnvelope::Load(path ? path : "interfaces/rover_envelope.json");
  EXPECT_TRUE(TubeAxisReachable(envelope, 1.85));
  EXPECT_FALSE(TubeAxisReachable(envelope, 0.91));
  EXPECT_FALSE(TubeAxisReachable(envelope, 2.27));
}

}  // namespace
}  // namespace cell::rover_cell
