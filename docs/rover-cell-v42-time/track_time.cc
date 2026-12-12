// Task 257, R1: each time-optimal move of a plan timed again by ToppTime
// (layout/layout_topp.h) as the planner timed it, then with the track's
// acceleration lifted, then with the track's acceleration, speed and servo
// force all lifted. The difference between the plan's time and the last is the
// move's track-limited seconds (the term 255's figures move). Prints one line
// a move: arm step t0 t1 planned_s replayed_s noaccel_s free_s.
//
//   track_time <layout name> [--plan PATH]   (LAYOUT_DIR, PLAN_DIR as torque_moves)
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"
#include "layout/layout_topp.h"
#include "layout/layout_torque.h"

namespace {
using namespace cell::layout;
std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}
}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: track_time <name> [--plan PATH]\n");
    return 2;
  }
  const std::string name = argv[1];
  std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  if (argc >= 4 && std::string(argv[2]) == "--plan") plan_path = argv[3];
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "track_time: %s\n", error.c_str());
    return 1;
  }
  std::ifstream in(plan_path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  if (!plan) {
    std::fprintf(stderr, "track_time: %s\n", error.c_str());
    return 1;
  }
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(*layout, paths, plan->figures.joint_margin_deg, &error);
  if (!scene) {
    std::fprintf(stderr, "track_time: %s\n", error.c_str());
    return 1;
  }
  int faults = 0;
  std::printf("# arm step t0 t1 planned_s replayed_s noaccel_s free_s\n");
  for (const ArmUse& arm : layout->arms) {
    if (!arm.track || !(arm.move_time_optimal > 0.0)) continue;
    std::unique_ptr<ArmDynamics> dyn = ArmDynamics::Create(*layout, paths, arm.name, &error);
    if (!dyn) {
      std::fprintf(stderr, "%s: %s\n", arm.name.c_str(), error.c_str());
      ++faults;
      continue;
    }
    const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm.name), plan->figures);
    ArmMotion noacc = motion;
    noacc.limits.acceleration[6] = 1e6;
    ArmMotion free = noacc;
    free.limits.velocity[6] = 1e6;
    const double track_force = dyn->limits()[6];
    for (const ArmPlan& ap : plan->arms) {
      if (ap.name != arm.name) continue;
      for (const Segment& s : ap.segments) {
        if (s.kind != "move" || s.path_speed.empty()) continue;
        std::vector<double> ps;
        double t_re = -1, t_na = -1, t_fr = -1;
        std::string why;
        if (!ToppTime(*dyn, s.path, s.tool, s.held, motion,
                      RoundedFigures(plan->figures, s.rounding), arm.move_time_optimal, &ps, &t_re,
                      &why)) {
          std::fprintf(stderr, "%s %d: %s\n", arm.name.c_str(), s.step, why.c_str());
          ++faults;
        }
        // A lifted timing that fails (one move of 791 on v42: "rest is not controllable") is
        // counted as the plan's own time: that move's track term is 0, said on stderr.
        if (!ToppTime(*dyn, s.path, s.tool, s.held, noacc,
                      RoundedFigures(plan->figures, s.rounding), arm.move_time_optimal, &ps, &t_na,
                      &why)) {
          std::fprintf(stderr, "%s %d, track lifted: %s; its track term counted 0\n",
                       arm.name.c_str(), s.step, why.c_str());
          t_na = s.planned_s;
        }
        // The track's servo force lifted too (an analysis tool: the object is not const).
        const_cast<std::array<double, 7>&>(dyn->limits())[6] = 1e9;
        if (!ToppTime(*dyn, s.path, s.tool, s.held, free, RoundedFigures(plan->figures, s.rounding),
                      arm.move_time_optimal, &ps, &t_fr, &why)) {
          std::fprintf(stderr, "%s %d, every track limit lifted: %s; its track term counted 0\n",
                       arm.name.c_str(), s.step, why.c_str());
          t_fr = s.planned_s;
        }
        const_cast<std::array<double, 7>&>(dyn->limits())[6] = track_force;
        std::printf("%s %d %.6f %.6f %.6f %.6f %.6f %.6f\n", arm.name.c_str(), s.step, s.t0, s.t1,
                    s.planned_s, t_re, t_na, t_fr);
      }
    }
  }
  std::fflush(stdout);
  return faults > 0 ? 1 : 0;
}
