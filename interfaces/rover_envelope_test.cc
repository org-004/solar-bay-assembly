// The committed envelope is set (run 145, the rover beneath the modules):
// every field of the spec and the fields runs 105 and 145 added, with their
// units, in order; a value for every field but the three the form leaves
// open, which the reader refuses; figures that hold together. The portal it
// replaced (run 105) stays readable, status "superseded", with the figures
// the portal cells read. The reader refuses to hand out a figure that is not
// set.
#include "interfaces/rover_envelope.h"

#include <cmath>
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

std::string PortalPath() {
  const char* path = std::getenv("PORTAL_ENVELOPE_PATH");
  return path ? path : "interfaces/rover_envelope_105_portal.json";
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
    // Added by run 145, the rover beneath the modules (interfaces/README.md).
    {"wheelbase", "m"},
    {"steering_lock", "rad"},
    {"turning_radius", "m"},
    {"cradle_side_shift_min", "m"},
    {"cradle_side_shift_max", "m"},
    {"mast_y_min", "m"},
    {"mast_y_max", "m"},
    {"pile_free_span", "m"},
};

// The fields of run 105's portal, the first 21 of kFields.
constexpr std::size_t kPortalFields = 21;

// The fields the form leaves open (null, with the reason in "basis").
const std::vector<std::string> kOpen = {"speed_working", "alignment_error", "inner_clear_width"};
const std::vector<std::string> kPortalOpen = {"speed_working", "grip_force", "alignment_error"};

bool In(const std::vector<std::string>& names, const std::string& name) {
  for (const std::string& n : names) {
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
    EXPECT_EQ(f.value.has_value(), !In(kOpen, f.name)) << f.name;
    EXPECT_FALSE(f.what.empty()) << f.name;
  }
}

TEST(RoverEnvelope, HandsOutTheSetFiguresAndRefusesTheOpenOnes) {
  const RoverEnvelope envelope = RoverEnvelope::Load(EnvelopePath());
  for (const auto& [name, unit] : kFields) {
    if (In(kOpen, name)) {
      EXPECT_FALSE(envelope.is_set(name)) << name;
      EXPECT_THROW(envelope.value(name), NotSet) << name;
    } else {
      EXPECT_TRUE(envelope.is_set(name)) << name;
      EXPECT_NO_THROW(envelope.value(name)) << name;
    }
  }
}

// Each field run 145 added, with run 140's figure.
TEST(RoverEnvelope, HandsOutTheNewFormsFields) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_DOUBLE_EQ(e.value("wheelbase"), 4.60);
  EXPECT_DOUBLE_EQ(e.value("steering_lock"), 0.6109);
  EXPECT_DOUBLE_EQ(e.value("turning_radius"), 3.29);
  EXPECT_DOUBLE_EQ(e.value("cradle_side_shift_min"), -0.245);
  EXPECT_DOUBLE_EQ(e.value("cradle_side_shift_max"), 0.245);
  // Branch org/176 only: the 8-module bay gripped at hold_2/hold_6 (run 176).
  EXPECT_DOUBLE_EQ(e.value("mast_y_min"), -2.860);
  EXPECT_DOUBLE_EQ(e.value("mast_y_max"), 1.716);
  EXPECT_DOUBLE_EQ(e.value("pile_free_span"), 7.20);
  EXPECT_DOUBLE_EQ(e.value("grip_force"), 4400.0);
  // No portal: the portal's inner clear width is refused, not guessed.
  EXPECT_THROW(e.value("inner_clear_width"), NotSet);
}

