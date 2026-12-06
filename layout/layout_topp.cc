// The time-optimal timing of a move along its own path. See layout/layout_topp.h.

#include "layout/layout_topp.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <optional>

#include <Eigen/Core>

#include "layout/layout_player.h"

namespace cell::layout {

namespace {

constexpr double kInf = std::numeric_limits<double>::infinity();
using Axes = std::array<double, 7>;

struct Range {
  double lo = -kInf, hi = kInf;
  bool Empty() const { return lo > hi; }
};

constexpr Range kNone{kInf, -kInf};

// The path accelerations u that keep every axis within its limit at knot k
// with x = sd^2 there.
Range Here(const ToppPart& p, size_t k, const Axes& limit, double x) {
  Range r;
  const double sd = std::sqrt(std::max(x, 0.0));
  for (int j = 0; j < 7; ++j) {
    const double a = p.a[k][j];
    const double rest = p.b[k][j] * x + p.d[k][j] * sd + p.c[k][j];
    if (std::abs(a) <= 1e-9 * limit[j]) {
      if (std::abs(rest) > limit[j]) return kNone;
      continue;
    }
    const double u1 = (-limit[j] - rest) / a, u2 = (limit[j] - rest) / a;
    r.lo = std::max(r.lo, std::min(u1, u2));
    r.hi = std::min(r.hi, std::max(u1, u2));
  }
  return r;
}

// The same at the interval's far knot k, reached from x with u over delta
// (x + 2 delta u there, sdd = u: TOPP-RA's interpolation). The damping term
// d sqrt(x + 2 delta u) by a few fixed-point steps (it is small).
Range There(const ToppPart& p, size_t k, const Axes& limit, double x, double delta) {
  Range r;
  const double sd = std::sqrt(std::max(x, 0.0));
  for (int j = 0; j < 7; ++j) {
    const double a = p.a[k][j] + 2.0 * delta * p.b[k][j];
    const double rest = p.b[k][j] * x + p.c[k][j], d = p.d[k][j];
    if (std::abs(a) <= 1e-9 * limit[j]) {
      if (std::abs(rest + d * sd) > limit[j]) return kNone;
      continue;
    }
    double s1 = sd, s2 = sd, u1 = 0.0, u2 = 0.0;
    for (int i = 0; i < 4; ++i) {
      u1 = (-limit[j] - rest - d * s1) / a;
      u2 = (limit[j] - rest - d * s2) / a;
      s1 = std::sqrt(std::max(0.0, x + 2.0 * delta * u1));
      s2 = std::sqrt(std::max(0.0, x + 2.0 * delta * u2));
    }
    r.lo = std::max(r.lo, std::min(u1, u2));
    r.hi = std::min(r.hi, std::max(u1, u2));
  }
  return r;
}

Range Both(const ToppPart& p, size_t i, const Axes& limit, double x, double delta) {
  const Range a = Here(p, i, limit, x), b = There(p, i + 1, limit, x, delta);
  return {std::max(a.lo, b.lo), std::min(a.hi, b.hi)};
}

Config FromVector(const Eigen::VectorXd& v, double factor) {
  Config c{};
  for (int j = 0; j < 7; ++j) c[j] = v[j] * factor;
  return c;
}

// Part [first, last] of the knots: q'(s) and the coefficients, each end
// read on its own side of a corner the path stops at.
bool PartOf(ArmDynamics& dynamics, const Trajectory& base, const std::vector<double>& knots,
            size_t first, size_t last, const std::string& tool, const std::string& held,
            ToppPart* part, std::string* error) {
  const Config zero{};
  for (size_t m = first; m <= last; ++m) {
    double s = knots[m];
    if (m == first && m > 0) s += 1e-10;
    if (m == last && m + 1 < knots.size()) s -= 1e-10;
    Eigen::VectorXd q, d1, d2;
    base.PathAt(s, &q, &d1, &d2);
    const Config cq = FromVector(q, 1.0), c1 = FromVector(d1, 1.0), c2 = FromVector(d1, 2.0);
    Axes c{}, ta{}, t1{}, t2{};
    if (!dynamics.Inverse(tool, held, cq, zero, zero, &c, error) ||
        !dynamics.Inverse(tool, held, cq, zero, c1, &ta, error) ||
        !dynamics.Inverse(tool, held, cq, c1, FromVector(d2, 1.0), &t1, error) ||
        !dynamics.Inverse(tool, held, cq, c2, FromVector(d2, 4.0), &t2, error)) {
      return false;
    }
    Axes a{}, b{}, d{};
    for (int j = 0; j < 7; ++j) {
      a[j] = ta[j] - c[j];
      b[j] = 0.5 * (t2[j] - 2.0 * t1[j] + c[j]);
      d[j] = t1[j] - b[j] - c[j];
    }
    part->s.push_back(knots[m]);
    part->dq.push_back(c1);
    part->a.push_back(a);
    part->b.push_back(b);
    part->d.push_back(d);
    part->c.push_back(c);
  }
  return true;
}

}  // namespace

bool ToppSolve(const ToppPart& p, const Axes& limit, const Axes& speed, std::vector<double>* x,
               std::string* error) {
  const size_t n = p.s.size();
  if (n < 2) {
    if (error != nullptr) *error = "a part of fewer than two knots";
    return false;
  }
  std::vector<double> top(n, kInf), hi(n, 0.0);
  for (size_t k = 0; k < n; ++k) {
    for (int j = 0; j < 7; ++j) {
      const double q = std::abs(p.dq[k][j]);
      if (q > 1e-12) top[k] = std::min(top[k], (speed[j] / q) * (speed[j] / q));
    }
  }
  // Backward: the largest x at each knot from which the rest can still come to rest.
  for (size_t i = n - 1; i-- > 0;) {
    const double delta = p.s[i + 1] - p.s[i];
    auto ok = [&](double v) {
      const Range r = Both(p, i, limit, v, delta);
      if (r.Empty()) return false;
      return v + 2.0 * delta * r.lo <= hi[i + 1] + 1e-12 && v + 2.0 * delta * r.hi >= -1e-12;
    };
    if (ok(top[i])) {
      hi[i] = top[i];
      continue;
    }
    if (!ok(0.0)) {
      if (error != nullptr) *error = "rest is not controllable at s " + std::to_string(p.s[i]);
      return false;
    }
    double a = 0.0, b = std::isfinite(top[i]) ? top[i] : 1e6;
    for (int it = 0; it < 60 && b - a > 1e-7 * std::max(1.0, b); ++it) {
      const double m = 0.5 * (a + b);
      (ok(m) ? a : b) = m;
    }
    hi[i] = a;
  }
  // Forward: as fast as the limits and the backward pass allow.
  x->assign(n, 0.0);
  for (size_t i = 0; i + 1 < n; ++i) {
    const double delta = p.s[i + 1] - p.s[i];
    const Range r = Both(p, i, limit, (*x)[i], delta);
    double u = std::min(r.hi, (hi[i + 1] - (*x)[i]) / (2.0 * delta));
    if (u < r.lo - 1e-9) u = r.lo;
    (*x)[i + 1] = std::max(0.0, (*x)[i] + 2.0 * delta * u);
  }
  x->back() = 0.0;
  return true;
}

bool ToppTime(ArmDynamics& dynamics, const std::vector<Config>& path, const std::string& tool,
              const std::string& held, const ArmMotion& motion, const PlanFigures& f,
              double limit, std::vector<double>* path_speed, double* duration,
              std::string* error) {
  const std::optional<Trajectory> base = MoveTrajectory(path, motion, f);
  if (!base) {
    if (error != nullptr) *error = "a move that cannot be timed";
    return false;
  }
  std::vector<bool> rest;
  const std::vector<double> knots = base->Knots(kToppLineStep, kToppBlendIntervals, &rest);
  const size_t n = knots.size();
  if (n < 2) {
    if (error != nullptr) *error = "a move without knots";
    return false;
  }
  std::vector<size_t> starts;
  std::vector<ToppPart> parts;
  for (size_t first = 0, k = 1; k < n; ++k) {
    if (!rest[k]) continue;
    parts.emplace_back();
    if (!PartOf(dynamics, *base, knots, first, k, tool, held, &parts.back(), error)) return false;
    starts.push_back(first);
    first = k;
  }
  Axes speed{};
  for (int j = 0; j < 7; ++j) speed[j] = motion.limits.velocity[j];
  double target = limit;
  for (int round = 0; round < 12 && target > 0.3 * limit; ++round) {
    Axes force{};
    for (int j = 0; j < 7; ++j) force[j] = target * dynamics.limits()[j];
    std::vector<double> sd(n, 0.0), x;
    for (size_t p = 0; p < parts.size(); ++p) {
      if (!ToppSolve(parts[p], force, speed, &x, error)) return false;
      for (size_t m = 0; m < x.size(); ++m) {
        const size_t k = starts[p] + m;
        double v = std::floor(std::sqrt(x[m]) * 1e6) / 1e6;  // As the plan file writes it.
        if (rest[k]) v = 0.0;
        else if (v < 1e-6) v = 1e-6;
        sd[k] = v;
      }
    }
    const std::optional<Trajectory> timed = base->WithPathSpeed(knots, sd);
    if (!timed) {
      if (error != nullptr) *error = "a time-optimal profile that cannot be played";
      return false;
    }
    TorqueDemand demand;
    if (!dynamics.AlongMove(*timed, tool, held, &demand, error)) return false;
    if (demand.Worst() <= limit) {
      *path_speed = std::move(sd);
      *duration = timed->duration();
      return true;
    }
    target -= demand.Worst() - limit + 0.001;
  }
  if (error != nullptr) *error = "no time-optimal profile within " + std::to_string(limit);
  return false;
}

}  // namespace cell::layout
