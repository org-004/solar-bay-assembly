// The placement run in MuJoCo, its sensors and its gates; see placement_run.h.
#include "field_placement/placement_run.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <deque>
#include <random>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "core/mj_handles.h"
#include "core/portable_random.h"
#include "field_placement/engage_offset.h"
#include "field_placement/entry_drive.h"
#include "field_placement/entry_path.h"
#include "field_placement/joint_model.h"
#include "field_placement/p1_imu.h"
#include "field_placement/placement_math.h"
#include "field_placement/site_shapers.h"

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr double kDeg = kPi / 180.0;
constexpr double kControlStep = 0.0005;  // s, the controller's step
constexpr double kForceSigma = 5.0;
constexpr double kPreRoll = 1.0;
constexpr double kAfterRelease = 0.5;
constexpr double kGiveUp = 25.0;
constexpr double kResidualWindow = 0.5;
// Run 119, the latch's holes per draw: the BOM 1/2 in hole's range (pub, 109),
// each hole's centre within +-0.5 mm along the tube and +-0.25 deg around it
// of nominal (ours: punched or drilled on a CNC line), the pin's axis within
// +-0.1 mm of its hole's centre as the cell places the plunger (ours).
constexpr double kLatchHoleMin = 0.546 * 0.0254, kLatchHoleMax = 0.581 * 0.0254;
constexpr double kLatchHoleAlong = 0.0005;
constexpr double kLatchHoleAngle = 0.25 * kDeg;
constexpr double kLatchPinPlace = 0.0001;
// Run 119: the hold after release (ours; the knob's sigma is SensorSettings').
constexpr double kLatchHold = 2.0;  // s after release the latch is watched

ModelPtr Compile(const std::string& xml) {
  char error[1000] = "";
  mjSpec* spec = mj_parseXMLString(xml.c_str(), nullptr, error, sizeof(error));
  if (spec == nullptr) {
    std::fprintf(stderr, "placement: %s\n", error);
    return ModelPtr(nullptr);
  }
  ModelPtr model(mj_compile(spec, nullptr));
  if (!model) std::fprintf(stderr, "placement: %s\n", mjs_getError(spec));
  mj_deleteSpec(spec);
  return model;
}

int Id(const mjModel* m, mjtObj type, const char* name) {
  const int id = mj_name2id(m, type, name);
  if (id < 0) std::fprintf(stderr, "placement: no %s\n", name);
  return id;
}

Mat3 SiteRot(const mjData* d, int site) {
  const double* r = d->site_xmat + 9 * site;
  return {{{r[0], r[1], r[2]}, {r[3], r[4], r[5]}, {r[6], r[7], r[8]}}};
}
Vec3 SitePos(const mjData* d, int site) {
  const double* p = d->site_xpos + 3 * site;
  return {p[0], p[1], p[2]};
}
Mat3 BodyRot(const mjData* d, int body) {
  const double* r = d->xmat + 9 * body;
  return {{{r[0], r[1], r[2]}, {r[3], r[4], r[5]}, {r[6], r[7], r[8]}}};
}

// Settles the scene before the arrival with the servos at their arrival
// command and the damping raised.
// Task 215: at `ctrl` when given (the entry's start), else at zero.
void PreRoll(const mjModel* cm, mjData* d, double seconds = kPreRoll,
             const std::vector<double>* ctrl = nullptr) {
  mjModel* m = const_cast<mjModel*>(cm);
  std::vector<double> damping(m->dof_damping, m->dof_damping + m->nv);
  for (int i = 0; i < m->nv; ++i) m->dof_damping[i] = 20 * damping[i] + 50;
  for (int i = 0; i < m->nu; ++i) d->ctrl[i] = ctrl != nullptr ? (*ctrl)[i] : 0;
  const int steps = static_cast<int>(seconds / m->opt.timestep);
  for (int i = 0; i < steps; ++i) mj_step(m, d);
  std::copy(damping.begin(), damping.end(), m->dof_damping);
  for (int i = 0; i < m->nv; ++i) d->qvel[i] = 0;
  d->time = 0;
  mj_forward(m, d);
}

struct JointState {
  double gap_min = 0, gap_side = 0, tilt = 0, roll = 0;  // m, m, rad, rad
};

// The face's rim against the shoulder plane, in the neck's frame.
JointState MeasureJoint(const mjData* d, int s_end, int s_shoulder, int s_neck) {
  JointState j;
  const Mat3 re = SiteRot(d, s_end), rs = SiteRot(d, s_shoulder);
  const Vec3 e = SitePos(d, s_end), sh = SitePos(d, s_shoulder);
  j.gap_min = 1e9;
  double phi_min = 0;
  for (int k = 0; k < 72; ++k) {
    const double phi = 2 * kPi * k / 72;
    const Vec3 rim = e + re * Vec3{kTubeRadius * std::cos(phi), 0, kTubeRadius * std::sin(phi)};
    const double gap = (Transpose(rs) * (rim - sh)).y;
    if (gap < j.gap_min) {
      j.gap_min = gap;
      phi_min = phi;
    }
  }
  const double side = phi_min + kPi / 2;
  const Vec3 rim = e + re * Vec3{kTubeRadius * std::cos(side), 0, kTubeRadius * std::sin(side)};
  j.gap_side = (Transpose(rs) * (rim - sh)).y;
  const Mat3 rel = Transpose(re) * SiteRot(d, s_neck);
  j.tilt = std::acos(std::fmin(1.0, rel[1][1]));
  j.roll = std::atan2(-rel[2][0], rel[0][0]);
  return j;
}

// Frequency from the zero crossings of a sampled signal about its mean.
double CrossingHz(const std::vector<double>& x, double dt) {
  double mean = 0;
  for (double v : x) mean += v / x.size();
  std::vector<double> times;
  for (size_t i = 1; i < x.size(); ++i) {
    const double a = x[i - 1] - mean, b = x[i] - mean;
    if ((a < 0) != (b < 0)) times.push_back(dt * (i - 1 + a / (a - b)));
  }
  if (times.size() < 3) return 0;
  return (times.size() - 1) / (2.0 * (times.back() - times.front()));
}

}  // namespace

ShaperModes ShaperModesFor(double k, const BayFigures& bay) {
  // Task 236: the across mode re-fitted with run 235's masts (640 kN/m,
  // placement_sweep --modes; it was 0.983 / 1.289 / 1.508 and 1.009 / 1.320 /
  // 1.510 at 52 kN/m); along, bounce and the overhangs did not move; the yaw
  // on the masts is kept (its ring-down fit scatters 3.0-7.3 Hz).
  // placement_sweep --modes at each tyre (task 146): the rover's roll
  // (tyre_roll), surge (tyre_y), bounce (tyre_z), the bay's yaw on the masts
  // (mast_yaw), the overhangs opposite in the world and the bay's bending.
  ShaperModes s;
  s.tyre_zeta = TyreZetaFor(k);
  if (bay.CgOffset() != 0.0 || bay.modules != 9) {
    // Task 181: the 8-module bay at hold_2/hold_6 (placement_sweep --modes
    // --bay 8). Its first bending is the 3.020 m overhang's, as the 9-module
    // bay's: the ring-down of the longer tip alone mixes in the bay's pitch on
    // the masts (3.8-4.8 Hz), so the 9-module bay's figure is kept for it.
    // Task 279: its slide's period is not its surge's ring-down (2.142 /
    // 2.823 / 3.298 Hz, joint pushed): on that the post-brake ring reopened
    // P6's seat band and the bay crept at the seat speed for ~0.27 s (54 of
    // 100 draws at 300 kN/m, task 276). The slide steps on 2.288 / 2.918 /
    // 3.443 Hz, the surge the scene rings at in P6 (task 276's screen).
    if (k < 225e3) {
      s.slide_hz = 2.288;
      s.across_hz = 1.061, s.along_hz = 2.142, s.bounce_hz = 2.734, s.yaw_hz = 1.627;
      s.overhang_hz = 3.132, s.bay_hz = 6.438;
    } else if (k < 400e3) {
      s.slide_hz = 2.918;
      s.across_hz = 1.562, s.along_hz = 2.823, s.bounce_hz = 3.556, s.yaw_hz = 1.733;
      s.overhang_hz = 3.351, s.bay_hz = 6.502;
    } else {
      s.slide_hz = 3.443;
      s.across_hz = 1.978, s.along_hz = 3.298, s.bounce_hz = 5.031, s.yaw_hz = 1.858;
      s.overhang_hz = 3.438, s.bay_hz = 6.780;
    }
    return s;
  }
  // Task 279: the 9-module bay's slide steps on its surge's ring-down.
  if (k < 225e3) {
    s.across_hz = 1.032, s.along_hz = 2.288, s.bounce_hz = 2.737, s.yaw_hz = 1.516;
    s.overhang_hz = 2.547, s.bay_hz = 6.438;
  } else if (k < 400e3) {
    s.across_hz = 1.524, s.along_hz = 2.918, s.bounce_hz = 3.712, s.yaw_hz = 1.549;
    s.overhang_hz = 2.731, s.bay_hz = 6.502;
  } else {
    s.across_hz = 1.931, s.along_hz = 3.443, s.bounce_hz = 4.640, s.yaw_hz = 1.366;
    s.overhang_hz = 2.937, s.bay_hz = 6.780;
  }
  s.slide_hz = s.along_hz;
  return s;
}

