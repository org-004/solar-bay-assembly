// Task 501: the joint's forces as signals (joint_signal.h).
#include "field_placement/joint_signal.h"

#include <algorithm>
#include <cmath>

namespace cell::field_placement {

void MovingMean::Step(double dt, double f) {
  history_.push_back({dt, f});
  sum_ += f * dt;
  span_ += dt;
  while (!history_.empty() && span_ - history_.front().first >= w_ - 1e-12) {
    span_ -= history_.front().first;
    sum_ -= history_.front().first * history_.front().second;
    history_.pop_front();
  }
  peak_ = std::max(peak_, std::abs(sum_) / std::max(span_, w_));
}

void ForceSignal::Step(double dt, double f) {
  time_ += dt;
  frame_.Step(dt, f);
  const double a = std::abs(f);
  raw_peak_ = std::max(raw_peak_, a);
  if (a > limit_) {
    over_s_ += dt;
    run_ += dt;
    longest_ = std::max(longest_, run_);
    over_impulse_ += (a - limit_) * dt;
  } else {
    run_ = 0;
  }
  for (size_t k = 0; k < kSignalWindows.size(); ++k) {
    const double w = kSignalWindows[k];
    auto& h = history_[k];
    h.push_back({dt, f});
    sum_[k] += f * dt;
    span_[k] += dt;
    while (!h.empty() && span_[k] - h.front().first >= w - 1e-12) {
      span_[k] -= h.front().first;
      sum_[k] -= h.front().first * h.front().second;
      h.pop_front();
    }
    // Before the first full window the force before t = 0 counts as zero.
    window_peak_[k] = std::max(window_peak_[k], std::abs(sum_[k]) / std::max(span_[k], w));
  }
  for (size_t k = 0; k < kSignalCorners.size(); ++k) {
    const double e = std::exp(-2.0 * M_PI * kSignalCorners[k] * dt);
    double in = f;
    for (double& y : stage_[k]) {
      y = in + (y - in) * e;
      in = y;
    }
    lowpass_peak_[k] = std::max(lowpass_peak_[k], std::abs(stage_[k][1]));
  }
  // CFC: the mean over each bin of kCfcPeriod (a step that straddles a bin's end is split).
  for (double left = dt; left > 1e-15;) {
    const double take = std::min(left, kCfcPeriod - bin_time_);
    bin_sum_ += f * take;
    bin_time_ += take;
    left -= take;
    if (bin_time_ >= kCfcPeriod * (1 - 1e-9)) {
      bins_.push_back(bin_sum_ / bin_time_);
      bin_sum_ = bin_time_ = 0;
    }
  }
}

std::vector<double> ForceSignal::Binned() const {
  std::vector<double> x = bins_;
  if (bin_time_ > 0) x.push_back(bin_sum_ / bin_time_);
  return x;
}

double ForceSignal::cfc_peak() const {
  double peak = 0;
  for (double y : CfcFilter(Binned(), kCfc, kCfcPeriod)) peak = std::max(peak, std::abs(y));
  return peak;
}

double ForceSignal::cfc_longest_over_s() const {
  double run = 0, longest = 0;
  for (double y : CfcFilter(Binned(), kCfc, kCfcPeriod)) {
    run = std::abs(y) > limit_ ? run + kCfcPeriod : 0;
    longest = std::max(longest, run);
  }
  return longest;
}

std::vector<double> CfcFilter(const std::vector<double>& x, double cfc, double period) {
  const double wd = 2 * M_PI * cfc * 2.0775;
  const double wa = std::sin(wd * period / 2) / std::cos(wd * period / 2);
  const double r2 = std::sqrt(2.0), den = 1 + r2 * wa + wa * wa;
  const double a0 = wa * wa / den, a1 = 2 * a0, a2 = a0;
  const double b1 = -2 * (wa * wa - 1) / den, b2 = (-1 + r2 * wa - wa * wa) / den;
  auto pass = [&](std::vector<double>& v) {
    // Started at rest at the first value (the force before the clock starts held there).
    double x1 = v.empty() ? 0 : v[0], x2 = x1, y1 = x1, y2 = x1;
    for (double& s : v) {
      const double y = a0 * s + a1 * x1 + a2 * x2 + b1 * y1 + b2 * y2;
      x2 = x1, x1 = s, y2 = y1, y1 = y;
      s = y;
    }
  };
  std::vector<double> y = x;
  pass(y);
  std::reverse(y.begin(), y.end());
  pass(y);
  std::reverse(y.begin(), y.end());
  return y;
}

std::vector<double> JointSignals::Values() const {
  std::vector<double> v;
  for (const ForceSignal* s : {&axial, &drive}) {
    v.insert(v.end(), {s->raw_peak(), s->over_s(), s->longest_over_s(), s->over_impulse()});
    v.insert(v.end(), s->window_peak().begin(), s->window_peak().end());
    v.insert(v.end(), s->lowpass_peak().begin(), s->lowpass_peak().end());
    v.insert(v.end(), {s->cfc_peak(), s->cfc_longest_over_s()});
  }
  v.insert(v.end(), {axial.frame_peak(), drive.frame_peak()});  // task 513, after 501's
  return v;
}

std::vector<std::string> JointSignals::Names() {
  std::vector<std::string> n;
  for (const char* s : {"axial", "drive"}) {
    for (const char* q : {"raw", "over_s", "longest_s", "over_Ns"})
      n.push_back(std::string(s) + "_" + q);
    for (double w : kSignalWindows)
      n.push_back(std::string(s) + "_avg" + std::to_string(std::lround(w * 1e3)) + "ms");
    for (double c : kSignalCorners)
      n.push_back(std::string(s) + "_lp" + std::to_string(std::lround(c)) + "Hz");
    n.push_back(std::string(s) + "_cfc60");
    n.push_back(std::string(s) + "_cfc60_longest_s");
  }
  for (const char* s : {"axial", "drive"}) n.push_back(std::string(s) + "_frame");  // task 513
  return n;
}

}  // namespace cell::field_placement
