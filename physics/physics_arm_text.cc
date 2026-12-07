// The whole bay in physics and its text (physics/physics_arm.h, run 204):
// RunPhysicsAll and PhysicsAllText.

#include <algorithm>
#include <array>
#include <cstdarg>
#include <cstdio>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include "layout/layout_model.h"
#include "layout/layout_plan_stages.h"
#include "physics/physics_arm.h"
#include "physics/physics_record.h"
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

// A step of the record, wherever it is held, with whether it counts and,
// when it does not, why.
struct Judged {
  const PhysicsStep* step = nullptr;
  bool counts = false;
  std::string why;
};

std::vector<Judged> AllSteps(const PhysicsRecord& rec) {
  std::vector<Judged> out;
  auto motors = [&](const PhysicsStep& s, std::array<double, 7> torque, std::string* why) {
    if (s.torque_ratio) {
      for (int j = 0; j < 7; ++j) torque[j] = std::max(torque[j], (*s.torque_ratio)[j]);
    }
    for (int j = 0; j < 7; ++j) {
      if (torque[j] >= 1.0) {
        *why += Fmt("%s%s at its limit (%.4f)", why->empty() ? "" : "; ",
                    j == 6 ? "the track's motor" : Fmt("joint %d's motor", j + 1).c_str(), torque[j]);
      }
    }
  };
  auto clearance = [&](const PhysicsStep& s, std::string* why) {
    if (s.least_clearance_m < rec.clearance_m) {
      *why += Fmt("%sclearance %.6f m under %.3f m at %.3f s (%s)", why->empty() ? "" : "; ",
                  s.least_clearance_m, rec.clearance_m, s.least_clearance_t,
                  s.least_clearance_pair.c_str());
    }
  };
  for (const PhysicsTake& take : rec.takes) {
    for (const PhysicsStep& s : take.steps) {
      Judged j{&s, StepCounts(rec, take, s), ""};
      clearance(s, &j.why);
      motors(s, {}, &j.why);
      if (take.set_down.offset_mm > rec.gate_offset_mm ||
          std::abs(take.set_down.yaw_deg) > rec.gate_yaw_deg) {
        j.why += Fmt("%smodule %d set down %.4f mm and %.4f deg off (a drop: gate %.1f mm, %.2f deg)",
                     j.why.empty() ? "" : "; ", take.module, take.set_down.offset_mm,
                     take.set_down.yaw_deg, rec.gate_offset_mm, rec.gate_yaw_deg);
      }
      out.push_back(j);
    }
  }
  for (const PhysicsRailSet& set : rec.rails) {
    Judged j{&set.step, RailSetCounts(rec, set), ""};
    clearance(set.step, &j.why);
    motors(set.step, set.torque_ratio, &j.why);
    const RailGate& g = rec.rail_gate;
    const RailSetPose& p = set.pose;
    if (std::abs(p.across_mm) > g.across_mm || std::abs(p.along_mm) > g.along_mm ||
        std::abs(p.round_deg) > g.round_deg || std::abs(p.yaw_deg) > g.yaw_deg) {
      j.why += Fmt("%srail %d settled outside its play (across %.4f, along %.4f mm, round %.4f, "
                   "yaw %.4f deg: a drop)",
                   j.why.empty() ? "" : "; ", set.rail, p.across_mm, p.along_mm, p.round_deg,
                   p.yaw_deg);
    }
    out.push_back(j);
  }
  for (const PhysicsStep& s : rec.arm_steps) {
    Judged j{&s, ArmStepCounts(rec, s), ""};
    clearance(s, &j.why);
    motors(s, {}, &j.why);
    out.push_back(j);
  }
  std::stable_sort(out.begin(), out.end(),
                   [](const Judged& a, const Judged& b) { return a.step->number < b.step->number; });
  return out;
}

std::vector<std::pair<double, double>> SpansOf(const PhysicsStep& s) {
  if (s.spans) return *s.spans;
  return {{s.start_s, s.end_s}};
}

// Joined, sorted intervals.
std::vector<std::pair<double, double>> Union(std::vector<std::pair<double, double>> spans) {
  std::sort(spans.begin(), spans.end());
  std::vector<std::pair<double, double>> out;
  for (const auto& [a, b] : spans) {
    if (!out.empty() && a <= out.back().second) {
      out.back().second = std::max(out.back().second, b);
    } else if (b > a) {
      out.emplace_back(a, b);
    }
  }
  return out;
}

