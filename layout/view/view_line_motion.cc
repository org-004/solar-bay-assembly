// Purpose: Turn the timing of assembly work into visible motion for the hold-down beams and
// rivet heads. Move the displayed equipment as each rail and module is fastened.

#include "layout/view/view_line_motion.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <map>

#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_plan_stages.h"

namespace cell::layout {
namespace {

const Box* BoxNamed(const Item& item, const std::string& name) {
  for (const Box& b : item.boxes) {
    if (b.name == name) return &b;
  }
  return nullptr;
}

bool StartsWith(const std::string& s, const std::string& prefix) {
  return s.compare(0, prefix.size(), prefix) == 0;
}

// The geom ids of `names` in the model; those not found are left out.
std::vector<int> GeomIds(const mjModel& m, const std::vector<std::string>& names) {
  std::vector<int> out;
  for (const std::string& n : names) {
    const int g = mj_name2id(&m, mjOBJ_GEOM, n.c_str());
    if (g >= 0) out.push_back(g);
  }
  return out;
}

double Smooth(double t, double t0, double t1) {
  if (t1 <= t0) return t >= t1 ? 1.0 : 0.0;
  const double s = std::clamp((t - t0) / (t1 - t0), 0.0, 1.0);
  return s * s * (3.0 - 2.0 * s);
}

}  // namespace

LineMotion::LineMotion(const Layout& layout, const PlanPlayer& player, const mjModel& model) {
  if (!layout.line) return;
  const Line& line = *layout.line;
  // The items: each hold-down's beam and each rivet unit's carriage, with
  // their place along the tube (y) and, for a carriage, its heads' x.
  struct Found {
    int moving = -1;
    double y = 0.0, head_x = 0.0;
  };
  std::vector<Found> holds, carriages;
  for (const Item& item : layout.items) {
    const std::string prefix = "item_" + item.name + "_";
    if (StartsWith(item.name, "hold_down_")) {
      const Box* beam = BoxNamed(item, "beam");
      if (beam == nullptr) continue;
      Moving m{item.name, GeomIds(model, {prefix + beam->name}), {}};
      if (m.geoms.empty()) continue;
      moving_.push_back(m);
      holds.push_back({static_cast<int>(moving_.size()) - 1, beam->pos[1], 0.0});
    } else if (StartsWith(item.name, "rivet_heads_")) {
      const Box* beam = BoxNamed(item, "beam");
      const Box* head = BoxNamed(item, "head_0");
      if (beam == nullptr || head == nullptr) continue;
      std::vector<std::string> names;
      for (const Box& b : item.boxes) names.push_back(prefix + b.name);
      Moving m{item.name, GeomIds(model, names), {}};
      if (m.geoms.empty()) continue;
      moving_.push_back(m);
      carriages.push_back({static_cast<int>(moving_.size()) - 1, beam->pos[1], head->pos[0]});
    }
  }
  if (holds.empty() && carriages.empty()) return;

  // The work points' y at the first stage, by kind and index.
  std::map<std::string, std::map<int, double>> point_y;
  for (const char* kind : {"rail_set", "strap_bolt", "module_set"}) {
    for (const WorkPoint& p : WorkPoints(layout, kind)) point_y[kind][p.index] = p.pos[1];
  }
  // The found items nearest along the tube to y (all of those as near as the
  // nearest, within a millimetre).
  auto nearest = [](const std::vector<Found>& found, double y) {
    double best = std::numeric_limits<double>::infinity();
    for (const Found& f : found) best = std::min(best, std::abs(f.y - y));
    std::vector<Found> out;
    for (const Found& f : found) {
      if (std::abs(f.y - y) <= best + 1e-3) out.push_back(f);
    }
    return out;
  };

  const double rivets = RivetSeconds(line);
  const double c = line.heads_clear_s;
  for (const ArmPlan& arm : player.plan().arms) {
    for (const Segment& seg : arm.segments) {
      if (seg.kind != "work") continue;
      const BayStep* step = player.Step(seg.step);
      if (step == nullptr) continue;
      const auto kind = point_y.find(step->kind);
      if (kind == point_y.end()) continue;
      const auto at = kind->second.find(step->index);
      if (at == kind->second.end()) continue;
      const double y = at->second + StageOffset(layout, StageIndexOf(layout, *step))[1];
      if (step->kind == "rail_set" || step->kind == "strap_bolt") {
        // Engages at the end of the rail's set; lifts at the end of its bolt.
        const double sign = step->kind == "rail_set" ? -1.0 : 1.0;
        for (const Found& f : nearest(holds, y)) {
          moving_[f.moving].ramps.push_back(
              {seg.t1 - line.hold_down_s, seg.t1, {0.0, 0.0, sign * line.hold_down_lift_m}});
        }
        if (step->kind == "rail_set") ++presses_;
      } else {
        const double r0 = seg.t1 - rivets;
        for (const Found& f : nearest(carriages, y)) {
          const double side = f.head_x < 0.0 ? -1.0 : 1.0;
          const Eigen::Vector3d across(side * line.head_span_m / 2.0 - f.head_x, 0.0, 0.0);
          const Eigen::Vector3d rise(0.0, 0.0, line.heads_drop_m);
          std::vector<Ramp>& r = moving_[f.moving].ramps;
          r.push_back({r0, r0 + c, across});
          r.push_back({r0 + c, r0 + 2.0 * c, rise});
          r.push_back({seg.t1 - c, seg.t1, -rise});
          r.push_back({seg.t1, seg.t1 + c, -across});
        }
        ++rivet_sets_;
      }
    }
  }
}

void LineMotion::Apply(double t, mjData* d) const {
  for (const Moving& m : moving_) {
    Eigen::Vector3d off = Eigen::Vector3d::Zero();
    for (const Ramp& r : m.ramps) {
      if (t > r.t0) off += Smooth(t, r.t0, r.t1) * r.delta;
    }
    if (off.isZero()) continue;
    for (int g : m.geoms) {
      for (int i = 0; i < 3; ++i) d->geom_xpos[3 * g + i] += off[i];
    }
  }
}

void LineMotion::Highlight(mjModel* model) const {
  const float yellow[4] = {0.95f, 0.78f, 0.1f, 1.0f};
  for (const Moving& m : moving_) {
    for (int g : m.geoms) {
      // The geom's own colour wins over its material's in MuJoCo only
      // without a material.
      model->geom_matid[g] = -1;
      for (int i = 0; i < 4; ++i) model->geom_rgba[4 * g + i] = yellow[i];
    }
  }
}

std::string LineMotion::Summary() const {
  return "line motion: " + std::to_string(moving_.size()) + " items, " + std::to_string(presses_) +
         " hold-down presses, " + std::to_string(rivet_sets_) + " rivet sets";
}

}  // namespace cell::layout
