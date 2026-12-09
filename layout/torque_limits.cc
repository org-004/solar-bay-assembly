// The motor torque limits of a model and of an arm. See layout/torque_limits.h.

#include "layout/torque_limits.h"

#include <algorithm>
#include <cstdio>

#include "layout/layout_pair.h"

namespace cell::layout {

double TorqueLimitOf(const std::string& key) {
  if (key == "kr210_r2700_2") return kTorqueLimitKr210;
  if (key == "kr20_r1810_2") return kTorqueLimitKr20;
  if (key == "kr10_r1100_2") return kTorqueLimitKr10;
  return 1.0;
}

double LegToppLimitOf(const std::string& key) {
  if (key == "kr210_r2700_2") return kLegToppLimitKr210;
  if (key == "kr20_r1810_2") return kLegToppLimitKr20;
  if (key == "kr10_r1100_2") return kLegToppLimitKr10;
  return 0.0;
}

bool CarriesModulePair(const ArmUse& arm) {
  return std::any_of(arm.tools.begin(), arm.tools.end(),
                     [](const Tool& t) { return t.pair_pitch_m > 0.0; });
}

bool HasPairTorqueLimit(const ArmUse& arm) {
  return arm.model == "kr210_r2700_2" && CarriesModulePair(arm);
}

bool HoldsOffAxis(const ArmUse& arm, const std::string& held) {
  return CarriesModulePair(arm) && (held == "module" || held == kHeldPairOpen);
}

double TorqueLimitOf(const ArmUse& arm, const std::string& held) {
  const double model = TorqueLimitOf(arm.model);
  return HasPairTorqueLimit(arm) && HoldsOffAxis(arm, held) ? std::min(model, kTorqueLimitKr210Pair)
                                                            : model;
}

double LegToppLimitOf(const ArmUse& arm, const std::string& held) {
  const double model = LegToppLimitOf(arm.model);
  return HasPairTorqueLimit(arm) && HoldsOffAxis(arm, held) ? std::min(model, kTorqueLimitKr210Pair)
                                                            : model;
}

double TorqueLimitOf(const ArmUse& arm) { return TorqueLimitOf(arm, "module"); }

double LegToppLimitOf(const ArmUse& arm) { return LegToppLimitOf(arm, "module"); }

std::string TimingOverLimit(const ArmUse& arm) {
  if (!HasPairTorqueLimit(arm)) return "";
  const double off_axis = TorqueLimitOf(arm);
  const double limit = arm.off_axis_torque_limit > 0.0 ? TorqueLimitOf(arm, "") : off_axis;
  const std::string head = "arm " + arm.name + " (" + arm.model + " with a two-module gripper, " +
                           "physics-safe limit ";
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.2f", limit);
  if (!(arm.move_torque_limit > 0.0)) {
    return head + buf + ", task 385): needs move_torque_limit; datasheet speeds overload it";
  }
  const struct {
    const char* field;
    double value, limit;
  } fields[] = {{"move_torque_limit", arm.move_torque_limit, limit},
                {"move_time_optimal", arm.move_time_optimal, limit},
                {"leg_time_optimal", arm.leg_time_optimal, limit},
                {"off_axis_torque_limit", arm.off_axis_torque_limit, off_axis}};
  for (const auto& f : fields) {
    if (f.value > f.limit + 1e-9) {
      char v[32], l[32];
      std::snprintf(v, sizeof(v), "%.4f", f.value);
      std::snprintf(l, sizeof(l), "%.2f", f.limit);
      return head + buf + " holding one module off the flange's axis, else its model's, task " +
             "385): " + f.field + " " + v + " is over " + l;
    }
  }
  return "";
}

}  // namespace cell::layout
