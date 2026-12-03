#include "interfaces/rover_envelope.h"

#include <fstream>
#include <set>
#include <sstream>

#include <nlohmann/json.hpp>

namespace cell::interfaces {

namespace {

std::string Text(const nlohmann::json& object, const char* key, const std::string& where) {
  if (!object.contains(key) || !object[key].is_string() || object[key].get<std::string>().empty()) {
    throw std::runtime_error("rover envelope: " + where + " has no " + key);
  }
  return object[key].get<std::string>();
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
  std::set<std::string> seen;
  for (const nlohmann::json& f : doc["fields"]) {
    if (!f.is_object()) throw std::runtime_error("rover envelope: a field is not an object");
    EnvelopeField field;
    field.name = Text(f, "name", "a field");
    field.unit = Text(f, "unit", "field " + field.name);
    field.what = Text(f, "what", "field " + field.name);
    if (!seen.insert(field.name).second) {
      throw std::runtime_error("rover envelope: field " + field.name + " is there twice");
    }
    if (!f.contains("value")) {
      throw std::runtime_error("rover envelope: field " + field.name + " has no value (null or a number)");
    }
    if (f["value"].is_number()) {
      field.value = f["value"].get<double>();
    } else if (!f["value"].is_null()) {
      throw std::runtime_error("rover envelope: the value of " + field.name +
                               " is neither null nor a number");
    }
    envelope.fields_.push_back(field);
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
    throw NotSet("rover envelope: " + name + " is not handed out while the envelope's status is \"" +
                 status_ + "\" (interfaces/README.md says how it is set)");
  }
  if (!f.value.has_value()) {
    throw NotSet("rover envelope: " + name + " is not set (null)");
  }
  return *f.value;
}

const std::string& RoverEnvelope::unit(const std::string& name) const { return field(name).unit; }

}  // namespace cell::interfaces
