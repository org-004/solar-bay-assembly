// The rover of base "rover_lane": its figures, moves and shape. See
// src/layout_rover.h.

#include "src/layout_rover.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "src/bay_hardware.h"

namespace cell::layout {

bool OnRoverLane(const Layout& layout) { return layout.base == kRoverLaneBase; }

bool OnTwoPlatforms(const Layout& layout) {
  return layout.base == "two_flat_racks" || OnRoverLane(layout);
}

const std::vector<std::string>& RoverFigureNames() {
  static const std::vector<std::string> names = {
      "width_m",          "length_m",          "height_m",
      "mass_kg",          "payload_kg",        "speed_unladen_m_s",
      "speed_tube_m_s",   "speed_bay_m_s",     "accel_m_s2",
      "lift_speed_m_s",   "tube_axis_min_m",   "tube_axis_max_m",
      "rotation_max_deg", "holds_within_deg",  "resists_nm",
      "deck_below_axis_m", "position_error_across_m",
      "position_error_along_m", "heading_error_deg", "grip_close_s",
      "grip_release_s",   "align_s"};
  return names;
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
std::pair<double, double> PathOf(const std::vector<Point>& path, double speed,
                                 double lift, double accel) {
  double metres = 0.0, seconds = 0.0;
  for (size_t i = 1; i < path.size(); ++i) {
    const double across = std::hypot(path[i][0] - path[i - 1][0],
                                     path[i][1] - path[i - 1][1]);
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
  m.back_s = DriveSeconds(m.back_m, v("speed_unladen_m_s"), accel);
  const auto in = PathOf(rover.tube_in_path, v("speed_tube_m_s"), lift, accel);
  m.tube_in_m = in.first;
  m.tube_in_s = m.back_s + v("grip_close_s") + in.second;
  const auto out = PathOf(rover.bay_out_path, v("speed_bay_m_s"), lift, accel);
  m.bay_out_m = out.first;
  m.bay_out_s = out.second + v("grip_release_s");
  for (size_t i = 1; i < offsets.size(); ++i) {
    const double t =
        DriveSeconds(std::abs(offsets[i] - offsets[i - 1]), v("speed_bay_m_s"),
                     accel) +
        v("align_s");
    m.transfers_s.push_back(t);
    m.transfer_s = std::max(m.transfer_s, t);
  }
  return m;
}

std::vector<Box> RoverBoxes(const Rover& rover, const TubePlace& tube) {
  const std::vector<bay::Hold> holds = bay::Holds();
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
  out.push_back({"rover_body", {w, length, h}, {x, (lo + hi) / 2.0, h / 2.0}});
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
  return out;
}

Layout MovedRover(const Layout& layout, double dx, double dy) {
  Layout l = layout;
  if (!OnRoverLane(l)) return l;
  l.tube.axis_x += dx;
  l.tube.plain_end_y += dy;
  for (Box& b : l.holder.boxes) {
    b.pos[0] += dx;
    b.pos[1] += dy;
  }
  return l;
}

}  // namespace cell::layout
