// See layout/layout_seat_pairs.h.

#include "layout/layout_seat_pairs.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include <mujoco/mujoco.h>

#include "bay/bay_hardware.h"
#include "layout/layout_line.h"

namespace cell::layout {

namespace {

constexpr double kDegree = M_PI / 180.0;

ArmPose PoseOf(const std::array<double, 6>& deg, double track) {
  ArmPose p;
  for (int j = 0; j < 6; ++j) p.q[j] = deg[j] * kDegree;
  p.track = track;
  return p;
}

const SolvedPoint* Find(const std::vector<SolvedPoint>& points, const std::string& kind,
                        int index) {
  for (const SolvedPoint& p : points) {
    if (p.kind == kind && p.index == index) return &p;
  }
  return nullptr;
}

}  // namespace

bool SeatFastening(const Layout& layout, const std::string& kind) {
  return FastensAtSeat(layout) && (kind == "strap_bolt" || kind == "rivet");
}

bool FastensPartOf(const BayStep& fastening, const BayStep& set) {
  if (fastening.index < 0 || set.index < 0) return false;
  const auto [kind, index] = SetOfFastening(fastening.kind, fastening.index);
  return !kind.empty() && set.kind == kind && set.index == index;
}

std::pair<std::string, int> SetOfFastening(const std::string& kind, int index) {
  if (kind == "strap_bolt") return {"rail_set", index};
  if (kind == "rivet") return {"module_set", index / bay::kPinsPerModule};
  return {"", -1};
}

std::vector<Obstacle> SeatObstacles(const LayoutScene& scene, int other, const std::string& tool,
                                    const std::string& held, bool other_sets) {
  const double relief = ZoneRelief(scene.layout().margins);
  std::vector<Obstacle> out;
  for (const MovingGeom& g : scene.Moving(other, tool, held)) {
    Obstacle o{g.geom, 0u, 0u};
    if (other_sets && g.group == kHeld) {
      // The fastener's set moves against the held part: its last box near it,
      // the rest of its tool in the zone.
      o.skip = o.near = kToolLast;
      if (relief > 0.0) {
        o.zone = kToolBody;
        o.relief = relief;
      }
    } else if (!other_sets && g.group == kToolLast) {
      // The setter's set moves against the fastener: its held part near the
      // tool's last box, in the zone with the rest of the tool.
      o.skip = o.near = kHeld;
    } else if (!other_sets && g.group == kToolBody && relief > 0.0) {
      o.zone = kHeld;
      o.relief = relief;
    }
    out.push_back(o);
  }
  return out;
}

std::vector<CheckRow> SeatRows(const LayoutScene& scene, const std::vector<SolvedPoint>& points,
                               double clearance_m) {
  std::vector<CheckRow> rows;
  const Layout& layout = scene.layout();
  if (!FastensAtSeat(layout)) return rows;
  const double relief = ZoneRelief(layout.margins);
  const double limit = clearance_m - relief;
  DataPtr d = scene.MakeData();
  for (const SolvedPoint& f : points) {
    if (!SeatFastening(layout, f.kind)) continue;
    const auto [set_kind, set_index] = SetOfFastening(f.kind, f.index);
    const SolvedPoint* s = Find(points, set_kind, set_index);
    if (s == nullptr) continue;  // The part's set is checked at another place.
    CheckRow row;
    row.check = "approach";
    row.item = "seat " + f.item + " as " + s->item + " comes down";
    row.arm = f.arm;
    row.tool = f.tool;
    row.unit = "m";
    row.limit = limit;
    const int fa = scene.ArmIndex(f.arm), sa = scene.ArmIndex(s->arm);
    if (fa < 0 || sa < 0 || !f.work_reached || !s->approach_reached ||
        s->approach_leg_deg.empty()) {
      row.detail = !f.work_reached ? "the fastening has no work pose"
                                   : "the set's approach leg is not walked";
      rows.push_back(row);
      continue;
    }
    // The descending part alone, against the fastener as it waits.
    std::vector<MovingGeom> part;
    for (const MovingGeom& g : scene.Moving(sa, s->tool, s->held_approach)) {
      if (g.group == kHeld) part.push_back(g);
    }
    std::vector<Obstacle> plain = SeatObstacles(scene, fa, f.tool, "", false);
    const std::vector<Obstacle> zone = SplitZone(&plain);
    std::vector<Obstacle> apart = plain;  // Near by design left out.
    for (Obstacle& o : apart) o.near = 0;
    scene.AllAtWait(d.get());
    scene.SetPose(d.get(), fa, PoseOf(f.work_deg, f.track));
    double figure = kSceneFar, at_m = 0.0;
    std::string pair;
    bool into = false;
    const int n = static_cast<int>(s->approach_leg_deg.size());
    for (int i = 0; i < n; ++i) {
      scene.SetPose(d.get(), sa, PoseOf(s->approach_leg_deg[i], s->track));
      mj_kinematics(&scene.model(), d.get());
      const double along = n > 1 ? s->approach_length_m * i / (n - 1) : 0.0;
      auto keep = [&](const Nearest& nearest, double value, const char* note) {
        if (value >= figure) return;
        figure = value;
        at_m = along;
        pair = scene.PairText(nearest) + note;
      };
      const Nearest first = scene.LeastDistance(d.get(), part, plain);
      if (first.near) {
        into = true;
        keep(first, first.distance, "");
      }
      const Nearest other = scene.LeastDistance(d.get(), part, apart);
      keep(other, other.distance - relief, relief > 0.0 ? " (less the zone's relief)" : "");
      if (!zone.empty()) {
        const Nearest z = scene.LeastDistance(d.get(), part, zone);
        keep(z, z.distance, " (in the working zone)");
      }
    }
    row.figure = figure;
    row.pass = !into && figure >= limit;
    char text[160];
    std::snprintf(text, sizeof(text), " at %.1f mm above the seat; %d samples over %.1f mm",
                  at_m * 1e3, n, s->approach_length_m * 1e3);
    row.detail = pair + text;
    rows.push_back(row);
  }
  return rows;
}

}  // namespace cell::layout
