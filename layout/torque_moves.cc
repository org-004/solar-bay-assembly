// torque_moves: what each move of a layout's arms asks of its motors, by
// inverse dynamics (layout/layout_torque.h: mj_inverse along the timed move,
// the held part rigid), at the committed plan's timing and at full speed
// (run 187; the KR 20 and KR 10 arms since task 223).
//
//   bazel run --config=opt //layout:torque_moves -- <name> [--bay N] [--limit L] [--plan PATH]
//
// For every segment of bay N (default 0) of every arm on a track whose model
// has motor torque limits (KR 210, KR 20, KR 10; an arm without is named and
// skipped): the
// peak |force| over the motor's limit of joints 1 to 6 and the track,
//   - "plan": as the plan times it (the arm's speed_scale and the move's own);
//   - "full": a move timed at the datasheet's speeds (speed scale 1), and its
//     duration;
//   - "at L" (with --limit): the largest speed scale at which the move asks
//     at most L of every motor (ArmDynamics::LargestScale, what an arm's
//     move_torque_limit gives the planner) and the move's duration at it.
// Legs and work are given at the plan's timing only (a leg's own scale, under
// move_torque_limit, in the scale column).
// Then each step's peak over its segments (to set beside run_physics's
// "peak torque over its limit" of the same step) and a summary per arm.
// Exit 0 printed, 1 a fault, 2 usage.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"

namespace {

using namespace cell::layout;

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

int Usage() {
  std::fprintf(stderr,
               "usage: torque_moves <name> [--bay N] [--limit L] [--plan PATH]\n");
  return 2;
}

std::string Ratios(const TorqueDemand& d) {
  std::string s;
  char buf[32];
  for (int j = 0; j < 7; ++j) {
    std::snprintf(buf, sizeof(buf), " %5.3f", d.ratio[j]);
    s += buf;
  }
  std::snprintf(buf, sizeof(buf), "  %5.3f %s", d.Worst(),
                d.WorstAxis() == 6 ? "tr" : ("j" + std::to_string(d.WorstAxis() + 1)).c_str());
  return s + buf;
}

void Widen(TorqueDemand* into, const TorqueDemand& d) {
  for (int j = 0; j < 7; ++j) into->ratio[j] = std::max(into->ratio[j], d.ratio[j]);
}

}  // namespace

