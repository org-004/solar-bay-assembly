// base_wrench: what each KR 210 of a line pushes into its mount along the
// committed plan, and where every small arm's tool is when it works (task 349).
//
//   base_wrench <layout> > wrench_<layout>.csv
//
// For each arm whose model is kr210_r2700_2, every segment of the plan is
// sampled every kSampleS of its own time and at its end (a wait or a work
// segment: at its two ends), its configuration read as the torque gate reads
// it (ConfigAt, layout/layout_plan_data.h) with speed and acceleration by
// central differences over 1 ms (layout/layout_torque.h, kTorqueDifference).
// The model is the torque gate's (ArmDynamics::Get, layout/layout_torque.cc):
// the layout's physics model with the arm's tool and held part, contacts
// and constraints off. After mj_inverse, mj_rnePostConstraint gives
// cfrc_int of the arm's link 1: the wrench its base gives the moving arm,
// gravity included. The line printed is the opposite, what the moving arm
// puts on its base (and through it on the pedestal and the skid), force in N
// and moment in N m about the base's origin, world axes. The base link's own
// weight is constant and left out.
//
// Lines:
//   B,<arm>,<x>,<y>,<z>                       the KR 210's base origin, m
//   W,<arm>,<step>,<kind>,<held>,<t>,<Fx>,<Fy>,<Fz>,<Mx>,<My>,<Mz>
//   T,<arm>,<step>,<kind>,<t0>,<t1>,<x0>,<y0>,<z0>,<x1>,<y1>,<z1>
//   S,<step>,<bay>,<start>,<end>              each step's bay and times (the plan's)
//   E,<bay>,<kind>,<t0>,<t1>,<to_stage>       each bay event (the plan's)
// A T line is each approach or work segment of every other arm: its tool's
// working site at the segment's start and end, m (a rivet arm's approach
// is the rivet body rising into its slot).
//
// Builds only with --nocheck_visibility (it reads //layout's private
// libraries, as docs/rover-cell-topp/topp_tool does) and runs from a
// runfiles tree that holds the KUKA meshes (//layout:torque_steps').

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

#include <mujoco/mujoco.h>

#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"

namespace {

using cell::layout::Config;

constexpr double kSampleS = 0.01;
constexpr double kDiffS = 1e-3;

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

struct Dyn {
  cell::ModelPtr model;
  cell::DataPtr data;
  std::array<int, 6> qpos{}, dof{};
  int link1 = -1, base = -1;
  std::map<std::string, int> work_site;
};

// The torque gate's model for one arm, tool and held part.
bool Build(const cell::layout::Layout& layout, const cell::layout::ModelPaths& paths,
           const std::string& arm, const std::string& tool, const std::string& held, Dyn* m) {
  cell::layout::LayoutState state;
  if (!layout.pallets.empty()) state.pallet_modules = layout.pallets[0].modules;
  state.physics_arm = arm;
  state.carried_take = 0;
  state.tool[arm] = tool;
  state.held[arm] = held;
  std::string why;
  m->model = cell::layout::LoadLayoutModel(layout, state, paths, &why);
  if (!m->model) {
    std::fprintf(stderr, "base_wrench: %s\n", why.c_str());
    return false;
  }
  m->model->opt.disableflags |= mjDSBL_CONSTRAINT | mjDSBL_CONTACT;
  m->data = cell::MakeData(*m->model);
  mj_resetDataKeyframe(m->model.get(), m->data.get(), 0);
  const cell::layout::LayoutHandles h = cell::layout::FindHandles(*m->model, layout);
  for (const cell::layout::ArmHandle& a : h.arms) {
    if (a.name != arm) continue;
    m->qpos = a.qpos;
    m->dof = a.dof;
    m->work_site = a.work_site;
  }
  const mjModel& mm = *m->model;
  for (int j = 0; j < mm.njnt; ++j) {
    if (mm.jnt_qposadr[j] == m->qpos[0]) m->link1 = mm.jnt_bodyid[j];
  }
  if (m->link1 < 0) {
    std::fprintf(stderr, "base_wrench: no joint 1 for %s\n", arm.c_str());
    return false;
  }
  m->base = mm.body_parentid[m->link1];
  return true;
}

void Set(Dyn* m, const Config& q, const Config& v, const Config& a) {
  mjData* d = m->data.get();
  mju_zero(d->qvel, m->model->nv);
  mju_zero(d->qacc, m->model->nv);
  for (int j = 0; j < 6; ++j) {
    d->qpos[m->qpos[j]] = q[j];
    d->qvel[m->dof[j]] = v[j];
    d->qacc[m->dof[j]] = a[j];
  }
}

}  // namespace

