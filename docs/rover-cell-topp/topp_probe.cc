// topp_probe (task 241): the inverse dynamics of an arm's planned move paths,
// for a time-optimal re-timing of the same paths (topp.py), its check, and its
// play in MuJoCo. Built by build_probe.sh (no BUILD file is committed: the
// layout targets are private to layout/), run from the repository root.
//
//   topp_probe dump  <name> <arm> <bay> > dump.json
//   topp_probe check <name> <arm> <bay> <profiles.txt>
//   topp_probe play  <name> <arm> <bay> <profiles.txt> <move>...
//
// dump: for every `move` segment of <arm> in bay <bay> of the committed plan
//   rover_cell/plans/<name>.json: the path the plan plays (the planned
//   Trajectory at the move's own speed scale, layout/layout_torque.h's
//   MoveTrajectory) cut at its interior stops into rest-to-rest pieces, each
//   on a grid of arc length s (joint space, track in m, as arm/path_timing.h).
//   At each grid point q'(s) and the signed inverse dynamics split as
//   tau = A s.. + B s.^2 + D s. + C (A = M q', B = M q'' + C(q, q') q',
//   D = damping q', C = gravity), from mj_inverse on the torque gate's model
//   (layout/layout_torque.cc, ArmDynamics: physics state, held part rigid on
//   the tool, a pin magazine as a point mass at the tool's working site).
// check: plays each profile (lines "move I piece K" then "s x" pairs, x = s.^2)
//   every 1 ms and prints its duration and the peak |tau| / limit per axis by
//   ArmDynamics::Ratio itself, and the peak joint speed over the catalogue's.
// play: runs move I in MuJoCo with the physics harness's servo (ArmFollower,
//   lag compensation and model feedforward; the track servo as
//   physics/physics_arm.cc drives it), once at the plan's timing and once at
//   the profile's, and prints the peak actuator force / limit per axis, the
//   joint tracking error and the tool point's distance from the planned path.
// Exit 0 done, 1 a fault, 2 usage.

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Eigenvalues>
#include <Eigen/Geometry>
#include <mujoco/mujoco.h>

#include "arm/arm.h"
#include "arm/arm_follower.h"
#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"

namespace {

using cell::Arm;
using cell::ArmFollower;
using cell::ArmNames;
using cell::DataPtr;
using cell::JointSample;
using cell::ModelPtr;
using cell::TimedPath;
using cell::Trajectory;
using namespace cell::layout;
using Vec7 = Eigen::Matrix<double, 7, 1>;

constexpr double kTableDt = 2e-4;  // s of planned time between arc-length samples.
constexpr double kGridDs = 0.001;  // arc length between grid points.
constexpr int kMinGrid = 60;

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

Vec7 Head7(const Eigen::VectorXd& v) {
  Vec7 r;
  for (int j = 0; j < 7; ++j) r[j] = v[j];
  return r;
}

Config ToConfig(const Vec7& v) {
  Config c{};
  for (int j = 0; j < 7; ++j) c[j] = v[j];
  return c;
}

// The planned path of one move by arc length: s <-> planned time.
struct ArcPath {
  Trajectory traj;
  std::vector<double> t, s;
  std::vector<std::pair<double, double>> pieces;  // [s0, s1], rest to rest.

  explicit ArcPath(Trajectory tr) : traj(std::move(tr)) {
    const double total = traj.duration();
    const int n = std::max(2, static_cast<int>(std::ceil(total / kTableDt)));
    std::vector<double> speed;
    for (int i = 0; i <= n; ++i) {
      const double ti = total * i / n;
      t.push_back(ti);
      speed.push_back(traj.At(ti).velocity.norm());
      s.push_back(i == 0 ? 0.0 : s.back() + 0.5 * (speed[i] + speed[i - 1]) * (ti - t[i - 1]));
    }
    // Interior stops: local minima of the speed below 1e-6 (the trajectory
    // comes to rest at a corner it does not blend).
    double start = 0.0;
    for (int i = 1; i < n; ++i) {
      if (speed[i] < 1e-6 && speed[i] <= speed[i - 1] && speed[i] <= speed[i + 1] &&
          s[i] - start > 1e-6) {
        pieces.emplace_back(start, s[i]);
        start = s[i];
      }
    }
    if (s.back() - start > 1e-9) pieces.emplace_back(start, s.back());
  }