bool Inside(const std::vector<std::pair<double, double>>& spans, double t) {
  for (const auto& [a, b] : spans) {
    if (a <= t && t < b) return true;
  }
  return false;
}

std::string MotorText(const std::array<double, 7>& r, int* worst) {
  *worst = 0;
  for (int j = 1; j < 7; ++j) {
    if (r[j] > r[*worst]) *worst = j;
  }
  return *worst == 6 ? "track" : Fmt("j%d", *worst + 1);
}

}  // namespace

PhysicsAllResult RunPhysicsAll(const Layout& layout, const Plan& plan, const PhysicsWorld& world,
                               const ModelPaths& paths, const PhysicsOptions& options,
                               const std::vector<int>& takes, const std::vector<int>& rails,
                               const std::vector<ArmChain>& chains, const std::string& command,
                               const std::string& layout_sha256, const std::string& plan_sha256) {
  PhysicsAllResult out;
  out.bay = RunPhysicsTakes(layout, plan, world, paths, options, takes, rails, command,
                            layout_sha256, plan_sha256);
  if (!out.bay.ok) return out;
  for (const ArmChain& c : chains) {
    out.chains.push_back(RunArmChain(layout, plan, world, paths, options, c));
    if (!out.chains.back().ok) {
      out.bay.ok = false;
      out.bay.error = out.chains.back().error;
      return out;
    }
  }
  PhysicsRecord rec = out.bay.record;
  const std::vector<PhysicsStep> steps = ArmStepsOf(plan, world.report, layout, out.chains);
  rec.arm_steps.insert(rec.arm_steps.end(), steps.begin(), steps.end());
  std::optional<PhysicsRecord> joined = JoinPhysicsRecords({rec}, command, &out.bay.error);
  if (!joined) {
    out.bay.ok = false;
    return out;
  }
  out.bay.record = *joined;
  return out;
}

