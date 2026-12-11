// One module's cycle of a layout's committed plan, run in physics. See
// physics/physics_run.h.

#include "physics/physics_run.h"
#include "physics/physics_run_impl.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <limits>
#include <map>
#include <mutex>
#include <numbers>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "physics/sim_settings.h"
#include "arm/arm.h"
#include "layout/layout_line.h"
#include "arm/arm_follower.h"
#include "bay/bay_hardware.h"
#include "layout/layout_check.h"
#include "layout/layout_leg_spline.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_scene.h"
#include "core/mj_handles.h"
#include "physics/physics_arm.h"
#include "physics/physics_frames.h"
#include "arm/suction.h"

namespace cell::layout {
namespace run_internal {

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
// with the anchor at site `tip`, as arm/suction.cc binds its weld.
void PlaceAndWeld(mjModel* m, mjData* d, int body, int at, int tool, int tip, int weld) {
  const int q = m->jnt_qposadr[m->body_jntadr[body]];
  const int v = m->jnt_dofadr[m->body_jntadr[body]];
  for (int i = 0; i < 3; ++i) d->qpos[q + i] = d->xpos[3 * at + i];
  for (int i = 0; i < 4; ++i) d->qpos[q + 3 + i] = d->xquat[4 * at + i];
  for (int i = 0; i < 6; ++i) d->qvel[v + i] = 0.0;
  mj_forward(m, d);
  WeldWhereItIs(m, d, body, tool, tip, weld);
}

void WeldWhereItIs(mjModel* m, mjData* d, int body, int tool, int tip, int weld) {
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

// Switches weld `weld` (body1 `body`, body2 the world) to hold `body` where
// it is now, anchored at its origin (eq_data as PlaceAndWeld writes it).
void HoldWhereItIs(mjModel* m, mjData* d, int body, int weld) {
  mj_kinematics(m, d);
  const Frame f = BodyFrame(*d, body);
  const Eigen::Quaterniond rel(Eigen::Matrix3d(f.r.transpose()));
  mjtNum* e = m->eq_data + mjNEQDATA * weld;
  for (int i = 0; i < 3; ++i) {
    e[i] = f.p[i];
    e[3 + i] = 0.0;
  }
  e[6] = rel.w();
  e[7] = rel.x();
  e[8] = rel.y();
  e[9] = rel.z();
  mj_forward(m, d);
}

Eigen::Matrix3d Turn(const std::array<double, 3>& v) {
  const Eigen::Vector3d w(v[0], v[1], v[2]);
  if (w.norm() == 0.0) return Eigen::Matrix3d::Identity();
  return Eigen::AngleAxisd(w.norm(), w.normalized()).toRotationMatrix();
}

}  // namespace run_internal

std::string PhysicsRun::Impl::Disturb() {
  using run_internal::Turn;
  mjModel* m = model.get();
  mjData* d = data.get();
  const auto zero = [](const std::array<double, 3>& v) { return v[0] == 0 && v[1] == 0 && v[2] == 0; };
  // Every module on its pallet is held where it is, by a weld anchored at
  // its own origin (task 438). The model's pallet_hold has MuJoCo's default
  // anchor, the world's origin, metres away: through the weld's softness in
  // turning, a 32.4 kg module standing on its edge pivoted about that point
  // and sank 0.4-0.8 mm before the grip, which took it as it lay and set it
  // that far off along the tube.
  const bool turned = options.module_lean != 0.0 || !zero(options.pallet_tilt);
  if (!rail_mode) {
    const Eigen::Matrix3d turn = Turn(options.pallet_tilt);
    const Eigen::Matrix3d lean =
        Eigen::AngleAxisd(options.module_lean, Eigen::Vector3d::UnitX()).toRotationMatrix();
    const std::vector<std::pair<int, int>> held = {{module_body, pallet_weld},
                                                   {pair.body, pair.hold_weld}};
    for (const auto& [body, weld] : held) {
      if (body < 0 || weld < 0) continue;
      if (turned) {
        const int q = m->jnt_qposadr[m->body_jntadr[body]];
        const Eigen::Quaterniond now(d->qpos[q + 3], d->qpos[q + 4], d->qpos[q + 5], d->qpos[q + 6]);
        const Eigen::Quaterniond to(Eigen::Matrix3d(turn * now.toRotationMatrix() * lean));
        d->qpos[q + 3] = to.w();
        d->qpos[q + 4] = to.x();
        d->qpos[q + 5] = to.y();
        d->qpos[q + 6] = to.z();
      }
      run_internal::HoldWhereItIs(m, d, body, weld);
    }
  }
  if (!zero(options.arm_tilt)) {
    // The working point at the release, the arm at the plan's angles there.
    const ArmHandle& h = handles.arms[arm];
    std::vector<double> keep(m->nq);
    for (int i = 0; i < m->nq; ++i) keep[i] = d->qpos[i];
    const Config c = ConfigOf(release_t);
    for (int j = 0; j < 6; ++j) d->qpos[h.qpos[j]] = c[j];
    if (h.track_qpos >= 0) d->qpos[h.track_qpos] = c[6];
    mj_kinematics(m, d);
    const Eigen::Vector3d w = Eigen::Map<const Eigen::Vector3d>(d->site_xpos + 3 * work_site);
    for (int i = 0; i < m->nq; ++i) d->qpos[i] = keep[i];
    mj_kinematics(m, d);
    // The base: the body joint 1 turns in.
    const int base = m->body_parentid[m->dof_bodyid[h.dof[0]]];
    const int parent = m->body_parentid[base];
    const Eigen::Matrix3d turn = Turn(options.arm_tilt);
    const Frame b = BodyFrame(*d, base);
    const Frame p = BodyFrame(*d, parent);
    const Eigen::Vector3d at = w + turn * (b.p - w);
    const Eigen::Quaterniond local(Eigen::Matrix3d(p.r.transpose() * turn * b.r));
    const Eigen::Vector3d local_p = p.r.transpose() * (at - p.p);
    for (int i = 0; i < 3; ++i) m->body_pos[3 * base + i] = local_p[i];
    m->body_quat[4 * base] = local.w();
    m->body_quat[4 * base + 1] = local.x();
    m->body_quat[4 * base + 2] = local.y();
    m->body_quat[4 * base + 3] = local.z();
    mj_forward(m, d);
  }
  return "";
}

void PhysicsRun::Impl::TurnHeldRail() {
  if (options.rail_round == 0.0 && options.rail_along_m == 0.0) return;
  mjModel* m = model.get();
  mjData* d = data.get();
  // The tube's axis at the rail: its designed frame's origin and y.
  mj_kinematics(&scene->model(), measure.get());
  Frame designed = BodyFrame(*measure, scene_set_body);
  designed.p += stage_offset;
  const Eigen::Vector3d axis = designed.r * Eigen::Vector3d::UnitY();
  // The tool at the release, at the plan's angles there.
  const ArmHandle& h = handles.arms[arm];
  std::vector<double> keep(m->nq);
  for (int i = 0; i < m->nq; ++i) keep[i] = d->qpos[i];
  const Config c = ConfigOf(release_t);
  for (int j = 0; j < 6; ++j) d->qpos[h.qpos[j]] = c[j];
  if (h.track_qpos >= 0) d->qpos[h.track_qpos] = c[6];
  mj_kinematics(m, d);
  const Frame at_release = BodyFrame(*d, tool_body);
  for (int i = 0; i < m->nq; ++i) d->qpos[i] = keep[i];
  mj_kinematics(m, d);
  // The rail in the tool's frame, then turned there as the turn about the
  // axis turns it at the release.
  const Frame tool = BodyFrame(*d, tool_body);
  const Frame rail = BodyFrame(*d, rail_body);
  const Eigen::Matrix3d turn = Eigen::AngleAxisd(options.rail_round, axis).toRotationMatrix();
  const Eigen::Vector3d rail_p_release = at_release.p + at_release.r * (tool.r.transpose() * (rail.p - tool.p));
  const Eigen::Matrix3d rail_r_release = at_release.r * tool.r.transpose() * rail.r;
  const Eigen::Vector3d p1 = designed.p + turn * (rail_p_release - designed.p) + axis * options.rail_along_m;
  const Eigen::Matrix3d r1 = turn * rail_r_release;
  rail_turned = true;
  turn_from.p = designed.p;
  turn_from.r = Eigen::Matrix3d::Identity();
  turn_to.p = designed.p + axis * options.rail_along_m;
  turn_to.r = turn;
  const Eigen::Vector3d p_now = tool.p + tool.r * (at_release.r.transpose() * (p1 - at_release.p));
  const Eigen::Quaterniond q_now(Eigen::Matrix3d(tool.r * at_release.r.transpose() * r1));
  const int q = m->jnt_qposadr[m->body_jntadr[rail_body]];
  for (int i = 0; i < 3; ++i) d->qpos[q + i] = p_now[i];
  d->qpos[q + 3] = q_now.w();
  d->qpos[q + 4] = q_now.x();
  d->qpos[q + 5] = q_now.y();
  d->qpos[q + 6] = q_now.z();
  mj_forward(m, d);
  run_internal::WeldWhereItIs(m, d, rail_body, tool_body, work_site, rail_weld);
}

void SeatFigures(const std::vector<Closest>& all, const std::string& arm, double relief, double touch_m,
                 PhysicsFigures* f) {
  for (const Closest& c : all) {
    if (!c.seat || (c.arm != arm && c.other_arm != arm)) continue;
    if (c.by_design && c.distance > -touch_m) continue;
    const double d = c.zone || c.by_design ? c.distance : c.distance - relief;
    if (d < f->seat_clearance_m) {
      f->seat_clearance_m = d;
      f->seat_pair = c.a + " to " + c.b + (c.zone ? " (in a working zone)" : "");
    }
  }
}

namespace run_internal {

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
  if (f.seat_clearance_m < into->seat_clearance_m) {
    into->seat_clearance_m = f.seat_clearance_m;
    into->seat_pair = f.seat_pair;
  }
  for (int j = 0; j < 7; ++j) {
    into->torque_ratio[j] = std::max(into->torque_ratio[j], f.torque_ratio[j]);
  }
}

}  // namespace run_internal


std::mutex& LoadMutex() {
  static std::mutex mutex;
  return mutex;
}

void RefreshBodyContacts(mjModel* m) {
  for (int b = 0; b < m->nbody; ++b) {
    int contype = 0, conaffinity = 0;
    for (int g = m->body_geomadr[b]; g >= 0 && g < m->body_geomadr[b] + m->body_geomnum[b]; ++g) {
      contype |= m->geom_contype[g];
      conaffinity |= m->geom_conaffinity[g];
    }
    m->body_contype[b] = contype;
    m->body_conaffinity[b] = conaffinity;
  }
}

void AppendSegmentTorque(const std::string& arm, const PhysicsFigures& f) {
  const char* path = std::getenv("SBA_SEGMENT_TORQUE");
  if (path == nullptr || path[0] == '\0') return;
  static std::mutex mutex;
  const std::lock_guard<std::mutex> lock(mutex);
  FILE* out = std::fopen(path, "a");
  if (out == nullptr) return;
  std::fprintf(out, "{\"arm\": \"%s\", \"step\": %d, \"kind\": \"%s\", \"t0\": %.6f, \"ratio\": [", arm.c_str(), f.step, f.kind.c_str(), f.t0);
  for (int j = 0; j < 7; ++j) std::fprintf(out, "%s%.6f", j == 0 ? "" : ", ", f.torque_ratio[j]);
  std::fprintf(out, "]}\n");
  std::fclose(out);
}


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
  if (in_steps && !gripped && PlanAt(tick + 1) >= grip_t && rail_mode) {
    // The rail's take (run 204): the rail, at rest where it will be set,
    // is put at the gripper as the plan holds it and welded there, before
    // the tick after which the plan holds it.
    PlaceAndWeld(model.get(), data.get(), rail_body, held_rail_body, tool_body, work_site, rail_weld);
    TurnHeldRail();
    gripped = true;
  }
  if (in_steps && pair.tool != nullptr && !TickPair(t)) return false;
  if (in_steps && !gripped && t >= grip_t && pair.tool == nullptr) {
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
    if (rail_mode && options.strap_holds_rail) {
      // The strap's clamp (task 428): the rail's weld moved from the
      // gripper to the world, where the rail is as the gripper lets go.
      mjModel* m = model.get();
      mj_kinematics(m, data.get());
      const Frame f = BodyFrame(*data, rail_body);
      const Eigen::Quaterniond rel(f.r);
      mjtNum* e = m->eq_data + mjNEQDATA * rail_weld;
      m->eq_obj1id[rail_weld] = 0;
      for (int i = 0; i < 3; ++i) {
        e[i] = 0.0;
        e[3 + i] = f.p[i];
      }
      e[6] = rel.w();
      e[7] = rel.x();
      e[8] = rel.y();
      e[9] = rel.z();
      mj_forward(m, data.get());
    } else if (rail_mode) {
      data->eq_active[rail_weld] = 0;
    } else if (pair.tool != nullptr) {
      ReleasePair();
    } else {
      suction->Release(data.get());
    }
    released = true;
  }
  PoseOthers(t);
  DriveTrack(t, in_steps);
  follower->Update(*model, data.get());
  ApplyWind();
  sim::Step(0, model.get(), data.get());
  ++tick;
  for (int i = 0; i < model->nv; ++i) {
    if (!std::isfinite(data->qacc[i])) {
      Fail(Fmt("the physics diverged at plan time %.3f s", t));
      return false;
    }
  }
  MeasureGrips(PlanAt(tick));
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
  if (track_motor >= 0) f.track_error_mm = std::abs(data->qpos[h.track_qpos] - q[6]) * 1e3;
  for (int j = 0; j < 6; ++j) {
    f.torque_ratio[j] = std::abs(data->actuator_force[follower_arm->motor[j]]) / torque_limit[j];
  }
  if (track_motor >= 0) f.torque_ratio[6] = std::abs(data->actuator_force[track_motor]) / torque_limit[6];
  if ((tick - hold_ticks) % sample_every == 0) {
    // mj_step leaves the frames of the state before its integration; the
    // figures are of the state after it.
    mj_kinematics(model.get(), data.get());
    Measure(now, &f);
    AppendBaseWrench(now);
  }
  HeldLoads((tick - hold_ticks) % sample_every == 0);
  if (tick > hold_ticks + run_ticks) {
    Widen(&result.settle, f);
  } else {
    Widen(&SegmentAt(std::min(now, end - 1e-9)), f);
  }
  return true;
}

