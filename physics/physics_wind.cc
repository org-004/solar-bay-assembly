// Wind on the run's modules and the load on the suction grip's cups (task
// 419). See PhysicsOptions (physics/physics_run.h): wind_* and cups. With
// SBA_GRIP_TRACE set to a file, every tick a module is held in free air
// appends: module, body, plan time, step, the averaged force (x, y, z) and
// moment about the anchor in the module's frame, the friction needed, the
// peel, and the anchor.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "bay/bay_hardware.h"
#include "physics/physics_run_impl.h"

namespace cell::layout {

// The wind's force on a module (see PhysicsOptions) and its moment about `com`.
void ModuleWind(const PhysicsOptions& options, const Eigen::Vector3d& p, const Eigen::Matrix3d& r,
                const Eigen::Vector3d& com, Eigen::Vector3d* force, Eigen::Vector3d* torque) {
  const double area = bay::kModuleLength * bay::kModuleWidth;
  const double q = 0.5 * options.air_density * options.wind_mps * options.wind_mps;
  const Eigen::Vector3d wind(std::cos(options.wind_azimuth), std::sin(options.wind_azimuth), 0.0);
  const Eigen::Vector3d n = r.col(2);
  const double s = std::clamp(n.dot(wind), -1.0, 1.0);  // sin of the wind's angle to the glass
  const double flat = options.wind_flat_sign >= 0.0 ? options.wind_cn_down : -options.wind_cn_up;
  // Positive along the wind's normal component; on a flat module "down" is
  // against the glass's normal when the glass faces up.
  const double cn = options.wind_cn * s + flat * (1.0 - std::abs(s)) * (n.z() >= 0.0 ? -1.0 : 1.0);
  *force = q * area * cn * n;
  // The centre of pressure: towards the windward edge, along the wind in
  // the glass's plane, by wind_cp_chord of the module's chord that way.
  Eigen::Vector3d along = wind - s * n;
  Eigen::Vector3d at = p;
  if (along.norm() > 1e-9) {
    along.normalize();
    const Eigen::Vector3d local = r.transpose() * along;
    const double cx = std::abs(local.x()) > 1e-9 ? bay::kModuleLength / std::abs(local.x()) : 1e9;
    const double cy = std::abs(local.y()) > 1e-9 ? bay::kModuleWidth / std::abs(local.y()) : 1e9;
    const double chord = std::min(cx, cy);
    at = p - options.wind_cp_chord * chord * (1.0 - std::abs(s)) * along;
  }
  *torque = (at - com).cross(*force);
}

void PhysicsRun::Impl::ApplyWind() {
  if (options.wind_mps <= 0.0 || rail_mode) return;
  mjModel* m = model.get();
  mjData* d = data.get();
  const int frame1 = mj_name2id(m, mjOBJ_EQUALITY, "suction");
  // The run's modules from their grip on, held or let go.
  std::vector<int> bodies;
  if (module_body >= 0 && (released || (frame1 >= 0 && d->eq_active[frame1] != 0))) {
    bodies.push_back(module_body);
  }
  if (pair.both && pair.body >= 0 &&
      (released || (pair.grip_weld >= 0 && d->eq_active[pair.grip_weld] != 0))) {
    bodies.push_back(pair.body);
  }
  for (const int body : bodies) {
    const Frame f = BodyFrame(*d, body);
    const Eigen::Vector3d com = Eigen::Map<const Eigen::Vector3d>(d->xipos + 3 * body);
    Eigen::Vector3d force, torque;
    ModuleWind(options, f.p, f.r, com, &force, &torque);
    for (int i = 0; i < 3; ++i) {
      d->xfrc_applied[6 * body + i] = force[i];
      d->xfrc_applied[6 * body + 3 + i] = torque[i];
    }
  }
}

void PhysicsRun::Impl::MeasureGrips(double t) {
  if (options.cups.empty() || options.cup_force_n <= 0.0 || rail_mode) return;
  mjModel* m = model.get();
  mjData* d = data.get();
  if (grips.empty()) {
    grips.resize(2);
    grips[0].body = module_body;
    grips[0].weld = mj_name2id(m, mjOBJ_EQUALITY, "suction");
    if (pair.both) {
      grips[1].body = pair.body;
      grips[1].weld = pair.grip_weld;
    }
    const long window = std::max(1L, std::lround(options.grip_window_s / options.timestep));
    for (GripLoad& g : grips) g.window = window;
  }
  const int n = static_cast<int>(options.cups.size());
  double sxx = 0.0, syy = 0.0, sr = 0.0, srr = 0.0;
  for (const auto& c : options.cups) {
    sxx += c[0] * c[0];
    syy += c[1] * c[1];
    sr += std::hypot(c[0], c[1]);
    srr += c[0] * c[0] + c[1] * c[1];
  }
  std::vector<mjtNum> efc(std::max(1, d->nefc)), qfrc(m->nv);
  for (GripLoad& g : grips) {
    // Only in free air: a module on its seat (touching its rails) is carried
    // by them, and the weld's rigid hold of it there is not the bellows'.
    bool touching = false;
    for (int i = 0; i < d->ncon && g.body >= 0; ++i) {
      touching = touching || m->geom_bodyid[d->contact[i].geom[0]] == g.body ||
                 m->geom_bodyid[d->contact[i].geom[1]] == g.body;
    }
    if (g.body < 0 || g.weld < 0 || d->eq_active[g.weld] == 0 || touching) {
      g.sum.setZero();
      g.recent.clear();
      continue;
    }
    // The weld's force on the module: its rows' forces through the Jacobian,
    // on the module's free joint (world force, then torque in the body's
    // frame about its origin).
    std::fill(efc.begin(), efc.end(), 0.0);
    for (int i = 0; i < d->nefc; ++i) {
      if (d->efc_type[i] == mjCNSTR_EQUALITY && d->efc_id[i] == g.weld) efc[i] = d->efc_force[i];
    }
    mj_mulJacTVec(m, d, qfrc.data(), efc.data());
    const int dof = m->jnt_dofadr[m->body_jntadr[g.body]];
    const Frame f = BodyFrame(*d, g.body);
    const Eigen::Vector3d force = f.r.transpose() * Eigen::Vector3d(qfrc[dof], qfrc[dof + 1], qfrc[dof + 2]);
    const Eigen::Vector3d torque_o(qfrc[dof + 3], qfrc[dof + 4], qfrc[dof + 5]);
    const Eigen::Vector3d anchor = Eigen::Map<const Eigen::Vector3d>(m->eq_data + mjNEQDATA * g.weld);
    Eigen::Matrix<double, 6, 1> load;
    load << force, torque_o - anchor.cross(force);
    g.recent.push_back(load);
    g.sum += load;
    if (static_cast<long>(g.recent.size()) > g.window) {
      g.sum -= g.recent.front();
      g.recent.pop_front();
    }
    const Eigen::Matrix<double, 6, 1> a = g.sum / static_cast<double>(g.recent.size());
    const double pull = a[2];  // Along the glass's normal, towards the tool.
    const double shear = std::hypot(a[0], a[1]);
    double most = -1e18;
    for (const auto& c : options.cups) {
      const double fi = pull / n + (syy > 0.0 ? a[3] * c[1] / syy : 0.0) -
                        (sxx > 0.0 ? a[4] * c[0] / sxx : 0.0);
      most = std::max(most, fi);
    }
    const double twist = srr > 0.0 ? std::abs(a[5]) * sr / srr : 0.0;
    const double hold = n * options.cup_force_n - pull;
    const double friction = hold > 0.0 ? (shear + twist) / hold : 1e9;
    const double peel = most / options.cup_force_n;
    if (const char* trace = std::getenv("SBA_GRIP_TRACE"); trace != nullptr) {
      if (FILE* o = std::fopen(trace, "a")) {
        std::fprintf(o, "%d %d %.3f %d %.1f %.1f %.1f %.1f %.1f %.1f %.3f %.3f %.3f %.3f %.3f\n", result.module, g.body, t,
                     SegmentAt(std::min(t, end - 1e-9)).step, a[0], a[1], a[2], a[3], a[4], a[5], friction, peel,
                     anchor.x(), anchor.y(), anchor.z());
        std::fclose(o);
      }
    }
    PhysicsTake::Grip& r = g.figures;
    r.measured = true;
    if (friction > r.friction) {
      r.friction = friction;
      r.friction_step = SegmentAt(std::min(t, end - 1e-9)).step;
      r.pull_n = pull;
      r.shear_n = shear;
    }
    if (peel > r.peel) {
      r.peel = peel;
      r.peel_step = SegmentAt(std::min(t, end - 1e-9)).step;
    }
  }
}

}  // namespace cell::layout
