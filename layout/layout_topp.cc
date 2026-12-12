// The time-optimal timing of a move along its own path. See layout/layout_topp.h.

#include "layout/layout_topp.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <optional>

#include <Eigen/Core>

#include "layout/layout_leg_spline.h"
#include "layout/layout_player.h"

namespace cell::layout {

namespace {

constexpr double kInf = std::numeric_limits<double>::infinity();
using Axes = std::array<double, 7>;
using Rows = ToppRow;

struct Range {
  double lo = -kInf, hi = kInf;
  bool Empty() const { return lo > hi; }
};

constexpr Range kNone{kInf, -kInf};

// The path accelerations u that keep every axis within its limit at knot k
// with x = sd^2 there.
Range Here(const ToppPart& p, size_t k, const Rows& limit, double x) {
  Range r;
  const double sd = std::sqrt(std::max(x, 0.0));
  for (int j = 0; j < kToppRows; ++j) {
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
Range There(const ToppPart& p, size_t k, const Rows& limit, double x, double delta) {
  Range r;
  const double sd = std::sqrt(std::max(x, 0.0));
  for (int j = 0; j < kToppRows; ++j) {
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

Range Both(const ToppPart& p, size_t i, const Rows& limit, double x, double delta) {
  const Range a = Here(p, i, limit, x), b = There(p, i + 1, limit, x, delta);
  return {std::max(a.lo, b.lo), std::min(a.hi, b.hi)};
}

Config FromVector(const Eigen::VectorXd& v, double factor) {
  Config c{};
  for (int j = 0; j < 7; ++j) c[j] = v[j] * factor;
  return c;
}

Config c2x(const Config& c) {
  Config out{};
  for (int j = 0; j < 7; ++j) out[j] = c[j] * 2.0;
  return out;
}

// The coefficients of one knot at path position s: q, q'(s) and q''(s) of the
// path there (seven axes), read by inverse dynamics.
bool KnotOf(ArmDynamics& dynamics, double s, const Config& cq, const Config& c1, const Config& c2,
            const Config& c4, const std::string& tool, const std::string& held, ToppPart* part,
            std::string* error) {
  const Config zero{};
  Axes c{}, ta{}, t1{}, t2{};
  if (!dynamics.Inverse(tool, held, cq, zero, zero, &c, error) ||
      !dynamics.Inverse(tool, held, cq, zero, c1, &ta, error) ||
      !dynamics.Inverse(tool, held, cq, c1, c2, &t1, error) ||
      !dynamics.Inverse(tool, held, cq, c2x(c1), c4, &t2, error)) {
    return false;
  }
  Rows a{}, b{}, d{}, g{};
  for (int j = 0; j < 7; ++j) {
    a[j] = ta[j] - c[j];
    b[j] = 0.5 * (t2[j] - 2.0 * t1[j] + c[j]);
    d[j] = t1[j] - b[j] - c[j];
    g[j] = c[j];
  }
  a[7] = c1[6];  // The track's acceleration: q'_7 sdd + q''_7 sd^2.
  b[7] = c2[6];
  part->s.push_back(s);
  part->dq.push_back(c1);
  part->a.push_back(a);
  part->b.push_back(b);
  part->d.push_back(d);
  part->c.push_back(g);
  return true;
}

// Part [first, last] of the knots: q'(s) and the coefficients, each end
// read on its own side of a corner the path stops at.
bool PartOf(ArmDynamics& dynamics, const Trajectory& base, const std::vector<double>& knots,
            size_t first, size_t last, const std::string& tool, const std::string& held,
            ToppPart* part, std::string* error) {
  for (size_t m = first; m <= last; ++m) {
    double s = knots[m];
    if (m == first && m > 0) s += 1e-10;
    if (m == last && m + 1 < knots.size()) s -= 1e-10;
    Eigen::VectorXd q, d1, d2;
    base.PathAt(s, &q, &d1, &d2);
    if (!KnotOf(dynamics, knots[m], FromVector(q, 1.0), FromVector(d1, 1.0), FromVector(d2, 1.0),
                FromVector(d2, 4.0), tool, held, part, error)) {
      return false;
    }
  }
  return true;
}

}  // namespace

bool ToppSmoothPart(const ToppPart& p, const Rows& limit, const Axes& speed, double rise,
                    std::vector<double>* v, std::string* error, const std::vector<double>* top) {
  const size_t n = p.s.size();
  std::vector<double> cap = top != nullptr ? *top : std::vector<double>(n, kInf), x;
  for (int it = 0; it < 30; ++it) {
    if (!ToppSolve(p, limit, speed, &x, error, &cap)) return false;
    *v = ToppSmoothed(p.s, x, rise);
    const std::vector<double>& w = *v;
    bool clean = true;
    for (size_t k = 1; k + 1 < n; ++k) {
      double worst = 0.0, fast = 0.0;
      for (size_t i = k - 1; i <= k; ++i) {  // The intervals on both sides.
        const double u = (w[i + 1] * w[i + 1] - w[i] * w[i]) / (2.0 * (p.s[i + 1] - p.s[i]));
        for (int j = 0; j < kToppRows; ++j) {
          const double tau = p.a[k][j] * u + p.b[k][j] * w[k] * w[k] + p.d[k][j] * w[k] + p.c[k][j];
          worst = std::max(worst, std::abs(tau) / limit[j]);
        }
      }
      for (int j = 0; j < 7; ++j) fast = std::max(fast, std::abs(p.dq[k][j]) * w[k] / speed[j]);
      if (worst <= 1.0 + 1e-3 && fast <= 1.0 + 1e-6) continue;
      // Held lower over the stretch the average reaches (rise at this speed, each side).
      clean = false;
      const double f =
          0.97 * std::min(worst > 1.0 ? 1.0 / worst : 1.0, fast > 1.0 ? 1.0 / fast : 1.0);
      const double held = (w[k] * f) * (w[k] * f), reach = w[k] * rise;
      for (size_t m = 0; m < n; ++m) {
        if (std::abs(p.s[m] - p.s[k]) <= reach) cap[m] = std::min(cap[m], held);
      }
    }
    if (clean) return true;
  }
  return true;  // ToppTime's reading decides.
}

std::vector<double> ToppSmoothed(const std::vector<double>& s, const std::vector<double>& x,
                                 double rise) {
  const size_t n = s.size();
  std::vector<double> v(n, 0.0), t(n, 0.0);
  for (size_t k = 0; k < n; ++k) v[k] = std::sqrt(std::max(0.0, x[k]));
  for (size_t k = 0; k + 1 < n; ++k)
    t[k + 1] = t[k] + 2.0 * (s[k + 1] - s[k]) / std::max(v[k] + v[k + 1], 1e-300);
  if (!(rise > 0.0) || n < 3) return v;
  // s(t) of the profile: speed v[k] at t[k], acceleration constant between.
  size_t at = 0;
  auto pos = [&](double tt) {
    if (tt <= 0.0) return s.front();
    if (tt >= t.back()) return s.back();
    while (at > 0 && t[at] > tt) --at;
    while (at + 2 < n && t[at + 1] <= tt) ++at;
    const double d = tt - t[at], dt = t[at + 1] - t[at];
    const double u = dt > 0.0 ? (v[at + 1] - v[at]) / dt : 0.0;
    return std::min(s[at + 1], s[at] + v[at] * d + 0.5 * u * d * d);
  };
  // The box average of s(t) over the last `rise` seconds: speed (s(t) - s(t - rise)) / rise,
  // position its running integral (trapezoids of kSmoothStep), rest to rest, rise longer.
  constexpr double kSmoothStep = 2e-4;  // s
  const int lag = std::max(1, static_cast<int>(std::lround(rise / kSmoothStep)));
  const double h = rise / lag;
  const int steps = static_cast<int>(std::ceil(t.back() / h)) + lag;
  std::vector<double> raw(static_cast<size_t>(steps) + 1), sf(raw.size()), vf(raw.size());
  for (int i = 0; i <= steps; ++i) raw[i] = pos(i * h);
  double integral = 0.0;  // of s over [i h - rise, i h]
  for (int i = 0; i <= steps; ++i) {
    const double back = i >= lag ? raw[i - lag] : s.front();
    if (i > 0) {
      const double back0 = i - 1 >= lag ? raw[i - 1 - lag] : s.front();
      integral += 0.5 * h * ((raw[i] + raw[i - 1]) - (back + back0));
    }
    sf[i] = s.front() + integral / rise;
    vf[i] = (raw[i] - back) / rise;
  }
  // The smoothed profile's speed where it passes each knot.
  std::vector<double> out(n, 0.0);
  int i = 0;
  for (size_t k = 1; k + 1 < n; ++k) {
    while (i + 1 < steps && sf[i + 1] < s[k]) ++i;
    const double span = sf[i + 1] - sf[i];
    const double a = span > 0.0 ? std::clamp((s[k] - sf[i]) / span, 0.0, 1.0) : 0.0;
    out[k] = vf[i] + a * (vf[i + 1] - vf[i]);
  }
  return out;
}

bool ToppSolve(const ToppPart& p, const Rows& limit, const Axes& speed, std::vector<double>* x,
               std::string* error, const std::vector<double>* cap) {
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
    if (cap != nullptr) top[k] = std::min(top[k], (*cap)[k]);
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
              const std::string& held, const ArmMotion& motion, const PlanFigures& f, double limit,
              std::vector<double>* path_speed, double* duration, std::string* error) {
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
    Rows force{};
    for (int j = 0; j < 7; ++j) force[j] = target * dynamics.limits()[j];
    force[7] = motion.limits.acceleration[6];
    force[8] = 1.0;  // A leg's row; zero on a move.
    std::vector<double> sd(n, 0.0);
    for (size_t p = 0; p < parts.size(); ++p) {
      std::vector<double> smooth;
      if (!ToppSmoothPart(parts[p], force, speed, f.jerk_rise_s, &smooth, error)) return false;
      for (size_t m = 0; m < smooth.size(); ++m) {
        const size_t k = starts[p] + m;
        double v = std::floor(smooth[m] * 1e6) / 1e6;  // As the plan file writes it.
        if (rest[k])
          v = 0.0;
        else if (v < 1e-6)
          v = 1e-6;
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

bool LegToppTime(ArmDynamics& dynamics, const std::vector<Config>& path, double length_m,
                 double cap_speed, double cap_accel, bool retreat, const std::string& tool,
                 const std::string& held, const ArmMotion& motion, const PlanFigures& f,
                 double limit, std::vector<double>* path_speed, double* duration,
                 std::string* error) {
  const LegSpline spline(path);
  if (!(length_m > 0.0) || spline.knots().size() < 2 || !(cap_speed > 0.0) || !(cap_accel > 0.0)) {
    if (error != nullptr) *error = "a leg of no length";
    return false;
  }
  const int n = kLegToppIntervals;
  ToppPart part;
  for (int k = 0; k <= n; ++k) {
    const double s = static_cast<double>(k) / n;
    Config q{}, d1{}, d2{}, d4{};
    spline.Derivatives(s, &q, &d1, &d2);
    for (int j = 0; j < 7; ++j) d4[j] = 4.0 * d2[j];
    if (!KnotOf(dynamics, s, q, d1, d2, d4, tool, held, &part, error)) return false;
    part.a.back()[8] = length_m;  // The working point's acceleration: length_m sdd.
  }
  const std::vector<double> top(static_cast<size_t>(n) + 1,
                                (cap_speed / length_m) * (cap_speed / length_m));
  Axes speed{};
  for (int j = 0; j < 7; ++j) speed[j] = motion.limits.velocity[j];
  Segment leg;
  leg.kind = retreat ? "retreat" : "approach";
  leg.tool = tool;
  leg.held = held;
  leg.path = path;
  double target = limit;
  for (int round = 0; round < 12 && target > 0.3 * limit; ++round) {
    Rows force{};
    for (int j = 0; j < 7; ++j) force[j] = target * dynamics.limits()[j];
    force[7] = motion.limits.acceleration[6];
    force[8] = cap_accel;
    std::vector<double> smooth;
    if (!ToppSmoothPart(part, force, speed, kLegToppRiseS, &smooth, error, &top)) return false;
    std::vector<double> sd(smooth.size(), 0.0);
    for (size_t k = 1; k + 1 < smooth.size(); ++k) {
      sd[k] = std::max(1e-6, std::floor(smooth[k] * 1e6) / 1e6);  // As the plan file writes it.
    }
    leg.path_speed = sd;
    leg.t0 = 0.0;
    leg.t1 = LegToppDuration(sd);
    if (!(leg.t1 > 0.0)) {
      if (error != nullptr) *error = "a time-optimal leg that cannot be played";
      return false;
    }
    TorqueDemand demand;
    if (!dynamics.AlongSegment(leg, motion, f, &demand, error)) return false;
    if (demand.Worst() <= limit) {
      *path_speed = std::move(sd);
      *duration = leg.t1;
      return true;
    }
    target -= demand.Worst() - limit + 0.001;
  }
  if (error != nullptr) *error = "no time-optimal leg within " + std::to_string(limit);
  return false;
}

}  // namespace cell::layout
