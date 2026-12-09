// The placement controller; see placement_control.h.
#include "field_placement/placement_control.h"

#include "field_placement/engage_offset.h"
#include "field_placement/joint_model.h"
#include "field_placement/rover_machine.h"
#include "field_placement/turn_limits.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <string>

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846, kDeg = kPi / 180.0;
// Task 181: the end face and the far point in the bay's frame (the masts' midpoint): -L/2 and L/2 - 0.5 m, 9 modules.
double EndY(const BayFigures& bay) { return -bay.SpanCentre(); }
double FarY(const BayFigures& bay) { return bay.length / 2.0 + bay.CgOffset() - kSaddleBeforeEnd; }
// The near overhang's static slope at its end, q L^3 / 6 EI (design, ours).
double EndSlope(const BayFigures& bay) {
  const double overhang = bay.NearOverhang();
  return bay.MassPerMetre() * 9.81 * overhang * overhang * overhang / (6 * bay.ei);
}
constexpr double kAccel[kAxes] = {2.0, 2.0, 2.0, 2.0 / 5.308, 2.0 / 5.308, 2.0 / 1.191};
constexpr double kAdmittance[kAxes] = {0, 8000, 8000, 8000 * 10.47, 8000 * 10.47, 0};
constexpr double kAdmitSpeed[kAxes] = {0, 0.3, 0.3, 0.3 / 5.3, 0.3 / 5.3, 0};
constexpr double kStep = 0.0005;
constexpr double kPhaseTimeout = 10.0;
constexpr double kTouchForce = 150;      // N, the shoulder's touch (ours, run 117)
constexpr double kTouchZone = 0.0015;    // m, the touch counts within this of the shoulder (ours)
// Task 146: P7's admittance on the drive, N s/m (a time constant of about
// 0.1 s on the 467 kN/m of the tyres and masts in series) and its speed cap.
constexpr double kSeatAdmittance = 4.7e4;
constexpr double kSeatAdmitSpeed = 0.005;

struct Sample { double q, v, a; };

// Rest to rest in `duration`: accelerating for t1, at a constant speed, then
// slowing for t2 (t1 + t2 = duration: the bang-bang; task 146 added the
// constant speed for the masts' and side-shifts' speed limits).
Sample Trapezoid(double q0, double q1, double duration, double tau, double t1, double t2) {
  if (tau <= 0 || duration <= 0) return {tau <= 0 ? q0 : q1, 0, 0};
  if (tau >= duration) return {q1, 0, 0};
  const double v = (q1 - q0) / (duration - 0.5 * (t1 + t2));  // peak speed
  if (tau < t1) return {q0 + 0.5 * v / t1 * tau * tau, v / t1 * tau, v / t1};
  if (tau < duration - t2) return {q0 + v * (tau - 0.5 * t1), v, 0};
  const double r = duration - tau;
  return {q1 - 0.5 * v / t2 * r * r, v / t2 * r, -v / t2};
}

// Task 146: the actuators' limits (acceleration, speed): the drive (axis 0),
// the side-shifts at hold_3 and hold_7, the masts at hold_3 and hold_7, the
// roll bearing. Their strokes from the axes: X3 = X + l yaw, X7 = X - l yaw,
// Z3 = Z - l pitch, Z7 = Z + l pitch (l = hold_half).
struct Limit {
  double accel, speed;
};
std::array<Limit, 6> ActuatorLimits(const ControlSettings& s) {
  const RoverMachine& r = Rover();
  return {{{DriveAccel(s.bay), r.speed_travel},
           {kSideShiftAccel, kSideShiftSpeed},
           {kSideShiftAccel, kSideShiftSpeed},
           {s.mast_accel, s.mast_speed},
           {s.mast_accel, s.mast_speed},
           {2.0 / 1.191, 1.0}}};
}
std::array<double, 6> ActuatorStrokes(const std::array<double, kAxes>& d) {
  const double l = HoldHalfSpan();
  return {d[0], d[1] + l * d[3], d[1] - l * d[3], d[2] - l * d[4], d[2] + l * d[4], d[5]};
}

std::array<double, 3> AnglesOf(const Mat3& rot) {
  const Vec3 a{rot[0][1], rot[1][1], rot[2][1]};
  const Vec3 b{rot[0][0], rot[1][0], rot[2][0]};
  return {std::atan2(-a.x, a.y), std::atan2(a.z, a.y), std::atan2(-b.z, b.x)};
}

}  // namespace

std::vector<std::array<double, 2>> ShaperImpulses(int modes, const ShaperModes& at) {
  auto zv = [](double f, double zeta) {
    const double k = std::exp(-zeta * kPi / std::sqrt(1 - zeta * zeta));
    const double half = 0.5 / (f * std::sqrt(1 - zeta * zeta));
    return std::vector<std::array<double, 2>>{{0.0, 1 / (1 + k)}, {half, k / (1 + k)}};
  };
  std::vector<std::vector<std::array<double, 2>>> parts;
  // Task 185: with a lower end, a second ZV there (robust over the range).
  auto add = [&](double hz, double zeta, double lo_hz, double lo_zeta) {
    parts.push_back(zv(hz, zeta));
    if (lo_hz > 0) parts.push_back(zv(lo_hz, lo_zeta));
  };
  if (modes & kModeBay) parts.push_back(zv(at.bay_hz, at.bay_zeta));  // the bay, clamped at hold_3/hold_7
  if (modes & kModeOverhang) add(at.overhang_hz, at.overhang_zeta, at.overhang_lo_hz, at.overhang_zeta);  // the overhangs opposite
  if (modes & kModeAcross) add(at.across_hz, at.tyre_zeta, at.across_lo_hz, at.lo_zeta);  // the rover's roll and sway
  if (modes & kModeAlong) add(at.along_hz, at.tyre_zeta, at.along_lo_hz, at.lo_zeta);     // its pitch and surge
  if (modes & kModeYaw) add(at.yaw_hz, at.tyre_zeta, at.yaw_lo_hz, at.lo_zeta);           // the bay's yaw on the masts
  if (modes & kModeBounce) add(at.bounce_hz, at.tyre_zeta, at.bounce_lo_hz, at.lo_zeta);  // its bounce
  std::vector<std::array<double, 2>> out = {{0.0, 1.0}};
  for (const auto& part : parts) {
    std::vector<std::array<double, 2>> next;
    for (const auto& i : out)
      for (const auto& j : part) next.push_back({i[0] + j[0], i[1] * j[1]});
    out = next;
  }
  std::sort(out.begin(), out.end());
  return out;
}

std::vector<std::array<double, 2>> ShaperImpulses(bool portal) {
  return ShaperImpulses(kModeBay | kModeOverhang | (portal ? kModeAcross | kModeAlong : 0));
}

double PlacementController::ReleaseSeconds(double mast_speed, double mast_accel) {
  // The clamp opens, then both masts drop kReleaseDrop rest to rest.
  const double ramp = mast_speed / mast_accel;
  const double drop = kReleaseDrop >= mast_speed * ramp ? ramp + kReleaseDrop / mast_speed
                                                         : 2.0 * std::sqrt(kReleaseDrop / mast_accel);
  return kGripOpen + drop;
}

