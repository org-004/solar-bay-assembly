// The committed envelope is set (run 145, the rover beneath the modules):
// every field of the spec and the fields runs 105, 145 and 194 added, with
// their units, in order; a value for every field but the six left open,
// which the reader refuses; figures that hold together; the two bays of the
// mix asked for by module count (run 194); task 355's suspension and 1.29 m
// body (run 352); task 362's drive at 2.0 m/s and battery (run 360); task 374's
// soft suspension and soil tyre (run 370), design soils (run 367) and the
// published charge voltage (run 365); task 379's 16 in tyre (Trelleborg
// 180/90-16 AF302 at 2.2 bar), its damping and the drive re-sized for its
// rolling radius; task 434's four lashing eyes (run 429) and the rover's
// mass everything counted. The portal it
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
    // Added by run 194: the entry's figures (interfaces/README.md).
    {"steering_rate", "rad/s"},
    {"steering_added_mass_min", "kg"},
    {"steering_added_mass_max", "kg"},
    {"steering_power_peak", "W"},
    {"pitch_min", "rad"},
    {"pitch_max", "rad"},
    {"roll_added_mass", "kg"},
    {"mast_speed", "m/s"},
    {"mast_accel", "m/s^2"},
    // Added by task 327: the drive for a 15 % grade laden, and the sensors'
    // sums (interfaces/README.md).
    {"drive_force_hold", "N"},
    {"drive_force_start", "N"},
    {"drive_rolling_resistance", "N/N"},
    {"drive_driven_wheel_load", "N"},
    {"drive_traction_ratio_start", "N/N"},
    {"drive_wheel_torque_peak", "N m"},
    {"drive_mass", "kg"},
    {"drive_added_mass_min", "kg"},
    {"drive_added_mass_max", "kg"},
    {"drive_power_peak", "W"},
    {"drive_added_power_peak", "W"},
    {"drive_power_continuous", "W"},
    {"sensors_mass", "kg"},
    {"sensors_power", "W"},
    // Added by task 355: the suspension for 2 m/s and the 1.29 m body's tyre
    // (run 352; interfaces/README.md).
    {"speed_travel_locked", "m/s"},
    {"tyre_section_width_max", "m"},
    // Added by task 374: the working tyre on all ground (run 370).
    {"tyre_vertical_stiffness", "N/m"},
    {"tyre_deflection_ratio", "1"},
    // Added by task 379: the AF302 implement tyre at its design pressure.
    {"tyre_outside_diameter", "m"},
    {"tyre_rolling_radius", "m"},
    {"tyre_inflation_pressure", "Pa"},
    {"tyre_rated_load_driving", "kg"},
    {"suspension_frequency", "Hz"},
    {"suspension_damping_ratio", "1"},
    {"suspension_rebound_ratio", "1"},  // task 374 (run 370)
    {"suspension_travel", "m"},
    {"suspension_stroke_half", "m"},  // task 379
    {"suspension_least_frequency", "Hz"},
    {"suspension_least_damping_ratio", "1"},
    {"suspension_least_travel", "m"},
    {"suspension_added_mass", "kg"},
    {"suspension_lock_time", "s"},
    {"suspension_locked_stiffness_min", "N/m"},
    {"suspension_locked_stiffness_max", "N/m"},
    {"suspension_power_driving", "W"},
    {"suspension_level_power_peak", "W"},
    {"battery_added_mass", "kg"},
    {"battery_cells_series", "1"},
    {"battery_cells_parallel", "1"},
    {"battery_energy_nominal", "J"},
    {"battery_energy_usable", "J"},
    {"battery_charge_power", "W"},
    {"battery_charge_time", "s"},
    {"battery_energy_cycle", "J"},
    {"battery_energy_shift", "J"},
    {"battery_shift_need", "J"},
    {"battery_string_voltage_max", "V"},
    {"battery_string_voltage_nominal", "V"},
    {"battery_contact_current_max", "A"},
    {"battery_contact_current_rated", "A"},
    // Added by task 374: the design soils and the start on soft ground (run 367).
    {"soil_cone_index_min", "Pa"},
    {"soil_cone_index_max", "Pa"},
    {"soil_cone_index_gentle_start", "Pa"},
    {"accel_start_soft_ground", "m/s^2"},
    // Added by task 434: the lashing eyes a person chains the rover down by
    // on a trailer (run 429), the frame's masses no other field held, and
    // the rover everything counted.
    {"tie_down_count", "1"},
    {"tie_down_x", "m"},
    {"tie_down_y", "m"},
    {"tie_down_z", "m"},
    {"tie_down_protrusion", "m"},
    {"tie_down_working_load_limit", "N"},
    {"tie_down_added_mass", "kg"},
    {"frame_added_mass", "kg"},
    {"mass_counted", "kg"},
    // Added by task 486: the sun shrouds of task 441 on the carriage.
    {"shroud_joint_mass", "kg"},
    {"shroud_far_mass", "kg"},
    {"shroud_added_mass", "kg"},
    {"shroud_close_time", "s"},
};

