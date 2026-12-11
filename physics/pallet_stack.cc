// The modules standing on an opened pallet as free bodies (task 487). See
// physics/pallet_stack.h.

#include "physics/pallet_stack.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <mujoco/mujoco.h>

#include "bay/bay_hardware.h"
#include "core/mj_handles.h"
#include "physics/sim_settings.h"

namespace cell::layout {
namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr double kDeg = kPi / 180.0;
constexpr double kGap = 0.0005;  // Between frames and over the deck as placed.

std::string Num(double v) {
  char b[64];
  std::snprintf(b, sizeof(b), "%.9g", v);
  return b;
}

// The stack as placed: module j's centre and its turn about x.
struct Place {
  Eigen::Vector3d centre;
  Eigen::Quaterniond quat;
};

double DeckFront(const StackOptions& o) { return -0.5 * (o.modules - 1) * o.pitch - 0.5 * o.pitch; }

std::vector<Place> Places(const StackOptions& o) {
  const double t = bay::kModuleThickness, w = bay::kModuleWidth;
  const double th = o.lean;
  const double step = t / std::cos(th) + kGap;
  std::vector<Place> out;
  const double front = DeckFront(o) + 0.5 * t;
  for (int j = 0; j < o.modules; ++j) {
    Place p;
    // Body x along the long side, y the thickness (toward +y), z up the module.
    p.quat = Eigen::Quaterniond(Eigen::AngleAxisd(-th, Eigen::Vector3d::UnitX()));
    const double z = 0.5 * w * std::cos(th) + 0.5 * t * std::abs(std::sin(th)) + kGap;
    // The bottom's centre line over its place; the centre leans with the module.
    const double y = front + j * step + 0.5 * w * std::sin(th);
    p.centre = Eigen::Vector3d(0.0, y, z);
    out.push_back(p);
  }
  return out;
}

// The back of the stack's last module's bottom, where a backstop stands.
double StackBack(const StackOptions& o) {
  const double step = bay::kModuleThickness / std::cos(o.lean) + kGap;
  return DeckFront(o) + (o.modules - 1) * step + bay::kModuleThickness / std::cos(o.lean);
}

Eigen::Vector3d Gravity(const StackOptions& o) {
  const double b = o.tilt_x + o.hold.back_tilt_deg * kDeg;
  return 9.81 * Eigen::Vector3d(std::sin(o.tilt_y), std::sin(b), -std::cos(b) * std::cos(o.tilt_y));
}

}  // namespace

std::string PalletStackXml(const StackOptions& o) {
  const double l = bay::kModuleLength, w = bay::kModuleWidth, t = bay::kModuleThickness;
  const double front = DeckFront(o), back = StackBack(o);
  const double deck_y = 0.5 * (front + back + 0.05), deck_half_y = 0.5 * (back + 0.05 - front) + 0.02;
  const Eigen::Vector3d g = Gravity(o);
  std::string x = "<mujoco model=\"pallet_stack\">\n";
  x += "  <option timestep=\"" + Num(o.timestep) + "\" gravity=\"" + Num(g.x()) + " " + Num(g.y()) + " " +
       Num(g.z()) + "\" cone=\"elliptic\" impratio=\"10\" integrator=\"implicitfast\"/>\n";
  x += "  <size memory=\"64M\"/>\n";
  x += "  <default><geom solref=\"" + Num(o.solref_s) + " 1\"/></default>\n";
  x += "  <worldbody>\n";
  // The deck (its top at z 0) and its tray: a curb at the back and each end.
  const std::string tray = "priority=\"1\" friction=\"" + Num(o.tray_friction) + " 0.005 0.0001\"";
  x += "    <geom name=\"deck\" type=\"box\" " + tray + " pos=\"0 " + Num(deck_y) + " -0.05\" size=\"" +
       Num(0.5 * l + 0.03) + " " + Num(deck_half_y) + " 0.05\"/>\n";
  const double cz = 0.5 * o.curb_m;
  x += "    <geom name=\"curb_back\" type=\"box\" " + tray + " pos=\"0 " + Num(back + 0.06) + " " + Num(cz) +
       "\" size=\"" + Num(0.5 * l + 0.03) + " 0.01 " + Num(cz) + "\"/>\n";
  for (const int s : {-1, 1}) {
    x += "    <geom name=\"curb_" + std::string(s < 0 ? "lo" : "hi") + "\" type=\"box\" " + tray + " pos=\"" +
         Num(s * (0.5 * l + 0.015)) + " " + Num(deck_y) + " " + Num(cz) + "\" size=\"0.01 " +
         Num(deck_half_y) + " " + Num(cz) + "\"/>\n";
  }
  if (o.hold.backstop) {
    // A plate parallel to the modules, just behind the last one's back.
    const double h = o.hold.backstop_m;
    const Eigen::Vector3d c(0.0, back + 0.011 + 0.5 * h * std::sin(o.lean), 0.5 * h * std::cos(o.lean));
    x += "    <geom name=\"backstop\" type=\"box\" " + tray + " pos=\"" + Num(c.x()) + " " + Num(c.y()) + " " +
         Num(c.z()) + "\" euler=\"" + Num(-o.lean / kDeg) + " 0 0\" size=\"" + Num(0.5 * l) + " 0.01 " +
         Num(0.5 * h) + "\"/>\n";
  }
  x += "    <geom name=\"ground\" type=\"plane\" pos=\"0 0 -0.752\" size=\"20 20 0.1\"/>\n";
  const std::vector<Place> places = Places(o);
  for (int j = 0; j < o.modules; ++j) {
    const Place& p = places[j];
    x += "    <body name=\"m" + std::to_string(j) + "\" pos=\"" + Num(p.centre.x()) + " " + Num(p.centre.y()) + " " +
         Num(p.centre.z()) + "\" quat=\"" + Num(p.quat.w()) + " " + Num(p.quat.x()) + " " + Num(p.quat.y()) + " " +
         Num(p.quat.z()) + "\">\n      <freejoint/>\n";
    x += "      <geom type=\"box\" size=\"" + Num(0.5 * l) + " " + Num(0.5 * t) + " " + Num(0.5 * w) + "\" mass=\"" +
         Num(bay::kModuleMass) + "\" friction=\"" + Num(o.frame_friction) + " 0.005 0.0001\"/>\n    </body>\n";
  }
  x += "  </worldbody>\n</mujoco>\n";
  return x;
}

