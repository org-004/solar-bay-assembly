// The entry's sway damper and its hand-over bound; see entry_sway.h.
#include "field_placement/entry_sway.h"

#include <algorithm>
#include <cmath>

namespace cell::field_placement {
namespace {
constexpr double kTwoPi = 2 * 3.14159265358979;
constexpr double kG = 9.81;
// A first-order low-pass's gain at f (Hz) with its corner at fc.
double Gain(double f, double fc) { return 1.0 / std::sqrt(1.0 + (f / fc) * (f / fc)); }
}  // namespace

SwayDamper::SwayDamper(const SwayDamperSettings& s, double reach, double dt, std::uint32_t seed)
    : s_(s), reach_(reach), dt_(dt), rng_(seed) {
  alpha_ = dt_ / (1.0 / (kTwoPi * s_.lowpass_hz) + dt_);
  alpha_pitch_ = dt_ / (1.0 / (kTwoPi * s_.pitch_lowpass_hz) + dt_);
  alpha_across_ = dt_ / (1.0 / (kTwoPi * s_.across_lowpass_hz) + dt_);
  beta_ = dt_ / (1.0 / (kTwoPi * s_.bound_hz) + dt_);
  window_ = std::max(1, static_cast<int>(std::lround(1.0 / (s_.across_hz * dt_))));
  rate_sigma_ = s_.rate_noise / std::sqrt(2.0 * dt_);  // white noise sampled every dt
  force_sigma_ = s_.force_noise / std::sqrt(2.0 * dt_);
  for (double& b : bias_) b = s_.rate_bias * UniformReal(rng_, -1.0, 1.0);
}

double SwayDamper::Step(const std::array<double, 3>& rate, const std::array<double, 3>& force,
                        double planned_rate, double planned_along) {
  std::array<double, 3> w, f;
  for (int i = 0; i < 3; ++i) w[i] = rate[i] + bias_[i] + rate_sigma_ * unit_(rng_);
  for (int i = 0; i < 3; ++i) f[i] = force[i] + force_sigma_ * unit_(rng_);
  rate_ = w;
  force_read_ = f;
  if (s_.along_less_plan) f[1] -= planned_along;  // the bound's along part only (R5)
  if (!started_) {                                // the filters start at the first reading
    started_ = true;
    slow_ = {w[2] - planned_rate, w[0], 0};
    force_ = f;
  }
  const double yaw = w[2] - planned_rate;
  filtered_ += alpha_ * (yaw - filtered_);
  slow_[0] += beta_ * (yaw - slow_[0]);
  slow_[1] += beta_ * (w[0] - slow_[1]);
  for (int i = 0; i < 3; ++i) force_[i] += beta_ * (f[i] - force_[i]);
  history_.push_back({slow_[0], slow_[1], force_[0], force_[1], force_[2]});
  while (static_cast<int>(history_.size()) > window_) history_.pop_front();
  pitch_filtered_ += alpha_pitch_ * (w[0] - pitch_filtered_);
  pitch_ = s_.damp_pitch
               ? std::clamp(-s_.pitch_gain_s * pitch_filtered_, -s_.pitch_max, s_.pitch_max)
               : 0.0;
  roll_filtered_ += alpha_across_ * (w[1] - roll_filtered_);
  across_ = s_.damp_across ? std::clamp(-s_.across_gain_s * s_.tilt_height * roll_filtered_,
                                        -s_.across_max, s_.across_max)
                           : 0.0;
  swivel_ = s_.damp ? std::clamp(-s_.gain_s * filtered_, -s_.swivel_max, s_.swivel_max) : 0.0;
  return swivel_;
}

double SwayDamper::SwayBound() const {
  const std::array<double, 5> p = SwayParts();
  return std::max({p[0], p[1], p[2]});
}

bool SwayDamper::Within() const {
  const std::array<double, 5> p = SwayParts();
  return WindowFull() && p[0] <= s_.across_limit && p[1] <= s_.vertical_limit &&
         p[2] <= s_.along_limit && std::abs(pitch_) <= s_.pitch_handover &&
         std::abs(across_) <= s_.across_handover;
}

std::array<double, 5> SwayDamper::SwayParts() const {
  std::array<double, 5> half{};
  for (int i = 0; i < 5; ++i) {
    double lo = 1e18, hi = -1e18;
    for (const auto& h : history_) lo = std::min(lo, h[i]), hi = std::max(hi, h[i]);
    half[i] = history_.empty() ? 0 : (hi - lo) / 2;
  }
  const double w_yaw = kTwoPi * s_.yaw_hz, w_across = kTwoPi * s_.across_hz,
               w_slow = kTwoPi * s_.slow_hz;
  const double yaw = reach_ * half[0] / Gain(s_.yaw_fastest_hz, s_.bound_hz) / w_yaw;
  const double pitch = reach_ * half[1] / Gain(s_.fastest_hz, s_.bound_hz) / w_slow;
  const double across = half[2] / Gain(s_.across_fastest_hz, s_.bound_hz) /
                        (w_across * w_across - kG / s_.tilt_height);
  const double along = half[3] / Gain(s_.fastest_hz, s_.bound_hz) / (w_slow * w_slow);
  const double vertical =
      half[4] / Gain(s_.fastest_hz, s_.bound_hz) / (w_slow * w_slow - kG / s_.tilt_height);
  return {across + yaw, vertical + pitch, along, yaw, pitch};
}

}  // namespace cell::field_placement