// The fields of run 105's portal, the first 21 of kFields.
constexpr std::size_t kPortalFields = 21;

// The fields the form leaves open (null, with the reason in "basis").
// Task 217 set mast_speed and mast_accel.
const std::vector<std::string> kOpen = {"speed_working", "alignment_error", "inner_clear_width",
                                        "roll_added_mass"};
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
  EXPECT_DOUBLE_EQ(e.value("mast_y_min"), -2.288);
  EXPECT_DOUBLE_EQ(e.value("mast_y_max"), 2.288);
  EXPECT_DOUBLE_EQ(e.value("pile_free_span"), 7.20);
  EXPECT_DOUBLE_EQ(e.value("grip_force"), 4400.0);
  // No portal: the portal's inner clear width is refused, not guessed.
  EXPECT_THROW(e.value("inner_clear_width"), NotSet);
}

// The figures hold together: ranges are ordered; the body is wider than its
// track and longer than its wheelbase; the lowest axis is above the body at
// rest; the masts stand at hold_3 and hold_7 (4.576 m apart, symmetric about
// the bay's centre) within the body; the turning radius is counter-phase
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
  EXPECT_DOUBLE_EQ(e.value("mast_y_min"), -e.value("mast_y_max"));
  EXPECT_LT(e.value("mast_y_max") - e.value("mast_y_min"), e.value("length"));
  EXPECT_NEAR(e.value("turning_radius"),
              e.value("wheelbase") / 2.0 / std::tan(e.value("steering_lock")), 0.01);
  EXPECT_GT(e.value("pile_free_span"), e.value("length"));
  EXPECT_LT(e.value("pile_free_span"), 10.616);
  EXPECT_GE(e.value("payload"), 410.3);
  EXPECT_GT(e.value("speed_cell"), 0.0);
  EXPECT_GT(e.value("accel_travel"), 0.0);
}

constexpr double kDeg = 3.14159265358979323846 / 180.0;

// Run 194: the entry's figures the field already assumes. The steering rate
// is 161/162's 90 deg/s; pitch +-4.2 deg and roll +-14.5 deg are run 169's
// option B, which widen rotation_min/max (+-10 deg) and end_height_difference
// (pitch +-3 deg on the 9-module bay's 10.616 m, now 4.2 deg); the masses
// nobody knows and the masts' speed and acceleration (run 184 not landed with
// its limits held) are refused.
TEST(RoverEnvelope, HandsOutTheEntrysFigures) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_NEAR(e.value("steering_rate"), 90.0 * kDeg, 1e-4);
  EXPECT_EQ(e.unit("steering_rate"), "rad/s");
  EXPECT_DOUBLE_EQ(e.value("steering_added_mass_min"), 72.0);
  EXPECT_DOUBLE_EQ(e.value("steering_added_mass_max"), 91.0);
  EXPECT_DOUBLE_EQ(e.value("steering_power_peak"), 3500.0);
  EXPECT_NEAR(e.value("pitch_max"), 4.2 * kDeg, 1e-4);
  EXPECT_DOUBLE_EQ(e.value("pitch_min"), -e.value("pitch_max"));
  EXPECT_NEAR(e.value("rotation_max"), 14.5 * kDeg, 1e-4);
  EXPECT_DOUBLE_EQ(e.value("rotation_min"), -e.value("rotation_max"));
  EXPECT_NEAR(e.value("end_height_difference"), 10.616 * std::tan(e.value("pitch_max")), 0.001);
  EXPECT_LT(e.value("steering_added_mass_min"), e.value("steering_added_mass_max"));
  EXPECT_THROW(e.value("roll_added_mass"), NotSet);
  // Task 217: run 179's masts reeved 2:1, as field placement simulates them.
  EXPECT_DOUBLE_EQ(e.value("mast_speed"), 0.40);
  EXPECT_DOUBLE_EQ(e.value("mast_accel"), 2.0);
}