StackResult RunPalletStack(const StackOptions& o_, const std::vector<StackTake>& takes) {
  StackOptions o = o_;  // Task 519's study settings (sim_settings.h).
  o.timestep *= sim::DtScale("PALLET");
  StackResult r;
  const std::string xml = PalletStackXml(o);
  mjSpec* spec = nullptr;
  char message[1000] = "";
  spec = mj_parseXMLString(xml.c_str(), nullptr, message, sizeof(message));
  if (spec == nullptr) {
    r.error = std::string("MuJoCo: ") + message;
    return r;
  }
  ModelPtr model(mj_compile(spec, nullptr));
  mj_deleteSpec(spec);
  if (!model) {
    r.error = "MuJoCo: the pallet's model does not compile";
    return r;
  }
  mjModel* m = model.get();
  sim::Apply(m, "PALLET");
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  const int n = o.modules;
  // As opened, at the drawn lean; once set right after a fault, upright on the deck.
  std::vector<Place> places = Places(o);
  StackOptions upright_options = o;
  upright_options.lean = 0.0;
  const std::vector<Place> upright = Places(upright_options);
  std::vector<int> body(n), qadr(n), vadr(n), geom(n);
  for (int j = 0; j < n; ++j) {
    body[j] = mj_name2id(m, mjOBJ_BODY, ("m" + std::to_string(j)).c_str());
    qadr[j] = m->jnt_qposadr[m->body_jntadr[body[j]]];
    vadr[j] = m->jnt_dofadr[m->body_jntadr[body[j]]];
    geom[j] = m->body_geomadr[body[j]];
  }
  const double area = bay::kModuleLength * bay::kModuleWidth;
  const double end_area = bay::kModuleThickness * bay::kModuleWidth;
  const double b = o.tilt_x + o.hold.back_tilt_deg * kDeg;
  std::vector<bool> gone(n, false);
  int next = 0;  // The front module, the next to be taken.
  int held = -1;
  Eigen::Vector3d held_p0, held_dir;
  Eigen::Quaterniond held_q;
  double held_t0 = 0.0;
  double q = 0.0;
  Eigen::Vector3d wind = Eigen::Vector3d::Zero();

  auto pose = [&](int j, Eigen::Vector3d* p, Eigen::Matrix3d* rot) {
    *p = Eigen::Map<const Eigen::Vector3d>(d->xpos + 3 * body[j]);
    *rot = Eigen::Map<const Eigen::Matrix<double, 3, 3, Eigen::RowMajor>>(d->xmat + 9 * body[j]);
  };
  auto park = [&](int j) {
    m->geom_contype[geom[j]] = 0;
    m->geom_conaffinity[geom[j]] = 0;
    m->body_gravcomp[body[j]] = 1.0;
    mjtNum* qp = d->qpos + qadr[j];
    qp[0] = 100.0 + 5.0 * j;
    qp[1] = 0.0;
    qp[2] = 10.0;
    qp[3] = 1.0;
    qp[4] = qp[5] = qp[6] = 0.0;
    for (int i = 0; i < 6; ++i) d->qvel[vadr[j] + i] = 0.0;
  };
  auto restack = [&]() {
    places = upright;
    for (int j = 0; j < n; ++j) {
      if (gone[j] || j == held) continue;
      mjtNum* qp = d->qpos + qadr[j];
      qp[0] = places[j].centre.x();
      qp[1] = places[j].centre.y();
      qp[2] = places[j].centre.z();
      qp[3] = places[j].quat.w();
      qp[4] = places[j].quat.x();
      qp[5] = places[j].quat.y();
      qp[6] = places[j].quat.z();
      for (int i = 0; i < 6; ++i) d->qvel[vadr[j] + i] = 0.0;
    }
    mj_forward(m, d);
  };
  auto set_wind = [&](const StackTake* tk) {
    if (tk == nullptr || tk->gust_10m <= 0.0) {
      q = 0.0;
      return;
    }
    const double v = tk->gust_10m * o.height_factor;
    q = 0.5 * o.air_density * v * v;
    const double wx = std::cos(tk->azimuth), wy = std::sin(tk->azimuth);
    wind = Eigen::Vector3d(wx, wy * std::cos(b), wy * std::sin(b));
  };
  auto apply_wind = [&]() {
    for (int j = 0; j < n; ++j) {
      for (int i = 0; i < 6; ++i) d->xfrc_applied[6 * body[j] + i] = 0.0;
    }
    if (q <= 0.0) return;
    int front = -1, last = -1;
    for (int j = 0; j < n; ++j) {
      if (gone[j] || j == held) continue;
      if (front < 0) front = j;
      last = j;
    }
    if (front < 0) return;
    Eigen::Vector3d force[2];
    const int ends[2] = {front, last};
    for (int k = 0; k < 2; ++k) {
      Eigen::Vector3d p;
      Eigen::Matrix3d rot;
      pose(ends[k], &p, &rot);
      const Eigen::Vector3d nrm = rot.col(1);
      const double c = wind.dot(nrm);
      // The front module's glass faces -y: windward when the wind blows toward +y.
      const bool windward = k == 0 ? c > 0.0 : c < 0.0;
      double cp = windward ? o.cp_windward : o.cp_leeward;
      if (c < 0.0) cp *= o.hold.screen;  // From behind the stack.
      // A backstop covers the last module's back: the plate, not the module, takes that face's pressure.
      if (k == 1 && o.hold.backstop) cp *= std::max(0.0, 1.0 - o.hold.backstop_m / bay::kModuleWidth);
      force[k] = q * area * cp * c * nrm;
    }
    for (int k = 0; k < 2; ++k) {
      for (int i = 0; i < 3; ++i) d->xfrc_applied[6 * body[ends[k]] + i] += force[k][i];
    }
    for (int j = front; j <= last; ++j) {
      if (gone[j] || j == held) continue;
      Eigen::Vector3d p;
      Eigen::Matrix3d rot;
      pose(j, &p, &rot);
      const Eigen::Vector3d ax = rot.col(0);
      const double e = wind.dot(ax);
      const Eigen::Vector3d f = q * end_area * (o.cp_windward + o.cp_leeward) * o.hold.screen * e * ax;
      for (int i = 0; i < 3; ++i) d->xfrc_applied[6 * body[j] + i] += f[i];
    }
  };
  auto drive_held = [&]() {
    if (held < 0) return;
    const double tau = std::clamp((d->time - held_t0) / o.retreat_s, 0.0, 1.0);
    const double s = tau * tau * tau * (10.0 - 15.0 * tau + 6.0 * tau * tau);
    const double ds = 30.0 * tau * tau * (1.0 - tau) * (1.0 - tau) / o.retreat_s;
    const Eigen::Vector3d p = held_p0 + o.retreat_m * s * held_dir;
    const Eigen::Vector3d v = o.retreat_m * ds * held_dir;
    mjtNum* qp = d->qpos + qadr[held];
    for (int i = 0; i < 3; ++i) qp[i] = p[i];
    qp[3] = held_q.w();
    qp[4] = held_q.x();
    qp[5] = held_q.y();
    qp[6] = held_q.z();
    for (int i = 0; i < 3; ++i) {
      d->qvel[vadr[held] + i] = v[i];
      d->qvel[vadr[held] + 3 + i] = 0.0;
    }
  };
  const int plate = mj_name2id(m, mjOBJ_GEOM, "backstop");
  const long window = std::max(1L, std::lround(0.05 / o.timestep));
  double plate_sum = 0.0;
  long plate_steps = 0;
  auto run = [&](double seconds) {
    const long steps = std::lround(seconds / o.timestep);
    for (long s = 0; s < steps; ++s) {
      drive_held();
      apply_wind();
      sim::Step(3, m, d);
      ++r.steps;
      if (plate < 0) continue;
      for (int c = 0; c < d->ncon; ++c) {  // Task 490: the force on the plate.
        if (d->contact[c].geom1 != plate && d->contact[c].geom2 != plate) continue;
        mjtNum f[6];
        mj_contactForce(m, d, c, f);
        plate_sum += f[0];
      }
      if (++plate_steps == window) {
        r.plate_n = std::max(r.plate_n, plate_sum / static_cast<double>(window));
        plate_sum = 0.0;
        plate_steps = 0;
      }
    }
  };
  // Measures every module left against its place; counts each once.
  const double deck_lo = DeckFront(o) - 0.02, deck_hi = StackBack(o) + 0.08;
  auto check = [&](int take, bool after_take, double gust, double* worst_turn, double* worst_slide) {
    bool any = false;
    int left = 0;
    for (int j = 0; j < n; ++j) left += gone[j] ? 0 : 1;
    for (int j = 0; j < n; ++j) {
      if (gone[j] || j == held) continue;
      Eigen::Vector3d p;
      Eigen::Matrix3d rot;
      pose(j, &p, &rot);
      const Eigen::Matrix3d r0 = places[j].quat.toRotationMatrix();
      const double turn = Eigen::AngleAxisd(r0.transpose() * rot).angle() / kDeg;
      const Eigen::Vector3d foot = p - 0.5 * bay::kModuleWidth * rot.col(2);
      const Eigen::Vector3d foot0 = places[j].centre - 0.5 * bay::kModuleWidth * r0.col(2);
      const double slide = std::hypot(foot.x() - foot0.x(), foot.y() - foot0.y());
      *worst_turn = std::max(*worst_turn, turn);
      *worst_slide = std::max(*worst_slide, 1e3 * slide);
      const bool off = foot.y() < deck_lo || foot.y() > deck_hi || foot.z() < -0.05 ||
                       std::abs(foot.x()) > 0.5 * bay::kModuleLength + 0.05;
      const bool fallen = off || turn > o.fall_deg;
      if (!fallen && turn <= o.lean_deg && slide <= o.slide_m) continue;
      any = true;
      StackFault f;
      f.take = take;
      f.slot = j;
      f.left = left;
      f.fallen = fallen;
      f.after_take = after_take;
      f.turn_deg = turn;
      f.slide_mm = 1e3 * slide;
      f.gust_10m = gust;
      r.faults.push_back(f);
    }
    if (any) restack();
  };
  mj_forward(m, d);
  run(o.settle_s);
  const int count = std::min<int>(n, static_cast<int>(takes.size()));
  for (int i = 0; i < count; ++i) {
    const StackTake& tk = takes[i];
    set_wind(&tk);
    run((tk.stand_s >= 0.0 ? tk.stand_s : o.stand_s) + o.work_s);
    double turn = 0.0, slide = 0.0;
    check(i, false, tk.gust_10m, &turn, &slide);
    // The grip: the front module as it stands now.
    held = next;
    Eigen::Vector3d p;
    Eigen::Matrix3d rot;
    pose(held, &p, &rot);
    held_p0 = p;
    held_q = Eigen::Quaterniond(rot);
    held_dir = (-rot.col(1) + rot.col(2)).normalized();
    held_t0 = d->time;
    run(o.retreat_s + 0.5);
    gone[held] = true;
    park(held);
    held = -1;
    ++next;
    mj_forward(m, d);
    double take_turn = 0.0;
    if (next < n) {
      Eigen::Vector3d p1;
      Eigen::Matrix3d r1;
      pose(next, &p1, &r1);
      take_turn = Eigen::AngleAxisd(places[next].quat.toRotationMatrix().transpose() * r1).angle() / kDeg;
    }
    check(i, true, tk.gust_10m, &turn, &slide);
    if (std::getenv("SBA_STACK_TRACE") != nullptr) {
      for (int j = next; j < n; j += std::max(1, (n - next) / 4)) {
        Eigen::Vector3d p2;
        Eigen::Matrix3d r2;
        pose(j, &p2, &r2);
        std::fprintf(stderr, "take %d module %d lean %.3f deg centre %.4f %.4f %.4f\n", i, j,
                     std::atan2(r2(1, 2), r2(2, 2)) / kDeg, p2.x(), p2.y(), p2.z());
      }
    }
    r.worst_turn_deg.push_back(turn);
    r.worst_slide_mm.push_back(slide);
    r.take_turn_deg.push_back(take_turn);
    if (!std::isfinite(d->qpos[0])) {
      r.error = "the pallet's physics diverged";
      return r;
    }
  }
  r.ok = true;
  return r;
}

}  // namespace cell::layout
