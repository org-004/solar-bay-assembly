// The parallel-park entry's plan (runs 161, 162); see entry_path.h. A port
// of entry162.py's design_S, sample, time_param, mast_profile and its ZV on
// the along mode, at the choices its optimiser made at 90 deg/s.
#include "field_placement/entry_path.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

#include "field_placement/rover_machine.h"

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr double kSample = 0.005;  // m between the path's samples (162: 0.01)

struct Piece {
  bool ramp;
  double d0, d1, length;  // steering at its start and end (rad), m
};

// A piece's local transform (forward, left, heading change), 162's ramp_tf
// and arc_tf (a ramp in 60 midpoint steps).
std::array<double, 3> Transform(const Piece& p, double wheelbase) {
  if (p.length <= 0) return {0, 0, 0};
  const int n = p.ramp ? 60 : 1;
  if (!p.ramp) {
    const double k = 2 * std::tan(p.d0) / wheelbase, l = p.length;
    if (std::abs(k) < 1e-12) return {l, 0, 0};
    return {std::sin(k * l) / k, (1 - std::cos(k * l)) / k, k * l};
  }
  double f = 0, side = 0, psi = 0;
  const double ds = p.length / n;
  for (int i = 0; i < n; ++i) {
    const double d = p.d0 + (p.d1 - p.d0) * (i + 0.5) / n;
    const double k = 2 * std::tan(d) / wheelbase;
    const double pm = psi + k * ds / 2;
    f += std::cos(pm) * ds;
    side += std::sin(pm) * ds;
    psi += k * ds;
  }
  return {f, side, psi};
}

// 162's compose: (x, y, psi) in its frame, psi + toward -x.
std::array<double, 3> Compose(std::array<double, 3> st, std::array<double, 3> tf) {
  const double p = st[2];
  return {st[0] - tf[0] * std::sin(p) - tf[1] * std::cos(p),
          st[1] + tf[0] * std::cos(p) - tf[1] * std::sin(p), p + tf[2]};
}

}  // namespace

EntryFigures DesignEntryFigures() {
  const RoverMachine& r = Rover();
  EntryFigures f;
  f.wheelbase = r.wheelbase;
  f.steering_lock = r.steering_lock;
  f.steering_rate = r.steering_rate;
  f.speed = r.speed_travel;
  f.accel = r.accel_travel;
  f.mast_speed = kSlowMastSpeed;
  f.mast_accel = kSlowMastAccel;
  return f;
}