// Run 194: both bays of the mix are design cases (the owner, 2026-12-04),
// asked for by module count: the 9-module bay at hold_3/hold_7, centred
// (its cradles are mast_y_min/mast_y_max, unchanged), and the 8-module bay at
// hold_3/hold_7 from its plain end (hold_2/hold_6 from its neck, task 464;
// hold_2/hold_6 from the plain end before it), cradles -1.716 / +2.860 m from
// its centre, CoG 4.736 m from the plain end. For each, hold k at 1.144 k - 0.412 m from the plain
// end (bay/bay_hardware.h) less the CoG is where the envelope puts its cradle, so the masts' one
// spacing (4.576 m) grips both.
TEST(RoverEnvelope, HoldsBothBaysOfTheMix) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  ASSERT_EQ(e.bays().size(), 2u);
  ASSERT_TRUE(e.has_bay(9));
  ASSERT_TRUE(e.has_bay(8));
  EXPECT_FALSE(e.has_bay(10));
  EXPECT_THROW(e.bay(10), std::out_of_range);
  EXPECT_THROW(e.bay_value(8, "colour"), std::out_of_range);

  const EnvelopeBay& nine = e.bay(9);
  EXPECT_EQ(nine.near_hold, 3);
  EXPECT_EQ(nine.far_hold, 7);
  EXPECT_DOUBLE_EQ(e.bay_value(9, "length"), 10.616);
  EXPECT_DOUBLE_EQ(e.bay_value(9, "mass"), 410.3);
  EXPECT_DOUBLE_EQ(e.bay_value(9, "cog_from_plain_end"), 5.308);
  EXPECT_DOUBLE_EQ(e.cradle_y_near(9), e.value("mast_y_min"));
  EXPECT_DOUBLE_EQ(e.cradle_y_far(9), e.value("mast_y_max"));
  EXPECT_DOUBLE_EQ(e.bay_value(9, "pile_top_min"), 1.21);
  EXPECT_DOUBLE_EQ(e.bay_value(9, "pile_top_max"), 1.47);

  const EnvelopeBay& eight = e.bay(8);
  EXPECT_EQ(eight.near_hold, 3);
  EXPECT_EQ(eight.far_hold, 7);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "length"), 9.472);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "mass"), 365.3);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "cog_from_plain_end"), 4.736);
  EXPECT_NEAR(e.cradle_y_near(8), -1.716, 1e-9);
  EXPECT_NEAR(e.cradle_y_far(8), 2.860, 1e-9);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "masts_midpoint_y"), 0.572);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "pile_top_min"), 1.21);
  EXPECT_DOUBLE_EQ(e.bay_value(8, "pile_top_max"), 1.66);

  for (const EnvelopeBay& b : e.bays()) {
    const int m = b.modules;
    EXPECT_TRUE(b.design_case) << m;
    EXPECT_NE(b.basis.find("the owner, 2026-12-04"), std::string::npos) << m;
    EXPECT_FALSE(b.findings.empty()) << m;
    // The finished bay: first rail 0.160, m pitches, last rail 0.060, neck 0.100.
    EXPECT_NEAR(e.bay_value(m, "length"), 0.160 + 1.144 * m + 0.060 + 0.100, 1e-9) << m;
    EXPECT_NEAR(e.bay_value(m, "cog_from_plain_end"), e.bay_value(m, "length") / 2.0, 1e-9) << m;
    const double cog = e.bay_value(m, "cog_from_plain_end");
    EXPECT_NEAR(e.cradle_y_near(m), 1.144 * b.near_hold - 0.412 - cog, 1e-9) << m;
    EXPECT_NEAR(e.cradle_y_far(m), 1.144 * b.far_hold - 0.412 - cog, 1e-9) << m;
    EXPECT_NEAR(e.cradle_y_far(m) - e.cradle_y_near(m), 4.576, 1e-9) << m;
    EXPECT_LE(e.bay_value(m, "mass"), e.value("payload")) << m;
    EXPECT_LT(e.bay_value(m, "pile_top_min"), e.bay_value(m, "pile_top_max")) << m;
    // Every field of a bay has a value; none is left open.
    for (const EnvelopeField& f : b.fields) EXPECT_TRUE(f.value.has_value()) << m << " " << f.name;
  }
  // The 8-module bay lifts the pile-top cap (1.47 -> 1.66 m, run 174; task 464
  // re-derived it neck first at hold_3/hold_7).
  EXPECT_GT(e.bay_value(8, "pile_top_max"), e.bay_value(9, "pile_top_max"));
}

TEST(RoverEnvelope, ABayIsAskedForByItsModuleCountAndRefusedWhenNotSet) {
  const std::string bays = R"("bays": [
      {"modules": 8, "grips": [2, 6], "design_case": true, "basis": "b", "findings": "f", "fields": [
        {"name": "masts_midpoint_y", "unit": "m", "what": "w", "value": -0.572},
        {"name": "mass", "unit": "kg", "what": "m", "value": null}]}])";
  const std::string mast = R"({"name": "mast_y_min", "unit": "m", "what": "w", "value": -2.288},
      {"name": "mast_y_max", "unit": "m", "what": "w", "value": 2.288})";
  const RoverEnvelope set =
      RoverEnvelope::Parse(R"({"status": "set", "fields": [)" + mast + "], " + bays + "}");
  EXPECT_NEAR(set.cradle_y_near(8), -2.860, 1e-12);
  EXPECT_NEAR(set.cradle_y_far(8), 1.716, 1e-12);
  EXPECT_THROW(set.bay_value(8, "mass"), NotSet);
  EXPECT_THROW(set.bay_value(9, "mass"), std::out_of_range);
  const RoverEnvelope draft =
      RoverEnvelope::Parse(R"({"status": "not set", "fields": [)" + mast + "], " + bays + "}");
  EXPECT_THROW(draft.bay_value(8, "masts_midpoint_y"), NotSet);
  // A document without bays (the portal's record) has none.
  EXPECT_TRUE(RoverEnvelope::Load(PortalPath()).bays().empty());
}

