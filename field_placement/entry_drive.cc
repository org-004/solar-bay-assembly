// The entry driven in the scene; see entry_drive.h.
#include "field_placement/entry_drive.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <string>
#include <vector>

#include "core/mj_handles.h"
#include "field_placement/entry_sway.h"
#include "field_placement/joint_model.h"
#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"
#include "field_placement/rover_machine.h"
#include "field_placement/row_drive.h"

namespace cell::field_placement {
namespace {

constexpr double kControlStep = 0.0005;   // s, as the placement's controller
constexpr double kClearanceStep = 0.010;  // s between C16's checks
// C16's geometry (162's figures, der 140 unless said): the body's plan
// swept with its wheels at lock (1.60 m wide; the envelope's 1.40 m body),
// a pile's section (0.150 m square), saddle B's plan (0.250 m square, ours
// in 162) and its top 0.038 m over the seated axis, the modules' underside
// 0.124 m and top 0.154 m over the tube's axis, the bay 2.382 m wide
// (parts.md), the neck's radius at most the bore's.
constexpr double kSweptWidth = 1.60;
constexpr double kPileHalf = 0.075;
constexpr double kSaddleHalf = 0.125;
constexpr double kSaddleTop = 0.038;
constexpr double kModuleUnder = 0.124, kModuleTop = 0.154;
constexpr double kBayHalfWidth = 1.191;
// Task 418: a mast's section with its cradle (0.20 m square, ours), which
// stands through the placed modules' plane while the bay it holds is raised.
constexpr double kMastHalf = 0.10;

using P2 = std::array<double, 2>;
using Quad = std::array<P2, 4>;

int Id(const mjModel* m, mjtObj type, const char* name) {
  const int id = mj_name2id(m, type, name);
  if (id < 0) std::fprintf(stderr, "entry: no %s\n", name);
  return id;
}
Vec3 Site(const mjData* d, int s) {
  return {d->site_xpos[3 * s], d->site_xpos[3 * s + 1], d->site_xpos[3 * s + 2]};
}
Vec3 Unit(Vec3 v) {
  const double n = std::sqrt(v.x * v.x + v.y * v.y + v.z * v.z);
  return n > 0 ? (1.0 / n) * v : v;
}

// A plan rectangle from `from` along the unit plan direction (ux, uy) for
// `length` (or centred on it when centred), `half` either side.
Quad Rect(double cx, double cy, double ux, double uy, double back, double ahead, double half) {
  const double nx = -uy, ny = ux;
  return {P2{cx - back * ux - half * nx, cy - back * uy - half * ny},
          P2{cx + ahead * ux - half * nx, cy + ahead * uy - half * ny},
          P2{cx + ahead * ux + half * nx, cy + ahead * uy + half * ny},
          P2{cx - back * ux + half * nx, cy - back * uy + half * ny}};
}
Quad Square(double cx, double cy, double half) { return Rect(cx, cy, 1, 0, half, half, half); }

double PointSegment(P2 p, P2 a, P2 b) {
  const double dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy;
  const double t = l == 0 ? 0 : std::clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l, 0.0, 1.0);
  return std::hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
}
// 162's pdist: the least distance between two convex quads in plan, -1 when they overlap.
double QuadDistance(const Quad& p, const Quad& q) {
  bool apart = false;
  for (const Quad* poly : {&p, &q}) {
    for (int i = 0; i < 4 && !apart; ++i) {
      const P2 a = (*poly)[i], b = (*poly)[(i + 1) % 4];
      const double nx = a[1] - b[1], ny = b[0] - a[0];
      double lo1 = 1e18, hi1 = -1e18, lo2 = 1e18, hi2 = -1e18;
      for (const P2& v : p)
        lo1 = std::min(lo1, nx * v[0] + ny * v[1]), hi1 = std::max(hi1, nx * v[0] + ny * v[1]);
      for (const P2& v : q)
        lo2 = std::min(lo2, nx * v[0] + ny * v[1]), hi2 = std::max(hi2, nx * v[0] + ny * v[1]);
      if (hi1 < lo2 || hi2 < lo1) apart = true;
    }
  }
  if (!apart) return -1;
  double best = 1e18;
  for (int i = 0; i < 4; ++i)
    for (int j = 0; j < 4; ++j) {
      best = std::min(best, PointSegment(p[i], q[j], q[(j + 1) % 4]));
      best = std::min(best, PointSegment(q[i], p[j], p[(j + 1) % 4]));
    }
  return best;
}

struct Ids {
  int end_face, far_point, shoulder, neck_tip, saddle_a, saddle_b, rover;
  // Task 418 (-1 where the scene has none): the placed end's leading point,
  // the next bay's pile, the drive's centre, its motor and its other mouth.
  int target = -1, pile_c = -1, drive = -1, motor = -1, other = -1;
};

// Task 418: C16 of a carried strip (from `from` along the unit `axis` over
// `length`, `half` either side, its underside `under` over the axis) to an
// obstacle's plan `q` whose top stands at `top`: in plan when apart, else
// the least height of the underside over the obstacle (pieces of 50 mm).
double Over(Vec3 from, Vec3 axis, double length, double half, double under, const Quad& q,
            double top) {
  const double ph = std::hypot(axis.x, axis.y), ux = axis.x / ph, uy = axis.y / ph;
  const double plan = QuadDistance(Rect(from.x, from.y, ux, uy, 0, length, half), q);
  if (plan >= kC16) return plan;
  // Within C16 in plan: the larger of the plan's and the height over the pieces within C16 of it.
  constexpr double kPiece = 0.05;
  double least = 1e9;
  for (double s = 0; s < length; s += kPiece) {
    const Vec3 a = from + s * axis, b = from + std::min(length, s + kPiece) * axis;
    if (QuadDistance(Rect(a.x, a.y, ux, uy, 0, kPiece, half), q) < kC16)
      least = std::min(least, std::min(a.z, b.z) + under - top);
  }
  return least < 1e8 ? std::max(plan, least) : plan;
}

Vec3 SiteY(const mjData* d, int s) {
  return {d->site_xmat[9 * s + 1], d->site_xmat[9 * s + 4], d->site_xmat[9 * s + 7]};
}

// Task 418: the masts' sections (at the masts' midpoint +-HoldHalfSpan()
// along the rover's heading) to a plan, the least of the two.
double MastsTo(const mjData* d, const Ids& id, const Quad& q) {
  const double* rm = d->xmat + 9 * id.rover;
  const double hn = std::hypot(rm[1], rm[4]), hx = rm[1] / hn, hy = rm[4] / hn;
  const double cx = d->xpos[3 * id.rover], cy = d->xpos[3 * id.rover + 1], l = HoldHalfSpan();
  double least = 1e9;
  for (const double s : {-l, l})
    least = std::min(
        least,
        QuadDistance(Rect(cx + s * hx, cy + s * hy, hx, hy, kMastHalf, kMastHalf, kMastHalf), q));
  return least;
}

// Task 418: C16 to the placed end when the new bay's neck leads (the placed
// bay's plain end, its tube's last metre and its modules) or to the drive
// (its adapter, body and motor, and the first bay already on its other
// side), from the carried bay (its leading point `end`, `axis` toward its
// far point, its tube `reach` long) and the rover's body and masts.
void PlacedEnd(const mjData* d, const Ids& id, const BayFigures& bay, Vec3 end, Vec3 axis,
               double reach, EntryReport* r) {
  auto placed = [&](double c, const char* what) {
    if (c < r->placed_mm) r->placed_mm = c, r->placed_what = what, r->placed_t = d->time;
  };
  const Vec3 tg = Site(d, id.target),
             q = SiteY(d, id.target);  // q: along the placed end, toward the joint
  const double qh = std::hypot(q.x, q.y), qx = q.x / qh, qy = q.y / qh;
  auto carried = [&](const Quad& o, double top, const char* tube, const char* modules) {
    placed(1e3 * Over(end, axis, reach, kTubeRadius, -kTubeRadius, o, top), tube);
    placed(1e3 * Over(end, axis, reach, kBayHalfWidth, kModuleUnder, o, top), modules);
  };
  if (id.drive < 0) {  // a placed bay's plain end: its tube's last metre and its modules
    placed(1e3 * Over(end, axis, 1.0, kTubeRadius, -kTubeRadius,
                      Rect(tg.x, tg.y, qx, qy, 1.0, 0, kTubeRadius), tg.z + kTubeRadius),
           "tube to placed tube");
    const Quad theirs = Rect(tg.x, tg.y, qx, qy, bay.length, 0, kBayHalfWidth);
    carried(theirs, tg.z + kModuleTop, "tube to placed modules", "modules to placed modules");
    placed(1e3 * MastsTo(d, id, theirs), "mast to placed modules");
    return;
  }
  // The drive: its adapter's sleeve, its body, its motor (row_drive.h).
  placed(1e3 * Over(end, axis, reach, kTubeRadius, -kTubeRadius,
                    Rect(tg.x, tg.y, qx, qy, kTtaMouth - kDriveHalfAlong, 0, kTtaRadius),
                    tg.z + kTtaRadius),
         "tube to the drive's adapter");
  const Vec3 dc = Site(d, id.drive), mc = Site(d, id.motor), om = Site(d, id.other);
  const Quad body = Rect(dc.x, dc.y, qx, qy, kDriveHalfAlong, kDriveHalfAlong, kDriveHalfAcross);
  const Quad motor =
      Rect(mc.x, mc.y, qx, qy, kMotorHalfAlong, kMotorHalfAlong, (kMotorFar - kMotorNear) / 2);
  const double motor_half_h = (kMotorAbove + kMotorBelow) / 2;
  carried(body, dc.z + kDriveHalfHeight, "tube to the drive's body", "modules to the drive's body");
  carried(motor, mc.z + motor_half_h, "tube to the drive's motor", "modules to the drive's motor");
  {  // The rover's body (its plan swept at lock, under its height) to the drive's body and motor.
    const double* rm = d->xmat + 9 * id.rover;
    const double hn = std::hypot(rm[1], rm[4]);
    const Quad rover = Rect(d->xpos[3 * id.rover], d->xpos[3 * id.rover + 1], rm[1] / hn,
                            rm[4] / hn, Rover().length / 2, Rover().length / 2, kSweptWidth / 2);
    const double top = d->xpos[3 * id.rover + 2] + Rover().height;
    placed(1e3 * std::max(QuadDistance(rover, body), dc.z - kDriveHalfHeight - top),
           "body to the drive's body");
    placed(1e3 * std::max(QuadDistance(rover, motor), mc.z - motor_half_h - top),
           "body to the drive's motor");
  }
  // The first bay on the drive's other side: its tube from the other mouth, its modules from
  // kOtherModulesFrom on.
  carried(Rect(om.x, om.y, qx, qy, bay.length, 0, kTubeRadius), om.z + kTubeRadius,
          "tube to the other side's tube", "modules to the other side's tube");
  const Quad theirs = Rect(om.x - kOtherModulesFrom * qx, om.y - kOtherModulesFrom * qy, qx, qy,
                           bay.length, 0, kBayHalfWidth);
  carried(theirs, om.z + kModuleTop, "tube to the other side's modules",
          "modules to the other side's modules");
  placed(1e3 * MastsTo(d, id, theirs), "mast to the other side's modules");
}

// Task 254: `lean` the plumb piles' offset in plan per metre down (gravity's
// plan part over its normal part; zero on flat ground).
void Clearances(const mjData* d, const Ids& id, const BayFigures& bay, P2 lean, EntryReport* r) {
  const double t = d->time;
  auto pile = [&](double c, const char* what) {
    if (c < r->pile_mm) r->pile_mm = c, r->pile_what = what, r->pile_t = t;
  };
  auto placed = [&](double c, const char* what) {
    if (c < r->placed_mm) r->placed_mm = c, r->placed_what = what, r->placed_t = t;
  };
  // The body in plan (its heading the rover body's Y column) to the piles.
  const double* rm = d->xmat + 9 * id.rover;
  const double hx = rm[1], hy = rm[4], hn = std::hypot(hx, hy);
  const double cx = d->xpos[3 * id.rover], cy = d->xpos[3 * id.rover + 1];
  const double half_l = Rover().length / 2;
  const Quad body = Rect(cx, cy, hx / hn, hy / hn, half_l, half_l, kSweptWidth / 2);
  const Vec3 sa = Site(d, id.saddle_a), sb = Site(d, id.saddle_b);
  // Task 254: a plumb pile on sloped ground leans in the ground's frame:
  // its section at the body's bottom and at its top.
  for (const double z : {Rover().ground_clearance, Rover().height}) {
    const double da = sa.z - z, db = sb.z - z;
    pile(1e3 * QuadDistance(body, Square(sa.x + da * lean[0], sa.y + da * lean[1], kPileHalf)),
         "body to pile A");
    pile(1e3 * QuadDistance(body, Square(sb.x + db * lean[0], sb.y + db * lean[1], kPileHalf)),
         "body to pile B");
    if (id.pile_c >= 0) {  // task 418: the next bay's pile, but at a row's end
      const Vec3 sc = Site(d, id.pile_c);
      const double dc = sc.z - z;
      pile(1e3 * QuadDistance(body, Square(sc.x + dc * lean[0], sc.y + dc * lean[1], kPileHalf)),
           "body to pile C");
    }
  }
  // The carried tube: its plain end and its axis toward the far point.
  const Vec3 end = Site(d, id.end_face), far = Site(d, id.far_point);
  const Vec3 axis = Unit(far - end);
  const double ph = std::hypot(axis.x, axis.y), ux = axis.x / ph, uy = axis.y / ph;
  const double reach = bay.length - kNeckLength;  // the tube's length, plain end to shoulder
  // Saddle B: plan to the tube, or its top under the tube's bottom there.
  {
    const double plan = QuadDistance(Rect(end.x, end.y, ux, uy, 0, reach, kTubeRadius),
                                     Square(sb.x, sb.y, kSaddleHalf));
    const double u = (sb.x - end.x) * ux + (sb.y - end.y) * uy;
    const Vec3 over = end + (u / ph) * axis;
    const double vertical = over.z - kTubeRadius - (sb.z + kSaddleTop);
    pile(1e3 * std::max(plan, vertical), "tube to saddle B");
  }
  if (bay.neck_leads || id.drive >= 0) {  // task 418: the neck leads, or the drive (row_drive.h)
    PlacedEnd(d, id, bay, end, axis, reach, r);
    return;
  }
  // The placed bay: its neck (shoulder to tip) and its tube's last metre.
  const Vec3 sh = Site(d, id.shoulder), tip = Site(d, id.neck_tip);
  const Vec3 placed_axis = Unit(tip - sh);
  const double qx = placed_axis.x / std::hypot(placed_axis.x, placed_axis.y);
  const double qy = placed_axis.y / std::hypot(placed_axis.x, placed_axis.y);
  // 162's form: in plan, or the tube's bottom over the neck's (or the placed tube's) top.
  {
    const Quad tube = Rect(end.x, end.y, ux, uy, 0, 1.0, kTubeRadius);
    const double neck_plan =
        QuadDistance(tube, Rect(sh.x, sh.y, qx, qy, 0, kNeckLength, kBoreRadius));
    const double neck_top = std::max(sh.z, tip.z) + kBoreRadius;
    placed(1e3 * std::max(neck_plan, end.z - kTubeRadius - neck_top), "tube to neck");
    const double tube_plan = QuadDistance(tube, Rect(sh.x, sh.y, qx, qy, 1.0, 0, kTubeRadius));
    placed(1e3 * std::max(tube_plan, end.z - kTubeRadius - (sh.z + kTubeRadius)),
           "tube to placed tube");
  }
  {  // The modules: in plan, or the carried underside over the placed top.
    const double qh = std::hypot(placed_axis.x, placed_axis.y);
    const Quad mine = Rect(end.x, end.y, ux, uy, 0, reach, kBayHalfWidth);
    const Quad theirs =
        Rect(sh.x, sh.y, placed_axis.x / qh, placed_axis.y / qh, bay.length, 0, kBayHalfWidth);
    const double vertical = (end.z + kModuleUnder) - (sh.z + kModuleTop);
    placed(1e3 * std::max(QuadDistance(mine, theirs), vertical), "modules to placed modules");
    // Task 418: the carried tube over the placed modules and the masts through their plane (an
    // entry heading away).
    placed(1e3 * Over(end, axis, reach, kTubeRadius, -kTubeRadius, theirs, sh.z + kModuleTop),
           "tube to placed modules");
    placed(1e3 * MastsTo(d, id, theirs), "mast to placed modules");
  }
}

// Task 236, the report only: the bay's ends (plain end's face, far point)
// over the last `window` control steps, and their largest half-range (mm).
using Ends = std::array<double, 6>;
void TruthWindow(const mjData* d, const Ids& id, int window, std::deque<Ends>* w) {
  Ends e;
  for (int c = 0; c < 3; ++c)
    e[c] = d->site_xpos[3 * id.end_face + c], e[3 + c] = d->site_xpos[3 * id.far_point + c];
  w->push_back(e);
  while (static_cast<int>(w->size()) > window) w->pop_front();
}
double HalfRange(const std::deque<Ends>& w, std::string* where) {
  static const char* names[6] = {"plain end across", "plain end along", "plain end vertical",
                                 "far point across", "far point along", "far point vertical"};
  double half = 0;
  for (int c = 0; c < 6; ++c) {
    double lo = 1e9, hi = -1e9;
    for (const Ends& v : w) lo = std::min(lo, v[c]), hi = std::max(hi, v[c]);
    if (500 * (hi - lo) > half) {
      half = 500 * (hi - lo);
      if (where != nullptr) *where = names[c];
    }
  }
  return half;
}

}  // namespace