namespace {

// Each tyre-borne mode's range over the given tables (yaw is not monotonic
// in the stiffness): a ZV at each end of it, at the softest and the stiffest
// tyre's zeta; the bay's bending one ZV at the middle of its range.
ShaperModes RobustOver(const std::vector<ShaperModes>& t) {
  ShaperModes s = t.size() > 2 ? t[1] : t.front();
  auto range = [&](double ShaperModes::* f, double* lo, double* hi) {
    *lo = *hi = t.front().*f;
    for (const ShaperModes& m : t) {
      *lo = std::min(*lo, m.*f);
      *hi = std::max(*hi, m.*f);
    }
  };
  range(&ShaperModes::across_hz, &s.across_lo_hz, &s.across_hz);
  range(&ShaperModes::along_hz, &s.along_lo_hz, &s.along_hz);
  range(&ShaperModes::bounce_hz, &s.bounce_lo_hz, &s.bounce_hz);
  range(&ShaperModes::yaw_hz, &s.yaw_lo_hz, &s.yaw_hz);
  range(&ShaperModes::overhang_hz, &s.overhang_lo_hz, &s.overhang_hz);
  range(&ShaperModes::slide_hz, &s.slide_lo_hz, &s.slide_hz);
  double lo = 0, hi = 0;
  range(&ShaperModes::bay_hz, &lo, &hi);
  s.bay_hz = 0.5 * (lo + hi);
  s.lo_zeta = t.front().tyre_zeta;
  s.tyre_zeta = t.back().tyre_zeta;
  return s;
}

}  // namespace

ShaperModes DesignShaperModes(const BayFigures& bay) {
  return RobustOver({ShaperModesFor(kTableTyres[0], bay), ShaperModesFor(kTableTyres[1], bay),
                     ShaperModesFor(kTableTyres[2], bay)});
}

ShaperModes RobustShaperModes(double lo_k, double hi_k, const BayFigures& bay) {
  return RobustOver({ShaperModesFor(lo_k, bay), ShaperModesFor(hi_k, bay)});
}

ShaperModes SiteShaperModes(const SiteSense& site, const BayFigures& bay) {
  if (!SiteTrusted(site)) return DesignShaperModes(bay);
  const double i = SiteIndex(site);
  const int table = static_cast<int>(std::lround(i));
  if (std::abs(SitePlace(site) - table) <= kOnTable) return ShaperModesFor(kTableTyres[table], bay);
  if (i > 0 && i < 2)
    return SensedShaperModes(site, bay);  // task 396: the sensed site, not the bracket
  return RobustShaperModes(kTableTyres[i < 1 ? 0 : 1], kTableTyres[i < 1 ? 1 : 2], bay);
}

Draw SampleDraw(std::uint32_t seed, int index) {
  std::mt19937 rng(seed * 1000003u + static_cast<std::uint32_t>(index) * 7919u + 17u);
  auto u = [&](double half) { return UniformReal(rng, -half, half); };
  Draw d;
  // Task 146: the rover's stop at the hand-over pose, run 166's design error
  // driving and stopped (+-0.10 m, +-1.0 deg; run 104's portal +-0.15 m across).
  d.rover_x = u(0.10);
  d.rover_y = u(0.10);
  d.heading = u(1.0 * kDeg);
  d.pitch = u(1.1 * kDeg);
  d.pile_a_y = u(0.05);
  d.pile_a_x = u(0.015);
  d.pile_a_z = u(0.02);
  d.prev_x = u(0.015);
  d.prev_z = u(0.02);
  d.pile_b_y = u(0.05);
  d.pile_b_x = u(0.015);
  d.pile_b_z = u(0.02);
  d.neck_roll = u(5.0 * kDeg);
  d.end_fixity = UniformReal(rng, 0.0, 0.95);
  // Run 119 (drawn after the rest, so that run 117's draws are unchanged).
  d.neck_hole_d = UniformReal(rng, kLatchHoleMin, kLatchHoleMax);
  d.neck_hole_x = u(kTubeRadius * kLatchHoleAngle);
  d.neck_hole_y = u(kLatchHoleAlong);
  d.pin_x = u(kTubeRadius * kLatchHoleAngle) + u(kLatchPinPlace);
  d.pin_y = u(kLatchHoleAlong) + u(kLatchPinPlace);
  return d;
}

SensorSettings CameraSensor() {
  SensorSettings s;
  s.frame_period = 0.010;
  s.latency = 0.020;
  s.angle_sigma_deg = 0.01;
  s.coarse_capture = 0;
  return s;
}

std::string SensorLine(const SensorSettings& s) {
  char line[400];
  std::snprintf(
      line, sizeof(line),
      "sensor: frames %.0f Hz, latency %.0f ms (est.), sigma neck %.3f mm, %.3f deg, saddle %.2f mm, pin "
      "%.3f mm; P1 %s %.2f s after the shroud's skirts %.2f s, sigma %.3f mm, %.3f deg",
      1.0 / s.frame_period, s.latency * 1e3, s.neck_sigma * 1e3, s.angle_sigma_deg,
      s.saddle_sigma * 1e3, s.pin_sigma * 1e3,
      s.coarse_capture > 0 ? "a snapshot, held still" : "five frames, no snapshot",
      s.coarse_capture, SkirtsDelay(s), s.coarse_sigma * 1e3, s.coarse_angle_deg);
  return line;
}

