// See layout/layout_seat.h.

#include "layout/layout_seat.h"

#include <algorithm>
#include <cmath>

#include "bay/bay_hardware.h"
#include "layout/layout_line.h"

namespace cell::layout {

namespace {

bool SameConfig(const Config& a, const Config& b) {
  double d = 0.0;
  for (size_t j = 0; j < a.size(); ++j) d = std::max(d, std::abs(a[j] - b[j]));
  return d <= 1e-6;
}

bool AtItsWorkPoint(const SeatArm& a) {
  return a.kind == "approach" || a.kind == "work" || a.kind == "retreat";
}

}  // namespace

bool SeatFastening(const Layout& layout, const std::string& kind) {
  return FastensAtSeat(layout) && (kind == "strap_bolt" || kind == "rivet");
}

bool FastensPartOf(const BayStep& fastening, const BayStep& set) {
  if (fastening.index < 0 || set.index < 0) return false;
  if (fastening.kind == "strap_bolt") return set.kind == "rail_set" && set.index == fastening.index;
  return fastening.kind == "rivet" && set.kind == "module_set" &&
         set.index == fastening.index / bay::kPinsPerModule;
}

bool WaitBeforeItsWork(const std::vector<Segment>& segs, int g) {
  const int n = static_cast<int>(segs.size());
  if (g < 0 || g >= n || segs[g].kind != "wait" || segs[g].path.empty()) return false;
  int before = g - 1;
  while (before >= 0 && segs[before].kind == "wait") --before;
  int after = g + 1;
  while (after < n && segs[after].kind == "wait") ++after;
  return before >= 0 && after < n && segs[before].kind == "approach" && segs[after].kind == "work" &&
         segs[before].step == segs[after].step && !segs[before].path.empty() &&
         !segs[after].path.empty() && SameConfig(segs[before].path.back(), segs[g].path.front()) &&
         SameConfig(segs[after].path.front(), segs[g].path.back());
}

SeatArm SeatArmOf(const std::vector<Segment>& segs, int g, bool standing,
                  const std::vector<BayStep>& steps, const std::map<int, int>& index) {
  SeatArm out;
  if (g < 0 || g >= static_cast<int>(segs.size())) return out;
  // A wait belongs to the step it waits for; where it stands is the step's
  // before it.
  int at = g;
  while (at >= 0 && segs[at].kind == "wait") --at;
  if (at < 0) return out;
  const Segment& s = segs[at];
  auto it = index.find(s.step);
  if (it == index.end() || it->second < 0 || it->second >= static_cast<int>(steps.size())) return out;
  out.step = &steps[static_cast<size_t>(it->second)];
  if (standing || at != g) {
    // Still, where the segment before ended: at the work pose only after an
    // approach, and then holding what the approach held.
    out.kind = s.kind == "approach" ? "work" : "";
    out.held = s.kind == "approach" ? s.held : "";
  } else {
    out.kind = s.kind;
    out.held = s.held;
  }
  return out;
}

int SeatPair(const Layout& layout, const SeatArm& a, const SeatArm& b) {
  if (!FastensAtSeat(layout) || a.step == nullptr || b.step == nullptr || a.bay != b.bay) return 0;
  auto fastens = [&](const SeatArm& f, const SeatArm& s) {
    return SeatFastening(layout, f.step->kind) && AtItsWorkPoint(f) && !s.held.empty() &&
           (s.kind == "approach" || s.kind == "work") && FastensPartOf(*f.step, *s.step);
  };
  return fastens(a, b) ? 1 : fastens(b, a) ? 2 : 0;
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

}  // namespace cell::layout