int main(int argc, char** argv) {
  if (argc != 2) {
    std::fprintf(stderr, "usage: base_wrench <layout>\n");
    return 2;
  }
  const std::string name = argv[1];
  std::string error;
  const std::optional<cell::layout::Layout> layout = cell::layout::LoadLayout(
      Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "base_wrench: %s\n", error.c_str());
    return 1;
  }
  std::ifstream in(Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json", std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<cell::layout::Plan> plan = cell::layout::PlanFromJson(text.str(), &error);
  if (!plan) {
    std::fprintf(stderr, "base_wrench: %s\n", error.c_str());
    return 1;
  }
  const cell::layout::ModelPaths paths = cell::layout::ModelPaths::FromEnvironment();
  const std::unique_ptr<cell::layout::LayoutScene> scene = cell::layout::LayoutScene::Load(
      *layout, paths, plan->figures.joint_margin_deg, &error);
  if (!scene) {
    std::fprintf(stderr, "base_wrench: %s\n", error.c_str());
    return 1;
  }
  for (const cell::layout::StepTime& s : plan->steps) {
    std::printf("S,%d,%d,%.6f,%.6f\n", s.number, s.bay, s.start, s.end);
  }
  for (const cell::layout::BayEvent& e : plan->events) {
    std::printf("E,%d,%s,%.6f,%.6f,%d\n", e.bay, e.kind.c_str(), e.t0, e.t1, e.to_stage);
  }
  for (const cell::layout::ArmPlan& ap : plan->arms) {
    const cell::layout::ArmUse* use = cell::layout::FindArm(*layout, ap.name);
    if (use == nullptr) continue;
    const bool big = use->model == "kr210_r2700_2";
    const cell::layout::ArmMotion motion =
        cell::layout::MotionOf(*scene, scene->ArmIndex(ap.name), plan->figures);
    std::map<std::pair<std::string, std::string>, Dyn> models;
    auto get = [&](const std::string& tool, const std::string& held) -> Dyn* {
      const auto key = std::make_pair(tool, held);
      auto it = models.find(key);
      if (it != models.end()) return &it->second;
      Dyn m;
      if (!Build(*layout, paths, ap.name, tool, held, &m)) return nullptr;
      return &models.emplace(key, std::move(m)).first->second;
    };
    bool printed_base = false;
    for (const cell::layout::Segment& s : ap.segments) {
      if (s.path.empty()) continue;
      Dyn* m = get(s.tool, big ? s.held : "");
      if (m == nullptr) return 1;
      const mjModel* model = m->model.get();
      mjData* d = m->data.get();
      auto at = [&](double t) { return cell::layout::ConfigAt(s, motion, plan->figures, t); };
      if (!big) {
        if (s.kind != "approach" && s.kind != "work") continue;
        const auto site = m->work_site.find(s.tool);
        if (site == m->work_site.end()) continue;
        double p[2][3];
        for (int e = 0; e < 2; ++e) {
          Set(m, at(e == 0 ? s.t0 : s.t1), Config{}, Config{});
          mj_kinematics(model, d);
          for (int k = 0; k < 3; ++k) p[e][k] = d->site_xpos[3 * site->second + k];
        }
        std::printf("T,%s,%d,%s,%.6f,%.6f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f\n", ap.name.c_str(), s.step,
                    s.kind.c_str(), s.t0, s.t1, p[0][0], p[0][1], p[0][2], p[1][0], p[1][1],
                    p[1][2]);
        continue;
      }
      const bool still = s.kind == "wait" || s.kind == "work";
      const double span = s.t1 - s.t0;
      const int n = still ? 1 : std::max(1, static_cast<int>(std::ceil(span / kSampleS)));
      for (int i = 0; i <= n; ++i) {
        const double t = still ? (i == 0 ? s.t0 : s.t1) : s.t0 + std::min(span, i * kSampleS);
        Config q = at(t), v{}, a{};
        if (!still) {
          const Config c0 = at(t - kDiffS), c2 = at(t + kDiffS);
          for (int j = 0; j < 7; ++j) {
            v[j] = (c2[j] - c0[j]) / (2.0 * kDiffS);
            a[j] = (c2[j] - 2.0 * q[j] + c0[j]) / (kDiffS * kDiffS);
          }
        }
        Set(m, q, v, a);
        mj_inverse(model, d);
        mj_rnePostConstraint(model, d);
        const int b = m->link1;
        const double* c = d->subtree_com + 3 * model->body_rootid[b];
        const double* o = d->xpos + 3 * m->base;
        if (!printed_base) {
          std::printf("B,%s,%.5f,%.5f,%.5f\n", ap.name.c_str(), o[0], o[1], o[2]);
          printed_base = true;
        }
        // cfrc_int: [torque about c, force], what the base gives link 1's subtree.
        const double* w = d->cfrc_int + 6 * b;
        const double f[3] = {w[3], w[4], w[5]};
        const double r[3] = {c[0] - o[0], c[1] - o[1], c[2] - o[2]};
        double mo[3] = {w[0] + r[1] * f[2] - r[2] * f[1], w[1] + r[2] * f[0] - r[0] * f[2],
                        w[2] + r[0] * f[1] - r[1] * f[0]};
        std::printf("W,%s,%d,%s,%s,%.4f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f\n", ap.name.c_str(), s.step,
                    s.kind.c_str(), s.held.empty() ? "-" : s.held.c_str(), t, -f[0], -f[1], -f[2],
                    -mo[0], -mo[1], -mo[2]);
      }
    }
  }
  return 0;
}