PlacementController::PlacementController(const ControlSettings& settings) : settings_(settings) {
  for (int m = 0; m < kModeMasks; ++m) shapers_[m] = ShaperImpulses(m, settings.shaper_modes);
  const double capture = settings.clearance / 2.0 + settings.lead_in;
  tol_settle_ = 0.38 * capture;
  tol_fine_ = 0.4 * capture;
  p6_trace_path_ = std::getenv("P6_TRACE");  // task 276/279: P6's trace, off unless set
}

void PlacementController::Fasten(double t, bool low) {
  int seen = 0;
  for (auto f = frames_.rbegin(); f != frames_.rend() && seen < kLatchFrames; ++f) {
    if (f->pin > settings_.latch_seen) break;
    ++seen;
  }
  const bool latched = !settings_.latch || seen >= kLatchFrames;
  if (latched && low && raw_cradle_ < kReleaseSensed) {
    Enter(9, t);
    Enter(9, t);
    release_ = true;
    release_t_ = t;
  } else if (t - phase_start_ > kLatchWait) {
    failure_ = latched ? "release: cradles not unloaded" : "latch: not engaged";
  }
}

bool PlacementController::Admit() {
  for (int a = 1; a <= 4; ++a) {
    const double want = std::clamp(-force_lp_[a] / (kAdmittance[a] * settings_.admittance_scale),
                                   -kAdmitSpeed[a], kAdmitSpeed[a]);
    const double dv = std::clamp(want - admit_v_[a], -kAccel[a] * kStep, kAccel[a] * kStep);
    admit_v_[a] += dv;
    hold_[a] += admit_v_[a] * kStep;
  }
  const double l = HoldHalfSpan();
  const auto& f = force_lp_;
  const double z3 = (f[2] - f[4] / l) / 2, z7 = (f[2] + f[4] / l) / 2;
  const double x3 = (f[1] + f[3] / l) / 2, x7 = (f[1] - f[3] / l) / 2;
  return std::max({std::abs(z3), std::abs(z7), std::abs(x3), std::abs(x7)}) < 0.8 * kUnloaded;
}

void PlacementController::Enter(int phase, double t) {
  seconds_[phase_ - 1] += t - phase_start_;
  phase_ = phase;
  phase_start_ = t;
}

void PlacementController::StartMotion(double t, const std::array<double, kAxes>& from,
                                      const std::array<double, kAxes>& to, bool shaped,
                                      double accel_scale, bool bay_only, double decel_scale,
                                      int bay_modes) {
  motion_ = Motion{};
  motion_.start = t;
  motion_.shaped = shaped;
  motion_.portal = !settings_.stabilised && !bay_only;
  if (decel_scale <= 0) decel_scale = accel_scale;
  // Task 146: the duration is the longest of the actuators' (each its own
  // acceleration and speed limit); every axis follows the same trapezoid, so
  // that no actuator passes its limits. Task 178 (grouped_moves, P2's and
  // P5's moves): each group of axes that shares actuators (the drive; X and
  // yaw on the side-shifts; Z and pitch on the masts; the roll) on its own
  // trapezoid, so that the side-shifts' move and its shaper for the rover's
  // roll end while the drive and the masts still move.
  std::array<double, kAxes> delta{};
  for (int a = 0; a < kAxes; ++a) delta[a] = to[a] - from[a];
  const auto strokes = ActuatorStrokes(delta);
  const auto limits = ActuatorLimits(settings_);
  constexpr int kActuatorGroup[6] = {0, 1, 1, 2, 2, 3};
  constexpr int kAxisGroup[kAxes] = {0, 1, 2, 1, 2, 3};
  const bool grouped = settings_.grouped_moves && !bay_only;
  std::array<double, 4> g_duration{}, g_accel{}, g_decel{};
  for (size_t j = 0; j < strokes.size(); ++j) {
    const double d = std::abs(strokes[j]);
    if (d < 1e-9) continue;
    const double up = limits[j].accel * accel_scale, down = limits[j].accel * decel_scale;
    double v = std::sqrt(2.0 * d * up * down / (up + down));
    double cruise = 0;
    if (v > limits[j].speed) {
      v = limits[j].speed;
      cruise = d / v - 0.5 * (v / up + v / down);
    }
    const double total = v / up + v / down + cruise;
    for (int g = 0; g < 4; ++g) {
      if (grouped && g != kActuatorGroup[j]) continue;
      if (total > g_duration[g]) {
        g_duration[g] = total;
        g_accel[g] = v / up;
        g_decel[g] = v / down;
      }
    }
  }
  // R7 (task 146): the same move at the actuators' full limits, unshaped: its share of the phase's floor.
  {
    double full = 0;
    for (size_t j = 0; j < strokes.size(); ++j) {
      const double d = std::abs(strokes[j]);
      if (d < 1e-9) continue;
      const double a = limits[j].accel, v = std::min(limits[j].speed, std::sqrt(d * a));
      full = std::max(full, v / a + d / v);
    }
    floor_[phase_ - 1] += full;
  }
  double duration = 0;
  for (int g = 0; g < 4; ++g) {
    const double rounded = std::ceil(g_duration[g] / kStep) * kStep;
    if (g_duration[g] > 0) {
      g_accel[g] *= rounded / g_duration[g];
      g_decel[g] *= rounded / g_duration[g];
    }
    g_duration[g] = rounded;
    duration = std::max(duration, rounded);
  }
  for (int a = 0; a < kAxes; ++a) {
    const int g = kAxisGroup[a];
    motion_.axes[a] = {from[a], to[a], kAccel[a], g_duration[g], g_accel[g], g_decel[g]};
  }
  motion_.unshaped_end = t + duration;
  // Each axis's shaper (run 117): the modes it excites (kAxisModes) when
  // per_axis_shaping, else all of the motion's (run 108). An axis that does
  // not move adds no time. Task 178: the ends of the axes that move the end
  // across (X, yaw, roll) and of the others, for P3's two windows.
  const int all = bay_modes >= 0 ? bay_modes
                                 : kModeBay | kModeOverhang | (motion_.portal ? kModeAcross | kModeAlong : 0);
  double tail = 0;
  motion_.across_end = motion_.other_end = t;
  for (int a = 0; a < kAxes; ++a) {
    int modes = shaped ? all : 0;
    if (shaped && motion_.portal && settings_.per_axis_shaping) modes = settings_.axis_modes[a];
    const double reach = a >= 3 ? 5.3 : 1.0;  // m per rad at the bay's ends
    if (settings_.quiet_share > 0) modes = Audible(modes, std::abs(to[a] - from[a]) * reach, motion_.axes[a]);
    motion_.modes[a] = modes;
    if (std::abs(to[a] - from[a]) * reach > 1e-5) {
      const double own = shapers_[modes % kModeMasks].back()[0];
      tail = std::max(tail, own);
      double& end = (a == 1 || a == 3 || a == 5) ? motion_.across_end : motion_.other_end;
      end = std::max(end, t + motion_.axes[a].duration + own);
    }
  }
  if (!grouped) motion_.across_end = motion_.other_end = motion_.unshaped_end + tail;
  motion_.end = std::max(motion_.across_end, motion_.other_end);
  moving_ = true;
  hold_ = to;
}

