// Task 388: P1's snapshot taken in the entry's settle and corrected for the
// bay's motion from the grip's inertial unit (`--p1-imu`).
//
// Task 253 (`p1_in_settle`) let the camera capture back to back from the end
// of the entry's motion and started P2 at the hand-over from the latest
// capture over by then. Uncorrected, that capture saw the bay where it was
// at the capture's middle, up to 0.45 s before the hand-over, while the bay
// still rang (the 9's pitch ring, 2.17 Hz, 2.57 mm at the plain end; the 8's
// roll): task 311 struck the neck's tip with it three times.
//
// Here the same unit that bounds the hand-over (entry_sway.h, on the cradle's
// jaw: in the scene on the bay at the grip, the masts' midpoint) integrates
// its sensed rates (noise and bias as SwayDamper reads them) into the bay's
// turn since every control step, and the snapshot is moved from the capture's
// middle to the hand-over: the bay turned by R about the grip, so a point the
// camera saw at p in the end face's frame (the end face at l from the grip,
// along the bay) is at R^T (l + p) - l, and the neck's rotation R^T Q. The
// saddle in the far point's frame the same, with the far point's reach. The
// reaches are the controller's own (the bay it carries: EndY, FarY).
// The grip's own shift along the bay is the rover's surge on its tyres (at
// 2.3-3.4 Hz, up to +-2 mm in the settle: uncorrected, it put the end 0.9 mm
// past the neck's tip in P3, 2,293 N, 9 @ 500 draw 52): taken out from the
// unit's specific force along as one mode at the surge the controller's
// shapers take (AlongFromRest). Across and vertical shifts of the grip are
// not corrected (0.1-0.5 mm in task 388's screening; the yaw and the pitch
// that move the ends most are).
// Nothing of the scene's truth is read; no per-type or per-tyre constant.
#ifndef FIELD_PLACEMENT_P1_IMU_H_
#define FIELD_PLACEMENT_P1_IMU_H_

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <deque>
#include <random>
#include <utility>
#include <vector>

#include "core/portable_random.h"
#include "field_placement/joint_model.h"
#include "field_placement/placement_math.h"

namespace cell::field_placement {

// The bay's attitude from the unit's rates and its specific force along it,
// one entry a control step, the last kImuKeep seconds kept.
class ImuTrack {
 public:
  static constexpr double kImuKeep = 3.0;  // s: longer than any capture's reach back
  // `t`: the step's end (the rates are integrated over it; the force is read at its start).
  void Step(double t, const std::array<double, 3>& rate, double along, double dt) {
    const Vec3 w{rate[0] * dt, rate[1] * dt, rate[2] * dt};
    const double a = std::sqrt(w.x * w.x + w.y * w.y + w.z * w.z);
    const Mat3 k{{{0, -w.z, w.y}, {w.z, 0, -w.x}, {-w.y, w.x, 0}}};
    const double s = a > 1e-12 ? std::sin(a) / a : 1.0,
                 c = a > 1e-12 ? (1 - std::cos(a)) / (a * a) : 0.5;
    const Mat3 k2 = k * k;
    Mat3 e = Identity();
    for (int i = 0; i < 3; ++i)
      for (int j = 0; j < 3; ++j) e[i][j] += s * k[i][j] + c * k2[i][j];
    if (track_.empty()) track_.push_back({t - dt, att_, along, t - dt});  // the start, unturned
    att_ = att_ * e;  // the grip's frame now in its frame at the first step
    track_.push_back({t, att_, along, t - dt});
    while (!track_.empty() && track_.front().t < t - kImuKeep) track_.pop_front();
  }
  // The bay's turn from `from` to the last step, in the grip's frame at `from`.
  Mat3 TurnSince(double from) const {
    if (track_.empty()) return Identity();
    const Mat3* at = &track_.front().att;
    for (const Entry& e : track_)
      if (e.t <= from + 1e-9) at = &e.att;
    return Transpose(*at) * track_.back().att;
  }
  // The grip's displacement along the bay at `at` from where it rests (m), as
  // one mode of `hz` (the slowest along mode the controller's shapers take:
  // the rover's surge on its tyres) gives it from the specific force along:
  // x - rest = -(f - f_rest) / omega^2. f: the mean over 20 ms about `at`;
  // f_rest (gravity's share along the bay's tilt): the mean over the most
  // whole periods of `hz` before the last step and after `from` (one at least).
  double AlongFromRest(double at, double from, double hz) const {
    if (track_.empty() || hz <= 0) return 0;
    const double period = 1.0 / hz, end = track_.back().read;
    const double whole = std::max(1.0, std::floor((end - from) / period)) * period;
    double f = 0, rest = 0;
    int n = 0, m = 0;
    for (const Entry& e : track_) {
      if (std::abs(e.read - at) <= 0.010 + 1e-9) f += e.along, ++n;
      if (e.read > end - whole - 1e-9) rest += e.along, ++m;
    }
    if (n == 0 || m == 0) return 0;
    const double omega = 2 * 3.14159265358979323846 * hz;
    return -(f / n - rest / m) / (omega * omega);
  }