std::vector<double> SetEntryStart(const mjModel* m, mjData* d, const EntryPlan& plan) {
  const EntryPose p = plan.PoseAt(0);
  const double rise = plan.RiseAt(0);
  auto set = [&](const char* joint, double v) {
    d->qpos[m->jnt_qposadr[Id(m, mjOBJ_JOINT, joint)]] = v;
  };
  set("entry_x", p.x);
  set("car_y", p.y);
  set("entry_yaw", p.yaw);
  set("car_z", rise);
  // The bay's joints (slides in the hand-over frame, then its yaw) as the carriage's.
  set("bay_x", p.x);
  set("bay_y", p.y);
  set("bay_z", rise);
  set("bay_yaw", p.yaw);
  mj_forward(m, d);
  std::vector<double> ctrl(m->nu, 0.0);
  ctrl[0] = p.y;
  ctrl[2] = rise;
  ctrl[6] = p.x;
  ctrl[7] = p.yaw;
  return ctrl;
}

EntryReport DriveEntry(const mjModel* m, mjData* d, const EntryPlan& plan, const BayFigures& bay,
                       bool settle, const SwayDamperSettings& damping, std::uint32_t seed,
                       const std::function<void()>& each_step, ImuTrack* imu) {
  EntryReport r;
  r.driven = true;
  r.planned_s = plan.seconds();
  r.path_m = plan.length();
  r.peak_steer_deg = plan.peak_steer() * 180 / 3.14159265358979323846;
  const int q_x = m->jnt_qposadr[Id(m, mjOBJ_JOINT, "entry_x")],
            q_y = m->jnt_qposadr[Id(m, mjOBJ_JOINT, "car_y")];
  const int q_w = m->jnt_qposadr[Id(m, mjOBJ_JOINT, "entry_yaw")],
            q_z = m->jnt_qposadr[Id(m, mjOBJ_JOINT, "car_z")];
  const int v_y = m->jnt_dofadr[Id(m, mjOBJ_JOINT, "car_y")];
  const int v_x = m->jnt_dofadr[Id(m, mjOBJ_JOINT, "entry_x")];
  const Ids id{Id(m, mjOBJ_SITE, "lead"),
               Id(m, mjOBJ_SITE, "far_point"),
               Id(m, mjOBJ_SITE, "shoulder"),
               Id(m, mjOBJ_SITE, "neck_tip"),
               Id(m, mjOBJ_SITE, "saddle_a"),
               Id(m, mjOBJ_SITE, "saddle_b"),
               Id(m, mjOBJ_BODY, "rover"),
               mj_name2id(m, mjOBJ_SITE, "target"),
               mj_name2id(m, mjOBJ_SITE, "pile_c"),
               mj_name2id(m, mjOBJ_SITE, "drive_centre"),
               mj_name2id(m, mjOBJ_SITE, "drive_motor"),
               mj_name2id(m, mjOBJ_SITE, "other_mouth")};
  // Each servo's kv / kp: its command leads by the speed times it.
  auto lead = [&](int a) {
    return -m->actuator_biasprm[a * mjNBIAS + 2] / m->actuator_gainprm[a * mjNGAIN];
  };
  const double lead_y = lead(0), lead_z = lead(2), lead_x = lead(6), lead_w = lead(7);
  const double mass_y = ServoOf(0, bay).inertia / ServoOf(0, bay).kp,
               mass_z = ServoOf(2, bay).inertia / ServoOf(2, bay).kp;
  const int substeps = std::max(1, static_cast<int>(std::lround(kControlStep / m->opt.timestep)));
  const int check_every = static_cast<int>(std::lround(kClearanceStep / kControlStep));
  // Task 236: the swivel damps the yaw sway from the grip's gyro (entry_sway.h).
  const int gyro = m->sensor_adr[Id(m, mjOBJ_SENSOR, "grip_gyro")];
  const int acc = m->sensor_adr[Id(m, mjOBJ_SENSOR, "grip_acc")];
  auto Rates = [&](const mjData* dd) {
    return std::array<double, 3>{dd->sensordata[gyro], dd->sensordata[gyro + 1],
                                 dd->sensordata[gyro + 2]};
  };
  auto Forces = [&](const mjData* dd) {
    return std::array<double, 3>{dd->sensordata[acc], dd->sensordata[acc + 1],
                                 dd->sensordata[acc + 2]};
  };
  SwayDamper damper(damping, bay.length / 2 + std::abs(bay.CgOffset()), kControlStep, seed);
  const int window = static_cast<int>(std::lround(1.0 / (damping.across_hz * kControlStep)));
  std::deque<Ends> truth;                                        // the report's
  double* range = const_cast<mjModel*>(m)->actuator_forcerange;  // a0's, restored after the motion
  // Task 254: a0's range is centred on the grade's static load (DriveGradeForce);
  // the traction counts net of it, the piles lean with gravity.
  const double grade_n = (range[0] + range[1]) / 2, range_lo = range[0], range_hi = range[1];
  const double* g = m->opt.gravity;
  const P2 lean{g[0] / -g[2], g[1] / -g[2]};
  const double end = plan.seconds();
  // Task 311: the entry's trace (ENTRY_TRACE=path, off unless set) and a hand-over a fixed time
  // after the motion (ENTRY_SETTLE_FIXED=s, a probe; off unless set).
  const char* trace_path = std::getenv("ENTRY_TRACE");
  std::FILE* trace =
      trace_path != nullptr
          ? std::fopen((std::string(trace_path) + std::to_string(bay.modules)).c_str(), "w")
          : nullptr;
  const char* settle_fixed = std::getenv("ENTRY_SETTLE_FIXED");
  const double fixed_settle = settle_fixed != nullptr ? std::atof(settle_fixed) : -1;
  auto trace_row = [&](long step, int stage) {
    if (trace == nullptr || step % 4 != 0) return;
    const std::array<double, 5> p = damper.SwayParts();
    std::fprintf(trace, "%.4f %d %.5f %.4f %.4f %.4f %.4f %.4f", d->time, stage,
                 plan.SpeedAt(d->time), 1e3 * p[0], 1e3 * p[1], 1e3 * p[2], 1e3 * p[3], 1e3 * p[4]);
    for (int c = 0; c < 3; ++c) std::fprintf(trace, " %.6f", d->site_xpos[3 * id.end_face + c]);
    for (int c = 0; c < 3; ++c) std::fprintf(trace, " %.6f", d->site_xpos[3 * id.far_point + c]);
    std::fprintf(trace, " %.6f %.6f %.1f %.1f %.6f\n", d->qpos[q_y], d->qpos[q_x],
                 d->actuator_force[2], d->actuator_force[4], d->ctrl[4]);
  };
  for (long step = 0; d->time < end - 1e-9; ++step) {
    trace_row(step, 0);
    {  // The planned heading rate where the drive is (its odometry), then the swivel's command.
      const EntryPose at = plan.PoseAt(plan.PathAtY(d->qpos[q_y]));
      auto y_plan = [&](double u) {
        return plan.PoseAt(plan.PathAt(u)).y;
      };  // task 388 (R5): its acceleration
      const double h = 1e-3,
                   a_plan =
                       (y_plan(d->time + h) - 2 * y_plan(d->time) + y_plan(d->time - h)) / (h * h);
      d->ctrl[3] = damper.Step(Rates(d), Forces(d), at.dyaw * d->qvel[v_y] / at.dy, a_plan);
      if (imu != nullptr)
        imu->Step(d->time + kControlStep, damper.rate_sensed(), damper.force_sensed()[1],
                  kControlStep);
    }
    for (int k = 0; k < substeps; ++k) {
      // Every physics step (the drive's and the steering's own loops, ours):
      // a command held over the controller's 0.5 ms would lag the path by
      // the speed times it, 50 kN of sawtooth in the 4e8 N/m steering.
      const double t = d->time + 0.5 * m->opt.timestep;
      // The drive: the shaped position along the path, in time, with the
      // controller's feedforward (placement_control.cc: kv v + inertia a, over kp).
      auto y_at = [&](double u) { return plan.PoseAt(plan.PathAt(u)).y; };
      const double h = 1e-3, y0 = y_at(t), y_p = y_at(t + h), y_m = y_at(t - h);
      d->ctrl[0] = y0 + lead_y * (y_p - y_m) / (2 * h) + mass_y * (y_p - 2 * y0 + y_m) / (h * h);
      // The steering: the path's geometry where the drive is.
      const double s_now = plan.PathAtY(d->qpos[q_y]);
      const EntryPose at = plan.PoseAt(s_now);
      const double s_dot = d->qvel[v_y] / at.dy;
      d->ctrl[6] = at.x + lead_x * at.dx * s_dot;
      d->ctrl[7] = at.yaw + lead_w * at.dyaw * s_dot;
      // The masts: 162's lowering.
      const double z0 = plan.RiseAt(t), z_p = plan.RiseAt(t + h), z_m = plan.RiseAt(t - h);
      d->ctrl[2] = z0 + lead_z * (z_p - z_m) / (2 * h) + mass_z * (z_p - 2 * z0 + z_m) / (h * h);
      d->ctrl[5] = 0;                // ctrl[3]: the swivel, above
      d->ctrl[1] = damper.across();  // task 311: the side-shift (0 unless damp_across)
      d->ctrl[4] = damper.pitch();   // task 311: the carriage's pitch (0 unless damp_pitch)
      // The drive's 2.5 kN is its traction along the heading: a0 (along the
      // row) is let carry the share of the cornering force the steering's a6
      // (across the row) does not, at a6's force in this step (its servo's
      // law on the state the step starts from).
      {
        const double yaw = d->qpos[q_w], c = std::cos(yaw), sn = std::sin(yaw);
        const double f6 = m->actuator_gainprm[6 * mjNGAIN] * d->ctrl[6] +
                          m->actuator_biasprm[6 * mjNBIAS + 1] * d->qpos[q_x] +
                          m->actuator_biasprm[6 * mjNBIAS + 2] * d->qvel[v_x];
        // 1 N under it (task 236; 215 had 1 mN): the cap is set on the state the
        // step starts from, and the swivel's damping moved the step's traction
        // to 2,500.01 N in a fifth of the draws.
        const double share = f6 * sn, limit = kDriveForce - 1.0;
        range[0] = (share - limit) / c + grade_n;
        range[1] = (share + limit) / c + grade_n;
      }
      mj_step(m, d);
      each_step();
      const double* f = d->actuator_force;
      const double yaw = d->qpos[q_w];
      // Forward is (sin yaw, -cos yaw) (entry_path.h); across is its normal.
      const double f0 = f[0] - grade_n;
      r.traction_n = std::max(r.traction_n, std::abs(f[6] * std::sin(yaw) - f0 * std::cos(yaw)));
      r.cornering_n = std::max(r.cornering_n, std::abs(f[6] * std::cos(yaw) + f0 * std::sin(yaw)));
      r.drive_n = std::max(r.drive_n, std::abs(f0));
    }
    if (step % check_every == 0) Clearances(d, id, bay, lean, &r);
    TruthWindow(d, id, window, &truth);
  }
  range[0] = range_lo;
  range[1] = range_hi;
  Clearances(d, id, bay, lean, &r);
  r.pose_x_mm = 1e3 * d->qpos[q_x];
  r.pose_y_mm = 1e3 * d->qpos[q_y];
  r.pose_yaw_deg = d->qpos[q_w] * 180 / 3.14159265358979323846;
  r.pose_z_mm = 1e3 * d->qpos[q_z];
  r.motion_s = d->time;
  {
    const std::array<double, 5> parts = damper.SwayParts();
    for (int i = 0; i < 4; ++i) r.motion_parts_mm[i] = 1e3 * parts[i];
  }
  // Task 236: after the motion the swivel keeps damping the sway and the
  // entry hands over at the first control step whose sensed bound over the
  // last window (entry_sway.h) is within its limits, or kSettleMax after
  // the motion when none is, or at once when settle is false. Nothing of the
  // scene's truth decides it. For the report only (never for the decision):
  // the bay's ends' largest half-range over the window after the motion and
  // over the window before the hand-over, as 215 measured it.
  const long most = settle ? std::lround(kSettleMax / kControlStep) : 0;
  double last_over[3] = {-1, -1, -1}, yaw_share[3] = {0, 0, 0};
  for (long k = 0;; ++k) {
    TruthWindow(d, id, window, &truth);
    if (k == window) r.sway_mm = HalfRange(truth, &r.sway_where);
    trace_row(k, 1);
    {  // task 311: the last step each part of the bound was over its limit (ENTRY_BIND, a probe)
      const std::array<double, 5> p = damper.SwayParts();
      const double lim[3] = {damping.across_limit, damping.vertical_limit, damping.along_limit};
      for (int i = 0; i < 3; ++i)
        if (!damper.WindowFull() || p[i] > lim[i])
          last_over[i] = k * kControlStep, yaw_share[i] = p[i] > 0 ? p[3] / p[i] : 0;
    }
    const bool met = fixed_settle >= 0 ? k * kControlStep >= fixed_settle - 1e-9 : damper.Within();
    if (!settle || met || k >= most) {
      if (trace != nullptr) std::fclose(trace);
      r.settled = met;
      r.sensed_sway_mm = 1e3 * damper.SwayBound();
      // The report's truth at the hand-over, as 215 measured it: the window
      // after it with every command held, then the scene put back.
      std::vector<double> state(mj_stateSize(m, mjSTATE_INTEGRATION));
      mj_getState(m, d, state.data(), mjSTATE_INTEGRATION);
      std::deque<Ends> after;
      for (int j = 0; j <= window; ++j) {
        TruthWindow(d, id, window + 1, &after);
        for (int sub = 0; sub < substeps; ++sub) mj_step(m, d);
      }
      mj_setState(m, d, state.data(), mjSTATE_INTEGRATION);
      mj_forward(m, d);
      std::string at;
      r.handover_sway_mm = HalfRange(after, &at);
      if (k < window) r.sway_mm = r.handover_sway_mm, r.sway_where = at;
      break;
    }
    d->ctrl[3] = damper.Step(Rates(d), Forces(d), 0.0);
    if (imu != nullptr)
      imu->Step(d->time + kControlStep, damper.rate_sensed(), damper.force_sensed()[1],
                kControlStep);
    d->ctrl[4] = damper.pitch();
    d->ctrl[1] = damper.across();
    for (int sub = 0; sub < substeps; ++sub) {
      mj_step(m, d);
      each_step();
    }
    if (k % check_every == 0) Clearances(d, id, bay, lean, &r);
  }
  Clearances(d, id, bay, lean, &r);
  r.swivel_deg = damper.swivel() * 180 / 3.14159265358979323846;
  r.seconds = d->time;
  r.settle_s = r.seconds - r.motion_s;
  if (std::getenv("ENTRY_BIND") != nullptr)
    std::fprintf(
        stderr,
        "entry-bind modules %d seed %u settle %.4f last-over across+yaw %.4f (yaw share %.2f) vertical+pitch %.4f along %.4f\n",
        bay.modules, seed, r.settle_s, last_over[0], yaw_share[0], last_over[1], last_over[2]);
  return r;
}

