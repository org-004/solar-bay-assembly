// The readers of a layout's parts and of its fields' types (layout/layout_read.h,
// layout/layout.h). layout/layout.cc reads the top level and calls these.

#include "layout/layout_read.h"
#include "layout/pallet_dock.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <initializer_list>
#include <set>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "arm/arm_catalog.h"
#include "layout/layout.h"

namespace cell::layout {

using Json = nlohmann::json;


std::string TypeName(const Json& j) { return j.type_name(); }

// Checks that `j` is an object with exactly the fields `keys`, in any order.
void Fields(const Json& j, const std::string& path,
            std::initializer_list<const char*> keys,
            std::initializer_list<const char*> optional) {
  if (!j.is_object()) {
    throw LayoutError(path.empty() ? "(top)" : path,
                      "expected an object, found " + TypeName(j));
  }
  std::set<std::string> known;
  for (const char* k : keys) known.insert(k);
  for (const char* k : optional) known.insert(k);
  for (const auto& [key, value] : j.items()) {
    if (known.count(key) == 0) {
      throw LayoutError(path.empty() ? key : path + "." + key,
                        "unknown field");
    }
  }
  for (const char* k : keys) {
    if (!j.contains(k)) {
      throw LayoutError(path.empty() ? std::string(k) : path + "." + k,
                        "missing field");
    }
  }
}

std::string Sub(const std::string& path, const char* key) {
  return path.empty() ? std::string(key) : path + "." + key;
}

std::string At(const std::string& path, size_t i) {
  return path + "[" + std::to_string(i) + "]";
}

double Number(const Json& j, const std::string& path) {
  if (!j.is_number()) {
    throw LayoutError(path, "expected a number, found " + TypeName(j));
  }
  return j.get<double>();
}

int BayModulesOf(const Json& top) {
  if (!top.is_object() || !top.contains("bay_modules")) return bay::kModuleCount;
  const int n = Integer(top.at("bay_modules"), "bay_modules");
  if (!bay::ModuleCountAllowed(n)) {
    throw LayoutError("bay_modules", "is " + std::to_string(n) +
                                         ", not a module count from " +
                                         std::to_string(bay::kMinModuleCount) + " to " +
                                         std::to_string(bay::kMaxModuleCount));
  }
  return n;
}

int Integer(const Json& j, const std::string& path) {
  if (!j.is_number_integer()) {
    throw LayoutError(path, "expected a whole number, found " + TypeName(j));
  }
  return j.get<int>();
}

bool Bool(const Json& j, const std::string& path) {
  if (!j.is_boolean()) {
    throw LayoutError(path, "expected true or false, found " + TypeName(j));
  }
  return j.get<bool>();
}

std::string String(const Json& j, const std::string& path) {
  if (!j.is_string()) {
    throw LayoutError(path, "expected a string, found " + TypeName(j));
  }
  return j.get<std::string>();
}

const Json& Array(const Json& j, const std::string& path) {
  if (!j.is_array()) {
    throw LayoutError(path, "expected an array, found " + TypeName(j));
  }
  return j;
}

// The member of an object, by key; Fields() has made sure it is there.
#define FIELD(j, path, key) (j).at(key), Sub(path, key)

namespace {

template <size_t N>
std::array<double, N> Numbers(const Json& j, const std::string& path) {
  Array(j, path);
  if (j.size() != N) {
    throw LayoutError(path, "expected " + std::to_string(N) +
                                " numbers, found " + std::to_string(j.size()));
  }
  std::array<double, N> out{};
  for (size_t i = 0; i < N; ++i) out[i] = Number(j[i], At(path, i));
  return out;
}

std::vector<std::string> Strings(const Json& j, const std::string& path) {
  Array(j, path);
  std::vector<std::string> out;
  for (size_t i = 0; i < j.size(); ++i) out.push_back(String(j[i], At(path, i)));
  return out;
}

Box ReadBox(const Json& j, const std::string& path) {
  Fields(j, path, {"name", "size", "pos"});
  Box box;
  box.name = String(FIELD(j, path, "name"));
  box.size = Numbers<3>(FIELD(j, path, "size"));
  box.pos = Numbers<3>(FIELD(j, path, "pos"));
  for (size_t i = 0; i < 3; ++i) {
    if (box.size[i] < 0.0) {
      throw LayoutError(At(Sub(path, "size"), i), "a size is not negative");
    }
  }
  return box;
}

std::vector<Box> ReadBoxes(const Json& j, const std::string& path) {
  Array(j, path);
  std::vector<Box> boxes;
  for (size_t i = 0; i < j.size(); ++i) boxes.push_back(ReadBox(j[i], At(path, i)));
  Unique(boxes, path, "box");
  return boxes;
}

bool IsWorkKind(const std::string& kind) {
  const auto& kinds = WorkKinds();
  return std::find(kinds.begin(), kinds.end(), kind) != kinds.end();
}

// A box given without a name, as a port's zone is.
Box ReadZone(const Json& j, const std::string& path) {
  Fields(j, path, {"size", "pos"});
  Box box;
  box.size = Numbers<3>(FIELD(j, path, "size"));
  box.pos = Numbers<3>(FIELD(j, path, "pos"));
  for (size_t i = 0; i < 3; ++i) {
    if (box.size[i] < 0.0) {
      throw LayoutError(At(Sub(path, "size"), i), "a size is not negative");
    }
  }
  return box;
}

// A direction of unit length, within 1e-6.
Vec3 UnitDirection(const Json& j, const std::string& path) {
  const Vec3 d = Numbers<3>(j, path);
  const double norm = std::sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
  if (std::abs(norm - 1.0) > 1e-6) {
    throw LayoutError(path, "is not of unit length (its length is " +
                                std::to_string(norm) + ")");
  }
  return d;
}

std::string Frame(const Json& j, const std::string& path) {
  const std::string f = String(j, path);
  if (f != "tool" && f != "world" && f != "pallet") {
    throw LayoutError(path, "is \"tool\", \"world\" or \"pallet\", not \"" + f + "\"");
  }
  return f;
}

double Positive(const Json& j, const std::string& path) {
  const double v = Number(j, path);
  if (!(v > 0.0)) throw LayoutError(path, "is not above zero");
  return v;
}

Tool ReadTool(const Json& j, const std::string& path) {
  Fields(j, path,
         {"name", "does", "mass_kg", "length", "boxes", "waits_at",
          "wait_size", "basis", "source"},
         {"pair", "cups"});
  Tool t;
  if (j.contains("cups")) {  // Task 484: the gripper's own cups.
    const Json& cj = j.at("cups");
    const std::string cp = Sub(path, "cups");
    Fields(cj, cp, {"part", "along", "across", "pitch_along_m", "pitch_across_m", "force_n", "mass_kg",
                    "basis", "source"});
    t.cup_part = String(cj.at("part"), Sub(cp, "part"));
    const double along = Positive(cj.at("along"), Sub(cp, "along"));
    const double across = Positive(cj.at("across"), Sub(cp, "across"));
    if (along != std::floor(along) || across != std::floor(across)) {
      throw LayoutError(cp, "along and across are whole numbers of cups");
    }
    t.cups_along = static_cast<int>(along);
    t.cups_across = static_cast<int>(across);
    t.cup_pitch_along_m = Positive(cj.at("pitch_along_m"), Sub(cp, "pitch_along_m"));
    t.cup_pitch_across_m = Positive(cj.at("pitch_across_m"), Sub(cp, "pitch_across_m"));
    t.cup_force_n = Positive(cj.at("force_n"), Sub(cp, "force_n"));
    t.cup_mass_kg = Positive(cj.at("mass_kg"), Sub(cp, "mass_kg"));
    t.cup_basis = String(cj.at("basis"), Sub(cp, "basis"));
    t.cup_source = String(cj.at("source"), Sub(cp, "source"));
  }
  if (j.contains("pair")) {  // Run 331 (layout/layout_pair.h).
    const Json& pj = j.at("pair");
    const std::string pp = Sub(path, "pair");
    Fields(pj, pp, {"pitch_m", "open_m", "note"});
    t.pair_pitch_m = Number(pj.at("pitch_m"), Sub(pp, "pitch_m"));
    t.pair_open_m = Number(pj.at("open_m"), Sub(pp, "open_m"));
    t.pair_note = String(pj.at("note"), Sub(pp, "note"));
    if (t.pair_pitch_m <= 0.0 || t.pair_open_m < 0.0) {
      throw LayoutError(pp, "pitch_m above 0 and open_m at least 0");
    }
  }
  t.name = String(FIELD(j, path, "name"));
  t.does = String(FIELD(j, path, "does"));
  t.mass_kg = Number(FIELD(j, path, "mass_kg"));
  t.length = Number(FIELD(j, path, "length"));
  t.boxes = ReadBoxes(FIELD(j, path, "boxes"));
  t.waits_at = Numbers<3>(FIELD(j, path, "waits_at"));
  t.wait_size = Numbers<3>(FIELD(j, path, "wait_size"));
  t.basis = String(FIELD(j, path, "basis"));
  t.source = String(FIELD(j, path, "source"));
  return t;
}

Track ReadTrack(const Json& j, const std::string& path) {
  Fields(j, path,
         {"direction", "lo", "hi", "speed", "accel", "mass_kg", "beam",
          "carriage", "basis", "source"},
         {"shares_beam_with", "carriage_kg", "force_n", "overtravel_m"});
  Track t;
  t.direction = Numbers<3>(FIELD(j, path, "direction"));
  const double norm2 = t.direction[0] * t.direction[0] +
                       t.direction[1] * t.direction[1] +
                       t.direction[2] * t.direction[2];
  if (norm2 < 1e-12) {
    throw LayoutError(Sub(path, "direction"), "the direction is zero");
  }
  t.lo = Number(FIELD(j, path, "lo"));
  t.hi = Number(FIELD(j, path, "hi"));
  if (t.hi < t.lo) throw LayoutError(Sub(path, "hi"), "hi is below lo");
  t.speed = Number(FIELD(j, path, "speed"));
  t.accel = Number(FIELD(j, path, "accel"));
  t.mass_kg = Number(FIELD(j, path, "mass_kg"));
  t.beam = ReadBox(FIELD(j, path, "beam"));
  t.carriage = ReadBox(FIELD(j, path, "carriage"));
  t.basis = String(FIELD(j, path, "basis"));
  t.source = String(FIELD(j, path, "source"));
  if (j.contains("shares_beam_with")) {
    t.shares_beam_with = String(FIELD(j, path, "shares_beam_with"));
  }
  if (j.contains("carriage_kg")) {  // layout/layout_parts.h, task 255.
    t.carriage_kg = Number(FIELD(j, path, "carriage_kg"));
    if (!(t.carriage_kg > 0.0 && t.carriage_kg < t.mass_kg)) {
      throw LayoutError(Sub(path, "carriage_kg"), "must be above 0 and below mass_kg");
    }
  }
  if (j.contains("force_n")) {  // layout/layout_parts.h, task 255.
    t.force_n = Number(FIELD(j, path, "force_n"));
    if (!(t.force_n > 0.0)) throw LayoutError(Sub(path, "force_n"), "must be above 0");
  }
  if (j.contains("overtravel_m")) {  // layout/layout_parts.h, task 264.
    t.overtravel_m = Number(FIELD(j, path, "overtravel_m"));
    if (!(t.overtravel_m >= 0.0 && t.overtravel_m <= 0.1)) {
      throw LayoutError(Sub(path, "overtravel_m"), "must be in [0, 0.1]");
    }
  }
  return t;
}

}  // namespace

Margins ReadMargins(const Json& j, const std::string& path) {
  Fields(j, path, {"clearance_m", "joint_margin_deg", "reason", "basis"},
         {"work_clearance_m"});
  Margins m;
  m.clearance_m = Number(FIELD(j, path, "clearance_m"));
  if (!(m.clearance_m >= 0.010)) {
    throw LayoutError(Sub(path, "clearance_m"),
                      "is below the floor of 0.010 m");
  }
  if (j.contains("work_clearance_m")) {
    m.work_clearance_m = Number(FIELD(j, path, "work_clearance_m"));
    if (!(m.work_clearance_m >= 0.010) ||
        !(m.work_clearance_m <= m.clearance_m)) {
      throw LayoutError(Sub(path, "work_clearance_m"),
                        "is outside 0.010 m .. clearance_m");
    }
  }
  m.joint_margin_deg = Number(FIELD(j, path, "joint_margin_deg"));
  if (!(m.joint_margin_deg >= 5.0)) {
    throw LayoutError(Sub(path, "joint_margin_deg"),
                      "is below the floor of 5.0 degrees");
  }
  m.reason = String(FIELD(j, path, "reason"));
  m.basis = String(FIELD(j, path, "basis"));
  return m;
}

Port ReadPort(const Json& j, const std::string& path) {
  Fields(j, path,
         {"name", "crosses", "unit", "frame_pos", "frame_yaw_deg", "zone",
          "hands_over", "shares_zone_with", "presents", "per_bay", "basis"});
  Port p;
  p.name = String(FIELD(j, path, "name"));
  p.crosses = String(FIELD(j, path, "crosses"));
  if (p.crosses != "tubes" && p.crosses != "bays" && p.crosses != "modules" &&
      p.crosses != "rails" && p.crosses != "pin_magazines") {
    throw LayoutError(Sub(path, "crosses"),
                      "is \"tubes\", \"bays\", \"modules\", \"rails\" or "
                      "\"pin_magazines\", not \"" + p.crosses + "\"");
  }
  p.unit = String(FIELD(j, path, "unit"));
  p.frame_pos = Numbers<3>(FIELD(j, path, "frame_pos"));
  p.frame_yaw_deg = Number(FIELD(j, path, "frame_yaw_deg"));
  p.zone = ReadZone(FIELD(j, path, "zone"));
  p.hands_over = Strings(FIELD(j, path, "hands_over"));
  p.shares_zone_with = String(FIELD(j, path, "shares_zone_with"));
  p.presents = String(FIELD(j, path, "presents"));
  p.per_bay = Number(FIELD(j, path, "per_bay"));
  p.basis = String(FIELD(j, path, "basis"));
  return p;
}

Approach ReadApproach(const Json& j, const std::string& path) {
  Fields(j, path,
         {"kind", "approach_frame", "approach_dir", "approach_m",
          "retreat_frame", "retreat_dir", "retreat_m", "note", "basis"});
  Approach a;
  a.kind = String(FIELD(j, path, "kind"));
  if (!IsWorkKind(a.kind)) {
    throw LayoutError(Sub(path, "kind"),
                      "\"" + a.kind + "\" is not a kind of work of layout/layout.h");
  }
  a.approach_frame = Frame(FIELD(j, path, "approach_frame"));
  a.approach_dir = UnitDirection(FIELD(j, path, "approach_dir"));
  a.approach_m = Positive(FIELD(j, path, "approach_m"));
  a.retreat_frame = Frame(FIELD(j, path, "retreat_frame"));
  a.retreat_dir = UnitDirection(FIELD(j, path, "retreat_dir"));
  a.retreat_m = Positive(FIELD(j, path, "retreat_m"));
  a.note = String(FIELD(j, path, "note"));
  a.basis = String(FIELD(j, path, "basis"));
  return a;
}

// Reads a "points" string: "all", or numbers and ranges such as
// "0-11,14,20-23", both ends included, each number in 0 .. count - 1.
// Spaces around the numbers are allowed.
std::vector<int> ParsePoints(const std::string& text, int count,
                             const std::string& path) {
  std::vector<int> out;
  auto trim = [](const std::string& s) {
    const size_t a = s.find_first_not_of(" \t");
    if (a == std::string::npos) return std::string();
    const size_t b = s.find_last_not_of(" \t");
    return s.substr(a, b - a + 1);
  };
  if (trim(text) == "all") {
    for (int i = 0; i < count; ++i) out.push_back(i);
    return out;
  }
  auto number = [&](const std::string& s) {
    const std::string t = trim(s);
    if (t.empty() || t.size() > 6 ||
        t.find_first_not_of("0123456789") != std::string::npos) {
      throw LayoutError(path, "\"" + text +
                                  "\" is not \"all\" or numbers and ranges "
                                  "such as \"0-11,14\"");
    }
    const int n = std::stoi(t);
    if (n >= count) {
      throw LayoutError(path, "the point " + std::to_string(n) +
                                  " is outside 0.." + std::to_string(count - 1));
    }
    return n;
  };
  size_t start = 0;
  while (true) {
    const size_t comma = text.find(',', start);
    const std::string part = text.substr(
        start, comma == std::string::npos ? std::string::npos : comma - start);
    const size_t dash = part.find('-');
    if (dash == std::string::npos) {
      out.push_back(number(part));
    } else {
      const int lo = number(part.substr(0, dash));
      const int hi = number(part.substr(dash + 1));
      if (hi < lo) {
        throw LayoutError(path, "the range \"" + trim(part) + "\" runs backward");
      }
      for (int i = lo; i <= hi; ++i) out.push_back(i);
    }
    if (comma == std::string::npos) break;
    start = comma + 1;
  }
  std::sort(out.begin(), out.end());
  if (std::adjacent_find(out.begin(), out.end()) != out.end()) {
    throw LayoutError(path, "\"" + text + "\" gives a point twice");
  }
  return out;
}

TubePlace ReadTube(const Json& j, const std::string& path) {
  Fields(j, path, {"axis_x", "axis_z", "plain_end_y"});
  TubePlace t;
  t.axis_x = Number(FIELD(j, path, "axis_x"));
  t.axis_z = Number(FIELD(j, path, "axis_z"));
  t.plain_end_y = Number(FIELD(j, path, "plain_end_y"));
  return t;
}

Holder ReadHolder(const Json& j, const std::string& path) {
  Fields(j, path,
         {"does", "grips", "angle_pin_hold", "resists_nm", "holds_within_deg",
          "clamp_s", "release_s", "mass_kg", "boxes", "travels_inside",
          "basis", "source"},
         {"rack"});
  Holder h;
  h.does = String(FIELD(j, path, "does"));
  const std::string grips_path = Sub(path, "grips");
  const Json& grips = j.at("grips");
  Array(grips, grips_path);
  for (size_t i = 0; i < grips.size(); ++i) {
    const std::string p = At(grips_path, i);
    Fields(grips[i], p, {"hold", "length"});
    Grip g;
    g.hold = Integer(FIELD(grips[i], p, "hold"));
    g.length = Number(FIELD(grips[i], p, "length"));
    h.grips.push_back(g);
  }
  h.angle_pin_hold = Integer(FIELD(j, path, "angle_pin_hold"));
  h.resists_nm = Number(FIELD(j, path, "resists_nm"));
  h.holds_within_deg = Number(FIELD(j, path, "holds_within_deg"));
  h.clamp_s = Number(FIELD(j, path, "clamp_s"));
  h.release_s = Number(FIELD(j, path, "release_s"));
  h.mass_kg = Number(FIELD(j, path, "mass_kg"));
  h.boxes = ReadBoxes(FIELD(j, path, "boxes"));
  h.travels_inside = Bool(FIELD(j, path, "travels_inside"));
  h.basis = String(FIELD(j, path, "basis"));
  h.source = String(FIELD(j, path, "source"));
  if (j.contains("rack")) h.rack = String(FIELD(j, path, "rack"));
  return h;
}

ArmUse ReadArm(const Json& j, const std::string& path) {
  Fields(j, path,
         {"name", "model", "does", "base_pos", "base_rpy_deg", "tools",
          "first_tool", "stops", "wait_joints_deg", "wait_track",
          "stow_joints_deg", "stow_track", "stow_tool", "tool_change_s"},
         {"track", "rack", "one_posture_per_module", "wrist_turn_deg", "speed_scale",
          "move_torque_limit", "move_time_optimal", "move_servo_inertia", "leg_time_optimal",
          "off_axis_torque_limit"});
  ArmUse a;
  a.name = String(FIELD(j, path, "name"));
  a.model = String(FIELD(j, path, "model"));
  if (FindArmModel(a.model) == nullptr) {
    throw LayoutError(Sub(path, "model"),
                      "no arm \"" + a.model + "\" in arm/arm_catalog.h");
  }
  a.does = String(FIELD(j, path, "does"));
  a.base_pos = Numbers<3>(FIELD(j, path, "base_pos"));
  a.base_rpy_deg = Numbers<3>(FIELD(j, path, "base_rpy_deg"));
  if (j.contains("track") && !j.at("track").is_null()) {
    a.track = ReadTrack(FIELD(j, path, "track"));
  }
  const std::string tools_path = Sub(path, "tools");
  const Json& tools = j.at("tools");
  Array(tools, tools_path);
  for (size_t i = 0; i < tools.size(); ++i) {
    a.tools.push_back(ReadTool(tools[i], At(tools_path, i)));
  }
  Unique(a.tools, tools_path, "tool");
  a.first_tool = String(FIELD(j, path, "first_tool"));
  if (!a.first_tool.empty() && FindTool(a, a.first_tool) == nullptr) {
    throw LayoutError(Sub(path, "first_tool"),
                      "the arm has no tool \"" + a.first_tool + "\"");
  }
  const std::string stops_path = Sub(path, "stops");
  const Json& stops = j.at("stops");
  if (!stops.is_object()) {
    throw LayoutError(stops_path, "expected an object, found " + TypeName(stops));
  }
  for (const auto& [kind, values] : stops.items()) {
    const std::string p = Sub(stops_path, kind.c_str());
    if (!IsWorkKind(kind)) throw LayoutError(p, "not a kind of work");
    Array(values, p);
    std::vector<double> v;
    for (size_t i = 0; i < values.size(); ++i) v.push_back(Number(values[i], At(p, i)));
    if (v.empty()) throw LayoutError(p, "no stop given");
    a.stops[kind] = v;
  }
  a.wait_joints_deg = Numbers<6>(FIELD(j, path, "wait_joints_deg"));
  a.wait_track = Number(FIELD(j, path, "wait_track"));
  a.stow_joints_deg = Numbers<6>(FIELD(j, path, "stow_joints_deg"));
  a.stow_track = Number(FIELD(j, path, "stow_track"));
  a.stow_tool = String(FIELD(j, path, "stow_tool"));
  if (!a.stow_tool.empty() && FindTool(a, a.stow_tool) == nullptr) {
    throw LayoutError(Sub(path, "stow_tool"),
                      "the arm has no tool \"" + a.stow_tool + "\"");
  }
  a.tool_change_s = Number(FIELD(j, path, "tool_change_s"));
  if (j.contains("rack")) a.rack = String(FIELD(j, path, "rack"));
  if (j.contains("one_posture_per_module")) {
    a.one_posture_per_module = Bool(FIELD(j, path, "one_posture_per_module"));
  }
  if (j.contains("wrist_turn_deg")) {
    a.wrist_turn_deg = Number(FIELD(j, path, "wrist_turn_deg"));
    if (!(a.wrist_turn_deg > 0.0) || !a.one_posture_per_module) {
      throw LayoutError(Sub(path, "wrist_turn_deg"),
                        "must be above 0, on an arm with one_posture_per_module");
    }
  }
  if (j.contains("speed_scale")) {
    a.speed_scale = Number(FIELD(j, path, "speed_scale"));
    if (!(a.speed_scale > 0.0 && a.speed_scale <= 1.0)) {
      throw LayoutError(Sub(path, "speed_scale"), "must be in (0, 1]");
    }
  }
  if (j.contains("move_torque_limit")) {  // layout/layout_parts.h, run 187.
    a.move_torque_limit = Number(FIELD(j, path, "move_torque_limit"));
    if (!(a.move_torque_limit >= 0.5 && a.move_torque_limit <= 1.0)) {
      throw LayoutError(Sub(path, "move_torque_limit"), "must be in [0.5, 1]");
    }
    if (j.contains("speed_scale")) {
      throw LayoutError(Sub(path, "move_torque_limit"), "is not with speed_scale");
    }
  }
  if (j.contains("move_time_optimal")) {  // layout/layout_parts.h, task 240.
    a.move_time_optimal = Number(FIELD(j, path, "move_time_optimal"));
    if (!(a.move_time_optimal >= 0.5 && a.move_time_optimal <= 1.0)) {
      throw LayoutError(Sub(path, "move_time_optimal"), "must be in [0.5, 1]");
    }
    if (!(a.move_torque_limit > 0.0)) {
      throw LayoutError(Sub(path, "move_time_optimal"), "needs move_torque_limit");
    }
  }
  if (j.contains("move_servo_inertia")) {  // layout/layout_parts.h, task 264.
    a.move_servo_inertia = Bool(FIELD(j, path, "move_servo_inertia"));
    if (a.move_servo_inertia && !(a.move_torque_limit > 0.0)) {
      throw LayoutError(Sub(path, "move_servo_inertia"), "needs move_torque_limit");
    }
  }
  if (j.contains("leg_time_optimal")) {  // layout/layout_parts.h, task 268.
    a.leg_time_optimal = Number(FIELD(j, path, "leg_time_optimal"));
    if (!(a.leg_time_optimal >= 0.5 && a.leg_time_optimal <= 1.0)) {
      throw LayoutError(Sub(path, "leg_time_optimal"), "must be in [0.5, 1]");
    }
    if (!(a.move_torque_limit > 0.0)) {
      throw LayoutError(Sub(path, "leg_time_optimal"), "needs move_torque_limit");
    }
  }
  if (j.contains("off_axis_torque_limit")) {  // layout/layout_parts.h, task 385.
    a.off_axis_torque_limit = Number(FIELD(j, path, "off_axis_torque_limit"));
    if (!(a.off_axis_torque_limit >= 0.5 && a.off_axis_torque_limit <= 1.0)) {
      throw LayoutError(Sub(path, "off_axis_torque_limit"), "must be in [0.5, 1]");
    }
    if (!(a.move_torque_limit > 0.0)) {
      throw LayoutError(Sub(path, "off_axis_torque_limit"), "needs move_torque_limit");
    }
  }
  return a;
}

Pallet ReadPallet(const Json& j, const std::string& path) {
  Fields(j, path,
         {"pos", "yaw_deg", "modules", "stands", "how", "base_height", "pitch",
          "outside", "basis", "source"},
         {"points", "frame", "dock"});
  Pallet p;
  if (j.contains("dock")) p.dock = ReadPalletDock(j.at("dock"), Sub(path, "dock"));  // Task 490.
  if (j.contains("frame")) {  // Run 331 (layout/layout_pair.h).
    p.frame = Integer(j.at("frame"), Sub(path, "frame"));
    if (p.frame != 1 && p.frame != 2) throw LayoutError(Sub(path, "frame"), "is 1 or 2");
  }
  if (j.contains("points")) {  // Checked against the other pallets by LoadLayout.
    p.points = ParsePoints(String(j.at("points"), Sub(path, "points")), 1 << 20,
                           Sub(path, "points"));
    std::sort(p.points.begin(), p.points.end());
  }
  p.pos = Numbers<3>(FIELD(j, path, "pos"));
  p.yaw_deg = Number(FIELD(j, path, "yaw_deg"));
  p.modules = Integer(FIELD(j, path, "modules"));
  if (p.modules < 0) throw LayoutError(Sub(path, "modules"), "is negative");
  p.stands = String(FIELD(j, path, "stands"));
  if (p.stands != "on_long_edge" && p.stands != "flat") {
    throw LayoutError(Sub(path, "stands"),
                      "is \"on_long_edge\" or \"flat\", not \"" + p.stands + "\"");
  }
  p.how = String(FIELD(j, path, "how"));
  p.base_height = Number(FIELD(j, path, "base_height"));
  p.pitch = Number(FIELD(j, path, "pitch"));
  p.outside = Bool(FIELD(j, path, "outside"));
  p.basis = String(FIELD(j, path, "basis"));
  p.source = String(FIELD(j, path, "source"));
  return p;
}

// A pallet's dock (task 490, layout/pallet_dock.h).
PalletDock ReadPalletDock(const nlohmann::json& j, const std::string& path) {
  Fields(j, path, {"lean_deg", "plate_m", "mass_kg", "rack", "stowed", "how", "basis", "source"}, {});
  PalletDock d;
  d.lean_deg = Number(j.at("lean_deg"), Sub(path, "lean_deg"));
  if (!(d.lean_deg > 0.0 && d.lean_deg <= 30.0)) throw LayoutError(Sub(path, "lean_deg"), "is in (0, 30]");
  d.plate_m = Number(j.at("plate_m"), Sub(path, "plate_m"));
  if (d.plate_m < 0.0 || d.plate_m > 2.0) throw LayoutError(Sub(path, "plate_m"), "is in [0, 2]");
  d.mass_kg = Number(j.at("mass_kg"), Sub(path, "mass_kg"));
  if (d.mass_kg < 0.0) throw LayoutError(Sub(path, "mass_kg"), "is negative");
  d.rack = String(j.at("rack"), Sub(path, "rack"));
  if (d.rack != "a" && d.rack != "b") throw LayoutError(Sub(path, "rack"), "is \"a\" or \"b\"");
  d.stowed = ReadBoxes(j.at("stowed"), Sub(path, "stowed"));
  d.how = String(j.at("how"), Sub(path, "how"));
  d.basis = String(j.at("basis"), Sub(path, "basis"));
  d.source = String(j.at("source"), Sub(path, "source"));
  return d;
}

Stock ReadStock(const Json& j, const std::string& path) {
  Fields(j, path,
         {"name", "part", "how", "pick_pos", "pick_axis", "holds", "mass_kg",
          "boxes", "outside", "basis", "source"},
         {"rack", "pick_offsets", "pick_x"});
  Stock s;
  s.name = String(FIELD(j, path, "name"));
  s.part = String(FIELD(j, path, "part"));
  s.how = String(FIELD(j, path, "how"));
  s.pick_pos = Numbers<3>(FIELD(j, path, "pick_pos"));
  s.pick_axis = Numbers<3>(FIELD(j, path, "pick_axis"));
  s.holds = Integer(FIELD(j, path, "holds"));
  s.mass_kg = Number(FIELD(j, path, "mass_kg"));
  s.boxes = ReadBoxes(FIELD(j, path, "boxes"));
  s.outside = Bool(FIELD(j, path, "outside"));
  s.basis = String(FIELD(j, path, "basis"));
  s.source = String(FIELD(j, path, "source"));
  if (j.contains("rack")) s.rack = String(FIELD(j, path, "rack"));
  if (j.contains("pick_offsets")) {
    const std::string op = Sub(path, "pick_offsets");
    const Json& offs = Array(j.at("pick_offsets"), op);
    for (size_t i = 0; i < offs.size(); ++i) s.pick_offsets.push_back(Numbers<3>(offs[i], At(op, i)));
  }
  if (j.contains("pick_x")) {
    const Vec3 x = Numbers<3>(FIELD(j, path, "pick_x"));
    const double xx = x[0] * x[0] + x[1] * x[1] + x[2] * x[2];
    const double aa = s.pick_axis[0] * s.pick_axis[0] + s.pick_axis[1] * s.pick_axis[1] +
                      s.pick_axis[2] * s.pick_axis[2];
    const double xa = x[0] * s.pick_axis[0] + x[1] * s.pick_axis[1] + x[2] * s.pick_axis[2];
    if (!(xx > 0.0) || !(aa > 0.0) || xa * xa > 1e-12 * xx * aa) {
      throw LayoutError(Sub(path, "pick_x"), "must be a direction square to pick_axis");
    }
    s.pick_x = x;
  }
  return s;
}

Way ReadWay(const Json& j, const std::string& path) {
  Fields(j, path, {"what", "path", "time_s", "basis"});
  Way w;
  w.what = String(FIELD(j, path, "what"));
  const std::string pp = Sub(path, "path");
  const Json& points = j.at("path");
  Array(points, pp);
  for (size_t i = 0; i < points.size(); ++i) {
    w.path.push_back(Numbers<3>(points[i], At(pp, i)));
  }
  w.time_s = Number(FIELD(j, path, "time_s"));
  w.basis = String(FIELD(j, path, "basis"));
  return w;
}

Work ReadWork(const Json& j, const std::string& path) {
  Fields(j, path,
         {"kind", "arm", "tool", "points", "process_s", "note", "basis"});
  Work w;
  w.kind = String(FIELD(j, path, "kind"));
  if (!IsWorkKind(w.kind)) {
    throw LayoutError(Sub(path, "kind"),
                      "\"" + w.kind + "\" is not a kind of work of layout/layout.h");
  }
  w.arm = String(FIELD(j, path, "arm"));
  w.tool = String(FIELD(j, path, "tool"));
  w.points = String(FIELD(j, path, "points"));
  w.process_s = Number(FIELD(j, path, "process_s"));
  w.note = String(FIELD(j, path, "note"));
  w.basis = String(FIELD(j, path, "basis"));
  const auto& words = ProcessBasisWords();
  if (std::find(words.begin(), words.end(), w.basis) == words.end()) {
    throw LayoutError(Sub(path, "basis"),
                      "(the " + w.kind + " of " + w.arm + ") is \"" + w.basis +
                          "\", not one of \"ours\" (assumed), \"measured\" or \"vendor_fed\" "
                          "(backed): layout/layout.h, ProcessBasisWords");
  }
  return w;
}

Item ReadItem(const Json& j, const std::string& path) {
  Fields(j, path,
         {"name", "does", "travels_inside", "mass_kg", "boxes", "basis",
          "source"},
         {"rack"});
  Item it;
  it.name = String(FIELD(j, path, "name"));
  it.does = String(FIELD(j, path, "does"));
  it.travels_inside = Bool(FIELD(j, path, "travels_inside"));
  it.mass_kg = Number(FIELD(j, path, "mass_kg"));
  it.boxes = ReadBoxes(FIELD(j, path, "boxes"));
  it.basis = String(FIELD(j, path, "basis"));
  it.source = String(FIELD(j, path, "source"));
  if (j.contains("rack")) it.rack = String(FIELD(j, path, "rack"));
  return it;
}

Canopy ReadCanopy(const Json& j, const std::string& path) {
  Fields(j, path, {"design", "basis", "ceiling_m", "parts"});
  Canopy c;
  c.design = String(FIELD(j, path, "design"));
  c.basis = String(FIELD(j, path, "basis"));
  c.ceiling_m = Number(FIELD(j, path, "ceiling_m"));
  if (!(c.ceiling_m > 0.0)) throw LayoutError(Sub(path, "ceiling_m"), "is above 0");
  const Json& parts = Array(j.at("parts"), Sub(path, "parts"));
  if (parts.empty()) throw LayoutError(Sub(path, "parts"), "a canopy has at least one part");
  for (size_t i = 0; i < parts.size(); ++i) {
    const Json& pj = parts[i];
    const std::string pp = At(Sub(path, "parts"), i);
    Fields(pj, pp, {"name", "rack", "mass_kg", "deployed", "stowed", "basis", "source"});
    CanopyPart p;
    p.name = String(FIELD(pj, pp, "name"));
    if (p.name == "ceiling") throw LayoutError(Sub(pp, "name"), "\"ceiling\" is the canopy's own");
    p.rack = String(FIELD(pj, pp, "rack"));
    if (p.rack != "a" && p.rack != "b") throw LayoutError(Sub(pp, "rack"), "is \"a\" or \"b\"");
    p.mass_kg = Number(FIELD(pj, pp, "mass_kg"));
    if (!(p.mass_kg >= 0.0)) throw LayoutError(Sub(pp, "mass_kg"), "is not negative");
    p.deployed = ReadBoxes(FIELD(pj, pp, "deployed"));
    p.stowed = ReadBoxes(FIELD(pj, pp, "stowed"));
    p.basis = String(FIELD(pj, pp, "basis"));
    p.source = String(FIELD(pj, pp, "source"));
    c.parts.push_back(p);
  }
  Unique(c.parts, Sub(path, "parts"), "canopy part");
  return c;
}

// The text of a hands_over entry names something of the layout: a pallet
// place by index, a stock, an item, or one of the two ways.
void CheckHandsOver(const Layout& l, const std::string& h,
                    const std::string& path) {
  const size_t colon = h.find(':');
  const std::string what = colon == std::string::npos ? h : h.substr(0, colon);
  const std::string name = colon == std::string::npos ? "" : h.substr(colon + 1);
  if (colon != std::string::npos && what == "pallet") {
    const bool digits = !name.empty() && name.size() < 6 &&
                        name.find_first_not_of("0123456789") == std::string::npos;
    if (!digits || std::stoi(name) >= static_cast<int>(l.pallets.size())) {
      throw LayoutError(path, "\"" + h + "\" names no pallet place: there are " +
                                  std::to_string(l.pallets.size()));
    }
    return;
  }
  if (colon != std::string::npos && what == "stock") {
    if (FindStock(l, name) == nullptr) {
      throw LayoutError(path, "\"" + h + "\" names no stock of the layout");
    }
    return;
  }
  if (colon != std::string::npos && what == "item") {
    for (const Item& it : l.items) {
      if (it.name == name) return;
    }
    throw LayoutError(path, "\"" + h + "\" names no item of the layout");
  }
  if (colon != std::string::npos && what == "way") {
    if (name == "tube_in" || name == "bay_out") return;
    throw LayoutError(path, "\"" + h + "\" names no way: tube_in or bay_out");
  }
  throw LayoutError(path, "\"" + h +
                              "\" is not \"pallet:<index>\", \"stock:<name>\", "
                              "\"item:<name>\" or \"way:tube_in|bay_out\"");
}

#undef FIELD

}  // namespace cell::layout