 private:
  struct Entry {
    double t;
    Mat3 att;
    double along, read;
  };
  Mat3 att_ = Identity();
  std::deque<Entry> track_;
};

// The camera's captures back to back from the entry's motion's end (task
// 253), each the scene's view at its middle (the harness's truth, as P1's
// snapshot always was: placement_run.cc's `snapshot` adds its noise).
struct SettleCapture {
  double mid = 0, end = 0;
  double neck[3] = {}, quat[4] = {}, seat[3] = {};
};
class SettleCaptures {
 public:
  SettleCaptures(bool on, double motion_end, double capture)
      : on_(on), from_(motion_end), capture_(capture) {}
  bool on() const { return on_; }
  // Every physics step of the entry: a capture's view at its middle.
  void Step(double time, const double* neck, const double* quat, const double* seat) {
    const double mid = from_ + capture_ * (static_cast<double>(caps_.size()) + 0.5);
    if (!on_ || time < mid - 1e-9) return;
    SettleCapture c;
    c.mid = time;
    c.end = mid + capture_ / 2;
    for (int k = 0; k < 3; ++k) c.neck[k] = neck[k], c.seat[k] = seat[k];
    for (int k = 0; k < 4; ++k) c.quat[k] = quat[k];
    caps_.push_back(c);
  }
  // The latest capture over by `at` (the hand-over), else the one under way.
  const SettleCapture* Pick(double at) const {
    const SettleCapture* use = nullptr;
    for (const SettleCapture& c : caps_)
      if (c.end <= at + 1e-9 || use == nullptr) use = &c;
    return use;
  }

 private:
  bool on_;
  double from_, capture_;
  std::vector<SettleCapture> caps_;
};

// The snapshot (neck in the end face's frame, its rotation; the saddle's
// seat in the far point's frame) moved by the bay's turn `r` about the grip
// and the grip's shift by `along` it (m, along the grip's y: where the grip
// was at the capture from where it is moved to); `end_y`, `far_y` the end
// face's and the far point's reach along the bay.
inline void MoveSnapshot(const Mat3& r, double along, double end_y, double far_y, Vec3* neck,
                         Mat3* neck_rot, Vec3* saddle) {
  const Mat3 back = Transpose(r);
  const Vec3 e{0, end_y, 0}, f{0, far_y, 0}, s{0, along, 0};
  *neck = back * (e + *neck) - e + s;
  *neck_rot = back * *neck_rot;
  *saddle = back * (f + *saddle) - f + s;
}

// Task 388: the surge damper's bias (placement_control.cc: the body's force
// along the rover at rest, a slope's share) was P1's mean over its 0.30 s;
// with P1 at 0 s it came from one sample of a ringing bay and the drive's
// hold drifted 2 mm (9 @ 150 draw 56: the end 0.46 mm short of the neck's
// tip at P4, not 3). Here the same mean from the same sensors (the drive's
// force and encoder, the masts' load cell; 5 N each), over the entry's last
// `window` (s) before the hand-over, after its motion: as many samples as P1
// took, or those the settle gave, P1's own then added to them.
class SurgeBias {
 public:
  SurgeBias(double window, double sigma, std::uint32_t seed)
      : window_(window), sigma_(sigma), rng_(seed) {}
  // Every control step of the entry: `wheel_mass` the drive's wheels' (kg).
  void Step(double t, double drive_force, double drive_v, double along_force, double wheel_mass,
            double dt) {
    const double a_w = set_ ? (drive_v - v_prev_) / dt : 0.0;
    v_prev_ = drive_v;
    set_ = true;
    body_.push_back({t, drive_force + sigma_ * unit_(rng_) - wheel_mass * a_w -
                            (along_force + sigma_ * unit_(rng_))});
    while (body_.front().first < t - window_) body_.pop_front();
  }
  double Mean() const {
    double sum = 0;
    for (const auto& [t, b] : body_) sum += b;
    return body_.empty() ? 0.0 : sum / static_cast<double>(body_.size());
  }
  int Count() const { return static_cast<int>(body_.size()); }

 private:
  double window_, sigma_, v_prev_ = 0;
  bool set_ = false;
  std::deque<std::pair<double, double>> body_;
  std::mt19937 rng_;
  NormalDraw unit_{0.0, 1.0};
};

// Task 388 (R2): P1's snapshot's error as P4 finds it in the scene's truth
// (`neck`, `quat`: the neck in the end face's frame at P4's start), less what
// P2 aimed at (task 305's engage offset): z (mm), pitch (mrad), across (mm);
// and the neck's tip from the end face along the end's axis (mm, P2 aims 3).
inline std::array<double, 4> AimError(const double* neck, const double* quat, double pitch_offset) {
  const Mat3 r = FromQuat({quat[0], quat[1], quat[2], quat[3]});
  return {1e3 * (neck[2] + kNeckLength / 2 * std::sin(pitch_offset)),
          1e3 * (std::atan2(r[2][1], r[1][1]) + pitch_offset), 1e3 * neck[0], -1e3 * neck[1]};
}

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_P1_IMU_H_
