// Reads a layout on base "rover_lane". See src/layout_rover_read.h.

#include "src/layout_rover_read.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <set>
#include <string>
#include <vector>

#include "src/bay_hardware.h"
#include "src/layout_read.h"
#include "src/layout_rover.h"

namespace cell::layout {
namespace {

using Json = nlohmann::json;
using Point = std::array<double, 3>;

// The figures that must be above zero; the others (errors, times) may be 0.
bool Positive(const std::string& name) {
  static const std::set<std::string> some = {
      "width_m",        "length_m",        "height_m",         "mass_kg",
      "payload_kg",     "speed_unladen_m_s", "speed_tube_m_s", "speed_bay_m_s",
      "accel_m_s2",     "lift_speed_m_s",  "tube_axis_min_m",  "tube_axis_max_m",
      "rotation_max_deg", "holds_within_deg", "resists_nm", "deck_below_axis_m"};
  return some.count(name) > 0;
}

LaneState ReadLane(const Json& j, const std::string& path) {
  Fields(j, path, {"end_frames", "width_m", "width_lo_m", "width_hi_m",
                   "misalign_m", "note"});
  LaneState s;
  s.end_frames = String(j.at("end_frames"), Sub(path, "end_frames"));
  s.width_m = Number(j.at("width_m"), Sub(path, "width_m"));
  s.width_lo_m = Number(j.at("width_lo_m"), Sub(path, "width_lo_m"));
  s.width_hi_m = Number(j.at("width_hi_m"), Sub(path, "width_hi_m"));
  s.misalign_m = Number(j.at("misalign_m"), Sub(path, "misalign_m"));
  s.note = String(j.at("note"), Sub(path, "note"));
  if (!(s.width_lo_m > 0.0 && s.width_lo_m <= s.width_m &&
        s.width_m <= s.width_hi_m)) {
    throw LayoutError(Sub(path, "width_m"),
                      "the lane's width is not within its tolerance "
                      "(0 < width_lo_m <= width_m <= width_hi_m)");
  }
  if (s.misalign_m < 0.0) {
    throw LayoutError(Sub(path, "misalign_m"), "is negative");
  }
  return s;
}

std::vector<Point> ReadPath(const Json& j, const std::string& path) {
  Array(j, path);
  if (j.size() < 2) throw LayoutError(path, "a path has at least two points");
  std::vector<Point> out;
  for (size_t i = 0; i < j.size(); ++i) {
    const std::string p = At(path, i);
    Array(j[i], p);
    if (j[i].size() != 3) throw LayoutError(p, "expected 3 numbers");
    out.push_back({Number(j[i][0], At(p, 0)), Number(j[i][1], At(p, 1)),
                   Number(j[i][2], At(p, 2))});
  }
  return out;
}

bool AtPlace(const Point& p) {
  return std::abs(p[0]) < 1e-12 && std::abs(p[1]) < 1e-12 &&
         std::abs(p[2]) < 1e-12;
}

Rover ReadRover(const Json& j, const std::string& path) {
  Fields(j, path,
         {"does", "figures", "grips", "grip_length_m", "angle_pin_hold",
          "tube_in_path", "bay_out_path", "feeder", "drop_off", "basis",
          "source"});
  Rover r;
  r.does = String(j.at("does"), Sub(path, "does"));
  const std::string fp = Sub(path, "figures");
  const Json& figures = j.at("figures");
  if (!figures.is_object()) throw LayoutError(fp, "expected an object");
  const std::vector<std::string>& names = RoverFigureNames();
  for (const auto& [key, value] : figures.items()) {
    if (std::find(names.begin(), names.end(), key) == names.end()) {
      throw LayoutError(fp + "." + key, "unknown field");
    }
  }
  for (const std::string& name : names) {
    const std::string p = fp + "." + name;
    if (!figures.contains(name)) throw LayoutError(p, "missing field");
    const Json& f = figures.at(name);
    Fields(f, p, {"value", "basis", "source"});
    RoverFigure fig;
    fig.value = Number(f.at("value"), Sub(p, "value"));
    fig.basis = String(f.at("basis"), Sub(p, "basis"));
    fig.source = String(f.at("source"), Sub(p, "source"));
    if (fig.basis != "published" && fig.basis != "derived" &&
        fig.basis != "ours" && fig.basis.rfind("provisional", 0) != 0) {
      throw LayoutError(Sub(p, "basis"),
                        "is \"published\", \"derived\", \"ours\" or "
                        "\"provisional: <the proposal>\", not \"" +
                            fig.basis + "\"");
    }
    if (fig.source.empty()) throw LayoutError(Sub(p, "source"), "is empty");
    if (Positive(name) ? !(fig.value > 0.0) : fig.value < 0.0) {
      throw LayoutError(Sub(p, "value"), Positive(name)
                                             ? "must be above zero"
                                             : "must not be below zero");
    }
    r.figures[name] = fig;
  }
  const std::string gp = Sub(path, "grips");
  const Json& grips = j.at("grips");
  Array(grips, gp);
  if (grips.empty()) throw LayoutError(gp, "the rover grips no stretch");
  for (size_t i = 0; i < grips.size(); ++i) {
    const int k = Integer(grips[i], At(gp, i));
    if (k < 0 || k >= bay::kHoldCount) {
      throw LayoutError(At(gp, i), "no stretch bay_hold_" + std::to_string(k));
    }
    if (std::find(r.grips.begin(), r.grips.end(), k) != r.grips.end()) {
      throw LayoutError(At(gp, i), "bay_hold_" + std::to_string(k) + " twice");
    }
    r.grips.push_back(k);
  }
  r.grip_length_m = Number(j.at("grip_length_m"), Sub(path, "grip_length_m"));
  if (!(r.grip_length_m > 0.0)) {
    throw LayoutError(Sub(path, "grip_length_m"), "must be above zero");
  }
  r.angle_pin_hold = Integer(j.at("angle_pin_hold"), Sub(path, "angle_pin_hold"));
  if (std::find(r.grips.begin(), r.grips.end(), r.angle_pin_hold) ==
      r.grips.end()) {
    throw LayoutError(Sub(path, "angle_pin_hold"),
                      "the roll lock is at one of the rover's grips");
  }
  // The body covers its masts.
  const std::vector<bay::Hold> holds = bay::Holds();
  double lo = 1e9, hi = -1e9;
  for (int k : r.grips) {
    lo = std::min(lo, holds[k].pose.translation().y());
    hi = std::max(hi, holds[k].pose.translation().y());
  }
  if (hi - lo + kRoverMast > r.figures.at("length_m").value + 1e-9) {
    throw LayoutError(fp + ".length_m.value",
                      "the rover is shorter than the spread of its masts (" +
                          std::to_string(hi - lo + kRoverMast) + " m)");
  }
  r.tube_in_path = ReadPath(j.at("tube_in_path"), Sub(path, "tube_in_path"));
  if (!AtPlace(r.tube_in_path.back())) {
    throw LayoutError(Sub(path, "tube_in_path"), "does not end at [0, 0, 0]");
  }
  r.bay_out_path = ReadPath(j.at("bay_out_path"), Sub(path, "bay_out_path"));
  if (!AtPlace(r.bay_out_path.front())) {
    throw LayoutError(Sub(path, "bay_out_path"), "does not start at [0, 0, 0]");
  }
  r.feeder = String(j.at("feeder"), Sub(path, "feeder"));
  r.drop_off = String(j.at("drop_off"), Sub(path, "drop_off"));
  r.basis = String(j.at("basis"), Sub(path, "basis"));
  r.source = String(j.at("source"), Sub(path, "source"));
  return r;
}

Json PathJson(const std::vector<Point>& path) {
  Json out = Json::array();
  for (const Point& p : path) out.push_back({p[0], p[1], p[2]});
  return out;
}

std::string Fixed(double v, int digits) {
  char buf[64];
  std::snprintf(buf, sizeof buf, "%.*f", digits, v);
  return buf;
}

}  // namespace

Layout ReadRoverLaneLayout(const Json& top, Layout (*read)(const Json&)) {
  for (const char* k : {"holder", "tube_in", "bay_out", "two_flat_racks"}) {
    if (top.contains(k)) {
      throw LayoutError(k, std::string("unknown field: on base rover_lane ") +
                               (std::string(k) == "two_flat_racks"
                                    ? "the lane is \"rover_lane\""
                                    : "the rover holds and moves the tube "
                                      "(\"rover\")"));
    }
  }
  for (const char* k : {"rover_lane", "rover", "tube"}) {
    if (!top.contains(k)) throw LayoutError(k, "missing field");
  }
  const LaneState lane = ReadLane(top.at("rover_lane"), "rover_lane");
  const Rover rover = ReadRover(top.at("rover"), "rover");
  const TubePlace tube = ReadTube(top.at("tube"), "tube");

  Json t = top;
  t.erase("rover_lane");
  t.erase("rover");
  t["base"] = "two_flat_racks";
  t["two_flat_racks"] = {{"end_frames", lane.end_frames},
                         {"gap_m", lane.width_m},
                         {"gap_lo_m", lane.width_lo_m},
                         {"gap_hi_m", lane.width_hi_m},
                         {"misalign_m", lane.misalign_m},
                         {"note", lane.note}};
  // The stages: offsets read, the rover's grips put in.
  std::vector<double> offsets = {0.0};
  if (t.contains("staging")) {
    Json& s = t["staging"];
    if (!s.is_object()) throw LayoutError("staging", "expected an object");
    if (s.contains("transfer_s")) {
      throw LayoutError("staging.transfer_s",
                        "unknown field: on base rover_lane the rover's moves "
                        "give it");
    }
    if (!s.contains("stages") || !s["stages"].is_array()) {
      throw LayoutError("staging.stages", "expected an array");
    }
    offsets.clear();
    Json grips = Json::array();
    for (int k : rover.grips) grips.push_back({{"hold", k}, {"length", rover.grip_length_m}});
    for (size_t i = 0; i < s["stages"].size(); ++i) {
      Json& st = s["stages"][i];
      const std::string p = At("staging.stages", i);
      if (!st.is_object()) throw LayoutError(p, "expected an object");
      for (const char* k : {"grips", "angle_pin_hold", "angle_pin_by"}) {
        if (st.contains(k)) {
          throw LayoutError(Sub(p, k), "unknown field: on base rover_lane the "
                                       "rover's grips hold the tube");
        }
      }
      if (!st.contains("tube_offset_m")) {
        throw LayoutError(Sub(p, "tube_offset_m"), "missing field");
      }
      offsets.push_back(Number(st.at("tube_offset_m"), Sub(p, "tube_offset_m")));
      st["grips"] = grips;
      st["angle_pin_hold"] = rover.angle_pin_hold;
      st["angle_pin_by"] = "holder";
    }
  }
  const RoverMoves moves = RoverMovesOf(rover, offsets);
  if (t.contains("staging")) t["staging"]["transfer_s"] = moves.transfer_s;
  auto fig = [&](const char* name) { return rover.figures.at(name).value; };

  Json boxes = Json::array();
  for (const Box& b : RoverBoxes(rover, tube)) {
    boxes.push_back({{"name", b.name},
                     {"size", {b.size[0], b.size[1], b.size[2]}},
                     {"pos", {b.pos[0], b.pos[1], b.pos[2]}}});
  }
  Json holder_grips = Json::array();
  for (int k : rover.grips) {
    holder_grips.push_back({{"hold", k}, {"length", rover.grip_length_m}});
  }
  t["holder"] = {{"does", "The rover: " + rover.does},
                 {"grips", holder_grips},
                 {"angle_pin_hold", rover.angle_pin_hold},
                 {"resists_nm", fig("resists_nm")},
                 {"holds_within_deg", fig("holds_within_deg")},
                 {"clamp_s", fig("align_s")},
                 {"release_s", 0.0},
                 {"mass_kg", fig("mass_kg")},
                 {"boxes", boxes},
                 {"travels_inside", true},
                 {"rack", "a"},
                 {"basis", rover.basis},
                 {"source", rover.source}};
  t["tube_in"] = {
      {"what", "The rover drives back empty " + Fixed(moves.back_m, 3) +
                   " m from the drop-off, takes a tube at the feeder (" +
                   rover.feeder + ") and carries it " +
                   Fixed(moves.tube_in_m, 3) + " m along the lane to its place."},
      {"path", PathJson(rover.tube_in_path)},
      {"time_s", moves.tube_in_s},
      {"basis", "derived: back " + Fixed(moves.back_s, 2) +
                    " s + grip_close_s + tube_in_path at speed_tube_m_s and "
                    "lift_speed_m_s (src/layout_rover.h)"}};
  t["bay_out"] = {
      {"what", "The rover carries the bay " + Fixed(moves.bay_out_m, 3) +
                   " m along the lane to the drop-off (" + rover.drop_off +
                   ") and lets it go."},
      {"path", PathJson(rover.bay_out_path)},
      {"time_s", moves.bay_out_s},
      {"basis", "derived: bay_out_path at speed_bay_m_s and lift_speed_m_s + "
                "grip_release_s (src/layout_rover.h)"}};

  Layout l = read(t);
  l.base = kRoverLaneBase;
  l.rover = rover;
  l.lane = lane;
  // The rover is a vehicle of its own: it neither travels on a platform nor
  // stands on one.
  l.holder.travels_inside = false;
  l.holder.rack.clear();
  return l;
}

}  // namespace cell::layout
