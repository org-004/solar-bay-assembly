#include "field_placement/seat_trace.h"

#include <atomic>
#include <cmath>
#include <cstdlib>

#include "field_placement/joint_model.h"

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;

Vec3 Pos(const double* p) { return {p[0], p[1], p[2]}; }
Mat3 Rot(const double* r) { return {{{r[0], r[1], r[2]}, {r[3], r[4], r[5]}, {r[6], r[7], r[8]}}}; }
double Dot(const Vec3& a, const Vec3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

// The rim's least gap to the shoulder plane along the shoulder's axis (truth).
double TrueGap(const mjData* d, int s_end, int s_shoulder) {
  const Mat3 re = Rot(d->site_xmat + 9 * s_end), rs = Rot(d->site_xmat + 9 * s_shoulder);
  const Vec3 e = Pos(d->site_xpos + 3 * s_end), sh = Pos(d->site_xpos + 3 * s_shoulder);
  double g = 1e9;
  for (int k = 0; k < 360; ++k) {
    const double phi = 2 * kPi * k / 360;
    const Vec3 rim = e + re * Vec3{kTubeRadius * std::cos(phi), 0, kTubeRadius * std::sin(phi)};
    g = std::fmin(g, (Transpose(rs) * (rim - sh)).y);
  }
  return g;
}

// One frame's rim gap, as PlacementController::RimGap over one frame.
double FrameGap(const CameraFrame& f) {
  const Vec3 a{f.neck_rot[0][1], f.neck_rot[1][1], f.neck_rot[2][1]};
  return kNeckLength - Dot(a, f.neck) - kTubeRadius * std::sqrt(a.x * a.x + a.z * a.z);
}

}  // namespace

SeatTrace::SeatTrace(const mjModel* m, int modules, int index) {
  const char* p = std::getenv("P6_EST");
  if (p == nullptr) return;
  static std::atomic<int> runs{0};  // a run of the process, so that two runs of one draw (--baseline) keep apart
  path_ = std::string(p) + "_" + std::to_string(modules) + "_" + std::to_string(index) + "_" + std::to_string(runs++);
  s_end_ = mj_name2id(m, mjOBJ_SITE, "end_face");
  s_shoulder_ = mj_name2id(m, mjOBJ_SITE, "shoulder");
  b_rover_ = mj_name2id(m, mjOBJ_BODY, "rover");
  b_drive_ = mj_name2id(m, mjOBJ_BODY, "drive");
}

SeatTrace::~SeatTrace() {
  if (out_ != nullptr) std::fclose(out_);
}

void SeatTrace::Step(double t, const PlacementController& c, const std::vector<CameraFrame>& delivered,
                     const AxisReading& r, const mjData* d) {
  if (path_.empty()) return;
  const int phase = c.phase();
  if (phase < 6 || (phase == 7 && t7_ >= 0 && t > t7_ + 0.4) || phase > 7) return;
  if (phase == 7 && t7_ < 0) t7_ = t;
  const Vec3 e = Pos(d->site_xpos + 3 * s_end_);
  const Vec3 rv = Pos(d->xpos + 3 * b_rover_), dv = Pos(d->xpos + 3 * b_drive_);
  if (!started_) {
    started_ = true;
    out_ = std::fopen(path_.c_str(), "w");
    const Mat3 rs = Rot(d->site_xmat + 9 * s_shoulder_);
    axis_ = {rs[0][1], rs[1][1], rs[2][1]};
    e0_ = e;
    r0_ = rv;
    d0_ = dv;
    if (out_ != nullptr)
      std::fprintf(out_, "t ph part s v end enc fgap fstamp along_f along_a pitch q0 v0 g_true x_end x_rover x_drive\n");
  }
  if (out_ == nullptr) return;
  double fgap = -1, fstamp = -1;
  if (!delivered.empty() && !delivered.back().coarse) {
    fgap = FrameGap(delivered.back());
    fstamp = delivered.back().stamp;
  }
  const PlacementController::P6State& st = c.p6_state();
  std::fprintf(out_, "%.4f %d %d %.7f %.6f %.7f %.7f %.7f %.4f %.2f %.4f %.8f %.7f %.6f %.7f %.7f %.7f %.7f\n", t, phase,
               st.part, st.s, st.v, st.end, c.SlideOf(r.q), fgap, fstamp, r.along_force, r.along_accel, r.rover_pitch,
               r.q[0], r.v[0], TrueGap(d, s_end_, s_shoulder_), -Dot(e - e0_, axis_), -Dot(rv - r0_, axis_),
               -Dot(dv - d0_, axis_));
}

}  // namespace cell::field_placement