TEST(RoverEnvelope, RefusesAMalformedBay) {
  const auto doc = [](const std::string& bay) {
    return R"({"status": "set", "fields": [], "bays": [)" + bay + "]}";
  };
  const std::string fields =
      R"("fields": [{"name": "mass", "unit": "kg", "what": "m", "value": 1}])";
  const std::string good =
      R"({"modules": 8, "grips": [2, 6], "design_case": true, "basis": "b", "findings": "f", )" +
      fields + "}";
  EXPECT_NO_THROW(RoverEnvelope::Parse(doc(good)));
  EXPECT_THROW(RoverEnvelope::Parse(doc(good + ", " + good)), std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(
                   doc(R"({"grips": [2, 6], "design_case": true, "basis": "b", "findings": "f", )" +
                       fields + "}")),
               std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(doc(
          R"({"modules": 8, "grips": [6, 2], "design_case": true, "basis": "b", "findings": "f", )" +
          fields + "}")),
      std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(doc(
          R"({"modules": 8, "grips": [2, 9], "design_case": true, "basis": "b", "findings": "f", )" +
          fields + "}")),
      std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(
          doc(R"({"modules": 8, "grips": [2, 6], "basis": "b", "findings": "f", )" + fields + "}")),
      std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(
                   doc(R"({"modules": 8, "grips": [2, 6], "design_case": true, "findings": "f", )" +
                       fields + "}")),
               std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(doc(
          R"({"modules": 8, "grips": [2, 6], "design_case": true, "basis": "b", "findings": "f", "fields": [{"name": "mass", "unit": "kg", "what": "m", "value": "heavy"}]})")),
      std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "set", "fields": [], "bays": {}})"),
               std::runtime_error);
}

// Task 327's drive, re-derived by task 362 at run 360's converged laden mass
// and by task 379 for the AF302's 0.349 m rolling radius (2,855.4 kg with the
// 9-module bay): it holds and starts the rover on the
// field's 15 % grade at accel_travel, with its traction on four driven wheels,
// as the fields' bases derive them; run 140's 2,500 N (the scene's
// kDriveForce) does not hold it. Its power is at speed_travel (2.0 m/s).
TEST(RoverEnvelope, HandsOutTheDriveForTheGrade) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  constexpr double kMass = 2946.3, kG = 9.81;  // task 486 (was 2,855.4, task 379)
  const double theta = std::atan(0.15);
  const double weight = kMass * kG;
  EXPECT_NEAR(e.value("drive_force_hold"), weight * std::sin(theta), 1.0);
  EXPECT_NEAR(e.value("drive_driven_wheel_load"), weight * std::cos(theta), 1.0);
  EXPECT_NEAR(e.value("drive_force_start"),
              e.value("drive_force_hold") +
                  e.value("drive_rolling_resistance") * e.value("drive_driven_wheel_load") +
                  kMass * e.value("accel_travel"),
              1.0);
  EXPECT_NEAR(e.value("drive_traction_ratio_start"),
              e.value("drive_force_start") / e.value("drive_driven_wheel_load"), 0.001);
  EXPECT_NEAR(e.value("drive_wheel_torque_peak"),
              e.value("drive_force_start") * e.value("tyre_rolling_radius") / 4.0, 1.0);
  EXPECT_GT(e.value("drive_force_hold"), 2500.0);  // run 140's drive does not hold 15 % laden
  EXPECT_LT(e.value("drive_traction_ratio_start"), 0.5);
  // Task 362 (run 360): sized at speed_travel, 2.0 m/s; task 327 sized it at 1.0.
  const double v = e.value("speed_travel");
  EXPECT_DOUBLE_EQ(v, 2.0);
  // 2 W: the force is given to the newton.
  EXPECT_NEAR(e.value("drive_power_peak"), e.value("drive_force_start") * v / 0.85, 2.0);
  EXPECT_NEAR(e.value("drive_power_peak"), 22401.0, 50.0);
  EXPECT_NEAR(e.value("drive_added_power_peak"), e.value("drive_power_peak") - 2500.0 * v / 0.85,
              1.0);
  const double climb = e.value("drive_force_hold") +
                       e.value("drive_rolling_resistance") * e.value("drive_driven_wheel_load");
  EXPECT_NEAR(e.value("drive_power_continuous"), climb * v / 0.85, 2.0);
  EXPECT_NEAR(e.value("drive_power_continuous"), 15469.0, 50.0);
  EXPECT_LT(e.value("drive_power_continuous"), e.value("drive_power_peak"));
  EXPECT_LT(e.value("drive_added_mass_min"), e.value("drive_added_mass_max"));
  EXPECT_DOUBLE_EQ(e.value("drive_added_mass_max"), e.value("drive_mass"));
  EXPECT_DOUBLE_EQ(e.value("drive_mass"),
                   197.6);  // task 486: 4 x (gear 33.1 + PMS 120 12.3 + inverter 4.0)
  EXPECT_NEAR(e.value("drive_added_mass_min"),
              e.value("drive_mass") * (1.0 - 2500.0 / e.value("drive_force_start")), 0.5);
  // The laden mass it was sized at is the rover everything counted with this
  // drive and the battery: mass 1,500 + mast tops, carriages and wheels 290
  // (the scene) + the steering + reeving 20 + the sensors + the suspension +
  // the drive + the battery, and the 9-module bay. Task 379 re-converged
  // the drive with task 374's 0.4 kg of valving in the suspension; task 486
  // with the lashing eyes and the shrouds, its converge counting the
  // battery in whole 24-cell modules (253.5 kg, the field's 251.5: +2.0 kg).
  EXPECT_NEAR(kMass,
              e.value("mass") + 290.0 + e.value("steering_added_mass_max") + 20.0 +
                  e.value("sensors_mass") + e.value("suspension_added_mass") +
                  e.value("drive_mass") + e.value("battery_added_mass") +
                  e.value("tie_down_added_mass") + e.value("shroud_added_mass") +
                  e.bay_value(9, "mass"),
              2.1);
}

