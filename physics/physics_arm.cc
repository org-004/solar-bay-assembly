// Every arm's other steps of bay 0 in physics (run 204). See
// physics/physics_arm.h.

#include "physics/physics_arm.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <map>
#include <mutex>
#include <memory>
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
#include "arm/arm_follower.h"
#include "core/mj_handles.h"
#include "layout/layout_leg_spline.h"
#include "layout/layout_plan_stages.h"
#include "physics/physics_frames.h"

namespace cell::layout {
namespace {

constexpr double kRadToDeg = 180.0 / std::numbers::pi;
constexpr double kTouchM = 1e-6;  // A pair near by design closer than this is into each other.
// A pin magazine's mass, as the checker's payload rows count it (ours,
// layout/layout_check.cc, kPinMagazineMass).
constexpr double kMagazineMass = 0.5;  // kg
constexpr char kMagazine[] = "pin magazine";

double Clamp(double v, double lo, double hi) { return std::max(lo, std::min(hi, v)); }

Frame BodyFrame(const mjData& d, int body) {
  Frame f;
  f.p = Eigen::Map<const Eigen::Vector3d>(d.xpos + 3 * body);
  f.r = Eigen::Map<const Eigen::Matrix<double, 3, 3, Eigen::RowMajor>>(d.xmat + 9 * body);
  return f;
}

// Puts free body `body` at site `site` and welds it to `tool` there.
void PlaceAtSiteAndWeld(mjModel* m, mjData* d, int body, int site, int tool, int weld) {
  const int q = m->jnt_qposadr[m->body_jntadr[body]];
  const int v = m->jnt_dofadr[m->body_jntadr[body]];
  mjtNum quat[4];
  mju_mat2Quat(quat, d->site_xmat + 9 * site);
  for (int i = 0; i < 3; ++i) d->qpos[q + i] = d->site_xpos[3 * site + i];
  for (int i = 0; i < 4; ++i) d->qpos[q + 3 + i] = quat[i];
  for (int i = 0; i < 6; ++i) d->qvel[v + i] = 0.0;
  mj_forward(m, d);
  const Frame t = BodyFrame(*d, tool);
  const Frame f = BodyFrame(*d, body);
  const Eigen::Vector3d in_tool = t.r.transpose() * (f.p - t.p);
  const Eigen::Quaterniond rel(Eigen::Matrix3d(t.r.transpose() * f.r));
  mjtNum* e = m->eq_data + mjNEQDATA * weld;
  for (int i = 0; i < 3; ++i) {
    e[i] = 0.0;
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

void Widen(PhysicsFigures* into, const PhysicsFigures& f) {
  into->joint_error_mrad = std::max(into->joint_error_mrad, f.joint_error_mrad);
  into->track_error_mm = std::max(into->track_error_mm, f.track_error_mm);
  into->frame_error_mm = std::max(into->frame_error_mm, f.frame_error_mm);
  into->frame_error_deg = std::max(into->frame_error_deg, f.frame_error_deg);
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
  for (int j = 0; j < 7; ++j) into->torque_ratio[j] = std::max(into->torque_ratio[j], f.torque_ratio[j]);
}

const BayStep* StepOf(const CheckReport& report, int number) {
  for (const BayStep& s : report.steps) {
    if (s.number == number) return &s;
  }
  return nullptr;
}

// The work kinds whose work physics carries out (a part gripped or set).
bool WorkCounts(const std::string& kind) {
  return kind == "module_take" || kind == "module_set" || kind == "rail_take" ||
         kind == "rail_set" || kind == "pins_take";
}

}  // namespace

bool ChainStepKind(const BayStep& step) {
  return !step.arm.empty() && step.kind != "module_take" && step.kind != "module_set" &&
         step.kind != "rail_take" && step.kind != "rail_set";
}

std::vector<std::pair<double, double>> SpansOfStep(const Plan& plan, const CheckReport& report,
                                                   int arm, int number) {
  std::vector<std::pair<double, double>> out;
  const BayStep* step = StepOf(report, number);
  const std::string kind = step != nullptr ? step->kind : "";
  if (arm < 0 || arm >= static_cast<int>(plan.arms.size())) return out;
  for (const Segment& g : plan.arms[arm].segments) {
    if (g.step != number || !(g.t1 > g.t0)) continue;
    const bool counts = g.kind == "move" || g.kind == "approach" || g.kind == "retreat" ||
                        (g.kind == "work" && WorkCounts(kind)) ||
                        (g.kind == "wait" && !g.held.empty());
    if (!counts) continue;
    if (!out.empty() && std::abs(out.back().second - g.t0) <= 1e-9) {
      out.back().second = g.t1;
    } else {
      out.emplace_back(g.t0, g.t1);
    }
  }
  return out;
}

std::vector<ArmChain> BayChains(const Layout& layout, const Plan& plan, const CheckReport& report,
                                std::string* error) {
  std::vector<ArmChain> chains;
  if (!report.error.empty()) {
    *error = report.error;
    return chains;
  }
  std::map<int, int> bay;
  for (const StepTime& s : plan.steps) bay[s.number] = s.bay;
  for (size_t i = 0; i < layout.arms.size() && i < plan.arms.size(); ++i) {
    const std::vector<Segment>& segs = plan.arms[i].segments;
    ArmChain c;
    c.arm = static_cast<int>(i);
    c.name = layout.arms[i].name;
    int first = -1, last = -1, stage = 0;
    auto flush = [&]() {
      if (first >= 0) {
        c.first = first;
        c.last = last;
        c.stage = stage;
        c.start = segs[first].t0;
        c.end = segs[last].t1;
        chains.push_back(c);
      }
      first = last = -1;
    };
    for (int k = 0; k < static_cast<int>(segs.size()); ++k) {
      const Segment& g = segs[k];
      const BayStep* s = bay.count(g.step) && bay[g.step] == 0 ? StepOf(report, g.step) : nullptr;
      if (s == nullptr || !ChainStepKind(*s) || s->arm != c.name) {
        flush();
        continue;
      }
      if (g.kind == "wait" && g.held.empty()) {
        if (g.t1 - g.t0 >= kChainWait) flush();
        continue;
      }
      if (g.held == "module" || g.held == "rail") {
        *error = c.name + " holds a " + g.held + " in step " + std::to_string(g.step) +
                 ", which is not a take or a set";
        return {};
      }
      const int st = StageIndexOf(layout, *s);
      if (first >= 0 && (st != stage || g.tool != segs[last].tool)) flush();
      if (first < 0) {
        first = k;
        stage = st;
      }
      last = k;
    }
    flush();
  }
  return chains;
}

ArmChainResult RunArmChain(const Layout& layout, const Plan& plan, const PhysicsWorld& world,
                           const ModelPaths& paths, const PhysicsOptions& options_in,
                           const ArmChain& chain) {
  PhysicsOptions options = options_in;  // Task 519's study settings (sim_settings.h).
  options.timestep *= sim::DtScale("ARM");
  options.sample_s *= sim::Scale("SAMPLE", "ARM");
  ArmChainResult out;
  out.chain = chain;
  auto fail = [&](const std::string& what) {
    out.error = chain.name + " at " + std::to_string(chain.start) + " s: " + what;
    return out;
  };
  if (!(options.timestep > 0.0) || !(options.sample_s >= options.timestep)) {
    return fail("the timestep must be positive and no more than sample_s");
  }
  if (layout.pallets.empty()) return fail("the layout has no pallet");
  const CheckReport& report = world.report;
  const LayoutScene& scene = *world.scene;
  const PlanPlayer player(scene, report, plan);
  DataPtr measure = scene.MakeData();
  // InstantDistances' answers, its lists kept from sample to sample (task 473).
  InstantMeasurer distances(scene, player, true);
  const int arm = chain.arm;
  const std::vector<Segment>& segs = plan.arms.at(arm).segments;
  const double start = chain.start, end = chain.end;

  // The state at the chain's start (as PhysicsRun::Create).
  const WorldAt w0 = player.At(start);
  const std::string tool = w0.arms[arm].tool;
  const Built built = player.BuiltAt(w0);
  LayoutState state;
  state.rails = static_cast<int>(built.rails.size());
  {
    std::set<int> on(built.modules.begin(), built.modules.end());
    int n = 0;
    while (on.count(n)) ++n;
    state.modules = n;
  }
  state.pallet_modules = std::min(layout.pallets[0].modules, built.on_pallets);
  if (state.pallet_modules <= 0) return fail("no module is left on the first pallet");
  for (int i = 0; i < scene.ArmCount(); ++i) {
    const std::string& name = layout.arms[i].name;
    const ArmAt& a = w0.arms[i];
    if (i != arm && (a.held == "module" || a.held == "rail")) state.held[name] = a.held;
    state.tool[name] = a.tool;
    std::array<double, 6> deg{};
    for (int j = 0; j < 6; ++j) deg[j] = a.config[j] * kRadToDeg;
    state.joints_deg[name] = deg;
    state.track[name] = a.config[6];
  }
  state.physics_arm = chain.name;
  state.carried_take = layout.pallets[0].modules - state.pallet_modules;
  for (int k = chain.first; k <= chain.last; ++k) {
    if (segs[k].held == kMagazine) state.carried_box_kg = kMagazineMass;
  }
  const Layout stage_layout = LayoutOfStage(layout, chain.stage);
  std::string why;
  ModelPtr model;
  {
    const std::lock_guard<std::mutex> lock(LoadMutex());
    model = LoadLayoutModel(stage_layout, state, paths, &why);
  }
  if (!model) return fail(why);
  mjModel* m = model.get();
  const LayoutHandles handles = FindHandles(*m, stage_layout);
  const ArmHandle& h = handles.arms.at(arm);
  m->opt.timestep = options.timestep;
  sim::Apply(m, "ARM");
  for (int g = 0; g < m->ngeom; ++g) {  // Nothing touches anything (above).
    m->geom_contype[g] = 0;
    m->geom_conaffinity[g] = 0;
  }
  RefreshBodyContacts(m);
  const std::string prefix = chain.name + "_";
  const std::optional<Arm> follower_arm =
      FindArm(*m, ArmNames{prefix, prefix + "tool_mount", prefix + "work_" + tool});
  if (!follower_arm) return fail("the physics model's arm has no motors where expected");
  const int track_motor = mj_name2id(m, mjOBJ_ACTUATOR, (prefix + "track_motor").c_str());
  if (h.track_qpos >= 0 && track_motor < 0) return fail("no track motor");
  const double track_lag =
      track_motor < 0 ? 0.0
                      : (-m->actuator_biasprm[mjNBIAS * track_motor + 2] + m->dof_damping[h.track_dof]) /
                            m->actuator_gainprm[mjNGAIN * track_motor];
  std::array<double, 7> limit{};
  for (int j = 0; j < 6; ++j) limit[j] = follower_arm->torque_limit[j];
  limit[6] = track_motor < 0 ? 1.0 : m->actuator_forcerange[2 * track_motor + 1];
  const int box_body = mj_name2id(m, mjOBJ_BODY, "carried_box");
  const int box_weld = mj_name2id(m, mjOBJ_EQUALITY, "box_grip");
  const int tool_body = mj_name2id(m, mjOBJ_BODY, (prefix + "tool_mount").c_str());
  const LayoutHandles& H = scene.handles();
  auto site = H.arms[arm].work_site.find(tool);
  if (site == H.arms[arm].work_site.end()) return fail("no work site for " + tool);
  const int scene_work_site = site->second;

  DataPtr data = MakeData(*m);
  mj_resetDataKeyframe(m, data.get(), 0);
  for (int j = 0; j < 6; ++j) data->ctrl[follower_arm->motor[j]] = data->qpos[h.qpos[j]];
  if (track_motor >= 0) data->ctrl[track_motor] = data->qpos[h.track_qpos];
  // Exactly the plan's angles.
  for (int j = 0; j < 6; ++j) data->qpos[h.qpos[j]] = w0.arms[arm].config[j];
  if (h.track_qpos >= 0) data->qpos[h.track_qpos] = w0.arms[arm].config[6];
  mj_forward(m, data.get());
  bool box_held = false;
  auto hold_box = [&](bool want) {
    if (box_body < 0 || box_weld < 0 || want == box_held) return;
    if (want) {
      PlaceAtSiteAndWeld(m, data.get(), box_body, follower_arm->tip_site, tool_body, box_weld);
    } else {
      data->eq_active[box_weld] = 0;
    }
    box_held = want;
  };
  hold_box(w0.arms[arm].held == kMagazine);
  ArmFollower follower(*follower_arm);
  follower.Hold(*data);

  const long hold_ticks = std::lround(options.hold_s / options.timestep);
  const long run_ticks = std::lround((end - start) / options.timestep);
  const long sample_every = std::max(1L, std::lround(options.sample_s / options.timestep));
  auto plan_at = [&](long k) {
    return Clamp(start + (static_cast<double>(k - hold_ticks)) * options.timestep, start, end);
  };
  // The plan's angles, its legs on the smooth reference (task 228,
  // layout/layout_leg_spline.h).
  const SmoothReference reference(player, arm, chain.name);
  auto config_of = [&](double t) { return reference.At(Clamp(t, start, end)); };
  auto sample = [&](double t, Eigen::VectorXd* q, Eigen::VectorXd* v, Eigen::VectorXd* a) {
    const Config c0 = config_of(t - kDifference);
    const Config c1 = config_of(t);
    const Config c2 = config_of(t + kDifference);
    q->resize(7);
    v->resize(7);
    a->resize(7);
    for (int j = 0; j < 7; ++j) {
      (*q)[j] = c1[j];
      (*v)[j] = (c2[j] - c0[j]) / (2.0 * kDifference);
      (*a)[j] = (c2[j] - 2.0 * c1[j] + c0[j]) / (kDifference * kDifference);
    }
  };
  const double relief = ZoneRelief(layout.margins);
  auto least = [&](const std::vector<Closest>& all, std::string* pair) {
    double best = kSceneFar;
    for (const Closest& c : all) {
      if (c.arm != chain.name && c.other_arm != chain.name) continue;
      // A pair near by design touching within kTouchM is touching, not into each
      // other: a released rail settling on its tube meets the open jaws by < 0.5 um (291, 303).
      if (c.by_design && c.distance > -kTouchM) continue;
      const double d = c.zone ? c.distance + relief : c.distance;
      if (d < best) {
        best = d;
        if (pair != nullptr) {
          *pair = c.a + " to " + c.b + (c.by_design ? " (near by design, but into each other)" : "") +
                  (c.zone ? " (in a working zone, with its relief)" : "");
        }
      }
    }
    return best;
  };
  Eigen::VectorXd acceleration, torque;
  std::map<int, PhysicsFigures> by_segment;
  int cursor = chain.first;
  for (long tick = 0; tick < hold_ticks + run_ticks; ++tick) {
    const double t = plan_at(tick);
    const bool moving = tick >= hold_ticks;
    if (tick == hold_ticks) {
      TimedPath path;
      path.seconds = end - start;
      path.at = [&](double s) {
        Eigen::VectorXd q, v, a;
        sample(start + s, &q, &v, &a);
        JointSample js;
        js.position = q.head(6);
        js.velocity = v.head(6);
        js.acceleration = a.head(6);
        js.jerk = Eigen::VectorXd::Zero(6);
        return js;
      };
      std::string refused;
      if (!follower.Follow(path, *data, &refused)) return fail("the follower refused the plan: " + refused);
    }
    // The other arms where the plan has them, at rest; the magazine.
    for (int i = 0; i < static_cast<int>(handles.arms.size()); ++i) {
      if (i == arm) continue;
      const ArmHandle& o = handles.arms[i];
      const ArmAt other = player.ArmAtTime(t, i);  // At(t).arms[i] (task 473).
      for (int j = 0; j < 6; ++j) {
        data->qpos[o.qpos[j]] = other.config[j];
        data->qvel[o.dof[j]] = 0.0;
      }
      if (o.track_qpos >= 0) {
        data->qpos[o.track_qpos] = other.config[6];
        data->qvel[o.track_dof] = 0.0;
      }
    }
    if (moving) hold_box(player.ArmAtTime(t, arm).held == kMagazine);
    // The track: planned position, lag times planned speed, and the force
    // the planned accelerations of all seven axes need (PhysicsRun's).
    Eigen::VectorXd q, v, a;
    sample(t, &q, &v, &a);
    if (!moving) {
      v.setZero();
      a.setZero();
    }
    if (track_motor >= 0) {
      acceleration.setZero(m->nv);
      torque.setZero(m->nv);
      for (int j = 0; j < 6; ++j) acceleration[h.dof[j]] = a[j];
      acceleration[h.track_dof] = a[6];
      mj_mulM(m, data.get(), torque.data(), acceleration.data());
      const double kp = m->actuator_gainprm[mjNGAIN * track_motor];
      data->ctrl[track_motor] =
          q[6] + track_lag * v[6] + (torque[h.track_dof] + data->qfrc_bias[h.track_dof]) / kp;
      follower.SetCarrier({{h.track_dof, a[6]}});
    }
    follower.Update(*m, data.get());
    sim::Step(1, m, data.get());
    for (int i = 0; i < m->nv; ++i) {
      if (!std::isfinite(data->qacc[i])) return fail("the physics diverged at plan time " + std::to_string(t));
    }
    if (tick + 1 <= hold_ticks) continue;
    const double now = plan_at(tick + 1);
    PhysicsFigures f;
    f.joint_error_mrad = follower.TrackingError(*data).cwiseAbs().maxCoeff() * 1e3;
    sample(now, &q, &v, &a);
    if (h.track_qpos >= 0) f.track_error_mm = std::abs(data->qpos[h.track_qpos] - q[6]) * 1e3;
    for (int j = 0; j < 6; ++j) {
      f.torque_ratio[j] = std::abs(data->actuator_force[follower_arm->motor[j]]) / limit[j];
    }
    if (track_motor >= 0) f.torque_ratio[6] = std::abs(data->actuator_force[track_motor]) / limit[6];
    if ((tick + 1 - hold_ticks) % sample_every == 0) {
      mj_kinematics(m, data.get());
      WorldAt pw = player.At(now);
      f.plan_clearance_m = least(distances.Measure(pw, measure.get()), nullptr);
      const Frame planned = SiteFrame(*measure, scene_work_site);
      const Frame measured = SiteFrame(*data, follower_arm->tip_site);
      const auto [mm, deg] = FrameError(planned, measured);
      f.frame_error_mm = mm;
      f.frame_error_deg = deg;
      for (int j = 0; j < 6; ++j) pw.arms[arm].config[j] = data->qpos[h.qpos[j]];
      if (h.track_qpos >= 0) pw.arms[arm].config[6] = data->qpos[h.track_qpos];
      std::string pair;
      const std::vector<Closest> measured_all = distances.Measure(pw, measure.get());
      f.clearance_m = least(measured_all, &pair);
      f.clearance_pair = pair;
      SeatFigures(measured_all, chain.name, relief, kTouchM, &f);  // Task 476.
      f.clearance_t = now;
    }
    const double at = std::min(now, end - 1e-9);
    while (cursor < chain.last && at >= segs[cursor].t1) ++cursor;
    auto it = by_segment.find(cursor);
    if (it == by_segment.end()) {
      PhysicsFigures s;
      s.step = segs[cursor].step;
      s.kind = segs[cursor].kind;
      s.t0 = segs[cursor].t0;
      s.t1 = segs[cursor].t1;
      it = by_segment.emplace(cursor, s).first;
    }
    Widen(&it->second, f);
  }
  for (const auto& [index, f] : by_segment) {
    out.segments.push_back(f);
    AppendSegmentTorque(chain.name, f);
    auto st = out.steps.find(f.step);
    if (st == out.steps.end()) {
      PhysicsFigures s;
      s.step = f.step;
      s.kind = "step";
      st = out.steps.emplace(f.step, s).first;
    }
    Widen(&st->second, f);
  }
  out.ok = true;
  return out;
}

std::vector<PhysicsStep> ArmStepsOf(const Plan& plan, const CheckReport& report,
                                    const Layout& layout, const std::vector<ArmChainResult>& runs) {
  std::map<int, std::pair<int, PhysicsFigures>> merged;  // step -> (arm, figures)
  for (const ArmChainResult& r : runs) {
    for (const auto& [number, f] : r.steps) {
      auto it = merged.find(number);
      if (it == merged.end()) {
        merged.emplace(number, std::make_pair(r.chain.arm, f));
      } else {
        Widen(&it->second.second, f);
      }
    }
  }
  auto round = [](double v, double unit) { return std::round(v / unit) * unit; };
  std::vector<PhysicsStep> out;
  for (const auto& [number, af] : merged) {
    const auto& [arm, f] = af;
    PhysicsStep s;
    s.number = number;
    for (const StepTime& t : plan.steps) {
      if (t.number == number) {
        s.what = t.what;
        s.arm = t.arm;
        s.start_s = t.start;
        s.end_s = t.end;
      }
    }
    if (s.arm.empty() && arm < static_cast<int>(layout.arms.size())) s.arm = layout.arms[arm].name;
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
    s.spans = SpansOfStep(plan, report, arm, number);
    out.push_back(s);
  }
  return out;
}

}  // namespace cell::layout
