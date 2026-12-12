// See layout/layout_hover.h.

#include "layout/layout_hover.h"

#include <algorithm>

#include "layout/layout_line.h"

namespace cell::layout {

namespace {

bool SameConfig(const Config& a, const Config& b) {
  double d = 0.0;
  for (size_t j = 0; j < a.size(); ++j) d = std::max(d, std::abs(a[j] - b[j]));
  return d <= 1e-6;
}

}  // namespace

bool HoversAt(const Layout& layout, const std::string& kind) {
  return WaitsAtApproach(layout) && (kind == "rail_set" || kind == "module_set");
}

int HoverApproach(const std::vector<Segment>& segs) {
  for (size_t g = 1; g < segs.size(); ++g) {
    if (segs[g].kind != "approach") continue;
    const Segment& move = segs[g - 1];
    return move.kind == "move" && !segs[g].held.empty() && move.held == segs[g].held &&
                   !segs[g].path.empty()
               ? static_cast<int>(g)
               : -1;
  }
  return -1;
}

std::vector<Segment> WithHover(const std::vector<Segment>& segs, int at, double wait_s) {
  std::vector<Segment> out(segs.begin(), segs.begin() + at);
  const Segment& leg = segs[static_cast<size_t>(at)];
  Segment w;
  w.kind = "wait";
  w.step = leg.step;
  w.t0 = leg.t0;
  w.t1 = leg.t0 + wait_s;
  w.tool = leg.tool;
  w.held = leg.held;
  w.path = {leg.path.front()};
  out.push_back(w);
  for (size_t g = static_cast<size_t>(at); g < segs.size(); ++g) {
    out.push_back(segs[g]);
    out.back().t0 += wait_s;
    out.back().t1 += wait_s;
  }
  return out;
}

bool WaitBeforeItsApproach(const std::vector<Segment>& segs, int g) {
  const int n = static_cast<int>(segs.size());
  if (g < 0 || g >= n || segs[g].kind != "wait" || segs[g].path.empty()) return false;
  int before = g - 1;
  while (before >= 0 && segs[before].kind == "wait") --before;
  int after = g + 1;
  while (after < n && segs[after].kind == "wait") ++after;
  return before >= 0 && after < n && segs[before].kind == "move" &&
         segs[after].kind == "approach" && segs[before].step == segs[after].step &&
         !segs[after].held.empty() && segs[before].held == segs[after].held &&
         segs[g].held == segs[after].held && !segs[before].path.empty() &&
         !segs[after].path.empty() && SameConfig(segs[before].path.back(), segs[g].path.front()) &&
         SameConfig(segs[after].path.front(), segs[g].path.back());
}

}  // namespace cell::layout