// Task 362 (run 360's option B): the battery charged at the cell on every
// visit, its string at or below the floor contacts' 60 V DC listing, its
// current within two 600 A contact sets, and the shift's summed shortfall
// within its usable energy.
TEST(RoverEnvelope, HandsOutTheBatteryChargedAtTheCell) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  constexpr double kWh = 3.6e6;
  const double series = e.value("battery_cells_series"),
               parallel = e.value("battery_cells_parallel");
  EXPECT_DOUBLE_EQ(series, 21.0);
  EXPECT_DOUBLE_EQ(series * parallel,
                   21.0 * 17.0);  // task 486: 17 strings (run 360's 14 modules' 336 cells before)
  EXPECT_NEAR(e.value("battery_energy_nominal"), series * parallel * 20.0 * 2.3 * 3600.0, 3600.0);
  EXPECT_NEAR(e.value("battery_energy_usable"), 0.85 * e.value("battery_energy_nominal"), 3600.0);
  EXPECT_NEAR(e.value("battery_string_voltage_nominal"), series * 2.3, 0.05);
  // Toshiba SCiB's published full charge, 2.7 V a cell (run 365; task 374).
  EXPECT_NEAR(e.value("battery_string_voltage_max"), series * 2.7, 0.05);
  EXPECT_LE(e.value("battery_string_voltage_max"), 60.0);  // Enduro+ UL 583 listing
  EXPECT_DOUBLE_EQ(e.value("battery_contact_current_rated"), 2 * 600.0);
  EXPECT_NEAR(e.value("battery_contact_current_max"),
              e.value("battery_charge_power") / (series * 2.2), 1.0);
  EXPECT_LE(e.value("battery_contact_current_max"), e.value("battery_contact_current_rated"));
  // 3 C of the nominal energy, for the visit less 10 s.
  EXPECT_NEAR(e.value("battery_charge_power"), 3.0 * e.value("battery_energy_nominal") / 3600.0,
              2.0);
  EXPECT_DOUBLE_EQ(e.value("battery_charge_time"), 147.4 - 10.0);
  // At the rover re-converged with the shrouds and the eyes (task 486; 2.162 and 57.155 at task
  // 379's).
  EXPECT_NEAR(e.value("battery_energy_cycle") / kWh, 2.229, 0.0005);
  EXPECT_NEAR(e.value("battery_energy_shift") / kWh, 58.942, 0.05);
  const double cycles =
      std::ceil(e.value("battery_energy_shift") / e.value("battery_energy_cycle"));
  const double shortfall = e.value("battery_energy_cycle") -
                           e.value("battery_charge_power") * e.value("battery_charge_time");
  // 0.02 kWh: task 486's need is 362's, at the charge power of whole 24-cell modules (15: 49.5 kW),
  // the field's 357 cells take 49.3 kW (14 modules' 336 cells were both before).
  EXPECT_NEAR(e.value("battery_shift_need"), cycles * shortfall + e.value("battery_energy_cycle"),
              0.02 * kWh);
  EXPECT_LT(e.value("battery_shift_need"), e.value("battery_energy_usable"));
  // The cells x 14 kg / 24 cells (a module's) x 1.15 pack + 2 collectors x 6 kg.
  EXPECT_NEAR(e.value("battery_added_mass"), series * parallel * 14.0 / 24.0 * 1.15 + 2 * 6.0,
              0.05);
}

