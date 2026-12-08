// Task 306: P3's and P5's settle check as a bound on what still rings.
//
// The check (placement_control.cc, SettledSplit) passes when the sensed neck's
// range over a window is within a limit. A mode of frequency f ringing at
// amplitude A shows, over a window of w <= 1 / (2 f), a range of at least
// A (1 - cos(pi f w)) (the window centred on a peak); so a range within
// 2 tol (1 - cos(pi f w)) bounds A within 2 tol whatever the window, the bound
// the half-period window with a range of 2 tol gave before (run 127, task 178).
// f is the slowest mode the check watches: the slowest of the site's sensed
// shapers' across, along and overhangs' modes, for the height as well as
// across (the 9-module bay's pitch ring the entry leaves, about 2.2 Hz at 300
// kN/m, is slower than its table's overhangs), so the bound reads no truth.
#ifndef FIELD_PLACEMENT_SETTLE_BOUND_H_
#define FIELD_PLACEMENT_SETTLE_BOUND_H_

#include <algorithm>
#include <cmath>

namespace cell::field_placement {

// The range (m) a window of `window` s may show for a mode of `hz` to be
// within 2 `tol` (m); a window of half the period or more: 2 tol.
inline double SettleRange(double window, double hz, double tol) {
  constexpr double kPi = 3.14159265358979323846;
  return 2 * tol * (1 - std::cos(kPi * std::min(0.5, window * hz)));
}

// The sensed neck's across (x) and height (z) ranges over the frames stamped
// from `from_x` and from `from_z` on, each within its limit (m).
template <class Frames>
bool RangesWithin(const Frames& frames, double from_x, double from_z, double lim_x, double lim_z) {
  double lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9};
  for (const auto& f : frames) {
    if (f.stamp >= from_x) lo[0] = std::min(lo[0], f.neck.x), hi[0] = std::max(hi[0], f.neck.x);
    if (f.stamp >= from_z) lo[1] = std::min(lo[1], f.neck.z), hi[1] = std::max(hi[1], f.neck.z);
  }
  return hi[0] - lo[0] <= lim_x && hi[1] - lo[1] <= lim_z;
}

// The least-squares slope (m/s) of the sensed neck's along position (y) over
// the frames stamped from `from` on; 0 with fewer than three.
template <class Frames>
double AlongSlope(const Frames& frames, double from) {
  double n = 0, st = 0, sy = 0, stt = 0, sty = 0;
  for (const auto& f : frames) {
    if (f.stamp < from) continue;
    const double t = f.stamp - from;
    n += 1, st += t, sy += f.neck.y, stt += t * t, sty += t * f.neck.y;
  }
  const double d = n * stt - st * st;
  return n < 3 || d <= 0 ? 0.0 : (n * sty - st * sy) / d;
}

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SETTLE_BOUND_H_