int PlacementController::Audible(int modes, double stroke, const AxisMove& move) const {
  // Task 185: the residual of the move unshaped in a mode at w, a rest-to-rest
  // trapezoid of stroke D, ramps ta and coast to T - ta: at most
  // 4 D / (w^2 ta (T - ta)) (base-excited, undamped). A mode whose bound is
  // within quiet_share of the settle tolerance is left unshaped.
  const ShaperModes& m = settings_.shaper_modes;
  const double ta = std::max(move.t_accel, kStep), coast = std::max(move.duration - ta, kStep);
  const struct {
    int mask;
    double hz;
  } table[] = {{kModeBay, m.bay_hz},
               {kModeOverhang, m.SlowestOverhang()},
               {kModeAcross, m.SlowestAcross()},
               {kModeAlong, m.SlowestAlong()},
               {kModeYaw, m.yaw_lo_hz > 0 ? m.yaw_lo_hz : m.yaw_hz},
               {kModeBounce, m.bounce_lo_hz > 0 ? m.bounce_lo_hz : m.bounce_hz}};
  for (const auto& e : table) {
    if (!(modes & e.mask)) continue;
    const double w = 2 * kPi * e.hz;
    if (4 * stroke / (w * w * ta * coast) <= settings_.quiet_share * tol_settle_) modes &= ~e.mask;
  }
  return modes;
}

void PlacementController::Reference(double t, std::array<double, kAxes>* q,
                                    std::array<double, kAxes>* v,
                                    std::array<double, kAxes>* a) const {
  for (int i = 0; i < kAxes; ++i) {
    const AxisMove& m = motion_.axes[i];
    const auto& impulses = shapers_[motion_.modes[i] % kModeMasks];
    (*q)[i] = (*v)[i] = (*a)[i] = 0;
    for (const auto& imp : impulses) {
      const Sample s = Trapezoid(m.q0, m.q1, m.duration, t - motion_.start - imp[0], m.t_accel, m.t_decel);
      (*q)[i] += imp[1] * s.q;
      (*v)[i] += imp[1] * s.v;
      (*a)[i] += imp[1] * s.a;
    }
  }
}

std::array<double, kAxes> PlacementController::PoseToAxes(
    const Mat3& rot, Vec3 pos, const std::array<double, kAxes>& q) const {
  const Mat3 base = Rz(q[3]) * Rx(q[4]) * Ry(q[5]);
  const Mat3 r = base * rot;
  const Vec3 p = Vec3{q[1], q[0], q[2]} + base * pos;
  const auto e = EulerZXY(r);
  return {p.y, p.x, p.z, e[0], e[1], e[2]};
}

std::array<double, kAxes> PlacementController::AlignTarget(
    const CameraFrame& sense, const std::array<double, kAxes>& q, double standoff) const {
  const auto ang = AnglesOf(sense.neck_rot);
  const Mat3 turn = Rz(ang[0]) * Rx(ang[1] + pitch_offset_) * Ry(ang[2]);  // task 305: pitched up
  const Vec3 axis{sense.neck_rot[0][1], sense.neck_rot[1][1], sense.neck_rot[2][1]}, up{turn[0][1], turn[1][1], turn[2][1]};
  const Vec3 end{0, EndY(settings_.bay), 0};  // task 305: offset, the end's axis crosses the neck's mid-overlap
  const Vec3 end_target = end + sense.neck + (pitch_offset_ > 0 ? (standoff + kNeckLength / 2) * up - kNeckLength / 2 * axis : standoff * axis);
  return PoseToAxes(turn, end_target - turn * end, q);
}

bool PlacementController::NeedsFine(const CameraFrame& sense) const {
  const auto ang = AnglesOf(sense.neck_rot);
  return std::abs(sense.neck.x) > tol_fine_ || std::abs(sense.neck.z + kNeckLength / 2 * std::sin(pitch_offset_)) > tol_fine_ ||
         std::abs(ang[0]) > 0.2 * kDeg || std::abs(ang[1] + pitch_offset_) > 0.2 * kDeg ||
         std::abs(ang[2]) > 0.15 * kDeg;
}

int PlacementController::FramesIn(double seconds) const {
  return std::max(1, static_cast<int>(std::lround(seconds / settings_.frame_period)));
}

bool PlacementController::RimGap(int count, double* gap) const {
  if (static_cast<int>(frames_.size()) < count) return false;
  // Task 219: the rim's reach (radius x the axes' tilt) from the frames'
  // mean axis, not each frame's: |tilt| of a noisy axis is biased up by
  // about 1.25 sigma (0.07 mm of gap at 0.05 deg when the axes are aligned,
  // 5x the camera's), which ended P6 and held P7 off the seat and took the
  // 9-module bay's P7.1 axial to 1,548 N (150 kN/m, draw 64; 1,189 N so).
  double g = 0, ax = 0, az = 0;
  for (int k = 0; k < count; ++k) {
    const CameraFrame& f = frames_[frames_.size() - 1 - k];
    const Vec3 a{f.neck_rot[0][1], f.neck_rot[1][1], f.neck_rot[2][1]};
    g += kNeckLength - (a.x * f.neck.x + a.y * f.neck.y + a.z * f.neck.z);
    ax += a.x / count;
    az += a.z / count;
  }
  *gap = g / count - kTubeRadius * std::sqrt(ax * ax + az * az);
  return true;
}

bool PlacementController::Average(double since, int count, CameraFrame* out) const {
  std::vector<const CameraFrame*> picked;
  for (auto it = frames_.rbegin(); it != frames_.rend() && static_cast<int>(picked.size()) < count;
       ++it)
    if (it->stamp >= since) picked.push_back(&*it);
  if (static_cast<int>(picked.size()) < count) return false;
  CameraFrame mean;
  mean.neck_rot = Mat3{};
  for (const CameraFrame* f : picked) {
    mean.stamp = std::max(mean.stamp, f->stamp);
    mean.neck = mean.neck + (1.0 / count) * f->neck;
    mean.saddle = mean.saddle + (1.0 / count) * f->saddle;
    for (int i = 0; i < 3; ++i)
      for (int j = 0; j < 3; ++j) mean.neck_rot[i][j] += f->neck_rot[i][j] / count;
  }
  // Back to a rotation: the mean of nearby rotations, re-orthonormalised
  // through its angles.
  const auto ang = AnglesOf(mean.neck_rot);
  mean.neck_rot = Rz(ang[0]) * Rx(ang[1]) * Ry(ang[2]);
  *out = mean;
  return true;
}

