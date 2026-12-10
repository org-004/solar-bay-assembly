// See physics/grip_limit.h.

#include "physics/grip_limit.h"

#include <algorithm>
#include <cmath>

namespace cell::layout {
namespace {

// The rotation about q: the load's work over the cups' friction work.
double AboutPoint(const std::vector<std::array<double, 2>>& cups, const std::vector<double>& capacity, double fx,
                  double fy, double mz, double qx, double qy) {
  double work = 0.0;
  for (size_t i = 0; i < cups.size(); ++i) work += capacity[i] * std::hypot(cups[i][0] - qx, cups[i][1] - qy);
  const double load = std::abs(mz - (qx * fy - qy * fx));
  return work > 0.0 ? load / work : (load > 0.0 ? 1e9 : 0.0);
}

}  // namespace

double GripFrictionNeeded(const std::vector<std::array<double, 2>>& cups, const std::vector<double>& capacity,
                          double fx, double fy, double mz) {
  double total = 0.0;
  for (const double c : capacity) total += c;
  if (total <= 0.0) return 1e9;
  double best = std::hypot(fx, fy) / total;
  // The ratio is quasi-concave on each side of the line where the moment
  // about q vanishes (a positive linear function over a convex one): a grid
  // over the cups' neighbourhood and a pattern search from its best finds the
  // largest. Points far off tend to the translation, already counted.
  double span = 0.0;
  for (const auto& c : cups) span = std::max(span, std::hypot(c[0], c[1]));
  const double reach = 3.0 * std::max(span, 0.05);
  constexpr int kGrid = 8;
  const double step0 = reach / kGrid;
  double bx = 0.0, by = 0.0, bv = -1.0;
  for (int i = -kGrid; i <= kGrid; ++i) {
    for (int j = -kGrid; j <= kGrid; ++j) {
      const double v = AboutPoint(cups, capacity, fx, fy, mz, i * step0, j * step0);
      if (v > bv) {
        bv = v;
        bx = i * step0;
        by = j * step0;
      }
    }
  }
  for (double step = step0; step > 1e-3 * reach;) {
    bool moved = false;
    for (int k = 0; k < 8; ++k) {
      const double a = k * std::acos(-1.0) / 4.0;
      const double x = bx + step * std::cos(a), y = by + step * std::sin(a);
      const double v = AboutPoint(cups, capacity, fx, fy, mz, x, y);
      if (v > bv) {
        bv = v;
        bx = x;
        by = y;
        moved = true;
      }
    }
    if (!moved) step *= 0.5;
  }
  return std::max(best, bv);
}

double GripFrictionSum(const std::vector<std::array<double, 2>>& cups, const std::vector<double>& capacity,
                       double fx, double fy, double mz) {
  double total = 0.0, sr = 0.0, srr = 0.0;
  for (size_t i = 0; i < cups.size(); ++i) {
    total += capacity[i];
    const double r = std::hypot(cups[i][0], cups[i][1]);
    sr += r;
    srr += r * r;
  }
  if (total <= 0.0) return 1e9;
  return (std::hypot(fx, fy) + (srr > 0.0 ? std::abs(mz) * sr / srr : 0.0)) / total;
}

}  // namespace cell::layout
