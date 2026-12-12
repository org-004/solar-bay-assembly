// The rover of base "rover_lane": its figures, moves and shape. See
// layout/layout_rover.h.

#include "layout/layout_rover.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <stdexcept>

#include "bay/bay_hardware.h"

namespace cell::layout {

bool OnRoverLane(const Layout& layout) { return layout.base == kRoverLaneBase; }

bool OnTwoPlatforms(const Layout& layout) {
  return layout.base == "two_flat_racks" || OnRoverLane(layout);
}

const std::vector<std::string>& RoverFigureNames() {
  static const std::vector<std::string> names = {"width_m",
                                                 "length_m",
                                                 "height_m",
                                                 "mass_kg",
                                                 "payload_kg",
                                                 "speed_unladen_m_s",
                                                 "speed_tube_m_s",
                                                 "speed_bay_m_s",
                                                 "accel_m_s2",
                                                 "lift_speed_m_s",
                                                 "tube_axis_min_m",
                                                 "tube_axis_max_m",
                                                 "rotation_max_deg",
                                                 "holds_within_deg",
                                                 "resists_nm",
                                                 "deck_below_axis_m",
                                                 "position_error_across_m",
                                                 "position_error_along_m",
                                                 "heading_error_deg",
                                                 "grip_close_s",
                                                 "grip_release_s",
                                                 "align_s"};
  return names;
}

const std::vector<std::string>& PortalOwnFigureNames() {
  static const std::vector<std::string> names = {"lift_speed_m_s",
                                                 "holds_within_deg",
                                                 "resists_nm",
                                                 "position_error_across_m",
                                                 "position_error_along_m",
                                                 "heading_error_deg",
                                                 "grip_close_s",
                                                 "grip_release_s",
                                                 "align_s",
                                                 "crossbeam_depth_m",
                                                 "side_member_bottom_m",
                                                 "side_member_top_m",
                                                 "c_arm_depth_m"};
  return names;
}

const std::vector<std::pair<std::string, std::string>>& PortalEnvelopeFigures() {
  static const std::vector<std::pair<std::string, std::string>> figures = {
      {"width_m", "width"},
      {"length_m", "length"},
      {"height_m", "height"},
      {"free_height_m", "ground_clearance"},
      {"inner_width_m", "inner_clear_width"},
      {"track_m", "track"},
      {"mass_kg", "mass"},
      {"payload_kg", "payload"},
      {"speed_unladen_m_s", "speed_cell"},
      {"speed_tube_m_s", "speed_cell"},
      {"speed_bay_m_s", "speed_cell"},
      {"accel_m_s2", "accel_cell"},
      {"tube_axis_min_m", "tube_axis_height_min"},
      {"tube_axis_max_m", "tube_axis_height_max"},
      {"rotation_max_deg", "rotation_max"}};
  return figures;
}

const std::vector<std::string>& PortalFigureNames() {
  static const std::vector<std::string> names = [] {
    std::vector<std::string> out = PortalOwnFigureNames();
    for (const auto& [figure, field] : PortalEnvelopeFigures()) {
      out.push_back(figure);
    }
    return out;
  }();
  return names;
}

std::string RoverEnvelopePath() {
  const char* path = std::getenv("ROVER_ENVELOPE");
  return path != nullptr && path[0] != '\0' ? path : "interfaces/rover_envelope_105_portal.json";
}

const std::vector<std::pair<std::string, std::string>>& BodyWheelFigures() {
  static const std::vector<std::pair<std::string, std::string>> figures = {
      {"wheelbase_m", "wheelbase"},
      {"wheel_track_m", "track"},
      {"tyre_diameter_m", "tyre_outside_diameter"},
      {"tyre_width_m", "tyre_section_width_max"}};
  return figures;
}

std::string BodyEnvelopePath() {
  const char* path = std::getenv("ENVELOPE_PATH");
  return path != nullptr && path[0] != '\0' ? path : "interfaces/rover_envelope.json";
}

bool IsPortal(const Rover& rover) { return rover.form == "portal"; }

bool HeadingChecked(const Layout& layout) {
  if (!OnRoverLane(layout) || !layout.rover || IsPortal(*layout.rover)) return false;
  const auto it = layout.rover->figures.find("heading_error_deg");
  return layout.margins.work_clearance_m > 0.0 && it != layout.rover->figures.end() &&
         it->second.value > 0.0;
}

bool TwoRovers(const Layout& layout) {
  return OnRoverLane(layout) && layout.rover && layout.rover->rovers == 2;
}

double RoverValue(const Rover& rover, const std::string& name) {
  const auto it = rover.figures.find(name);
  if (it == rover.figures.end()) {
    throw std::out_of_range("the rover has no figure \"" + name + "\"");
  }
  return it->second.value;
}

double DriveSeconds(double distance, double speed, double accel) {
  if (distance <= 0.0) return 0.0;
  if (distance >= speed * speed / accel) return distance / speed + speed / accel;
  return 2.0 * std::sqrt(distance / accel);
}

namespace {

using Point = std::array<double, 3>;

// One path's distance across the ground and its time: each leg across at
// `speed`, then its rise or fall at the lift speed.
std::pair<double, double> PathOf(const std::vector<Point>& path, double speed, double lift,
                                 double accel) {
  double metres = 0.0, seconds = 0.0;
  for (size_t i = 1; i < path.size(); ++i) {
    const double across = std::hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]);
    const double rise = std::abs(path[i][2] - path[i - 1][2]);
    metres += across;
    seconds += DriveSeconds(across, speed, accel) + DriveSeconds(rise, lift, accel);
  }
  return {metres, seconds};
}

}  // namespace