bool PlacementController::AverageSettled(CameraFrame* out) const {
  if (frames_.empty()) return false;
  auto mean = [&](double end, CameraFrame* f) {
    const double since = std::max(end, frames_.back().stamp - settings_.settle_window);
    int count = 0;
    for (const CameraFrame& k : frames_) count += k.stamp >= since ? 1 : 0;
    return count >= 5 && Average(since, count, f);
  };
  // Across from the frames since the side-shifts' move ended, the rest
  // since the other axes' did (the same with one trapezoid for all).
  CameraFrame across;
  if (!mean(motion_.other_end, out) || !mean(motion_.across_end, &across)) return false;
  out->neck.x = across.neck.x;
  // Task 185: after a settle on the across fit, its centre over every frame
  // since the move's end.
  double centre = 0, amp = 0, rms = 0;
  if (fit_used_ && FitAcross(motion_.across_end, 1e9, &centre, &amp, &rms)) out->neck.x = centre;
  return true;
}

bool PlacementController::Sense(double fresh_since, CameraFrame* sense, bool* off) const {
  if (!settings_.window_average) {
    if (!Average(fresh_since, 5, sense)) return false;
    *off = NeedsFine(*sense);
    return true;
  }
  // Task 178: the settle window's mean is where a fine move aims; the move
  // is needed when it or five fresh frames (as task 146's check) are off:
  // the mean alone, or with the window's last five frames, let draw 3 of 200
  // start P6 with the end 3.9 mm off the neck's axis at its tip (5.5 kN).
  CameraFrame latest;
  if (!Average(fresh_since, 5, &latest) || !AverageSettled(sense)) return false;
  *off = NeedsFine(*sense) || NeedsFine(latest);
  return true;
}

bool PlacementController::SettledSplit() const {
  if (frames_.empty()) return false;
  const double back = frames_.back().stamp;
  if (back - motion_.across_end < settings_.settle_window || back - motion_.other_end < settings_.settle_window_z)
    return false;
  double lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9};
  for (const CameraFrame& f : frames_) {
    if (f.stamp >= back - settings_.settle_window) {
      lo[0] = std::min(lo[0], f.neck.x);
      hi[0] = std::max(hi[0], f.neck.x);
    }
    if (f.stamp >= back - settings_.settle_window_z) {
      lo[1] = std::min(lo[1], f.neck.z);
      hi[1] = std::max(hi[1], f.neck.z);
    }
  }
  return hi[0] - lo[0] <= 2 * tol_settle_ && hi[1] - lo[1] <= 2 * tol_settle_;
}

bool PlacementController::FitAcross(double since, double window, double* centre, double* amp, double* rms) const {
  if (frames_.empty()) return false;
  const double from = std::max(since, frames_.back().stamp - window);
  const double w = 2 * kPi * settings_.shaper_modes.across_hz;
  double m[3][3] = {}, r[3] = {};
  int n = 0;
  for (const CameraFrame& f : frames_) {
    if (f.stamp < from) continue;
    const double c[3] = {1.0, std::cos(w * (f.stamp - from)), std::sin(w * (f.stamp - from))};
    for (int j = 0; j < 3; ++j) {
      r[j] += c[j] * f.neck.x;
      for (int k = 0; k < 3; ++k) m[j][k] += c[j] * c[k];
    }
    ++n;
  }
  if (n < 10) return false;
  // Cramer's rule, 3 x 3.
  auto det = [](const double (&a)[3][3]) {
    return a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0]) +
           a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]);
  };
  const double d = det(m);
  if (std::abs(d) < 1e-12) return false;
  double p[3];
  for (int j = 0; j < 3; ++j) {
    double a[3][3];
    for (int i = 0; i < 3; ++i)
      for (int k = 0; k < 3; ++k) a[i][k] = k == j ? r[i] : m[i][k];
    p[j] = det(a) / d;
  }
  double sum = 0;
  for (const CameraFrame& f : frames_) {
    if (f.stamp < from) continue;
    const double e = p[0] + p[1] * std::cos(w * (f.stamp - from)) + p[2] * std::sin(w * (f.stamp - from)) - f.neck.x;
    sum += e * e;
  }
  *centre = p[0];
  *amp = std::hypot(p[1], p[2]);
  *rms = std::sqrt(sum / n);
  return true;
}

bool PlacementController::FitSettled(double since) const {
  const double window = settings_.fit_window;
  if (window <= 0 || settings_.shaper_modes.across_lo_hz > 0 || frames_.empty() ||
      frames_.back().stamp - since < window)
    return false;
  double centre = 0, amp = 0, rms = 0;
  if (!FitAcross(since, window, &centre, &amp, &rms) || amp > settings_.fit_amp * tol_settle_ || rms > settings_.fit_rms) return false;
  double lo = 1e9, hi = -1e9;
  for (const CameraFrame& f : frames_)
    if (f.stamp >= frames_.back().stamp - window) {
      lo = std::min(lo, f.neck.z);
      hi = std::max(hi, f.neck.z);
    }
  return hi - lo <= 2 * settings_.fit_amp * tol_settle_;
}

bool PlacementController::Settled(double since) const {
  if (frames_.empty() || frames_.back().stamp - since < settings_.settle_window) return false;
  const double from = frames_.back().stamp - settings_.settle_window;
  double lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9};
  for (const CameraFrame& f : frames_) {
    if (f.stamp < from) continue;
    lo[0] = std::min(lo[0], f.neck.x);
    hi[0] = std::max(hi[0], f.neck.x);
    lo[1] = std::min(lo[1], f.neck.z);
    hi[1] = std::max(hi[1], f.neck.z);
  }
  return hi[0] - lo[0] <= 2 * tol_settle_ && hi[1] - lo[1] <= 2 * tol_settle_;
}

void PlacementController::Stabilise(const AxisReading& axes) {
  // The portal's rotation about its ground pivot moves a point P of its frame
  // by (p, r, 0) x P (pitch p about X, roll r about Y): the carriage moves the
  // bay's centre and turns its pitch and roll the other way.
  if (!settings_.stabilised && phase_ == 6 && settings_.pitch_to_y && !touched_) {
    // Run 117: the portal's pitch since P6's start moves the carriage along
    // the row by pitch x height (2.66 Hz, +-0.3 mm and +-4.5 mm/s after the
    // slide brakes: in run 108 the end met the shoulder at 6.9 mm/s with
    // seat_speed 3). Cancelled on Y until the shoulder's touch (the force
    // estimate over kTouchForce within kTouchZone of it), then held: the
    // axis is force-controlled from there, and a correction kept on
    // (low-passed at 10 ms) raised the seat's median peak from 903 to 1,091 N
    // over 40 draws. Not frozen with X and Z at 10 mm inside the bore: the
    // joint does not guide the end along its axis.
    comp_[0] = (axes.rover_pitch - pitch0_) * (settings_.carriage_height + hold_[2]);
  }
  if (comp_frozen_) return;
  const double y_comp = comp_[0];
  comp_.fill(0.0);
  if (!settings_.stabilised && phase_ == 6 && settings_.pitch_to_y) comp_[0] = y_comp;
  if (settings_.stabilised) {
    const double p = axes.rover_pitch, r = axes.rover_roll;
    const Vec3 c{hold_[1], hold_[0], settings_.carriage_height + hold_[2]};
    comp_[0] = p * c.z;
    comp_[1] = -r * c.z;
    comp_[2] = -p * c.y + r * c.x;
    comp_[4] = -p;
    comp_[5] = -r;
  } else if (phase_ == 6) {
    // Run 104: from P6's start, at the bay's end, across and in height.
    const double p = axes.rover_pitch - pitch0_, r = axes.rover_roll - roll0_;
    const Vec3 end = Vec3{hold_[1], hold_[0], settings_.carriage_height + hold_[2]} +
                     Rz(hold_[3]) * Rx(hold_[4]) * Vec3{0, EndY(settings_.bay), 0};
    comp_[1] = -r * end.z;
    comp_[2] = -p * end.y + r * end.x;
  }
  // Held once the camera sees the neck 10 mm inside the bore: from there the
  // joint guides the end, and pushing it would pitch the portal through it.
  if (phase_ >= 6 && !frames_.empty() && frames_.back().neck.y > 0.010) comp_frozen_ = true;
}

