// A pin arm's hole steps of one module in physics (run 081): the record of a
// run of them, by the hole gate of src/physics_record.h, and their text
// (src/physics_run.h). The run itself is PhysicsRun's (src/physics_run.cc,
// options.holes), which drives the arm and measures the tool against each
// hole; what is here reads no pose out of the simulation. Also the step of
// a record from a step's figures, which every kind of run shares.

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <map>
#include <numbers>
#include <string>
#include <utility>
#include <vector>

#include "src/bay_hardware.h"
#include "src/layout_check.h"
#include "src/physics_record.h"
#include "src/physics_run.h"

namespace cell::layout {
namespace {

std::string Fmt(const char* format, ...) {
  char buffer[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

double Round(double v, double unit) { return std::round(v / unit) * unit; }

}  // namespace

PhysicsStep RecordedStep(const Plan& plan, const PhysicsFigures& f) {
  PhysicsStep s;
  s.number = f.step;
  for (const StepTime& t : plan.steps) {
    if (t.number == f.step) {
      s.what = t.what;
      s.arm = t.arm;
      s.start_s = t.start;
      s.end_s = t.end;
    }
  }
  s.planned_s = s.end_s - s.start_s;
  s.max_joint_error_mrad = Round(f.joint_error_mrad, 1e-4);
  s.max_frame_error_mm = Round(f.frame_error_mm, 1e-4);
  s.max_frame_error_deg = Round(f.frame_error_deg, 1e-4);
  s.least_clearance_m = Round(f.clearance_m, 1e-6);
  s.least_clearance_pair = f.clearance_pair;
  s.least_clearance_t = Round(f.clearance_t, 1e-6);
  s.plan_least_clearance_m = Round(f.plan_clearance_m, 1e-6);
  return s;
}

PhysicsResult HoleResult(PhysicsResult out, const std::vector<PhysicsFigures>& segments,
                         const std::map<int, std::pair<int, int>>& holes, const Plan& plan,
                         double clearance_m) {
  std::map<int, PhysicsFigures> by_step;
  for (const PhysicsFigures& f : segments) {
    out.segments.push_back(f);
    PhysicsFigures& into = by_step[f.step];
    into.step = f.step;
    into.kind = "step";
    // Widen, for the figures a hole step's record holds.
    into.joint_error_mrad = std::max(into.joint_error_mrad, f.joint_error_mrad);
    into.track_error_mm = std::max(into.track_error_mm, f.track_error_mm);
    into.frame_error_mm = std::max(into.frame_error_mm, f.frame_error_mm);
    into.frame_error_deg = std::max(into.frame_error_deg, f.frame_error_deg);
    if (f.clearance_m < into.clearance_m) {
      into.clearance_m = f.clearance_m;
      into.clearance_pair = f.clearance_pair;
      into.clearance_t = f.clearance_t;
    }
    into.plan_clearance_m = std::min(into.plan_clearance_m, f.plan_clearance_m);
    for (int j = 0; j < 7; ++j) {
      into.torque_ratio[j] = std::max(into.torque_ratio[j], f.torque_ratio[j]);
    }
    into.joint_ratio = std::max(into.joint_ratio, f.joint_ratio);
    into.hole_across_mm = std::max(into.hole_across_mm, f.hole_across_mm);
    into.hole_along_mm = std::max(into.hole_along_mm, f.hole_along_mm);
    into.hole_tilt_deg = std::max(into.hole_tilt_deg, f.hole_tilt_deg);
  }
  PhysicsRecord& rec = out.record;
  rec.layout = out.layout;
  rec.clearance_m = clearance_m;
  rec.gate_offset_mm = bay::kGateOffset * 1e3;
  rec.gate_yaw_deg = bay::kGateYaw * 180.0 / std::numbers::pi;
  rec.hole_gate = HolePlay();
  for (auto& [number, f] : by_step) {
    auto hole = holes.find(number);
    if (hole == holes.end()) continue;
    PhysicsHoleStep h;
    h.module = hole->second.first;
    h.hole = hole->second.second;
    h.step = RecordedStep(plan, f);
    f.t0 = h.step.start_s;
    f.t1 = h.step.end_s;
    out.steps.push_back(f);
    for (int j = 0; j < 7; ++j) h.torque_ratio[j] = Round(f.torque_ratio[j], 1e-4);
    h.joint_ratio = Round(f.joint_ratio, 1e-4);
    h.pose = {Round(f.hole_across_mm, 1e-4), Round(f.hole_along_mm, 1e-4),
              Round(f.hole_tilt_deg, 1e-4)};
    rec.holes.push_back(h);
  }
  for (PhysicsHoleStep& h : rec.holes) h.step.counted = HoleStepCounts(rec, h);
  rec.counted_s = CountedSeconds(rec);
  out.ok = rec.holes.size() == holes.size();
  if (!out.ok) {
    out.error = Fmt("the run measured %zu of %zu hole steps", rec.holes.size(), holes.size());
  }
  return out;
}

std::string HoleTable(const PhysicsRecord& rec) {
  const HoleGate& g = rec.hole_gate;
  std::string t = Fmt(
      "the hole steps: %zu (clearance against %.3f m, motors and joints below their limits, "
      "the tool at its hole within across %.4f mm, along %.4f mm, tilt %.4f deg)\n",
      rec.holes.size(), rec.clearance_m, g.across_mm, g.along_mm, g.tilt_deg);
  t += Fmt("%5s %-10s %10s %10s %9s %9s %9s %7s %4s %7s %7s  %-6s %s\n", "step", "what",
           "planned_s", "clear_m", "across_mm", "along_mm", "tilt_deg", "torque", "j_no",
           "joint", "track", "counts", "least pair");
  for (const PhysicsHoleStep& h : rec.holes) {
    int worst = 0;
    for (int j = 1; j < 6; ++j) {
      if (h.torque_ratio[j] > h.torque_ratio[worst]) worst = j;
    }
    t += Fmt("%5d %-10s %10.6f %10.6f %9.4f %9.4f %9.4f %7.4f %4d %7.4f %7.4f  %-6s %s\n",
             h.step.number, h.step.what.c_str(), h.step.planned_s, h.step.least_clearance_m,
             h.pose.across_mm, h.pose.along_mm, h.pose.tilt_deg, h.torque_ratio[worst],
             worst + 1, h.joint_ratio, h.torque_ratio[6],
             HoleStepCounts(rec, h) ? "yes" : "no", h.step.least_clearance_pair.c_str());
  }
  return t;
}

std::string PhysicsHoleText(const PhysicsResult& r) {
  if (!r.ok) return "run_physics: " + r.error + "\n";
  const PhysicsRecord& rec = r.record;
  std::string t = Fmt("layout %s, arm %s: the hole steps of module %d, steps %d to %d\n",
                      r.layout.c_str(), r.arm.c_str(), r.holes, r.take_step, r.set_step);
  t += Fmt("plan %s, layout %s\n", rec.plan_sha256.substr(0, 12).c_str(),
           rec.layout_sha256.substr(0, 12).c_str());
  t += "\nsegments (plan time; errors against the plan; clearance in physics and in the plan; "
       "the tool at its hole in work)\n";
  t += Fmt("%-9s %5s %10s %10s %9s %9s %9s %10s %10s %9s %7s  %s\n", "kind", "step", "t0_s",
           "t1_s", "joint_mrad", "track_mm", "frame_mm", "phys_m", "plan_m", "across_mm",
           "joint", "least pair in physics");
  for (const PhysicsFigures& f : r.segments) {
    t += Fmt("%-9s %5d %10.3f %10.3f %9.4f %9.4f %9.4f %10.6f %10.6f %9.4f %7.4f  %s\n",
             f.kind.c_str(), f.step, f.t0, f.t1, f.joint_error_mrad, f.track_error_mm,
             f.frame_error_mm, f.clearance_m, f.plan_clearance_m, f.hole_across_mm,
             f.joint_ratio, f.clearance_pair.c_str());
  }
  t += HoleTable(rec);
  t += Fmt("counted %.6f s of one_bay_s %.6f s: physics_share %.6f\n", rec.counted_s,
           r.one_bay_s, r.one_bay_s > 0.0 ? rec.counted_s / r.one_bay_s : 0.0);
  return t;
}

int BayHoleModule(const Layout& layout, const ModelPaths& paths, std::string* error) {
  const CheckReport report = CheckLayout(layout, paths);
  if (!report.error.empty()) {
    *error = report.error;
    return -1;
  }
  int module = -1;
  for (const BayStep& s : report.steps) {
    if (s.kind == "module_set") module = s.index;
  }
  if (module < 0) *error = "the bay has no module set";
  return module;
}

}  // namespace cell::layout