  double TimeAt(double si) const {
    const auto it = std::lower_bound(s.begin(), s.end(), si);
    if (it == s.begin()) return t.front();
    if (it == s.end()) return t.back();
    const size_t k = it - s.begin();
    const double f = (si - s[k - 1]) / std::max(1e-15, s[k] - s[k - 1]);
    return t[k - 1] + f * (t[k] - t[k - 1]);
  }

  // q, q' and q'' by arc length at s, inside piece [lo, hi].
  void At(double si, double lo, double hi, Vec7* q, Vec7* dq, Vec7* ddq) const {
    const JointSample js = traj.At(TimeAt(si));
    *q = Head7(js.position);
    const Vec7 v = Head7(js.velocity), a = Head7(js.acceleration);
    const double sp = v.norm();
    if (sp > 1e-3) {
      *dq = v / sp;
      *ddq = (a - *dq * dq->dot(a)) / (sp * sp);
      return;
    }
    // Near rest: differences of the path itself, inside the piece.
    const double h = 2e-3;
    const double c = std::clamp(si, lo + h, hi - h);
    const Vec7 qm = Head7(traj.At(TimeAt(c - h)).position);
    const Vec7 q0 = Head7(traj.At(TimeAt(c)).position);
    const Vec7 qp = Head7(traj.At(TimeAt(c + h)).position);
    *dq = (qp - qm) / (2 * h);
    if (dq->norm() > 1e-9) *dq /= dq->norm();
    *ddq = (qp - 2 * q0 + qm) / (h * h);
  }
};

// The torque gate's model for one tool and held part (ArmDynamics::Get's).
struct Dyn {
  ModelPtr model;
  DataPtr data;
  std::array<int, 7> qpos{}, dof{};
};

void AddPointMass(mjModel* m, int site, double kg) {  // layout_torque.cc's, unchanged in effect.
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

struct Probe {
  Layout layout;
  Plan plan;
  ModelPaths paths;
  std::unique_ptr<LayoutScene> scene;
  std::string arm;
  int bay = 0;
  ArmMotion motion;
  std::unique_ptr<ArmDynamics> dynamics;
  std::map<std::pair<std::string, std::string>, Dyn> dyns;
  std::vector<const Segment*> moves;

  Dyn* Get(const std::string& tool, const std::string& held, bool constraints) {
    const auto key = std::make_pair(tool + (constraints ? "+" : ""), held);
    auto it = dyns.find(key);
    if (it != dyns.end()) return &it->second;
    LayoutState state;
    if (!layout.pallets.empty()) state.pallet_modules = layout.pallets[0].modules;
    state.physics_arm = arm;
    state.carried_take = 0;
    state.tool[arm] = tool;
    const bool magazine = held == "pin magazine";
    state.held[arm] = magazine ? "" : held;
    std::string why;
    Dyn d;
    d.model = LoadLayoutModel(layout, state, paths, &why);
    if (!d.model) {
      std::fprintf(stderr, "model: %s\n", why.c_str());
      std::exit(1);
    }
    if (!constraints) d.model->opt.disableflags |= mjDSBL_CONSTRAINT | mjDSBL_CONTACT;
    d.data = cell::MakeData(*d.model);
    mj_resetDataKeyframe(d.model.get(), d.data.get(), 0);
    const LayoutHandles h = FindHandles(*d.model, layout);
    for (const ArmHandle& a : h.arms) {
      if (a.name != arm) continue;
      for (int j = 0; j < 6; ++j) {
        d.qpos[j] = a.qpos[j];
        d.dof[j] = a.dof[j];
      }
      d.qpos[6] = a.track_qpos;
      d.dof[6] = a.track_dof;
      if (magazine) AddPointMass(d.model.get(), a.work_site.at(tool), 0.5);
    }
    return &dyns.emplace(key, std::move(d)).first->second;
  }

  Vec7 Inverse(Dyn* d, const Vec7& q, const Vec7& v, const Vec7& a) {
    mjData* x = d->data.get();
    mju_zero(x->qvel, d->model->nv);
    mju_zero(x->qacc, d->model->nv);
    for (int j = 0; j < 7; ++j) {
      x->qpos[d->qpos[j]] = q[j];
      x->qvel[d->dof[j]] = v[j];
      x->qacc[d->dof[j]] = a[j];
    }
    mj_inverse(d->model.get(), x);
    Vec7 r;
    for (int j = 0; j < 7; ++j) r[j] = x->qfrc_inverse[d->dof[j]];
    return r;
  }

  ArcPath PathOf(const Segment& s) const {
    std::optional<Trajectory> t = MoveTrajectory(s.path, SegmentMotion(motion, s), plan.figures);
    if (!t) {
      std::fprintf(stderr, "step %d: a move that cannot be timed\n", s.step);
      std::exit(1);
    }
    return ArcPath(std::move(*t));
  }
};

std::unique_ptr<Probe> Load(const std::string& name, const std::string& arm, int bay) {
  auto p = std::make_unique<Probe>();
  std::string error;
  std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "%s\n", error.c_str());
    std::exit(1);
  }
  p->layout = *layout;
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  std::ifstream in(plan_path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  if (!plan) {
    std::fprintf(stderr, "%s: %s\n", plan_path.c_str(), error.c_str());
    std::exit(1);
  }
  p->plan = *plan;
  p->paths = ModelPaths::FromEnvironment();
  p->scene = LayoutScene::Load(p->layout, p->paths, p->plan.figures.joint_margin_deg, &error);
  if (!p->scene) {
    std::fprintf(stderr, "%s\n", error.c_str());
    std::exit(1);
  }
  p->arm = arm;
  p->bay = bay;
  p->motion = MotionOf(*p->scene, p->scene->ArmIndex(arm), p->plan.figures);
  p->dynamics = ArmDynamics::Create(p->layout, p->paths, arm, &error);
  if (!p->dynamics) {
    std::fprintf(stderr, "%s\n", error.c_str());
    std::exit(1);
  }
  std::map<int, int> bay_of;
  for (const StepTime& s : p->plan.steps) bay_of[s.number] = s.bay;
  for (const ArmPlan& ap : p->plan.arms) {
    if (ap.name != arm) continue;
    for (const Segment& s : ap.segments) {
      if (s.kind == "move" && !s.path.empty() && bay_of[s.step] == bay) p->moves.push_back(&s);
    }
  }
  return p;
}

void PrintVec(const char* key, const Vec7& v, bool comma = true) {
  std::printf("\"%s\":[%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g]%s", key, v[0], v[1], v[2], v[3], v[4],
              v[5], v[6], comma ? "," : "");
}

int Dump(Probe& p) {
  Vec7 limit, vel;
  for (int j = 0; j < 7; ++j) {
    limit[j] = p.dynamics->limits()[j];
    vel[j] = p.motion.limits.velocity[j];
  }
  std::printf("{\"arm\":\"%s\",\"bay\":%d,", p.arm.c_str(), p.bay);
  PrintVec("limit", limit);
  PrintVec("velocity", vel);
  std::printf("\n\"moves\":[\n");
  for (size_t m = 0; m < p.moves.size(); ++m) {
    const Segment& s = *p.moves[m];
    // The joint-speed floor of the polyline (run 237's reader): each leg at
    // the slowest joint's top speed.
    double floor_s = 0.0;
    for (size_t k = 1; k < s.path.size(); ++k) {
      double leg = 0.0;
      for (int j = 0; j < 7; ++j) leg = std::max(leg, std::abs(s.path[k][j] - s.path[k - 1][j]) / vel[j]);
      floor_s += leg;
    }
    const ArcPath path = p.PathOf(s);
    std::printf("{\"step\":%d,\"from\":\"%s\",\"to\":\"%s\",\"tool\":\"%s\",\"held\":\"%s\","
                "\"scale\":%.4f,\"planned_s\":%.6f,\"span_s\":%.6f,\"traj_s\":%.6f,"
                "\"floor_s\":%.6f,\"waypoints\":%zu,\"pieces\":[\n",
                s.step, s.from.c_str(), s.to.c_str(), s.tool.c_str(), s.held.c_str(),
                s.speed_scale, s.planned_s, s.t1 - s.t0, path.traj.duration(), floor_s,
                s.path.size());
    Dyn* d = p.Get(s.tool, s.held, false);
    for (size_t k = 0; k < path.pieces.size(); ++k) {
      const auto [lo, hi] = path.pieces[k];
      const int n = std::max(kMinGrid, static_cast<int>(std::ceil((hi - lo) / kGridDs)));
      std::printf("{\"s0\":%.9g,\"s1\":%.9g,\"n\":%d,\"rows\":[\n", lo, hi, n);
      for (int i = 0; i <= n; ++i) {
        const double si = lo + (hi - lo) * i / n;
        Vec7 q, dq, ddq;
        path.At(si, lo, hi, &q, &dq, &ddq);
        const Vec7 zero = Vec7::Zero();
        const Vec7 c = p.Inverse(d, q, zero, zero);
        const Vec7 a = p.Inverse(d, q, zero, dq) - c;
        const Vec7 r1 = p.Inverse(d, q, dq, zero) - c;
        const Vec7 r2 = p.Inverse(d, q, 2 * dq, zero) - c;
        const Vec7 quad = (r2 - 2 * r1) / 2;
        const Vec7 b = p.Inverse(d, q, zero, ddq) - c + quad;
        std::printf("{\"s\":%.9g,", si);
        PrintVec("dq", dq);
        PrintVec("A", a);
        PrintVec("B", b);
        PrintVec("D", r1 - quad);
        PrintVec("C", c, false);
        std::printf("}%s\n", i < n ? "," : "");
      }
      std::printf("]}%s\n", k + 1 < path.pieces.size() ? "," : "");
    }
    std::printf("]}%s\n", m + 1 < p.moves.size() ? "," : "");
  }
  std::printf("]}\n");
  return 0;
}

// A re-timing of a piece: s and x = s.^2 on its grid.
struct Profile {
  std::vector<double> s, x;
  double Duration() const {
    double t = 0.0;
    for (size_t i = 1; i < s.size(); ++i) {
      t += 2 * (s[i] - s[i - 1]) / std::max(1e-12, std::sqrt(x[i]) + std::sqrt(x[i - 1]));
    }
    return t;
  }
  // s, s. and s.. at time tau; constant s.. on each interval.
  void At(double tau, double* si, double* sd, double* sdd) const {
    double t = 0.0;
    for (size_t i = 1; i < s.size(); ++i) {
      const double ds = s[i] - s[i - 1];
      const double v0 = std::sqrt(x[i - 1]), v1 = std::sqrt(x[i]);
      const double dt = 2 * ds / std::max(1e-12, v0 + v1);
      if (tau <= t + dt || i + 1 == s.size()) {
        const double u = (x[i] - x[i - 1]) / (2 * ds);
        const double r = std::clamp(tau - t, 0.0, dt);
        *sd = v0 + u * r;
        *si = std::min(s[i], s[i - 1] + v0 * r + 0.5 * u * r * r);
        *sdd = u;
        return;
      }
      t += dt;
    }
    *si = s.back();
    *sd = 0.0;
    *sdd = 0.0;
  }
};

std::map<std::pair<int, int>, Profile> ReadProfiles(const std::string& file) {
  std::map<std::pair<int, int>, Profile> out;
  std::ifstream in(file);
  std::string line;
  Profile* cur = nullptr;
  while (std::getline(in, line)) {
    std::istringstream ls(line);
    std::string w;
    ls >> w;
    if (w == "move") {
      int m = 0, k = 0;
      std::string piece;
      ls >> m >> piece >> k;
      cur = &out[{m, k}];
    } else if (cur != nullptr && !w.empty()) {
      double x = 0.0;
      ls >> x;
      cur->s.push_back(std::stod(w));
      cur->x.push_back(std::max(0.0, x));
    }
  }
  return out;
}

// The re-timed reference of one move: its pieces one after another.
struct Retimed {
  const ArcPath* path;
  std::vector<const Profile*> pieces;
  std::vector<double> starts;  // time each piece starts
  double total = 0.0;