EntryPlan::EntryPlan(const EntryFigures& figures, double heading, int direction)
    : f_(figures), heading_(heading), dir_(direction < 0 ? -1.0 : 1.0) {
  // 162's R2 at 90 deg/s: the peak steer at the lock, the ramps driven at the field speed.
  delta_p_ = f_.steering_lock;
  const double k = f_.steering_rate / f_.speed;  // rad of steer per m on a ramp
  const double ramp = delta_p_ / k, reversal = 2 * delta_p_ / k;
  const double kp = 2 * std::tan(delta_p_) / f_.wheelbase;
  // design_S: the second arc's length keeps the end in line; the first's
  // (bisection) makes the S cover the start offset.
  auto pieces = [&](double s1) {
    const Piece r1{true, 0, delta_p_, ramp}, rm{true, delta_p_, -delta_p_, reversal},
        r3{true, -delta_p_, 0, ramp};
    const double dpsi = Transform(r1, f_.wheelbase)[2] + Transform(rm, f_.wheelbase)[2] +
                        Transform(r3, f_.wheelbase)[2];
    const double s2 = s1 + dpsi / kp;
    return std::vector<Piece>{
        r1, {false, delta_p_, delta_p_, s1}, rm, {false, -delta_p_, -delta_p_, s2}, r3};
  };
  auto end_x = [&](double s1) {
    std::array<double, 3> st{f_.start_offset, 0, 0};
    for (const Piece& p : pieces(s1)) st = Compose(st, Transform(p, f_.wheelbase));
    return st[0];
  };
  double lo = 0, hi = 20;
  for (int i = 0; i < 60; ++i) (end_x(0.5 * (lo + hi)) > 0 ? lo : hi) = 0.5 * (lo + hi);
  // sample: midpoint steps of kSample, the steering's slope kept for the rate limit.
  std::vector<double> x162, y162, psi162, slope;
  double x = f_.start_offset, y = 0, psi = 0, s = 0;
  for (const Piece& p : pieces(0.5 * (lo + hi))) {
    const int n = std::max(1, static_cast<int>(std::ceil(p.length / kSample)));
    const double h = p.length / n;
    for (int i = 0; i < n; ++i) {
      const double d = p.d0 + (p.d1 - p.d0) * (i + 0.5) / n;
      const double kap = 2 * std::tan(d) / f_.wheelbase;
      s_.push_back(s);
      x162.push_back(x);
      y162.push_back(y);
      psi162.push_back(psi);
      kappa_.push_back(kap);
      slope.push_back(p.ramp ? k : 0);
      const double pm = psi + kap * h / 2;
      x -= h * std::sin(pm);
      y += h * std::cos(pm);
      psi += kap * h;
      s += h;
    }
  }
  s_.push_back(s);
  x162.push_back(x);
  y162.push_back(y);
  psi162.push_back(psi);
  kappa_.push_back(0);
  slope.push_back(0);
  const double xe = x, ye = y;
  const double c = std::cos(heading_), sn = std::sin(heading_);
  for (size_t i = 0; i < s_.size(); ++i) {
    const double x_row = x162[i] - xe,
                 y_row = -dir_ * (y162[i] - ye);  // task 418: mirrored when dir_ < 0
    x_.push_back(c * x_row + sn * y_row);  // the row's frame turned back by the heading error
    y_.push_back(-sn * x_row + c * y_row);
    yaw_.push_back(-dir_ * psi162[i]);
  }
  // time_param: the field speed, the steering rate on the ramps, tip's
  // lateral acceleration; a limit holds over its whole interval; at rest at
  // both ends; forward and backward passes at the field's acceleration.
  const size_t n = s_.size();
  std::vector<double> lim(n);
  for (size_t i = 0; i < n; ++i) {
    double v = f_.speed;
    if (slope[i] > 0) v = std::min(v, f_.steering_rate / slope[i]);
    if (std::abs(kappa_[i]) > 1e-9)
      v = std::min(v, std::sqrt(f_.lateral_accel / std::abs(kappa_[i])));
    lim[i] = v;
  }
  for (size_t i = n - 1; i > 0; --i) lim[i] = std::min(lim[i], lim[i - 1]);
  lim[0] = lim[n - 1] = 0;
  vs_ = lim;
  for (size_t i = 1; i < n; ++i)
    vs_[i] =
        std::min(vs_[i], std::sqrt(vs_[i - 1] * vs_[i - 1] + 2 * f_.accel * (s_[i] - s_[i - 1])));
  for (size_t i = n - 1; i-- > 0;)
    vs_[i] =
        std::min(vs_[i], std::sqrt(vs_[i + 1] * vs_[i + 1] + 2 * f_.accel * (s_[i + 1] - s_[i])));
  ts_.assign(n, 0);
  for (size_t i = 1; i < n; ++i) {
    const double v = vs_[i] + vs_[i - 1];
    ts_[i] = ts_[i - 1] + (v > 1e-9 ? 2 * (s_[i] - s_[i - 1]) / v : 0);
  }
  t_drive_ = ts_.back();
  // 162's ZV on the along mode (half its undamped period, amplitudes 1/(1+K), K/(1+K)).
  const double z = f_.along_zeta;
  const double kz = std::exp(-z * kPi / std::sqrt(1 - z * z));
  zv_delay_ = 0.5 / f_.along_hz;
  zv_a1_ = 1 / (1 + kz);
  // mast_profile: a trapezoid from the raise to the hand-over's, ending with the unshaped drive.
  const double travel = f_.raise - f_.handover_rise;
  double ta = f_.mast_speed / f_.mast_accel, tc = 0;
  if (f_.mast_accel * ta * ta >= travel)
    ta = std::sqrt(travel / f_.mast_accel);
  else
    tc = (travel - f_.mast_accel * ta * ta) / f_.mast_speed;
  lower_s_ = 2 * ta + tc;
  t_lower_ = std::max(0.0, t_drive_ - lower_s_ - f_.lower_lead);
  t_end_ = std::max(t_drive_ + zv_delay_, t_lower_ + lower_s_);
}

