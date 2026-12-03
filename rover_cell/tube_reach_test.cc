// The rover cell's first use of the shared envelope: an answer with set
// figures, a refusal with the committed (unset) envelope.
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
  const char* path = std::getenv("ENVELOPE_PATH");
  const interfaces::RoverEnvelope envelope =
      interfaces::RoverEnvelope::Load(path ? path : "interfaces/rover_envelope.json");
  EXPECT_THROW(TubeAxisReachable(envelope, 1.2), interfaces::NotSet);
}

}  // namespace
}  // namespace cell::rover_cell