// Task 327: the sensors the landed placement controller reads, each with its
// part, count, place, phases and basis, a mass and a power a unit; their sums
// are sensors_mass and sensors_power.
TEST(RoverEnvelope, HandsOutThePlacementSensors) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  ASSERT_EQ(e.sensors().size(), 3u);
  const std::vector<std::pair<std::string, int>> kSensors = {
      {"grip_imu", 1}, {"profilers", 2}, {"snapshot_camera", 1}};
  double mass = 0, power = 0;
  for (std::size_t i = 0; i < kSensors.size(); ++i) {
    const EnvelopeSensor& s = e.sensors()[i];
    EXPECT_EQ(s.name, kSensors[i].first);
    EXPECT_EQ(s.count, kSensors[i].second) << s.name;
    EXPECT_FALSE(s.part.empty() || s.where.empty() || s.phases.empty() || s.basis.empty())
        << s.name;
    mass += s.count * e.sensor_value(s.name, "mass");
    power += s.count * e.sensor_value(s.name, "power");
  }
  EXPECT_NE(e.sensor("grip_imu").part.find("ADIS16495"), std::string::npos);
  EXPECT_NE(e.sensor("profilers").part.find("Gocator 2350"), std::string::npos);
  // Task 486: the Mech-Eye PRO S in place of the Zivid 2+ M60 (439's F2), its capture and light
  // rating.
  EXPECT_NE(e.sensor("snapshot_camera").part.find("Mech-Eye PRO S"), std::string::npos);
  EXPECT_NE(e.sensor("snapshot_camera").phases.find("P1"), std::string::npos);
  EXPECT_DOUBLE_EQ(e.sensor_value("profilers", "power"), 13.0);
  EXPECT_DOUBLE_EQ(e.sensor_value("snapshot_camera", "mass"), 1.6);
  EXPECT_DOUBLE_EQ(e.sensor_value("snapshot_camera", "capture_time"), 0.6);
  EXPECT_DOUBLE_EQ(e.sensor_value("snapshot_camera", "light_rating"), 80000.0);
  EXPECT_NEAR(mass, e.value("sensors_mass"), 1e-9);
  EXPECT_NEAR(power, e.value("sensors_power"), 0.01);
  EXPECT_THROW(e.sensor("lidar"), std::out_of_range);
  EXPECT_THROW(e.sensor_value("grip_imu", "noise"), std::out_of_range);
  // The portal's record has none.
  EXPECT_TRUE(RoverEnvelope::Load(PortalPath()).sensors().empty());
}

