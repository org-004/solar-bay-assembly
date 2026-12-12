// A pair gripper's two modules in physics (run 369; layout/layout_pair.h,
// physics/physics_run_impl.h, PairRun).
//
// Line L's module arm takes a stop's first module with frame 1, its second
// with frame 2 (spread by open_m), closes frame 2 after that take's retreat
// and sets both on their rails as one rigid load, holding them until the
// tacks of both. Run from frame 1's take, one run covers the four steps:
// frame 1's take, frame 2's take, the first set (its work) and the second
// (the hold). Each module is a free body of 32.4 kg welded to the tool mount
// where its frame's centre finds it on the glass (the checks of
// arm/suction.h: within 10 mm of the glass's plane, inside its outline, the
// tool within 3 degrees of square); frame 2's weld then closes by open_m over
// kPairCloseS. Both are let go together at the end of the second set's hold,
// and each is measured on its own two rails. A module set alone by frame 1
// (a stop of one) is gripped at frame 1's centre the same way.
//
// The record holds the pair as two takes: frame 1's module with frame 1's
// take and the first set, frame 2's with its take and the second set (the
// hold), each judged against its own module's set-down.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numbers>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "bay/bay_hardware.h"
#include "layout/layout_pair.h"
#include "physics/physics_run_impl.h"