double PlacementController::CruiseSpeed() const {
  // Task 146: with slide_period every speed change lasts one period (see
  // InsertSpeedCap and P6), at cruise_speed.
  return settings_.cruise_speed;
}

double PlacementController::CruiseSpeedRun127() const {
  if (settings_.slide_period <= 0) return settings_.cruise_speed;
  // Run 127: the speed along the neck at which braking starts slide_period
  // after the acceleration from the lead-in did, at slide_accel both ways:
  // the two then leave the portal's pitch (2.66 Hz, period 0.376 s) no ring
  // (the accelerating and braking pulses' residuals cancel), and the seat
  // meets the shoulder with the pitch at rest. Accelerating at T_a = (v -
  // v0)/a, cruising (D - d_a - d_b)/v: their sum falls with v; bisection.
  const double a = settings_.slide_accel;
  const double v0 = ins_clear_ ? settings_.entry_speed : settings_.junction_speed;
  const double v1 = settings_.pre_seat_speed;
  const double from = ins_tip_ + LeadInLength(settings_.lead_in) + 0.0007;
  const double length = (ins_end_ - settings_.pre_seat_zone) - from;
  auto lead = [&](double v) {  // T_a + T_c
    const double cruise = length - (v * v - v0 * v0) / (2 * a) - (v * v - v1 * v1) / (2 * a);
    return (v - v0) / a + cruise / v;
  };
  double lo = std::max(v0, v1) + 1e-6;
  double hi = std::sqrt(a * length + (v0 * v0 + v1 * v1) / 2);  // no cruise
  if (lead(hi) >= settings_.slide_period) return hi;
  if (lead(lo) <= settings_.slide_period) return lo;
  for (int k = 0; k < 60; ++k) {
    const double mid = (lo + hi) / 2;
    (lead(mid) > settings_.slide_period ? lo : hi) = mid;
  }
  return (lo + hi) / 2;
}

double PlacementController::InsertSpeedCap(int* zone) const {
  // Each zone (start, speed) from the standoff; the cap is the least over the
  // zones ahead of sqrt(v^2 + 2 a d), d the distance to the zone's start.
  const double a = settings_.slide_decel;
  const double junction = ins_tip_ + LeadInLength(settings_.lead_in);
  // Slowly over the lead-in's end only when the bore may touch it: the end
  // off the neck's axis by more than kClearOffset when it reached the tip.
  const double junction_speed = ins_clear_ ? settings_.entry_speed : settings_.junction_speed;
  const std::array<std::array<double, 2>, 6> zones = {
      {{0.0, 1.0},
       {ins_tip_ - 0.001, settings_.entry_speed},
       {junction - 0.0005, junction_speed},
       {junction + 0.0007, cruise_},
       {ins_end_ - settings_.pre_seat_zone, settings_.pre_seat_speed},
       {ins_end_ - settings_.seat_zone, settings_.seat_speed}}};
  double cap = 1.0;
  for (size_t i = 0; i < zones.size(); ++i) {
    const double end = i + 1 < zones.size() ? zones[i + 1][0] : 1e9;
    if (end <= ins_s_) continue;  // behind
    const double d = std::max(0.0, zones[i][0] - ins_s_);
    if (settings_.slide_period <= 0) {
      const double c = std::sqrt(zones[i][1] * zones[i][1] + 2 * a * d);
      if (c < cap && zone != nullptr) *zone = static_cast<int>(i) + (d > 0 ? 10 : 0);
      cap = std::min(cap, c);
      continue;
    }
    // Task 146 (slide_period > 0): braking from each zone's speed into the
    // next one's takes one period of the rover's along mode, so that the
    // drive's force pulse leaves no ring: walking back from zone i, the
    // speed may rise to the zone before's at that zone pair's deceleration.
    double v = zones[i][1], left = d, here = -1;
    for (size_t j = i; j >= 1 && here < 0; --j) {
      const double before = zones[j - 1][1];
      if (before <= v) break;
      const double decel = (before - v) / settings_.slide_period;
      const double span = (before * before - v * v) / (2 * decel);
      if (left <= span) here = std::sqrt(v * v + 2 * decel * left);
      left -= span;
      v = before;
    }
    if (here < 0) here = std::sqrt(v * v + 2 * a * std::max(0.0, left));
    if (here < cap && zone != nullptr) *zone = static_cast<int>(i) + (d > 0 ? 10 : 0);  // task 276
    cap = std::min(cap, here);
  }
  return cap;
}

