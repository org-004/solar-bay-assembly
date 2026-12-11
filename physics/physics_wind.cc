// Wind on the run's modules and the load on the suction grip's cups (task
// 419; the cups' limit since task 471). See PhysicsOptions
// (physics/physics_run.h): wind_* and cups. With SBA_GRIP_TRACE set to a
// file, every tick a module is held in free air appends: module, body, plan
// time, step, segment kind, the averaged force (x, y, z) and moment about the
// anchor in the module's frame, the friction needed (exact limit, averaged),
// the peel, task 419's sum on the same load, and the exact limit on the
// tick's load alone (docs/rover-cell-wet-grip/grip_models.py reads it).

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "physics/sim_settings.h"
#include "bay/bay_hardware.h"
#include "physics/grip_limit.h"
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
  double sxx = 0.0, syy = 0.0;
  for (const auto& c : options.cups) {
    sxx += c[0] * c[0];
    syy += c[1] * c[1];
  }
  std::vector<double> capacity(n);
  // The friction the cups need for a load (force in the module's frame, then
  // moment about the anchor; task 471): each cup holds its force less its own
  // pull (a plane's share of the pull and the peel moments), and the cups
  // together the exact limit of physics/grip_limit.h; with the support
  // engaged the hooks take the force across the long side and the twist.
  // *most: the largest pull on one cup.
  auto needed = [&](const Eigen::Matrix<double, 6, 1>& a, bool supported, double* most) {
    *most = -1e18;
    for (int i = 0; i < n; ++i) {
      const auto& c = options.cups[i];
      const double fi = a[2] / n + (syy > 0.0 ? a[3] * c[1] / syy : 0.0) - (sxx > 0.0 ? a[4] * c[0] / sxx : 0.0);
      *most = std::max(*most, fi);
      capacity[i] = std::max(0.0, options.cup_force_n - fi);
    }
    if (supported) {
      double total = 0.0;
      for (const double c : capacity) total += c;
      return total > 0.0 ? std::abs(a[0]) / total : 1e9;
    }
    // GripFrictionNeeded's value, the cups' grid distances made once a run (task 473).
    if (!grip_limit) grip_limit = std::make_unique<GripLimit>(options.cups);
    return grip_limit->Needed(capacity, a[0], a[1], a[5]);
  };
  auto needed_pull = [&](const Eigen::Matrix<double, 6, 1>& a, double* most) {
    *most = -1e18;
    for (int i = 0; i < n; ++i) {
      const auto& c = options.cups[i];
      *most = std::max(*most, a[2] / n + (syy > 0.0 ? a[3] * c[1] / syy : 0.0) - (sxx > 0.0 ? a[4] * c[0] / sxx : 0.0));
    }
  };
  const char* trace = std::getenv("SBA_GRIP_TRACE");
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
    const PhysicsFigures& seg = SegmentAt(std::min(t, end - 1e-9));
    const bool supported = options.grip_support == 2 && (seg.kind == "move" || seg.kind == "wait");
    const double pull = a[2];  // Along the glass's normal, towards the tool.
    const double shear = std::hypot(a[0], a[1]);
    double most = 0.0;
    // The exact limit every 2 ms (a tenth of the window; it costs about 0.1
    // ms), the pull on the cups every tick.
    static const int every = std::max(1, static_cast<int>(sim::Scale("GRIP_EVERY", "RUN") == 1.0 ? 4 : sim::Scale("GRIP_EVERY", "RUN")));  // Task 519.
    const bool judge = (++g.ticks % every) == 0;
    const double friction = judge ? needed(a, supported, &most) : 0.0;
    if (!judge) needed_pull(a, &most);
    const double peel = most / options.cup_force_n;
    if (trace != nullptr && judge) {
      // Task 471's comparison: task 419's sum on the same averaged load, and
      // the exact limit on this tick's load alone (no window).
      std::vector<double> plain(n);
      double most_now = 0.0;
      const double now = needed(load, supported, &most_now);
      for (int i = 0; i < n; ++i) plain[i] = options.cup_force_n;
      const double sum = GripFrictionSum(options.cups, plain, a[0], a[1], a[5]) * n * options.cup_force_n /
                         std::max(1e-9, n * options.cup_force_n - pull);
      if (FILE* o = std::fopen(trace, "a")) {
        std::fprintf(o, "%d %d %.4f %d %s %.1f %.1f %.1f %.1f %.1f %.1f %.4f %.4f %.4f %.4f\n", result.module, g.body,
                     t, seg.step, seg.kind.c_str(), a[0], a[1], a[2], a[3], a[4], a[5], friction, peel, sum, now);
        std::fclose(o);
      }
    }
    PhysicsTake::Grip& r = g.figures;
    r.measured = true;
    if (friction > r.friction) {
      r.friction = friction;
      r.friction_step = seg.step;
      r.pull_n = pull;
      r.shear_n = shear;
    }
    if (peel > r.peel) {
      r.peel = peel;
      r.peel_step = seg.step;
    }
  }
}

}  // namespace cell::layout