EntryPose EntryPlan::PoseAt(double s) const {
  s = std::clamp(s, 0.0, s_.back());
  const size_t i =
      std::min<size_t>(std::upper_bound(s_.begin(), s_.end(), s) - s_.begin(), s_.size() - 1);
  const size_t a = i == 0 ? 0 : i - 1, b = std::max<size_t>(i, 1);
  const double l = s_[b] - s_[a], u = l > 0 ? (s - s_[a]) / l : 0;
  EntryPose p;
  p.x = x_[a] + u * (x_[b] - x_[a]);
  p.y = y_[a] + u * (y_[b] - y_[a]);
  p.yaw = yaw_[a] + u * (yaw_[b] - yaw_[a]);
  // 162: dx = -sin(psi) ds, dy = cos(psi) ds; scene x = x, y = -y, yaw = -psi;
  // the positions turned back by the heading error.
  p.dx = dir_ * std::sin(p.yaw - heading_);
  p.dy = -dir_ * std::cos(p.yaw - heading_);
  p.curvature = kappa_[a];
  p.dyaw = -dir_ * p.curvature;
  return p;
}

double EntryPlan::PathAtY(double y) const {
  // Task 418: in the mirrored path's own sense (dir_ y falls with the index).
  if (dir_ * y >= dir_ * y_.front()) return 0;
  if (dir_ * y <= dir_ * y_.back()) return s_.back();
  size_t lo = 0, hi = y_.size() - 1;
  while (hi - lo > 1) {
    const size_t mid = (lo + hi) / 2;
    (dir_ * y_[mid] > dir_ * y ? lo : hi) = mid;
  }
  const double u = (y_[lo] - y) / (y_[lo] - y_[hi]);
  return s_[lo] + u * (s_[hi] - s_[lo]);
}

double EntryPlan::Unshaped(double t) const {
  if (t <= 0) return 0;
  if (t >= t_drive_) return s_.back();
  const size_t i = std::upper_bound(ts_.begin(), ts_.end(), t) - ts_.begin() - 1;
  const double dt = ts_[i + 1] - ts_[i], tau = t - ts_[i];
  if (dt <= 0) return s_[i + 1];
  const double a = (vs_[i + 1] - vs_[i]) / dt;
  return s_[i] + vs_[i] * tau + 0.5 * a * tau * tau;
}

double EntryPlan::PathAt(double t) const {
  return zv_a1_ * Unshaped(t) + (1 - zv_a1_) * Unshaped(t - zv_delay_);
}

double EntryPlan::SpeedAt(double t) const {
  const double h = 1e-4;
  return (PathAt(t + h) - PathAt(t - h)) / (2 * h);
}

double EntryPlan::RiseAt(double t) const {
  const double travel = f_.raise - f_.handover_rise, tau = t - t_lower_;
  if (tau <= 0) return travel;
  if (tau >= lower_s_) return 0;
  double ta = f_.mast_speed / f_.mast_accel, tc = 0;
  if (f_.mast_accel * ta * ta >= travel)
    ta = std::sqrt(travel / f_.mast_accel);
  else
    tc = (travel - f_.mast_accel * ta * ta) / f_.mast_speed;
  const double vp = f_.mast_accel * ta;
  double d;
  if (tau < ta)
    d = 0.5 * f_.mast_accel * tau * tau;
  else if (tau < ta + tc)
    d = 0.5 * f_.mast_accel * ta * ta + vp * (tau - ta);
  else
    d = travel - 0.5 * f_.mast_accel * (lower_s_ - tau) * (lower_s_ - tau);
  return travel - d;
}

}  // namespace cell::field_placement