std::array<double, kAxes> PlacementController::Step(double t, const std::vector<CameraFrame>& frames,
                                                    const AxisReading& axes) {
  for (const CameraFrame& f : frames) {
    if (f.coarse) {
      coarse_ = f;
      coarse_seen_ = true;
    } else {
      frames_.push_back(f);
    }
  }
  if (release_) sense_.Add(t - release_t_, axes.rover_roll, axes.rover_pitch);  // task 185
  while (static_cast<long>(frames_.size()) > std::lround(4.0 / settings_.frame_period)) frames_.pop_front();
  if (!hold_set_) {
    hold_.fill(0.0);  // the arrival's command
    hold_set_ = true;
  }
  if (!failed() && !release_ && t - phase_start_ > kPhaseTimeout)
    failure_ = "timeout in P" + std::to_string(phase_);
  for (int a = 0; a < kAxes; ++a) force_lp_[a] += (axes.f[a] - force_lp_[a]) * kStep / 0.005;
  {  // Run 119: the cradles' largest force as sensed this step (for P8).
    const double l = HoldHalfSpan();
    const auto& f = axes.f;
    raw_cradle_ = std::max({std::abs((f[2] - f[4] / l) / 2), std::abs((f[2] + f[4] / l) / 2),
                            std::abs((f[1] + f[3] / l) / 2), std::abs((f[1] - f[3] / l) / 2)});
  }
  // Task 146: P6's force from the masts' along load cell and the carriage's
  // accelerometer (the drive's force reaches the bay through the tyres).
  f_y_lp_ += (axes.along_force - f_y_lp_) * kStep / 0.005;
  accel_lp_ += (axes.along_accel - accel_lp_) * kStep / 0.005;
  std::array<double, kAxes> feed{};  // velocity feedforward of P6's slide
  CameraFrame sense;
  bool off = false;  // P4, P5: a fine move is needed
  if (!failed() && !release_) {
    switch (phase_) {
      case 1:
        if (settings_.coarse_capture ? coarse_seen_ : Average(0.0, 5, &sense)) {
          if (settings_.coarse_capture) sense = coarse_;
          Enter(2, t);
          coarse_to_ = AlignTarget(sense, hold_, settings_.standoff);
          pitch_offset_ = EngagePitchOffset(hold_, coarse_to_, FarY(settings_.bay), EndY(settings_.bay), sense.saddle.x,
                                            sense.saddle.z, settings_.engage_offset_max);  // task 305 (engage_offset.h)
          if (pitch_offset_ > 0) coarse_to_ = AlignTarget(sense, hold_, settings_.standoff);
          // Two moves when the end arrives close to the neck's tip (the axis
          // first) or the far point low over its saddle (up first).
          const bool close = -sense.neck.y < settings_.standoff + 0.020;
          const double raise = std::max(0.0, kFarClear + sense.saddle.z);
          coarse_two_ = close || raise > 0;
          auto to = coarse_to_;
          if (coarse_two_) {
            to = hold_;
            if (close) to[0] = coarse_to_[0];
            to[2] += raise;
          }
          // Up off a saddle's arm at a quarter of the acceleration limit; task 296: else within the
          // heavier cradle's sensed load (turn_limits.h), the second move's too.
          p2_scale_ = PitchAccelScale(coarse_to_[2] - hold_[2], coarse_to_[4] - hold_[4], HoldHalfSpan(),
                                      settings_.mast_accel, force_lp_[2], force_lp_[4]);
          StartMotion(t, hold_, to, settings_.shaped, raise > 0 ? 0.25 : p2_scale_);
        }
        break;
      case 2:
        if (coarse_two_ && t >= motion_.end) {
          coarse_two_ = false;
          StartMotion(t, hold_, coarse_to_, settings_.shaped, p2_scale_);
        } else if (!coarse_two_ && t >= motion_.unshaped_end) {
          coarse_end_ = motion_.end;
          Enter(3, t);
        }
        break;
      case 3:
        if (t >= motion_.end && (settings_.grouped_moves ? SettledSplit() : Settled(motion_.end))) {
          fit_used_ = false;
          Enter(4, t);
        } else if (t >= motion_.end && !settings_.grouped_moves && FitSettled(motion_.end)) {
          fit_used_ = true;  // task 185
          Enter(4, t);
        }
        break;
      case 4:
        if (Sense(phase_start_, &sense, &off)) {
          Enter(5, t);
          sub_ = off || sense.neck.y < -settings_.standoff - 0.003 ? 1 : 3;
          if (sub_ == 1) {
            ++fine_moves_;
            StartMotion(t, hold_, AlignTarget(sense, hold_, settings_.standoff), settings_.shaped);
          }
        }
        break;
      case 5:
        if (sub_ == 1 && t >= motion_.end && !settings_.verify_fine) {
          sub_ = 3;  // task 253: P6 from the fine move's end (verify_fine false; off)
        } else if (sub_ == 1 && t >= motion_.end && (settings_.grouped_moves ? SettledSplit() : Settled(motion_.end))) {
          sub_ = 2;
          settle_from_ = t;
          fit_used_ = false;
        } else if (sub_ == 1 && t >= motion_.end && !settings_.grouped_moves && FitSettled(motion_.end)) {
          sub_ = 2;  // task 185
          settle_from_ = t;
          fit_used_ = true;
        } else if (sub_ == 2 && Sense(settle_from_, &sense, &off)) {
          if (off && fine_moves_ < 3) {
            ++fine_moves_;
            sub_ = 1;
            StartMotion(t, hold_, AlignTarget(sense, hold_, settings_.standoff), settings_.shaped);
          } else {
            sub_ = 3;
          }
        }
        if (sub_ == 3) {
          // P6: one force-controlled slide along the end's axis.
          CameraFrame last;
          Average(0.0, 5, &last);
          insert_dir_ = Vec3{0, std::cos(EndSlope(settings_.bay)), std::sin(EndSlope(settings_.bay))};
          ins_tip_ = -last.neck.y;
          ins_end_ = -last.neck.y + kNeckLength;
          ins_v_ = 0;
          ins_checked_ = ins_clear_ = false;
          ins_s_ = std::max(0.0, ins_tip_ - kEntryGap);
          cruise_ = CruiseSpeed();
          {  // R7 (task 146): the slide bang-bang at the drive's force limit.
            const double a = kDriveForce / ServoOf(0, settings_.bay).inertia;
            floor_[5] = 2.0 * std::sqrt(std::max(0.0, ins_end_) / a);
          }
          creep_from_ = hold_;
          f_ref_ = f_y_lp_;  // at rest
          accel_ref_ = accel_lp_;  // task 254: gravity's share along the rover
          Enter(6, t);
          sub_ = 0;
          unloaded_steps_ = 0;
          pitch0_ = axes.rover_pitch;
          roll0_ = axes.rover_roll;
          const Mat3 base = Rz(hold_[3]) * Rx(hold_[4]) * Ry(hold_[5]);
          push_sign_ = (base * insert_dir_).y > 0 ? -1 : 1;
          // The approach to kEntryGap short of the neck's tip: one move,
          // shaped for the bay's modes.
          const Vec3 d = base * ((-ins_s_) * insert_dir_);
          auto to = hold_;
          to[0] += d.y;
          to[1] += d.x;
          to[2] += d.z;
          if (ins_tip_ > kEntryGap + 0.002) {
            StartMotion(t, hold_, to, true, 1.0, true, 0, settings_.approach_modes);
          } else {  // run 127: P2 left the end at the tip; no approach
            ins_s_ = 0;
            sub_ = 1;
          }
        }
        break;
      case 6: {
        const double p6_dt = p6_last_t_ < 0 ? 0.0 : t - p6_last_t_;  // task 276
        p6_last_t_ = t;
        if (sub_ == 0) {
          p6_parts_[0] += p6_dt;
          if (t >= motion_.end) {
            moving_ = false;
            sub_ = 1;
          }
          break;
        }
        // The axis's force against the slide since P6's start, less what
        // accelerates the bay and the carriage (the encoder's acceleration;
        // both low-passed alike).
        const double force = insert_force();
        // The profile's speed, scaled down to nothing as the force rises
        // from 0.3 to 1.0 of the set point, and backwards above it.
        if (!ins_checked_ && ins_s_ >= ins_tip_ - 0.001 && !frames_.empty()) {
          ins_checked_ = true;
          ins_clear_ = std::max(std::abs(frames_.back().neck.x), std::abs(frames_.back().neck.z + kNeckLength / 2 * std::sin(pitch_offset_))) <
                       kClearOffset;
        }
        // Run 117: from the shoulder's first touch the force loop runs at
        // run 108's seat speed (task 146: at seat_speed, 2 mm/s on the rover).
        if (force > kTouchForce && ins_s_ > ins_end_ - kTouchZone) touched_ = true;
        double cam_gap = 1.0;
        // Task 219: the gap over 20 ms of frames (two at 100 Hz).
        const bool cam = settings_.seat_gap > 0 && RimGap(FramesIn(0.020), &cam_gap);
        static const double rb_ = std::getenv("RB") ? std::atof(std::getenv("RB")) / 1e3 : -1;  // task 383 probe (docs/seat-creep/383) mm/s
        static const double rw_ = std::getenv("RW") ? std::atof(std::getenv("RW")) : 0.03;  // task 383 probe (docs/seat-creep/383) s
        if (cam) gap_rate_.Add(t, cam_gap);
        dbg_f2_.Add(t, axes.f[2]); dbg_f4_.Add(t, axes.f[4]);
        double gap_v = 0;
        const bool ring_ok = rb_ < 0 || !gap_rate_.Rate(rw_, &gap_v) || std::abs(gap_v) < rb_;
        int zone = -1;  // task 276
        const double zone_cap = InsertSpeedCap(&zone);
        double cap = touched_ ? std::min(settings_.seat_speed, zone_cap) : zone_cap;
        double cam_cap = 1e9;
        if (cam) {
          // Task 178: the gap the camera saw, less the way made since (its
          // latency and half a frame; task 219: of the sensor's settings),
          // braking at slide_decel to seat_speed at seat_gap.
          const double lead = settings_.latency + settings_.frame_period / 2;
          const double ahead = std::max(0.0, cam_gap - ins_v_ * lead - settings_.seat_gap);
          cam_cap = std::sqrt(settings_.seat_speed * settings_.seat_speed + 2 * settings_.slide_decel * ahead);
          static const double g_ = std::getenv("SG") ? std::atof(std::getenv("SG")) : kSeatServoGain;  // task 383 probe (docs/seat-creep/383)
          static const double o_ = std::getenv("SO") ? std::atof(std::getenv("SO")) / 1e3 : kSeatServoOnset;  // task 383 probe (docs/seat-creep/383)
          // Task 383 (seat_speed.h): in the seat zone, the crawl from the camera's gap.
          cap = std::min(SeatServoCap(cap, settings_.seat_speed, settings_.pre_seat_speed, ahead, true, touched_, g_, o_), cam_cap);
          static const double sz_ = std::getenv("SZ") ? std::atof(std::getenv("SZ")) / 1e3 : -1;  // task 383 probe (docs/seat-creep/383)
          if (sz_ >= 0) {
            const double bd = settings_.slide_period > 0 ? (settings_.pre_seat_speed - settings_.seat_speed) / settings_.slide_period : settings_.slide_decel;
            const double sc = SensedSeatCap(settings_.seat_speed, ahead, sz_, bd); if (sc < settings_.pre_seat_speed) cap = std::min(cap, sc);
          }
        }
        const double scale = std::clamp((kInsertSet - force) / (0.7 * kInsertSet), -1.0, 1.0);
        // Task 146 (slide_period > 0): accelerating to the cruise takes one
        // period of the rover's along mode too.
        const double accel = settings_.slide_period > 0
                                 ? std::max(0.05, (cruise_ - settings_.entry_speed) / settings_.slide_period)
                                 : settings_.slide_accel;
        const double v_ramp = ins_v_ + accel * kStep;
        static const bool hold_env = std::getenv("HOLD") != nullptr;  // task 383 probe (docs/seat-creep/383)
        if (hold_env && !ring_ok && cam_gap < settings_.seat_gap + settings_.seat_band) cap = 0;
        ins_v_ = std::min(v_ramp, cap * scale);
        ins_s_ += ins_v_ * kStep;
        const Mat3 base = Rz(creep_from_[3]) * Rx(creep_from_[4]) * Ry(creep_from_[5]);
        const Vec3 dir = base * ((-1.0) * insert_dir_);
        hold_ = creep_from_;
        hold_[0] += ins_s_ * dir.y;
        hold_[1] += ins_s_ * dir.x;
        hold_[2] += ins_s_ * dir.z;
        feed[0] = ins_v_ * dir.y;
        feed[1] = ins_v_ * dir.x;
        feed[2] = ins_v_ * dir.z;
        const bool stalled = force >= 0.5 * kInsertSet && std::abs(axes.v[0]) < 0.003;
        unloaded_steps_ = stalled ? unloaded_steps_ + 1 : 0;
        const bool seated_cam = settings_.seat_gap > 0 && cam_gap < settings_.seat_gap + settings_.seat_band && ring_ok;
        if (seated_cam) unloaded_steps_ = 20;
        {  // task 276: what bounded this step's command
          int part = 0;
          if (unloaded_steps_ > 0) part = 14;
          else if (touched_) part = 13;
          else if (v_ramp <= cap * scale) part = 1;
          else if (scale < 1.0) part = 12;
          else if (cam_cap <= zone_cap) part = 11;
          else if (zone >= 10) part = zone == 14 ? 9 : zone == 15 ? 10 : 8;
          else part = 2 + std::max(0, zone);
          p6_parts_[part] += p6_dt;
          if (p6_trace_ == nullptr && p6_trace_path_ != nullptr) {
            const std::string path = std::string(p6_trace_path_) + "_" + std::to_string(settings_.bay.modules);
            p6_trace_ = std::fopen(path.c_str(), "w");
            if (p6_trace_ != nullptr)
              std::fprintf(p6_trace_, "t part s v zone_cap cam_cap scale force cam_gap q0 v0 unl tip end touched pitch along_acc surge_e\n");
          }
          if (p6_trace_ != nullptr)
            std::fprintf(p6_trace_, "%.4f %d %.6f %.5f %.5f %.5f %.3f %.1f %.6f %.6f %.5f %d %.5f %.5f %d %.7f %.4f %.6f\n", t, part,
                         ins_s_, ins_v_, zone_cap, std::min(cam_cap, 9.0), scale, force, std::min(cam_gap, 9.0),
                         axes.q[0], axes.v[0], unloaded_steps_, ins_tip_, ins_end_, touched_ ? 1 : 0, axes.rover_pitch,
                         axes.along_accel, surge_e_);
        }
        if (unloaded_steps_ >= 20 && !seated_cam && !frames_.empty() &&
            frames_.back().neck.y < kNeckLength - 0.003) {
          failure_ = "insert: jammed on the neck";
        } else if (unloaded_steps_ >= 20) {
          // Hold where the axes are, less the held correction added to them.
          for (int i = 0; i < 3; ++i) hold_[i] = axes.q[i] - comp_[i];
          hold_[0] += settings_.surge_gain * surge_e_;  // task 178: less the damper's share
          // Task 254: and the drive's own force (its servo's offset under it):
          // on a 15 % grade it holds 3.2 kN, 0.8 mm of offset, which a hold at
          // the encoder's place let go: the rover lurched and the latch took it
          // (2.0 kN axial in P7.1).
          hold_[0] += force_lp_[0] / ServoOf(0, settings_.bay).kp;
          seat_offset_y_ = 0;
          if (std::getenv("DBGP7")) {
            double r2 = 0, r4 = 0, gv = 0; gap_rate_.Rate(0.03, &gv);
            dbg_f2_.Rate(0.3, &r2); dbg_f4_.Rate(0.3, &r4);
            std::fprintf(stderr, "DBGP7 t %.4f modules %d gap_v %.2f f2range %.0f f4range %.0f\n", t, settings_.bay.modules, gv * 1e3, dbg_f2_.Range(0.3), dbg_f4_.Range(0.3));
          }
          if (p6_trace_ != nullptr) std::fclose(p6_trace_);
          p6_trace_ = nullptr;
          Enter(7, t);
          sub_ = 0;
        } else if (ins_s_ > ins_end_ + 0.004) {
          failure_ = "insert: no shoulder";
        }
        break;
      }
      case 7:
        if (sub_ == 0 && Average(phase_start_ - 0.05, 3, &sense)) {
          // Turn about the end so that the far point meets its seat.
          const double reach = FarY(settings_.bay) - EndY(settings_.bay);
          const double pitch = std::atan2(sense.saddle.z - settings_.lower_overshoot, reach);
          const double yaw = -std::atan2(sense.saddle.x, reach);
          const Mat3 turn = Rz(yaw) * Rx(pitch);
          const Vec3 end{0, EndY(settings_.bay), EdgePivot(pitch, kTubeRadius)};  // task 285 (turn_limits.h)
          // Task 146: Y (the drive) takes its share of the turn about the end (the centre comes
          // L/2 (1 - cos) toward it); the seat's admittance acts on top (Step's end).
          auto to = PoseToAxes(turn, end - turn * end, hold_);
          StartMotion(t, hold_, to, settings_.lower_modes != 0, 1.0, true,
                      settings_.lower_accel / settings_.mast_accel,
                      settings_.lower_modes);
          sub_ = 1;
        } else if (sub_ == 1 && t >= motion_.end) {
          moving_ = false;
          sub_ = 2;
          unloaded_steps_ = 0;
          std::fill(std::begin(admit_v_), std::end(admit_v_), 0.0);
        } else if (sub_ == 2) {
          unloaded_steps_ = Admit() ? unloaded_steps_ + 1 : 0;
          if (unloaded_steps_ >= 50) {
            Enter(8, t);
            Fasten(t, true);
          }
        }
        break;
      case 8:
        Fasten(t, Admit());
        break;
      default:
        break;
    }
  }
  Stabilise(axes);
  std::array<double, kAxes> ctrl = hold_;
  if (moving_) {
    std::array<double, kAxes> q{}, v{}, a{};
    Reference(t, &q, &v, &a);
    ref_q0_ = q[0];
    for (int i = 0; i < kAxes; ++i) {
      const AxisServo s = ServoOf(i, settings_.bay);
      ctrl[i] = q[i] + (s.kv * v[i] + s.inertia * a[i]) / s.kp;
    }
    if (t >= motion_.end) moving_ = false;
  }
  if (phase_ == 6) {
    for (int i = 0; i < 3; ++i) ctrl[i] += ServoOf(i, settings_.bay).kv * feed[i] / ServoOf(i, settings_.bay).kp;
  }
  if ((phase_ == 7 && sub_ == 2) || phase_ == 8) {
    for (int i = 1; i <= 4; ++i) ctrl[i] = hold_[i] + ServoOf(i, settings_.bay).kv * admit_v_[i] / ServoOf(i, settings_.bay).kp;
  }
  if (!release_) {
    for (int i = 0; i < kAxes; ++i) ctrl[i] += comp_[i];
  }
  // From P7 on, Y holds kSeatHold against the shoulder. Task 146: the drive
  // is a position servo (left free under a force, the rover's surge on its
  // tyres loaded the joint, 1.1-2.0 kN in P7.2), at its P7 motion's place
  // plus an offset that an admittance on P6's force estimate (the masts'
  // load cell) moves slowly, so that the seat's force tends to kSeatHold.
  if (phase_ >= 7 && !release_) {
    double v = std::clamp((settings_.seat_hold - insert_force()) / kSeatAdmittance, -kSeatAdmitSpeed, kSeatAdmitSpeed);
    double gap = 0;
    if (settings_.seat_gap > 0 && RimGap(FramesIn(0.030), &gap)) {  // task 219: 30 ms of frames
      // Task 178: hold the camera's gap at seat_gap; back off on the load
      // cell over kSeatHold.
      v = std::min(std::clamp(settings_.gap_gain * (gap - settings_.seat_gap), -kSeatAdmitSpeed, kSeatAdmitSpeed),
                   std::max(-kSeatAdmitSpeed, (settings_.seat_hold - insert_force()) / kSeatAdmittance));
      // Never open the joint past seat_gap_max on the load cell (with
      // seat_hold 0 its reading, which the saddle's friction also loads, opened
      // it 1.2 mm in 23 draws of 200).
      v = std::max(v, std::min(kSeatAdmitSpeed, settings_.gap_gain * (gap - settings_.seat_gap_max)));
    }
    seat_offset_y_ += push_sign_ * v * kStep;
    ctrl[0] += seat_offset_y_;
  }
  // Task 178: the surge damper. The body's acceleration along the rover from
  // the forces on it: the tyres' (the drive's force less what accelerates the
  // wheels, from the encoder) less the masts' (their load cell), on the
  // rover's own mass; its bias (a slope) taken at rest in P1. Integrated and
  // high-passed against the drive's position reference (without the servo's
  // feedforward, which steps where a motion ends), it is the body's speed
  // over the command's. Fed back to the wheels' position, the tyres' force
  // then acts as a damper on the body alone: collocated, so that the masts'
  // mode (the carriage on them, 7 Hz) is not driven, which feeding back the
  // carriage's accelerometer did.
  {
    const double a_w = drive_v_set_ ? (axes.v[0] - drive_v_prev_) / kStep : 0.0;
    drive_v_prev_ = axes.v[0];
    drive_v_set_ = true;
    const double body = axes.f[0] - kWheelMass * a_w - axes.along_force;
    if (phase_ == 1) {
      acc_bias_ += (body - acc_bias_) / ++bias_n_;
    } else if (settings_.surge_gain != 0 && !release_) {
      double ref = moving_ ? ref_q0_ : hold_[0];
      ref += comp_[0] + (phase_ >= 7 ? seat_offset_y_ : 0.0);
      // A step in the reference (a phase's new hold, as P7's from where the
      // axes are; the drive's moves accelerate at under 2 m/s^2) is no speed
      // of the command's: its speed is kept over it.
      double v_ref = drive_ref_set_ ? (ref - drive_ref_prev_) / kStep : 0.0;
      if (std::abs(v_ref - drive_v_ref_) > 20.0 * kStep) v_ref = drive_v_ref_;  // over 20 m/s^2
      drive_v_ref_ = v_ref;
      drive_ref_prev_ = ref;
      drive_ref_set_ = true;
      surge_v_ += (body - acc_bias_) / Rover().mass * kStep;
      const double e = surge_v_ - v_ref;
      surge_v_ -= e * kStep / settings_.surge_hp;
      surge_e_ += (e - surge_e_) * kStep / settings_.surge_lp;
      ctrl[0] -= settings_.surge_gain * surge_e_;
    }
  }
  return ctrl;
}

}  // namespace cell::field_placement
