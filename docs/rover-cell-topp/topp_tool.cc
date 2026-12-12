// topp_tool (task 238): what the planner's moves could take on their own paths
// under the same torque limits, and what physics makes of that timing.
//
//   topp_tool dump <name> <arm> [--bay N|--all] [--plan PATH] > moves.json
//   topp_tool play <name> <arm> <profiles.json> [--plan PATH] > play.json
//
// dump: for each move segment of <arm> in bay N (default 0; --all: every
// bay), the move's path exactly as the plan's Trajectory builds it
// (layout/layout_torque.h, MoveTrajectory at the segment's own speed scale:
// its straight pieces and smoothstep blends, arm/path_timing.h), cut into
// parts at the corners it stops at, and on a grid of each part's path
// position s the joint path's derivative q'(s) and the coefficients of the
// inverse dynamics along it (layout/layout_torque.h's model: the arm's
// links, armature and damping of its model file, its track, the tool and
// the held part rigid at the working point, constraints and contacts off):
//   tau(s, sd, sdd) = a sdd + b sd^2 + d sd + c   (seven axes, N m / N),
// a = M q', b = M q'' + Coriolis(q'), d = damping q', c = gravity, read from
// mj_inverse at three states. Also the planned timing's peak |tau| / limit
// per axis (every 5 ms, as ArmDynamics::AlongMove), the motors' limits
// (forcerange x gear) and the arm's datasheet speeds (MotionOf at speed 1).
//
// play: profiles.json (docs/rover-cell-topp/topp.py --profiles) holds, per
// step, each part's grid s and x = sd^2 (TOPP's solution, sdd constant in
// each interval). For each such move, three runs of its reference
// q(s(t)), q' sd, q' sdd + q'' sd^2: inverse dynamics every 1 ms (the
// gate's reading of the new timing); physics at the vendor limits; physics
// with every motor's force range x4 (task 228's lifted reading: the
// unclipped demand). And the same two physics runs on the plan's own timing,
// for calibration. Physics is physics/physics_arm.cc's harness reduced to
// one arm in free space: the model's position servos through ArmFollower
// (lag compensation, model feedforward, the track as PhysicsRun drives it),
// 0.5 ms steps, 1 s hold at the start, no contacts; the held part is rigid
// on the tool (the physics run welds a free module: see the README).
// Exit 0 printed, 1 a fault, 2 usage.

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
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
#include <nlohmann/json.hpp>

#include "arm/arm.h"
#include "arm/arm_follower.h"
#include "arm/path_timing.h"
#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"

