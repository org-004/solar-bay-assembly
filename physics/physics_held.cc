// The held module's motion and the grip's loads in a physics run (task 442):
// PhysicsRun::Impl::HeldLoads, written only with SBA_HELD_LOADS set to a file.
//
// The module hangs in the suction weld (arm/suction.h), a free body. While
// nothing else touches it, what the weld puts on it is what moves it against
// gravity: the force m (a_c - g) at its centre of mass c and the moment
// I alpha + omega x I omega about it (Newton-Euler, from the free joint's
// speeds and the accelerations of the step just taken). The moment is moved
// to the tool's working point (the cups) and both are given in the module's
// frame, whose +z is out of the glass toward the tool:
//   - shear: the force in the glass's plane, what the cups' friction holds;
//   - pull: the force along +z (the cups pulled off the glass), press: the
//     same toward the glass (negative pull);
//   - peel: the moment about axes in the glass's plane (one edge of the grip
//     lifted), twist: about the glass's normal.
// A tick on which the module touches anything (its take off the pallet, its
// set on the rails) is marked: there the weld's share is not the whole.
//
// One CSV line every sample (PhysicsOptions::sample_s), with the loads at the
// sample and the peaks of every tick since the last line:
//   H,arm,step,kind,t,contact,vx,vy,vz,ax,ay,az,shear,pull,peel,twist,
//     pk_shear,pk_pull,pk_press,pk_peel,pk_twist,pk_accel
// v and a: the centre of mass's velocity (m/s) and acceleration less gravity
// (m/s^2) in the world; forces N, moments N m; pk_accel the largest |a| of a
// tick (m/s^2). docs/rover-cell-line-p-round/held.py reads it.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "physics/physics_run_impl.h"

namespace cell::layout {

void PhysicsRun::Impl::HeldLoads(bool sample) {
  const char* path = std::getenv("SBA_HELD_LOADS");
  if (path == nullptr || path[0] == '\0' || rail_mode || pair.tool != nullptr) return;
  if (!gripped || released || module_body < 0 || work_site < 0) return;
  const mjModel* m = model.get();
  const mjData* d = data.get();
  const int joint = m->body_jntadr[module_body];
  if (joint < 0 || m->jnt_type[joint] != mjJNT_FREE) return;
  const int dof = m->jnt_dofadr[joint];
  using Mat3 = Eigen::Matrix<double, 3, 3, Eigen::RowMajor>;
  const Mat3 r = Eigen::Map<const Mat3>(d->xmat + 9 * module_body);
  const Mat3 ri = Eigen::Map<const Mat3>(d->ximat + 9 * module_body);
  const Eigen::Vector3d v_o(d->qvel + dof), a_o(d->qacc + dof);
  const Eigen::Vector3d w = r * Eigen::Vector3d(d->qvel + dof + 3);
  const Eigen::Vector3d alpha = r * Eigen::Vector3d(d->qacc + dof + 3);
  const Eigen::Vector3d c(d->xipos + 3 * module_body), o(d->xpos + 3 * module_body);
  const Eigen::Vector3d to_c = c - o;
  const Eigen::Vector3d v_c = v_o + w.cross(to_c);
  const Eigen::Vector3d a_c = a_o + alpha.cross(to_c) + w.cross(w.cross(to_c));
  const Eigen::Vector3d g(m->opt.gravity);
  const double mass = m->body_mass[module_body];
  const Eigen::Matrix3d inertia =
      ri * Eigen::Vector3d(m->body_inertia + 3 * module_body).asDiagonal() * ri.transpose();
  const Eigen::Vector3d force = mass * (a_c - g);
  const Eigen::Vector3d moment_c = inertia * alpha + w.cross(inertia * w);
  const Eigen::Vector3d tip(d->site_xpos + 3 * work_site);
  const Eigen::Vector3d moment = moment_c + (c - tip).cross(force);
  const Eigen::Vector3d f = r.transpose() * force, mo = r.transpose() * moment;
  const double shear = std::hypot(f.x(), f.y()), peel = std::hypot(mo.x(), mo.y());
  const double accel = a_c.norm();
  bool contact = false;
  for (int k = 0; k < d->ncon && !contact; ++k) {
    contact = m->geom_bodyid[d->contact[k].geom[0]] == module_body ||
              m->geom_bodyid[d->contact[k].geom[1]] == module_body;
  }
  HeldPeak& p = held_peak;
  if (!contact) {
    p.shear = std::max(p.shear, shear);
    p.pull = std::max(p.pull, f.z());
    p.press = std::min(p.press, f.z());
    p.peel = std::max(p.peel, peel);
    p.twist = std::max(p.twist, std::abs(mo.z()));
    p.accel = std::max(p.accel, accel);
  }
  if (!sample) return;
  const double t = PlanAt(tick);
  const std::string& name = layout->arms[arm].name;
  int step = 0;
  std::string kind = "-";
  const WorldAt at = player->At(t);
  for (const ArmPlan& a : plan->arms) {
    const int g_index = at.arms[arm].segment;
    if (a.name != name || g_index < 0 || g_index >= static_cast<int>(a.segments.size())) continue;
    step = a.segments[g_index].step;
    kind = a.segments[g_index].kind;
  }
  if (FILE* out = std::fopen(path, "a"); out != nullptr) {
    std::fprintf(out,
                 "H,%s,%d,%s,%.4f,%d,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%.2f,%.2f,%.2f,%.2f,"
                 "%.2f,%.2f,%.2f,%.2f,%.2f,%.4f\n",
                 name.c_str(), step, kind.c_str(), t, contact ? 1 : 0, v_c.x(), v_c.y(), v_c.z(),
                 a_c.x(), a_c.y(), a_c.z(), shear, f.z(), peel, mo.z(), p.shear,
                 p.pull > -1e299 ? p.pull : 0.0, p.press < 1e299 ? p.press : 0.0, p.peel, p.twist,
                 p.accel);
    std::fclose(out);
  }
  p = HeldPeak{};
}

}  // namespace cell::layout
