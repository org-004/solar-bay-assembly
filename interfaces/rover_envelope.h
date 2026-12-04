// The rover's envelope, as interfaces/rover_envelope.json writes it.
//
// The envelope is what the three programs (the rover cell, the layout
// generator and tube placement in the field) agree the rover is and can do:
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

 private:
  const EnvelopeField& field(const std::string& name) const;

  std::string status_;
  std::vector<EnvelopeField> fields_;
};

}  // namespace cell::interfaces

#endif  // INTERFACES_ROVER_ENVELOPE_H_
