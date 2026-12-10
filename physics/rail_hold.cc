// The rail station's hold (task 428): physics/rail_hold.h.

#include "physics/rail_hold.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numbers>

#include "bay/bay_hardware.h"

namespace cell::layout {
namespace {

constexpr double kDegPerRad = 180.0 / std::numbers::pi;

double HoleRadiusMm() { return bay::kLocatingHoleDiameter * 1e3 / 2.0; }
double TabHalfThicknessMm() { return bay::kTabThickness * 1e3 / 2.0; }
double TubeRadiusMm() { return bay::kTubeRadius * 1e3; }

// What is left of `error` beyond `room`, with its sign.
double Beyond(double error, double room) {
  return std::copysign(std::max(0.0, std::abs(error) - std::max(0.0, room)), error);
}

}  // namespace

bool ParseRailHold(const std::string& text, RailHoldPolicy* policy) {
  if (text == "follow") {
    *policy = RailHoldPolicy::kFollow;
  } else if (text == "level") {
    *policy = RailHoldPolicy::kLevel;
  } else {
    return false;
  }
  return true;
}

std::string RailHoldName(RailHoldPolicy policy) {
  return policy == RailHoldPolicy::kFollow ? "follow" : "level";
}

double RailHoldRule::PlayAcrossMm() const {
  const double r = HoleRadiusMm(), t = TabHalfThicknessMm();
  return std::sqrt(r * r - t * t) - tab_mm / 2.0;
}

double RailHoldRule::PlayAlongMm() const {
  const double r = HoleRadiusMm(), w = tab_mm / 2.0;
  return std::sqrt(r * r - w * w) - TabHalfThicknessMm();
}

double RailHoldRule::PlayRoundDeg() const { return PlayAcrossMm() / TubeRadiusMm() * kDegPerRad; }

RailHold HoldRail(const RailHoldRule& rule, double hole_round_mm, double hole_along_mm) {
  RailHold h;
  if (rule.policy == RailHoldPolicy::kFollow) {
    h.round_rad = hole_round_mm / TubeRadiusMm();
    h.along_mm = hole_along_mm;
    return h;
  }
  h.round_rad = Beyond(hole_round_mm, rule.PlayAcrossMm() - rule.keep_mm) / TubeRadiusMm();
  h.along_mm = Beyond(hole_along_mm, rule.PlayAlongMm() - rule.keep_mm);
  return h;
}

bool ReleasedAsHeld(const RailHoldRule& rule, double hole_round_mm, double round_deg,
                    double tolerance_deg, std::string* why) {
  const double held = HoldRail(rule, hole_round_mm, 0.0).round_rad * kDegPerRad;
  const double off = round_deg - held;
  if (std::abs(off) <= tolerance_deg) return true;
  if (why != nullptr) {
    char text[200];
    std::snprintf(text, sizeof(text),
                  "released at %.4f deg round the tube, held to %.4f deg (%s, hole %.3f mm): "
                  "%.4f off, beyond %.4f",
                  round_deg, held, RailHoldName(rule.policy).c_str(), hole_round_mm, off,
                  tolerance_deg);
    *why = text;
  }
  return false;
}

}  // namespace cell::layout
