#include "interfaces/rover_envelope.h"

#include <fstream>
#include <set>
#include <sstream>
#include <utility>

#include <nlohmann/json.hpp>

namespace cell::interfaces {

namespace {

std::string Text(const nlohmann::json& object, const char* key, const std::string& where) {
  if (!object.contains(key) || !object[key].is_string() || object[key].get<std::string>().empty()) {
    throw std::runtime_error("rover envelope: " + where + " has no " + key);
  }
  return object[key].get<std::string>();
}

std::vector<EnvelopeField> Fields(const nlohmann::json& list, const std::string& where) {
  if (!list.is_array()) throw std::runtime_error("rover envelope: no list of fields in " + where);
  std::vector<EnvelopeField> fields;
  std::set<std::string> seen;
  for (const nlohmann::json& f : list) {
    if (!f.is_object())
      throw std::runtime_error("rover envelope: a field of " + where + " is not an object");
    EnvelopeField field;
    field.name = Text(f, "name", "a field of " + where);
    field.unit = Text(f, "unit", "field " + field.name);
    field.what = Text(f, "what", "field " + field.name);
    if (!seen.insert(field.name).second) {
      throw std::runtime_error("rover envelope: field " + field.name + " is there twice");
    }
    if (!f.contains("value")) {
      throw std::runtime_error("rover envelope: field " + field.name +
                               " has no value (null or a number)");
    }
    if (f["value"].is_number()) {
      field.value = f["value"].get<double>();
    } else if (!f["value"].is_null()) {
      throw std::runtime_error("rover envelope: the value of " + field.name +
                               " is neither null nor a number");
    }
    fields.push_back(field);
  }
  return fields;
}

EnvelopeBay Bay(const nlohmann::json& b) {
  if (!b.is_object()) throw std::runtime_error("rover envelope: a bay is not an object");
  if (!b.contains("modules") || !b["modules"].is_number_integer() || b["modules"].get<int>() < 1) {
    throw std::runtime_error("rover envelope: a bay has no module count");
  }
  EnvelopeBay bay;
  bay.modules = b["modules"].get<int>();
  const std::string where = "the bay of " + std::to_string(bay.modules) + " modules";
  if (!b.contains("grips") || !b["grips"].is_array() || b["grips"].size() != 2 ||
      !b["grips"][0].is_number_integer() || !b["grips"][1].is_number_integer()) {
    throw std::runtime_error("rover envelope: " + where + " has no two grips");
  }
  bay.near_hold = b["grips"][0].get<int>();
  bay.far_hold = b["grips"][1].get<int>();
  if (bay.near_hold < 1 || bay.far_hold <= bay.near_hold || bay.far_hold > bay.modules) {
    throw std::runtime_error("rover envelope: " + where + " grips holds that are not 1.." +
                             std::to_string(bay.modules) + ", plain end's first");
  }
  if (!b.contains("design_case") || !b["design_case"].is_boolean()) {
    throw std::runtime_error("rover envelope: " + where +
                             " does not say whether it is a design case");
  }
  bay.design_case = b["design_case"].get<bool>();
  bay.basis = Text(b, "basis", where);
  bay.findings = Text(b, "findings", where);
  if (!b.contains("fields"))
    throw std::runtime_error("rover envelope: " + where + " has no fields");
  bay.fields = Fields(b["fields"], where);
  return bay;
}

EnvelopeSensor Sensor(const nlohmann::json& s) {
  if (!s.is_object()) throw std::runtime_error("rover envelope: a sensor is not an object");
  EnvelopeSensor sensor;
  sensor.name = Text(s, "name", "a sensor");
  const std::string where = "sensor " + sensor.name;
  sensor.part = Text(s, "part", where);
  if (!s.contains("count") || !s["count"].is_number_integer() || s["count"].get<int>() < 1) {
    throw std::runtime_error("rover envelope: " + where + " has no count");
  }
  sensor.count = s["count"].get<int>();
  sensor.where = Text(s, "where", where);
  sensor.phases = Text(s, "phases", where);
  sensor.basis = Text(s, "basis", where);
  if (!s.contains("fields"))
    throw std::runtime_error("rover envelope: " + where + " has no fields");
  sensor.fields = Fields(s["fields"], where);
  return sensor;
}

// A figure of `fields`, refused like RoverEnvelope::value(); `what` names it.
double FieldValue(const std::vector<EnvelopeField>& fields, const std::string& name,
                  const std::string& what, bool hands_out, const std::string& status) {
  for (const EnvelopeField& f : fields) {
    if (f.name != name) continue;
    if (!hands_out) {
      throw NotSet("rover envelope: " + what +
                   " is not handed out while the envelope's status is \"" + status + "\"");
    }
    if (!f.value.has_value()) throw NotSet("rover envelope: " + what + " is not set (null)");
    return *f.value;
  }
  throw std::out_of_range("rover envelope: no field " + what);
}

}  // namespace

RoverEnvelope RoverEnvelope::Parse(const std::string& text) {
  nlohmann::json doc;
  try {
    doc = nlohmann::json::parse(text);
  } catch (const nlohmann::json::parse_error& e) {
    throw std::runtime_error(std::string("rover envelope: not JSON: ") + e.what());
  }
  if (!doc.is_object()) throw std::runtime_error("rover envelope: not a JSON object");
  RoverEnvelope envelope;
  envelope.status_ = Text(doc, "status", "the document");
  if (envelope.status_ != "set" && envelope.status_ != "not set" &&
      envelope.status_ != "superseded") {
    throw std::runtime_error("rover envelope: status is \"" + envelope.status_ +
                             "\", not \"set\", \"not set\" or \"superseded\"");
  }
  if (!doc.contains("fields") || !doc["fields"].is_array()) {
    throw std::runtime_error("rover envelope: no list of fields");
  }
  envelope.fields_ = Fields(doc["fields"], "the document");
  if (doc.contains("bays")) {
    if (!doc["bays"].is_array()) throw std::runtime_error("rover envelope: bays is not a list");
    std::set<int> counts;
    for (const nlohmann::json& b : doc["bays"]) {
      EnvelopeBay bay = Bay(b);
      if (!counts.insert(bay.modules).second) {
        throw std::runtime_error("rover envelope: the bay of " + std::to_string(bay.modules) +
                                 " modules is there twice");
      }
      envelope.bays_.push_back(std::move(bay));
    }
  }
  if (doc.contains("sensors")) {
    if (!doc["sensors"].is_array())
      throw std::runtime_error("rover envelope: sensors is not a list");
    std::set<std::string> names;
    for (const nlohmann::json& s : doc["sensors"]) {
      EnvelopeSensor sensor = Sensor(s);
      if (!names.insert(sensor.name).second) {
        throw std::runtime_error("rover envelope: sensor " + sensor.name + " is there twice");
      }
      envelope.sensors_.push_back(std::move(sensor));
    }
  }
  return envelope;
}

RoverEnvelope RoverEnvelope::Load(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("rover envelope: cannot read " + path);
  std::ostringstream text;
  text << in.rdbuf();
  return Parse(text.str());
}

const EnvelopeField& RoverEnvelope::field(const std::string& name) const {
  for (const EnvelopeField& f : fields_) {
    if (f.name == name) return f;
  }
  throw std::out_of_range("rover envelope: no field " + name);
}

bool RoverEnvelope::hands_out() const { return status_ == "set" || status_ == "superseded"; }

bool RoverEnvelope::is_set(const std::string& name) const {
  return hands_out() && field(name).value.has_value();
}

double RoverEnvelope::value(const std::string& name) const {
  const EnvelopeField& f = field(name);
  if (!hands_out()) {
    throw NotSet("rover envelope: " + name +
                 " is not handed out while the envelope's status is \"" + status_ +
                 "\" (interfaces/README.md says how it is set)");
  }
  if (!f.value.has_value()) {
    throw NotSet("rover envelope: " + name + " is not set (null)");
  }
  return *f.value;
}

const std::string& RoverEnvelope::unit(const std::string& name) const { return field(name).unit; }

bool RoverEnvelope::has_bay(int modules) const {
  for (const EnvelopeBay& b : bays_) {
    if (b.modules == modules) return true;
  }
  return false;
}

const EnvelopeBay& RoverEnvelope::bay(int modules) const {
  for (const EnvelopeBay& b : bays_) {
    if (b.modules == modules) return b;
  }
  throw std::out_of_range("rover envelope: no bay of " + std::to_string(modules) + " modules");
}

double RoverEnvelope::bay_value(int modules, const std::string& name) const {
  const EnvelopeBay& b = bay(modules);
  const std::string what = "the bay of " + std::to_string(modules) + " modules' " + name;
  for (const EnvelopeField& f : b.fields) {
    if (f.name != name) continue;
    if (!hands_out()) {
      throw NotSet("rover envelope: " + what +
                   " is not handed out while the envelope's status is \"" + status_ + "\"");
    }
    if (!f.value.has_value()) throw NotSet("rover envelope: " + what + " is not set (null)");
    return *f.value;
  }
  throw std::out_of_range("rover envelope: no field " + what);
}

const EnvelopeSensor& RoverEnvelope::sensor(const std::string& name) const {
  for (const EnvelopeSensor& s : sensors_) {
    if (s.name == name) return s;
  }
  throw std::out_of_range("rover envelope: no sensor " + name);
}

double RoverEnvelope::sensor_value(const std::string& name, const std::string& field) const {
  return FieldValue(sensor(name).fields, field, "sensor " + name + "'s " + field, hands_out(),
                    status_);
}

double RoverEnvelope::cradle_y_near(int modules) const {
  return bay_value(modules, "masts_midpoint_y") + value("mast_y_min");
}

double RoverEnvelope::cradle_y_far(int modules) const {
  return bay_value(modules, "masts_midpoint_y") + value("mast_y_max");
}

}  // namespace cell::interfaces