int main(int argc, char** argv) {
  std::string name, plan_path;
  int bay = 0;
  double limit = 0.0;
  for (int i = 1; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--bay" && i + 1 < argc) {
      bay = std::atoi(argv[++i]);
    } else if (a == "--limit" && i + 1 < argc) {
      limit = std::atof(argv[++i]);
      if (!(limit > 0.0 && limit <= 1.0)) return Usage();
    } else if (a == "--plan" && i + 1 < argc) {
      plan_path = argv[++i];
    } else if (!a.empty() && a[0] != '-' && name.empty()) {
      name = a;
    } else {
      return Usage();
    }
  }
  if (name.empty()) return Usage();
  if (plan_path.empty()) plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "torque_moves: %s\n", error.c_str());
    return 1;
  }
  std::ifstream in(plan_path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  if (!plan) {
    std::fprintf(stderr, "torque_moves: %s: %s\n", plan_path.c_str(), error.c_str());
    return 1;
  }
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
  if (!scene) {
    std::fprintf(stderr, "torque_moves: %s\n", error.c_str());
    return 1;
  }
  std::map<int, int> bay_of;
  for (const StepTime& s : plan->steps) bay_of[s.number] = s.bay;
  std::printf("layout %s, plan %s, bay %d; peak |force| over limit: j1 j2 j3 j4 j5 j6 track, "
              "worst\n",
              name.c_str(), plan_path.c_str(), bay);
  int faults = 0;
  for (const ArmUse& arm : layout->arms) {
    if (!arm.track) continue;
    std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(*layout, paths, arm.name, &error);
    if (!dynamics) {
      std::printf("\n%s (%s): skipped, no torque model: %s\n", arm.name.c_str(),
                  arm.model.c_str(), error.c_str());
      continue;
    }
    const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm.name), plan->figures);
    const ArmMotion full = ScaledMotion(motion, 1.0 / arm.speed_scale);
    std::printf("\n%s %s (speed_scale %.2f, move_torque_limit %.2f)\n", arm.name.c_str(),
                arm.model.c_str(), arm.speed_scale, arm.move_torque_limit);
    std::printf("%5s %-8s %-28s %-7s %5s %8s |%s |%8s%s |%s\n", "step", "kind", "from -> to",
                "held", "scale", "plan_s", "  plan: j1    j2    j3    j4    j5    j6    tr   worst",
                "full_s", "  full: j1    j2    j3    j4    j5    j6    tr   worst",
                limit > 0.0 ? " at limit: scale  s" : "");
    int moves = 0, over_plan = 0, over_full = 0;
    double plan_s = 0.0, full_s = 0.0, limit_s = 0.0;
    TorqueDemand worst_plan, worst_full;
    std::string over_steps;
    std::map<int, TorqueDemand> by_step;
    for (const ArmPlan& ap : plan->arms) {
      if (ap.name != arm.name) continue;
      for (const Segment& s : ap.segments) {
        if (s.kind == "wait" || s.path.empty()) continue;
        auto it = bay_of.find(s.step);
        if (it == bay_of.end() || it->second != bay) continue;
        TorqueDemand d;
        if (!dynamics->AlongSegment(s, motion, plan->figures, &d, &error)) {
          std::fprintf(stderr, "step %d %s: %s\n", s.step, s.kind.c_str(), error.c_str());
          ++faults;
          continue;
        }
        Widen(&by_step[s.step], d);
        Widen(&worst_plan, d);
        const std::string label = s.kind == "move" ? s.from + " -> " + s.to : "";
        if (s.kind != "move") {
          std::printf("%5d %-8s %-28s %-7s %5.2f %8.3f |%s |\n", s.step, s.kind.c_str(), "",
                      s.held.c_str(), s.speed_scale * arm.speed_scale, s.t1 - s.t0,
                      Ratios(d).c_str());
          continue;
        }
        ++moves;
        if (d.Worst() > 1.0) ++over_plan;
        plan_s += s.planned_s;
        TorqueDemand f;
        Segment one = s;
        one.speed_scale = 1.0;
        if (!dynamics->AlongSegment(one, full, plan->figures, &f, &error)) {
          std::fprintf(stderr, "step %d full: %s\n", s.step, error.c_str());
          ++faults;
          continue;
        }
        const double fs = MoveDuration(s.path, full, RoundedFigures(plan->figures, s.rounding));
        full_s += fs;
        Widen(&worst_full, f);
        if (f.Worst() > 1.0) {
          ++over_full;
          over_steps += " " + std::to_string(s.step) + "(" + s.held + ")";
        }
        std::string at;
        if (limit > 0.0) {
          double scale = 0.0;
          TorqueDemand l;
          if (dynamics->LargestScale(s.path, s.tool, s.held, full, plan->figures, limit, &scale,
                                     &l, &error)) {
            const double ls = MoveDuration(s.path, ScaledMotion(full, scale), RoundedFigures(plan->figures, s.rounding));
            limit_s += ls;
            char buf[64];
            std::snprintf(buf, sizeof(buf), " %5.2f %7.3f", scale, ls);
            at = buf;
          } else {
            at = " " + error;
          }
        }
        std::printf("%5d %-8s %-28s %-7s %5.2f %8.3f |%s |%8.3f%s |%s\n", s.step, "move",
                    label.substr(0, 28).c_str(), s.held.c_str(),
                    s.speed_scale * arm.speed_scale, s.planned_s, Ratios(d).c_str(), fs,
                    Ratios(f).c_str(), at.c_str());
      }
    }
    std::printf("\neach step's peak over its segments (plan timing)\n");
    for (const auto& [step, d] : by_step) std::printf("  step %4d:%s\n", step, Ratios(d).c_str());
    std::printf("\n%s bay %d: %d moves; at the plan's timing %d over 1.0, worst%s; moving %.3f s\n",
                arm.name.c_str(), bay, moves, over_plan, Ratios(worst_plan).c_str(), plan_s);
    std::printf("%s bay %d: at full speed %d over 1.0, worst%s; moving %.3f s; over:%s\n",
                arm.name.c_str(), bay, over_full, Ratios(worst_full).c_str(), full_s,
                over_steps.empty() ? " none" : over_steps.c_str());
    if (limit > 0.0) {
      std::printf("%s bay %d: each move at its largest scale under %.2f: moving %.3f s\n",
                  arm.name.c_str(), bay, limit, limit_s);
    }
  }
  return faults == 0 ? 0 : 1;
}