namespace {

using namespace cell;
using namespace cell::layout;
using Json = nlohmann::json;
using Vec = Eigen::VectorXd;

constexpr char kMagazine[] = "pin magazine";
constexpr double kMagazineMass = 0.5;  // kg, as layout/layout_torque.cc
constexpr double kLineStep = 0.002;    // grid step on a straight piece (rad, m)
constexpr int kBlendIntervals = 32;    // grid intervals in a blend
constexpr double kTimestep = 0.0005;   // s, physics/physics_run.h
constexpr double kHoldS = 1.0;         // s, physics/physics_run.h
constexpr double kTailS = 0.5;         // s after the move's end
constexpr double kSampleS = 0.01;      // s, frame and path error samples
constexpr double kLift = 4.0;          // task 228's lifted force ranges

int Usage() {
  std::fprintf(stderr,
               "usage: topp_tool dump <name> <arm> [--bay N|--all] [--plan PATH]\n"
               "       topp_tool play <name> <arm> <profiles.json> [--plan PATH]\n");
  return 2;
}

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

// layout/layout_torque.cc's AddPointMass: `kg` at `site` added to its body.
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

// The arm's model for one tool and held part (as ArmDynamics::Get), with
// its axes' addresses, its limits and, for physics, its motors.
struct ArmModel {
  ModelPtr model;
  DataPtr data;
  std::array<int, 7> qpos{}, dof{};
  std::array<double, 7> limit{};
  int work_site = -1;
  int track_motor = -1;
  std::optional<Arm> arm;
};

std::unique_ptr<ArmModel> LoadArm(const Layout& layout, const ModelPaths& paths,
                                  const std::string& arm, const std::string& tool,
                                  const std::string& held, bool physics, std::string* error) {
  LayoutState state;
  if (!layout.pallets.empty()) state.pallet_modules = layout.pallets[0].modules;
  state.physics_arm = arm;
  state.carried_take = 0;
  state.tool[arm] = tool;
  const bool magazine = held == kMagazine;
  state.held[arm] = magazine ? "" : held;
  auto out = std::make_unique<ArmModel>();
  out->model = LoadLayoutModel(layout, state, paths, error);
  if (!out->model) return nullptr;
  mjModel* m = out->model.get();
  if (physics) {
    m->opt.timestep = kTimestep;
    for (int g = 0; g < m->ngeom; ++g) {
      m->geom_contype[g] = 0;
      m->geom_conaffinity[g] = 0;
    }
  } else {
    m->opt.disableflags |= mjDSBL_CONSTRAINT | mjDSBL_CONTACT;
  }
  const LayoutHandles h = FindHandles(*m, layout);
  bool found = false;
  for (const ArmHandle& a : h.arms) {
    if (a.name != arm) continue;
    found = true;
    for (int j = 0; j < 6; ++j) {
      out->qpos[j] = a.qpos[j];
      out->dof[j] = a.dof[j];
    }
    out->qpos[6] = a.track_qpos;
    out->dof[6] = a.track_dof;
    const auto it = a.work_site.find(tool);
    if (it != a.work_site.end()) out->work_site = it->second;
  }
  if (!found || out->qpos[6] < 0 || out->work_site < 0) {
    *error = "no arm " + arm + " on a track with a work site for " + tool;
    return nullptr;
  }
  if (magazine) AddPointMass(m, out->work_site, kMagazineMass);
  for (int j = 0; j < 7; ++j) {
    for (int a = 0; a < m->nu; ++a) {
      if (m->actuator_trntype[a] != mjTRN_JOINT) continue;
      if (m->jnt_dofadr[m->actuator_trnid[2 * a]] != out->dof[j]) continue;
      out->limit[j] = m->actuator_forcerange[2 * a + 1] * std::abs(m->actuator_gear[6 * a]);
      if (j == 6) out->track_motor = a;
    }
    if (!(out->limit[j] > 0.0)) {
      *error = "an axis of " + arm + " has no motor with a force limit";
      return nullptr;
    }
  }
  if (physics) {
    const std::string prefix = arm + "_";
    out->arm = FindArm(*m, ArmNames{prefix, prefix + "tool_mount", prefix + "work_" + tool});
    if (!out->arm || out->track_motor < 0) {
      *error = "the physics model's arm has no motors where expected";
      return nullptr;
    }
  }
  out->data = MakeData(*m);
  mj_resetDataKeyframe(m, out->data.get(), 0);
  return out;
}

// Signed qfrc_inverse of the seven axes.
std::array<double, 7> Inverse(ArmModel* am, const Vec& q, const Vec& v, const Vec& a) {
  const mjModel* m = am->model.get();
  mjData* d = am->data.get();
  mju_zero(d->qvel, m->nv);
  mju_zero(d->qacc, m->nv);
  for (int j = 0; j < 7; ++j) {
    d->qpos[am->qpos[j]] = q[j];
    d->qvel[am->dof[j]] = v[j];
    d->qacc[am->dof[j]] = a[j];
  }
  mj_inverse(m, d);
  std::array<double, 7> f{};
  for (int j = 0; j < 7; ++j) f[j] = d->qfrc_inverse[am->dof[j]];
  return f;
}

// The path of a Trajectory: q(s), q'(s), q''(s) from its pieces.
struct Geometry {
  std::vector<Trajectory::Piece> pieces;
  double length = 0.0;