RoverMoves RoverMovesOf(const Rover& rover, const std::vector<double>& offsets) {
  auto v = [&](const char* name) { return RoverValue(rover, name); };
  const double accel = v("accel_m_s2"), lift = v("lift_speed_m_s");
  RoverMoves m;
  const double first = offsets.empty() ? 0.0 : offsets.front();
  const double last = offsets.empty() ? 0.0 : offsets.back();
  if (!rover.tube_in_path.empty() && !rover.bay_out_path.empty()) {
    const Point& in = rover.tube_in_path.front();
    const Point& out = rover.bay_out_path.back();
    m.back_m = std::hypot(in[0] - out[0], (in[1] + first) - (out[1] + last));
  }
  // Two rovers (layout/layout_rover.h): none drives back, the next tube is
  // gripped before its way and the bay is not let go in the cell.
  const bool two = rover.rovers == 2;
  if (two) m.back_m = 0.0;
  m.back_s = DriveSeconds(m.back_m, v("speed_unladen_m_s"), accel);
  const auto in = PathOf(rover.tube_in_path, v("speed_tube_m_s"), lift, accel);
  m.tube_in_m = in.first;
  m.tube_in_s = m.back_s + (two ? 0.0 : v("grip_close_s")) + in.second;
  const auto out = PathOf(rover.bay_out_path, v("speed_bay_m_s"), lift, accel);
  m.bay_out_m = out.first;
  m.bay_out_s = out.second + (two ? 0.0 : v("grip_release_s"));
  for (size_t i = 1; i < offsets.size(); ++i) {
    const double t =
        DriveSeconds(std::abs(offsets[i] - offsets[i - 1]), v("speed_bay_m_s"), accel) +
        v("align_s");
    m.transfers_s.push_back(t);
    m.transfer_s = std::max(m.transfer_s, t);
  }
  return m;
}

