// The tacked stage of a module in physics (task 454): physics/physics_tack.h.

#include "physics/physics_tack.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <mutex>
#include <numbers>
#include <sstream>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <mujoco/mujoco.h>
#include <nlohmann/json.hpp>

#include "core/mj_handles.h"

namespace cell::layout {
namespace {

constexpr double kDeg = std::numbers::pi / 180.0;
// The clip under the flange at each hole (run 287's 1.5 mm stainless clip),
// the only contact of the module with its rail: a near point at the hole
// (ours: the flange is too thin to carry a moment, so a tack is a hinge, as
// task 443's bilinear reactions take it).
constexpr double kClipThick = 0.0015;
constexpr double kClipHalfX = 0.003, kClipHalfY = 0.003;
// The frame above the clips, for the neighbours' contact (its centre's height).
constexpr double kFrameHalfZ = 0.015;
constexpr double kFrameZ = kClipThick + kFrameHalfZ;
// A set rivet's bulb on the clip, at the hole (a point, as the clip).
constexpr double kBulbHalf = 0.002, kBulbHalfZ = 0.001;
// The slot's walls round a rivet body, and how high they stand.
constexpr double kWall = 0.002, kWallHalfZ = 0.0015;
// A rivet geom kept out of the way until its rivet is set.
constexpr double kAway = -1.0;
// The friction between neighbours' frames (anodised aluminium, ours: it
// only matters once they touch).
constexpr double kFrameFriction = 0.3;
// The stiffness of a retained clamp's friction before it slips (ours: it
// only sets how a clamp holds, not how much).
constexpr double kClampStick = 2.0e5;  // N/m

std::string F(double v) {
  char b[64];
  std::snprintf(b, sizeof(b), "%.9g", v);
  return b;
}

std::string Xml(const TackStageInput& in) {
  std::ostringstream x;
  const double ts = in.timestep;
  x << "<mujoco model=\"tack_stage\">\n"
    << "<option timestep=\"" << F(ts) << "\" gravity=\"0 0 -9.81\" cone=\"elliptic\""
    << " integrator=\"implicitfast\"/>\n"
    << "<default><geom contype=\"0\" conaffinity=\"0\" solimp=\"0.95 0.99 0.0005\"/></default>\n"
    << "<worldbody>\n";
  const double hl = in.module_length / 2.0, hw = in.module_width / 2.0;
  for (int side = 0; side < 2; ++side) {
    const double y = (side == 0 ? -1.0 : 1.0) * in.rail_y;
    x << "<body name=\"rail" << side << "\" pos=\"0 " << F(y) << " 0\">\n"
      << " <joint name=\"rail" << side
      << "\" type=\"slide\" axis=\"0 0 1\" limited=\"true\" range=\"0 0.05\""
      << " solreflimit=\"" << F(2.0 * ts) << " 1\"/>\n"
      << " <geom name=\"rail" << side << "\" type=\"box\" size=\"" << F(in.rail_length / 2.0)
      << " 0.05 0.0125\" pos=\"0 0 -0.0125\" mass=\"" << F(in.rail_mass) << "\"/>\n";
    for (int h = side * 2; h < side * 2 + 2; ++h) {
      x << " <geom name=\"rivet" << h << "\" type=\"capsule\" size=\""
        << F(in.rivet_radius_mm * 1e-3) << " 0.004\" pos=\"0 0 " << F(kAway) << "\" mass=\"0\"/>\n"
        << " <geom name=\"bulb" << h << "\" type=\"box\" size=\"" << F(kBulbHalf) << " "
        << F(kBulbHalf) << " " << F(kBulbHalfZ) << "\" pos=\"0 0 " << F(kAway)
        << "\" mass=\"0\"/>\n";
    }
    x << "</body>\n";
  }
  const double c = std::cos(in.yaw_deg * kDeg / 2.0), s = std::sin(in.yaw_deg * kDeg / 2.0);
  x << "<body name=\"module\" pos=\"" << F(in.across_mm * 1e-3) << " " << F(in.along_mm * 1e-3)
    << " 0\" quat=\"" << F(c) << " 0 0 " << F(s) << "\">\n <freejoint/>\n"
    << " <inertial pos=\"0 0 " << F(kFrameZ) << "\" mass=\"" << F(in.module_mass)
    << "\" diaginertia=\""
    << F(in.module_mass / 12.0 * (in.module_width * in.module_width + 0.0009)) << " "
    << F(in.module_mass / 12.0 * (in.module_length * in.module_length + 0.0009)) << " "
    << F(in.module_mass / 12.0 *
         (in.module_length * in.module_length + in.module_width * in.module_width))
    << "\"/>\n"
    << " <geom name=\"frame\" type=\"box\" size=\"" << F(hl) << " " << F(hw) << " "
    << F(kFrameHalfZ) << "\" pos=\"0 0 " << F(kFrameZ) << "\" mass=\"0\"/>\n";
  const double ax = in.room_across_mm * 1e-3 + in.rivet_radius_mm * 1e-3;
  const double ay = in.room_along_mm * 1e-3 + in.rivet_radius_mm * 1e-3;
  for (int h = 0; h < 4; ++h) {
    const double hx = in.holes[h][0], hy = in.holes[h][1];
    x << " <geom name=\"clip" << h << "\" type=\"box\" size=\"" << F(kClipHalfX) << " "
      << F(kClipHalfY) << " " << F(kClipThick / 2.0) << "\" pos=\"" << F(hx) << " " << F(hy) << " "
      << F(kClipThick / 2.0) << "\" mass=\"0\"/>\n";
    // The slot round the rivet: walls across (at +-ay along y) and along (at +-ax).
    for (int k = 0; k < 4; ++k) {
      const bool along_wall = k < 2;  // Walls that stop movement along the tube.
      const double sign = k % 2 == 0 ? -1.0 : 1.0;
      const double px = along_wall ? hx : hx + sign * (ax + kWall);
      const double py = along_wall ? hy + sign * (ay + kWall) : hy;
      const double sx = along_wall ? ax + 2.0 * kWall : kWall;
      const double sy = along_wall ? kWall : ay + 2.0 * kWall;
      x << " <geom name=\"wall" << h << "_" << k << "\" type=\"box\" size=\"" << F(sx) << " "
        << F(sy) << " " << F(kWallHalfZ) << "\" pos=\"" << F(px) << " " << F(py) << " "
        << F(kWallHalfZ) << "\" mass=\"0\"/>\n";
    }
  }
  x << "</body>\n";
  for (size_t k = 0; k < in.neighbours.size(); ++k) {
    x << "<body name=\"nb" << k << "\" mocap=\"true\" pos=\"0 0 1\">\n"
      << " <geom name=\"nb" << k << "\" type=\"box\" size=\"" << F(hl) << " " << F(hw) << " "
      << F(kFrameHalfZ) << "\"/>\n</body>\n";
  }
  x << "</worldbody>\n<contact>\n";
  const std::string sol = " solref=\"" + F(5.0 * ts) + " 1\" solimp=\"0.95 0.99 0.0005\"";
  for (int h = 0; h < 4; ++h) {
    const int side = h / 2;
    const std::string mu = F(in.mu[side]);
    const std::string fr = " friction=\"" + mu + " " + mu + " 0.005 0.0001 0.0001\"";
    x << "<pair geom1=\"clip" << h << "\" geom2=\"rail" << side << "\" condim=\"3\"" << fr << sol
      << "/>\n"
      << "<pair geom1=\"bulb" << h << "\" geom2=\"clip" << h << "\" condim=\"3\"" << fr << sol
      << "/>\n";
    for (int k = 0; k < 4; ++k) {
      x << "<pair geom1=\"rivet" << h << "\" geom2=\"wall" << h << "_" << k << "\" condim=\"3\""
        << fr << sol << "/>\n";
    }
  }
  for (size_t k = 0; k < in.neighbours.size(); ++k) {
    x << "<pair geom1=\"frame\" geom2=\"nb" << k << "\" condim=\"3\" friction=\""
      << F(kFrameFriction) << " " << F(kFrameFriction) << " 0.005 0.0001 0.0001\"" << sol << "/>\n";
  }
  x << "</contact>\n</mujoco>\n";
  return x.str();
}

ModelPtr Compile(const std::string& xml, std::string* error) {
  char message[1000] = "";
  mjSpec* spec = mj_parseXMLString(xml.c_str(), nullptr, message, sizeof(message));
  if (spec == nullptr) {
    *error = message;
    return ModelPtr(nullptr);
  }
  ModelPtr model(mj_compile(spec, nullptr));
  if (!model) *error = mjs_getError(spec);
  mj_deleteSpec(spec);
  return model;
}

}  // namespace

TackStageResult RunTackStage(const TackStageInput& in) {
  TackStageResult out;
  out.release = in.release;
  out.end = in.end;
  ModelPtr model;
  {
    std::lock_guard<std::mutex> lock(LoadMutex());  // The compiler is not thread safe.
    model = Compile(Xml(in), &out.error);
  }
  if (!model) return out;
  mjModel* m = model.get();
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  auto id = [&](mjtObj type, const std::string& name) { return mj_name2id(m, type, name.c_str()); };
  const int module = id(mjOBJ_BODY, "module");
  int rail_body[2], rail_dof[2], rail_qpos[2], rail_geom[2];
  for (int s = 0; s < 2; ++s) {
    rail_body[s] = id(mjOBJ_BODY, "rail" + std::to_string(s));
    const int j = id(mjOBJ_JOINT, "rail" + std::to_string(s));
    rail_dof[s] = m->jnt_dofadr[j];
    rail_qpos[s] = m->jnt_qposadr[j];
    rail_geom[s] = id(mjOBJ_GEOM, "rail" + std::to_string(s));
  }
  int clip[4], rivet[4], bulb[4];
  for (int h = 0; h < 4; ++h) {
    clip[h] = id(mjOBJ_GEOM, "clip" + std::to_string(h));
    rivet[h] = id(mjOBJ_GEOM, "rivet" + std::to_string(h));
    bulb[h] = id(mjOBJ_GEOM, "bulb" + std::to_string(h));
  }
  const int frame = id(mjOBJ_GEOM, "frame");
  std::vector<int> nb_mocap, nb_geom;
  for (size_t k = 0; k < in.neighbours.size(); ++k) {
    nb_mocap.push_back(m->body_mocapid[id(mjOBJ_BODY, "nb" + std::to_string(k))]);
    nb_geom.push_back(id(mjOBJ_GEOM, "nb" + std::to_string(k)));
  }
  mj_forward(m, d);

  out.holes.resize(4);
  std::array<bool, 4> set{};
  std::array<Eigen::Vector2d, 4> anchor;  // A clamp's stuck point (world xy).
  auto module_frame = [&]() {
    const Eigen::Vector3d p = Eigen::Map<const Eigen::Vector3d>(d->xpos + 3 * module);
    Eigen::Matrix3d r;
    for (int i = 0; i < 9; ++i) r(i / 3, i % 3) = d->xmat[9 * module + i];
    return std::make_pair(p, r);
  };
  auto hole_world = [&](int h) {
    const auto [p, r] = module_frame();
    return Eigen::Vector3d(p + r * Eigen::Vector3d(in.holes[h][0], in.holes[h][1], 0.0));
  };
  // A rivet set at its hole as the hole lies now: its body in the slot's
  // centre, its bulb on the clip.
  auto set_rivet = [&](int h) {
    const int side = h / 2;
    const Eigen::Vector3d w = hole_world(h);
    const Eigen::Vector3d rail = Eigen::Map<const Eigen::Vector3d>(d->xpos + 3 * rail_body[side]);
    const Eigen::Vector3d clip_top = Eigen::Map<const Eigen::Vector3d>(d->geom_xpos + 3 * clip[h]) +
                                     kClipThick / 2.0 * Eigen::Vector3d::UnitZ();
    m->geom_pos[3 * rivet[h] + 0] = w.x() - rail.x();
    m->geom_pos[3 * rivet[h] + 1] = w.y() - rail.y();
    m->geom_pos[3 * rivet[h] + 2] = 0.002;
    m->geom_pos[3 * bulb[h] + 0] = w.x() - rail.x();
    m->geom_pos[3 * bulb[h] + 1] = w.y() - rail.y();
    // On the clip as it would sit seated, or lifted: never into a clip that a
    // load (a break's kick on the other rail) has pressed a few microns into
    // its rail, which would leave the rivet with a clamp it does not have.
    const double gap = std::max(0.0, clip_top.z() - kClipThick - rail.z());
    m->geom_pos[3 * bulb[h] + 2] = kClipThick + gap + kBulbHalfZ;
    anchor[h] = w.head<2>();
    set[h] = true;
  };
  for (int h = 0; h < 4; ++h) {
    out.holes[h].hole = h;
    out.holes[h].tack = in.tack[h];
    if (in.tack[h]) {
      set_rivet(h);
      out.holes[h].set_t = in.release;
    }
  }
  for (const auto& f : in.finishes) {
    out.holes[f.hole].side_n = f.side_n;
    out.holes[f.hole].up_n = f.up_n;
  }
  for (const auto& b : in.breaks) {
    if (b.hole >= 0 && b.hole < 4) out.holes[b.hole].impulse_ns = b.impulse_ns;
  }
  const Eigen::Vector3d start = module_frame().first;
  std::array<Eigen::Vector3d, 4> at_look, at_entry, at_release;
  for (int h = 0; h < 4; ++h) at_release[h] = hole_world(h);
  std::array<bool, 4> looked{}, entered{}, broken{};

  const double a2 = [&] {
    double s = 0.0;
    for (const auto& h : in.holes) s += h[0] * h[0];
    return s;
  }();
  const double b2 = [&] {
    double s = 0.0;
    for (const auto& h : in.holes) s += h[1] * h[1];
    return s;
  }();
  const int per_sample = std::max(1, static_cast<int>(std::lround(in.sample_s / in.timestep)));
  const int window = std::max(1, static_cast<int>(std::lround(in.pull_window_s / in.sample_s)));
  std::array<std::vector<double>, 4> pull_window;
  std::array<double, 4> pull_sum{};
  std::array<std::vector<double>, 4> share_window;
  std::array<double, 4> share_sum{};
  const long steps = static_cast<long>(std::ceil((in.end - in.release) / in.timestep));
  for (long k = 0; k <= steps; ++k) {
    const double t = in.release + k * in.timestep;
    // Events due: finish rivets looked at, entered and set.
    for (const auto& f : in.finishes) {
      const int h = f.hole;
      if (!looked[h] && t >= f.look) {
        at_look[h] = hole_world(h);
        looked[h] = true;
      }
      if (!entered[h] && t >= f.entry) {
        at_entry[h] = hole_world(h);
        entered[h] = true;
        const Eigen::Vector3d dl = at_entry[h] - at_look[h];
        out.holes[h].entry_dx_mm = dl.x() * 1e3;
        out.holes[h].entry_dy_mm = dl.y() * 1e3;
        const Eigen::Vector3d dr = at_entry[h] - at_release[h];
        out.holes[h].moved_dx_mm = dr.x() * 1e3;
        out.holes[h].moved_dy_mm = dr.y() * 1e3;
      }
      if (!broken[h] && t >= f.set) {
        broken[h] = true;
        set_rivet(h);
        out.holes[h].set_t = f.set;
      }
    }
    // The neighbours where the plan has them.
    for (size_t n = 0; n < in.neighbours.size(); ++n) {
      const auto& nb = in.neighbours[n];
      double z = 1.0;  // Away, before its set's approach.
      if (t >= nb.down_t1) {
        z = 0.0;
      } else if (t >= nb.down_t0 && nb.down_t1 > nb.down_t0) {
        z = nb.approach_m * (1.0 - (t - nb.down_t0) / (nb.down_t1 - nb.down_t0));
      }
      const double y =
          (nb.side == 0 ? -1.0 : 1.0) * (in.module_width + in.module_gap) + nb.along_mm * 1e-3;
      double* mp = d->mocap_pos + 3 * nb_mocap[n];
      mp[0] = nb.across_mm * 1e-3;
      mp[1] = y;
      mp[2] = kFrameZ + z;
      double* mq = d->mocap_quat + 4 * nb_mocap[n];
      mq[0] = std::cos(nb.yaw_deg * kDeg / 2.0);
      mq[1] = 0.0;
      mq[2] = 0.0;
      mq[3] = std::sin(nb.yaw_deg * kDeg / 2.0);
    }
    // Forces on the module: wind, the finish rivets' captures, the clamps.
    mju_zero(d->xfrc_applied, 6 * m->nbody);
    mju_zero(d->qfrc_applied, m->nv);
    const auto [p, r] = module_frame();
    const Eigen::Vector3d com = Eigen::Map<const Eigen::Vector3d>(d->xipos + 3 * module);
    Eigen::Vector3d force = Eigen::Vector3d::Zero(), torque = Eigen::Vector3d::Zero();
    if (in.wind.wind_mps > 0.0) {
      ModuleWind(in.wind, p, r, com, &force, &torque);
      out.wind_n = std::max(out.wind_n, force.norm());
    }
    for (const auto& f : in.finishes) {
      if (t < f.entry || t >= f.set) continue;
      const Eigen::Vector3d at = hole_world(f.hole);
      const Eigen::Vector3d fc(f.side_n * std::cos(f.side_dir), f.side_n * std::sin(f.side_dir),
                               f.up_n);
      force += fc;
      torque += (at - com).cross(fc);
    }
    if (in.clamp_n > 0.0) {
      for (int h = 0; h < 4; ++h) {
        if (!set[h]) continue;
        const Eigen::Vector3d at = hole_world(h);
        Eigen::Vector2d fc = -kClampStick * (at.head<2>() - anchor[h]);
        const double cap = in.mu[h / 2] * 2.0 * in.clamp_n;
        if (fc.norm() > cap) {
          fc *= cap / fc.norm();
          anchor[h] = at.head<2>() + fc / kClampStick;
        }
        const Eigen::Vector3d f3(fc.x(), fc.y(), 0.0);
        force += f3;
        torque += (at - com).cross(f3);
      }
    }
    for (int i = 0; i < 3; ++i) {
      d->xfrc_applied[6 * module + i] = force[i];
      d->xfrc_applied[6 * module + 3 + i] = torque[i];
    }
    // The rails: the breaks' kicks against the straps' preload.
    for (int s = 0; s < 2; ++s) {
      double kick = 0.0;
      for (const auto& br : in.breaks) {
        if (br.side != s || t < br.t || t >= br.t + br.duration_s || br.duration_s <= 0.0) continue;
        const double peak = 2.0 * br.impulse_ns / br.duration_s;
        kick += peak * (1.0 - std::abs(2.0 * (t - br.t) / br.duration_s - 1.0));
      }
      const double z = d->qpos[rail_qpos[s]];
      if (z > 1e-7 || kick > in.strap_preload_n) {
        d->qfrc_applied[rail_dof[s]] =
            kick - in.strap_preload_n - in.strap_stiffness_n_per_mm * 1e3 * std::max(0.0, z);
      }
    }
    mj_step(m, d);
    for (int s = 0; s < 2; ++s) {  // Every step: a kick's lift lasts a millisecond.
      out.rail_lift_mm = std::max(out.rail_lift_mm, d->qpos[rail_qpos[s]] * 1e3);
    }
    if (k % per_sample != 0) continue;
    if (in.trace) {
      std::fprintf(stderr, "t %.4f rail %.5f %.5f", t, d->qpos[rail_qpos[0]] * 1e3,
                   d->qpos[rail_qpos[1]] * 1e3);
      for (int h = 0; h < 4; ++h) {
        std::fprintf(stderr, " | clip%d %.4f", h,
                     (d->geom_xpos[3 * clip[h] + 2] - kClipThick / 2.0) * 1e3);
      }
      std::fprintf(stderr, " | xy0 %.2f %.2f xy3 %.2f %.2f", d->geom_xpos[3 * clip[0]] * 1e3,
                   d->geom_xpos[3 * clip[0] + 1] * 1e3, d->geom_xpos[3 * clip[3]] * 1e3,
                   d->geom_xpos[3 * clip[3] + 1] * 1e3);
      std::fprintf(stderr, "\n");
    }
    // The figures.
    std::array<double, 4> normal{}, pull{}, bearing{};
    double nb_force = 0.0;
    for (int c = 0; c < d->ncon; ++c) {
      const mjContact& con = d->contact[c];
      mjtNum f6[6];
      mj_contactForce(m, d, c, f6);
      const double fn = f6[0];
      for (int h = 0; h < 4; ++h) {
        const bool rail_pair = (con.geom[0] == clip[h] || con.geom[1] == clip[h]) &&
                               (con.geom[0] == rail_geom[h / 2] || con.geom[1] == rail_geom[h / 2]);
        const bool bulb_pair = con.geom[0] == bulb[h] || con.geom[1] == bulb[h];
        const bool wall_pair = con.geom[0] == rivet[h] || con.geom[1] == rivet[h];
        if (rail_pair) normal[h] += fn;
        if (bulb_pair) pull[h] += fn;
        if (wall_pair) bearing[h] += std::hypot(fn, std::hypot(f6[1], f6[2]));
      }
      for (const int g : nb_geom) {
        if ((con.geom[0] == frame && con.geom[1] == g) ||
            (con.geom[1] == frame && con.geom[0] == g)) {
          nb_force += fn;
        }
      }
    }
    out.neighbour_n = std::max(out.neighbour_n, nb_force);
    if (in.trace) {
      std::fprintf(stderr, "  normal %.1f %.1f %.1f %.1f pull %.1f %.1f %.1f %.1f nb %.1f\n",
                   normal[0], normal[1], normal[2], normal[3], pull[0], pull[1], pull[2], pull[3],
                   nb_force);
    }
    // The support's bilinear share at each corner (task 443 R3): what a
    // twist-soft module asks of each.
    double fz = 0.0, sx = 0.0, sy = 0.0;
    for (int h = 0; h < 4; ++h) {
      const double sup = normal[h] - pull[h];
      fz += sup;
      sx += sup * in.holes[h][0];
      sy += sup * in.holes[h][1];
    }
    for (int h = 0; h < 4; ++h) {
      TackHoleFigures& hf = out.holes[h];
      if (set[h]) {
        // The pull averaged over pull_window_s: a pull-out tears the flange
        // quasi-statically, and the flange and clip, rigid here, spread a
        // break's millisecond kick (as 419's cups' bellows spread a grip's).
        auto& w = pull_window[h];
        w.push_back(pull[h]);
        pull_sum[h] += pull[h];
        if (static_cast<int>(w.size()) > window) {
          pull_sum[h] -= w.front();
          w.erase(w.begin());
        }
        const double load = std::max(in.clamp_n, pull_sum[h] / window);
        if (load > hf.pull_n) {
          hf.pull_n = load;
          hf.pull_t = t;
        }
        hf.bearing_n = std::max(hf.bearing_n, bearing[h]);
      }
    }
    // Each corner's share, averaged over the same window: the module twists
    // slowly, not at a kick's millisecond.
    for (int h = 0; h < 4; ++h) {
      const double now = fz / 4.0 + sx * in.holes[h][0] / a2 + sy * in.holes[h][1] / b2;
      share_window[h].push_back(now);
      share_sum[h] += now;
      if (static_cast<int>(share_window[h].size()) > window) {
        share_sum[h] -= share_window[h].front();
        share_window[h].erase(share_window[h].begin());
      }
    }
    for (const auto& f : in.finishes) {
      const int h = f.hole;
      if (t < f.entry || t >= f.set) continue;
      TackHoleFigures& hf = out.holes[h];
      const int side = h / 2;
      const double clip_bottom = d->geom_xpos[3 * clip[h] + 2] - kClipThick / 2.0;
      const double rigid = std::max(0.0, clip_bottom - d->xpos[3 * rail_body[side] + 2]) * 1e3;
      const double share = share_sum[h] / std::max<size_t>(1, share_window[h].size());
      const double twist =
          in.twist_n_per_mm > 0.0 ? std::max(0.0, -share) / in.twist_n_per_mm : 0.0;
      if (rigid + twist > hf.lift_mm) {
        hf.lift_mm = rigid + twist;
        hf.lift_rigid_mm = rigid;
        hf.lift_twist_mm = twist;
        hf.lift_t = t;
      }
      const Eigen::Vector3d now = hole_world(h);
      hf.after_mm = std::max(hf.after_mm, (now - at_entry[h]).head<2>().norm() * 1e3);
    }
    const auto [p2, r2] = module_frame();
    out.slip_mm = std::max(out.slip_mm, (p2 - start).head<2>().norm() * 1e3);
    out.yaw_deg =
        std::max(out.yaw_deg, std::abs(std::atan2(r2(1, 0), r2(0, 0)) / kDeg - in.yaw_deg));
    if (!std::isfinite(p2.x()) || !std::isfinite(p2.z())) {
      out.error = "the tacked stage diverged";
      return out;
    }
  }
  out.ok = true;
  return out;
}

std::string TackInputToJson(const TackStageInput& in) {
  nlohmann::json j;
  j["holes"] = in.holes;
  j["rail_y"] = in.rail_y;
  j["module"] = {in.module_mass, in.module_length, in.module_width, in.module_gap};
  j["rail"] = {in.rail_mass, in.rail_length};
  j["tack"] = in.tack;
  j["release"] = in.release;
  j["end"] = in.end;
  for (const auto& f : in.finishes) {
    j["finishes"].push_back({f.hole, f.look, f.entry, f.set, f.side_n, f.side_dir, f.up_n});
  }
  for (const auto& b : in.breaks)
    j["breaks"].push_back({b.side, b.hole, b.t, b.impulse_ns, b.duration_s});
  for (const auto& n : in.neighbours) {
    j["neighbours"].push_back(
        {n.side, n.down_t0, n.down_t1, n.approach_m, n.along_mm, n.across_mm, n.yaw_deg});
  }
  j["set_down"] = {in.along_mm, in.across_mm, in.yaw_deg};
  j["mu"] = in.mu;
  j["values"] = {in.mu_tip,
                 in.clamp_n,
                 in.room_along_mm,
                 in.room_across_mm,
                 in.rivet_radius_mm,
                 in.strap_preload_n,
                 in.strap_stiffness_n_per_mm,
                 in.twist_n_per_mm,
                 in.timestep,
                 in.sample_s,
                 in.pull_window_s};
  j["wind"] = {in.wind.wind_mps,      in.wind.wind_azimuth, in.wind.wind_flat_sign,
               in.wind.wind_cn,       in.wind.wind_cn_down, in.wind.wind_cn_up,
               in.wind.wind_cp_chord, in.wind.air_density};
  return j.dump();
}

bool TackInputFromJson(const std::string& line, TackStageInput* in, std::string* error) {
  try {
    const nlohmann::json j = nlohmann::json::parse(line);
    TackStageInput t;
    t.holes = j.at("holes").get<std::array<std::array<double, 2>, 4>>();
    t.rail_y = j.at("rail_y");
    const auto& m = j.at("module");
    t.module_mass = m[0];
    t.module_length = m[1];
    t.module_width = m[2];
    t.module_gap = m[3];
    t.rail_mass = j.at("rail")[0];
    t.rail_length = j.at("rail")[1];
    t.tack = j.at("tack").get<std::array<bool, 4>>();
    t.release = j.at("release");
    t.end = j.at("end");
    if (j.contains("finishes")) {
      for (const auto& f : j.at("finishes"))
        t.finishes.push_back({f[0], f[1], f[2], f[3], f[4], f[5], f[6]});
    }
    if (j.contains("breaks")) {
      for (const auto& b : j.at("breaks")) t.breaks.push_back({b[0], b[1], b[2], b[3], b[4]});
    }
    if (j.contains("neighbours")) {
      for (const auto& n : j.at("neighbours"))
        t.neighbours.push_back({n[0], n[1], n[2], n[3], n[4], n[5], n[6]});
    }
    t.along_mm = j.at("set_down")[0];
    t.across_mm = j.at("set_down")[1];
    t.yaw_deg = j.at("set_down")[2];
    t.mu = j.at("mu").get<std::array<double, 2>>();
    const auto& v = j.at("values");
    t.mu_tip = v[0];
    t.clamp_n = v[1];
    t.room_along_mm = v[2];
    t.room_across_mm = v[3];
    t.rivet_radius_mm = v[4];
    t.strap_preload_n = v[5];
    t.strap_stiffness_n_per_mm = v[6];
    t.twist_n_per_mm = v[7];
    t.timestep = v[8];
    t.sample_s = v[9];
    t.pull_window_s = v[10];
    const auto& w = j.at("wind");
    t.wind.wind_mps = w[0];
    t.wind.wind_azimuth = w[1];
    t.wind.wind_flat_sign = w[2];
    t.wind.wind_cn = w[3];
    t.wind.wind_cn_down = w[4];
    t.wind.wind_cn_up = w[5];
    t.wind.wind_cp_chord = w[6];
    t.wind.air_density = w[7];
    *in = t;
    return true;
  } catch (const std::exception& e) {
    *error = e.what();
    return false;
  }
}

}  // namespace cell::layout