std::unique_ptr<PhysicsWorld> LoadPhysicsWorld(const Layout& layout, const ModelPaths& paths,
                                               std::string* error) {
  auto world = std::make_unique<PhysicsWorld>();
  world->report = CheckLayout(layout, paths);
  if (!world->report.error.empty()) {
    if (error != nullptr) *error = world->report.error;
    return nullptr;
  }
  world->scene = LayoutScene::Load(layout, paths, world->report.joint_margin_deg, error);
  if (!world->scene) return nullptr;
  return world;
}

PhysicsRun::PhysicsRun() : impl_(std::make_unique<Impl>()) {}
PhysicsRun::~PhysicsRun() = default;

std::unique_ptr<PhysicsRun> PhysicsRun::Create(const Layout& layout, const Plan& plan,
                                               const PhysicsWorld& world,
                                               const ModelPaths& paths,
                                               const PhysicsOptions& options_in,
                                               std::string* error) {
  PhysicsOptions options = options_in;  // Task 519's study settings (sim_settings.h).
  options.timestep *= sim::DtScale("RUN");
  options.sample_s *= sim::Scale("SAMPLE", "RUN");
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
  r.report_ = &world.report;
  r.scene = world.scene.get();
  std::string why;
  r.player = std::make_unique<PlanPlayer>(*r.scene, *r.report_, plan);
  r.measure = r.scene->MakeData();

  // The take and the set.
  std::map<int, const BayStep*> steps;
  for (const BayStep& s : r.report_->steps) steps[s.number] = &s;
  std::map<int, const StepTime*> times;
  for (const StepTime& s : plan.steps) times[s.number] = &s;
  // The set step that follows each take of the same arm.
  std::vector<std::pair<const BayStep*, const BayStep*>> cycles;
  for (const BayStep& s : r.report_->steps) {
    if (s.kind != "module_take") continue;
    for (const BayStep& n : r.report_->steps) {
      if (n.number > s.number && n.arm == s.arm && n.kind == "module_set") {
        cycles.emplace_back(&s, &n);
        break;
      }
    }
  }
  const BayStep* take = nullptr;
  const BayStep* set = nullptr;
  r.rail_mode = options.rail >= 0;
  if (r.rail_mode) {
    // A rail set: the module arm's set of that rail, on its own.
    for (const BayStep& s : r.report_->steps) {
      if (s.kind == "rail_set" && s.index == options.rail) set = &s;
    }
    if (set == nullptr) return fail(Fmt("no rail_set %d in the plan", options.rail));
    take = set;
    // The rail's take before it by the same arm (run 204): run from the
    // take's start, the rail welded at the end of the take's work.
    for (const BayStep& s : r.report_->steps) {
      if (s.kind == "rail_take" && s.index == options.rail && s.arm == set->arm &&
          s.number < set->number) {
        take = &s;
      }
    }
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
    // and took the most queries to find, in the first stage (run 173, when
    // the model held the tube at the first stage's place only; since run
    // 204 a step runs at its own stage's place, and the default run stays
    // the one it was). A plan without stages has no transfer step.
    int first_transfer = std::numeric_limits<int>::max();
    for (const BayStep& s : r.report_->steps) {
      if (s.kind == "transfer") first_transfer = std::min(first_transfer, s.number);
    }
    std::int64_t most = -1;
    for (const auto& [t, s] : cycles) {
      if (s->number > first_transfer) continue;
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
  r.reference = std::make_unique<SmoothReference>(*r.player, r.arm, take->arm);
  // A pair gripper's run ends with the pair's second set (physics/physics_pair.cc).
  const BayStep* last = set;
  if (!r.rail_mode) {
    if (const std::string bad = r.PlanPair(layout, *take, *set, &last); !bad.empty()) return fail(bad);
  }
  if (!times.count(take->number) || !times.count(last->number)) {
    return fail("the plan has no times for the take and the set");
  }
  r.result.arm = take->arm;
  r.result.take = r.rail_mode ? -1 : take->index;
  r.result.module = r.rail_mode ? -1 : set->index;
  r.result.rail = r.rail_mode ? set->index : -1;
  const bool rail_take = r.rail_mode && take != set;
  r.result.take_step = r.rail_mode && !rail_take ? 0 : take->number;
  r.result.set_step = set->number;
  r.start = times[take->number]->start;
  r.end = times[last->number]->end;
  double set_work_t = r.start;  // When the set's work starts.
  for (const Segment& g : plan.arms[r.arm].segments) {
    if (g.kind != "work") continue;
    if (g.step == take->number) r.grip_t = g.t1;
    if (g.step == last->number) r.release_t = g.t1;
    if (g.step == set->number) set_work_t = g.t0;
  }
  if (r.rail_mode && !rail_take) r.grip_t = r.start;  // Held from the step's start.
  // Line rails_held (run 303) or rivet_arms (304): the gripper keeps the rail (module)
  // through the wait after the set's work, until its bolt's (rivets') work ends; it lets go
  // at the retreat.
  const std::vector<Segment>& segs = plan.arms[r.arm].segments;
  for (size_t k = 0; HeldAtWork(layout, set->kind) && k + 1 < segs.size(); ++k) {
    if (segs[k].kind == "work" && segs[k].step == last->number && segs[k + 1].kind == "wait") {
      r.release_t = segs[k + 1].t1;
    }
  }
  if (!(r.grip_t >= r.start && r.release_t > r.grip_t && r.release_t < r.end) ||
      (!r.rail_mode && !(r.grip_t > r.start))) {
    return fail("the take's and the set's work segments are not where they should be");
  }

  // The stage of the steps (run 204): the model's tube and bay at its place.
  const int stage = StageIndexOf(layout, *set);
  r.stage_layout = LayoutOfStage(layout, stage);
  r.stage_offset = StageOffset(layout, stage);
  if (StageIndexOf(layout, *take) != stage) return fail("the take and the set are of two stages");

  // The state at the take's start.
  const WorldAt w0 = r.player->At(r.start);
  r.tool = w0.arms[r.arm].tool;
  const Built built = r.player->BuiltAt(w0);
  LayoutState state;
  state.rails = static_cast<int>(built.rails.size());
  // modules_start "take_ahead" (layout/layout.h, run 192): the module may be
  // taken before its rails are on and held until they are bolted, so the
  // model's rails are those on when the set's work starts (rails are only
  // added). Where the module and the rails are measured, InstantDistances
  // reads the plan's bay at each instant, not the model's.
  if (!r.rail_mode) {
    const Built at_set = r.player->BuiltAt(r.player->At(set_work_t));
    state.rails = std::max(state.rails, static_cast<int>(at_set.rails.size()));
  }
  {
    std::set<int> on(built.modules.begin(), built.modules.end());
    int n = 0;
    while (on.count(n)) ++n;
    state.modules = n;  // The contiguous ones; the others are not drawn.
  }
  if (!layout.pallets.empty()) {
    state.pallet_modules = r.rail_mode ? std::min(layout.pallets[0].modules, built.on_pallets)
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
    const bool expected = r.rail_mode && i == r.arm && a.held == (rail_take ? "" : "rail");
    if (i == r.arm && !expected && (a.held == "module" || a.held == "rail")) {
      return fail("arm " + name + " holds a " + a.held + " at the take's start");
    }
    if (r.rail_mode && !rail_take && i == r.arm && !expected) {
      return fail("arm " + name + " holds no rail at the rail set's start");
    }
    // Another arm may hold a part at once (a rail while this arm takes a
    // module): kinematic as the arm, held at its tool as the checker has it.
    if (i != r.arm && (a.held == "module" || a.held == "rail")) state.held[name] = a.held;
    state.tool[name] = a.tool;
    std::array<double, 6> deg{};
    for (int j = 0; j < 6; ++j) deg[j] = a.config[j] * kRadToDeg;
    state.joints_deg[name] = deg;
    state.track[name] = a.config[6];
  }
  state.physics_arm = take->arm;
  state.carried_take = r.rail_mode ? layout.pallets.at(0).modules - state.pallet_modules
                                   : take->index;
  state.pair_take = r.pair.both ? r.pair.take->index : -1;
  {
    // MuJoCo's parser, one at a time (task 410 runs several in threads).
    const std::lock_guard<std::mutex> lock(LoadMutex());
    r.model = LoadLayoutModel(r.stage_layout, state, paths, &why);
  }
  if (!r.model) return fail(why);
  mjModel* m = r.model.get();
  r.handles = FindHandles(*m, r.stage_layout);
  const ArmHandle& h = r.handles.arms[r.arm];

  // Timestep and contacts (physics/physics_run.h).
  m->opt.timestep = options.timestep;
  m->opt.cone = mjCONE_ELLIPTIC;
  sim::Apply(m, "RUN");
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
  } else {
    if (r.result.module + 1 >= static_cast<int>(r.handles.rail_geoms.size())) {
      return fail("the rails of the module are not in the model");
    }
    for (int k : {r.result.module, r.result.module + 1}) {
      rails.insert(r.handles.rail_geoms[k].begin(), r.handles.rail_geoms[k].end());
    }
    if (const std::string bad = r.ModelPair(m, &rails); !bad.empty()) return fail(bad);
  }
  for (int g = 0; g < m->ngeom; ++g) {
    m->geom_contype[g] = 0;
    m->geom_conaffinity[g] = 0;
    const bool module = m->geom_bodyid[g] == r.carried_body ||
                        (r.pair.body >= 0 && m->geom_bodyid[g] == r.pair.body);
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
  RefreshBodyContacts(m);

  // The arm, the follower, the suction.
  const std::string prefix = take->arm + "_";
  r.follower_arm = FindArm(*m, ArmNames{prefix, prefix + "tool_mount",
                                        prefix + "work_" + r.tool});
  if (!r.follower_arm) return fail("the physics model's arm has no motors where expected");
  r.track_motor = mj_name2id(m, mjOBJ_ACTUATOR, (prefix + "track_motor").c_str());
  // A line's arm stands on a fixed base (run 291): no track, its ratio and error 0.
  if (h.track_qpos >= 0 && r.track_motor < 0) return fail("no track motor");
  if (r.track_motor >= 0) {
    r.track_lag = (-m->actuator_biasprm[mjNBIAS * r.track_motor + 2] + m->dof_damping[h.track_dof]) /
                  m->actuator_gainprm[mjNGAIN * r.track_motor];
  }
  r.work_site = r.follower_arm->tip_site;
  for (int j = 0; j < 6; ++j) r.torque_limit.push_back(r.follower_arm->torque_limit[j]);
  r.torque_limit.push_back(r.track_motor < 0 ? 1.0 : m->actuator_forcerange[2 * r.track_motor + 1]);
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
  if (held == H.arms[r.arm].held_geoms.end() || held->second.empty()) {
    return fail("the checker's model has no held " + r.part);
  }
  r.scene_held_body = r.scene->model().geom_bodyid[held->second.front()];
  const std::vector<std::vector<int>>& placed = r.rail_mode ? H.rail_geoms : H.module_geoms;
  const int index = r.rail_mode ? r.result.rail : r.result.module;
  if (index >= static_cast<int>(placed.size()) || placed[index].empty()) {
    return fail("the checker's model has no " + r.part + " " + std::to_string(index));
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
  if (r.track_motor >= 0) r.data->ctrl[r.track_motor] = r.data->qpos[h.track_qpos];
  mj_forward(m, r.data.get());
  // Exactly the plan's angles, not their round trip through degrees.
  const Config c0 = r.ConfigOf(r.start);
  for (int j = 0; j < 6; ++j) r.data->qpos[h.qpos[j]] = c0[j];
  if (h.track_qpos >= 0) r.data->qpos[h.track_qpos] = c0[6];
  mj_forward(m, r.data.get());
  if (const std::string bad = r.Disturb(); !bad.empty()) return fail(bad);
  if (r.rail_mode) {
    // The free rail where the arm's held rail is, and welded there; with
    // the take, at rest where it will be set until the grip.
    r.held_rail_body = mj_name2id(m, mjOBJ_BODY, (prefix + "held_rail").c_str());
    if (r.held_rail_body < 0) return fail("the physics model's arm holds no rail");
    r.tool_body = mj_name2id(m, mjOBJ_BODY, so.tool_body.c_str());
    if (!rail_take) {
      PlaceAndWeld(m, r.data.get(), r.rail_body, r.held_rail_body, r.tool_body, r.work_site,
                   r.rail_weld);
      r.TurnHeldRail();
    }
  }
  r.follower = std::make_unique<ArmFollower>(*r.follower_arm);
  r.follower->Hold(*r.data);
  r.hold_ticks = std::lround(options.hold_s / options.timestep);
  r.run_ticks = std::lround((r.end - r.start) / options.timestep);
  r.settle_ticks = std::lround(options.settle_s / options.timestep);
  r.sample_every = std::max(1L, std::lround(options.sample_s / options.timestep));
  r.gripped = r.rail_mode && !rail_take;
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
  if (r.pair.both) return r.FinishPair();
  // The segments in time order, and the two steps.
  PhysicsFigures take, set;
  take.step = out.take_step;
  set.step = out.set_step;
  take.kind = set.kind = "step";
  for (const auto& [index, f] : r.by_segment) {
    out.segments.push_back(f);
    AppendSegmentTorque(r.plan->arms[r.arm].name, f);
    PhysicsFigures& into = out.take_step != 0 && f.step == out.take_step ? take : set;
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
  out.steps = out.take_step == 0 ? std::vector<PhysicsFigures>{set}
                                 : std::vector<PhysicsFigures>{take, set};
  // The settling's torque is the set's (run 204, as a rail set's was).
  for (int j = 0; j < 7; ++j) {
    out.steps.back().torque_ratio[j] = std::max(out.steps.back().torque_ratio[j], out.settle.torque_ratio[j]);
  }
  out.settle.step = out.set_step;
  out.settle.t0 = out.settle.t1 = r.end;
  if (r.rail_mode) return r.FinishRail();

  // The module on its rails, against its designed place.
  mj_kinematics(&r.scene->model(), r.measure.get());
  Frame designed = BodyFrame(*r.measure, r.scene_set_body);
  designed.p += r.stage_offset;  // The scene's bay is the first stage's.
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
  rec.clearance_m = r.report_->clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * kRadToDeg;
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  one.set_down.offset_mm = round(out.set_down.offset_mm, 1e-4);
  one.set_down.across_mm = round(out.set_down.across_mm, 1e-4);
  one.set_down.along_mm = round(out.set_down.along_mm, 1e-4);
  one.set_down.yaw_deg = round(out.set_down.yaw_deg, 1e-4);
  one.set_down.height_mm = round(out.set_down.height_mm, 1e-4);
  one.grip = r.GripOf(0);
  for (const PhysicsFigures& f : out.steps) one.steps.push_back(r.RecordStep(f));
  for (PhysicsStep& s : one.steps) s.counted = StepCounts(rec, one, s);
  rec.counted_s = CountedSeconds(rec);
  out.ok = true;
  return out;
}

PhysicsStep PhysicsRun::Impl::RecordStep(const PhysicsFigures& f) const {
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  PhysicsStep s;
  s.number = f.step;
  for (const StepTime& t : plan->steps) {
    if (t.number == f.step) {
      s.what = t.what;
      s.arm = t.arm;
      s.start_s = t.start;
      s.end_s = t.end;
    }
  }
  s.planned_s = s.end_s - s.start_s;
  s.max_joint_error_mrad = round(f.joint_error_mrad, 1e-4);
  s.max_frame_error_mm = round(f.frame_error_mm, 1e-4);
  s.max_frame_error_deg = round(f.frame_error_deg, 1e-4);
  s.least_clearance_m = round(f.clearance_m, 1e-6);
  s.least_clearance_pair = f.clearance_pair;
  s.least_clearance_t = round(f.clearance_t, 1e-6);
  s.plan_least_clearance_m = round(f.plan_clearance_m, 1e-6);
  if (f.seat_clearance_m < kSceneFar) {  // Task 476.
    s.seat_clearance_m = round(f.seat_clearance_m, 1e-6);
    s.seat_clearance_pair = f.seat_pair;
  }
  std::array<double, 7> torque{};
  for (int j = 0; j < 7; ++j) torque[j] = round(f.torque_ratio[j], 1e-4);
  s.torque_ratio = torque;
  s.spans = SpansOfStep(*plan, *report_, arm, f.step);
  return s;
}

// The rail on the tube against its designed place (physics/physics_record.h,
// RailSetPose): the tab's offset, and the turns round the tube and in yaw.
PhysicsResult PhysicsRun::Impl::FinishRail() {
  PhysicsResult& out = result;
  mj_kinematics(&scene->model(), measure.get());
  Frame designed = BodyFrame(*measure, scene_set_body);
  designed.p += stage_offset;  // The scene's bay is the first stage's.
  // The rail's shape is the same turned half round about its vertical
  // (bay/bay_model.cc, RailBoxes: every box has its twin), and the plan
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
  // Every rail a bay of any count may have; a rail's tab is where it is
  // whatever the count.
  for (const bay::Locator& l : bay::Locators(bay::kMaxModuleCount)) {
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
  rec.clearance_m = report_->clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * kRadToDeg;
  rec.rail_gate = RailPlay();
  PhysicsRailSet set;
  set.rail = out.rail;
  set.step = RecordStep(out.steps.back());
  if (out.steps.size() == 2) rec.arm_steps = {RecordStep(out.steps.front())};
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  for (int j = 0; j < 7; ++j) {
    // The run's peak, the settling included.
    set.torque_ratio[j] =
        round(std::max(out.steps.back().torque_ratio[j], out.settle.torque_ratio[j]), 1e-4);
  }
  set.pose = {round(pose.across_mm, 1e-4), round(pose.along_mm, 1e-4),
              round(pose.round_deg, 1e-4), round(pose.yaw_deg, 1e-4),
              round(pose.height_mm, 1e-4)};
  rec.rails = {set};
  rec.rails.front().step.counted = RailSetCounts(rec, rec.rails.front());
  for (PhysicsStep& s : rec.arm_steps) s.counted = ArmStepCounts(rec, s);
  rec.counted_s = CountedSeconds(rec);
  out.ok = true;
  return out;
}

PhysicsResult RunPhysics(const Layout& layout, const Plan& plan,
                         const PhysicsWorld& world, const ModelPaths& paths, const PhysicsOptions& options,
                         const std::string& layout_sha256,
                         const std::string& plan_sha256) {
  std::string error;
  std::unique_ptr<PhysicsRun> run = PhysicsRun::Create(layout, plan, world, paths, options, &error);
  if (!run) {
    PhysicsResult r;
    r.error = error;
    return r;
  }
  PhysicsResult r = run->Finish();
  r.record.layout_sha256 = layout_sha256;
  r.record.plan_sha256 = plan_sha256;
  r.record.command = "bazel run --config=opt //physics:run_physics -- " + layout.name +
                     (options.rail >= 0 ? " --rail " + std::to_string(options.rail) : "") +
                     " --write";
  return r;
}

}  // namespace cell::layout