ControlSettings ControllerSettings(const Draw& draw, const RunSettings& settings) {
  ControlSettings cs;
  cs.bay = settings.model.bay;
  cs.carriage_height = ArrivalGripHeight(draw, settings.model);
  const BayFigures& bay = settings.model.bay;
  const BayFigures& table = settings.shapers_of == 8   ? EightModuleBay()
                            : settings.shapers_of == 9 ? NineModuleBay()
                                                       : bay;
  cs.shaper_modes =
      settings.site.known ? SiteShaperModes(settings.site, table) : DesignShaperModes(table);
  cs.shaped = settings.shaped;
  cs.stabilised = settings.stabilised;
  cs.entry_speed = settings.entry_speed;
  cs.cruise_speed = settings.cruise_speed;
  cs.seat_speed = settings.seat_speed;
  cs.lower_accel = settings.lower_accel;
  cs.mast_speed = settings.mast_speed;
  cs.mast_accel = settings.mast_accel;
  cs.seat_zone = settings.seat_zone;
  cs.pre_seat_zone = settings.pre_seat_zone;
  cs.pre_seat_speed = settings.pre_seat_speed;
  cs.junction_speed = settings.junction_speed;
  cs.pitch_to_y = settings.pitch_to_y;
  cs.per_axis_shaping = settings.per_axis_shaping;
  cs.axis_modes = settings.axis_modes;
  cs.lower_modes = settings.lower_modes;
  cs.approach_modes = settings.approach_modes;
  cs.lower_overshoot = settings.lower_overshoot;
  cs.admittance_scale = settings.admittance_scale;
  cs.clearance = settings.model.clearance;
  cs.lead_in = settings.model.lead_in;
  cs.engage_offset_max =
      settings.engage_offset
          ? EngageOffsetMax(cs.clearance, kNeckLength, settings.sensor.neck_sigma,
                            settings.sensor.angle_sigma_deg * kDeg)
          : 0;
  cs.latch = settings.latch;
  cs.standoff = settings.standoff;
  cs.settle_window =
      settings.settle_window < 0 ? 0.5 / cs.shaper_modes.SlowestAcross() : settings.settle_window;
  cs.slide_accel = settings.slide_accel < 0 ? DriveAccel(bay) : settings.slide_accel;
  cs.surge_gain = settings.surge_gain;
  cs.surge_hp = settings.surge_hp;
  cs.surge_lp = settings.surge_lp;
  cs.seat_gap = settings.seat_gap;
  cs.seat_gap_max = settings.seat_gap_max;
  cs.seat_hold = settings.seat_hold;
  cs.window_average = settings.window_average;
  cs.frame_period = settings.sensor.frame_period;  // task 219
  cs.latency = settings.sensor.latency;
  cs.coarse_capture = settings.sensor.coarse_capture > 0;
  cs.fit_window = settings.fit_window;
  cs.fit_rms = settings.fit_rms;
  cs.fit_amp = settings.fit_amp;
  cs.quiet_share = settings.quiet_share;
  cs.grouped_moves = settings.grouped_moves;
  cs.verify_fine = settings.verify_fine;
  cs.settle_window_z =
      settings.settle_window_z < 0
          ? 0.5 / std::min(cs.shaper_modes.SlowestAlong(), cs.shaper_modes.SlowestOverhang())
          : settings.settle_window_z;
  cs.seat_band = settings.seat_band;
  cs.gap_gain = settings.gap_gain;
  cs.slide_decel = settings.slide_decel < 0 ? DriveAccel(bay) : settings.slide_decel;
  // Task 279: the slide steps on the surge it rings (ShaperModes::slide_hz).
  cs.slide_period =
      settings.slide_period < 0 ? 1.0 / cs.shaper_modes.SlowestSlide() : settings.slide_period;
  return cs;
}

