// Reads a layout from its JSON file. See layout/layout.h.
//
// The reader is strict: every object must have exactly the fields of its
// struct, each of the right type. A fault throws a LayoutError carrying the
// path of the field in the file ("arms[1].track.beam.size[2]"); LoadLayout
// catches it and writes "<file>: <field>: <what is wrong>" into *error.
//
// "base" is read first and is "rover_lane": layout/layout_rover_read.cc reads
// the rover and the lane and hands the rest here as a layout on two
// platforms (base "two_flat_racks", a form no file has; ReadOnPlatforms).
// Beyond the form, the reader checks what one field says of another: each
// work entry's arm has its tool, every point of every kind is given to
// exactly one work entry, a port hands over only things the layout has, and
// every kind that has points has one approach.

#include "layout/layout.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <utility>

#include <nlohmann/json.hpp>

#include "arm/arm_catalog.h"
#include "layout/layout_racks.h"
#include "layout/layout_read.h"
#include "layout/layout_rover.h"
#include "layout/layout_rover_read.h"
#include "layout/pin_chain.h"

namespace cell::layout {
namespace {

using Json = nlohmann::json;

// The member of an object, by key; Fields() has made sure it is there.
#define FIELD(j, path, key) (j).at(key), Sub(path, key)

// The layout as layout/layout_rover_read.cc hands it over: base
// "two_flat_racks", the lane as the gap, the rover as the holder and the ways.
Layout ReadOnPlatforms(const Json& j) {
  const std::string path;
  Layout l;
  l.base = String(FIELD(j, path, "base"));
  {
    Fields(j, path,
           {"name", "title", "summary", "small_arms_stand", "base",
            "two_flat_racks", "margins", "ports", "approaches", "tube", "holder",
            "arms", "pallets", "stocks", "strap_bolts_from", "tube_in", "bay_out", "work", "rail_order", "items"},
           {"order", "staging", "retreat_legs", "approach_legs", "path_tries",
            "swage_after_pins", "borrowed_last", "sample_s", "stowed_apart",
            "modules_while_bolting", "bay_modules", "first_rail_early", "ways_when_clear"});
  }
  l.bay_modules = BayModulesOf(j);
  l.name = String(FIELD(j, path, "name"));
  l.title = String(FIELD(j, path, "title"));
  l.summary = String(FIELD(j, path, "summary"));
  l.small_arms_stand = String(FIELD(j, path, "small_arms_stand"));
  if (l.small_arms_stand != "below") {
    throw LayoutError("small_arms_stand",
                      "is \"below\", not \"" + l.small_arms_stand + "\"");
  }
  l.margins = ReadMargins(FIELD(j, path, "margins"));
  l.tube = ReadTube(FIELD(j, path, "tube"));
  l.holder = ReadHolder(FIELD(j, path, "holder"));
  const Json& arms = j.at("arms");
  Array(arms, "arms");
  for (size_t i = 0; i < arms.size(); ++i) {
    l.arms.push_back(ReadArm(arms[i], At("arms", i)));
  }
  Unique(l.arms, "arms", "arm");
  for (size_t i = 0; i < l.arms.size(); ++i) {
    const ArmUse& a = l.arms[i];
    if (!a.track || a.track->shares_beam_with.empty()) continue;
    const std::string where = Sub(Sub(At("arms", i), "track"), "shares_beam_with");
    const ArmUse* host = FindArm(l, a.track->shares_beam_with);
    if (host == nullptr || host == &a || !host->track) {
      throw LayoutError(where, "names no other arm with a track");
    }
    if (!host->track->shares_beam_with.empty()) {
      throw LayoutError(where, "names an arm that rides another's beam");
    }
    if (host->track->direction != a.track->direction) {
      throw LayoutError(where, "names a track of another direction");
    }
  }
  const Json& pallets = j.at("pallets");
  Array(pallets, "pallets");
  if (pallets.empty()) throw LayoutError("pallets", "no pallet place given");
  for (size_t i = 0; i < pallets.size(); ++i) {
    l.pallets.push_back(ReadPallet(pallets[i], At("pallets", i)));
  }
  for (size_t i = 0; i < l.pallets.size(); ++i) {
    if (!l.pallets[i].outside) {
      throw LayoutError(At("pallets", i) + ".outside",
                        "on the flat rack a pallet stands at a port, outside "
                        "the base");
    }
  }
  const Json& stocks = j.at("stocks");
  Array(stocks, "stocks");
  for (size_t i = 0; i < stocks.size(); ++i) {
    l.stocks.push_back(ReadStock(stocks[i], At("stocks", i)));
  }
  Unique(l.stocks, "stocks", "stock");
  l.strap_bolts_from = String(FIELD(j, path, "strap_bolts_from"));
  l.tube_in = ReadWay(FIELD(j, path, "tube_in"));
  l.bay_out = ReadWay(FIELD(j, path, "bay_out"));
  const Json& work = j.at("work");
  Array(work, "work");
  // For each kind, which entry has each point (-1: none yet).
  std::map<std::string, std::vector<int>> owner;
  for (const std::string& kind : WorkKinds()) {
    owner[kind].assign(PointCount(l, kind), -1);
  }
  for (size_t i = 0; i < work.size(); ++i) {
    const std::string p = At("work", i);
    Work w = ReadWork(work[i], p);
    const ArmUse* arm = FindArm(l, w.arm);
    if (arm == nullptr) {
      throw LayoutError(p + ".arm", "no arm \"" + w.arm + "\" in the layout");
    }
    if (FindTool(*arm, w.tool) == nullptr) {
      throw LayoutError(p + ".tool", "the arm \"" + w.arm + "\" has no tool \"" +
                                         w.tool + "\"");
    }
    std::vector<int>& own = owner[w.kind];
    for (int n : ParsePoints(w.points, static_cast<int>(own.size()),
                             p + ".points")) {
      if (own[n] >= 0) {
        throw LayoutError(p + ".points",
                          "point " + w.kind + " " + std::to_string(n) +
                              " is given to two arms (" + l.work[own[n]].arm +
                              " and " + w.arm + ")");
      }
      own[n] = static_cast<int>(i);
    }
    l.work.push_back(w);
  }
  for (const std::string& kind : WorkKinds()) {
    const std::vector<int>& own = owner[kind];
    for (size_t n = 0; n < own.size(); ++n) {
      if (own[n] < 0) {
        throw LayoutError("work", "point " + kind + " " + std::to_string(n) +
                                      " is given to no arm");
      }
    }
  }
  l.rail_order = String(FIELD(j, path, "rail_order"));
  if (l.rail_order != "all_rails_then_all_bolts" &&
      l.rail_order != "each_rail_then_its_bolt") {
    throw LayoutError("rail_order",
                      "is \"all_rails_then_all_bolts\" or "
                      "\"each_rail_then_its_bolt\", not \"" +
                          l.rail_order + "\"");
  }
  const Json& items = j.at("items");
  Array(items, "items");
  for (size_t i = 0; i < items.size(); ++i) {
    l.items.push_back(ReadItem(items[i], At("items", i)));
  }
  Unique(l.items, "items", "item");

  const auto Bound = [](double max, const char* unit) {
    std::ostringstream o;
    o << "is not in (0, " << max << "] " << unit;
    return o.str();
  };
  for (const std::string rp : {"retreat_legs", "approach_legs"}) {  // layout/layout.h
    if (!j.contains(rp)) continue;
    const Json& r = j.at(rp);
    Fields(r, rp, {"speed", "accel", "basis"});
    RetreatLegs legs;
    legs.speed = Number(FIELD(r, rp, "speed"));
    legs.accel = Number(FIELD(r, rp, "accel"));
    legs.basis = String(FIELD(r, rp, "basis"));
    const bool retreat = rp == "retreat_legs";
    const double max_speed = retreat ? kMaxRetreatSpeed : kMaxApproachSpeed;
    const double max_accel = retreat ? kMaxRetreatAccel : kMaxApproachAccel;
    if (!(legs.speed > 0.0 && legs.speed <= max_speed)) {
      throw LayoutError(Sub(rp, "speed"), Bound(max_speed, "m/s"));
    }
    if (!(legs.accel > 0.0 && legs.accel <= max_accel)) {
      throw LayoutError(Sub(rp, "accel"), Bound(max_accel, "m/s^2"));
    }
    (rp == "retreat_legs" ? l.retreat_legs : l.approach_legs) = legs;
  }
  if (j.contains("path_tries")) {  // layout/layout.h
    const int v = Integer(j.at("path_tries"), "path_tries");
    if (v < 2 || v > kMaxPathTries) {
      throw LayoutError("path_tries", "is not an integer from 2 to " + std::to_string(kMaxPathTries));
    }
    l.path_tries = v;
  }
  if (j.contains("sample_s")) {  // layout/layout.h
    const double sample = Number(j.at("sample_s"), "sample_s");
    if (!(sample > 0.0 && sample <= kMaxSampleS)) throw LayoutError("sample_s", "is not in (0, 0.05] s");
    l.sample_s = sample;
  }
  if (j.contains("stowed_apart")) {  // layout/layout.h
    l.stowed_apart = Bool(j.at("stowed_apart"), "stowed_apart");
  }
  if (j.contains("swage_after_pins")) {  // layout/layout.h
    l.swage_after_pins = Bool(j.at("swage_after_pins"), "swage_after_pins");
  }
  if (j.contains("borrowed_last")) {  // layout/layout.h
    l.borrowed_last = Bool(j.at("borrowed_last"), "borrowed_last");
  }
  if (j.contains("first_rail_early")) {  // layout/layout.h
    l.first_rail_early = Bool(j.at("first_rail_early"), "first_rail_early");
  }
  if (j.contains("ways_when_clear")) {  // layout/layout.h
    l.ways_when_clear = Bool(j.at("ways_when_clear"), "ways_when_clear");
  }
  if (j.contains("modules_while_bolting")) {  // layout/layout.h
    l.modules_while_bolting = Bool(j.at("modules_while_bolting"), "modules_while_bolting");
  }
  if (j.contains("order")) {
    const Json& o = j.at("order");
    const std::string op = "order";
    Fields(o, op, {"modules", "modules_start", "pin_tools", "note", "basis"}, {"module_set_after", "pin_chain"});
    const Json& mods = o.at("modules");
    Array(mods, Sub(op, "modules"));
    const int n = PointCount(l, "module_set");
    std::vector<bool> seen(n, false);
    for (size_t i = 0; i < mods.size(); ++i) {
      const int m = Integer(mods[i], At(Sub(op, "modules"), i));
      if (m < 0 || m >= n || seen[m]) {
        throw LayoutError(At(Sub(op, "modules"), i),
                          "is not one of the modules 0.." +
                              std::to_string(n - 1) + " not named before");
      }
      seen[m] = true;
      l.order.modules.push_back(m);
    }
    if (static_cast<int>(l.order.modules.size()) != n) {
      throw LayoutError(Sub(op, "modules"),
                        "names " + std::to_string(l.order.modules.size()) +
                            " modules, not all " + std::to_string(n));
    }
    l.order.modules_start = String(FIELD(o, op, "modules_start"));
    if (l.order.modules_start != "after_all_bolts" &&
        l.order.modules_start != "after_their_rails" && l.order.modules_start != "take_ahead") {
      throw LayoutError(Sub(op, "modules_start"),
                        "is \"after_all_bolts\", \"after_their_rails\" or \"take_ahead\", not \"" +
                            l.order.modules_start + "\"");
    }
    if (o.contains("module_set_after")) {  // Task 262: absent = "rail_bolts".
      l.order.module_set_after = String(o.at("module_set_after"), Sub(op, "module_set_after"));
      if (l.order.module_set_after != "rail_bolts" && l.order.module_set_after != "rail_sets") {
        throw LayoutError(Sub(op, "module_set_after"), "is \"rail_bolts\" or \"rail_sets\", not \"" +
                                                           l.order.module_set_after + "\"");
      }
    }
    l.order.pin_tools = String(FIELD(o, op, "pin_tools"));
    if (l.order.pin_tools != "just_in_time" && l.order.pin_tools != "early") {
      throw LayoutError(Sub(op, "pin_tools"),
                        "is \"just_in_time\" or \"early\", not \"" +
                            l.order.pin_tools + "\"");
    }
    if (o.contains("pin_chain")) {  // Task 277: absent = "serial" (layout/pin_chain.h).
      l.order.pin_chain = String(o.at("pin_chain"), Sub(op, "pin_chain"));
      if (l.order.pin_chain != kPinChainSerial && l.order.pin_chain != kPinChainV1) {
        throw LayoutError(Sub(op, "pin_chain"), "is \"serial\" or \"h0_h2_then_h3_h1\", not \"" +
                                                    l.order.pin_chain + "\"");
      }
      if (l.order.pin_chain == kPinChainV1 && !l.swage_after_pins) {
        throw LayoutError(Sub(op, "pin_chain"), "is \"h0_h2_then_h3_h1\" without swage_after_pins");
      }
    }
    l.order.note = String(FIELD(o, op, "note"));
    l.order.basis = String(FIELD(o, op, "basis"));
  }

  const Json& ports = j.at("ports");
  Array(ports, "ports");
  for (size_t i = 0; i < ports.size(); ++i) {
    const std::string p = At("ports", i);
    Port port = ReadPort(ports[i], p);
    for (size_t k = 0; k < port.hands_over.size(); ++k) {
      CheckHandsOver(l, port.hands_over[k], At(p + ".hands_over", k));
    }
    l.ports.push_back(port);
  }
  Unique(l.ports, "ports", "port");
  for (size_t i = 0; i < l.ports.size(); ++i) {
    const std::string& other = l.ports[i].shares_zone_with;
    if (other.empty()) continue;
    if (other == l.ports[i].name || FindPort(l, other) == nullptr) {
      throw LayoutError(At("ports", i) + ".shares_zone_with",
                        "\"" + other + "\" is not the name of another port");
    }
  }
  const Json& approaches = j.at("approaches");
  Array(approaches, "approaches");
  for (size_t i = 0; i < approaches.size(); ++i) {
    const std::string p = At("approaches", i);
    Approach a = ReadApproach(approaches[i], p);
    if (FindApproach(l, a.kind) != nullptr) {
      throw LayoutError(p + ".kind", "the kind \"" + a.kind +
                                         "\" has an approach already");
    }
    l.approaches.push_back(a);
  }
  for (const std::string& kind : WorkKinds()) {
    if (PointCount(l, kind) > 0 && FindApproach(l, kind) == nullptr) {
      throw LayoutError("approaches", "the kind \"" + kind +
                                          "\" has points and no approach");
    }
  }
  ReadRacksAndStages(j, &l);
  return l;
}

Layout ReadLayout(const Json& j) {
  if (!j.is_object()) {
    throw LayoutError("(top)", "expected an object, found " + TypeName(j));
  }
  if (!j.contains("base")) throw LayoutError("base", "missing field");
  const std::string base = String(j.at("base"), "base");
  if (base != kRoverLaneBase) {
    throw LayoutError("base", "is \"rover_lane\", not \"" + base + "\"");
  }
  return ReadRoverLaneLayout(j, &ReadOnPlatforms);
}

#undef FIELD

}  // namespace

std::optional<Layout> LoadLayout(const std::string& path, std::string* error) {
  auto fail = [&](const std::string& message) -> std::optional<Layout> {
    if (error != nullptr) *error = path + ": " + message;
    return std::nullopt;
  };
  std::ifstream in(path);
  if (!in) return fail("cannot open the file");
  std::stringstream text;
  text << in.rdbuf();
  Json j;
  try {
    j = Json::parse(text.str());
  } catch (const Json::parse_error& e) {
    return fail(std::string("not JSON: ") + e.what());
  }
  Layout layout;
  try {
    layout = ReadLayout(j);
  } catch (const std::runtime_error& e) {  // LayoutError, and layout/layout_racks.cc's.
    return fail(e.what());
  } catch (const Json::exception& e) {
    return fail(e.what());
  }
  const std::string stem = std::filesystem::path(path).stem().string();
  if (layout.name != stem) {
    return fail("name: \"" + layout.name + "\" is not the file's name \"" +
                stem + "\"");
  }
  return layout;
}

std::vector<std::string> ListLayouts(const std::string& directory) {
  std::vector<std::string> names;
  std::error_code ec;
  for (const auto& entry : std::filesystem::directory_iterator(directory, ec)) {
    if (entry.is_regular_file() && entry.path().extension() == ".json") {
      names.push_back(entry.path().stem().string());
    }
  }
  std::sort(names.begin(), names.end());
  return names;
}

std::vector<int> PointsOf(const Layout& layout, const Work& work) {
  try {
    return ParsePoints(work.points, PointCount(layout, work.kind), "points");
  } catch (const LayoutError&) {
    return {};
  }
}

std::vector<int> ParsePointList(const std::string& text, int count,
                                const std::string& path) {
  return ParsePoints(text, count, path);
}

}  // namespace cell::layout
