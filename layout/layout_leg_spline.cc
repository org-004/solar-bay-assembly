// A leg played on a smooth reference (task 228). See
// layout/layout_leg_spline.h.

#include "layout/layout_leg_spline.h"

#include <algorithm>
#include <cmath>
#include <string>
#include <vector>

namespace cell::layout {
namespace {

double Norm(const Config& a, const Config& b) {
  double s = 0.0;
  for (int j = 0; j < 7; ++j) s += (b[j] - a[j]) * (b[j] - a[j]);
  return std::sqrt(s);
}

}  // namespace

double LegLaw(double u) {
  u = std::clamp(u, 0.0, 1.0);
  return u * u * (3.0 - 2.0 * u);
}

LegSpline::LegSpline(const std::vector<Config>& path) {
  if (path.empty()) return;
  // Knots at the cumulative lengths, as AlongPath measures them.
  std::vector<double> length = {0.0};
  q_.push_back(path.front());
  double total = 0.0;
  for (size_t i = 1; i < path.size(); ++i) {
    const double piece = Norm(path[i - 1], path[i]);
    total += piece;
    if (piece <= 0.0) continue;
    length.push_back(total);
    q_.push_back(path[i]);
  }
  for (double l : length) s_.push_back(total > 0.0 ? l / total : 0.0);
  const size_t n = s_.size();
  m_.assign(n, Config{});
  if (n < 3) return;
  // Natural cubic spline: m_0 = m_{n-1} = 0, the tridiagonal system for the
  // inner second derivatives by the Thomas algorithm, all seven columns at once.
  std::vector<double> c(n, 0.0);
  std::vector<Config> d(n, Config{});
  for (size_t i = 1; i + 1 < n; ++i) {
    const double h0 = s_[i] - s_[i - 1], h1 = s_[i + 1] - s_[i];
    const double a = h0 / 6.0, b = (h0 + h1) / 3.0, up = h1 / 6.0;
    const double denom = b - a * c[i - 1];
    c[i] = up / denom;
    for (int j = 0; j < 7; ++j) {
      const double rhs = (q_[i + 1][j] - q_[i][j]) / h1 - (q_[i][j] - q_[i - 1][j]) / h0;
      d[i][j] = (rhs - a * d[i - 1][j]) / denom;
    }
  }
  for (size_t i = n - 2; i >= 1; --i) {
    for (int j = 0; j < 7; ++j) m_[i][j] = d[i][j] - c[i] * m_[i + 1][j];
  }
}

Config LegSpline::At(double s) const {
  if (q_.empty()) return {};
  if (q_.size() == 1 || s <= 0.0) return q_.front();
  if (s >= 1.0) return q_.back();
  const size_t i = std::min<size_t>(
      q_.size() - 2, static_cast<size_t>(std::upper_bound(s_.begin(), s_.end(), s) - s_.begin()) - 1);
  const double h = s_[i + 1] - s_[i];
  const double a = (s_[i + 1] - s) / h, b = (s - s_[i]) / h;
  Config out{};
  for (int j = 0; j < 7; ++j) {
    out[j] = a * q_[i][j] + b * q_[i + 1][j] +
             ((a * a * a - a) * m_[i][j] + (b * b * b - b) * m_[i + 1][j]) * h * h / 6.0;
  }
  return out;
}

void LegSpline::Derivatives(double s, Config* q, Config* d1, Config* d2) const {
  *q = Config{};
  *d1 = Config{};
  *d2 = Config{};
  if (q_.empty()) return;
  if (q_.size() == 1) {
    *q = q_.front();
    return;
  }
  s = std::clamp(s, 0.0, 1.0);
  const size_t i = std::min<size_t>(
      q_.size() - 2, static_cast<size_t>(std::upper_bound(s_.begin(), s_.end(), s) - s_.begin()) - 1);
  const double h = s_[i + 1] - s_[i];
  const double a = (s_[i + 1] - s) / h, b = (s - s_[i]) / h;
  for (int j = 0; j < 7; ++j) {
    (*q)[j] = a * q_[i][j] + b * q_[i + 1][j] +
              ((a * a * a - a) * m_[i][j] + (b * b * b - b) * m_[i + 1][j]) * h * h / 6.0;
    (*d1)[j] = (q_[i + 1][j] - q_[i][j]) / h +
               ((1.0 - 3.0 * a * a) * m_[i][j] + (3.0 * b * b - 1.0) * m_[i + 1][j]) * h / 6.0;
    (*d2)[j] = a * m_[i][j] + b * m_[i + 1][j];
  }
}

Config SmoothLegAt(const Segment& segment, const LegSpline& spline, double t) {
  if (segment.path.empty()) return {};
  const double span = segment.t1 - segment.t0;
  if (t >= segment.t1) return segment.path.back();
  if (span <= 0.0 || t <= segment.t0) return segment.path.front();
  if (!segment.path_speed.empty()) return spline.At(LegToppFraction(segment.path_speed, t - segment.t0));
  return spline.At(LegLaw((t - segment.t0) / span));
}

SmoothReference::SmoothReference(const PlanPlayer& player, int arm, const std::string& name)
    : player_(player), arm_(arm) {
  const std::vector<ArmPlan>& arms = player.plan().arms;
  for (size_t k = 0; k < arms.size(); ++k) {
    if (arms[k].name == name) plan_arm_ = static_cast<int>(k);
  }
}

Config SmoothReference::At(double t) const {
  const WorldAt w = player_.At(t);
  const ArmAt& a = w.arms.at(arm_);
  if (plan_arm_ < 0 || (a.kind != "approach" && a.kind != "retreat")) return a.config;
  const std::vector<Segment>& segs = player_.plan().arms[plan_arm_].segments;
  if (a.segment < 0 || a.segment >= static_cast<int>(segs.size())) return a.config;
  const Segment& g = segs[a.segment];
  auto it = splines_.find(a.segment);
  if (it == splines_.end()) it = splines_.emplace(a.segment, LegSpline(g.path)).first;
  return SmoothLegAt(g, it->second, t);
}

}  // namespace cell::layout
