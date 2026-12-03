// The committed envelope has every field of the spec with its unit, no value
// set and status "not set", and the reader refuses to hand out a figure that
// is not set.
#include "interfaces/rover_envelope.h"

#include <cstdlib>
#include <string>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

namespace cell::interfaces {
namespace {

std::string EnvelopePath() {
  const char* path = std::getenv("ENVELOPE_PATH");
  return path ? path : "interfaces/rover_envelope.json";
}

// The fields and units the programs agreed on (spec 090, R3), in order.
const std::vector<std::pair<std::string, std::string>> kFields = {
    {"width", "m"},
    {"length", "m"},
    {"height", "m"},
    {"ground_clearance", "m"},
    {"mass", "kg"},
    {"payload", "kg"},
    {"speed_travel", "m/s"},
    {"speed_working", "m/s"},
    {"tube_axis_height_min", "m"},
    {"tube_axis_height_max", "m"},
    {"rotation_min", "rad"},
    {"rotation_max", "rad"},
    {"end_height_difference", "m"},
    {"axial_travel", "m"},
    {"grip_force", "N"},
    {"alignment_error", "m"},
};

TEST(RoverEnvelope, CommittedEnvelopeHasEveryFieldAndNoValue) {
  const RoverEnvelope envelope = RoverEnvelope::Load(EnvelopePath());
  EXPECT_EQ(envelope.status(), "not set");
  ASSERT_EQ(envelope.fields().size(), kFields.size());
  for (std::size_t i = 0; i < kFields.size(); ++i) {
    const EnvelopeField& f = envelope.fields()[i];
    EXPECT_EQ(f.name, kFields[i].first);
    EXPECT_EQ(f.unit, kFields[i].second) << f.name;
    EXPECT_FALSE(f.value.has_value()) << f.name;
    EXPECT_FALSE(f.what.empty()) << f.name;
  }
}

TEST(RoverEnvelope, RefusesEveryValueOfTheCommittedEnvelope) {
  const RoverEnvelope envelope = RoverEnvelope::Load(EnvelopePath());
  for (const auto& [name, unit] : kFields) {
    EXPECT_FALSE(envelope.is_set(name)) << name;
    EXPECT_THROW(envelope.value(name), NotSet) << name;
  }
}

TEST(RoverEnvelope, HandsOutOnlyAValueThatIsSet) {
  const RoverEnvelope set = RoverEnvelope::Parse(R"({"status": "set", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": 1.5},
      {"name": "mass", "unit": "kg", "what": "m", "value": null}]})");
  EXPECT_TRUE(set.is_set("width"));
  EXPECT_DOUBLE_EQ(set.value("width"), 1.5);
  EXPECT_EQ(set.unit("width"), "m");
  EXPECT_FALSE(set.is_set("mass"));
  EXPECT_THROW(set.value("mass"), NotSet);
  EXPECT_THROW(set.value("height"), std::out_of_range);
}

TEST(RoverEnvelope, RefusesANumberWhileTheStatusIsNotSet) {
  const RoverEnvelope draft = RoverEnvelope::Parse(R"({"status": "not set", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": 1.5}]})");
  EXPECT_FALSE(draft.is_set("width"));
  EXPECT_THROW(draft.value("width"), NotSet);
}

TEST(RoverEnvelope, RefusesAMalformedDocument) {
  EXPECT_THROW(RoverEnvelope::Parse("not json"), std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"fields": []})"), std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "maybe", "fields": []})"), std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "set", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": "wide"}]})"),
               std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "set", "fields": [
      {"name": "width", "what": "w", "value": 1}]})"),
               std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "set", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": 1},
      {"name": "width", "unit": "m", "what": "w", "value": 2}]})"),
               std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Load("interfaces/no_such_file.json"), std::runtime_error);
}

}  // namespace
}  // namespace cell::interfaces