  int PieceAt(double s) const {
    int k = 0;
    while (k + 1 < static_cast<int>(pieces.size()) && s >= pieces[k + 1].start) ++k;
    return k;
  }
  void At(double s, Vec* q, Vec* d1, Vec* d2) const {
    s = std::clamp(s, 0.0, length);
    const Trajectory::Piece& p = pieces[PieceAt(s)];
    const double x = std::clamp(s - p.start, 0.0, p.length);
    if (!p.blend) {
      *q = p.point + x * p.in;
      *d1 = p.in;
      *d2 = Vec::Zero(p.in.size());
      return;
    }
    const double l2 = 2.0 * p.half;
    const double u = x / l2;
    const double g = 3 * u * u - 2 * u * u * u;
    const double big_g = l2 * (u * u * u - 0.5 * u * u * u * u);
    *q = p.point - p.half * p.in + (x - big_g) * p.in + big_g * p.out;
    *d1 = (1.0 - g) * p.in + g * p.out;
    *d2 = (p.out - p.in) * (6 * u - 6 * u * u) / l2;
  }
  Vec Q(double s) const {
    Vec q, a, b;
    At(s, &q, &a, &b);
    return q;
  }
};

Geometry GeometryOf(const Trajectory& t) {
  Geometry g;
  for (const Trajectory::Piece& p : t.pieces()) {
    if (p.length > 0.0) g.pieces.push_back(p);
  }
  if (!g.pieces.empty()) g.length = g.pieces.back().start + g.pieces.back().length;
  return g;
}

double PointToSegment(const Vec& p, const Vec& a, const Vec& b) {
  const Vec ab = b - a;
  const double len2 = ab.squaredNorm();
  const double t = len2 > 0 ? std::clamp((p - a).dot(ab) / len2, 0.0, 1.0) : 0.0;
  return (a + t * ab - p).norm();
}

// The grid of each part: the pieces cut where the path's direction jumps
// (a corner the trajectory stops at).
std::vector<std::vector<double>> Parts(const Geometry& g) {
  std::vector<std::vector<double>> parts(1);
  for (size_t k = 0; k < g.pieces.size(); ++k) {
    const Trajectory::Piece& p = g.pieces[k];
    if (k > 0) {
      const Trajectory::Piece& b = g.pieces[k - 1];
      const Vec out = b.blend ? b.out : b.in;
      if ((out - p.in).norm() > 1e-9) parts.push_back({});
    }
    const int n =
        p.blend ? kBlendIntervals : std::max(2, static_cast<int>(std::ceil(p.length / kLineStep)));
    std::vector<double>& s = parts.back();
    for (int i = 0; i <= n; ++i) {
      const double v = p.start + p.length * i / n;
      if (s.empty() || v > s.back() + 1e-12) s.push_back(v);
    }
  }
  return parts;
}

struct Loaded {
  std::optional<Layout> layout;
  std::optional<Plan> plan;
  std::unique_ptr<LayoutScene> scene;
  ModelPaths paths;
  std::map<int, int> bay_of;
};

bool Load(const std::string& name, std::string plan_path, Loaded* l, std::string* error) {
  if (plan_path.empty()) plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  l->layout = LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", error);
  if (!l->layout) return false;
  std::ifstream in(plan_path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  l->plan = PlanFromJson(text.str(), error);
  if (!l->plan) return false;
  l->paths = ModelPaths::FromEnvironment();
  l->scene = LayoutScene::Load(*l->layout, l->paths, l->plan->figures.joint_margin_deg, error);
  if (!l->scene) return false;
  for (const StepTime& s : l->plan->steps) l->bay_of[s.number] = s.bay;
  return true;
}

Vec ToVec(const Config& c) {
  Vec v(7);
  for (int j = 0; j < 7; ++j) v[j] = c[j];
  return v;
}

Json Arr(const Vec& v) {
  Json a = Json::array();
  for (int j = 0; j < v.size(); ++j) a.push_back(v[j]);
  return a;
}

Json Arr(const std::array<double, 7>& v) {
  Json a = Json::array();
  for (double x : v) a.push_back(x);
  return a;
}

const ArmUse* UseOf(const Layout& layout, const std::string& arm) {
  for (const ArmUse& a : layout.arms) {
    if (a.name == arm) return &a;
  }
  return nullptr;
}

int Dump(const Loaded& l, const std::string& arm, int bay) {
  const ArmUse* use = UseOf(*l.layout, arm);
  if (use == nullptr) return Usage();
  const PlanFigures& f = l.plan->figures;
  const ArmMotion motion = MotionOf(*l.scene, l.scene->ArmIndex(arm), f);
  const ArmMotion full = ScaledMotion(motion, 1.0 / use->speed_scale);
  std::map<std::pair<std::string, std::string>, std::unique_ptr<ArmModel>> models;
  Json out;
  out["arm"] = arm;
  out["model"] = use->model;
  out["move_torque_limit"] = use->move_torque_limit;
  out["vmax"] = Arr(full.limits.velocity);
  out["amax"] = Arr(full.limits.acceleration);
  out["moves"] = Json::array();
  std::string error;
  for (const ArmPlan& ap : l.plan->arms) {
    if (ap.name != arm) continue;
    for (const Segment& seg : ap.segments) {
      if (seg.kind != "move" || seg.path.empty()) continue;
      const int b = l.bay_of.at(seg.step);
      if (bay >= 0 && b != bay) continue;
      auto key = std::make_pair(seg.tool, seg.held);
      if (!models.count(key)) {
        models[key] = LoadArm(*l.layout, l.paths, arm, seg.tool, seg.held, false, &error);
        if (!models[key]) {
          std::fprintf(stderr, "topp_tool: %s\n", error.c_str());
          return 1;
        }
      }
      ArmModel* am = models[key].get();
      const std::optional<Trajectory> t =
          MoveTrajectory(seg.path, SegmentMotion(motion, seg), RoundedFigures(f, seg.rounding));
      if (!t) {
        std::fprintf(stderr, "topp_tool: step %d: a move that cannot be timed\n", seg.step);
        return 1;
      }
      Json mv;
      mv["step"] = seg.step;
      mv["bay"] = b;
      mv["t0"] = seg.t0;
      mv["t1"] = seg.t1;
      mv["tool"] = seg.tool;
      mv["held"] = seg.held;
      mv["from"] = seg.from;
      mv["to"] = seg.to;
      mv["planned_s"] = seg.planned_s;
      mv["speed_scale"] = seg.speed_scale;
      mv["trajectory_s"] = t->duration();
      Json wp = Json::array();
      for (const Config& c : seg.path) wp.push_back(Arr(ToVec(c)));
      mv["path"] = wp;
      mv["limit"] = Arr(am->limit);
      // The planned timing's peak demand, every 5 ms as AlongMove.
      std::array<double, 7> peak{};
      const int n = std::max(1, static_cast<int>(std::ceil(t->duration() / kTorqueSampleS)));
      for (int i = 0; i <= n; ++i) {
        const JointSample js = t->At(std::min(t->duration(), i * kTorqueSampleS));
        const std::array<double, 7> tau = Inverse(am, js.position, js.velocity, js.acceleration);
        for (int j = 0; j < 7; ++j) peak[j] = std::max(peak[j], std::abs(tau[j]) / am->limit[j]);
      }
      mv["plan_peak"] = Arr(peak);
      const Geometry g = GeometryOf(*t);
      mv["length"] = g.length;
      // The geometry against the trajectory's own positions (every 5 ms).
      double err = 0.0;
      {
        std::vector<Vec> dense;
        const int m = std::max(2, static_cast<int>(std::ceil(g.length / 1e-4)));
        for (int i = 0; i <= m; ++i) dense.push_back(g.Q(g.length * i / m));
        size_t k = 0;
        for (int i = 0; i <= n; ++i) {
          const Vec p = t->At(std::min(t->duration(), i * kTorqueSampleS)).position;
          double best = 1e9;
          size_t bk = k;
          for (size_t c = k; c + 1 < dense.size() && c < k + 4000; ++c) {
            const double e = PointToSegment(p, dense[c], dense[c + 1]);
            if (e < best) {
              best = e;
              bk = c;
            }
          }
          k = bk;
          err = std::max(err, best);
        }
      }
      mv["geometry_error"] = err;
      Json parts = Json::array();
      for (const std::vector<double>& grid : Parts(g)) {
        Json p;
        Json js = Json::array(), dq = Json::array(), ca = Json::array(), cb = Json::array(),
             cd = Json::array(), cc = Json::array();
        for (double s : grid) {
          Vec q, d1, d2;
          g.At(s, &q, &d1, &d2);
          const Vec zero = Vec::Zero(7);
          const std::array<double, 7> c = Inverse(am, q, zero, zero);
          const std::array<double, 7> ta = Inverse(am, q, zero, d1);
          const std::array<double, 7> t1 = Inverse(am, q, d1, d2);
          const std::array<double, 7> t2 = Inverse(am, q, 2.0 * d1, 4.0 * d2);
          std::array<double, 7> a{}, bq{}, dd{};
          for (int j = 0; j < 7; ++j) {
            a[j] = ta[j] - c[j];
            bq[j] = 0.5 * (t2[j] - 2.0 * t1[j] + c[j]);
            dd[j] = t1[j] - bq[j] - c[j];
          }
          js.push_back(s);
          dq.push_back(Arr(d1));
          ca.push_back(Arr(a));
          cb.push_back(Arr(bq));
          cd.push_back(Arr(dd));
          cc.push_back(Arr(c));
        }
        p["s"] = js;
        p["dq"] = dq;
        p["a"] = ca;
        p["b"] = cb;
        p["d"] = cd;
        p["c"] = cc;
        parts.push_back(p);
      }
      mv["parts"] = parts;
      out["moves"].push_back(mv);
    }
  }
  std::printf("%s\n", out.dump().c_str());
  return 0;
}

// A reference motion of seven axes: q, v, a at t in [0, duration].
struct Reference {
  double duration = 0.0;
  std::function<void(double, Vec*, Vec*, Vec*)> at;
};

// TOPP's time law over a geometry: each grid interval at constant sdd.
Reference LawOf(const Geometry* g, const Json& parts) {
  struct Interval {
    double t0, dt, s0, sd0, u;
  };
  auto ivs = std::make_shared<std::vector<Interval>>();
  double t = 0.0;
  for (const Json& p : parts) {
    const std::vector<double> s = p["s"].get<std::vector<double>>();
    const std::vector<double> x = p["x"].get<std::vector<double>>();
    for (size_t i = 0; i + 1 < s.size(); ++i) {
      const double ds = s[i + 1] - s[i];
      const double v0 = std::sqrt(std::max(0.0, x[i])), v1 = std::sqrt(std::max(0.0, x[i + 1]));
      if (!(v0 + v1 > 0.0)) continue;
      const double dt = 2.0 * ds / (v0 + v1);
      ivs->push_back({t, dt, s[i], v0, (v1 - v0) / dt});
      t += dt;
    }
  }
  Reference r;
  r.duration = t;
  r.at = [g, ivs, t](double time, Vec* q, Vec* v, Vec* a) {
    time = std::clamp(time, 0.0, t);
    size_t lo = 0, hi = ivs->size();
    while (hi - lo > 1) {
      const size_t mid = (lo + hi) / 2;
      if ((*ivs)[mid].t0 <= time) {
        lo = mid;
      } else {
        hi = mid;
      }
    }
    const Interval& iv = (*ivs)[lo];
    const double tau = std::clamp(time - iv.t0, 0.0, iv.dt);
    double sd = iv.sd0 + iv.u * tau;
    double sdd = iv.u;
    const double s = iv.s0 + iv.sd0 * tau + 0.5 * iv.u * tau * tau;
    if (time >= t) sd = sdd = 0.0;
    Vec d1, d2;
    g->At(s, q, &d1, &d2);
    *v = d1 * sd;
    *a = d1 * sdd + d2 * sd * sd;
  };
  return r;
}

struct PlayFigures {
  std::array<double, 7> peak{};
  double at_limit_s = 0.0;  // time with some motor at >= 0.999 of its limit
  double joint_error_mrad = 0.0;
  double tip_error_mm = 0.0;   // against the reference at the same instant
  double path_error_mm = 0.0;  // against the nearest point of the path
  double end_error_mm = 0.0;   // at the move's end plus the tail
};

Json ToJson(const PlayFigures& p) {
  Json j;
  j["peak"] = Arr(p.peak);
  j["at_limit_s"] = p.at_limit_s;
  j["joint_error_mrad"] = p.joint_error_mrad;
  j["tip_error_mm"] = p.tip_error_mm;
  j["path_error_mm"] = p.path_error_mm;
  j["end_error_mm"] = p.end_error_mm;
  return j;
}

// Inverse dynamics along a reference every 1 ms.
std::array<double, 7> InverseAlong(ArmModel* am, const Reference& r) {
  std::array<double, 7> peak{};
  const int n = static_cast<int>(std::ceil(r.duration / 1e-3));
  for (int i = 0; i <= n; ++i) {
    Vec q, v, a;
    r.at(std::min(r.duration, i * 1e-3), &q, &v, &a);
    const std::array<double, 7> tau = Inverse(am, q, v, a);
    for (int j = 0; j < 7; ++j) peak[j] = std::max(peak[j], std::abs(tau[j]) / am->limit[j]);
  }
  return peak;
}

bool Play(ArmModel* am, const Reference& r, const std::vector<Eigen::Vector3d>& tips, double lift,
          PlayFigures* out, std::string* error) {
  mjModel* m = am->model.get();
  std::vector<double> saved(2 * m->nu);
  for (int k = 0; k < 2 * m->nu; ++k) saved[k] = m->actuator_forcerange[k];
  for (int k = 0; k < 2 * m->nu; ++k) m->actuator_forcerange[k] = saved[k] * lift;
  DataPtr data = MakeData(*m);
  DataPtr kin = MakeData(*m);
  mj_resetDataKeyframe(m, data.get(), 0);
  mj_resetDataKeyframe(m, kin.get(), 0);
  const Arm& arm = *am->arm;
  const int tm = am->track_motor;
  Vec q, v, a;
  r.at(0.0, &q, &v, &a);
  for (int j = 0; j < 7; ++j) data->qpos[am->qpos[j]] = q[j];
  for (int j = 0; j < 6; ++j) data->ctrl[arm.motor[j]] = q[j];
  data->ctrl[tm] = q[6];
  mj_forward(m, data.get());
  const double track_lag = (-m->actuator_biasprm[mjNBIAS * tm + 2] + m->dof_damping[am->dof[6]]) /
                           m->actuator_gainprm[mjNGAIN * tm];
  const double kp = m->actuator_gainprm[mjNGAIN * tm];
  ArmFollower follower(arm);
  follower.Hold(*data);
  const long hold = std::lround(kHoldS / kTimestep);
  const long run = std::lround((r.duration + kTailS) / kTimestep);
  const long every = std::lround(kSampleS / kTimestep);
  Vec acc, frc;
  *out = PlayFigures{};
  size_t near = 0;
  for (long tick = 0; tick < hold + run; ++tick) {
    const bool moving = tick >= hold;
    const double t = moving ? (tick - hold) * kTimestep : 0.0;
    if (tick == hold) {
      TimedPath path;
      path.seconds = r.duration;
      path.at = [&r](double s) {
        Vec qq, vv, aa;
        r.at(s, &qq, &vv, &aa);
        JointSample js;
        js.position = qq.head(6);
        js.velocity = vv.head(6);
        js.acceleration = aa.head(6);
        js.jerk = Vec::Zero(6);
        return js;
      };
      std::string refused;
      if (!follower.Follow(path, *data, &refused)) {
        *error = "the follower refused: " + refused;
        return false;
      }
    }
    r.at(t, &q, &v, &a);
    if (!moving) {
      v.setZero();
      a.setZero();
    }
    acc.setZero(m->nv);
    frc.setZero(m->nv);
    for (int j = 0; j < 7; ++j) acc[am->dof[j]] = a[j];
    mj_mulM(m, data.get(), frc.data(), acc.data());
    data->ctrl[tm] = q[6] + track_lag * v[6] + (frc[am->dof[6]] + data->qfrc_bias[am->dof[6]]) / kp;
    follower.SetCarrier({{am->dof[6], a[6]}});
    follower.Update(*m, data.get());
    mj_step(m, data.get());
    for (int i = 0; i < m->nv; ++i) {
      if (!std::isfinite(data->qacc[i])) {
        *error = "physics diverged";
        return false;
      }
    }
    if (!moving) continue;
    bool limited = false;
    for (int j = 0; j < 7; ++j) {
      const int motor = j < 6 ? arm.motor[j] : tm;
      const double ratio = std::abs(data->actuator_force[motor]) / am->limit[j];
      out->peak[j] = std::max(out->peak[j], ratio);
      if (ratio >= 0.999) limited = true;
    }
    if (limited) out->at_limit_s += kTimestep;
    out->joint_error_mrad =
        std::max(out->joint_error_mrad, follower.TrackingError(*data).cwiseAbs().maxCoeff() * 1e3);
    if ((tick + 1 - hold) % every != 0) continue;
    const double now = (tick + 1 - hold) * kTimestep;
    r.at(now, &q, &v, &a);
    for (int j = 0; j < 7; ++j) kin->qpos[am->qpos[j]] = q[j];
    mj_kinematics(m, kin.get());
    mj_kinematics(m, data.get());
    const int site = am->work_site;
    const Eigen::Vector3d want(kin->site_xpos[3 * site], kin->site_xpos[3 * site + 1],
                               kin->site_xpos[3 * site + 2]);
    const Eigen::Vector3d got(data->site_xpos[3 * site], data->site_xpos[3 * site + 1],
                              data->site_xpos[3 * site + 2]);
    out->tip_error_mm = std::max(out->tip_error_mm, (want - got).norm() * 1e3);
    double best = 1e9;
    size_t bk = near;
    for (size_t c = near > 400 ? near - 400 : 0; c + 1 < tips.size() && c < near + 4000; ++c) {
      const double e = PointToSegment(got, tips[c], tips[c + 1]);
      if (e < best) {
        best = e;
        bk = c;
      }
    }
    near = bk;
    out->path_error_mm = std::max(out->path_error_mm, best * 1e3);
    if (now >= r.duration + kTailS - kSampleS / 2) out->end_error_mm = (want - got).norm() * 1e3;
  }
  for (int k = 0; k < 2 * m->nu; ++k) m->actuator_forcerange[k] = saved[k];
  return true;
}

int PlayAll(const Loaded& l, const std::string& arm, const std::string& profiles_path) {
  std::ifstream in(profiles_path);
  if (!in) return Usage();
  const Json profiles = Json::parse(in);
  const ArmUse* use = UseOf(*l.layout, arm);
  if (use == nullptr) return Usage();
  const PlanFigures& f = l.plan->figures;
  const ArmMotion motion = MotionOf(*l.scene, l.scene->ArmIndex(arm), f);
  std::map<int, Json> by_step;
  for (const Json& p : profiles["moves"]) by_step[p["step"].get<int>()] = p;
  std::map<std::pair<std::string, std::string>, std::unique_ptr<ArmModel>> models, dyn;
  std::string error;
  Json out = Json::array();
  for (const ArmPlan& ap : l.plan->arms) {
    if (ap.name != arm) continue;
    for (const Segment& seg : ap.segments) {
      if (seg.kind != "move" || !by_step.count(seg.step)) continue;
      const Json& prof = by_step[seg.step];
      if (prof.contains("t0") && std::abs(prof["t0"].get<double>() - seg.t0) > 1e-6) continue;
      auto key = std::make_pair(seg.tool, seg.held);
      if (!models.count(key)) {
        models[key] = LoadArm(*l.layout, l.paths, arm, seg.tool, seg.held, true, &error);
        dyn[key] = LoadArm(*l.layout, l.paths, arm, seg.tool, seg.held, false, &error);
        if (!models[key] || !dyn[key]) {
          std::fprintf(stderr, "topp_tool: %s\n", error.c_str());
          return 1;
        }
      }
      ArmModel* am = models[key].get();
      const std::optional<Trajectory> t =
          MoveTrajectory(seg.path, SegmentMotion(motion, seg), RoundedFigures(f, seg.rounding));
      if (!t) return 1;
      const Geometry g = GeometryOf(*t);
      // The tool's working point along the path, every 1e-3 of s.
      std::vector<Eigen::Vector3d> tips;
      {
        DataPtr kin = MakeData(*am->model);
        mj_resetDataKeyframe(am->model.get(), kin.get(), 0);
        const int m = std::max(2, static_cast<int>(std::ceil(g.length / 1e-3)));
        for (int i = 0; i <= m; ++i) {
          const Vec q = g.Q(g.length * i / m);
          for (int j = 0; j < 7; ++j) kin->qpos[am->qpos[j]] = q[j];
          mj_kinematics(am->model.get(), kin.get());
          const int s = am->work_site;
          tips.emplace_back(kin->site_xpos[3 * s], kin->site_xpos[3 * s + 1],
                            kin->site_xpos[3 * s + 2]);
        }
      }
      Reference planned;
      planned.duration = t->duration();
      const Trajectory traj = *t;
      planned.at = [traj](double time, Vec* q, Vec* v, Vec* a) {
        const JointSample js = traj.At(time);
        *q = js.position;
        *v = js.velocity;
        *a = js.acceleration;
      };
      const Reference topp = LawOf(&g, prof["parts"]);
      Json row;
      row["step"] = seg.step;
      row["t0"] = seg.t0;
      row["held"] = seg.held;
      row["planned_s"] = t->duration();
      row["topp_s"] = topp.duration;
      row["inverse_topp"] = Arr(InverseAlong(dyn[key].get(), topp));
      row["inverse_planned"] = Arr(InverseAlong(dyn[key].get(), planned));
      const std::vector<std::pair<std::string, const Reference*>> runs = {{"planned", &planned},
                                                                          {"topp", &topp}};
      for (const auto& [label, ref] : runs) {
        for (const double lift : {1.0, kLift}) {
          PlayFigures p;
          if (!Play(am, *ref, tips, lift, &p, &error)) {
            std::fprintf(stderr, "topp_tool: step %d: %s\n", seg.step, error.c_str());
            return 1;
          }
          row[label + (lift > 1.0 ? "_lifted" : "_vendor")] = ToJson(p);
        }
      }
      out.push_back(row);
      std::fprintf(stderr, "step %d played\n", seg.step);
    }
  }
  std::printf("%s\n", out.dump(1).c_str());
  return 0;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 4) return Usage();
  const std::string mode = argv[1], name = argv[2], arm = argv[3];
  std::string plan_path, profiles;
  int bay = 0;
  for (int i = 4; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--bay" && i + 1 < argc) {
      bay = std::atoi(argv[++i]);
    } else if (a == "--all") {
      bay = -1;
    } else if (a == "--plan" && i + 1 < argc) {
      plan_path = argv[++i];
    } else if (mode == "play" && profiles.empty()) {
      profiles = a;
    } else {
      return Usage();
    }
  }
  Loaded l;
  std::string error;
  if (!Load(name, plan_path, &l, &error)) {
    std::fprintf(stderr, "topp_tool: %s\n", error.c_str());
    return 1;
  }
  if (mode == "dump") return Dump(l, arm, bay);
  if (mode == "play" && !profiles.empty()) return PlayAll(l, arm, profiles);
  return Usage();
}