namespace {

// The portal's boxes (layout/layout_rover.h, "The portal").
std::vector<Box> PortalBoxes(const Rover& rover, const TubePlace& tube, int bay_modules) {
  auto v = [&](const char* name) { return RoverValue(rover, name); };
  const std::vector<bay::Hold> holds = bay::Holds(bay_modules);
  const double bay_length = bay::BayLength(bay_modules);
  const double x = tube.axis_x;
  const double outer = v("width_m") / 2.0, inner = v("inner_width_m") / 2.0;
  const double band = outer - inner, mid = (outer + inner) / 2.0;
  const double depth = v("crossbeam_depth_m");
  const double free = v("free_height_m"), top = v("height_m");
  const double beyond = (v("length_m") - 2.0 * depth - bay_length) / 2.0;
  const double y_lo = tube.plain_end_y - beyond - depth / 2.0;
  const double y_hi = tube.plain_end_y + bay_length + beyond + depth / 2.0;
  const double sm_lo = v("side_member_bottom_m"), sm_hi = v("side_member_top_m");
  std::vector<Box> out;
  for (int end = 0; end < 2; ++end) {
    const double y = end == 0 ? y_lo : y_hi;
    const std::string e = end == 0 ? "neg_y" : "pos_y";
    out.push_back(
        {"portal_crossbeam_" + e, {2.0 * outer, depth, top - free}, {x, y, (free + top) / 2.0}});
    for (double side : {-1.0, 1.0}) {
      out.push_back({"portal_leg_" + e + (side < 0 ? "_neg_x" : "_pos_x"),
                     {band, depth, free},
                     {x + side * mid, y, free / 2.0}});
    }
  }
  const double inner_lo = y_lo + depth / 2.0, inner_hi = y_hi - depth / 2.0;
  for (double side : {-1.0, 1.0}) {
    out.push_back({std::string("portal_side_member_") + (side < 0 ? "neg_x" : "pos_x"),
                   {band, inner_hi - inner_lo, sm_hi - sm_lo},
                   {x + side * mid, (inner_lo + inner_hi) / 2.0, (sm_lo + sm_hi) / 2.0}});
  }
  for (int k : rover.grips) {
    if (k < 0 || k >= static_cast<int>(holds.size())) continue;
    const std::string n = std::to_string(k);
    const double y = tube.plain_end_y + holds[k].pose.translation().y();
    const double r = holds[k].radius;
    const double saddle_top = tube.axis_z - r - kRoverSaddleGap;
    const double saddle_bottom = saddle_top - kRoverSaddleThickness;
    const double arm_lo = saddle_bottom - v("c_arm_depth_m");
    const double from = x - kRoverSaddleWidth / 2.0, to = x + inner + kRoverMast;
    out.push_back({"portal_c_arm_" + n,
                   {to - from, rover.grip_length_m, saddle_bottom - arm_lo},
                   {(from + to) / 2.0, y, (arm_lo + saddle_bottom) / 2.0}});
    if (arm_lo > sm_hi) {
      out.push_back({"portal_c_post_" + n,
                     {kRoverMast, rover.grip_length_m, arm_lo - sm_hi},
                     {x + inner + kRoverMast / 2.0, y, (sm_hi + arm_lo) / 2.0}});
    }
    out.push_back({"rover_saddle_" + n,
                   {kRoverSaddleWidth, rover.grip_length_m, kRoverSaddleThickness},
                   {x, y, saddle_top - kRoverSaddleThickness / 2.0}});
    const double cx = r + kRoverCheekGap + kRoverCheekWidth / 2.0;
    for (double side : {-1.0, 1.0}) {
      out.push_back({"rover_cheek_" + n + (side < 0 ? "_neg" : "_pos"),
                     {kRoverCheekWidth, rover.grip_length_m, kRoverCheekHeight},
                     {x + side * cx, y, saddle_top + kRoverCheekHeight / 2.0}});
    }
  }
  return out;
}

void Shift(Vec3* p, const Vec3& d) {
  for (int i = 0; i < 3; ++i) (*p)[i] += d[i];
}

void Shift(std::vector<Box>* boxes, const Vec3& d) {
  for (Box& b : *boxes) Shift(&b.pos, d);
}

}  // namespace

Layout InTransit(const Layout& layout) {
  Layout l = layout;
  if (!OnRoverLane(l)) return l;
  for (ArmUse& a : l.arms) {
    if (!a.lane_floor) continue;
    Shift(&a.base_pos, a.lane_floor->transit_shift_m);
    if (a.track) Shift(&a.track->beam.pos, a.lane_floor->transit_shift_m);
  }
  for (Stock& s : l.stocks) {
    if (!s.lane_floor) continue;
    Shift(&s.pick_pos, s.lane_floor->transit_shift_m);
    Shift(&s.boxes, s.lane_floor->transit_shift_m);
  }
  for (Item& it : l.items) {
    if (it.lane_floor) Shift(&it.boxes, it.lane_floor->transit_shift_m);
  }
  return l;
}