std::string PhysicsAllText(const PhysicsAllResult& r, const Layout& layout, const Plan& plan,
                           const CheckReport& report) {
  if (!r.bay.ok) return "run_physics: " + r.bay.error + "\n";
  const PhysicsRecord& rec = r.bay.record;
  std::string t = PhysicsBayText(r.bay);
  std::map<int, const BayStep*> bay_step;
  for (const BayStep& s : report.steps) bay_step[s.number] = &s;
  auto stage_of = [&](int number) {
    auto it = bay_step.find(number);
    return it == bay_step.end() ? 0 : StageIndexOf(layout, *it->second) + 1;
  };

  // The chains and the arm steps.
  t += Fmt("\nthe chains of the other steps (physics/physics_arm.h): %zu\n", r.chains.size());
  t += Fmt("%-14s %5s %11s %11s %9s %9s\n", "arm", "stage", "start_s", "end_s", "segments", "steps");
  for (const ArmChainResult& c : r.chains) {
    t += Fmt("%-14s %5d %11.6f %11.6f %9zu %9zu\n", c.chain.name.c_str(), c.chain.stage + 1,
             c.chain.start, c.chain.end, c.segments.size(), c.steps.size());
  }
  t += Fmt("\nthe arm steps: %zu (clearance against %.3f m, every motor below its limit; counted "
           "seconds are the step's spans)\n",
           rec.arm_steps.size(), rec.clearance_m);
  t += Fmt("%5s %-13s %-22s %5s %11s %10s %10s %9s %9s %10s %7s %5s  %-6s %s\n", "step", "arm",
           "what", "stage", "start_s", "planned_s", "spans_s", "joint", "frame_mm", "clear_m",
           "motor", "of", "counts", "least pair");
  for (const PhysicsStep& s : rec.arm_steps) {
    double spans = 0.0;
    for (const auto& [a, b] : SpansOf(s)) spans += b - a;
    int worst = 0;
    std::string of = s.torque_ratio ? MotorText(*s.torque_ratio, &worst) : "-";
    t += Fmt("%5d %-13s %-22s %5d %11.6f %10.6f %10.6f %9.4f %9.4f %10.6f %7.4f %5s  %-6s %s\n",
             s.number, s.arm.c_str(), s.what.c_str(), stage_of(s.number), s.start_s, s.planned_s,
             spans, s.max_joint_error_mrad, s.max_frame_error_mm, s.least_clearance_m,
             s.torque_ratio ? (*s.torque_ratio)[worst] : 0.0, of.c_str(),
             ArmStepCounts(rec, s) ? "yes" : "no", s.least_clearance_pair.c_str());
  }

  // Each arm's worst over every step run (R4 of task 204).
  const std::vector<Judged> all = AllSteps(rec);
  struct Worst {
    int steps = 0;
    std::set<int> stages;
    double joint = 0.0, frame = 0.0, clearance = 1e9, torque = 0.0;
    int joint_step = 0, frame_step = 0, clearance_step = 0, torque_step = 0;
    std::string pair, axis = "-";
  };
  std::map<std::string, Worst> worst;
  for (const Judged& j : all) {
    const PhysicsStep& s = *j.step;
    Worst& w = worst[s.arm];
    ++w.steps;
    w.stages.insert(stage_of(s.number));
    if (s.max_joint_error_mrad > w.joint) {
      w.joint = s.max_joint_error_mrad;
      w.joint_step = s.number;
    }
    if (s.max_frame_error_mm > w.frame) {
      w.frame = s.max_frame_error_mm;
      w.frame_step = s.number;
    }
    if (s.least_clearance_m < w.clearance) {
      w.clearance = s.least_clearance_m;
      w.clearance_step = s.number;
      w.pair = s.least_clearance_pair;
    }
    std::optional<std::array<double, 7>> torque = s.torque_ratio;
    for (const PhysicsRailSet& set : rec.rails) {
      if (&set.step == &s) torque = set.torque_ratio;
    }
    if (torque) {
      int k = 0;
      const std::string axis = MotorText(*torque, &k);
      if ((*torque)[k] > w.torque) {
        w.torque = (*torque)[k];
        w.torque_step = s.number;
        w.axis = axis;
      }
    }
  }
  t += "\neach arm's worst over the steps run: joint tracking error, Cartesian error (part or "
       "tool point), least clearance, motor force over its limit\n";
  t += Fmt("%-14s %5s %-7s %10s %5s %9s %5s %10s %5s %7s %5s %5s  %s\n", "arm", "steps", "stages",
           "joint_mrad", "step", "frame_mm", "step", "clear_m", "step", "motor", "axis", "step",
           "least pair");
  for (const auto& [arm, w] : worst) {
    std::string stages;
    for (const int s : w.stages) stages += (stages.empty() ? "" : ",") + std::to_string(s);
    t += Fmt("%-14s %5d %-7s %10.4f %5d %9.4f %5d %10.6f %5d %7.4f %5s %5d  %s\n", arm.c_str(),
             w.steps, stages.c_str(), w.joint, w.joint_step, w.frame, w.frame_step, w.clearance,
             w.clearance_step, w.torque, w.axis.c_str(), w.torque_step, w.pair.c_str());
  }

  // Each track's peak following error and force over every segment run, the
  // takes', sets' (their settling included) and chains' (task 255).
  struct TrackPeak {
    double error_mm = 0.0, ratio = 0.0;
    int error_step = 0, ratio_step = 0;
  };
  std::map<std::string, TrackPeak> peaks;
  auto widen = [&](const std::string& arm, const PhysicsFigures& f) {
    TrackPeak& p = peaks[arm];
    if (f.track_error_mm > p.error_mm) {
      p.error_mm = f.track_error_mm;
      p.error_step = f.step;
    }
    if (f.torque_ratio[6] > p.ratio) {
      p.ratio = f.torque_ratio[6];
      p.ratio_step = f.step;
    }
  };
  for (const PhysicsResult& run : r.bay.runs) {
    for (const PhysicsFigures& f : run.segments) widen(run.arm, f);
    widen(run.arm, run.settle);
  }
  for (const ArmChainResult& c : r.chains) {
    for (const PhysicsFigures& f : c.segments) widen(c.chain.name, f);
  }
  t += "\neach track's peak following error and servo force over the segments run (its limit "
       "track.force_n, else 6,000 N)\n";
  t += Fmt("%-14s %9s %5s %9s %9s %7s %5s\n", "arm", "track_mm", "step", "force_n", "limit_n",
           "ratio", "step");
  for (const ArmUse& a : layout.arms) {
    auto it = peaks.find(a.name);
    if (!a.track || it == peaks.end()) continue;
    const TrackPeak& p = it->second;
    const double limit = TrackForce(*a.track);
    t += Fmt("%-14s %9.4f %5d %9.1f %9.1f %7.4f %5d\n", a.name.c_str(), p.error_mm, p.error_step,
             p.ratio * limit, limit, p.ratio, p.ratio_step);
  }

  // The steps physics finds infeasible.
  int bad = 0;
  std::string lines;
  for (const Judged& j : all) {
    if (j.counts) continue;
    ++bad;
    const PhysicsStep& s = *j.step;
    lines += Fmt("  step %d (%s, %s, stage %d), plan %.6f to %.6f s: %s\n", s.number, s.what.c_str(),
                 s.arm.c_str(), stage_of(s.number), s.start_s, s.end_s,
                 j.why.empty() ? "does not count" : j.why.c_str());
  }
  t += Fmt("\nsteps run that physics finds infeasible: %d of %zu\n", bad, all.size()) + lines;

  // Bay 0's seconds that do not count, by kind (R6 of task 204).
  std::vector<std::pair<double, double>> counted, transfers, ways, failed;
  for (const Judged& j : all) {
    const std::vector<std::pair<double, double>> spans = SpansOf(*j.step);
    (j.counts ? counted : failed).insert((j.counts ? counted : failed).end(), spans.begin(),
                                         spans.end());
  }
  counted = Union(counted);
  double bay_start = 1e18, bay_end = -1e18;
  for (const StepTime& s : plan.steps) {
    if (s.bay != 0) continue;
    bay_start = std::min(bay_start, s.start);
    bay_end = std::max(bay_end, s.end);
    auto it = bay_step.find(s.number);
    const std::string kind = it == bay_step.end() ? "" : it->second->kind;
    if (kind == "transfer") transfers.emplace_back(s.start, s.end);
    if (kind == "tube_in" || kind == "bay_out") ways.emplace_back(s.start, s.end);
  }
  std::vector<std::pair<double, double>> dwell;
  std::set<double> cuts = {bay_start, bay_end};
  for (const ArmPlan& a : plan.arms) {
    for (const Segment& g : a.segments) {
      auto it = bay_step.find(g.step);
      if (it == bay_step.end() || g.t1 <= bay_start || g.t0 >= bay_end) continue;
      cuts.insert(g.t0);
      cuts.insert(g.t1);
      const std::string& k = it->second->kind;
      if (g.kind == "work" && (k == "locate" || k == "pin" || k == "swage" || k == "strap_bolt")) {
        dwell.emplace_back(g.t0, g.t1);
      }
    }
  }
  for (const auto& list : {counted, transfers, ways, failed}) {
    for (const auto& [a, b] : list) {
      cuts.insert(a);
      cuts.insert(b);
    }
  }
  std::map<std::string, double> by_kind;
  const std::vector<double> at(cuts.begin(), cuts.end());
  for (size_t i = 0; i + 1 < at.size(); ++i) {
    const double a = std::max(at[i], bay_start), b = std::min(at[i + 1], bay_end);
    if (!(b > a)) continue;
    const double mid = 0.5 * (a + b);
    if (Inside(counted, mid)) continue;
    const char* kind = Inside(transfers, mid) ? "transfers (the tube and the rover between stages)"
                       : Inside(ways, mid)    ? "rover drive (tube in, bay out)"
                       : Inside(failed, mid)  ? "steps run that do not count"
                       : Inside(dwell, mid)   ? "process dwell (locate, pin, swage, strap bolt)"
                                              : "other (clamp, release, every arm waiting)";
    by_kind[kind] += b - a;
  }
  double counted_s = 0.0;
  for (const auto& [a, b] : counted) counted_s += b - a;
  t += Fmt("\nbay 0's %.6f s: %.6f s counted, the rest by kind\n", plan.bay_planned_s, counted_s);
  for (const auto& [kind, s] : by_kind) t += Fmt("  %10.6f s  %s\n", s, kind.c_str());
  t += Fmt("counted %.6f s of one_bay_s %.6f s: physics_share %.6f\n", rec.counted_s,
           r.bay.one_bay_s, r.bay.one_bay_s > 0.0 ? rec.counted_s / r.bay.one_bay_s : 0.0);
  return t;
}

}  // namespace cell::layout
