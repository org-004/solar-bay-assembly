// The rover's envelope, as interfaces/rover_envelope.json writes it.
//
// The envelope is what the two programs (the rover cell and tube
// placement in the field) agree the rover is and can do:
// its size, mass, payload, speeds, the heights and turns it gives a tube, its
// grip and its alignment error. A task sets the figures under the owner's
// constraint C15 (interfaces/README.md); run 105 set them for the straddle
// portal, and run 145 replaced that form with the rover beneath the modules
// (run 140's machine), leaving three null with the reason in each field's
// "basis". The portal's record stays readable as
// interfaces/rover_envelope_105_portal.json, status "superseded", for the
// work landed on it (the portal cells, layout/layout_rover.h).
//
// This reader hands out a figure only when it is set: the document's status
// is "set" (or "superseded": a replaced record keeps the figures it was set
// with) and the field's value is a number. Otherwise value() throws
// NotSet, so that no program computes with a guessed or missing figure. A
// document that is malformed (no status, a field without a name or unit, a
// name twice, a value that is neither null nor a number) is refused by Parse.
// Run 194 added the bays the rover carries, each asked for by its module count
// (bay(), bay_value(), cradle_y_near()/cradle_y_far()); a bay that is
// malformed (no module count, a count twice, grips that are not two holds
// plain end's first, a malformed field) is refused by Parse too.
// Task 327 added the sensors the placement controller reads, each asked for
// by name (sensors(), sensor(), sensor_value()); a sensor without a part,
// count, place, phases or basis, or one there twice, is refused by Parse.
// Units are SI and written beside each field; the reader does not convert.
#ifndef INTERFACES_ROVER_ENVELOPE_H_
#define INTERFACES_ROVER_ENVELOPE_H_

#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

namespace cell::interfaces {

// Thrown by RoverEnvelope::value() for a figure that is not set.
class NotSet : public std::runtime_error {
 public:
  using std::runtime_error::runtime_error;
};

// One figure of the envelope.
struct EnvelopeField {
  std::string name;
  std::string unit;
  std::string what;
  std::optional<double> value;  // Empty while it is not set.
};

// One bay the rover carries (run 194): a design case of the mix of bays of 8
// and of 9 modules (the owner, 2026-12-04), asked for by module count. Its
// figures (length, mass, cog_from_plain_end, masts_midpoint_y, pile_top_min,
// pile_top_max) are fields like the document's, handed out by bay_value().
struct EnvelopeBay {
  int modules = 0;
  int near_hold = 0, far_hold = 0;  // the holds the cradles grip, plain end's first
  bool design_case = false;
  std::string basis;     // who made it a design case, and when
  std::string findings;  // what the programs found on it
  std::vector<EnvelopeField> fields;
};

// One sensor the rover carries for the placement controller (task 327): the
// class of part, how many, where it sits, which placement phases read it and
// its basis. Its figures (mass and power of one unit) are fields like the
// document's, handed out by sensor_value().
struct EnvelopeSensor {
  std::string name;
  std::string part;    // the class of part, a published unit named
  int count = 0;       // units on the rover
  std::string where;   // where it sits on the rover
  std::string phases;  // which placement phases read it
  std::string basis;
  std::vector<EnvelopeField> fields;
};

class RoverEnvelope {
 public:
  // Reads the text of rover_envelope.json. Throws std::runtime_error when it
  // is malformed.
  static RoverEnvelope Parse(const std::string& text);

  // Reads the file at `path`. Throws std::runtime_error when it cannot be
  // read or is malformed.
  static RoverEnvelope Load(const std::string& path);

  // "not set" until a task sets the figures, then "set" (run 105);
  // "superseded" for a record a later envelope replaced (run 145).
  const std::string& status() const { return status_; }

  // Whether the status lets a figure out: "set" or "superseded".
  bool hands_out() const;

  // Every field, in the order of the document.
  const std::vector<EnvelopeField>& fields() const { return fields_; }

  // Whether value(name) would hand out a figure.
  bool is_set(const std::string& name) const;

  // The figure, in the unit the document gives. Throws NotSet when the
  // document's status is "not set" or the field's value is null, and
  // std::out_of_range when there is no field of that name.
  double value(const std::string& name) const;

  // The unit of a field. Throws std::out_of_range for an unknown name.
  const std::string& unit(const std::string& name) const;

  // The bays the rover carries, in the order of the document (none in the
  // portal's record).
  const std::vector<EnvelopeBay>& bays() const { return bays_; }

  // Whether the document has a bay of `modules` modules.
  bool has_bay(int modules) const;

  // The bay of `modules` modules. Throws std::out_of_range when there is none.
  const EnvelopeBay& bay(int modules) const;

  // A figure of the bay of `modules` modules, refused like value(): NotSet
  // when the document does not hand out or the value is null,
  // std::out_of_range for an unknown bay or name.
  double bay_value(int modules, const std::string& name) const;

  // Where the cradles grip the bay of `modules` modules, from the bay's
  // centre, + toward the neck end: the bay's masts_midpoint_y plus
  // mast_y_min (near) or mast_y_max (far). The masts' spacing is the rover's
  // and is in mast_y_min/mast_y_max only (run 194).
  double cradle_y_near(int modules) const;
  double cradle_y_far(int modules) const;

  // The sensors the rover carries, in the order of the document (task 327;
  // none in the portal's record).
  const std::vector<EnvelopeSensor>& sensors() const { return sensors_; }

  // The sensor named `name`. Throws std::out_of_range when there is none.
  const EnvelopeSensor& sensor(const std::string& name) const;

  // A figure of one unit of the sensor `name` ("mass", "power"), refused like
  // value(): NotSet when the document does not hand out or the value is null,
  // std::out_of_range for an unknown sensor or field.
  double sensor_value(const std::string& name, const std::string& field) const;

 private:
  const EnvelopeField& field(const std::string& name) const;

  std::string status_;
  std::vector<EnvelopeField> fields_;
  std::vector<EnvelopeBay> bays_;
  std::vector<EnvelopeSensor> sensors_;
};

}  // namespace cell::interfaces

#endif  // INTERFACES_ROVER_ENVELOPE_H_
