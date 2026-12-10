// The checker's rows of base "rover_lane". See layout/layout_rover_rows.h.

#include "layout/layout_rover_rows.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <set>
#include <string>

#include "bay/bay_hardware.h"
#include "layout/layout_rover.h"
#include "layout/layout_stage_rows.h"
#include "layout/layout_sweep.h"

namespace cell::layout {
namespace {

std::string Num(const char* format, double v) {
  char buffer[64];
  std::snprintf(buffer, sizeof buffer, format, v);
  return buffer;
}

std::string Mm(double m) { return Num("%+.0f mm", m * 1000.0); }

const RoverFigure& Figure(const Rover& r, const std::string& name) {
  return r.figures.at(name);
}

std::string Basis(const Rover& r, const std::string& name) {
  return name + " (" + Figure(r, name).basis + ")";
}

// What is there for the rover's sweeps: the way's obstacles without the
// rover's own geoms, which move.
std::vector<Obstacle> Without(const std::vector<Obstacle>& all,
                              const std::set<int>& rover) {
  std::vector<Obstacle> out;
  for (const Obstacle& o : all) {
    if (!rover.count(o.geom)) out.push_back(o);
  }
  return out;
}

constexpr double kPi = 3.14159265358979323846;

// A point at `u` (0 .. 1) of a polyline at constant speed (as the
// verifier's WayOffsetAt, layout/layout_bays.h).
std::array<double, 3> Along(const std::vector<std::array<double, 3>>& path, double u) {
  if (path.empty()) return {0.0, 0.0, 0.0};
  auto norm = [](const std::array<double, 3>& a, const std::array<double, 3>& b) {
    return std::hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  };
  double total = 0.0;
  for (size_t i = 1; i < path.size(); ++i) total += norm(path[i - 1], path[i]);
  double left = std::clamp(u, 0.0, 1.0) * total;
  for (size_t i = 1; i < path.size(); ++i) {
    const double piece = norm(path[i - 1], path[i]);
    if (left <= piece && piece > 0.0) {
      std::array<double, 3> p{};
      for (int c = 0; c < 3; ++c) p[c] = path[i - 1][c] + (path[i][c] - path[i - 1][c]) * left / piece;
      return p;
    }
    left -= piece;
  }
  return path.back();
}

// The row "second rover" (layout/layout_rover_rows.h).
CheckRow SecondRoverRow(const Layout& layout, double clearance_m) {
  const Rover& r = *layout.rover;
  const std::vector<Stage> stages = StagesOf(layout);
  const double first = stages.empty() ? 0.0 : stages.front().tube_offset_m;
  const double last = stages.empty() ? 0.0 : stages.back().tube_offset_m;
  std::vector<double> offsets;
  for (const Stage& s : stages) offsets.push_back(s.tube_offset_m);
  if (offsets.empty()) offsets.push_back(0.0);
  const RoverMoves m = RoverMovesOf(r, offsets);
  const int modules = BayModules(layout);
  const double length = bay::BayLength(modules);
  // Along Y: the load (the bay, or the tube, as long) and the body of a
  // rover whose tube's plain end is at y.
  auto spans = [&](double y) {
    TubePlace t = layout.tube;
    t.plain_end_y = y;
    std::vector<std::pair<double, double>> out = {{y, y + length}};
    for (const Box& b : RoverBoxes(r, t, modules)) {
      // The body and its wheels, which stand beyond its ends (task 436).
      if (b.name == "rover_body" || b.name.rfind("rover_wheel_", 0) == 0) out.push_back({b.pos[1] - b.size[1] / 2.0, b.pos[1] + b.size[1] / 2.0});
    }
    return out;
  };
  const double span = std::max(m.tube_in_s, m.bay_out_s);
  double least = 1e9, at_s = 0.0;
  for (int i = 0; i <= 400; ++i) {
    const double t = span * i / 400.0;
    const double ua = m.bay_out_s > 0.0 ? t / m.bay_out_s : 1.0;
    const double ub = m.tube_in_s > 0.0 ? t / m.tube_in_s : 1.0;
    const auto a = spans(layout.tube.plain_end_y + last + Along(r.bay_out_path, ua)[1]);
    const auto b = spans(layout.tube.plain_end_y + first + Along(r.tube_in_path, ub)[1]);
    for (const auto& p : a) {
      for (const auto& q : b) {
        const double gap = std::max(q.first - p.second, p.first - q.second);
        if (gap < least) {
          least = gap;
          at_s = t;
        }
      }
    }
  }
  return {"rover", "second rover", "", "", least, "m", clearance_m, least >= clearance_m - 1e-12,
          "the bay going out on its rover from the last stage along bay_out_path (" +
              Num("%.3f s", m.bay_out_s) + ") and the next tube coming in on the second rover " +
              "from the feeder along tube_in_path (" + Num("%.3f s", m.tube_in_s) +
              "), both from the bay out's start: least gap along the lane between the loads " +
              "and the bodies over their wheels " + Num("%.4f m", least) + " at " + Num("%.3f s", at_s) + " (" +
              r.rovers_basis + ")"};
}

void AddBuilt(const LayoutHandles& H, const Built& end,
              std::vector<MovingGeom>* moving) {
  for (int k : end.rails) {
    if (k < static_cast<int>(H.rail_geoms.size())) {
      for (int g : H.rail_geoms[k]) moving->push_back({g, kCarriage});
    }
  }
  for (int k : end.modules) {
    if (k < static_cast<int>(H.module_geoms.size())) {
      for (int g : H.module_geoms[k]) moving->push_back({g, kCarriage});
    }
  }
}

}  // namespace

std::vector<CheckRow> RoverRows(const Layout& layout, double clearance_m) {
  std::vector<CheckRow> rows;
  if (!OnRoverLane(layout) || !layout.rover) return rows;
  const Rover& r = *layout.rover;
  const LaneState& lane = layout.lane;
  auto v = [&](const char* name) { return RoverValue(r, name); };
  // The lane: platform "a" stays, its long side at -width_m / 2; at the
  // narrowest platform "b"'s is at width_lo_m - width_m / 2.
  const double half = v("width_m") / 2.0 + v("position_error_across_m");
  const double side_a = (layout.tube.axis_x - half) - (-lane.width_m / 2.0);
  const double side_b =
      (lane.width_lo_m - lane.width_m / 2.0) - (layout.tube.axis_x + half);
  const double lane_least = std::min(side_a, side_b);
  if (HeadingChecked(layout)) {
    // The body turned by the heading error about its centre spans
    // width cos h + length sin h across (runs 166, 173).
    const double h = v("heading_error_deg") * kPi / 180.0;
    const double turned = v("width_m") * std::cos(h) + v("length_m") * std::sin(h);
    const double half_h = turned / 2.0 + v("position_error_across_m");
    const double a = (layout.tube.axis_x - half_h) - (-lane.width_m / 2.0);
    const double b = (lane.width_lo_m - lane.width_m / 2.0) - (layout.tube.axis_x + half_h);
    const double least = std::min(a, b);
    rows.push_back(
        {"rover", "lane, heading", "", "", least, "m", clearance_m, least >= clearance_m - 1e-12,
         "the lane at its narrowest, " + Num("%.3f m", lane.width_lo_m) + ", the rover's body " +
             Num("%.3f", v("width_m")) + " x " + Num("%.3f m", v("length_m")) + " turned by " +
             Basis(r, "heading_error_deg") + " " + Num("%.2f deg", v("heading_error_deg")) +
             " spans " + Num("%.4f m", turned) + " across, at x = " +
             Num("%.3f", layout.tube.axis_x) + " +/- " +
             Num("%.3f m", v("position_error_across_m")) + ": " + Num("%.4f m", a) +
             " to platform a, " + Num("%.4f m", b) + " to platform b"});
  }
  if (TwoRovers(layout)) rows.push_back(SecondRoverRow(layout, clearance_m));
  rows.push_back(
      {"rover", "lane", "", "", lane_least, "m", clearance_m,
       lane_least >= clearance_m - 1e-12,
       "the lane at its narrowest, " + Num("%.3f m", lane.width_lo_m) +
           " (rover_lane.width_lo_m), the rover " +
           Num("%.3f m", v("width_m")) + " wide (" + Figure(r, "width_m").basis +
           ") at x = " + Num("%.3f", layout.tube.axis_x) + " +/- " +
           Num("%.3f m", v("position_error_across_m")) + " (" +
           Basis(r, "position_error_across_m") + "): " +
           Num("%.4f m", side_a) + " to platform a, " +
           Num("%.4f m", side_b) + " to platform b"});
  const double bay_mass = bay::BayMass(BayModules(layout));
  const double bay_length = bay::BayLength(BayModules(layout));
  rows.push_back({"rover", "payload", "", "", bay_mass, "kg",
                  v("payload_kg"), bay_mass <= v("payload_kg") + 1e-9,
                  "the finished bay (tube, " + std::to_string(BayRails(layout)) +
                      " rails, " + std::to_string(BayModules(layout)) +
                      " modules) against " +
                      Basis(r, "payload_kg")});
  const double z = layout.tube.axis_z;
  const double inside =
      std::min(z - v("tube_axis_min_m"), v("tube_axis_max_m") - z);
  rows.push_back({"rover", "tube axis height", "", "", inside, "m", 0.0,
                  inside >= -1e-12,
                  "the tube's axis at " + Num("%.3f m", z) + ", the rover's range " +
                      Num("%.3f", v("tube_axis_min_m")) + " to " +
                      Num("%.3f m", v("tube_axis_max_m")) + " (" +
                      Figure(r, "tube_axis_min_m").basis + ")"});
  if (IsPortal(r)) {
    const double depth = v("crossbeam_depth_m");
    const double beyond = (v("length_m") - 2.0 * depth - bay_length) / 2.0;
    rows.push_back({"rover", "frame beyond the bay", "", "", beyond, "m", 0.0,
                    beyond >= -1e-12,
                    "each crossbeam's inner face beyond the bay's end: (length " +
                        Num("%.3f", v("length_m")) + " (" +
                        Figure(r, "length_m").basis + ") - 2 x crossbeam_depth " +
                        Num("%.3f", depth) + " (" + Figure(r, "crossbeam_depth_m").basis +
                        ") - the bay " + Num("%.3f m", bay_length) + ") / 2"});
    const double between = (v("inner_width_m") - bay::kBayWidth) / 2.0 -
                           v("position_error_across_m");
    rows.push_back({"rover", "modules between the legs", "", "", between, "m",
                    clearance_m, between >= clearance_m - 1e-12,
                    "half the portal's inner width " +
                        Num("%.3f m", v("inner_width_m")) + " (" +
                        Figure(r, "inner_width_m").basis +
                        ") less half the bay's width " +
                        Num("%.3f m", bay::kBayWidth) + " and " +
                        Basis(r, "position_error_across_m") +
                        ": the bay passes between the legs and side members"});
    return rows;
  }
  const double deck = z - v("height_m");
  rows.push_back({"rover", "deck below the tube", "", "", deck, "m",
                  v("deck_below_axis_m"),
                  deck >= v("deck_below_axis_m") - 1e-12,
                  "the tube's axis less the rover's height " +
                      Num("%.3f m", v("height_m")) + " (" +
                      Figure(r, "height_m").basis + ") against " +
                      Basis(r, "deck_below_axis_m")});
  return rows;
}

std::vector<GapVariant> RoverVariants(const Layout& layout) {
  std::vector<GapVariant> out;
  if (!OnRoverLane(layout) || !layout.rover) return out;
  const double ex = RoverValue(*layout.rover, "position_error_across_m");
  const double ey = RoverValue(*layout.rover, "position_error_along_m");
  auto add = [&](const std::string& item, double dx, double dy) {
    GapVariant g;
    g.item = item;
    g.dx = dx;
    g.dy = dy;
    g.check = "rover";
    out.push_back(g);
  };
  if (ex > 0.0) {
    add("across " + Mm(ex), ex, 0.0);
    add("across " + Mm(-ex), -ex, 0.0);
  }
  if (ey > 0.0) {
    add("along " + Mm(ey), 0.0, ey);
    add("along " + Mm(-ey), 0.0, -ey);
  }
  if (ex > 0.0 && ey > 0.0) {
    for (double sx : {1.0, -1.0}) {
      for (double sy : {1.0, -1.0}) {
        add("across " + Mm(sx * ex) + ", along " + Mm(sy * ey), sx * ex, sy * ey);
      }
    }
  }
  if (HeadingChecked(layout)) {
    const double deg = RoverValue(*layout.rover, "heading_error_deg");
    for (double sh : {1.0, -1.0}) {
      add("heading " + Num("%+.2f deg", sh * deg), 0.0, 0.0);
      out.back().yaw = sh * deg * kPi / 180.0;
    }
    for (double sh : {1.0, -1.0}) {
      for (double sx : {1.0, -1.0}) {
        if (ex <= 0.0) continue;
        add("heading " + Num("%+.2f deg", sh * deg) + ", across " + Mm(sx * ex), sx * ex, 0.0);
        out.back().yaw = sh * deg * kPi / 180.0;
        out.back().kinds = {"ways"};
      }
    }
  }
  return out;
}

std::vector<CheckRow> RoverWaysRows(const LayoutScene& scene, mjData* d,
                                    const Layout& layout,
                                    const StageScope* stage, const Built& end,
                                    double clearance_m, double step_m) {
  const LayoutHandles& H = scene.handles();
  const std::set<int> rover(H.holder_geoms.begin(), H.holder_geoms.end());
  std::vector<MovingGeom> alone;
  for (int g : H.holder_geoms) alone.push_back({g, kHeld});
  auto spec = [&](const std::string& item) {
    SweepSpec s;
    s.item = item;
    s.tube.insert(H.tube_geoms.begin(), H.tube_geoms.end());
    s.clearance_m = clearance_m;
    s.step_m = step_m;
    return s;
  };
  std::vector<CheckRow> rows;
  const bool first = stage == nullptr || stage->first;
  const bool last = stage == nullptr || stage->last;
  if (first) {
    SweepSpec s = spec("tube in");
    s.moving = scene.WayMoving(WayKind::kTubeIn);
    s.obstacles = scene.WayObstacles(WayKind::kTubeIn);
    s.travels = rover;
    s.path = layout.tube_in.path;
    rows.push_back(SweepRow(scene, d, s));
  }
  if (stage != nullptr) {
    rows.push_back(TubeAtRestRow(scene, d, layout, *stage, end, clearance_m, step_m));
  }
  {
    SweepSpec s = spec(stage != nullptr ? "stage " + stage->name + ": rover at rest"
                                        : "rover at rest");
    s.moving = alone;
    s.obstacles = Without(scene.WayObstacles(WayKind::kTubeIn), rover);
    rows.push_back(SweepRow(scene, d, s));
  }
  if (stage != nullptr && !stage->last) {
    SweepSpec s = spec("stage " + stage->name + " to " + stage->next);
    for (int g : H.tube_geoms) s.moving.push_back({g, kHeld});
    AddBuilt(H, end, &s.moving);
    s.obstacles = scene.WayObstacles(WayKind::kTubeIn);
    s.travels = rover;
    s.path = {Vec3{0.0, 0.0, 0.0}, Vec3{0.0, stage->to_next_m, 0.0}};
    rows.push_back(SweepRow(scene, d, s));
  }
  if (last) {
    SweepSpec s = spec("bay out");
    s.moving = scene.WayMoving(WayKind::kBayOut);
    s.obstacles = scene.WayObstacles(WayKind::kBayOut);
    s.travels = rover;
    s.path = layout.bay_out.path;
    rows.push_back(SweepRow(scene, d, s));
    // The drive back, from the drop-off to the feeder, in this stage's
    // frame: the feeder is the tube's first offset at the first stage.
    const std::vector<Stage> stages = StagesOf(layout);
    const double shift = stages.empty() ? 0.0
                                        : stages.front().tube_offset_m -
                                              stages.back().tube_offset_m;
    if (!layout.bay_out.path.empty() && !layout.tube_in.path.empty()) {
      Vec3 from = layout.bay_out.path.back();
      Vec3 to = layout.tube_in.path.front();
      to[1] += shift;
      from[2] = 0.0;  // Along the ground, its cradles empty at their
      to[2] = 0.0;    // working height: as at the place.
      SweepSpec b = spec("rover back");
      b.moving = alone;
      b.obstacles = Without(scene.WayObstacles(WayKind::kTubeIn), rover);
      b.path = {from, to};
      rows.push_back(SweepRow(scene, d, b));
    }
  }
  return rows;
}

}  // namespace cell::layout
