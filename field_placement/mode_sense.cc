// The rover's modes from its inclinometer after a release; see mode_sense.h.
#include "field_placement/mode_sense.h"

#include <algorithm>
#include <cmath>

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr int kAverage = 20;  // samples of 0.5 ms to one of 10 ms

// Least squares of x on the columns (1, e cos, e sin): the residual's sum of
// squares, and the amplitude.
double Residual(const std::vector<double>& t, const std::vector<double>& x, double w, double s,
                double* amp) {
  double m[3][3] = {}, r[3] = {};
  for (size_t i = 0; i < t.size(); ++i) {
    const double e = std::exp(-s * t[i]);
    const double c[3] = {1.0, e * std::cos(w * t[i]), e * std::sin(w * t[i])};
    for (int j = 0; j < 3; ++j) {
      r[j] += c[j] * x[i];
      for (int k = 0; k < 3; ++k) m[j][k] += c[j] * c[k];
    }
  }
  // Gaussian elimination, 3 x 3.
  double a[3][4];
  for (int j = 0; j < 3; ++j) {
    for (int k = 0; k < 3; ++k) a[j][k] = m[j][k];
    a[j][3] = r[j];
  }
  for (int p = 0; p < 3; ++p) {
    int best = p;
    for (int j = p + 1; j < 3; ++j)
      if (std::abs(a[j][p]) > std::abs(a[best][p])) best = j;
    for (int k = 0; k < 4; ++k) std::swap(a[p][k], a[best][k]);
    if (std::abs(a[p][p]) < 1e-30) return 1e300;
    for (int j = p + 1; j < 3; ++j) {
      const double f = a[j][p] / a[p][p];
      for (int k = p; k < 4; ++k) a[j][k] -= f * a[p][k];
    }
  }
  double p[3];
  for (int j = 2; j >= 0; --j) {
    double v = a[j][3];
    for (int k = j + 1; k < 3; ++k) v -= a[j][k] * p[k];
    p[j] = v / a[j][j];
  }
  double sum = 0;
  for (size_t i = 0; i < t.size(); ++i) {
    const double e = std::exp(-s * t[i]);
    const double d = p[0] + p[1] * e * std::cos(w * t[i]) + p[2] * e * std::sin(w * t[i]) - x[i];
    sum += d * d;
  }
  *amp = std::hypot(p[1], p[2]);
  return sum;
}

// Piecewise linear position of f among the model's three figures (0, 1, 2).
double Place(double f, const double (&at)[3]) {
  if (f <= at[1]) return (f - at[0]) / (at[1] - at[0]);
  return 1.0 + (f - at[1]) / (at[2] - at[1]);
}

}  // namespace

RingDown FitRingDown(const std::vector<double>& t, const std::vector<double>& x, double lo_hz,
                     double hi_hz) {
  RingDown out;
  if (t.size() < 20) return out;
  std::vector<double> tt(t.size());
  for (size_t i = 0; i < t.size(); ++i) tt[i] = t[i] - t[0];
  double best = 1e300;
  for (double hz = lo_hz; hz <= hi_hz + 1e-9; hz += 0.005) {
    const double w = 2 * kPi * hz;
    for (int k = 1; k <= 30; ++k) {
      const double zeta = 0.01 * k;
      double amp = 0;
      const double r = Residual(tt, x, w, zeta * w, &amp);
      if (r < best) {
        best = r;
        out = {true, hz, zeta, amp};
      }
    }
  }
  return out;
}

void ModeSense::Add(double since_release, double roll, double pitch) {
  sum_t_ += since_release;
  sum_roll_ += roll;
  sum_pitch_ += pitch;
  if (++n_ < kAverage) return;
  t_.push_back(sum_t_ / n_);
  roll_.push_back(sum_roll_ / n_);
  pitch_.push_back(sum_pitch_ / n_);
  sum_t_ = sum_roll_ = sum_pitch_ = 0;
  n_ = 0;
}

SiteSense ModeSense::Sense() const {
  std::vector<double> t, roll, pitch;
  for (size_t i = 0; i < t_.size(); ++i)
    if (t_[i] >= kSenseFrom && t_[i] <= kSenseTo) {
      t.push_back(t_[i]);
      roll.push_back(roll_[i]);
      pitch.push_back(pitch_[i]);
    }
  SiteSense s;
  s.roll = FitRingDown(t, roll, kRollBand[0], kRollBand[1]);
  s.pitch = FitRingDown(t, pitch, kPitchBand[0], kPitchBand[1]);
  s.known = s.roll.found && s.pitch.found;
  return s;
}

double SiteIndex(const SiteSense& sense) {
  return std::clamp(Place(sense.pitch.hz, kUnladenPitchHz), 0.0, 2.0);
}

double SitePlace(const SiteSense& sense) { return Place(sense.pitch.hz, kUnladenPitchHz); }

bool SiteTrusted(const SiteSense& sense) {
  const double place = SitePlace(sense);
  return sense.known && sense.pitch.found && place >= -kPlaceBand && place <= 2.0 + kPlaceBand;
}

}  // namespace cell::field_placement
