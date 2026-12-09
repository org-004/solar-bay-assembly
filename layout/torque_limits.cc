// The motor torque limits of a model and of an arm. See layout/torque_limits.h.

#include "layout/torque_limits.h"

#include <algorithm>
#include <cstdio>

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

double TorqueLimitOf(const ArmUse& arm) {
  const double model = TorqueLimitOf(arm.model);
  return HasPairTorqueLimit(arm) ? std::min(model, kTorqueLimitKr210Pair) : model;
}

double LegToppLimitOf(const ArmUse& arm) {
  const double model = LegToppLimitOf(arm.model);
  return HasPairTorqueLimit(arm) ? std::min(model, kTorqueLimitKr210Pair) : model;
}

std::string TimingOverLimit(const ArmUse& arm) {
  if (!HasPairTorqueLimit(arm)) return "";
  const double limit = TorqueLimitOf(arm);
  const std::string head = "arm " + arm.name + " (" + arm.model + " with a two-module gripper, " +
                           "physics-safe limit ";
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.2f", limit);
  if (!(arm.move_torque_limit > 0.0)) {
    return head + buf + ", task 385): needs move_torque_limit; datasheet speeds overload it";
  }
  const struct {
    const char* field;
    double value;
  } fields[] = {{"move_torque_limit", arm.move_torque_limit},
                {"move_time_optimal", arm.move_time_optimal},
                {"leg_time_optimal", arm.leg_time_optimal}};
  for (const auto& f : fields) {
    if (f.value > limit + 1e-9) {
      char v[32];
      std::snprintf(v, sizeof(v), "%.4f", f.value);
      return head + buf + ", task 385): " + f.field + " " + v + " is over it";
    }
  }
  return "";
}

}  // namespace cell::layout