// Task 355: run 352's suspension and body, softened by task 374 (run 370).
// Unlocked, on the AF302 at 2.2 bar (215 kN/m, task 379), the suspension gives
// speed_travel 2.0 m/s on run 365's ground with a 100 mm one-track pothole
// (the design point 1.25 Hz, 0.25, rebound : compression 1 : 3, 99.4 of 100 mm
// at 235 kN/m with the cross slope's lean; the least 1.25 Hz, 0.3, 97.8 mm); locked, the
// rover is unsprung on its tyres (0.25 m/s at 300 kN/m) and each corner is the
// oil column (9.0 MN/m) in series with the tyre. The body is 1.29 m on the
// 1.10 m track with tyres of section <= 0.180 m (Camso's 179 mm fits, BKT's
// 193 mm does not), inside the body by at least 5 mm a side.
TEST(RoverEnvelope, HandsOutTheSuspensionAndTheNarrowBody) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_DOUBLE_EQ(e.value("speed_travel"), 2.0);
  EXPECT_DOUBLE_EQ(e.value("speed_travel_locked"), 0.25);
  EXPECT_LT(e.value("speed_travel_locked"), e.value("speed_travel"));
  EXPECT_DOUBLE_EQ(e.value("width"), 1.29);
  EXPECT_DOUBLE_EQ(e.value("track"), 1.10);
  // Task 486: the AF302 at its widest in service (379), 1.0 mm a side beyond the body (was
  // the 6.50-10's 0.180).
  EXPECT_DOUBLE_EQ(e.value("tyre_section_width_max"), 0.192);
  const double outer_wall = e.value("track") / 2.0 + e.value("tyre_section_width_max") / 2.0;
  EXPECT_NEAR(outer_wall - e.value("width") / 2.0, 0.001, 1e-9);
  EXPECT_DOUBLE_EQ(e.value("suspension_frequency"), 1.25);
  EXPECT_DOUBLE_EQ(e.value("suspension_damping_ratio"), 0.25);  // task 379
  EXPECT_NEAR(e.value("suspension_rebound_ratio"), 1.0 / 3.0, 0.001);
  EXPECT_DOUBLE_EQ(e.value("suspension_travel"), 0.0994);
  EXPECT_DOUBLE_EQ(e.value("suspension_stroke_half"), 0.100);
  EXPECT_DOUBLE_EQ(e.value("suspension_least_frequency"), 1.25);
  EXPECT_DOUBLE_EQ(e.value("suspension_least_damping_ratio"), 0.3);
  EXPECT_DOUBLE_EQ(e.value("suspension_least_travel"), 0.0978);
  // The design point is no stiffer than the least, damps less and uses more
  // travel; both stay inside the 200 mm stroke's 100 mm half.
  EXPECT_LE(e.value("suspension_frequency"), e.value("suspension_least_frequency"));
  EXPECT_LT(e.value("suspension_damping_ratio"), e.value("suspension_least_damping_ratio"));
  EXPECT_GT(e.value("suspension_travel"), e.value("suspension_least_travel"));
  EXPECT_LE(e.value("suspension_travel"), e.value("suspension_stroke_half"));
  EXPECT_LE(e.value("suspension_least_travel"), e.value("suspension_stroke_half"));
  // The bill: 22.37 kg a corner x 4 + power pack 12.9 + oil 4.5 + valve block
  // 1.67 + controller 0.5 (run 352), + 4 x 0.1 kg rebound valving (run 370).
  EXPECT_NEAR(e.value("suspension_added_mass"), 4 * 22.37 + 12.9 + 4.5 + 1.67 + 0.5 + 0.4, 0.05);
  EXPECT_DOUBLE_EQ(e.value("suspension_lock_time"), 0.046);
  // One working tyre on all ground (task 379): the Trelleborg 180/90-16
  // AF302 at 2.2 bar, 215 kN/m (235 the stiff check), drive-rated 765 kg
  // against the downhill wheel's 732 kg static on 15 %; its static
  // deflection laden is 0.203 of its 160.8 mm section height.
  EXPECT_DOUBLE_EQ(e.value("tyre_vertical_stiffness"), 215.0e3);
  EXPECT_DOUBLE_EQ(e.value("tyre_outside_diameter"), 0.728);
  EXPECT_DOUBLE_EQ(e.value("tyre_rolling_radius"), 0.349);
  EXPECT_DOUBLE_EQ(e.value("tyre_inflation_pressure"), 2.2e5);
  EXPECT_DOUBLE_EQ(e.value("tyre_rated_load_driving"), 765.0);
  EXPECT_GT(e.value("tyre_rated_load_driving"), 732.0);
  const double section_height = (e.value("tyre_outside_diameter") - 16 * 0.0254) / 2.0;
  EXPECT_NEAR(e.value("tyre_deflection_ratio"),
              2946.3 * 9.81 / 4.0 / e.value("tyre_vertical_stiffness") / section_height, 0.001);
  EXPECT_LT(e.value("tyre_rolling_radius"), e.value("tyre_outside_diameter") / 2.0);
  const auto locked = [](double tyre) { return 1.0 / (1.0 / tyre + 1.0 / 9.0e6); };
  EXPECT_NEAR(e.value("suspension_locked_stiffness_min"),
              locked(e.value("tyre_vertical_stiffness")), 1000.0);
  EXPECT_NEAR(e.value("suspension_locked_stiffness_max"), locked(235.0e3), 1000.0);
  EXPECT_LT(e.value("suspension_locked_stiffness_min"), e.value("tyre_vertical_stiffness"));
  // The design soils (run 367): 0.5-1.5 MPa, a gentle start below 0.7 MPa,
  // no work below 0.5 MPa.
  EXPECT_DOUBLE_EQ(e.value("soil_cone_index_min"), 0.5e6);
  EXPECT_DOUBLE_EQ(e.value("soil_cone_index_max"), 1.5e6);
  EXPECT_DOUBLE_EQ(e.value("soil_cone_index_gentle_start"), 0.7e6);
  EXPECT_LT(e.value("soil_cone_index_min"), e.value("soil_cone_index_gentle_start"));
  EXPECT_LT(e.value("soil_cone_index_gentle_start"), e.value("soil_cone_index_max"));
  EXPECT_DOUBLE_EQ(e.value("accel_start_soft_ground"), 0.3);
  EXPECT_LT(e.value("accel_start_soft_ground"), e.value("accel_travel"));
  EXPECT_DOUBLE_EQ(e.value("suspension_power_driving"), 80.0);
  EXPECT_DOUBLE_EQ(e.value("suspension_level_power_peak"), 800.0);
  // mass stays run 140's, the mass tip was derived at; added masses are
  // their own fields.
  EXPECT_DOUBLE_EQ(e.value("mass"), 1500.0);
}

