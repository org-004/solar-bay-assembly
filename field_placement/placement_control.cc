// The placement controller; see placement_control.h.
#include "field_placement/placement_control.h"

#include "field_placement/joint_model.h"

#include <algorithm>
#include <cmath>

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr double kDeg = kPi / 180.0;
constexpr double kEndY = -kBayLength / 2.0;                    // end face, bay frame
constexpr double kFarY = kBayLength / 2.0 - kSaddleBeforeEnd;  // far point, bay frame
// The overhang's static slope at its end, q L^3 / 6 EI (design, ours).
constexpr double kEndSlope = (kBayMass / kBayLength) * 9.81 * 3.028 * 3.028 * 3.028 / (6 * kBayEI);
constexpr double kAccel[kAxes] = {2.0, 2.0, 2.0, 2.0 / 5.308, 2.0 / 5.308, 2.0 / 1.191};
constexpr double kAdmittance[kAxes] = {0, 8000, 8000, 8000 * 10.47, 8000 * 10.47, 0};
constexpr double kAdmitSpeed[kAxes] = {0, 0.3, 0.3, 0.3 / 5.3, 0.3 / 5.3, 0};
constexpr double kStep = 0.0005;
constexpr double kCreepSpeed = 0.02;
constexpr double kCreepLength = 0.005;  // the slide stops this short (ours)
constexpr double kCreepMax = 0.012;
constexpr double kPhaseTimeout = 10.0;

struct Sample {
  double q, v, a;
};

Sample BangBang(double q0, double q1, double duration, double tau) {
  if (tau <= 0 || duration <= 0) return {tau <= 0 ? q0 : q1, 0, 0};
  if (tau >= duration) return {q1, 0, 0};
  const double a = 4.0 * (q1 - q0) / (duration * duration);
  if (tau < duration / 2) return {q0 + 0.5 * a * tau * tau, a * tau, a};
  const double r = duration - tau;
  return {q1 - 0.5 * a * r * r, a * r, -a};
}

std::array<double, 3> AnglesOf(const Mat3& rot) {
  const Vec3 a{rot[0][1], rot[1][1], rot[2][1]};
  const Vec3 b{rot[0][0], rot[1][0], rot[2][0]};
  return {std::atan2(-a.x, a.y), std::atan2(a.z, a.y), std::atan2(-b.z, b.x)};
}

}  // namespace

std::vector<std::array<double, 2>> ShaperImpulses() {
  auto zv = [](double f, double zeta) {
    const double k = std::exp(-zeta * kPi / std::sqrt(1 - zeta * zeta));
    const double half = 0.5 / (f * std::sqrt(1 - zeta * zeta));
    return std::array<std::array<double, 2>, 2>{{{0.0, 1 / (1 + k)}, {half, k / (1 + k)}}};
  };
  const auto bay = zv(6.40, 0.02);
  const auto coupled = zv(4.07, 0.02);  // the overhangs opposite, on the portal's pitch
  const auto roll = zv(1.71, 0.05);     // the portal: pitch 1.68, roll 1.74 Hz
  std::vector<std::array<double, 2>> out;
  for (const auto& i : bay)
    for (const auto& j : coupled)
      for (const auto& k : roll) out.push_back({i[0] + j[0] + k[0], i[1] * j[1] * k[1]});
  std::sort(out.begin(), out.end());
  return out;
}

PlacementController::PlacementController(const ControlSettings& settings) : settings_(settings) {
  const double capture = settings.clearance / 2.0 + settings.lead_in;
  tol_settle_ = 0.38 * capture;
  tol_fine_ = 0.4 * capture;
}

void PlacementController::Enter(int phase, double t) {
  seconds_[phase_ - 1] += t - phase_start_;
  phase_ = phase;
  phase_start_ = t;
}

