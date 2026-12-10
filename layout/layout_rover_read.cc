// Reads a layout on base "rover_lane". See layout/layout_rover_read.h.

#include "layout/layout_rover_read.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include "interfaces/rover_envelope.h"
#include "bay/bay_hardware.h"
#include "layout/layout_read.h"
#include "layout/layout_rover.h"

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

// A portal's figures of the envelope (layout/layout_rover.h, "The portal"),
// read from the file, never from the layout.
void ReadEnvelopeFigures(const std::string& fp, Rover* r) {
  const std::string file = RoverEnvelopePath();
  try {
    const interfaces::RoverEnvelope env = interfaces::RoverEnvelope::Load(file);
    for (const auto& [figure, field] : PortalEnvelopeFigures()) {
      RoverFigure f;
      f.value = env.value(field);
      if (figure == "rotation_max_deg") f.value *= 180.0 / std::numbers::pi;
      f.basis = "interfaces (status " + env.status() + ")";
      f.source = file + ", " + field;
      if (!(f.value > 0.0)) {
        throw LayoutError(fp + "." + figure,
                          "the envelope's " + field + " is not above zero");
      }
      r->figures[figure] = f;
    }
  } catch (const LayoutError&) {
    throw;
  } catch (const std::exception& e) {
    throw LayoutError(fp, "the portal's figures: " + std::string(e.what()));
  }
  auto v = [&](const char* n) { return r->figures.at(n).value; };
  if (!(v("inner_width_m") < v("width_m") &&
        v("track_m") >= v("inner_width_m") && v("track_m") <= v("width_m") &&
        v("free_height_m") < v("height_m"))) {
    throw LayoutError(fp, "the envelope's portal does not close: inner width "
                          "< track <= width and free height < height");
  }
  if (!(v("side_member_bottom_m") >= 0.0 &&
        v("side_member_top_m") > v("side_member_bottom_m") &&
        v("crossbeam_depth_m") > 0.0 && v("c_arm_depth_m") > 0.0)) {
    throw LayoutError(fp, "the portal's members: 0 <= side_member_bottom_m < "
                          "side_member_top_m, crossbeam_depth_m and "
                          "c_arm_depth_m above zero");
  }
}

// The body form's wheels from its envelope (layout/layout_rover.h,
// BodyWheelFigures; task 436).
void ReadWheelFigures(const std::string& fp, Rover* r) {
  const std::string file = BodyEnvelopePath();
  try {
    const interfaces::RoverEnvelope env = interfaces::RoverEnvelope::Load(file);
    for (const auto& [figure, field] : BodyWheelFigures()) {
      RoverFigure fig;
      fig.value = env.value(field);
      if (!(fig.value > 0.0)) {
        throw LayoutError(fp + "." + figure, "the envelope's " + field + " is not above zero");
      }
      // The envelope's own basis for each field is in the file.
      fig.basis = "derived";
      fig.source = file + ", field " + field;
      r->figures[figure] = fig;
    }
  } catch (const LayoutError&) {
    throw;
  } catch (const std::exception& e) {
    throw LayoutError(fp, "the rover's envelope (" + file + "): " + e.what());
  }
  const double half_wheels = (RoverValue(*r, "wheel_track_m") + RoverValue(*r, "tyre_width_m")) / 2.0;
  if (half_wheels > RoverValue(*r, "width_m") / 2.0 + 1e-9) {
    throw LayoutError(fp + ".width_m", "narrower than the envelope's wheels (track + tyre width)");
  }
}