std::string EntryText(const EntryReport& r, const char* in) {
  if (!r.driven) return std::string(in) + "entry: not driven (replayed)\n";
  char text[1600];
  std::snprintf(
      text, sizeof text,
      "%sentry driven in the scene: %.3f s (plan %.3f s; 162's 5.60 s counted its settle to 1 mm), path %.3f m, "
      "steer to %.1f deg at %.0f deg/s\n"
      "%s  drive force (along the row) %.0f N of %.0f; traction along the heading %.0f N, cornering %.0f N\n"
      "%s  motion %.3f s, then settle %.3f s to the hand-over (sensed bound %s its limits: %.2f mm, swivel %+.3f deg); "
      "truth (report only): %.2f mm the window after the hand-over, commands held; %.2f mm (%s) after the motion\n"
      "%s  sensed at the end of the motion (mm): across + yaw %.2f, vertical + pitch %.2f, along %.2f, yaw %.2f\n"
      "%s  at the end of the motion against the hand-over pose: wheels %+.1f mm across, %+.1f mm along, heading %+.3f deg; "
      "carriage %+.1f mm\n"
      "%s  C16 while driving (>= %.0f mm): piles %.1f mm (%s, t %.2f s), placed bay %.1f mm (%s, t %.2f s)\n",
      in, r.seconds, r.planned_s, r.path_m, r.peak_steer_deg,
      Rover().steering_rate * 57.29577951308232, in, r.drive_n, kDriveForce, r.traction_n,
      r.cornering_n, in, r.motion_s, r.settle_s, r.settled ? "within" : "NOT within",
      r.sensed_sway_mm, r.swivel_deg, r.handover_sway_mm, r.sway_mm, r.sway_where.c_str(), in,
      r.motion_parts_mm[0], r.motion_parts_mm[1], r.motion_parts_mm[2], r.motion_parts_mm[3], in,
      r.pose_x_mm, r.pose_y_mm, r.pose_yaw_deg, r.pose_z_mm, in, 1e3 * kC16, r.pile_mm,
      r.pile_what.c_str(), r.pile_t, r.placed_mm, r.placed_what.c_str(), r.placed_t);
  return text;
}

