// The torque a timed move of the module arm demands. See layout/layout_torque.h.

#include "layout/layout_torque.h"

#include <algorithm>
#include <cmath>
#include <optional>

#include <Eigen/Core>
#include <Eigen/Eigenvalues>
#include <Eigen/Geometry>

#include "layout/layout_leg_spline.h"
#include "layout/layout_topp.h"
#include "layout/torque_limits.h"

namespace cell::layout {

double TorqueDemand::Worst() const { return *std::max_element(ratio.begin(), ratio.end()); }

int TorqueDemand::WorstAxis() const {
  return static_cast<int>(std::max_element(ratio.begin(), ratio.end()) - ratio.begin());
}

std::string ModuleArm(const Layout& layout) {
  const std::vector<std::string> arms = ArmsDoing(layout, {"module_set"});
  return arms.empty() ? std::string() : arms.front();
}

std::optional<Trajectory> MoveTrajectory(const std::vector<Config>& path,
                                         const ArmMotion& motion, const PlanFigures& f) {
  if (path.empty()) return std::nullopt;
  std::vector<Eigen::VectorXd> waypoints;
  waypoints.reserve(path.size());
  for (const Config& c : path) {
    Eigen::VectorXd v(7);
    for (int j = 0; j < 7; ++j) v[j] = c[j];
    waypoints.push_back(v);
  }
  PathTimingOptions options;
  options.max_deviation = f.max_deviation;
  return Trajectory::Plan(waypoints, motion.limits, options);
}

namespace {

void Widen(TorqueDemand* into, const std::array<double, 7>& r) {
  for (int j = 0; j < 7; ++j) into->ratio[j] = std::max(into->ratio[j], r[j]);
}

// A pin magazine (run 204): no geoms, 0.5 kg, carried at the tool's working
// site (physics/physics_arm.cc welds it there; the checker's payload rows
// count the same mass, layout/layout_check.cc, kPinMagazineMass).
constexpr char kMagazine[] = "pin magazine";
constexpr double kMagazineMass = 0.5;  // kg

// Adds a point mass `kg` at `site`'s place to the site's body: the body's
// mass, centre of mass and inertia about it (principal axes recomputed).
void AddPointMass(mjModel* m, int site, double kg) {
  const int b = m->site_bodyid[site];
  const double mass = m->body_mass[b];
  const Eigen::Vector3d c(m->body_ipos[3 * b], m->body_ipos[3 * b + 1], m->body_ipos[3 * b + 2]);
  const Eigen::Vector3d p(m->site_pos[3 * site], m->site_pos[3 * site + 1],
                          m->site_pos[3 * site + 2]);
  const Eigen::Quaterniond q(m->body_iquat[4 * b], m->body_iquat[4 * b + 1],
                             m->body_iquat[4 * b + 2], m->body_iquat[4 * b + 3]);
  const Eigen::Matrix3d r = q.toRotationMatrix();
  const Eigen::Vector3d d(m->body_inertia[3 * b], m->body_inertia[3 * b + 1],
                          m->body_inertia[3 * b + 2]);
  const double total = mass + kg;
  const Eigen::Vector3d com = (mass * c + kg * p) / total;
  auto shift = [](double k, const Eigen::Vector3d& v) {
    return Eigen::Matrix3d(k * (v.squaredNorm() * Eigen::Matrix3d::Identity() - v * v.transpose()));
  };
  const Eigen::Matrix3d inertia =
      r * d.asDiagonal() * r.transpose() + shift(mass, c - com) + shift(kg, p - com);
  const Eigen::SelfAdjointEigenSolver<Eigen::Matrix3d> eig(inertia);
  Eigen::Matrix3d axes = eig.eigenvectors();
  if (axes.determinant() < 0) axes.col(2) = -axes.col(2);
  const Eigen::Quaterniond iq(axes);
  m->body_mass[b] = total;
  for (int k = 0; k < 3; ++k) {
    m->body_ipos[3 * b + k] = com[k];
    m->body_inertia[3 * b + k] = eig.eigenvalues()[k];
  }
  m->body_iquat[4 * b] = iq.w();
  m->body_iquat[4 * b + 1] = iq.x();
  m->body_iquat[4 * b + 2] = iq.y();
  m->body_iquat[4 * b + 3] = iq.z();
}

Config FromVector(const Eigen::VectorXd& v, double factor) {
  Config c{};
  for (int j = 0; j < 7; ++j) c[j] = v[j] * factor;
  return c;
}

}  // namespace

ArmDynamics::~ArmDynamics() = default;

std::unique_ptr<ArmDynamics> ArmDynamics::Create(const Layout& layout, const ModelPaths& paths,
                                                 const std::string& arm, std::string* error) {
  std::unique_ptr<ArmDynamics> d(new ArmDynamics());
  d->layout_ = &layout;
  d->paths_ = paths;
  d->arm_ = arm;
  const ArmUse* use = nullptr;
  for (const ArmUse& a : layout.arms) {
    if (a.name == arm) use = &a;
  }
  if (use == nullptr) {
    if (error != nullptr) *error = "no arm \"" + arm + "\"";
    return nullptr;
  }
  // An arm on no track (a line's fixed arms, run 284) has six axes: the
  // seventh is held at zero with no motor (limit 1, demand 0).
  d->servo_inertia_ = use->move_servo_inertia;
  // The limits from the model with the arm's first tool.
  Model* m = d->Get(use->first_tool, "", error);
  if (m == nullptr) return nullptr;
  const mjModel& model = *m->model;
  for (int j = 0; j < 7; ++j) {
    d->limits_[j] = 0.0;
    if (m->dof[j] < 0) {
      d->limits_[j] = 1.0;
      continue;
    }
    for (int a = 0; a < model.nu; ++a) {
      if (model.actuator_trntype[a] != mjTRN_JOINT) continue;
      const int joint = model.actuator_trnid[2 * a];
      if (model.jnt_dofadr[joint] != m->dof[j]) continue;
      d->limits_[j] = model.actuator_forcerange[2 * a + 1] * std::abs(model.actuator_gear[6 * a]);
    }
    if (!(d->limits_[j] > 0.0)) {
      if (error != nullptr) *error = "arm " + arm + ": an axis has no motor with a force limit";
      return nullptr;
    }
  }
  return d;
}

ArmDynamics::Model* ArmDynamics::Get(const std::string& tool, const std::string& held,
                                     std::string* error) {
  const auto key = std::make_pair(tool, held);
  auto it = models_.find(key);
  if (it != models_.end()) return &it->second;
  LayoutState state;
  if (!layout_->pallets.empty()) state.pallet_modules = layout_->pallets[0].modules;
  state.physics_arm = arm_;
  state.carried_take = 0;
  state.tool[arm_] = tool;
  // A pin magazine has no body in the model: its mass is put at the tool's
  // working site below.
  const bool magazine = held == kMagazine;
  state.held[arm_] = magazine ? "" : held;
  std::string why;
  Model m;
  m.model = LoadLayoutModel(*layout_, state, paths_, &why);
  if (!m.model) {
    if (error != nullptr) *error = "the physics model: " + why;
    return nullptr;
  }
  m.model->opt.disableflags |= mjDSBL_CONSTRAINT | mjDSBL_CONTACT;
  m.data = MakeData(*m.model);
  mj_resetDataKeyframe(m.model.get(), m.data.get(), 0);
  const LayoutHandles h = FindHandles(*m.model, *layout_);
  bool found = false;
  for (const ArmHandle& a : h.arms) {
    if (a.name != arm_) continue;
    found = true;
    for (int j = 0; j < 6; ++j) {
      m.qpos[j] = a.qpos[j];
      m.dof[j] = a.dof[j];
    }
    m.qpos[6] = a.track_qpos;
    m.dof[6] = a.track_dof;
  }
  const ArmUse* use = FindArm(*layout_, arm_);
  if (!found || (m.qpos[6] < 0 && use != nullptr && use->track)) {
    if (error != nullptr) *error = "the physics model has no arm " + arm_ + " on a track";
    return nullptr;
  }
  // What implicitfast takes implicitly of each axis at the run's timestep:
  // its position servo's velocity gain (bias -kv qdot, times gear squared in
  // joint space) and its damping (task 264).
  const mjModel& mm = *m.model;
  for (int j = 0; j < 7; ++j) {
    double kv = 0.0;
    if (m.dof[j] < 0) {
      m.servo[j] = 0.0;
      continue;
    }
    for (int a = 0; a < mm.nu; ++a) {
      if (mm.actuator_trntype[a] != mjTRN_JOINT) continue;
      if (mm.jnt_dofadr[mm.actuator_trnid[2 * a]] != m.dof[j]) continue;
      const double gear = mm.actuator_gear[6 * a];
      kv += -mm.actuator_biasprm[mjNBIAS * a + 2] * gear * gear;
    }
    m.servo[j] = kServoTimestep * (kv + mm.dof_damping[m.dof[j]]);
  }
  if (magazine) {
    int site = -1;
    for (const ArmHandle& a : h.arms) {
      if (a.name != arm_) continue;
      const auto it = a.work_site.find(tool);
      if (it != a.work_site.end()) site = it->second;
    }
    if (site < 0) {
      if (error != nullptr) *error = "arm " + arm_ + ": no working site for " + tool;
      return nullptr;
    }
    AddPointMass(m.model.get(), site, kMagazineMass);
  }
  return &models_.emplace(key, std::move(m)).first->second;
}

bool ArmDynamics::Inverse(const std::string& tool, const std::string& held, const Config& q,
                          const Config& v, const Config& a, std::array<double, 7>* force,
                          std::string* error) {
  Model* m = Get(tool, held, error);
  if (m == nullptr) return false;
  const mjModel* model = m->model.get();
  mjData* d = m->data.get();
  mju_zero(d->qvel, model->nv);
  mju_zero(d->qacc, model->nv);
  for (int j = 0; j < 7; ++j) {
    if (m->dof[j] < 0) continue;  // No track.
    d->qpos[m->qpos[j]] = q[j];
    d->qvel[m->dof[j]] = v[j];
    d->qacc[m->dof[j]] = a[j];
  }
  mj_inverse(model, d);
  for (int j = 0; j < 7; ++j) (*force)[j] = m->dof[j] < 0 ? 0.0 : d->qfrc_inverse[m->dof[j]];
  AddServo(*m, a, force);
  return true;
}

bool ArmDynamics::Ratio(const std::string& tool, const std::string& held, const Config& q,
                        const Config& v, const Config& a, std::array<double, 7>* ratio,
                        std::string* error) {
  Model* m = Get(tool, held, error);
  if (m == nullptr) return false;
  const mjModel* model = m->model.get();
  mjData* d = m->data.get();
  mju_zero(d->qvel, model->nv);
  mju_zero(d->qacc, model->nv);
  for (int j = 0; j < 7; ++j) {
    if (m->dof[j] < 0) continue;  // No track.
    d->qpos[m->qpos[j]] = q[j];
    d->qvel[m->dof[j]] = v[j];
    d->qacc[m->dof[j]] = a[j];
  }
  mj_inverse(model, d);
  std::array<double, 7> force{};
  for (int j = 0; j < 7; ++j) force[j] = m->dof[j] < 0 ? 0.0 : d->qfrc_inverse[m->dof[j]];
  AddServo(*m, a, &force);
  for (int j = 0; j < 7; ++j) (*ratio)[j] = std::abs(force[j]) / limits_[j];
  return true;
}

void ArmDynamics::AddServo(const Model& m, const Config& a, std::array<double, 7>* force) const {
  if (!servo_inertia_) return;
  for (int j = 0; j < 7; ++j) (*force)[j] += m.servo[j] * a[j];
}

bool ArmDynamics::AlongMove(const Trajectory& trajectory, const std::string& tool, const std::string& held,
                            TorqueDemand* demand, std::string* error) {
  *demand = TorqueDemand{};
  const double total = trajectory.duration();
  const int n = std::max(1, static_cast<int>(std::ceil(total / kTorqueSampleS)));
  for (int i = 0; i <= n; ++i) {
    const double t = std::min(total, static_cast<double>(i) * kTorqueSampleS);
    const JointSample s = trajectory.At(t);
    std::array<double, 7> r{};
    if (!Ratio(tool, held, FromVector(s.position, 1.0), FromVector(s.velocity, 1.0),
               FromVector(s.acceleration, 1.0), &r, error)) {
      return false;
    }
    Widen(demand, r);
  }
  return true;
}

bool ArmDynamics::AlongSegment(const Segment& segment, const ArmMotion& motion,
                               const PlanFigures& f, TorqueDemand* demand, std::string* error) {
  *demand = TorqueDemand{};
  if (segment.path.empty()) return true;
  if (segment.kind == "move") {
    const std::optional<Trajectory> t = SegmentTrajectory(segment, motion, f);
    if (!t) {
      if (error != nullptr) *error = "a move that cannot be timed";
      return false;
    }
    return AlongMove(*t, segment.tool, segment.held, demand, error);
  }
  const Config zero{};
  if (segment.kind != "approach" && segment.kind != "retreat") {
    std::array<double, 7> r{};
    if (!Ratio(segment.tool, segment.held, segment.path.front(), zero, zero, &r, error)) {
      return false;
    }
    Widen(demand, r);
    return true;
  }
  // A leg: central differences of the plan's own law, as the physics run.
  const double h = kTorqueDifference;
  std::optional<LegSpline> spline;
  if (smooth_legs_) spline.emplace(segment.path);
  auto at = [&](double t) {
    return spline ? SmoothLegAt(segment, *spline, t) : ConfigAt(segment, motion, f, t);
  };
  const double span = segment.t1 - segment.t0;
  const int n = std::max(1, static_cast<int>(std::ceil(span / kTorqueSampleS)));
  for (int i = 0; i <= n; ++i) {
    const double t = segment.t0 + std::min(span, static_cast<double>(i) * kTorqueSampleS);
    const Config c0 = at(t - h);
    const Config c1 = at(t);
    const Config c2 = at(t + h);
    Config v{}, a{};
    for (int j = 0; j < 7; ++j) {
      v[j] = (c2[j] - c0[j]) / (2.0 * h);
      a[j] = (c2[j] - 2.0 * c1[j] + c0[j]) / (h * h);
    }
    std::array<double, 7> r{};
    if (!Ratio(segment.tool, segment.held, c1, v, a, &r, error)) return false;
    Widen(demand, r);
  }
  return true;
}

int LargestTorqueK(const std::function<std::optional<bool>(int, TorqueDemand*)>& holds,
                   TorqueDemand* demand) {
  int lo = kMinTorqueScaleK, hi = kTorqueScaleSteps;
  TorqueDemand d;
  std::optional<bool> ok = holds(hi, &d);
  if (!ok) return -1;
  if (*ok) {
    *demand = d;
    return hi;
  }
  TorqueDemand low;
  ok = holds(lo, &low);
  if (!ok) return -1;
  *demand = low;
  if (!*ok) return 0;
  while (hi - lo > 1) {  // lo holds, hi does not.
    const int mid = (lo + hi) / 2;
    ok = holds(mid, &d);
    if (!ok) return -1;
    if (*ok) {
      lo = mid;
      *demand = d;
    } else {
      hi = mid;
    }
  }
  return lo;
}

namespace {

double ScaleOf(int k) { return k / static_cast<double>(kTorqueScaleSteps); }

bool Found(int k, const TorqueDemand& demand, double* scale, std::string* error) {
  if (k > 0) {
    *scale = ScaleOf(k);
    return true;
  }
  if (k == 0 && error != nullptr) {
    *error = "asks " + std::to_string(demand.Worst()) + " of axis " +
             std::to_string(demand.WorstAxis() + 1) + "'s limit even at speed scale " +
             std::to_string(ScaleOf(kMinTorqueScaleK));
  }
  return false;
}

}  // namespace

bool ArmDynamics::LargestScale(const std::vector<Config>& path, const std::string& tool,
                               const std::string& held, const ArmMotion& motion,
                               const PlanFigures& f, double limit, double* scale,
                               TorqueDemand* demand, std::string* error) {
  const int k = LargestTorqueK(
      [&](int k, TorqueDemand* d) -> std::optional<bool> {
        const std::optional<Trajectory> t = MoveTrajectory(path, ScaledMotion(motion, ScaleOf(k)), f);
        if (!t) {
          if (error != nullptr) *error = "a move that cannot be timed";
          return std::nullopt;
        }
        if (!AlongMove(*t, tool, held, d, error)) return std::nullopt;
        return d->Worst() <= limit;
      },
      demand);
  return Found(k, *demand, scale, error);
}

namespace {

const ArmUse* UseOf(const Layout& layout, const std::string& arm) {
  for (const ArmUse& a : layout.arms) {
    if (a.name == arm) return &a;
  }
  return nullptr;
}

// A pair arm's limit and time-optimal fraction while it holds one module off
// the flange's axis (off_axis_torque_limit, task 385): the lower of each.
void OffAxis(const ArmUse* use, const std::string& held, double* limit, double* optimal) {
  if (use == nullptr || !(use->off_axis_torque_limit > 0.0) || !HoldsOffAxis(*use, held)) return;
  *limit = std::min(*limit, use->off_axis_torque_limit);
  if (*optimal > 0.0) *optimal = std::min(*optimal, use->off_axis_torque_limit);
}

}  // namespace

ArmDynamics* MoveTorqueTimer::Of(const std::string& arm, double* limit, std::string* error) {
  const ArmUse* use = nullptr;
  for (const ArmUse& a : layout_.arms) {
    if (a.name == arm) use = &a;
  }
  if (use == nullptr || !(use->move_torque_limit > 0.0)) return nullptr;
  *limit = use->move_torque_limit;
  auto it = dynamics_.find(arm);
  if (it == dynamics_.end()) {
    std::unique_ptr<ArmDynamics> d = ArmDynamics::Create(layout_, paths_, arm, error);
    if (!d) {
      if (error != nullptr && error->empty()) *error = "no torque model";
      return nullptr;
    }
    it = dynamics_.emplace(arm, std::move(d)).first;
  }
  return it->second.get();
}

bool MoveTorqueTimer::Time(const std::string& arm, const std::vector<Config>& path,
                           const std::string& tool, const std::string& held,
                           const ArmMotion& motion, const PlanFigures& f, double* scale,
                           double* duration, std::string* error,
                           std::vector<double>* path_speed) {
  double limit = 0.0;
  std::string why;
  ArmDynamics* dynamics = Of(arm, &limit, &why);
  if (dynamics == nullptr) {
    if (error != nullptr) *error = why;
    return why.empty();
  }
  if (!(MoveDuration(path, motion, f) > 0.0)) return true;  // Stands still, or the planner's fault.
  double optimal = UseOf(layout_, arm)->move_time_optimal;
  OffAxis(UseOf(layout_, arm), held, &limit, &optimal);
  if (optimal > 0.0 && path_speed != nullptr) {
    std::string not_optimal;
    if (ToppTime(*dynamics, path, tool, held, motion, f, optimal, path_speed, duration, &not_optimal)) {
      *scale = 1.0;
      return true;
    }
    // Where it cannot (a lowered limit leaves gravity over it), one scale as below.
    path_speed->clear();
  }
  TorqueDemand demand;
  if (!dynamics->LargestScale(path, tool, held, motion, f, limit, scale, &demand, error)) {
    return false;
  }
  *duration = MoveDuration(path, ScaledMotion(motion, *scale), f);
  if (*duration < 0.0) {
    if (error != nullptr) *error = "a move that cannot be timed";
    return false;
  }
  return true;
}

bool MoveTorqueTimer::Leg(const std::string& arm, const std::vector<Config>& path,
                          double length_m, bool retreat, const std::string& tool,
                          const std::string& held, const ArmMotion& motion,
                          const PlanFigures& f, double* scale, double* duration,
                          std::string* error, std::vector<double>* path_speed) {
  if (path_speed != nullptr) path_speed->clear();
  double limit = 0.0;
  std::string why;
  ArmDynamics* dynamics = Of(arm, &limit, &why);
  if (dynamics == nullptr) {
    if (error != nullptr) *error = why;
    return why.empty();
  }
  auto law = [&](double s) {
    const ArmMotion m = ScaledMotion(motion, s);
    return retreat ? RetreatDuration(path, length_m, m, f) : LegDuration(path, length_m, m, f);
  };
  if (!(law(1.0) > 0.0)) return true;  // A leg of no length, or the planner's fault.
  double optimal = UseOf(layout_, arm)->leg_time_optimal;
  OffAxis(UseOf(layout_, arm), held, &limit, &optimal);
  Segment leg;
  leg.kind = retreat ? "retreat" : "approach";
  leg.tool = tool;
  leg.held = held;
  leg.path = path;
  TorqueDemand demand;
  const int k = LargestTorqueK(
      [&](int k, TorqueDemand* d) -> std::optional<bool> {
        leg.t1 = law(ScaleOf(k));
        if (!dynamics->AlongSegment(leg, motion, f, d, error)) return std::nullopt;
        return d->Worst() <= limit;
      },
      &demand);
  if (!Found(k, demand, scale, error)) return false;
  *duration = law(*scale);
  if (optimal > 0.0 && path_speed != nullptr) {
    std::vector<double> speeds;
    double topp = 0.0;
    std::string not_optimal;
    if (LegToppTime(*dynamics, path, length_m, retreat ? f.retreat_speed : f.leg_speed,
                    retreat ? f.retreat_accel : f.leg_accel, retreat, tool, held, motion, f,
                    optimal, &speeds, &topp, &not_optimal) &&
        topp < *duration) {
      *scale = 1.0;
      *duration = topp;
      *path_speed = std::move(speeds);
    }
  }
  return true;
}

}  // namespace cell::layout