  Retimed(const ArcPath* p, const std::map<std::pair<int, int>, Profile>& all, int move) : path(p) {
    for (size_t k = 0; k < p->pieces.size(); ++k) {
      const auto it = all.find({move, static_cast<int>(k)});
      if (it == all.end()) {
        std::fprintf(stderr, "no profile for move %d piece %zu\n", move, k);
        std::exit(1);
      }
      starts.push_back(total);
      pieces.push_back(&it->second);
      total += it->second.Duration();
    }
  }
  void At(double t, Vec7* q, Vec7* v, Vec7* a) const {
    size_t k = 0;
    while (k + 1 < pieces.size() && t >= starts[k + 1]) ++k;
    double si = 0.0, sd = 0.0, sdd = 0.0;
    pieces[k]->At(t - starts[k], &si, &sd, &sdd);
    Vec7 dq, ddq;
    path->At(si, path->pieces[k].first, path->pieces[k].second, q, &dq, &ddq);
    *v = dq * sd;
    *a = dq * sdd + ddq * sd * sd;
  }
};

int Check(Probe& p, const std::string& file) {
  const auto all = ReadProfiles(file);
  std::printf("move step  planned_s  topp_s  | peak |tau|/limit j1..j6 track | worst | v/vmax\n");
  for (size_t m = 0; m < p.moves.size(); ++m) {
    const Segment& s = *p.moves[m];
    const ArcPath path = p.PathOf(s);
    const Retimed r(&path, all, static_cast<int>(m));
    Vec7 peak = Vec7::Zero();
    double vpeak = 0.0;
    const int n = std::max(1, static_cast<int>(std::ceil(r.total / 1e-3)));
    std::string error;
    for (int i = 0; i <= n; ++i) {
      Vec7 q, v, a;
      r.At(r.total * i / n, &q, &v, &a);
      std::array<double, 7> ratio{};
      if (!p.dynamics->Ratio(s.tool, s.held, ToConfig(q), ToConfig(v), ToConfig(a), &ratio, &error)) {
        std::fprintf(stderr, "%s\n", error.c_str());
        return 1;
      }
      for (int j = 0; j < 7; ++j) {
        peak[j] = std::max(peak[j], ratio[j]);
        vpeak = std::max(vpeak, std::abs(v[j]) / p.motion.limits.velocity[j]);
      }
    }
    int worst = 0;
    peak.maxCoeff(&worst);
    std::printf("%4zu %4d %9.3f %8.3f | %5.3f %5.3f %5.3f %5.3f %5.3f %5.3f %5.3f | %5.3f %s | %5.3f\n",
                m, s.step, s.planned_s, r.total, peak[0], peak[1], peak[2], peak[3], peak[4],
                peak[5], peak[6], peak[worst], worst == 6 ? "tr" : ("j" + std::to_string(worst + 1)).c_str(),
                vpeak);
  }
  return 0;
}

// One move in MuJoCo, following `ref` (q, v, a of seven axes at time t).
template <typename Ref>
void Play(Probe& p, const Segment& s, double duration, const Ref& ref, const ArcPath& path,
          const char* label) {
  Dyn* d = p.Get(s.tool, s.held, true);
  mjModel* m = d->model.get();
  for (int g = 0; g < m->ngeom; ++g) {  // Nothing touches anything (physics_arm.cc).
    m->geom_contype[g] = 0;
    m->geom_conaffinity[g] = 0;
  }
  m->opt.timestep = 5e-4;
  const std::string prefix = p.arm + "_";
  const std::optional<Arm> farm = cell::FindArm(*m, ArmNames{prefix, prefix + "tool_mount", prefix + "work_" + s.tool});
  const int track_motor = mj_name2id(m, mjOBJ_ACTUATOR, (prefix + "track_motor").c_str());
  if (!farm || track_motor < 0) {
    std::fprintf(stderr, "no arm or track motor in the model\n");
    std::exit(1);
  }
  const double kp = m->actuator_gainprm[mjNGAIN * track_motor];
  const double track_lag = (-m->actuator_biasprm[mjNBIAS * track_motor + 2] + m->dof_damping[d->dof[6]]) / kp;
  Vec7 limit;
  for (int j = 0; j < 6; ++j) limit[j] = farm->torque_limit[j];
  limit[6] = m->actuator_forcerange[2 * track_motor + 1];
  DataPtr data = cell::MakeData(*m);
  DataPtr look = cell::MakeData(*m);
  mj_resetDataKeyframe(m, data.get(), 0);
  mj_resetDataKeyframe(m, look.get(), 0);
  Vec7 q, v, a;
  ref(0.0, &q, &v, &a);
  for (int j = 0; j < 7; ++j) data->qpos[d->qpos[j]] = q[j];
  for (int j = 0; j < 6; ++j) data->ctrl[farm->motor[j]] = q[j];
  data->ctrl[track_motor] = q[6];
  mj_forward(m, data.get());
  // The planned path of the tool point, for the distance from it.
  const int site = farm->tip_site;
  std::vector<Eigen::Vector3d> planned;
  for (double si = 0.0; si <= path.s.back(); si += 5e-4) {
    Vec7 pq, pd, pdd;
    path.At(si, 0.0, path.s.back(), &pq, &pd, &pdd);
    for (int j = 0; j < 7; ++j) look->qpos[d->qpos[j]] = pq[j];
    mj_kinematics(m, look.get());
    planned.emplace_back(look->site_xpos[3 * site], look->site_xpos[3 * site + 1], look->site_xpos[3 * site + 2]);
  }
  ArmFollower follower(*farm);
  follower.Hold(*data);
  TimedPath tp;
  tp.seconds = duration;
  tp.at = [&](double t) {
    Vec7 rq, rv, ra;
    ref(std::clamp(t, 0.0, duration), &rq, &rv, &ra);
    JointSample js;
    js.position = rq.head(6);
    js.velocity = rv.head(6);
    js.acceleration = ra.head(6);
    js.jerk = Eigen::VectorXd::Zero(6);
    return js;
  };
  std::string why;
  if (!follower.Follow(tp, *data, &why)) {
    std::fprintf(stderr, "the follower refused: %s\n", why.c_str());
    std::exit(1);
  }
  Vec7 peak = Vec7::Zero();
  double joint_err = 0.0, path_err = 0.0, ref_err = 0.0;
  Eigen::VectorXd acc, frc;
  const long ticks = std::lround((duration + 0.5) / m->opt.timestep);
  for (long k = 0; k < ticks; ++k) {
    const double t = k * m->opt.timestep;
    const bool moving = t <= duration;
    ref(std::min(t, duration), &q, &v, &a);
    if (!moving) {
      v.setZero();
      a.setZero();
    }
    acc.setZero(m->nv);
    frc.setZero(m->nv);
    for (int j = 0; j < 7; ++j) acc[d->dof[j]] = a[j];
    mj_mulM(m, data.get(), frc.data(), acc.data());
    data->ctrl[track_motor] = q[6] + track_lag * v[6] + (frc[d->dof[6]] + data->qfrc_bias[d->dof[6]]) / kp;
    follower.SetCarrier({{d->dof[6], a[6]}});
    follower.Update(*m, data.get());
    mj_step(m, data.get());
    for (int j = 0; j < 6; ++j) {
      peak[j] = std::max(peak[j], std::abs(data->actuator_force[farm->motor[j]]) / limit[j]);
    }
    peak[6] = std::max(peak[6], std::abs(data->actuator_force[track_motor]) / limit[6]);
    joint_err = std::max(joint_err, follower.TrackingError(*data).cwiseAbs().maxCoeff());
    if (k % 20 == 0) {
      mj_kinematics(m, data.get());
      const Eigen::Vector3d tip(data->site_xpos[3 * site], data->site_xpos[3 * site + 1], data->site_xpos[3 * site + 2]);
      double best = 1e9;
      for (const Eigen::Vector3d& x : planned) best = std::min(best, (x - tip).norm());
      path_err = std::max(path_err, best);
      ref(std::min(t + m->opt.timestep, duration), &q, &v, &a);
      for (int j = 0; j < 7; ++j) look->qpos[d->qpos[j]] = q[j];
      mj_kinematics(m, look.get());
      const Eigen::Vector3d want(look->site_xpos[3 * site], look->site_xpos[3 * site + 1], look->site_xpos[3 * site + 2]);
      ref_err = std::max(ref_err, (want - tip).norm());
    }
  }
  int worst = 0;
  peak.maxCoeff(&worst);
  std::printf("step %d %-5s %7.3f s | %5.3f %5.3f %5.3f %5.3f %5.3f %5.3f %5.3f | %5.3f %s | joint err %.2f mrad | "
              "tool from planned path %.2f mm | from reference %.2f mm\n",
              s.step, label, duration, peak[0], peak[1], peak[2], peak[3], peak[4], peak[5], peak[6],
              peak[worst], worst == 6 ? "tr" : ("j" + std::to_string(worst + 1)).c_str(),
              joint_err * 1e3, path_err * 1e3, ref_err * 1e3);
}

int PlayMoves(Probe& p, const std::string& file, const std::vector<int>& which) {
  const auto all = ReadProfiles(file);
  std::printf("physics: peak |actuator force| / limit j1..j6 track (0.5 s hold after)\n");
  for (int m : which) {
    const Segment& s = *p.moves.at(m);
    const ArcPath path = p.PathOf(s);
    Play(p, s, path.traj.duration(),
         [&](double t, Vec7* q, Vec7* v, Vec7* a) {
           const JointSample js = path.traj.At(t);
           *q = Head7(js.position);
           *v = Head7(js.velocity);
           *a = Head7(js.acceleration);
         },
         path, "plan");
    const Retimed r(&path, all, m);
    Play(p, s, r.total, [&](double t, Vec7* q, Vec7* v, Vec7* a) { r.At(t, q, v, a); }, path, "topp");
  }
  return 0;
}

int Usage() {
  std::fprintf(stderr,
               "usage: topp_probe dump|check|play <name> <arm> <bay> [profiles.txt] [move...]\n");
  return 2;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 5) return Usage();
  const std::string mode = argv[1];
  std::unique_ptr<Probe> p = Load(argv[2], argv[3], std::atoi(argv[4]));
  if (mode == "dump") return Dump(*p);
  if (mode == "check" && argc == 6) return Check(*p, argv[5]);
  if (mode == "play" && argc >= 7) {
    std::vector<int> which;
    for (int i = 6; i < argc; ++i) which.push_back(std::atoi(argv[i]));
    return PlayMoves(*p, argv[5], which);
  }
  return Usage();
}