Placement RunPlacement(const Draw& draw, const RunSettings& settings) {
  Placement out;
  // Task 215: the scene with the entry's joints when the entry is driven.
  ModelSettings scene = settings.model;
  scene.entry_joints = settings.drive_entry;
  ModelPtr model = Compile(PlacementXml(draw, scene));
  if (!model) {
    out.gate = "model";
    return out;
  }
  const mjModel* m = model.get();
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  // Task 215: settled at the entry's start (stopped in the aisle, bay raised) when it is driven,
  // else at the hand-over pose.
  EntryFigures entry_figures = DesignEntryFigures();
  entry_figures.lower_lead = settings.entry_lower_lead;
  // Task 296: the entry's ZV on 162's along mode scaled down by the site's shapers' slowest surge
  // over the 300 kN/m table's (1 there and on stiffer sites: up, 9 @ 500 draw 34 went 1,459 to
  // 1,487 N axial): 3.05 Hz at 150 kN/m left a surge at the stop that took the tube to 42.9 mm of
  // the neck (9 modules, -15 %, 5 %, draw 47; 58.6 mm so). The site's first bay: 3.05.
  if (settings.site.known) {
    const int of = settings.shapers_of;
    const BayFigures& t = of == 8   ? EightModuleBay()
                          : of == 9 ? NineModuleBay()
                                    : settings.model.bay;
    entry_figures.along_hz *=
        std::min(1.0, ControllerSettings(draw, settings).shaper_modes.SlowestAlong() /
                          ShaperModesFor(kTableTyres[1], t).along_hz);
  }
  const EntryPlan entry_plan(entry_figures, draw.heading,
                             EntryHeading(settings.model));  // task 418: its heading
  if (settings.drive_entry) {
    const std::vector<double> start = SetEntryStart(m, d, entry_plan);
    PreRoll(m, d, kPreRoll, &start);
  } else {
    PreRoll(m, d);
  }
  // Task 146: the entry's residual sway at the hand-over: the overhangs swing
  // across together (the bay's first bending, 6.40 Hz) at entry_sway at
  // their ends, from their roots' yaw hinges.
  const BayFigures& bay = settings.model.bay;
  if (settings.entry_sway > 0 && !settings.drive_entry) {
    // Task 181: each overhang its own length, both ends at entry_sway.
    d->qvel[m->jnt_dofadr[Id(m, mjOBJ_JOINT, "near0_w")]] =
        2 * kPi * 6.40 * settings.entry_sway / bay.NearOverhang();
    d->qvel[m->jnt_dofadr[Id(m, mjOBJ_JOINT, "far0_w")]] =
        -(2 * kPi * 6.40 * settings.entry_sway / bay.FarOverhang());
  }

  const int s_neck = Id(m, mjOBJ_SITE, "neck_tip"), s_end = Id(m, mjOBJ_SITE, "end_face");
  const int s_far = Id(m, mjOBJ_SITE, "far_point"), s_seat = Id(m, mjOBJ_SITE, "saddle_b");
  const int s_shoulder = Id(m, mjOBJ_SITE, "shoulder"), s_lead = Id(m, mjOBJ_SITE, "lead"),
            s_target = Id(m, mjOBJ_SITE, "target");
  // Task 418: the joint by its parts (b_placed the neck's body, b_tip the plain end's), whichever
  // bay each is on.
  const int b_bay = Id(m, mjOBJ_BODY, "bay"), b_placed = m->site_bodyid[s_shoulder],
            b_tip = m->site_bodyid[s_end];
  const int g_far = Id(m, mjOBJ_GEOM, "far_tube");
  const int g_sl = Id(m, mjOBJ_GEOM, "saddle_b_l"), g_sr = Id(m, mjOBJ_GEOM, "saddle_b_r");
  const int e_clamp = Id(m, mjOBJ_EQUALITY, "clamp"), e_lock = Id(m, mjOBJ_EQUALITY, "roll_lock");
  const int j_roll = Id(m, mjOBJ_JOINT, "bay_roll"), j_tyre = Id(m, mjOBJ_JOINT, "tyre_roll");
  // Task 146: the masts' along load cell, the carriage's accelerometer, the
  // drive's heading (the accelerometer reads along it), the axes' joints.
  const int a_mast_q = m->sensor_adr[Id(m, mjOBJ_SENSOR, "mast_y_q")];
  const int a_mast_v = m->sensor_adr[Id(m, mjOBJ_SENSOR, "mast_y_v")];
  const int a_acc = m->sensor_adr[Id(m, mjOBJ_SENSOR, "car_acc")];
  const int j_mast_y = Id(m, mjOBJ_JOINT, "mast_y");
  const double mast_k = m->jnt_stiffness[j_mast_y],
               mast_c = m->dof_damping[m->jnt_dofadr[j_mast_y]];
  const int b_drive = Id(m, mjOBJ_BODY, "drive");
  int q_axis[kAxes];
  {
    const char* names[kAxes] = {"car_y", "car_x", "car_z", "car_yaw", "car_pitch", "car_roll"};
    for (int a = 0; a < kAxes; ++a) q_axis[a] = m->jnt_qposadr[Id(m, mjOBJ_JOINT, names[a])];
  }
  const int a_neck = m->sensor_adr[Id(m, mjOBJ_SENSOR, "neck_pos")];
  const int a_quat = m->sensor_adr[Id(m, mjOBJ_SENSOR, "neck_quat")];
  const int a_seat = m->sensor_adr[Id(m, mjOBJ_SENSOR, "saddle_pos")];
  const int a_pitch = m->sensor_adr[Id(m, mjOBJ_SENSOR, "rover_pitch")];
  const int a_roll = m->sensor_adr[Id(m, mjOBJ_SENSOR, "rover_roll")];
  int a_q[kAxes], a_v[kAxes], a_f[kAxes];
  for (int a = 0; a < kAxes; ++a) {
    a_q[a] = m->sensor_adr[Id(m, mjOBJ_SENSOR, ("q" + std::to_string(a)).c_str())];
    a_v[a] = m->sensor_adr[Id(m, mjOBJ_SENSOR, ("v" + std::to_string(a)).c_str())];
    a_f[a] = m->sensor_adr[Id(m, mjOBJ_SENSOR, ("f" + std::to_string(a)).c_str())];
  }
  {
    const Mat3 r = SiteRot(d, s_target);
    out.neck_tilt_deg = std::atan2(r[2][1], std::hypot(r[0][1], r[1][1])) / kDeg;
    const double run =
        settings.model.bay.length - (settings.model.row_support ? 0.0 : kSaddleBeforeEnd);
    out.neck_rise_deg =
        out.neck_tilt_deg -  // task 305: the bay's own, less its supports' chord
        std::atan2(draw.pile_a_z - draw.prev_z + std::tan(settings.model.crest_deg * kDeg) * run,
                   run) /
            kDeg;
  }
  std::mt19937 noise(0x5eed + static_cast<std::uint32_t>(std::abs(draw.rover_x) * 1e7));
  NormalDraw normal(0.0, 1.0);
  std::mt19937 pin_noise(0x1a7c + static_cast<std::uint32_t>(std::abs(draw.rover_x) * 1e7));
  NormalDraw pin_normal(0.0,
                        1.0);  // run 119: its own, so that the other sensors read as without it
  const double pitch_arrival = d->sensordata[a_pitch], roll_arrival = d->sensordata[a_roll];
  const ControlSettings cs = ControllerSettings(draw, settings);
  const double grip_height = cs.carriage_height;
  PlacementController controller(cs);
  Latch latch(settings.latch_design, draw, settings.model.clearance, settings.model.lead_in);
  std::deque<std::pair<double, CameraFrame>> pending;
  // The controller steps every kControlStep; the physics in `substeps` steps
  // of the model's time step between (run 117: 0.05 ms for the axial chain).
  const double base_dt = m->opt.timestep;  // task 501: contact_timestep from P6 on
  int substeps = std::max(1, static_cast<int>(std::lround(kControlStep / m->opt.timestep)));
  const SensorSettings& sensor = settings.sensor;
  const int frame_steps =
      std::max(1, static_cast<int>(std::lround(sensor.frame_period / kControlStep)));
  const double angle_sigma = sensor.angle_sigma_deg * kDeg;
  // Task 219: P1's snapshot, its own noise so that the frames read as without it.
  std::mt19937 coarse_noise(0xc0a5 + static_cast<std::uint32_t>(std::abs(draw.rover_x) * 1e7));
  CameraFrame coarse;
  bool coarse_taken = sensor.coarse_capture <= 0, coarse_sent = coarse_taken;
  // P1's snapshot from the scene's neck, its rotation and the saddle's seat
  // (truth at the capture's middle, its own noise), stamped `at`.
  auto snapshot = [&](const double* p, const double* q, const double* s, double at) {
    coarse_taken = true;
    coarse.stamp = at;
    coarse.coarse = true;
    const double sc = sensor.coarse_sigma, sa = sensor.coarse_angle_deg * kDeg;
    coarse.neck = {p[0] + sc * normal(coarse_noise), p[1] + sc * normal(coarse_noise),
                   p[2] + sc * normal(coarse_noise)};
    coarse.neck_rot = Rz(sa * normal(coarse_noise)) * Rx(sa * normal(coarse_noise)) *
                      Ry(sa * normal(coarse_noise)) * FromQuat({q[0], q[1], q[2], q[3]});
    coarse.saddle = {s[0] + sc * normal(coarse_noise), s[1] + sc * normal(coarse_noise),
                     s[2] + sc * normal(coarse_noise)};
  };
  // Task 253: the snapshot's capture on the placement's clock (from the hand-over): taken at its
  // middle, sent at its end; in the entry's settle (p1_in_settle, task 388's p1_imu: p1_imu.h) back
  // to back from the motion's end.
  double coarse_take = SkirtsDelay(sensor) + sensor.coarse_capture / 2,
         coarse_send = SkirtsDelay(sensor) + sensor.coarse_capture;
  const bool imu_fix = settings.drive_entry && settings.p1_imu && sensor.coarse_capture > 0;
  SettleCaptures captures(
      settings.drive_entry && (settings.p1_in_settle || imu_fix) && sensor.coarse_capture > 0,
      entry_plan.seconds() + SkirtsDelay(sensor),
      sensor.coarse_capture);  // task 486: J's skirts first
  ImuTrack imu;
  ShroudClearance shrouds(
      m, bay,
      ShroudsOnCarriage());  // task 486: every 10 ms, the entry's settle and P1 with J's skirts
  SurgeBias bias(sensor.coarse_capture, kForceSigma,
                 0xb1a5 + static_cast<std::uint32_t>(std::abs(draw.rover_x) * 1e7));
  long entry_steps = 0;
  double t_release = -1;
  double lo_bay[2] = {1e9, 1e9}, hi_bay[2] = {-1e9, -1e9}, lo_roll = 1e9, hi_roll = -1e9;
  double lo_pitch = 1e9, hi_pitch = -1e9;
  const int j_pitch = Id(m, mjOBJ_JOINT, "tyre_pitch");
  double joint_height = SitePos(d, s_lead).z;
  bool released_unloaded = true;
  double trace_axial = 0;  // the last net axial joint force, for the trace
  JointState at_fastening;
  // The gates' state kAfterRelease after release (run 119: the latch's runs
  // go on to kLatchHold after it).
  JointState after;
  double far_after = 0, saddle_up = 0;
  bool after_taken = false;
  auto take_after = [&] {
    after_taken = true;
    after = MeasureJoint(d, s_end, s_shoulder, s_neck);
    far_after = std::abs(SitePos(d, s_far).z - SitePos(d, s_seat).z) * 1e3;
    for (int c = 0; c < d->ncon; ++c) {
      const mjContact& con = d->contact[c];
      const bool hit = (con.geom[0] == g_far || con.geom[1] == g_far) &&
                       (con.geom[0] == g_sl || con.geom[1] == g_sl || con.geom[0] == g_sr ||
                        con.geom[1] == g_sr);
      if (!hit) continue;
      double local[6];
      mj_contactForce(m, d, c, local);
      saddle_up +=
          std::abs(con.frame[2] * local[0] + con.frame[5] * local[1] + con.frame[8] * local[2]);
    }
  };

  // The side view's points (Y, Z) for a recording: the bays' bodies, the
  // joint's sites, the saddles and the rover.
  std::FILE* frames = settings.frames.empty() ? nullptr : std::fopen(settings.frames.c_str(), "w");
  std::vector<int> frame_bodies;
  for (int b = 1; b < m->nbody; ++b) {
    const std::string name = mj_id2name(m, mjOBJ_BODY, b);
    if (name.rfind("placed", 0) == 0 || name.rfind("near", 0) == 0 || name.rfind("far", 0) == 0 ||
        name == "bay" || name == "rover")
      frame_bodies.push_back(b);
  }
  const int frame_sites[] = {s_end, s_shoulder, s_neck,
                             s_far, s_seat,     Id(m, mjOBJ_SITE, "saddle_a")};
  if (frames != nullptr) {
    std::fprintf(frames, "t,phase,rover_pitch");
    for (int b : frame_bodies) {
      const char* name = mj_id2name(m, mjOBJ_BODY, b);
      std::fprintf(frames, ",%s_y,%s_z", name, name);
    }
    for (int k : frame_sites) {
      const char* name = mj_id2name(m, mjOBJ_SITE, k);
      std::fprintf(frames, ",%s_y,%s_z", name, name);
    }
    std::fprintf(frames, "\n");
  }

  // Task 189: the state for a rendering, and the scene with what only the
  // picture needs (the same bodies and joints, so the same qpos: task 432,
  // the run's own scene, with the entry's joints when it drives the entry).
  std::FILE* poses = settings.poses.empty() ? nullptr : std::fopen(settings.poses.c_str(), "w");
  if (poses != nullptr) {
    ModelSettings shown = scene;
    shown.visual = true;
    if (std::FILE* xml = std::fopen((settings.poses + ".xml").c_str(), "w")) {
      std::fputs(PlacementXml(draw, shown).c_str(), xml);
      std::fclose(xml);
    }
  }

  // Truth: forces and strokes per cradle axis (task 215: in the entry too,
  // stage 0, but for the drive's travel, which counts from the hand-over).
  const double grade_n =
      DriveGradeForce(scene);  // task 254: the drive's force counts net of the grade
  auto truth = [&](int stage, bool travel) {
    const double* f = d->actuator_force;
    const double* q = d->qpos;
    const double l = HoldHalfSpan();
    const double force[6] = {(f[1] + f[3] / l) / 2,         (f[1] - f[3] / l) / 2,
                             (f[2] - f[4] / l) / 2,         (f[2] + f[4] / l) / 2,
                             travel ? f[0] - grade_n : 0.0, f[5]};
    const double qx = q[q_axis[1]], qz = q[q_axis[2]], qa = q[q_axis[3]], qb = q[q_axis[4]];
    // Task 146: the side-shifts from their centres, the masts' cradles as
    // heights over the ground (the cradle's top, the tube's axis less its
    // radius, on the rover's frame), the drive's travel, the roll.
    const double stroke[6] = {qx + l * std::cos(qb) * std::sin(qa),
                              qx - l * std::cos(qb) * std::sin(qa),
                              grip_height + qz - l * std::sin(qb) - kTubeRadius,
                              grip_height + qz + l * std::sin(qb) - kTubeRadius,
                              q[q_axis[0]],
                              q[q_axis[5]]};
    out.cradle_low[0] = std::min(out.cradle_low[0], stroke[2]);
    out.cradle_low[1] = std::min(out.cradle_low[1], stroke[3]);
    out.swivel = std::max(out.swivel, std::abs(qa));
    for (int k = 0; k < 6; ++k) {
      if (std::abs(force[k]) > out.peak_force[k]) {
        out.peak_force[k] = std::abs(force[k]);
        out.peak_stage[k] = stage;
      }
      if (k != 4 || travel) out.stroke[k] = std::max(out.stroke[k], std::abs(stroke[k]));
    }
  };
  // Task 215: the entry, driven from the aisle to the hand-over; the
  // placement's clock starts there (t = 0) with whatever the entry left.
  if (settings.drive_entry) {
    // Task 236: the hand-over's bound on the rover's own modes as the site's shapers take them
    // (entry_sway.h).
    SwayDamperSettings damping = settings.entry_damping;
    if (damping.from_site) {
      damping.across_hz = kSiteModeShare * cs.shaper_modes.SlowestAcross();
      damping.slow_hz = kSiteModeShare * cs.shaper_modes.SlowestAlong();
    }
    out.entry = DriveEntry(
        m, d, entry_plan, bay, settings.entry_settle, damping,
        0x6e70 + static_cast<std::uint32_t>(std::abs(draw.rover_x) * 1e7),
        [&] {
          truth(0, false);
          if (++entry_steps % (20 * substeps) == 0)
            shrouds.CheckEntry(d, d->time >= entry_plan.seconds(), d->time >= entry_plan.seconds());
          captures.Step(d->time, d->sensordata + a_neck, d->sensordata + a_quat,
                        d->sensordata + a_seat);
          if (imu_fix && entry_steps % substeps == 0 &&
              d->time >= entry_plan.seconds())  // task 388: the surge damper's bias
            bias.Step(d->time, d->sensordata[a_f[0]], d->sensordata[a_v[0]],
                      -(mast_k * d->sensordata[a_mast_q] + mast_c * d->sensordata[a_mast_v]),
                      kWheelMass, kControlStep);
        },
        imu_fix ? &imu : nullptr);
    // The drive's force in the entry is its traction along the heading (a0 is along the row).
    if (out.entry.traction_n > out.peak_force[4])
      out.peak_force[4] = out.entry.traction_n, out.peak_stage[4] = 0;
    if (const SettleCapture* use = captures.Pick(d->time); captures.on() && use != nullptr) {
      snapshot(use->neck, use->quat, use->seat,
               use->mid - d->time);  // task 253: the latest over by the hand-over, else under way
      if (imu_fix) {  // task 388: moved to the bay at rest along, as at the hand-over else
                      // (p1_imu.h)
        const ShaperModes& u = cs.shaper_modes;
        const double hz = u.slide_lo_hz > 0 ? std::sqrt(u.slide_lo_hz * u.slide_hz)
                          : u.slide_hz > 0  ? u.slide_hz
                                            : u.along_hz;
        MoveSnapshot(imu.TurnSince(use->mid), imu.AlongFromRest(use->mid, entry_plan.seconds(), hz),
                     -bay.SpanCentre(), bay.length / 2.0 + bay.CgOffset() - kSaddleBeforeEnd,
                     &coarse.neck, &coarse.neck_rot, &coarse.saddle);
      }
      coarse_send = std::max(0.0, use->end - d->time);
    } else if (captures
                   .on()) {  // none under way by the hand-over: the next, on the placement's clock
      coarse_take =
          entry_plan.seconds() + SkirtsDelay(sensor) + sensor.coarse_capture / 2 - d->time;
      coarse_send = entry_plan.seconds() + SkirtsDelay(sensor) + sensor.coarse_capture - d->time;
    }
    if (imu_fix) controller.PresetSurgeBias(bias.Mean(), bias.Count());
    d->time = 0;
    joint_height = SitePos(d, s_lead).z;
  }

  for (long step = 0;; ++step) {
    const double t = d->time;
    if (step % 20 == 0)
      shrouds.Check(d, controller.phase() <= 1, controller.phase() <= 1 || t_release >= 0,
                    controller.stage());
    if (poses != nullptr && step % 40 == 0) {
      std::fprintf(poses, "%.4f %d %d", t, controller.phase(), controller.stage());
      for (int k = 0; k < m->nq; ++k) std::fprintf(poses, " %.9g", d->qpos[k]);
      std::fprintf(poses, "\n");
    }
    if (frames != nullptr && step % 80 == 0) {
      std::fprintf(frames, "%.3f,%d,%.6f", t, controller.phase(), d->qpos[m->jnt_qposadr[j_pitch]]);
      for (int b : frame_bodies)
        std::fprintf(frames, ",%.5f,%.5f", d->xpos[3 * b + 1], d->xpos[3 * b + 2]);
      for (int k : frame_sites)
        std::fprintf(frames, ",%.5f,%.5f", d->site_xpos[3 * k + 1], d->site_xpos[3 * k + 2]);
      std::fprintf(frames, "\n");
    }
    if (t_release >= 0 && t > t_release + kAfterRelease && !after_taken) take_after();
    if (t > kGiveUp ||
        (t_release >= 0 && t > t_release + (settings.latch ? kLatchHold : kAfterRelease)))
      break;
    if (step % frame_steps == 0) {
      CameraFrame f;
      f.stamp = t;
      const double* p = d->sensordata + a_neck;
      const double sn = sensor.neck_sigma, ss = sensor.saddle_sigma;
      f.neck = {p[0] + sn * normal(noise), p[1] + sn * normal(noise), p[2] + sn * normal(noise)};
      const double* q = d->sensordata + a_quat;
      f.neck_rot = Rz(angle_sigma * normal(noise)) * Rx(angle_sigma * normal(noise)) *
                   Ry(angle_sigma * normal(noise)) * FromQuat({q[0], q[1], q[2], q[3]});
      const double* s = d->sensordata + a_seat;
      f.saddle = {s[0] + ss * normal(noise), s[1] + ss * normal(noise), s[2] + ss * normal(noise)};
      if (settings.latch) f.pin = latch.depression() + sensor.pin_sigma * pin_normal(pin_noise);
      pending.push_back({t + sensor.latency, f});
    }
    if (!coarse_taken && t >= coarse_take - 1e-9)  // task 219: P1's snapshot
      snapshot(d->sensordata + a_neck, d->sensordata + a_quat, d->sensordata + a_seat, t);
    std::vector<CameraFrame> delivered;
    while (!pending.empty() && pending.front().first <= t + 1e-9) {
      delivered.push_back(pending.front().second);
      pending.pop_front();
    }
    if (!coarse_sent && t >= coarse_send - 1e-9) {
      coarse_sent = true;
      delivered.push_back(coarse);
    }
    AxisReading reading;
    for (int a = 0; a < kAxes; ++a) {
      reading.q[a] = d->sensordata[a_q[a]];
      reading.v[a] = d->sensordata[a_v[a]];
      reading.f[a] = d->sensordata[a_f[a]] + kForceSigma * normal(noise);
    }
    // The inclinometer: the rover's attitude since the arrival, sigma 0.01 mrad.
    reading.rover_pitch = d->sensordata[a_pitch] - pitch_arrival + 1e-5 * normal(noise);
    reading.rover_roll = d->sensordata[a_roll] - roll_arrival + 1e-5 * normal(noise);
    // The masts' along load cell (sigma 5 N, as the axes' force sensors) and
    // the carriage's accelerometer along the rover (sigma 0.01 m/s^2, ours).
    reading.along_force = -(mast_k * d->sensordata[a_mast_q] + mast_c * d->sensordata[a_mast_v]) +
                          kForceSigma * normal(noise);
    {
      const double* acc = d->sensordata + a_acc;
      const double* r = d->xmat + 9 * b_drive;  // the drive's frame: its Y column is the heading
      reading.along_accel = acc[0] * r[1] + acc[1] * r[4] + acc[2] * r[7] + 0.01 * normal(noise);
    }
    const auto ctrl = controller.Step(t, delivered, reading);
    if (controller.phase() >= 4 && out.aim[0] > 1e8)  // task 388 (R2)
      out.aim = AimError(d->sensordata + a_neck, d->sensordata + a_quat, controller.pitch_offset());
    if (controller.failed()) break;
    for (int a = 0; a < kAxes; ++a) d->ctrl[a] = ctrl[a];
    model.get()->opt.timestep = controller.phase() >= 6 && settings.model.contact_timestep > 0
                                    ? settings.model.contact_timestep
                                    : base_dt;
    substeps = std::max(1, static_cast<int>(std::lround(kControlStep / m->opt.timestep)));
    if (controller.release_requested() && t_release < 0) {
      t_release = t;
      m->eq_data[e_lock * mjNEQDATA] = d->qpos[m->jnt_qposadr[j_roll]];
      if (!settings.latch) d->eq_active[e_lock] = 1;  // run 119: the latch holds instead
      out.latch_engaged = latch.engaged(1e-4);
      out.latch_offset_mm = 1e3 * latch.offset();
      out.latch_window_mm = 1e3 * latch.window();
      out.latch_depth_mm = 1e3 * latch.depth();
      d->eq_active[e_clamp] = 0;
      at_fastening = MeasureJoint(d, s_end, s_shoulder, s_neck);
      const double* f = d->actuator_force;
      const double l = HoldHalfSpan();
      const double cradle[4] = {(f[1] + f[3] / l) / 2, (f[1] - f[3] / l) / 2, (f[2] - f[4] / l) / 2,
                                (f[2] + f[4] / l) / 2};
      for (double c : cradle)
        if (std::abs(c) > kUnloaded) released_unloaded = false;
      if (settings.trace)
        std::fprintf(stderr, "release at %.4f: cradles X3 %.0f X7 %.0f Z3 %.0f Z7 %.0f N\n", t,
                     cradle[0], cradle[1], cradle[2], cradle[3]);
    }
    if (settings.trace && step % 100 == 0) {
      const Mat3 re = SiteRot(d, s_end);
      const Vec3 sh = Transpose(re) * (SitePos(d, s_shoulder) - SitePos(d, s_end));
      std::fprintf(stderr, "t %.2f P%d q", t, controller.phase());
      for (int a = 0; a < kAxes; ++a) std::fprintf(stderr, " %.4f", d->sensordata[a_q[a]]);
      std::fprintf(stderr, " f");
      for (int a = 0; a < kAxes; ++a) std::fprintf(stderr, " %.0f", d->sensordata[a_f[a]]);
      std::fprintf(stderr, " est %.0f", controller.insert_force());
      std::fprintf(stderr, " ctrl %.4f %.4f %.4f | sh %.4f %.4f %.4f pp %.5f far %.4f\n", ctrl[0],
                   ctrl[2], ctrl[4], sh.x, sh.y, sh.z,
                   d->qpos[m->jnt_qposadr[Id(m, mjOBJ_JOINT, "tyre_pitch")]],
                   SitePos(d, s_far).z - SitePos(d, s_seat).z);
      std::fprintf(stderr, "  axial %.0f N\n", trace_axial);
      if (settings.latch)
        std::fprintf(
            stderr,
            "  latch z %.3f mm in_hole %d axial %.0f N lateral %.0f N offset %.3f mm depth %.3f mm\n",
            1e3 * latch.depression(), latch.in_hole() ? 1 : 0, latch.axial(), latch.lateral(),
            1e3 * latch.offset(), 1e3 * latch.depth());
    }
    for (int sub = 0; sub < substeps; ++sub) {
      // Run 119: the latch's force between the plain end and the neck.
      double latch_axial = 0;
      if (settings.latch) {
        std::fill(d->qfrc_applied, d->qfrc_applied + m->nv, 0.0);
        Vec3 at;
        const Vec3 f = latch.Step(SiteRot(d, s_end), SitePos(d, s_end), SiteRot(d, s_shoulder),
                                  SitePos(d, s_shoulder), m->opt.timestep, &at);
        double fv[3] = {f.x, f.y, f.z}, nf[3] = {-f.x, -f.y, -f.z}, zero[3] = {0, 0, 0};
        double pt[3] = {at.x, at.y, at.z};
        mj_applyFT(m, d, fv, zero, pt, b_tip, d->qfrc_applied);
        mj_applyFT(m, d, nf, zero, pt, b_placed, d->qfrc_applied);
        if (t_release >= 0 && (settings.hold_pull != 0 || settings.hold_moment != 0)) {
          const double ramp = std::clamp((d->time - t_release - 0.1) / 0.2, 0.0, 1.0);
          const Mat3 rn = SiteRot(d, s_shoulder);
          const Vec3 axis{rn[0][1], rn[1][1], rn[2][1]};
          double pull[3] = {ramp * settings.hold_pull * axis.x, ramp * settings.hold_pull * axis.y,
                            ramp * settings.hold_pull * axis.z};
          double moment[3] = {ramp * settings.hold_moment * axis.x,
                              ramp * settings.hold_moment * axis.y,
                              ramp * settings.hold_moment * axis.z};
          double com[3] = {d->xipos[3 * b_bay], d->xipos[3 * b_bay + 1], d->xipos[3 * b_bay + 2]};
          mj_applyFT(m, d, pull, moment, com, b_bay, d->qfrc_applied);
        }
        latch_axial = latch.axial();
        const int phase = controller.phase();
        if (phase == 6 && std::abs(latch_axial) > out.latch_cam_n) {
          out.latch_cam_n = std::abs(latch_axial);
          out.latch_cam_gap_mm =
              -1e3 *
              (Transpose(SiteRot(d, s_end)) * (SitePos(d, s_shoulder) - SitePos(d, s_end))).y;
        }
        if (out.latch_snap_s < 0 && latch.engaged(1e-4)) out.latch_snap_s = d->time;
        if (latch.stubbed()) out.latch_stubbed = true;
        if (t_release < 0 && phase >= 7)
          out.latch_pin_p7_n = std::max(out.latch_pin_p7_n, latch.lateral());
        if (t_release >= 0) {
          out.latch_pin_release_n = std::max(out.latch_pin_release_n, latch.lateral());
          if (latch.lateral() > 0 && !latch.bearing()) out.latch_chamfer_loaded = true;
          out.latch_depth_mm = std::min(out.latch_depth_mm, 1e3 * latch.depth());
        }
      }
      mj_step(m, d);

      // Truth: forces and strokes per cradle axis.
      if (t_release < 0) truth(controller.stage(), true);
      // Truth: the joint's contacts (and the latch's force, run 119).
      double net_axial = t_release < 0 ? latch_axial : 0.0;
      for (int c = 0; c < d->ncon; ++c) {
        const mjContact& con = d->contact[c];
        const int b1 = m->geom_bodyid[con.geom[0]], b2 = m->geom_bodyid[con.geom[1]];
        const bool joint = (b1 == b_placed && b2 == b_tip) || (b1 == b_tip && b2 == b_placed);
        if (!joint) continue;
        if (-con.dist * 1e3 > out.penetration_mm) {
          out.penetration_mm = -con.dist * 1e3;
          out.penetration_stage = controller.stage();
        }
        if (t_release < 0) {
          double local[6];
          mj_contactForce(m, d, c, local);
          const Vec3 world{
              con.frame[0] * local[0] + con.frame[3] * local[1] + con.frame[6] * local[2],
              con.frame[1] * local[0] + con.frame[4] * local[1] + con.frame[7] * local[2],
              con.frame[2] * local[0] + con.frame[5] * local[1] + con.frame[8] * local[2]};
          const Mat3 r = SiteRot(d, s_neck);
          // Signed: the force on the body that is geom[0]'s, along the neck's axis.
          const double axial = (world.x * r[0][1] + world.y * r[1][1] + world.z * r[2][1]) *
                               (b1 == b_placed ? 1.0 : -1.0);
          net_axial += axial;
          if (controller.phase() == 6)
            out.peak_contact_n = std::max(out.peak_contact_n, std::abs(axial));
          // Run 127: a contact whose normal lies within 45 deg of the axis.
          const double n_axial =
              con.frame[0] * r[0][1] + con.frame[1] * r[1][1] + con.frame[2] * r[2][1];
          if (controller.phase() == 6 && std::abs(n_axial) > std::sqrt(0.5) &&
              std::abs(local[0] * n_axial) > out.peak_catch_n) {
            const double gap =
                -1e3 *
                (Transpose(SiteRot(d, s_end)) * (SitePos(d, s_shoulder) - SitePos(d, s_end))).y;
            if (gap > 3.0) {
              out.peak_catch_n = std::abs(local[0] * n_axial);
              out.peak_catch_gap_mm = gap;
            }
          }
        }
      }
      trace_axial = net_axial;
      if (t_release < 0)
        out.joint.axial.Step(m->opt.timestep, net_axial),
            out.joint.drive.Step(m->opt.timestep, d->actuator_force[0] - grade_n);
      if (settings.trace && std::abs(net_axial) > 1000) {
        const Mat3 re = SiteRot(d, s_end);
        const Vec3 sh = Transpose(re) * (SitePos(d, s_shoulder) - SitePos(d, s_end));
        std::fprintf(stderr,
                     "t %.4f P%d axial %.0f n %d face to shoulder %.4f %.4f %.4f est %.0f\n",
                     d->time, controller.stage(), net_axial, d->ncon, sh.x, sh.y, sh.z,
                     controller.insert_force());
        // Run 127: each joint contact then, in the neck's frame (x across, y
        // along its axis toward the tip, z up), its normal and force.
        const Mat3 rn = SiteRot(d, s_neck);
        for (int c = 0; c < d->ncon; ++c) {
          const mjContact& con = d->contact[c];
          const int b1 = m->geom_bodyid[con.geom[0]], b2 = m->geom_bodyid[con.geom[1]];
          if (!((b1 == b_placed && b2 == b_tip) || (b1 == b_tip && b2 == b_placed))) continue;
          double local[6];
          mj_contactForce(m, d, c, local);
          const Vec3 p =
              Transpose(rn) * (Vec3{con.pos[0], con.pos[1], con.pos[2]} - SitePos(d, s_neck));
          const Vec3 nrm = Transpose(rn) * Vec3{con.frame[0], con.frame[1], con.frame[2]};
          std::fprintf(stderr, "    %s/%s at %.4f %.4f %.4f n %.3f %.3f %.3f dist %.5f fn %.0f\n",
                       mj_id2name(m, mjOBJ_GEOM, con.geom[0]),
                       mj_id2name(m, mjOBJ_GEOM, con.geom[1]), p.x, p.y, p.z, nrm.x, nrm.y, nrm.z,
                       con.dist, local[0]);
        }
      }
      if (controller.phase() == 6) {  // run 127: the tip, the lead-in and the neck
        const double gap =
            -1e3 * (Transpose(SiteRot(d, s_end)) * (SitePos(d, s_shoulder) - SitePos(d, s_end))).y;
        if (gap > 3.0 && std::abs(net_axial) > out.peak_lead_n) {
          out.peak_lead_n = std::abs(net_axial);
          out.peak_lead_gap_mm = gap;
        }
      } else if (controller.phase() < 6 && step % 10 == 0) {  // run 127: the tip's clearance
        const Mat3 rn = SiteRot(d, s_neck), re = SiteRot(d, s_end);
        const Vec3 tip = SitePos(d, s_neck), face = SitePos(d, s_end);
        const Vec3 axis{rn[0][1], rn[1][1], rn[2][1]};  // the neck's axis, toward its tip
        const Vec3 rel = Transpose(rn) * (face - tip);
        for (int k = 0; k < 24; ++k) {
          const double a = 2.0 * 3.14159265358979 * k / 24;
          const Vec3 rim =
              face + re * Vec3{kTubeRadius * std::cos(a), 0, kTubeRadius * std::sin(a)};
          const double along = 1e3 * ((rim.x - tip.x) * axis.x + (rim.y - tip.y) * axis.y +
                                      (rim.z - tip.z) * axis.z);
          if (along < out.tip_clear_mm) {
            out.tip_clear_mm = along;
            out.tip_clear_offset_mm = 1e3 * std::hypot(rel.x, rel.z);
          }
        }
      }
      if (controller.phase() == 6 && std::abs(net_axial) > out.peak_seat_n) {
        out.peak_seat_n = std::abs(net_axial);
        out.peak_seat_stage = controller.stage();
      }
      if (std::abs(net_axial) > out.peak_axial_n) {
        out.peak_axial_n = std::abs(net_axial);
        out.peak_axial_stage = controller.stage();
        out.peak_axial_gap_mm =
            -1e3 * (Transpose(SiteRot(d, s_end)) * (SitePos(d, s_shoulder) - SitePos(d, s_end))).y;
      }
      // Truth: residual vibration after P2's command ends.
      const double from = controller.coarse_command_end();
      if (from >= 0 && t >= from && t < from + kResidualWindow) {
        const Mat3 rb = BodyRot(d, b_bay);
        const Vec3 rel =
            Transpose(rb) * (SitePos(d, s_lead) - Vec3{d->xpos[3 * b_bay], d->xpos[3 * b_bay + 1],
                                                       d->xpos[3 * b_bay + 2]});
        lo_bay[0] = std::min(lo_bay[0], rel.x);
        hi_bay[0] = std::max(hi_bay[0], rel.x);
        lo_bay[1] = std::min(lo_bay[1], rel.z);
        hi_bay[1] = std::max(hi_bay[1], rel.z);
        const double roll = d->qpos[m->jnt_qposadr[j_tyre]];
        lo_roll = std::min(lo_roll, roll);
        hi_roll = std::max(hi_roll, roll);
        const double pitch = d->qpos[m->jnt_qposadr[j_pitch]];
        lo_pitch = std::min(lo_pitch, pitch);
        hi_pitch = std::max(hi_pitch, pitch);
      }
    }
  }
  if (frames != nullptr) std::fclose(frames);
  out.phase_s = controller.phase_seconds();
  out.p6_parts = controller.p6_parts();
  // Task 146: the clock stops with the cradles clear of the tube: P9, the
  // clamp's opening and the masts' drop, after the release instant.
  if (t_release >= 0)
    out.phase_s[8] = PlacementController::ReleaseSeconds(settings.mast_speed, settings.mast_accel);
  out.seconds = t_release >= 0 ? t_release + out.phase_s[8] : d->time;
  if (poses != nullptr) {
    std::fprintf(poses, "# release %.4f seconds %.4f\n", t_release, out.seconds);
    std::fclose(poses);
  }
  // R7 (task 146), run 123's form: P1 and P4 the camera's five frames
  // and its latency (task 219: of the sensor's settings; P1 the coarse
  // snapshot's capture when it has one); P2, P5, P7's turn and P6's slide at the
  // actuators' full limits (the controller's floor_seconds); P3 0 (123);
  // P6's seat band at the axial limit, 0.012 s (123, der); P7's unload,
  // 0.066 s at the seated pair's 2.53 Hz (123, der); P8 0 (the latch); P9
  // as run (a clamp's time and a kinematic drop).
  out.floor_s = controller.floor_seconds();
  out.floor_s[0] = out.floor_s[3] = 5 * settings.sensor.frame_period + settings.sensor.latency;
  if (settings.sensor.coarse_capture > 0)
    out.floor_s[0] = coarse_send;  // task 253: what is left at the hand-over
  out.floor_s[2] = 0;
  out.floor_s[5] += 0.012;
  out.floor_s[6] += 0.066;
  out.floor_s[8] = out.phase_s[8];
  if (hi_bay[0] > lo_bay[0])
    out.bay_residual_mm = 500 * std::max(hi_bay[0] - lo_bay[0], hi_bay[1] - lo_bay[1]);
  if (hi_roll > lo_roll) out.rover_residual_mm = 500 * (hi_roll - lo_roll) * joint_height;
  if (hi_pitch > lo_pitch) out.pitch_residual_mm = 500 * (hi_pitch - lo_pitch) * bay.SpanCentre();

  // Gates.
  if (!after_taken) take_after();
  out.face_gap_mm = 1e3 * std::max(at_fastening.gap_min, after.gap_min);
  out.hole_spread_mm = 1e3 * (at_fastening.gap_side - at_fastening.gap_min);
  out.joint_tilt_deg = at_fastening.tilt / kDeg;
  out.roll_error_deg = std::max(std::abs(at_fastening.roll), std::abs(after.roll)) / kDeg;
  out.far_error_mm = far_after;
  out.latch_held = settings.latch && latch.engaged(1e-4);
  out.saddle_share = saddle_up / (bay.mass * 9.81);
  if (controller.failed())
    out.gate = controller.failure();
  else if (t_release < 0)
    out.gate = "no release";
  else if (out.face_gap_mm > 0.43)
    out.gate = "inserted";
  else if (std::abs(out.roll_error_deg) > 0.40)
    out.gate = "roll";
  else if (!released_unloaded)
    out.gate = "seated: cradles loaded";
  else if (out.far_error_mm > 5.0 || out.saddle_share < 0.25)
    out.gate = "seated: saddle";
  else if (settings.latch && out.latch_stubbed)
    out.gate = "latch: stubbed on the neck's end";
  else if (settings.latch && !out.latch_held)
    out.gate = "latch: lost after release";
  out.counts = out.gate.empty();
  out.site = controller.SensedSite(), out.shroud = shrouds.report();  // task 486: the shrouds' C16
  return out;
}