void PlacementController::StartMotion(double t, const std::array<double, kAxes>& from,
                                      const std::array<double, kAxes>& to, bool shaped,
                                      double accel_scale) {
  motion_ = Motion{};
  motion_.start = t;
  motion_.shaped = shaped;
  double duration = 0;
  for (int a = 0; a < kAxes; ++a)
    duration =
        std::max(duration, 2.0 * std::sqrt(std::abs(to[a] - from[a]) / (accel_scale * kAccel[a])));
  duration = std::ceil(duration / kStep) * kStep;
  for (int a = 0; a < kAxes; ++a) motion_.axes[a] = {from[a], to[a], kAccel[a], duration};
  motion_.unshaped_end = t + duration;
  motion_.end = motion_.unshaped_end + (shaped ? ShaperImpulses().back()[0] : 0.0);
  moving_ = true;
  hold_ = to;
}

void PlacementController::Reference(double t, std::array<double, kAxes>* q,
                                    std::array<double, kAxes>* v,
                                    std::array<double, kAxes>* a) const {
  static const std::vector<std::array<double, 2>> kNone = {{0.0, 1.0}};
  static const std::vector<std::array<double, 2>> kShaper = ShaperImpulses();
  const auto& impulses = motion_.shaped ? kShaper : kNone;
  for (int i = 0; i < kAxes; ++i) {
    const AxisMove& m = motion_.axes[i];
    (*q)[i] = (*v)[i] = (*a)[i] = 0;
    for (const auto& imp : impulses) {
      const Sample s = BangBang(m.q0, m.q1, m.duration, t - motion_.start - imp[0]);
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
  const Mat3 turn = Rz(ang[0]) * Rx(ang[1]) * Ry(ang[2]);
  const Vec3 axis{sense.neck_rot[0][1], sense.neck_rot[1][1], sense.neck_rot[2][1]};
  const Vec3 end{0, kEndY, 0};
  const Vec3 end_target = end + sense.neck + standoff * axis;
  return PoseToAxes(turn, end_target - turn * end, q);
}

bool PlacementController::NeedsFine(const CameraFrame& sense) const {
  const auto ang = AnglesOf(sense.neck_rot);
  return std::abs(sense.neck.x) > tol_fine_ || std::abs(sense.neck.z) > tol_fine_ ||
         std::abs(ang[0]) > 0.2 * kDeg || std::abs(ang[1]) > 0.2 * kDeg ||
         std::abs(ang[2]) > 0.15 * kDeg;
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

bool PlacementController::Settled(double since) const {
  if (frames_.empty() || frames_.back().stamp - since < kSettleWindow) return false;
  const double from = frames_.back().stamp - kSettleWindow;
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

std::array<double, kAxes> PlacementController::Step(double t, const std::vector<CameraFrame>& frames,
                                                    const AxisReading& axes) {
  for (const CameraFrame& f : frames) frames_.push_back(f);
  while (frames_.size() > 400) frames_.pop_front();
  if (!hold_set_) {
    hold_.fill(0.0);  // the arrival's command
    hold_set_ = true;
  }
  if (!failed() && !release_ && t - phase_start_ > kPhaseTimeout)
    failure_ = "timeout in P" + std::to_string(phase_);
  for (int a = 0; a < kAxes; ++a) force_lp_[a] += (axes.f[a] - force_lp_[a]) * kStep / 0.02;
  CameraFrame sense;
  if (!failed() && !release_) {
    switch (phase_) {
      case 1:
        if (Average(0.0, 5, &sense)) {
          Enter(2, t);
          StartMotion(t, hold_, AlignTarget(sense, hold_, kStandoff), settings_.shaped);
        }
        break;
      case 2:
        if (t >= motion_.unshaped_end) {
          coarse_end_ = motion_.end;
          Enter(3, t);
        }
        break;
      case 3:
        if (t >= motion_.end && Settled(motion_.end)) Enter(4, t);
        break;
      case 4:
        if (Average(phase_start_, 5, &sense)) {
          Enter(5, t);
          sub_ = NeedsFine(sense) || sense.neck.y < -kStandoff - 0.003 ? 1 : 3;
          if (sub_ == 1) {
            ++fine_moves_;
            StartMotion(t, hold_, AlignTarget(sense, hold_, kStandoff), settings_.shaped);
          }
        }
        break;
      case 5:
        if (sub_ == 1 && t >= motion_.end && Settled(motion_.end)) {
          sub_ = 2;
          settle_from_ = t;
        } else if (sub_ == 2 && Average(settle_from_, 5, &sense)) {
          if (NeedsFine(sense) && fine_moves_ < 3) {
            ++fine_moves_;
            sub_ = 1;
            StartMotion(t, hold_, AlignTarget(sense, hold_, kStandoff), settings_.shaped);
          } else {
            sub_ = 3;
          }
        }
        if (sub_ == 3) {
          // P6: the main slide along the end's axis.
          CameraFrame last;
          Average(0.0, 5, &last);
          const double travel = -last.neck.y + kNeckLength - kCreepLength;
          insert_dir_ = Vec3{0, std::cos(kEndSlope), std::sin(kEndSlope)};
          const Mat3 base = Rz(hold_[3]) * Rx(hold_[4]) * Ry(hold_[5]);
          const Vec3 d = base * ((-travel) * insert_dir_);
          auto to = hold_;
          to[0] += d.y;
          to[1] += d.x;
          to[2] += d.z;
          Enter(6, t);
          sub_ = 0;
          comp_x_ = comp_z_ = 0;
          comp_frozen_ = false;
          pitch0_ = axes.portal_pitch;
          roll0_ = axes.portal_roll;
          const double capture = settings_.clearance / 2 + settings_.lead_in;
          StartMotion(t, hold_, to, true, capture < 0.002 ? 0.25 : 1.0);
        }
        break;
      case 6:
        if (sub_ == 0 && t >= motion_.end) {
          sub_ = 1;
          moving_ = false;
          creep_start_ = t;
          creep_from_ = hold_;
          creep_s_ = 0;
          creep_slow_ = false;
          unloaded_steps_ = 0;
        } else if (sub_ == 1) {
          const Mat3 base = Rz(creep_from_[3]) * Rx(creep_from_[4]) * Ry(creep_from_[5]);
          // 20 mm/s, 4 mm/s once the camera sees the face within 1.5 mm of
          // the shoulder (the neck's tip that far inside).
          if (!frames_.empty() && frames_.back().neck.y > kNeckLength - 0.0015) creep_slow_ = true;
          creep_s_ += (creep_slow_ ? 0.2 : 1.0) * kCreepSpeed * kStep;
          const double s = std::min(kCreepMax + 0.001, creep_s_);
          const Vec3 d = base * ((-s) * insert_dir_);
          hold_ = creep_from_;
          hold_[0] += d.y;
          hold_[1] += d.x;
          hold_[2] += d.z;
          const AxisServo y = ServoOf(0);
          hold_[0] = std::clamp(hold_[0], axes.q[0] - kInsertForce / y.kp,
                                axes.q[0] + kInsertForce / y.kp);
          const bool stalled = std::abs(axes.f[0]) >= 0.8 * kInsertForce && std::abs(axes.v[0]) < 0.005;
          unloaded_steps_ = stalled ? unloaded_steps_ + 1 : 0;
          if (unloaded_steps_ >= 20 && !frames_.empty() &&
              frames_.back().neck.y < kNeckLength - 0.003) {
            failure_ = "insert: jammed on the neck's tip";
          } else if (unloaded_steps_ >= 20) {
            // Hold at the shoulder with half the limit as preload.
            hold_ = creep_from_;
            hold_[0] = axes.q[0];
            push_sign_ = d.y < 0 ? -1 : 1;
            hold_[1] = axes.q[1];
            hold_[2] = axes.q[2];
            Enter(7, t);
            sub_ = 0;
          } else if (s > kCreepMax) {
            failure_ = "insert: no shoulder within the creep";
          }
        }
        break;
      case 7:
        if (sub_ == 0 && Average(phase_start_, 3, &sense)) {
          const double reach = kFarY - kEndY;
          const double pitch = std::atan2(sense.saddle.z, reach);
          const double yaw = -std::atan2(sense.saddle.x, reach);
          const Mat3 turn = Rz(yaw) * Rx(pitch);
          const Vec3 end{0, kEndY, 0};
          auto to = PoseToAxes(turn, end - turn * end, hold_);
          to[0] = hold_[0];  // keep the preload along Y
          StartMotion(t, hold_, to, true);
          sub_ = 1;
        } else if (sub_ == 1 && t >= motion_.end) {
          moving_ = false;
          sub_ = 2;
          unloaded_steps_ = 0;
          std::fill(std::begin(admit_v_), std::end(admit_v_), 0.0);
        } else if (sub_ == 2) {
          for (int a = 1; a <= 4; ++a) {
            const double want =
                std::clamp(-force_lp_[a] / kAdmittance[a], -kAdmitSpeed[a], kAdmitSpeed[a]);
            const double dv = std::clamp(want - admit_v_[a], -kAccel[a] * kStep, kAccel[a] * kStep);
            admit_v_[a] += dv;
            hold_[a] += admit_v_[a] * kStep;
          }
          const double l = kHoldHalfSpan;
          const auto& f = force_lp_;
          const double z3 = (f[2] - f[4] / l) / 2, z7 = (f[2] + f[4] / l) / 2;
          const double x3 = (f[1] + f[3] / l) / 2, x7 = (f[1] - f[3] / l) / 2;
          const bool low =
              std::max({std::abs(z3), std::abs(z7), std::abs(x3), std::abs(x7)}) < 0.8 * kUnloaded;
          unloaded_steps_ = low ? unloaded_steps_ + 1 : 0;
          if (unloaded_steps_ >= 50) {
            Enter(8, t);
            Enter(9, t);
            Enter(9, t);
            release_ = true;
          }
        }
        break;
      default:
        break;
    }
  }
  std::array<double, kAxes> ctrl = hold_;
  if (moving_) {
    std::array<double, kAxes> q{}, v{}, a{};
    Reference(t, &q, &v, &a);
    for (int i = 0; i < kAxes; ++i) {
      const AxisServo s = ServoOf(i);
      ctrl[i] = q[i] + (s.kv * v[i] + s.inertia * a[i]) / s.kp;
    }
    if (t >= motion_.end) moving_ = false;
  }
  if (phase_ == 7 && sub_ == 2) {
    for (int i = 1; i <= 4; ++i) ctrl[i] = hold_[i] + ServoOf(i).kv * admit_v_[i] / ServoOf(i).kp;
  }
  if (phase_ >= 7 && !release_) ctrl[0] = axes.q[0] + push_sign_ * 0.5 * kInsertForce / ServoOf(0).kp;
  if (phase_ == 6 && !comp_frozen_) {
    // Cancel the portal's rotation about its ground pivot at the bay's end,
    // across and in height only (along the axis the stall finds the shoulder;
    // moving Y would pitch the portal further): pitch about X moves z by p y,
    // roll about Y moves (x, z) by (r z, -r x). Frozen once the camera sees
    // the neck 10 mm inside the bore: from there the joint guides the end,
    // and pushing it would pitch the portal through the joint.
    const double p = axes.portal_pitch - pitch0_, r = axes.portal_roll - roll0_;
    const Vec3 end = Vec3{hold_[1], hold_[0], settings_.carriage_height + hold_[2]} +
                     Rz(hold_[3]) * Rx(hold_[4]) * Vec3{0, kEndY, 0};
    comp_x_ = -r * end.z;
    comp_z_ = -p * end.y + r * end.x;
    if (!frames_.empty() && frames_.back().neck.y > 0.010) comp_frozen_ = true;
  }
  if (phase_ == 6) {
    ctrl[1] += comp_x_;
    ctrl[2] += comp_z_;
  }
  return ctrl;
}

}  // namespace cell::field_placement
