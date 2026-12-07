// torque_steps: every gated arm's motor torque demand, step by step, by
// inverse dynamics along the committed plan (layout/scorecard_torque.h,
// ComputeStepTorque): the figures the motor torque gate takes its worst of.
//
//   torque_steps <name> [--bay B] [--smooth-legs] [--segments]
//
// One JSON object a line: {"arm", "step", "bay", "segments", "ratio": [j1..j6,
// track]}, unrounded to 6 decimals. Task 220 set the gate's limit from these
// beside a physics record's torque_ratio of the same steps
// (docs/rover-cell-r1/run220/offset.py). Exit 0 made, 1 could not, 2 wrong
// argument. The files come from LAYOUT_DIR and PLAN_DIR (set by BUILD.bazel).
// --smooth-legs: legs on the reference physics plays since task 228
// (layout/layout_leg_spline.h); without it, as the gate reads them.
// --segments: one line a segment instead, with "kind", "t0" and "topp_leg"
// (a leg with path speeds, task 268), beside SBA_SEGMENT_TORQUE's physics.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/scorecard_torque.h"

namespace {

std::string Dir(const char* env, const char* fallback) {
  const char* v = std::getenv(env);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

}  // namespace

int main(int argc, char** argv) {
  std::string name;
  int bay = -1;
  bool smooth_legs = false, by_segment = false;
  for (int i = 1; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--bay" && i + 1 < argc) {
      bay = std::atoi(argv[++i]);
    } else if (a == "--smooth-legs") {
      smooth_legs = true;
    } else if (a == "--segments") {
      by_segment = true;
    } else if (!a.empty() && a[0] != '-' && name.empty()) {
      name = a;
    } else {
      std::fprintf(stderr, "usage: torque_steps <name> [--bay B] [--smooth-legs] [--segments]\n");
      return 2;
    }
  }
  if (name.empty()) {
    std::fprintf(stderr, "usage: torque_steps <name> [--bay B] [--smooth-legs] [--segments]\n");
    return 2;
  }
  std::string error;
  const std::optional<cell::layout::Layout> layout =
      cell::layout::LoadLayout(Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json",
                               &error);
  if (!layout) {
    std::fprintf(stderr, "torque_steps: %s\n", error.c_str());
    return 1;
  }
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json",
                   std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<cell::layout::Plan> plan = cell::layout::PlanFromJson(text.str(), &error);
  if (!plan) {
    std::fprintf(stderr, "torque_steps: %s\n", error.c_str());
    return 1;
  }
  std::vector<cell::layout::SegmentTorque> segments;
  const std::optional<std::vector<cell::layout::StepTorque>> steps =
      cell::layout::ComputeStepTorque(*layout, *plan, cell::layout::ModelPaths::FromEnvironment(),
                                      &error, smooth_legs, &segments);
  if (!steps) {
    std::fprintf(stderr, "torque_steps: %s\n", error.c_str());
    return 1;
  }
  for (const cell::layout::SegmentTorque& s : segments) {
    if (!by_segment || (bay >= 0 && s.bay != bay)) continue;
    std::printf("{\"arm\": \"%s\", \"step\": %d, \"bay\": %d, \"kind\": \"%s\", \"t0\": %.6f, "
                "\"topp_leg\": %s, \"ratio\": [", s.arm.c_str(), s.step, s.bay, s.kind.c_str(), s.t0,
                s.topp_leg ? "true" : "false");
    for (int j = 0; j < 7; ++j) std::printf("%s%.6f", j == 0 ? "" : ", ", s.ratio[j]);
    std::printf("]}\n");
  }
  for (const cell::layout::StepTorque& s : *steps) {
    if (by_segment || (bay >= 0 && s.bay != bay)) continue;
    std::printf("{\"arm\": \"%s\", \"step\": %d, \"bay\": %d, \"segments\": %d, \"ratio\": [",
                s.arm.c_str(), s.step, s.bay, s.segments);
    for (int j = 0; j < 7; ++j) std::printf("%s%.6f", j == 0 ? "" : ", ", s.ratio[j]);
    std::printf("]}\n");
  }
  return 0;
}