HeldBay HeldBayStatics(const ModelSettings& settings) {
  HeldBay out;
  ModelPtr model = Compile(PlacementXml(Draw{}, settings));
  if (!model) return out;
  const mjModel* m = model.get();
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  PreRoll(m, d, 4.0);  // long enough for the rover's pitch on its tyres to settle
  const int b = Id(m, mjOBJ_BODY, "bay");
  out.mass_kg = m->body_subtreemass[b];
  const Vec3 com{d->subtree_com[3 * b] - d->xpos[3 * b],
                 d->subtree_com[3 * b + 1] - d->xpos[3 * b + 1],
                 d->subtree_com[3 * b + 2] - d->xpos[3 * b + 2]};
  const Vec3 local = Transpose(BodyRot(d, b)) * com;
  out.cg_m = local.y;
  out.cg_from_plain_m = local.y + settings.bay.SpanCentre();
  out.cg_height_m = local.z;
  const double l = HoldHalfSpan();
  const double fz = d->sensordata[m->sensor_adr[Id(m, mjOBJ_SENSOR, "f2")]];
  const double fp = d->sensordata[m->sensor_adr[Id(m, mjOBJ_SENSOR, "f4")]];
  out.cradle_z = {(fz - fp / l) / 2, (fz + fp / l) / 2};
  return out;
}

