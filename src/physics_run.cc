// One module's cycle of a layout's committed plan, run in physics. See
// src/physics_run.h.

#include "src/physics_run.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <map>
#include <numbers>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "src/arm.h"
#include "src/arm_follower.h"
#include "src/bay_hardware.h"
#include "src/layout_check.h"
#include "src/layout_scene.h"
#include "src/mj_handles.h"
#include "src/physics_frames.h"
#include "src/suction.h"

namespace cell::layout {
namespace {

constexpr double kRadToDeg = 180.0 / std::numbers::pi;

std::string Fmt(const char* format, ...) {
  char buffer[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

Frame BodyFrame(const mjData& d, int body) {
  Frame f;
  f.p = Eigen::Map<const Eigen::Vector3d>(d.xpos + 3 * body);
  f.r = Eigen::Map<const Eigen::Matrix<double, 3, 3, Eigen::RowMajor>>(d.xmat + 9 * body);
  return f;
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

double Clamp(double v, double lo, double hi) { return std::max(lo, std::min(hi, v)); }

void Widen(PhysicsFigures* into, const PhysicsFigures& f) {
  into->joint_error_mrad = std::max(into->joint_error_mrad, f.joint_error_mrad);
  into->track_error_mm = std::max(into->track_error_mm, f.track_error_mm);
  if (f.frame_error_mm > into->frame_error_mm) into->frame_error_mm = f.frame_error_mm;
  into->frame_error_deg = std::max(into->frame_error_deg, f.frame_error_deg);
  into->frame_is_module = into->frame_is_module || f.frame_is_module;
  if (f.clearance_m < into->clearance_m) {
    into->clearance_m = f.clearance_m;
    into->clearance_pair = f.clearance_pair;
    into->clearance_t = f.clearance_t;
  }
  into->plan_clearance_m = std::min(into->plan_clearance_m, f.plan_clearance_m);
  for (int j = 0; j < 7; ++j) {
    into->torque_ratio[j] = std::max(into->torque_ratio[j], f.torque_ratio[j]);
  }
  into->joint_ratio = std::max(into->joint_ratio, f.joint_ratio);
  into->hole_across_mm = std::max(into->hole_across_mm, f.hole_across_mm);
  into->hole_along_mm = std::max(into->hole_along_mm, f.hole_along_mm);
  into->hole_tilt_deg = std::max(into->hole_tilt_deg, f.hole_tilt_deg);
}

}  // namespace

struct PhysicsRun::Impl {
  const Layout* layout = nullptr;
  const Plan* plan = nullptr;
  PhysicsOptions options;
  PhysicsResult result;

  // The checker's world: its report, scene, player and a data to measure in.
  CheckReport report;
  std::unique_ptr<LayoutScene> scene;
  std::unique_ptr<PlanPlayer> player;
  DataPtr measure;
  int arm = -1;            // Index of the module arm.
  std::string tool;        // On its flange through the two steps.

  // The physics world.
  ModelPtr model;
  DataPtr data;
  LayoutHandles handles;   // Of the physics model.
  std::optional<Arm> follower_arm;
  std::unique_ptr<ArmFollower> follower;
  std::optional<Suction> suction;
  int track_motor = -1;
  double track_lag = 0.0;
  int module_body = -1;    // The free module, in the physics model.
  // A rail set (options.rail >= 0): the free rail, its weld, and the part
  // the arm carries ("module" or "rail") and the body that is it.
  bool rail_mode = false;
  int rail_body = -1;
  int rail_weld = -1;
  std::string part = "module";
  int carried_body = -1;
  int pallet_weld = -1;
  int work_site = -1;      // The tool's working point, in the physics model.
  // Hole steps (options.holes >= 0): for each step, the planned working
  // point and axis of its hole (point a's line), point b in the module's
  // designed frame, and that frame; and the arm's joint ranges.
  bool hole_mode = false;
  struct HoleAim {
    int module = -1, hole = -1;
    Eigen::Vector3d pos = Eigen::Vector3d::Zero();
    Eigen::Vector3d z = Eigen::Vector3d::UnitZ();
    Eigen::Vector3d b_in_module = Eigen::Vector3d::Zero();
  };
  std::map<int, HoleAim> aims;
  Frame designed_module;
  std::array<double, 6> lo{}, hi{};

  // In the checker's model.
  int scene_held_body = -1;     // The held module's body.
  int scene_set_body = -1;      // The module's (or rail's) body in the bay.
  std::vector<int> scene_set_geoms;  // Its geoms.
  int scene_work_site = -1;

  // Plan time.
  double start = 0.0, end = 0.0, grip_t = 0.0, release_t = 0.0;
  bool following = false, gripped = false, released = false;
  bool ended = false, failed = false;
  long tick = 0;
  long sample_every = 1;
  long settle_ticks = 0, hold_ticks = 0, run_ticks = 0;

  // Figures by segment index of the module arm.
  std::map<int, PhysicsFigures> by_segment;
  std::vector<double> torque_limit;  // Six joints, then the track.
  Eigen::VectorXd acceleration, torque;

  double PlanAt(long k) const {
    const double tau = static_cast<double>(k) * options.timestep;
    const double hold = static_cast<double>(hold_ticks) * options.timestep;
    return Clamp(start + (tau - hold), start, end);
  }

  // The plan's configuration of the module arm at plan time t, clamped to
  // the two steps.
  Config ConfigOf(double t) const {
    return player->At(Clamp(t, start, end)).arms[arm].config;
  }

  // Angles, speeds and accelerations of the seven axes at plan time t.
  void Sample(double t, Eigen::VectorXd* q, Eigen::VectorXd* v, Eigen::VectorXd* a) const {
    const Config c0 = ConfigOf(t - kDifference);
    const Config c1 = ConfigOf(t);
    const Config c2 = ConfigOf(t + kDifference);
    q->resize(7);
    v->resize(7);
    a->resize(7);
    for (int j = 0; j < 7; ++j) {
      (*q)[j] = c1[j];
      (*v)[j] = (c2[j] - c0[j]) / (2.0 * kDifference);
      (*a)[j] = (c2[j] - 2.0 * c1[j] + c0[j]) / (kDifference * kDifference);
    }
  }

  void Fail(const std::string& why) {
    if (!failed) result.error = why;
    failed = true;
    ended = true;
  }

  // Every other arm where the plan has it at plan time t, at rest.
  void PoseOthers(double t) {
    const WorldAt w = player->At(t);
    for (int i = 0; i < static_cast<int>(handles.arms.size()); ++i) {
      if (i == arm) continue;
      const ArmHandle& h = handles.arms[i];
      for (int j = 0; j < 6; ++j) {
        data->qpos[h.qpos[j]] = w.arms[i].config[j];
        data->qvel[h.dof[j]] = 0.0;
      }
      if (h.track_qpos >= 0) {
        data->qpos[h.track_qpos] = w.arms[i].config[6];
        data->qvel[h.track_dof] = 0.0;
      }
    }
  }

  // The track's command at plan time t, with the arm's planned
  // accelerations in the feedforward.
  void DriveTrack(double t, bool moving) {
    const ArmHandle& h = handles.arms[arm];
    Eigen::VectorXd q, v, a;
    Sample(t, &q, &v, &a);
    if (!moving) {
      v.setZero();
      a.setZero();
    }
    acceleration.setZero(model->nv);
    torque.setZero(model->nv);
    for (int j = 0; j < 6; ++j) acceleration[h.dof[j]] = a[j];
    acceleration[h.track_dof] = a[6];
    mj_mulM(model.get(), data.get(), torque.data(), acceleration.data());
    const double kp = model->actuator_gainprm[mjNGAIN * track_motor];
    data->ctrl[track_motor] = q[6] + track_lag * v[6] +
                              (torque[h.track_dof] + data->qfrc_bias[h.track_dof]) / kp;
    follower->SetCarrier({{h.track_dof, a[6]}});
  }

  // The checker's figures at plan time t: in physics, then in the plan.
  void Measure(double t, PhysicsFigures* f) {
    WorldAt w = player->At(t);
    const std::string name = layout->arms[arm].name;
    auto least = [&](const std::vector<Closest>& all, std::string* pair) {
      double best = kSceneFar;
      for (const Closest& c : all) {
        if (c.arm != name && c.other_arm != name) continue;
        if (c.distance < best) {
          best = c.distance;
          if (pair != nullptr) {
            *pair = c.a + " to " + c.b + (c.by_design ? " (near by design, but into each other)" : "");
          }
        }
      }
      return best;
    };
    // The plan's world; its kinematics stay in `measure` for the frames.
    const std::vector<Closest> planned =
        InstantDistances(*scene, report, *player, w, measure.get());
    f->plan_clearance_m = least(planned, nullptr);
    // After a rail set's release the plan's held rail is the magazine's
    // next one, and the carried rail is on the tube.
    const bool held = !part.empty() && w.arms[arm].held == part && (!rail_mode || t < release_t);
    Frame planned_frame, physics_frame;
    if (held) {
      planned_frame = BodyFrame(*measure, scene_held_body);
      physics_frame = BodyFrame(*data, carried_body);
    } else {
      planned_frame = SiteFrame(*measure, scene_work_site);
      physics_frame = SiteFrame(*data, work_site);
    }
    const auto [mm, deg] = held && !rail_mode ? ModuleError(planned_frame, physics_frame)
                                              : FrameError(planned_frame, physics_frame);
    f->frame_error_mm = mm;
    f->frame_error_deg = deg;
    f->frame_is_module = held;
    // The physics world: the arm at its measured joints and track, the
    // module where the physics has it.
    const ArmHandle& h = handles.arms[arm];
    for (int j = 0; j < 6; ++j) w.arms[arm].config[j] = data->qpos[h.qpos[j]];
    w.arms[arm].config[6] = data->qpos[h.track_qpos];
    const Frame module = BodyFrame(*data, carried_body);
    const Built built = player->BuiltAt(w);
    const std::vector<int>& on = rail_mode ? built.rails : built.modules;
    const bool set =
        std::find(on.begin(), on.end(), rail_mode ? result.rail : result.module) != on.end();
    const LayoutHandles& H = scene->handles();
    auto adjust = [&](mjData* d) {
      if (held) {
        MoveGeoms(d, H.arms[arm].held_geoms.at(part), BodyFrame(*d, scene_held_body), module);
      } else if (set) {
        MoveGeoms(d, scene_set_geoms, BodyFrame(*d, scene_set_body), module);
      }
    };
    std::string pair;
    const std::vector<Closest> physics =
        InstantDistances(*scene, report, *player, w, measure.get(), adjust);
    f->clearance_m = least(physics, &pair);
    f->clearance_pair = pair;
    f->clearance_t = t;
  }

  PhysicsFigures& SegmentAt(double t) {
    const WorldAt w = player->At(t);
    const int index = w.arms[arm].segment;
    auto it = by_segment.find(index);
    if (it == by_segment.end()) {
      PhysicsFigures f;
      const Segment& s = plan->arms[arm].segments[index];
      f.step = s.step;
      f.kind = s.kind;
      f.t0 = s.t0;
      f.t1 = s.t1;
      it = by_segment.emplace(index, f).first;
    }
    return it->second;
  }

  // The tool against its hole at plan time t, in a hole step's work.
  void AtHole(double t, PhysicsFigures* f) {
    const int index = player->At(t).arms[arm].segment;
    const Segment& seg = plan->arms[arm].segments[index];
    auto it = aims.find(seg.step);
    if (seg.kind != "work" || it == aims.end()) return;
    const HoleAim& aim = it->second;
    const Frame tool = SiteFrame(*data, work_site);
    const Frame module = BodyFrame(*data, carried_body);
    const Eigen::Vector3d d = tool.p - aim.pos;
    const Eigen::Vector3d b = module.p + module.r * aim.b_in_module;
    const Eigen::Vector3d zb = module.r * designed_module.r.transpose() * aim.z;
    const Eigen::Vector3d db = tool.p - b;
    const double across = std::max((d - d.dot(aim.z) * aim.z).norm(), (db - db.dot(zb) * zb).norm());
    f->hole_across_mm = across * 1e3;
    f->hole_along_mm = std::abs(d.dot(aim.z)) * 1e3;
    f->hole_tilt_deg = std::acos(Clamp(tool.r.col(2).dot(aim.z), -1.0, 1.0)) * kRadToDeg;
  }

  bool StepOnce();
  PhysicsResult FinishRail();
};

bool PhysicsRun::Impl::StepOnce() {
  if (ended) return false;
  const long total = hold_ticks + run_ticks + settle_ticks;
  if (tick >= total) {
    ended = true;
    return false;
  }
  const double t = PlanAt(tick);
  const bool in_steps = tick >= hold_ticks && tick < hold_ticks + run_ticks;
  // The plan starts once the hold is over.
  if (tick == hold_ticks && !following) {
    TimedPath path;
    path.seconds = end - start;
    const Impl* self = this;
    path.at = [self](double s) {
      Eigen::VectorXd q, v, a;
      self->Sample(self->start + s, &q, &v, &a);
      JointSample out;
      out.position = q.head(6);
      out.velocity = v.head(6);
      out.acceleration = a.head(6);
      out.jerk = Eigen::VectorXd::Zero(6);
      return out;
    };
    std::string why;
    if (!follower->Follow(path, *data, &why)) {
      Fail("the follower refused the plan: " + why);
      return false;
    }
    following = true;
  }
  // The grip and the release, at the end of the work segments.
  if (in_steps && !gripped && t >= grip_t) {
    data->eq_active[pallet_weld] = 0;
    GripFailure failure;
    if (!suction->Grip(model.get(), data.get(), &failure)) {
      Fail("the grip failed: " + failure.message);
      return false;
    }
    gripped = true;
    const std::optional<Pose> at = suction->HeldPoseInTipAtGrip();
    if (at) {
      result.grip_offset_mm =
          std::abs(at->position.z() - bay::kModuleThickness / 2.0) * 1e3;
    }
  }
  if (in_steps && gripped && !released && t >= release_t) {
    if (rail_mode) {
      data->eq_active[rail_weld] = 0;
    } else {
      suction->Release(data.get());
    }
    released = true;
  }
  PoseOthers(t);
  DriveTrack(t, in_steps);
  follower->Update(*model, data.get());
  mj_step(model.get(), data.get());
  ++tick;
  for (int i = 0; i < model->nv; ++i) {
    if (!std::isfinite(data->qacc[i])) {
      Fail(Fmt("the physics diverged at plan time %.3f s", t));
      return false;
    }
  }
  if (!in_steps && tick <= hold_ticks) return true;
  // What the step did: errors every tick, the checker's figures every
  // sample.
  const double now = PlanAt(tick);
  PhysicsFigures f;
  const Eigen::VectorXd error = follower->TrackingError(*data);
  f.joint_error_mrad = error.cwiseAbs().maxCoeff() * 1e3;
  Eigen::VectorXd q, v, a;
  Sample(now, &q, &v, &a);
  const ArmHandle& h = handles.arms[arm];
  f.track_error_mm = std::abs(data->qpos[h.track_qpos] - q[6]) * 1e3;
  for (int j = 0; j < 6; ++j) {
    f.torque_ratio[j] = std::abs(data->actuator_force[follower_arm->motor[j]]) / torque_limit[j];
  }
  f.torque_ratio[6] = std::abs(data->actuator_force[track_motor]) / torque_limit[6];
  for (int j = 0; j < 6; ++j) {
    const double mid = (lo[j] + hi[j]) / 2.0;
    f.joint_ratio = std::max(f.joint_ratio, std::abs(data->qpos[h.qpos[j]] - mid) / ((hi[j] - lo[j]) / 2.0));
  }
  if ((tick - hold_ticks) % sample_every == 0) {
    // mj_step leaves the frames of the state before its integration; the
    // figures are of the state after it.
    mj_kinematics(model.get(), data.get());
    Measure(now, &f);
    if (hole_mode) AtHole(now, &f);
  }
  if (tick > hold_ticks + run_ticks) {
    Widen(&result.settle, f);
  } else {
    Widen(&SegmentAt(std::min(now, end - 1e-9)), f);
  }
  return true;
}

PhysicsRun::PhysicsRun() : impl_(std::make_unique<Impl>()) {}
PhysicsRun::~PhysicsRun() = default;

std::unique_ptr<PhysicsRun> PhysicsRun::Create(const Layout& layout, const Plan& plan,
                                               const ModelPaths& paths,
                                               const PhysicsOptions& options,
                                               std::string* error) {
  auto fail = [&](const std::string& what) {
    if (error != nullptr) *error = what;
    return nullptr;
  };
  std::unique_ptr<PhysicsRun> run(new PhysicsRun());
  Impl& r = *run->impl_;
  r.layout = &layout;
  r.plan = &plan;
  r.options = options;
  r.result.layout = layout.name;
  r.result.one_bay_s = plan.bay_planned_s;
  if (!(options.timestep > 0.0) || !(options.sample_s >= options.timestep)) {
    return fail("the timestep must be positive and no more than sample_s");
  }

  // The checker's world.
  r.report = CheckLayout(layout, paths);
  if (!r.report.error.empty()) return fail(r.report.error);
  std::string why;
  r.scene = LayoutScene::Load(layout, paths, r.report.joint_margin_deg, &why);
  if (!r.scene) return fail(why);
  r.player = std::make_unique<PlanPlayer>(*r.scene, r.report, plan);
  r.measure = r.scene->MakeData();

  // The take and the set.
  std::map<int, const BayStep*> steps;
  for (const BayStep& s : r.report.steps) steps[s.number] = &s;
  std::map<int, const StepTime*> times;
  for (const StepTime& s : plan.steps) times[s.number] = &s;
  // The set step that follows each take of the same arm.
  std::vector<std::pair<const BayStep*, const BayStep*>> cycles;
  for (const BayStep& s : r.report.steps) {
    if (s.kind != "module_take") continue;
    for (const BayStep& n : r.report.steps) {
      if (n.number > s.number && n.arm == s.arm && n.kind == "module_set") {
        cycles.emplace_back(&s, &n);
        break;
      }
    }
  }
  const BayStep* take = nullptr;
  const BayStep* set = nullptr;
  r.rail_mode = options.rail >= 0;
  r.hole_mode = options.holes >= 0 && !r.rail_mode;
  if (r.hole_mode) {
    // The module's hole steps by the arm of its first, which must follow
    // one another in that arm's steps.
    for (const BayStep& s : r.report.steps) {
      if (s.kind != "locate" && s.kind != "pin" && s.kind != "swage") continue;
      const std::vector<WorkPoint> points = WorkPoints(layout, s.kind);
      if (s.index < 0 || s.index >= static_cast<int>(points.size())) continue;
      const WorkPoint& p = points[s.index];
      if (p.module != options.holes || (take != nullptr && s.arm != take->arm)) continue;
      if (take == nullptr) take = &s;
      set = &s;
      r.aims[s.number] = {p.module, p.hole, p.pos, p.z, Eigen::Vector3d::Zero()};
    }
    if (take == nullptr) return fail(Fmt("no hole step of module %d in the plan", options.holes));
    for (const BayStep& s : r.report.steps) {
      if (s.arm == take->arm && s.number > take->number && s.number < set->number &&
          !r.aims.count(s.number)) {
        return fail(Fmt("step %d of arm %s comes between module %d's hole steps", s.number,
                        take->arm.c_str(), options.holes));
      }
    }
    r.part = "";
  } else if (r.rail_mode) {
    // A rail set: the module arm's set of that rail, on its own.
    for (const BayStep& s : r.report.steps) {
      if (s.kind == "rail_set" && s.index == options.rail) set = &s;
    }
    if (set == nullptr) return fail(Fmt("no rail_set %d in the plan", options.rail));
    take = set;
    r.part = "rail";
  } else if (cycles.empty()) {
    return fail("the plan has no module take followed by a set");
  } else if (options.take >= 0) {
    for (const auto& [t, s] : cycles) {
      if (t->index == options.take) {
        take = t;
        set = s;
      }
    }
    if (take == nullptr) return fail(Fmt("no module_take %d in the plan", options.take));
  } else {
    // The hardest carry: the move of the set step that holds the module
    // and took the most queries to find.
    std::int64_t most = -1;
    for (const auto& [t, s] : cycles) {
      for (const ArmPlan& a : plan.arms) {
        for (const Segment& g : a.segments) {
          if (g.step == s->number && g.kind == "move" && g.held == "module" &&
              g.queries > most) {
            most = g.queries;
            take = t;
            set = s;
          }
        }
      }
    }
    if (take == nullptr) return fail("no carry of a module in the plan");
  }
  r.arm = r.scene->ArmIndex(take->arm);
  if (r.arm < 0) return fail("no arm " + take->arm);
  if (!times.count(take->number) || !times.count(set->number)) {
    return fail("the plan has no times for the take and the set");
  }
  r.result.arm = take->arm;
  r.result.take = r.rail_mode || r.hole_mode ? -1 : take->index;
  r.result.module = r.rail_mode ? -1 : r.hole_mode ? options.holes : set->index;
  r.result.holes = r.hole_mode ? options.holes : -1;
  r.result.rail = r.rail_mode ? set->index : -1;
  r.result.take_step = r.rail_mode ? 0 : take->number;
  r.result.set_step = set->number;
  r.start = times[take->number]->start;
  r.end = times[set->number]->end;
  for (const Segment& g : plan.arms[r.arm].segments) {
    if (g.kind != "work") continue;
    if (g.step == take->number) r.grip_t = g.t1;
    if (g.step == set->number) r.release_t = g.t1;
  }
  if (r.rail_mode) r.grip_t = r.start;  // Held from the step's start.
  if (!r.hole_mode && !(r.grip_t >= r.start && r.release_t > r.grip_t && r.release_t < r.end) ||
      (!r.rail_mode && !(r.grip_t > r.start))) {
    return fail("the take's and the set's work segments are not where they should be");
  }

  // The state at the take's start.
  const WorldAt w0 = r.player->At(r.start);
  r.tool = w0.arms[r.arm].tool;
  const Built built = r.player->BuiltAt(w0);
  LayoutState state;
  state.rails = static_cast<int>(built.rails.size());
  {
    std::set<int> on(built.modules.begin(), built.modules.end());
    int n = 0;
    while (on.count(n)) ++n;
    state.modules = n;  // The contiguous ones; the others are not drawn.
    // Hole steps: the module is the free one, set where its take left it.
    if (r.hole_mode) state.modules = std::min(n, options.holes);
  }
  if (!layout.pallets.empty()) {
    state.pallet_modules = r.rail_mode || r.hole_mode ? std::min(layout.pallets[0].modules, built.on_pallets)
                                       : layout.pallets[0].modules - take->index;
  }
  if (r.rail_mode) {
    if (std::find(built.rails.begin(), built.rails.end(), r.result.rail) != built.rails.end()) {
      return fail(Fmt("rail %d is on the tube at its set's start", r.result.rail));
    }
    state.carried_rail = r.result.rail;
    state.held[take->arm] = "rail";
  }
  for (int i = 0; i < r.scene->ArmCount(); ++i) {
    const std::string& name = layout.arms[i].name;
    const ArmAt& a = w0.arms[i];
    const bool expected = (r.rail_mode && i == r.arm && a.held == "rail") ||
                          (r.hole_mode && i != r.arm && a.held == "module");
    if (!expected && (a.held == "module" || a.held == "rail")) {
      return fail("arm " + name + " holds a " + a.held + " at the take's start");
    }
    if (r.rail_mode && i == r.arm && !expected) {
      return fail("arm " + name + " holds no rail at the rail set's start");
    }
    state.tool[name] = a.tool;
    std::array<double, 6> deg{};
    for (int j = 0; j < 6; ++j) deg[j] = a.config[j] * kRadToDeg;
    state.joints_deg[name] = deg;
    state.track[name] = a.config[6];
  }
  state.physics_arm = take->arm;
  state.carried_take = r.rail_mode || r.hole_mode ? layout.pallets.at(0).modules - state.pallet_modules
                                   : take->index;
  r.model = LoadLayoutModel(layout, state, paths, &why);
  if (!r.model) return fail(why);
  mjModel* m = r.model.get();
  r.handles = FindHandles(*m, layout);
  const ArmHandle& h = r.handles.arms[r.arm];
  if (h.track_qpos < 0) return fail("the module arm has no track");

  // Timestep and contacts (src/physics_run.h).
  m->opt.timestep = options.timestep;
  m->opt.cone = mjCONE_ELLIPTIC;
  r.module_body = mj_name2id(m, mjOBJ_BODY, "carried_module");
  r.pallet_weld = mj_name2id(m, mjOBJ_EQUALITY, "pallet_hold");
  if (r.module_body < 0 || r.pallet_weld < 0) return fail("the physics model has no carried module");
  r.carried_body = r.module_body;
  // What the carried part may touch: a module its two rails; a rail the
  // tube, the holder, the base and the rails already on the tube.
  std::set<int> rails;
  if (r.rail_mode) {
    r.rail_body = mj_name2id(m, mjOBJ_BODY, "carried_rail");
    r.rail_weld = mj_name2id(m, mjOBJ_EQUALITY, "rail_grip");
    if (r.rail_body < 0 || r.rail_weld < 0) return fail("the physics model has no carried rail");
    r.carried_body = r.rail_body;
    for (const std::vector<int>* list : {&r.handles.tube_geoms, &r.handles.holder_geoms,
                                         &r.handles.base_geoms}) {
      rails.insert(list->begin(), list->end());
    }
    for (const std::vector<int>& on : r.handles.rail_geoms) rails.insert(on.begin(), on.end());
  } else if (!r.hole_mode) {
    if (r.result.module + 1 >= static_cast<int>(r.handles.rail_geoms.size())) {
      return fail("the rails of the module are not in the model");
    }
    for (int k : {r.result.module, r.result.module + 1}) {
      rails.insert(r.handles.rail_geoms[k].begin(), r.handles.rail_geoms[k].end());
    }
  }
  for (int g = 0; g < m->ngeom; ++g) {
    m->geom_contype[g] = 0;
    m->geom_conaffinity[g] = 0;
    const bool module = m->geom_bodyid[g] == r.carried_body;
    if (module) m->geom_contype[g] = 2;
    if (rails.count(g)) m->geom_conaffinity[g] = 2;
    if (module || rails.count(g)) {
      m->geom_condim[g] = 3;
      m->geom_solref[mjNREF * g] = 4.0 * options.timestep;
      m->geom_solref[mjNREF * g + 1] = 1.0;
      m->geom_solimp[mjNIMP * g] = 0.95;
      m->geom_solimp[mjNIMP * g + 1] = 0.99;
      m->geom_solimp[mjNIMP * g + 2] = 0.0005;
      m->geom_friction[3 * g] = bay::kLocateFriction;
      m->geom_margin[g] = 0.0;
      m->geom_gap[g] = 0.0;
    }
  }

  // The arm, the follower, the suction.
  const std::string prefix = take->arm + "_";
  r.follower_arm = FindArm(*m, ArmNames{prefix, prefix + "tool_mount",
                                        prefix + "work_" + r.tool});
  if (!r.follower_arm) return fail("the physics model's arm has no motors where expected");
  r.track_motor = mj_name2id(m, mjOBJ_ACTUATOR, (prefix + "track_motor").c_str());
  if (r.track_motor < 0) return fail("no track motor");
  r.track_lag = (-m->actuator_biasprm[mjNBIAS * r.track_motor + 2] + m->dof_damping[h.track_dof]) /
                m->actuator_gainprm[mjNGAIN * r.track_motor];
  r.work_site = r.follower_arm->tip_site;
  for (int j = 0; j < 6; ++j) r.torque_limit.push_back(r.follower_arm->torque_limit[j]);
  r.torque_limit.push_back(m->actuator_forcerange[2 * r.track_motor + 1]);
  SuctionOptions so;
  so.tool_body = prefix + "tool_mount";
  so.tip_site = prefix + "work_" + r.tool;
  so.weld = "suction";
  so.module_prefix = "carried_module";
  so.module_size = Eigen::Vector3d(bay::kModuleLength, bay::kModuleWidth, bay::kModuleThickness);
  r.suction = Suction::Create(*m, so, &why);
  if (!r.suction) return fail("suction: " + why);

  // In the checker's model.
  const LayoutHandles& H = r.scene->handles();
  auto held = H.arms[r.arm].held_geoms.find(r.part);
  if (!r.hole_mode && (held == H.arms[r.arm].held_geoms.end() || held->second.empty())) {
    return fail("the checker's model has no held " + r.part);
  }
  if (!r.hole_mode) r.scene_held_body = r.scene->model().geom_bodyid[held->second.front()];
  const std::vector<std::vector<int>>& placed = r.rail_mode ? H.rail_geoms : H.module_geoms;
  const int index = r.rail_mode ? r.result.rail : r.result.module;
  if (index >= static_cast<int>(placed.size()) || placed[index].empty()) {
    return fail("the checker's model has no part " + std::to_string(index));
  }
  r.scene_set_geoms = placed[index];
  r.scene_set_body = r.scene->model().geom_bodyid[placed[index].front()];
  auto site = H.arms[r.arm].work_site.find(r.tool);
  if (site == H.arms[r.arm].work_site.end()) return fail("no work site for " + r.tool);
  r.scene_work_site = site->second;

  // The start: keyframe 0 holds every arm at the take's start.
  r.data = MakeData(*m);
  if (r.rail_mode) ZeroHeldRail(m, r.data.get(), prefix + "held_rail");
  mj_resetDataKeyframe(m, r.data.get(), 0);
  for (int j = 0; j < 6; ++j) r.data->ctrl[r.follower_arm->motor[j]] = r.data->qpos[h.qpos[j]];
  r.data->ctrl[r.track_motor] = r.data->qpos[h.track_qpos];
  mj_forward(m, r.data.get());
  // Exactly the plan's angles, not their round trip through degrees.
  const Config c0 = r.ConfigOf(r.start);
  for (int j = 0; j < 6; ++j) r.data->qpos[h.qpos[j]] = c0[j];
  r.data->qpos[h.track_qpos] = c0[6];
  mj_forward(m, r.data.get());
  if (r.rail_mode) {
    // The free rail where the arm's held rail is, and welded there.
    const int at = mj_name2id(m, mjOBJ_BODY, (prefix + "held_rail").c_str());
    if (at < 0) return fail("the physics model's arm holds no rail");
    PlaceAndWeld(m, r.data.get(), r.rail_body, at, mj_name2id(m, mjOBJ_BODY, so.tool_body.c_str()),
                 r.work_site, r.rail_weld);
  }
  if (r.hole_mode) {
    // The module where its take left it (the set-down against its designed
    // place, src/physics_record.h), welded to the world there; and each
    // hole's point b in the module's designed frame.
    mj_kinematics(&r.scene->model(), r.measure.get());
    r.designed_module = BodyFrame(*r.measure, r.scene_set_body);
    const SetDown& at = options.module_at;
    Frame put;
    put.p = r.designed_module.p +
            r.designed_module.r * Eigen::Vector3d(at.across_mm, at.along_mm, at.height_mm) * 1e-3;
    put.r = r.designed_module.r *
            Eigen::AngleAxisd(at.yaw_deg / kRadToDeg, Eigen::Vector3d::UnitZ()).toRotationMatrix();
    const int q = m->jnt_qposadr[m->body_jntadr[r.module_body]];
    const Eigen::Quaterniond quat(put.r);
    for (int i = 0; i < 3; ++i) r.data->qpos[q + i] = put.p[i];
    r.data->qpos[q + 3] = quat.w();
    r.data->qpos[q + 4] = quat.x();
    r.data->qpos[q + 5] = quat.y();
    r.data->qpos[q + 6] = quat.z();
    WeldToWorld(m, r.data.get(), r.pallet_weld, put);
    mj_forward(m, r.data.get());
    for (auto& [number, aim] : r.aims) {
      const std::string name = Fmt("bay_fasten_module_%d_%d", aim.module, aim.hole);
      for (const bay::Fastening& f : bay::Fastenings()) {
        if (f.name != name) continue;
        const Eigen::Vector3d b = BayPoint(layout, f.pose_b.translation());
        aim.b_in_module = r.designed_module.r.transpose() * (b - r.designed_module.p);
      }
    }
    r.gripped = r.released = true;
  }
  for (int j = 0; j < 6; ++j) {
    r.lo[j] = r.follower_arm->lower[j];
    r.hi[j] = r.follower_arm->upper[j];
  }
  r.follower = std::make_unique<ArmFollower>(*r.follower_arm);
  r.follower->Hold(*r.data);
  r.hold_ticks = std::lround(options.hold_s / options.timestep);
  r.run_ticks = std::lround((r.end - r.start) / options.timestep);
  r.settle_ticks = std::lround(options.settle_s / options.timestep);
  r.sample_every = std::max(1L, std::lround(options.sample_s / options.timestep));
  if (!r.hole_mode) r.gripped = r.rail_mode;
  return run;
}

const mjModel& PhysicsRun::model() const { return *impl_->model; }
mjData* PhysicsRun::data() { return impl_->data.get(); }
double PhysicsRun::PlanTime() const { return impl_->PlanAt(impl_->tick); }
bool PhysicsRun::Step() { return impl_->StepOnce(); }
bool PhysicsRun::Ended() const { return impl_->ended; }

PhysicsResult PhysicsRun::Finish() {
  Impl& r = *impl_;
  while (r.StepOnce()) {
  }
  PhysicsResult& out = r.result;
  if (r.failed) return out;
  if (!r.gripped || !r.released) {
    out.error = "the run ended before the module was gripped and let go";
    return out;
  }
  if (r.hole_mode) {
    std::map<int, std::pair<int, int>> holes;
    for (const auto& [number, aim] : r.aims) holes[number] = {aim.module, aim.hole};
    std::vector<PhysicsFigures> segments;
    for (const auto& [index, f] : r.by_segment) segments.push_back(f);
    return HoleResult(out, segments, holes, *r.plan, r.report.clearance_m);
  }
  // The segments in time order, and the two steps.
  PhysicsFigures take, set;
  take.step = out.take_step;
  set.step = out.set_step;
  take.kind = set.kind = "step";
  for (const auto& [index, f] : r.by_segment) {
    out.segments.push_back(f);
    PhysicsFigures& into = !r.rail_mode && f.step == out.take_step ? take : set;
    Widen(&into, f);
  }
  for (const StepTime& s : r.plan->steps) {
    if (s.number == take.step) {
      take.t0 = s.start;
      take.t1 = s.end;
    }
    if (s.number == set.step) {
      set.t0 = s.start;
      set.t1 = s.end;
    }
  }
  out.steps = r.rail_mode ? std::vector<PhysicsFigures>{set} : std::vector<PhysicsFigures>{take, set};
  out.settle.step = out.set_step;
  out.settle.t0 = out.settle.t1 = r.end;
  if (r.rail_mode) return r.FinishRail();

  // The module on its rails, against its designed place.
  mj_kinematics(&r.scene->model(), r.measure.get());
  const Frame designed = BodyFrame(*r.measure, r.scene_set_body);
  const Frame physics = BodyFrame(*r.data, r.module_body);
  const Eigen::Vector3d dp = designed.r.transpose() * (physics.p - designed.p);
  const Eigen::Matrix3d dr = designed.r.transpose() * physics.r;
  out.set_down.across_mm = dp.x() * 1e3;
  out.set_down.along_mm = dp.y() * 1e3;
  out.set_down.height_mm = dp.z() * 1e3;
  out.set_down.offset_mm = std::hypot(dp.x(), dp.y()) * 1e3;
  // Modulo a half turn, for the module's symmetry (ModuleError).
  double yaw = std::atan2(dr(1, 0), dr(0, 0));
  if (yaw > std::numbers::pi / 2.0) yaw -= std::numbers::pi;
  if (yaw <= -std::numbers::pi / 2.0) yaw += std::numbers::pi;
  out.set_down.yaw_deg = yaw * kRadToDeg;

  // The record.
  PhysicsRecord& rec = out.record;
  rec.layout = r.layout->name;
  rec.takes.resize(1);
  PhysicsTake& one = rec.takes.front();
  one.module = out.module;
  one.take = out.take;
  rec.clearance_m = r.report.clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * kRadToDeg;
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  one.set_down.offset_mm = round(out.set_down.offset_mm, 1e-4);
  one.set_down.across_mm = round(out.set_down.across_mm, 1e-4);
  one.set_down.along_mm = round(out.set_down.along_mm, 1e-4);
  one.set_down.yaw_deg = round(out.set_down.yaw_deg, 1e-4);
  one.set_down.height_mm = round(out.set_down.height_mm, 1e-4);
  for (const PhysicsFigures& f : out.steps) one.steps.push_back(RecordedStep(*r.plan, f));
  for (PhysicsStep& s : one.steps) s.counted = StepCounts(rec, one, s);
  rec.counted_s = CountedSeconds(rec);
  out.ok = true;
  return out;
}

// The rail on the tube against its designed place (src/physics_record.h,
// RailSetPose): the tab's offset, and the turns round the tube and in yaw.
PhysicsResult PhysicsRun::Impl::FinishRail() {
  PhysicsResult& out = result;
  mj_kinematics(&scene->model(), measure.get());
  const Frame designed = BodyFrame(*measure, scene_set_body);
  // The rail's shape is the same turned half round about its vertical
  // (src/bay_model.cc, RailBoxes: every box has its twin), and the plan
  // holds it so turned from the bay's rail; the held rail has no tab. The
  // nearer of the two, as for a module (ModuleError), with the tab where
  // the bay's rail has it.
  Frame physics = BodyFrame(*data, rail_body);
  const Eigen::Matrix3d twin = physics.r * Eigen::AngleAxisd(std::numbers::pi, Eigen::Vector3d::UnitZ());
  if (Eigen::AngleAxisd(Eigen::Matrix3d(designed.r.transpose() * twin)).angle() <
      Eigen::AngleAxisd(Eigen::Matrix3d(designed.r.transpose() * physics.r)).angle()) {
    physics.r = twin;
  }
  Eigen::Vector3d tab = Eigen::Vector3d::Zero();
  for (const bay::Locator& l : bay::Locators()) {
    if (l.part_a == bay::RailName(out.rail)) {
      tab = l.pose_a.translation() - bay::RailPose(out.rail).translation();
    }
  }
  const Eigen::Vector3d dt = designed.r.transpose() * (physics.p + physics.r * tab -
                                                       designed.p - designed.r * tab);
  const Eigen::Matrix3d dr = designed.r.transpose() * physics.r;
  RailSetPose& pose = out.rail_pose;
  pose.across_mm = dt.x() * 1e3;
  pose.along_mm = dt.y() * 1e3;
  pose.round_deg = std::atan2(dr(0, 2), dr(2, 2)) * kRadToDeg;
  pose.yaw_deg = std::atan2(dr(1, 0), dr(0, 0)) * kRadToDeg;
  pose.height_mm = (designed.r.transpose() * (physics.p - designed.p)).z() * 1e3;
  // At rest on the tube: its contacts with the tube, and its speed.
  const std::set<int> tube(handles.tube_geoms.begin(), handles.tube_geoms.end());
  for (int c = 0; c < data->ncon; ++c) {
    const mjContact& k = data->contact[c];
    const bool on = model->geom_bodyid[k.geom[0]] == rail_body || model->geom_bodyid[k.geom[1]] == rail_body;
    if (on && (tube.count(k.geom[0]) || tube.count(k.geom[1]))) ++out.rail_tube_contacts;
  }
  const int dof = model->jnt_dofadr[model->body_jntadr[rail_body]];
  out.rail_speed_mm_s = Eigen::Map<const Eigen::Vector3d>(data->qvel + dof).norm() * 1e3;
  PhysicsRecord& rec = out.record;
  rec.layout = layout->name;
  rec.clearance_m = report.clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * kRadToDeg;
  rec.rail_gate = RailPlay();
  PhysicsRailSet set;
  set.rail = out.rail;
  set.step = RecordedStep(*plan, out.steps.front());
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  for (int j = 0; j < 7; ++j) {
    // The run's peak, the settling included.
    set.torque_ratio[j] =
        round(std::max(out.steps.front().torque_ratio[j], out.settle.torque_ratio[j]), 1e-4);
  }
  set.pose = {round(pose.across_mm, 1e-4), round(pose.along_mm, 1e-4),
              round(pose.round_deg, 1e-4), round(pose.yaw_deg, 1e-4),
              round(pose.height_mm, 1e-4)};
  rec.rails = {set};
  rec.rails.front().step.counted = RailSetCounts(rec, rec.rails.front());
  rec.counted_s = CountedSeconds(rec);
  out.ok = true;
  return out;
}

PhysicsResult RunPhysics(const Layout& layout, const Plan& plan,
                         const ModelPaths& paths, const PhysicsOptions& options,
                         const std::string& layout_sha256,
                         const std::string& plan_sha256) {
  std::string error;
  std::unique_ptr<PhysicsRun> run = PhysicsRun::Create(layout, plan, paths, options, &error);
  if (!run) {
    PhysicsResult r;
    r.error = error;
    return r;
  }
  PhysicsResult r = run->Finish();
  r.record.layout_sha256 = layout_sha256;
  r.record.plan_sha256 = plan_sha256;
  r.record.command = "bazel run --config=opt //:run_physics -- " + layout.name +
                     (options.rail >= 0 ? " --rail " + std::to_string(options.rail) : "") +
                     (options.holes >= 0 ? " --holes " + std::to_string(options.holes) : "") +
                     " --write";
  return r;
}

}  // namespace cell::layout
