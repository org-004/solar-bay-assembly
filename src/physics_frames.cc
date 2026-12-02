// Bodies of a run in physics against the plan. See src/physics_frames.h.

#include "src/physics_frames.h"

#include <cmath>
#include <numbers>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Geometry>

namespace cell::layout {

namespace {

constexpr double kRadToDeg = 180.0 / std::numbers::pi;

}  // namespace

Frame BodyFrame(const mjData& d, int body) {
  Frame f;
  f.p = Eigen::Map<const Eigen::Vector3d>(d.xpos + 3 * body);
  f.r = Eigen::Map<const Eigen::Matrix<double, 3, 3, Eigen::RowMajor>>(d.xmat + 9 * body);
  return f;
}

Frame SiteFrame(const mjData& d, int site) {
  Frame f;
  f.p = Eigen::Map<const Eigen::Vector3d>(d.site_xpos + 3 * site);
  f.r = Eigen::Map<const Eigen::Matrix<double, 3, 3, Eigen::RowMajor>>(d.site_xmat + 9 * site);
  return f;
}

// The distance and the angle between two frames, in mm and degrees.
std::pair<double, double> FrameError(const Frame& a, const Frame& b) {
  const Eigen::AngleAxisd turn(Eigen::Matrix3d(a.r.transpose() * b.r));
  return {(a.p - b.p).norm() * 1e3, std::abs(turn.angle()) * kRadToDeg};
}

// The same for a module, whose shape and holes are the same turned half
// round about its normal (src/bay_model.cc: every geom of side a has its
// twin on side b, and the four holes lie symmetric about the centre): a
// module held or set that way round is where the plan has it. The smaller
// of the two errors.
std::pair<double, double> ModuleError(const Frame& a, const Frame& b) {
  Frame turned = a;
  turned.r = a.r * Eigen::Matrix3d(Eigen::AngleAxisd(std::numbers::pi, Eigen::Vector3d::UnitZ()));
  const std::pair<double, double> one = FrameError(a, b);
  const std::pair<double, double> two = FrameError(turned, b);
  return two.second < one.second ? two : one;
}

// Moves every geom of `geoms` by the motion that takes body frame `from`
// to `to`, in the data's world poses (after kinematics).
void MoveGeoms(mjData* d, const std::vector<int>& geoms, const Frame& from,
               const Frame& to) {
  const Eigen::Matrix3d r = to.r * from.r.transpose();
  const Eigen::Vector3d t = to.p - r * from.p;
  for (int g : geoms) {
    Eigen::Map<Eigen::Vector3d> p(d->geom_xpos + 3 * g);
    Eigen::Map<Eigen::Matrix<double, 3, 3, Eigen::RowMajor>> m(d->geom_xmat + 9 * g);
    const Eigen::Vector3d np = r * Eigen::Vector3d(p) + t;
    const Eigen::Matrix3d nm = r * Eigen::Matrix3d(m);
    p = np;
    m = nm;
  }
}

// A rail set's model holds the rail twice: as the arm's held rail, fixed
// to the tool for the checker's figures, and as the free carried_rail. The
// held one is given no mass, so that the arm carries one rail's.
void ZeroHeldRail(mjModel* m, mjData* d, const std::string& body) {
  const int b = mj_name2id(m, mjOBJ_BODY, body.c_str());
  if (b < 0) return;
  m->body_mass[b] = 0.0;
  for (int i = 0; i < 3; ++i) m->body_inertia[3 * b + i] = 0.0;
  mj_setConst(m, d);
}

// Puts free body `body` at body `at`'s pose and welds it to `tool` there,
// with the anchor at site `tip`, as src/suction.cc binds its weld.
void PlaceAndWeld(mjModel* m, mjData* d, int body, int at, int tool, int tip, int weld) {
  const int q = m->jnt_qposadr[m->body_jntadr[body]];
  const int v = m->jnt_dofadr[m->body_jntadr[body]];
  for (int i = 0; i < 3; ++i) d->qpos[q + i] = d->xpos[3 * at + i];
  for (int i = 0; i < 4; ++i) d->qpos[q + 3 + i] = d->xquat[4 * at + i];
  for (int i = 0; i < 6; ++i) d->qvel[v + i] = 0.0;
  mj_forward(m, d);
  const Frame t = BodyFrame(*d, tool);
  const Frame f = BodyFrame(*d, body);
  const Eigen::Vector3d p = Eigen::Map<const Eigen::Vector3d>(d->site_xpos + 3 * tip);
  const Eigen::Vector3d in_free = f.r.transpose() * (p - f.p);
  const Eigen::Vector3d in_tool = t.r.transpose() * (p - t.p);
  const Eigen::Quaterniond rel(Eigen::Matrix3d(t.r.transpose() * f.r));
  mjtNum* e = m->eq_data + mjNEQDATA * weld;
  for (int i = 0; i < 3; ++i) {
    e[i] = in_free[i];
    e[3 + i] = in_tool[i];
  }
  e[6] = rel.w();
  e[7] = rel.x();
  e[8] = rel.y();
  e[9] = rel.z();
  e[11] = 0;
  d->eq_active[weld] = 1;
  mj_forward(m, d);
}

}  // namespace cell::layout