double BayBendingHz() { return BayModeHz(false, false, ModelSettings{}); }
double BayModeHz(bool antisymmetric, bool world, const ModelSettings& settings) {
  ModelPtr model = Compile(PlacementXml(Draw{}, settings));
  if (!model) return 0;
  const mjModel* m = model.get();
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  PreRoll(m, d);
  // Task 181: the longer overhang's tip is read (the near one when equal).
  const bool far_longer =
      settings.bay.FarOverhang() > settings.bay.NearOverhang() + 1e-6;  // `far` the shorter
  const int tip = Id(m, mjOBJ_BODY,
                     ((far_longer ? "far" : "near") + std::to_string(kOverhangLinks - 1)).c_str());
  const int far = Id(m, mjOBJ_BODY,
                     ((far_longer ? "near" : "far") + std::to_string(kOverhangLinks - 1)).c_str());
  const int bay = Id(m, mjOBJ_BODY, "bay");
  // Two equal pushes down on the tips for 0.05 s, then a free ring-down.
  std::vector<double> z;
  const int steps = static_cast<int>(2.0 / m->opt.timestep);
  const int push = static_cast<int>(std::lround(0.05 / m->opt.timestep));
  for (int i = 0; i < steps + push; ++i) {
    for (int k = 0; k < 6; ++k) d->xfrc_applied[6 * tip + k] = d->xfrc_applied[6 * far + k] = 0;
    if (i < push) {
      d->xfrc_applied[6 * tip + 2] = -2000;
      // Task 181: unequal overhangs ring the bay's pitch on the masts when
      // both tips are pushed down alike; the longer one's alone is pushed.
      d->xfrc_applied[6 * far + 2] = antisymmetric ? 2000 : far_longer ? 0 : -2000;
    }
    mj_step(m, d);
    if (i >= push) {
      const Mat3 rb = BodyRot(d, bay);
      const Vec3 p{d->xpos[3 * tip] - d->xpos[3 * bay], d->xpos[3 * tip + 1] - d->xpos[3 * bay + 1],
                   d->xpos[3 * tip + 2] - d->xpos[3 * bay + 2]};
      z.push_back(world ? d->xpos[3 * tip + 2] : (Transpose(rb) * p).z);
    }
  }
  return CrossingHz(z, m->opt.timestep);
}

double RoverModeHz(const char* joint, const ModelSettings& settings) {
  ModelPtr model = Compile(PlacementXml(Draw{}, settings));
  if (!model) return 0;
  const mjModel* m = model.get();
  DataPtr data = MakeData(*m);
  mjData* d = data.get();
  PreRoll(m, d);
  const int j = m->jnt_dofadr[Id(m, mjOBJ_JOINT, joint)];
  const int q = m->jnt_qposadr[Id(m, mjOBJ_JOINT, joint)];
  d->qvel[j] = 0.02;
  std::vector<double> x;
  const int steps = static_cast<int>(3.0 / m->opt.timestep);
  for (int i = 0; i < steps; ++i) {
    mj_step(m, d);
    x.push_back(d->qpos[q]);
  }
  return CrossingHz(x, m->opt.timestep);
}

}  // namespace cell::field_placement