std::vector<Box> RoverBoxes(const Rover& rover, const TubePlace& tube, int bay_modules) {
  if (IsPortal(rover)) return PortalBoxes(rover, tube, bay_modules);
  const std::vector<bay::Hold> holds = bay::Holds(bay_modules);
  const double w = RoverValue(rover, "width_m");
  const double length = RoverValue(rover, "length_m");
  const double h = RoverValue(rover, "height_m");
  double lo = 0.0, hi = 0.0;
  bool any = false;
  for (int k : rover.grips) {
    if (k < 0 || k >= static_cast<int>(holds.size())) continue;
    const double y = tube.plain_end_y + holds[k].pose.translation().y();
    lo = any ? std::min(lo, y) : y;
    hi = any ? std::max(hi, y) : y;
    any = true;
  }
  const double x = tube.axis_x;
  std::vector<Box> out;
  const double cy = (lo + hi) / 2.0;
  out.push_back({"rover_body", {w, length, h}, {x, cy, h / 2.0}});
  for (int k : rover.grips) {
    if (k < 0 || k >= static_cast<int>(holds.size())) continue;
    const std::string n = std::to_string(k);
    const double y = tube.plain_end_y + holds[k].pose.translation().y();
    const double r = holds[k].radius;
    const double saddle_top = tube.axis_z - r - kRoverSaddleGap;
    const double saddle_bottom = saddle_top - kRoverSaddleThickness;
    if (saddle_bottom > h) {
      out.push_back({"rover_mast_" + n,
                     {kRoverMast, kRoverMast, saddle_bottom - h},
                     {x, y, (saddle_bottom + h) / 2.0}});
    }
    out.push_back({"rover_saddle_" + n,
                   {kRoverSaddleWidth, rover.grip_length_m, kRoverSaddleThickness},
                   {x, y, saddle_top - kRoverSaddleThickness / 2.0}});
    const double cx = r + kRoverCheekGap + kRoverCheekWidth / 2.0;
    for (double side : {-1.0, 1.0}) {
      out.push_back({"rover_cheek_" + n + (side < 0 ? "_neg" : "_pos"),
                     {kRoverCheekWidth, rover.grip_length_m, kRoverCheekHeight},
                     {x + side * cx, y, saddle_top + kRoverCheekHeight / 2.0}});
    }
  }
  // The four wheels at the corners, from the envelope (task 436): the tyre
  // stands beyond the body's ends and above its top.
  if (!rover.wheels) return out;
  const double base = RoverValue(rover, "wheelbase_m");
  const double track = RoverValue(rover, "wheel_track_m");
  const double d = RoverValue(rover, "tyre_diameter_m");
  const double tw = RoverValue(rover, "tyre_width_m");
  for (double along : {-1.0, 1.0}) {
    for (double across : {-1.0, 1.0}) {
      out.push_back({std::string("rover_wheel_") + (along < 0 ? "ylo" : "yhi") +
                         (across < 0 ? "_neg" : "_pos"),
                     {tw, d, d},
                     {x + across * track / 2.0, cy + along * base / 2.0, d / 2.0}});
    }
  }
  return out;
}

Layout MovedRover(const Layout& layout, double dx, double dy, double yaw_rad) {
  Layout l = layout;
  if (!OnRoverLane(l)) return l;
  l.tube.axis_x += dx;
  l.tube.plain_end_y += dy;
  for (Box& b : l.holder.boxes) {
    b.pos[0] += dx;
    b.pos[1] += dy;
    if (b.name == "rover_body") l.tube.yaw_centre_y = b.pos[1] - l.tube.plain_end_y;
  }
  l.tube.yaw_rad = yaw_rad;
  return l;
}

}  // namespace cell::layout