// The figures hold together: ranges are ordered; the body is wider than its
// track and longer than its wheelbase; the lowest axis is above the body at
// rest; the masts stand 4.576 m apart (hold_2/hold_6 of the 8-module bay on
// branch org/176, 0.572 m off its centre; hold_3/hold_7 of nine on main) within the body; the turning radius is counter-phase
// four-wheel steer's (wheelbase / 2) / tan(lock); the rover needs a
// pile-free span longer than itself and shorter than one bay (10.616 m, one
// pile per bay); and the payload holds the finished bay (410.3 kg).
TEST(RoverEnvelope, CommittedFiguresHoldTogether) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_LT(e.value("tube_axis_height_min"), e.value("tube_axis_height_max"));
  EXPECT_LT(e.value("rotation_min"), e.value("rotation_max"));
  EXPECT_LT(e.value("cradle_side_shift_min"), e.value("cradle_side_shift_max"));
  EXPECT_DOUBLE_EQ(e.value("cradle_side_shift_min"), -e.value("cradle_side_shift_max"));
  EXPECT_LT(e.value("track"), e.value("width"));
  EXPECT_LT(e.value("wheelbase"), e.value("length"));
  EXPECT_LT(e.value("ground_clearance"), e.value("height"));
  EXPECT_GT(e.value("tube_axis_height_min"), e.value("height"));
  EXPECT_NEAR(e.value("mast_y_max") - e.value("mast_y_min"), 7.596 - 3.020, 1e-9);
  // Branch org/176 only: the masts stand at hold_2/hold_6 of the 8-module bay
  // (9.472 m), so its centre is 0.572 m off their midpoint (2 x 0.572 = 1.144,
  // one module's pitch), not on it.
  EXPECT_NEAR(e.value("mast_y_min") + e.value("mast_y_max"), -1.144, 1e-9);
  EXPECT_LT(e.value("mast_y_max") - e.value("mast_y_min"), e.value("length"));
  EXPECT_NEAR(e.value("turning_radius"),
              e.value("wheelbase") / 2.0 / std::tan(e.value("steering_lock")), 0.01);
  EXPECT_GT(e.value("pile_free_span"), e.value("length"));
  EXPECT_LT(e.value("pile_free_span"), 10.616);
  EXPECT_GE(e.value("payload"), 410.3);
  EXPECT_GT(e.value("speed_cell"), 0.0);
  EXPECT_GT(e.value("accel_travel"), 0.0);
}

// Run 105's portal, superseded by run 145, keeps its fields and figures
// readable for the work landed on it (layout/layout_rover.h, the portal cells).
TEST(RoverEnvelope, ThePortalRecordIsSupersededAndReadable) {
  const RoverEnvelope e = RoverEnvelope::Load(PortalPath());
  EXPECT_EQ(e.status(), "superseded");
  EXPECT_TRUE(e.hands_out());
  ASSERT_EQ(e.fields().size(), kPortalFields);
  for (std::size_t i = 0; i < kPortalFields; ++i) {
    const EnvelopeField& f = e.fields()[i];
    EXPECT_EQ(f.name, kFields[i].first);
    EXPECT_EQ(f.unit, kFields[i].second) << f.name;
    EXPECT_EQ(e.is_set(f.name), !In(kPortalOpen, f.name)) << f.name;
  }
  // Run 105's figures, as the portal cells were checked with them.
  EXPECT_DOUBLE_EQ(e.value("width"), 3.5);
  EXPECT_DOUBLE_EQ(e.value("length"), 11.6);
  EXPECT_DOUBLE_EQ(e.value("inner_clear_width"), 2.97);
  EXPECT_DOUBLE_EQ(e.value("track"), 3.15);
  EXPECT_THROW(e.value("grip_force"), NotSet);
}

// The portal's figures held together (run 105): the portal is wider than its
// track and its inner clear width wider than the bay's modules (2.382 m), the
// bay passes under the crossbeams at the highest axis.
TEST(RoverEnvelope, ThePortalsFiguresHoldTogether) {
  const RoverEnvelope e = RoverEnvelope::Load(PortalPath());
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

TEST(RoverEnvelope, ASupersededRecordHandsOutOnlyAValueThatIsSet) {
  const RoverEnvelope old = RoverEnvelope::Parse(R"({"status": "superseded", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": 3.5},
      {"name": "mass", "unit": "kg", "what": "m", "value": null}]})");
  EXPECT_TRUE(old.is_set("width"));
  EXPECT_DOUBLE_EQ(old.value("width"), 3.5);
  EXPECT_FALSE(old.is_set("mass"));
  EXPECT_THROW(old.value("mass"), NotSet);
}

TEST(RoverEnvelope, RefusesANumberWhileTheStatusIsNotSet) {
  const RoverEnvelope draft = RoverEnvelope::Parse(R"({"status": "not set", "fields": [
      {"name": "width", "unit": "m", "what": "w", "value": 1.5}]})");
  EXPECT_FALSE(draft.hands_out());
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