namespace cell::layout {
namespace {

// The grip of arm/suction.h at a point fixed on the tool (in the tool
// body's frame): the weld from the tool to `body` bound at the pose the two
// have now, its anchor at the point. "" or why not; *offset_mm is the
// point's distance from the glass.
std::string GripAt(mjModel* m, mjData* d, int tool, int body, int weld,
                   const Eigen::Vector3d& in_tool, double* offset_mm) {
  mj_kinematics(m, d);
  const Frame t = BodyFrame(*d, tool);
  const Frame f = BodyFrame(*d, body);
  const Eigen::Vector3d p = t.p + t.r * in_tool;
  const Eigen::Vector3d q = f.r.transpose() * (p - f.p);
  const double glass = bay::kModuleThickness / 2.0;
  *offset_mm = std::abs(q.z() - glass) * 1e3;
  // Square: the tool's +z into the glass, along the module's -z.
  const double angle = std::acos(std::clamp(-(f.r.col(2).dot(t.r.col(2))), -1.0, 1.0));
  if (std::abs(q.z() - glass) > 0.010) {
    return Fmt("the frame is %.4f m from the glass of %s", std::abs(q.z() - glass),
               mj_id2name(m, mjOBJ_BODY, body));
  }
  if (std::abs(q.x()) > bay::kModuleLength / 2.0 || std::abs(q.y()) > bay::kModuleWidth / 2.0) {
    return Fmt("the frame is off the glass of %s (%.4f, %.4f m from its centre)",
               mj_id2name(m, mjOBJ_BODY, body), q.x(), q.y());
  }
  if (angle > 0.0524)
    return Fmt("the tool is %.2f deg from square to the glass", angle * kRadToDeg);
  const Eigen::Quaterniond rel(Eigen::Matrix3d(t.r.transpose() * f.r));
  mjtNum* e = m->eq_data + mjNEQDATA * weld;
  for (int i = 0; i < 3; ++i) {
    e[i] = q[i];
    e[3 + i] = in_tool[i];
  }
  e[6] = rel.w();
  e[7] = rel.x();
  e[8] = rel.y();
  e[9] = rel.z();
  e[11] = 0;
  d->eq_active[weld] = 1;
  return "";
}

}  // namespace

std::string PhysicsRun::Impl::PlanPair(const Layout& lay, const BayStep& take, const BayStep& set,
                                       const BayStep** last) {
  *last = &set;
  pair.tool = PairToolOf(lay, take.arm);
  if (pair.tool == nullptr) return "";
  if (PairFrameOfTake(lay, take.index) == 2) {
    return Fmt("module_take %d is frame 2's: it runs with its pair's first take", take.index);
  }
  const int partner = PairPartner(lay, set.index);
  if (partner < 0) return "";  // A module alone in frame 1.
  if (!PairFirst(lay, set.index)) return Fmt("module %d is not the first of its pair", set.index);
  for (const BayStep& s : report_->steps) {
    if (s.arm != take.arm) continue;
    if (pair.take == nullptr && s.kind == "module_take" && s.number > take.number) pair.take = &s;
    if (s.kind == "module_set" && s.index == partner && s.number > set.number) pair.set = &s;
  }
  if (pair.take == nullptr || pair.take->number > set.number ||
      PairFrameOfTake(lay, pair.take->index) != 2) {
    return Fmt("no frame 2 take between module_take %d and the set of module %d", take.index,
               set.index);
  }
  if (pair.set == nullptr) return Fmt("no set of module %d after module %d's", partner, set.index);
  pair.both = true;
  pair.module = partner;
  *last = pair.set;
  for (const Segment& g : plan->arms[arm].segments) {
    if (g.step != pair.take->number) continue;
    if (g.kind == "work") pair.grip_t = g.t1;
    if (g.kind == "retreat") pair.close_t = g.t1;
  }
  if (!(pair.close_t > pair.grip_t)) return "frame 2's take has no work and retreat";
  return "";
}

std::string PhysicsRun::Impl::ModelPair(mjModel* m, std::set<int>* rails) {
  if (pair.tool == nullptr) return "";
  pair.tool_body = mj_name2id(m, mjOBJ_BODY, (layout->arms[arm].name + "_tool_mount").c_str());
  pair.frame1_weld = mj_name2id(m, mjOBJ_EQUALITY, "suction");
  if (pair.tool_body < 0 || pair.frame1_weld < 0) return "the physics model has no tool mount";
  if (!pair.both) return "";
  pair.body = mj_name2id(m, mjOBJ_BODY, "pair_module");
  pair.hold_weld = mj_name2id(m, mjOBJ_EQUALITY, "pair_hold");
  pair.grip_weld = mj_name2id(m, mjOBJ_EQUALITY, "pair_suction");
  if (pair.body < 0 || pair.hold_weld < 0 || pair.grip_weld < 0) {
    return "the physics model has no pair module";
  }
  if (pair.module + 1 >= static_cast<int>(handles.rail_geoms.size())) {
    return "the rails of the pair's second module are not in the model";
  }
  for (int k : {pair.module, pair.module + 1}) {
    rails->insert(handles.rail_geoms[k].begin(), handles.rail_geoms[k].end());
  }
  const LayoutHandles& H = scene->handles();
  const auto& held = H.arms[arm].held_geoms;
  const auto closed = held.find(kHeldPair);
  const auto open = held.find(kHeldPairOpen);
  if (closed == held.end() || open == held.end() || closed->second.empty() ||
      open->second.empty()) {
    return "the checker's model has no held pair";
  }
  const mjModel& sm = scene->model();
  pair.scene_closed_body = sm.geom_bodyid[closed->second.back()];
  pair.scene_open_body = sm.geom_bodyid[open->second.back()];
  if (pair.module >= static_cast<int>(H.module_geoms.size()) ||
      H.module_geoms[pair.module].empty()) {
    return Fmt("the checker's model has no module %d", pair.module);
  }
  pair.scene_set_geoms = H.module_geoms[pair.module];
  pair.scene_set_body = sm.geom_bodyid[pair.scene_set_geoms.front()];
  return "";
}

bool PhysicsRun::Impl::TickPair(double t) {
  // Frame 1 at the tool's y -pitch/2, frame 2 at +pitch/2 (+open_m spread),
  // both on the tool's face (layout/layout_model.cc, ToolMountContents).
  const double half = pair.tool->pair_pitch_m / 2.0;
  const double face = pair.tool->length;
  mjModel* m = model.get();
  mjData* d = data.get();
  if (!gripped && t >= grip_t) {
    d->eq_active[pallet_weld] = 0;
    const std::string why = GripAt(m, d, pair.tool_body, module_body, pair.frame1_weld,
                                   {0.0, -half, face}, &result.grip_offset_mm);
    if (!why.empty()) {
      Fail("the grip of frame 1 failed: " + why);
      return false;
    }
    gripped = true;
  }
  if (pair.both && !pair.gripped && t >= pair.grip_t) {
    d->eq_active[pair.hold_weld] = 0;
    pair.open_pos = {0.0, half + pair.tool->pair_open_m, face};
    const std::string why = GripAt(m, d, pair.tool_body, pair.body, pair.grip_weld, pair.open_pos,
                                   &pair.grip_offset_mm);
    if (!why.empty()) {
      Fail("the grip of frame 2 failed: " + why);
      return false;
    }
    pair.gripped = true;
  }
  if (pair.gripped && !released && t >= pair.close_t) {
    // Frame 2 closes by open_m towards frame 1.
    const double k = PairClosed(t);
    m->eq_data[mjNEQDATA * pair.grip_weld + 4] = pair.open_pos.y() - pair.tool->pair_open_m * k;
  }
  return true;
}

double PhysicsRun::Impl::PairClosed(double t) const {
  const double s = Clamp((t - pair.close_t) / kPairCloseS, 0.0, 1.0);
  return 0.5 - 0.5 * std::cos(std::numbers::pi * s);  // A cosine profile.
}

void PhysicsRun::Impl::ReleasePair() {
  data->eq_active[pair.frame1_weld] = 0;
  if (pair.both) data->eq_active[pair.grip_weld] = 0;
}

bool PhysicsRun::Impl::PairHeld(const WorldAt& w) const {
  const std::string& held = w.arms[arm].held;
  return pair.both && (held == kHeldPair || held == kHeldPairOpen);
}

std::pair<double, double> PhysicsRun::Impl::PairFrameError(const WorldAt& w) const {
  // Frame 2's module as planned: spread, then closed; over the close (which
  // the plan makes at once) the same share of the way as physics closes it.
  const Frame open = BodyFrame(*measure, pair.scene_open_body);
  Frame planned_b = BodyFrame(*measure, pair.scene_closed_body);
  if (w.arms[arm].held == kHeldPairOpen) {
    planned_b = open;
  } else {
    const double k = PairClosed(w.t);
    planned_b.p = open.p + k * (planned_b.p - open.p);
  }
  const auto [mm_a, deg_a] =
      ModuleError(BodyFrame(*measure, scene_held_body), BodyFrame(*data, module_body));
  const auto [mm_b, deg_b] = ModuleError(planned_b, BodyFrame(*data, pair.body));
  return {std::max(mm_a, mm_b), std::max(deg_a, deg_b)};
}

void PhysicsRun::Impl::PairAdjust(const WorldAt& w, mjData* d) const {
  if (!pair.both) return;
  if (PairHeld(w)) {
    // The held pair's geoms, each module's where physics has it.
    const std::vector<int>& geoms = scene->handles().arms[arm].held_geoms.at(w.arms[arm].held);
    const int body_b =
        w.arms[arm].held == kHeldPairOpen ? pair.scene_open_body : pair.scene_closed_body;
    std::vector<int> a, b;
    for (const int g : geoms) {
      (scene->model().geom_bodyid[g] == scene_held_body ? a : b).push_back(g);
    }
    MoveGeoms(d, a, BodyFrame(*d, scene_held_body), BodyFrame(*data, module_body));
    MoveGeoms(d, b, BodyFrame(*d, body_b), BodyFrame(*data, pair.body));
    return;
  }
  const Built built = player->BuiltAt(w);
  if (std::find(built.modules.begin(), built.modules.end(), pair.module) == built.modules.end()) {
    return;
  }
  Frame set = BodyFrame(*data, pair.body);
  set.p -= w.stage_offset;
  MoveGeoms(d, pair.scene_set_geoms, BodyFrame(*d, pair.scene_set_body), set);
}

void PhysicsRun::Impl::AppendBaseWrench(double t) {
  const char* path = std::getenv("SBA_BASE_WRENCH");
  if (path == nullptr || path[0] == '\0' || layout->arms[arm].model != "kr210_r2700_2") return;
  const mjModel* m = model.get();
  int link1 = -1;
  for (int j = 0; j < m->njnt; ++j) {
    if (m->jnt_qposadr[j] == handles.arms[arm].qpos[0]) link1 = m->jnt_bodyid[j];
  }
  if (link1 < 0) return;
  const int base = m->body_parentid[link1];
  // On a copy, so that the run itself is the same with or without the file.
  mjData* d = mj_copyData(nullptr, m, data.get());
  mj_forward(m, d);
  mj_rnePostConstraint(m, d);
  const double* c = d->subtree_com + 3 * m->body_rootid[link1];
  const double* o = d->xpos + 3 * base;
  const double* w = d->cfrc_int + 6 * link1;  // [torque about c, force]: base on link 1.
  const double f[3] = {w[3], w[4], w[5]};
  const double r[3] = {c[0] - o[0], c[1] - o[1], c[2] - o[2]};
  const double mo[3] = {w[0] + r[1] * f[2] - r[2] * f[1], w[1] + r[2] * f[0] - r[0] * f[2],
                        w[2] + r[0] * f[1] - r[1] * f[0]};
  const WorldAt at = player->At(t);
  const Segment& s = plan->arms[arm].segments[at.arms[arm].segment];
  const std::string& name = layout->arms[arm].name;
  if (FILE* out = std::fopen(path, "a"); out != nullptr) {
    if (!wrench_base_printed)
      std::fprintf(out, "B,%s,%.5f,%.5f,%.5f\n", name.c_str(), o[0], o[1], o[2]);
    std::fprintf(out, "W,%s,%d,%s,%s,%.4f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f\n", name.c_str(), s.step,
                 s.kind.c_str(), s.held.empty() ? "-" : s.held.c_str(), t, -f[0], -f[1], -f[2],
                 -mo[0], -mo[1], -mo[2]);
    std::fclose(out);
  }
  wrench_base_printed = true;
  mj_deleteData(d);
}

SetDown PhysicsRun::Impl::SetDownOf(int scene_set, int physics_body) const {
  mj_kinematics(&scene->model(), measure.get());
  Frame designed = BodyFrame(*measure, scene_set);
  designed.p += stage_offset;  // The scene's bay is the first stage's.
  const Frame physics = BodyFrame(*data, physics_body);
  const Eigen::Vector3d dp = designed.r.transpose() * (physics.p - designed.p);
  const Eigen::Matrix3d dr = designed.r.transpose() * physics.r;
  SetDown s;
  s.across_mm = dp.x() * 1e3;
  s.along_mm = dp.y() * 1e3;
  s.height_mm = dp.z() * 1e3;
  s.offset_mm = std::hypot(dp.x(), dp.y()) * 1e3;
  // Modulo a half turn, for the module's symmetry (ModuleError).
  double yaw = std::atan2(dr(1, 0), dr(0, 0));
  if (yaw > std::numbers::pi / 2.0) yaw -= std::numbers::pi;
  if (yaw <= -std::numbers::pi / 2.0) yaw += std::numbers::pi;
  s.yaw_deg = yaw * kRadToDeg;
  return s;
}

PhysicsResult PhysicsRun::Impl::FinishPair() {
  PhysicsResult& out = result;
  // The four steps' figures, widened over their segments.
  std::map<int, PhysicsFigures> steps;
  for (const int n : {out.take_step, pair.take->number, out.set_step, pair.set->number}) {
    steps[n].step = n;
    steps[n].kind = "step";
  }
  for (const auto& [index, f] : by_segment) {
    out.segments.push_back(f);
    AppendSegmentTorque(plan->arms[arm].name, f);
    if (auto it = steps.find(f.step); it != steps.end()) Widen(&it->second, f);
  }
  for (const StepTime& s : plan->steps) {
    if (auto it = steps.find(s.number); it != steps.end()) {
      it->second.t0 = s.start;
      it->second.t1 = s.end;
    }
  }
  // The settling's torque is the hold's, the pair's second set.
  PhysicsFigures& hold = steps[pair.set->number];
  for (int j = 0; j < 7; ++j)
    hold.torque_ratio[j] = std::max(hold.torque_ratio[j], out.settle.torque_ratio[j]);
  out.steps.clear();
  for (const auto& [n, f] : steps) out.steps.push_back(f);
  out.settle.step = pair.set->number;
  out.settle.t0 = out.settle.t1 = end;
  out.set_down = SetDownOf(scene_set_body, module_body);
  out.pair_module = pair.module;
  out.pair_take = pair.take->index;
  out.pair_set_down = SetDownOf(pair.scene_set_body, pair.body);
  out.pair_grip_offset_mm = pair.grip_offset_mm;

  // The record: two takes, each module with its own take and set.
  PhysicsRecord& rec = out.record;
  rec.layout = layout->name;
  rec.clearance_m = report_->clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * kRadToDeg;
  auto round = [](double v) { return std::round(v / 1e-4) * 1e-4; };
  auto rounded = [&](const SetDown& s) {
    return SetDown{round(s.offset_mm), round(s.across_mm), round(s.along_mm), round(s.yaw_deg),
                   round(s.height_mm)};
  };
  PhysicsTake a, b;
  a.module = out.module;
  a.take = out.take;
  a.set_down = rounded(out.set_down);
  a.grip = GripOf(0);
  a.steps = {RecordStep(steps[out.take_step]), RecordStep(steps[out.set_step])};
  b.module = pair.module;
  b.take = pair.take->index;
  b.set_down = rounded(out.pair_set_down);
  b.grip = GripOf(1);
  b.steps = {RecordStep(steps[pair.take->number]), RecordStep(steps[pair.set->number])};
  rec.takes = {a, b};
  for (PhysicsTake& take : rec.takes) {
    for (PhysicsStep& s : take.steps) s.counted = StepCounts(rec, take, s);
  }
  rec.counted_s = CountedSeconds(rec);
  out.ok = true;
  return out;
}

}  // namespace cell::layout
