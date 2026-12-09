// A run in physics as text: what //physics:run_physics prints, step by step and
// for the whole run. See physics/physics_run.h.

#include <cstdarg>
#include <cstdio>
#include <string>

#include "physics/physics_run.h"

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

}  // namespace

std::string PhysicsText(const PhysicsResult& r) {
  if (!r.ok) return "run_physics: " + r.error + "\n";
  if (r.rail >= 0) return PhysicsRailText(r);
  std::string t;
  const PhysicsRecord& rec = r.record;
  t += Fmt("layout %s, arm %s: module %d (module_take %d), steps %d and %d\n",
           r.layout.c_str(), r.arm.c_str(), r.module, r.take, r.take_step, r.set_step);
  t += Fmt("plan %s, layout %s\n", rec.plan_sha256.substr(0, 12).c_str(),
           rec.layout_sha256.substr(0, 12).c_str());
  t += Fmt("grip: tool tip %.4f mm from the glass\n", r.grip_offset_mm);
  if (r.pair_module >= 0) {
    t += Fmt("pair: frame 2 holds module %d (module_take %d), its centre %.4f mm from the glass\n",
             r.pair_module, r.pair_take, r.pair_grip_offset_mm);
  }
  t += "\nsegments (plan time; errors against the plan; clearance in physics and in the plan)\n";
  t += Fmt("%5s %-9s %10s %10s %9s %9s %9s %9s %10s %10s  %s\n", "step", "kind", "t0_s",
           "t1_s", "joint_mrad", "track_mm", "frame_mm", "frame_deg", "phys_m", "plan_m",
           "least pair in physics");
  auto row = [&](const PhysicsFigures& f, const char* kind) {
    return Fmt("%5d %-9s %10.3f %10.3f %9.4f %9.4f %9.4f %9.4f %10.6f %10.6f  %s%s\n", f.step,
               kind, f.t0, f.t1, f.joint_error_mrad, f.track_error_mm, f.frame_error_mm,
               f.frame_error_deg, f.clearance_m, f.plan_clearance_m, f.clearance_pair.c_str(),
               f.frame_is_module ? " [module frame]" : "");
  };
  for (const PhysicsFigures& f : r.segments) t += row(f, f.kind.c_str());
  t += row(r.settle, "settle");
  t += "\npeak torque over its limit (joints 1-6, track)\n";
  for (const PhysicsFigures& f : r.steps) {
    t += Fmt("  step %d:", f.step);
    for (int j = 0; j < 7; ++j) t += Fmt(" %.3f", f.torque_ratio[j]);
    t += "\n";
  }
  t += "\nsteps\n";
  for (const PhysicsTake& take : rec.takes) {
    for (const PhysicsStep& s : take.steps) {
      double track_mm = 0.0;
      for (const PhysicsFigures& f : r.steps) {
        if (f.step == s.number) track_mm = f.track_error_mm;
      }
      t += Fmt("  step %d (%s, %s): %.6f to %.6f s, planned %.6f s\n", s.number, s.what.c_str(),
               s.arm.c_str(), s.start_s, s.end_s, s.planned_s);
      t += Fmt("    largest joint tracking error %.4f mrad, track %.4f mm\n",
               s.max_joint_error_mrad, track_mm);
      t += Fmt("    largest Cartesian error %.4f mm, %.4f deg\n", s.max_frame_error_mm,
               s.max_frame_error_deg);
      t += Fmt("    least clearance in physics %.6f m at %.3f s (%s); the plan's %.6f m; "
               "against %.3f m\n",
               s.least_clearance_m, s.least_clearance_t, s.least_clearance_pair.c_str(),
               s.plan_least_clearance_m, rec.clearance_m);
    }
  }
  for (const PhysicsTake& take : rec.takes) {
    t += Fmt("\nset-down of module %d after release and settling: offset %.4f mm (across %.4f, "
             "along %.4f), yaw %.4f deg, height %.4f mm; the gate %.1f mm and %.2f deg\n",
             take.module, take.set_down.offset_mm, take.set_down.across_mm,
             take.set_down.along_mm, take.set_down.yaw_deg, take.set_down.height_mm,
             rec.gate_offset_mm, rec.gate_yaw_deg);
  }
  t += "\nthe rule: a step counts when its least clearance in physics is at least clearance_m "
       "and the module ends within the gate\n";
  for (const PhysicsTake& take : rec.takes) {
    for (const PhysicsStep& s : take.steps) {
      t += Fmt("  step %d: %s\n", s.number, s.counted ? "counts" : "does not count");
    }
  }
  t += Fmt("counted %.6f s of one_bay_s %.6f s: physics_share %.6f\n", rec.counted_s,
           r.one_bay_s, r.one_bay_s > 0.0 ? rec.counted_s / r.one_bay_s : 0.0);
  return t;
}

}  // namespace cell::layout
