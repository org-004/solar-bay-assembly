// The committed envelope is set (run 105): every field of the spec and the
// fields run 105 added, with their units, in order; a value for every field
// but the three the chosen form leaves open, which the reader refuses; and the
// reader refuses to hand out a figure that is not set.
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
    // Added by run 105 (interfaces/README.md, "Changes").
    {"inner_clear_width", "m"},
    {"track", "m"},
    {"accel_travel", "m/s^2"},
    {"speed_cell", "m/s"},
    {"accel_cell", "m/s^2"},
};

// The fields the chosen form leaves open (null, with the reason in "basis").
const std::vector<std::string> kOpen = {"speed_working", "grip_force", "alignment_error"};

bool IsOpen(const std::string& name) {
  for (const std::string& n : kOpen) {
    if (n == name) return true;
  }
  return false;
}

TEST(RoverEnvelope, CommittedEnvelopeIsSetWithEveryField) {
  const RoverEnvelope envelope = RoverEnvelope::Load(EnvelopePath());
  EXPECT_EQ(envelope.status(), "set");
  ASSERT_EQ(envelope.fields().size(), kFields.size());
  for (std::size_t i = 0; i < kFields.size(); ++i) {
    const EnvelopeField& f = envelope.fields()[i];
    EXPECT_EQ(f.name, kFields[i].first);
    EXPECT_EQ(f.unit, kFields[i].second) << f.name;
    EXPECT_EQ(f.value.has_value(), !IsOpen(f.name)) << f.name;
    EXPECT_FALSE(f.what.empty()) << f.name;
  }
}

TEST(RoverEnvelope, HandsOutTheSetFiguresAndRefusesTheOpenOnes) {
  const RoverEnvelope envelope = RoverEnvelope::Load(EnvelopePath());
  for (const auto& [name, unit] : kFields) {
    if (IsOpen(name)) {
      EXPECT_FALSE(envelope.is_set(name)) << name;
      EXPECT_THROW(envelope.value(name), NotSet) << name;
    } else {
      EXPECT_TRUE(envelope.is_set(name)) << name;
      EXPECT_NO_THROW(envelope.value(name)) << name;
    }
  }
}

// The figures hold together: a range is ordered, the portal is wider than its
// track and its inner clear width wider than the bay's modules (2.382 m), the
// bay passes under the crossbeams at the highest axis, and the payload holds
// the finished bay (410.3 kg).
TEST(RoverEnvelope, CommittedFiguresHoldTogether) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_LT(e.value("tube_axis_height_min"), e.value("tube_axis_height_max"));
  EXPECT_LT(e.value("rotation_min"), e.value("rotation_max"));
  EXPECT_LT(e.value("track"), e.value("width"));
  EXPECT_LT(e.value("inner_clear_width"), e.value("width"));
  EXPECT_GT(e.value("inner_clear_width"), 2.382);
  EXPECT_LT(e.value("ground_clearance"), e.value("height"));
  EXPECT_GT(e.value("ground_clearance"), e.value("tube_axis_height_max"));
  EXPECT_GT(e.value("length"), 10.616);
  EXPECT_GE(e.value("payload"), 410.3);
  EXPECT_GT(e.value("speed_cell"), 0.0);
  EXPECT_GT(e.value("accel_travel"), 0.0);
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