std::string EntrySweepText(const std::vector<EntryReport>& draws) {
  std::vector<double> sec, settle, sway, left, sensed;
  double traction = 0, drive = 0, pile = 1e9, placed = 1e9;
  int pile_draw = 0, placed_draw = 0, unsettled = 0;
  std::string pile_what, placed_what;
  for (size_t i = 0; i < draws.size(); ++i) {
    const EntryReport& r = draws[i];
    if (!r.driven) continue;
    sec.push_back(r.seconds);
    settle.push_back(r.settle_s);
    sway.push_back(r.sway_mm);
    left.push_back(r.handover_sway_mm);
    sensed.push_back(r.sensed_sway_mm);
    if (!r.settled) ++unsettled;
    traction = std::max(traction, r.traction_n);
    drive = std::max(drive, r.drive_n);
    if (r.pile_mm < pile)
      pile = r.pile_mm, pile_draw = static_cast<int>(i), pile_what = r.pile_what;
    if (r.placed_mm < placed)
      placed = r.placed_mm, placed_draw = static_cast<int>(i), placed_what = r.placed_what;
  }
  if (sec.empty()) return "entry: not driven (replayed)\n";
  auto q = [](std::vector<double> v, double f) {
    std::sort(v.begin(), v.end());
    return v[static_cast<size_t>(std::lround(f * static_cast<double>(v.size() - 1)))];
  };
  char text[1000];
  std::snprintf(
      text, sizeof text,
      "entry driven (all draws): seconds median %.3f p95 %.3f max %.3f; settle median %.3f max %.3f s; sway the "
      "motion left median %.2f max %.2f mm, at the hand-over max %.2f mm (truth); sensed bound max %.2f mm (%d not within its limits)\n"
      "entry: drive force max %.0f N, traction along the heading max %.0f N (of %.0f); C16 (>= %.0f mm) least "
      "to the piles %.1f mm (%s, draw %d), to the placed bay %.1f mm (%s, draw %d)\n",
      q(sec, 0.5), q(sec, 0.95), q(sec, 1.0), q(settle, 0.5), q(settle, 1.0), q(sway, 0.5),
      q(sway, 1.0), q(left, 1.0), q(sensed, 1.0), unsettled, drive, traction, kDriveForce,
      1e3 * kC16, pile, pile_what.c_str(), pile_draw, placed, placed_what.c_str(), placed_draw);
  return text;
}

}  // namespace cell::field_placement
