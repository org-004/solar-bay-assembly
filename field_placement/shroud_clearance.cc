// Task 486: C16 of the sun shrouds; see shroud_clearance.h.
#include "field_placement/shroud_clearance.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "field_placement/joint_model.h"
#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"
#include "field_placement/row_drive.h"

namespace cell::field_placement {
namespace {

// entry_drive.cc's C16 figures (162, der 140 unless said there).
constexpr double kPileHalf = 0.075, kSaddleHalf = 0.125, kSaddleTop = 0.038;
constexpr double kModuleUnder = 0.124, kModuleTop = 0.154, kBayHalfWidth = 1.191;
// 441 (der, bay_figures.h): the placed end's first module edge from its plain
// end (first rail 0.160 m, edges 5 mm inside it, ours); the lengths taken.
constexpr double kPlainModuleEdge = 0.155, kPlacedTube = 2.0, kPlacedModules = 3.0;

double Dot(Vec3 a, Vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
double Norm(Vec3 a) { return std::sqrt(Dot(a, a)); }
Vec3 Unit(Vec3 a) { return (1.0 / Norm(a)) * a; }
Vec3 Cross(Vec3 a, Vec3 b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}

// A convex solid: an oriented box (centre c, unit axes u[3], half sizes h)
// or a solid cylinder (from p0 along the unit a for len, radius r).
struct Solid {
  const char* name;
  bool box;
  Vec3 c, u[3], h;
  Vec3 p0, a;
  double len = 0, r = 0, rad = 0;
  Vec3 Project(Vec3 p) const {
    if (box) {
      const Vec3 d = p - c;
      Vec3 q = c;
      const double hh[3] = {h.x, h.y, h.z};
      for (int k = 0; k < 3; ++k) q = q + std::clamp(Dot(d, u[k]), -hh[k], hh[k]) * u[k];
      return q;
    }
    const Vec3 d = p - p0;
    const double t = Dot(d, a), tc = std::clamp(t, 0.0, len);
    const Vec3 radial = d - t * a;
    const double n = Norm(radial), f = n <= r ? 1.0 : r / n;
    return p0 + tc * a + f * radial;
  }
};
Solid Box(const char* name, Vec3 c, Vec3 ux, Vec3 uy, Vec3 uz, Vec3 h) {
  Solid s{name, true, c, {ux, uy, uz}, h, {}, {}};
  s.rad = Norm(h);
  return s;
}
Solid Cylinder(const char* name, Vec3 p0, Vec3 a, double len, double r) {
  Solid s{name, false, p0 + (len / 2) * a, {}, {}, p0, a};
  s.len = len, s.r = r, s.rad = std::hypot(len / 2, r);
  return s;
}

// The least distance (m) by alternating projections; 0 when they meet;
// `beyond` when their bounding spheres are farther apart than that.
double Distance(const Solid& p, const Solid& q, double beyond) {
  if (Norm(p.c - q.c) - p.rad - q.rad > beyond) return beyond;
  Vec3 x = p.c;
  for (int i = 0; i < 400; ++i) {
    const Vec3 nx = p.Project(q.Project(x));
    const double moved = Norm(nx - x);
    x = nx;
    if (moved < 1e-8) break;
  }
  return Norm(q.Project(x) - x);
}

Vec3 Site(const mjData* d, int s) {
  return {d->site_xpos[3 * s], d->site_xpos[3 * s + 1], d->site_xpos[3 * s + 2]};
}
Vec3 SiteAxis(const mjData* d, int s, int k) {
  return {d->site_xmat[9 * s + k], d->site_xmat[9 * s + 3 + k], d->site_xmat[9 * s + 6 + k]};
}

}  // namespace

std::string ShroudText(const ShroudReport& r) {
  if (!r.on) return "";
  auto one = [](const ShroudC16& c) {
    char t[300];
    std::snprintf(
        t, sizeof t, "%.1f mm of %.0f (%s, %s)", c.least_mm, c.limit_mm, c.what.c_str(),
        c.stage == -2
            ? "the entry"
            : ("P" + std::to_string(c.stage / 10) + "." + std::to_string(c.stage % 10)).c_str());
    return std::string(t);
  };
  std::string out =
      "shrouds (C16, the tightest against its limit): J " + one(r.j) + "; F " + one(r.f) + "\n";
  auto entry = [&](const ShroudC16& c, const double* s) {
    char t[300];
    std::snprintf(t, sizeof t,
                  "%.1f mm of 50 (%s; the carriage then across %.1f, along %.1f, up %.1f mm)",
                  c.least_mm, c.what.c_str(), 1e3 * s[0], 1e3 * s[1], 1e3 * s[2]);
    return std::string(t);
  };
  if (r.j_entry.least_mm < 1e8)
    out +=
        "shrouds in the entry's motion (least, and the carriage moved in the rover's frame since the entry began: the bay's sway, and the masts' planned lowering): J " +
        entry(r.j_entry, r.j_entry_sway) + "; F " + entry(r.f_entry, r.f_entry_sway) + "\n";
  return out;
}

ShroudClearance::ShroudClearance(const mjModel* m, const BayFigures& bay, bool on) : bay_(bay) {
  if (!on) return;
  car_ = mj_name2id(m, mjOBJ_BODY, "car_roll");
  saddle_a_ = mj_name2id(m, mjOBJ_SITE, "saddle_a");
  saddle_b_ = mj_name2id(m, mjOBJ_SITE, "saddle_b");
  pile_c_ = mj_name2id(m, mjOBJ_SITE, "pile_c");
  target_ = mj_name2id(m, mjOBJ_SITE, "target");
  drive_ = mj_name2id(m, mjOBJ_SITE, "drive_centre");
  motor_ = mj_name2id(m, mjOBJ_SITE, "drive_motor");
  other_ = mj_name2id(m, mjOBJ_SITE, "other_mouth");
  rover_ = mj_name2id(m, mjOBJ_BODY, "rover");
  if (car_ < 0 || saddle_a_ < 0 || saddle_b_ < 0 || target_ < 0) return;
  parts_ = ShroudParts(bay);
  report_.on = true;
}

void ShroudClearance::CheckEntry(const mjData* d, bool skirts, bool still) {
  if (!report_.on) return;
  double sway[3] = {0, 0, 0};
  if (rover_ >= 0) {  // the carriage in the rover's frame
    const double* rm = d->xmat + 9 * rover_;
    double w[3], local[3];
    for (int k = 0; k < 3; ++k) w[k] = d->xpos[3 * car_ + k] - d->xpos[3 * rover_ + k];
    for (int k = 0; k < 3; ++k) local[k] = rm[k] * w[0] + rm[3 + k] * w[1] + rm[6 + k] * w[2];
    if (!entry_started_) {
      entry_started_ = true;
      for (int k = 0; k < 3; ++k) entry_ref_[k] = local[k];
    }
    for (int k = 0; k < 3; ++k) sway[k] = local[k] - entry_ref_[k];
  }
  const ShroudC16 j = report_.j, f = report_.f;
  report_.j.use = report_.f.use = 0;  // this moment's least alone
  report_.j.least_mm = report_.f.least_mm = 1e9;
  Check(d, skirts, still, -2);
  if (!still) {
    if (report_.j.least_mm < report_.j_entry.least_mm) {
      report_.j_entry = report_.j;
      for (int k = 0; k < 3; ++k) report_.j_entry_sway[k] = sway[k];
    }
    if (report_.f.least_mm < report_.f_entry.least_mm) {
      report_.f_entry = report_.f;
      for (int k = 0; k < 3; ++k) report_.f_entry_sway[k] = sway[k];
    }
  }
  if (report_.j.use < j.use) report_.j = j;
  if (report_.f.use < f.use) report_.f = f;
}

void ShroudClearance::Check(const mjData* d, bool skirts, bool still, int stage) {
  if (!report_.on) return;
  // The piles stand along the world's z (441's; the scene's piles lean with
  // a graded site's gravity: not counted here, ours).
  std::vector<Solid> obs;
  obs.reserve(10);
  const Vec3 ex{1, 0, 0}, ey{0, 1, 0}, ez{0, 0, 1};
  auto pile = [&](int site, const char* pile_name, const char* saddle_name) {
    const Vec3 seat = Site(d, site);
    const double top = seat.z - kSeatAboveTop;
    obs.push_back(
        Box(pile_name, {seat.x, seat.y, top / 2}, ex, ey, ez, {kPileHalf, kPileHalf, top / 2}));
    if (saddle_name != nullptr) {
      const double hi = seat.z + kSaddleTop;
      obs.push_back(Box(saddle_name, {seat.x, seat.y, (top + hi) / 2}, ex, ey, ez,
                        {kSaddleHalf, kSaddleHalf, (hi - top) / 2}));
    }
  };
  pile(saddle_a_, "pile A", "saddle A");
  pile(saddle_b_, "pile B", "saddle B");
  if (pile_c_ >= 0) pile(pile_c_, "pile C", nullptr);
  // Along the placed end toward the joint (the target's y axis), level.
  const Vec3 q0 = SiteAxis(d, target_, 1);
  const Vec3 q = Unit({q0.x, q0.y, 0}), back = -1.0 * q, across = Cross(q, ez);
  const Vec3 tg = Site(d, target_);
  const double mod_h = (kModuleTop - kModuleUnder) / 2, mod_z = (kModuleTop + kModuleUnder) / 2;
  if (drive_ < 0) {  // the placed bay's plain end: its tube and its modules
    obs.push_back(Cylinder("the placed tube", tg, back, kPlacedTube, kTubeRadius));
    const Vec3 c = tg + (kPlainModuleEdge + kPlacedModules / 2) * back + Vec3{0, 0, mod_z};
    obs.push_back(
        Box("the placed modules", c, across, q, ez, {kBayHalfWidth, kPlacedModules / 2, mod_h}));
  } else {  // the drive: its adapter, body and motor, and the first bay on its other side
    obs.push_back(
        Cylinder("the drive's adapter", tg, back, kTtaMouth - kDriveHalfAlong, kTtaRadius));
    obs.push_back(Box("the drive's body", Site(d, drive_), across, q, ez,
                      {kDriveHalfAcross, kDriveHalfAlong, kDriveHalfHeight}));
    if (motor_ >= 0)
      obs.push_back(
          Box("the drive's motor", Site(d, motor_), across, q, ez,
              {(kMotorFar - kMotorNear) / 2, kMotorHalfAlong, (kMotorAbove + kMotorBelow) / 2}));
    if (other_ >= 0) {
      const Vec3 om = Site(d, other_);
      obs.push_back(Cylinder("the other side's tube", om, back, bay_.length, kTubeRadius));
      const Vec3 c = om + (kOtherModulesFrom + bay_.length / 2) * back + Vec3{0, 0, mod_z};
      obs.push_back(Box("the other side's modules", c, across, q, ez,
                        {kBayHalfWidth, bay_.length / 2, mod_h}));
    }
  }
  // The carriage's frame.
  const double* xm = d->xmat + 9 * car_;
  const Vec3 o{d->xpos[3 * car_], d->xpos[3 * car_ + 1], d->xpos[3 * car_ + 2]};
  const Vec3 cx{xm[0], xm[3], xm[6]}, cy{xm[1], xm[4], xm[7]}, cz{xm[2], xm[5], xm[8]};
  const double limit = still ? kC16Still : 0.050;
  for (const ShroudPart& p : parts_) {
    if (p.when == ShroudWhen::kSkirt && !skirts) continue;
    const Vec3 lc = 0.5 * (p.lo + p.hi), h = 0.5 * (p.hi - p.lo);
    const Solid part = Box(p.name.c_str(), o + lc.x * cx + lc.y * cy + lc.z * cz, cx, cy, cz, h);
    ShroudC16& r = p.shroud == 'J' ? report_.j : report_.f;
    for (const Solid& ob : obs) {
      const double dist = Distance(part, ob, 0.5);
      const double use =
          dist <= 1e-6 ? 1000.0 : 100.0 * limit / dist;  // met: the projections stall at ~1e-17
      if (use > r.use) {
        r.use = use, r.least_mm = 1e3 * dist, r.limit_mm = 1e3 * limit, r.stage = stage;
        r.what = p.name + " to " + ob.name;
      }
    }
  }
}

}  // namespace cell::field_placement