// Task 434 (run 429, R1): four lashing eyes, one near each corner, on the
// body's sides inboard of the wheels, folded within the body's width, each
// rated at least the 6,600 lb WLL of the 3/8 in grade 70 chain hooked to it
// (49 CFR 393.108); their mass counted in the rover, which stays under the
// 2,600 kg gate.
TEST(RoverEnvelope, HandsOutTheTieDowns) {
  const RoverEnvelope e = RoverEnvelope::Load(EnvelopePath());
  EXPECT_DOUBLE_EQ(e.value("tie_down_count"), 4.0);
  EXPECT_GE(e.value("tie_down_count"), 3.0);  // 49 CFR 393.110(b): a 17.1 ft article
  const double chain_wll_n = 6600.0 * 0.45359237 * 9.80665;
  EXPECT_GE(e.value("tie_down_working_load_limit"), chain_wll_n);
  // On the body's side face, folded inside its width.
  EXPECT_DOUBLE_EQ(e.value("tie_down_x"), e.value("width") / 2.0);
  EXPECT_DOUBLE_EQ(e.value("tie_down_protrusion"), 0.0);
  // Along: inside the masts and clear of the tyre's inner edge by the
  // eye's pocket (0.135 m long) and more.
  const double tyre_inner = e.value("wheelbase") / 2.0 - e.value("tyre_outside_diameter") / 2.0;
  EXPECT_LT(e.value("tie_down_y") + 0.135 / 2.0, tyre_inner);
  EXPECT_LT(e.value("tie_down_y"), e.value("mast_y_max"));
  // Up: on the body's side, above its underside and below its top (0.70 m).
  EXPECT_GT(e.value("tie_down_z"), e.value("ground_clearance"));
  EXPECT_LT(e.value("tie_down_z"), 0.70);
  // Four RUD LRBS 8,000 daN rings (0.77 kg) and their 200 x 150 x 10 mm doublers.
  EXPECT_NEAR(e.value("tie_down_added_mass"), 4 * (0.77 + 0.20 * 0.15 * 0.010 * 7850.0), 0.05);
  // Run 328's mast tops 60, carriages 130, wheels 100 and reeving 20.
  EXPECT_DOUBLE_EQ(e.value("frame_added_mass"), 60.0 + 130.0 + 100.0 + 20.0);
  const double counted =
      e.value("mass") + e.value("steering_added_mass_max") + e.value("drive_added_mass_max") +
      e.value("sensors_mass") + e.value("suspension_added_mass") + e.value("battery_added_mass") +
      e.value("frame_added_mass") + e.value("tie_down_added_mass") + e.value("shroud_added_mass");
  EXPECT_NEAR(e.value("mass_counted"), counted, 0.05);
  // Task 486: the shrouds of task 441 (J at the joint, F at the far saddle).
  EXPECT_DOUBLE_EQ(e.value("shroud_added_mass"),
                   e.value("shroud_joint_mass") + e.value("shroud_far_mass"));
  EXPECT_DOUBLE_EQ(e.value("shroud_joint_mass"), 38.8);
  EXPECT_DOUBLE_EQ(e.value("shroud_far_mass"), 18.8);
  EXPECT_DOUBLE_EQ(e.value("shroud_close_time"), 0.45);
  EXPECT_LE(e.value("mass_counted"), 2600.0);  // the gate: one rover without its bay
}

TEST(RoverEnvelope, RefusesAMalformedSensor) {
  const auto doc = [](const std::string& sensor) {
    return R"({"status": "set", "fields": [], "sensors": [)" + sensor + "]}";
  };
  const std::string fields =
      R"("fields": [{"name": "mass", "unit": "kg", "what": "m", "value": null}])";
  const std::string good =
      R"({"name": "imu", "part": "p", "count": 1, "where": "w", "phases": "P1", "basis": "b", )" +
      fields + "}";
  EXPECT_NO_THROW(RoverEnvelope::Parse(doc(good)));
  EXPECT_THROW(RoverEnvelope::Parse(doc(good)).sensor_value("imu", "mass"), NotSet);
  EXPECT_THROW(RoverEnvelope::Parse(doc(good + ", " + good)), std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(doc(
          R"({"name": "imu", "part": "p", "count": 0, "where": "w", "phases": "P1", "basis": "b", )" +
          fields + "}")),
      std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(doc(
                   R"({"name": "imu", "part": "p", "count": 1, "phases": "P1", "basis": "b", )" +
                   fields + "}")),
               std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(
                   doc(R"({"name": "imu", "part": "p", "count": 1, "where": "w", "basis": "b", )" +
                       fields + "}")),
               std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(doc(
                   R"({"name": "imu", "count": 1, "where": "w", "phases": "P1", "basis": "b", )" +
                   fields + "}")),
               std::runtime_error);
  EXPECT_THROW(
      RoverEnvelope::Parse(doc(
          R"({"name": "imu", "part": "p", "count": 1, "where": "w", "phases": "P1", "basis": "b"})")),
      std::runtime_error);
  EXPECT_THROW(RoverEnvelope::Parse(R"({"status": "set", "fields": [], "sensors": {}})"),
               std::runtime_error);
  const std::string draft =
      R"({"status": "not set", "fields": [], "sensors": [{"name": "imu", "part": "p", "count": 1, "where": "w", "phases": "P1", "basis": "b", "fields": [{"name": "mass", "unit": "kg", "what": "m", "value": 0.04}]}]})";
  EXPECT_THROW(RoverEnvelope::Parse(draft).sensor_value("imu", "mass"), NotSet);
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