Rover ReadRover(const Json& j, const std::string& path, int bay_modules) {
  Fields(j, path,
         {"does", "figures", "grips", "grip_length_m", "angle_pin_hold",
          "tube_in_path", "bay_out_path", "feeder", "drop_off", "basis",
          "source"},
         {"form", "rovers"});
  Rover r;
  if (j.contains("form")) {
    r.form = String(j.at("form"), Sub(path, "form"));
    if (r.form != "portal") {
      throw LayoutError(Sub(path, "form"),
                        "is \"portal\" or absent, not \"" + r.form + "\"");
    }
  }
  r.does = String(j.at("does"), Sub(path, "does"));
  const std::string fp = Sub(path, "figures");
  const Json& figures = j.at("figures");
  if (!figures.is_object()) throw LayoutError(fp, "expected an object");
  const std::vector<std::string>& names =
      IsPortal(r) ? PortalOwnFigureNames() : RoverFigureNames();
  for (const auto& [key, value] : figures.items()) {
    const auto& wheels = BodyWheelFigures();
    if (!IsPortal(r) && std::any_of(wheels.begin(), wheels.end(),
                                    [&](const auto& f) { return f.first == key; })) {
      throw LayoutError(fp + "." + key, "read from the rover's envelope (" + BodyEnvelopePath() +
                                            "), not written in the layout");
    }
    if (std::find(names.begin(), names.end(), key) == names.end()) {
      const auto& env = PortalEnvelopeFigures();
      const bool from_env =
          IsPortal(r) && std::any_of(env.begin(), env.end(), [&](const auto& f) {
            return f.first == key;
          });
      throw LayoutError(fp + "." + key,
                        from_env ? "read from the portal's envelope (" +
                                       RoverEnvelopePath() +
                                       "), not written in the layout"
                                 : "unknown field");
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
        fig.basis != "ours" && !IsBackedBasis(fig.basis) &&
        fig.basis.rfind("provisional", 0) != 0) {
      throw LayoutError(Sub(p, "basis"),
                        "is \"published\", \"derived\", \"ours\", \"measured\", \"vendor_fed\" "
                        "or \"provisional: <the proposal>\", not \"" +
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
  if (IsPortal(r)) {
    ReadEnvelopeFigures(fp, &r);
  } else {
    ReadWheelFigures(fp, &r);
  }
  const std::string gp = Sub(path, "grips");
  const Json& grips = j.at("grips");
  Array(grips, gp);
  if (grips.empty()) throw LayoutError(gp, "the rover grips no stretch");
  for (size_t i = 0; i < grips.size(); ++i) {
    const int k = Integer(grips[i], At(gp, i));
    if (k < 0 || k >= bay::HoldCount(bay_modules)) {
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
  // The body covers its masts; the portal's frame, the bay. A frame too
  // short for a bay of nine is refused; one that takes nine but not a longer
  // bay of the layout's "bay_modules" is left to the check's row "frame
  // beyond the bay" (layout/layout_rover_rows.cc), so that the variant is
  // checked and the row says by how much (run 141).
  const std::vector<bay::Hold> holds = bay::Holds(bay_modules);
  if (IsPortal(r)) {
    const double beyond = r.figures.at("length_m").value -
                          2.0 * r.figures.at("crossbeam_depth_m").value;
    if (beyond < bay::BayLength(std::min(bay_modules, bay::kModuleCount))) {
      throw LayoutError(fp + ".crossbeam_depth_m.value",
                        "the portal's crossbeams stand over the bay");
    }
  }
  double lo = 1e9, hi = -1e9;
  for (int k : r.grips) {
    lo = std::min(lo, holds[k].pose.translation().y());
    hi = std::max(hi, holds[k].pose.translation().y());
  }
  if (!IsPortal(r) &&
      hi - lo + kRoverMast > r.figures.at("length_m").value + 1e-9) {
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
  if (j.contains("rovers")) {
    const std::string rp = Sub(path, "rovers");
    const Json& n = j.at("rovers");
    Fields(n, rp, {"count", "basis"});
    r.rovers = Integer(n.at("count"), Sub(rp, "count"));
    if (r.rovers != 1 && r.rovers != 2) throw LayoutError(Sub(rp, "count"), "is 1 or 2");
    if (r.rovers == 2 && IsPortal(r)) {
      throw LayoutError(Sub(rp, "count"), "a second rover is of the body form, not the portal");
    }
    r.rovers_basis = String(n.at("basis"), Sub(rp, "basis"));
    if (r.rovers_basis.empty()) throw LayoutError(Sub(rp, "basis"), "is empty");
  }
  r.feeder = String(j.at("feeder"), Sub(path, "feeder"));
  r.drop_off = String(j.at("drop_off"), Sub(path, "drop_off"));
  r.basis = String(j.at("basis"), Sub(path, "basis"));
  r.source = String(j.at("source"), Sub(path, "source"));
  return r;
}

// The field "lane_floor" of each thing of a list (layout/layout_rover.h, "The
// lane floor"), taken out of the list so that the reader of two racks does
// not see it; index i of the result is the list's i-th thing.
std::vector<std::optional<LaneFloor>> TakeLaneFloor(Json* top, const char* list) {
  std::vector<std::optional<LaneFloor>> out;
  if (!top->contains(list) || !(*top)[list].is_array()) return out;
  Json& things = (*top)[list];
  for (size_t i = 0; i < things.size(); ++i) {
    out.emplace_back();
    Json& t = things[i];
    if (!t.is_object() || !t.contains("lane_floor")) continue;
    const std::string p = Sub(At(list, i), "lane_floor");
    const Json& f = t.at("lane_floor");
    Fields(f, p, {"transit_shift_m", "basis"});
    const Json& sj = f.at("transit_shift_m");
    Array(sj, Sub(p, "transit_shift_m"));
    if (sj.size() != 3) throw LayoutError(Sub(p, "transit_shift_m"), "expected 3 numbers");
    LaneFloor lf;
    for (int k = 0; k < 3; ++k) {
      lf.transit_shift_m[k] = Number(sj[k], At(Sub(p, "transit_shift_m"), k));
    }
    lf.basis = String(f.at("basis"), Sub(p, "basis"));
    if (lf.basis.empty()) throw LayoutError(Sub(p, "basis"), "is empty");
    out.back() = lf;
    t.erase("lane_floor");
  }
  return out;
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
  const Rover rover = ReadRover(top.at("rover"), "rover", BayModulesOf(top));
  const TubePlace tube = ReadTube(top.at("tube"), "tube");

  Json t = top;
  const auto arm_floor = TakeLaneFloor(&t, "arms");
  const auto stock_floor = TakeLaneFloor(&t, "stocks");
  const auto item_floor = TakeLaneFloor(&t, "items");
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
  if (t.contains("staging") && t.contains("line") && t["line"].is_object() &&
      t["line"].contains("index_settle_s") && offsets.size() > 1) {
    // A line's index (layout/layout_line.h): the drive and its settling and
    // sensing, not the rover's align_s.
    double index = 0.0;
    for (size_t i = 1; i < offsets.size(); ++i) {
      index = std::max(index, DriveSeconds(std::abs(offsets[i] - offsets[i - 1]),
                                           rover.figures.at("speed_bay_m_s").value,
                                           rover.figures.at("accel_m_s2").value));
    }
    t["staging"]["transfer_s"] =
        index + Number(t["line"]["index_settle_s"], "line.index_settle_s");
  }
  auto fig = [&](const char* name) { return rover.figures.at(name).value; };

  Json boxes = Json::array();
  for (const Box& b : RoverBoxes(rover, tube, BayModulesOf(top))) {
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
  const bool two = rover.rovers == 2;
  t["tube_in"] = {
      {"what", two ? "The second rover, its tube gripped at the feeder (" + rover.feeder +
                         ") while the bay was built, follows the first in " +
                         Fixed(moves.tube_in_m, 3) + " m along the lane to its place."
                   : "The rover drives back empty " + Fixed(moves.back_m, 3) +
                         " m from the drop-off, takes a tube at the feeder (" +
                         rover.feeder + ") and carries it " +
                         Fixed(moves.tube_in_m, 3) + " m along the lane to its place."},
      {"path", PathJson(rover.tube_in_path)},
      {"time_s", moves.tube_in_s},
      {"basis", two ? "derived: tube_in_path at speed_tube_m_s and lift_speed_m_s, the tube "
                      "gripped before (two rovers, layout/layout_rover.h)"
                    : "derived: back " + Fixed(moves.back_s, 2) +
                          " s + grip_close_s + tube_in_path at speed_tube_m_s and "
                          "lift_speed_m_s (layout/layout_rover.h)"}};
  t["bay_out"] = {
      {"what", two ? "The rover carries the bay " + Fixed(moves.bay_out_m, 3) +
                         " m along the lane and on out of the cell (" + rover.drop_off +
                         "), keeping it."
                   : "The rover carries the bay " + Fixed(moves.bay_out_m, 3) +
                         " m along the lane to the drop-off (" + rover.drop_off +
                         ") and lets it go."},
      {"path", PathJson(rover.bay_out_path)},
      {"time_s", moves.bay_out_s},
      {"basis", two ? "derived: bay_out_path at speed_bay_m_s and lift_speed_m_s; no release "
                      "in the cell (two rovers, layout/layout_rover.h)"
                    : "derived: bay_out_path at speed_bay_m_s and lift_speed_m_s + "
                      "grip_release_s (layout/layout_rover.h)"}};

  Layout l = read(t);
  for (size_t i = 0; i < arm_floor.size() && i < l.arms.size(); ++i) {
    l.arms[i].lane_floor = arm_floor[i];
  }
  for (size_t i = 0; i < stock_floor.size() && i < l.stocks.size(); ++i) {
    if (stock_floor[i] && l.stocks[i].outside) {
      throw LayoutError(At("stocks", i) + ".lane_floor",
                        "a stock outside stands at a port, not on the lane floor");
    }
    l.stocks[i].lane_floor = stock_floor[i];
  }
  for (size_t i = 0; i < item_floor.size() && i < l.items.size(); ++i) {
    if (item_floor[i] && !l.items[i].travels_inside) {
      throw LayoutError(At("items", i) + ".lane_floor",
                        "an item that does not travel stands on no platform");
    }
    l.items[i].lane_floor = item_floor[i];
  }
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
