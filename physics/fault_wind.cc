// The fault count's wind and grip options of a take's run (task 419). See
// physics/fault_count.h, WindAndCups.

#include <cmath>
#include <numbers>
#include <string>
#include <utility>
#include <vector>

#include "physics/fault_count.h"

namespace cell::layout {
namespace {

constexpr double kDeg = std::numbers::pi / 180.0;

}  // namespace

// The captures' value of `id`, or `fallback`.
double CaptureOr(const FaultTables& tables, const std::string& id, double fallback) {
  const CaptureRow* c = tables.Capture(id);
  return c != nullptr ? c->value : fallback;
}

const Tool* GripperCups(const Layout& layout, const std::string& arm) {
  const ArmUse* a = FindArm(layout, arm);
  if (a == nullptr) return nullptr;
  for (const Tool& t : a->tools) {
    if (t.cups_along > 0) return &t;
  }
  return nullptr;
}

bool LayoutHasCups(const Layout& layout) {
  for (const ArmUse& a : layout.arms) {
    for (const Tool& t : a.tools) {
      if (t.cups_along > 0) return true;
    }
  }
  return false;
}

// The wind on a take's run and the grip's cups (task 419): the gust at 10 m
// of wind_gust taken to the module's height, its direction (wind_direction,
// and its second draw for whether the flat module is pushed down or lifted),
// the coefficients, and the cups: the gripper's own (task 484) or else those
// of captures.csv.
void WindAndCups(const Draws& draws, int bay, const std::string& op, const Tool* gripper,
                 PhysicsOptions* o, std::vector<std::pair<std::string, double>>* used) {
  const FaultTables& tables = draws.tables();
  const double gust = draws.Of("wind_gust", bay, op, 0);
  if (gust > 0.0) {
    o->wind_mps = gust * CaptureOr(tables, "wind_height_factor", 1.0);
    o->wind_azimuth = draws.Of("wind_direction", bay, op, 0) * kDeg;
    o->wind_flat_sign = draws.Uniform("wind_direction", bay, op, 1) >= 0.0 ? 1.0 : -1.0;
    o->wind_cn = CaptureOr(tables, "wind_cn_broadside", o->wind_cn);
    o->wind_cn_down = CaptureOr(tables, "wind_cn_flat_down", o->wind_cn_down);
    o->wind_cn_up = CaptureOr(tables, "wind_cn_flat_up", o->wind_cn_up);
    o->wind_cp_chord = CaptureOr(tables, "wind_cp_chord", o->wind_cp_chord);
    used->emplace_back("wind_gust", gust);
  }
  const bool own = gripper != nullptr && gripper->cups_along > 0;
  const int along = own ? gripper->cups_along
                        : static_cast<int>(std::lround(CaptureOr(tables, "cups_long", 0.0)));
  const int across = own ? gripper->cups_across
                         : static_cast<int>(std::lround(CaptureOr(tables, "cups_short", 0.0)));
  const double pitch_long =
      own ? gripper->cup_pitch_along_m : CaptureOr(tables, "cup_pitch_long", 0.0);
  const double pitch_short =
      own ? gripper->cup_pitch_across_m : CaptureOr(tables, "cup_pitch_short", 0.0);
  o->cup_force_n = own ? gripper->cup_force_n : CaptureOr(tables, "cup_force", 0.0);
  o->grip_window_s = CaptureOr(tables, "grip_window", o->grip_window_s);
  o->grip_support = static_cast<int>(std::lround(CaptureOr(tables, "grip_support", 1.0)));
  for (int i = 0; i < along; ++i) {
    for (int j = 0; j < across; ++j) {
      o->cups.push_back(
          {(i - 0.5 * (along - 1)) * pitch_long, (j - 0.5 * (across - 1)) * pitch_short});
    }
  }
}

}  // namespace cell::layout
