// tack_stage_replay: runs again the tacked stages a count dumped (task 454).
//
//   SBA_TACK_DUMP=/tmp/stages.txt count_faults ...      (one line a module run)
//   tack_stage_replay /tmp/stages.txt [--clamp N] [--wind-scale K] [--gust V] [--only BAY:MODULE]
//                     [--trace] [--gate MM] [--pull-out N]
//
// Each line: bay, layout, module and the stage's input (physics/physics_tack.h,
// TackInputToJson), tab-separated. Prints each module's most lift of a finish
// hole while its rivet is in it and most pull on a set rivet, and how many
// modules pass the gate (0.67 mm) or the pull-out (1,000 N): the stage alone,
// without the count's other checks (the tip's capture, the joint), for a
// retained clamp's or a gust's sweep (R5). --gust V: every module's gust at
// 10 m V (times wind_height_factor 0.781), in its own drawn direction.
// --trace prints each millisecond.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>

#include "physics/physics_tack.h"

int main(int argc, char** argv) {
  using namespace cell::layout;
  if (argc < 2) {
    std::fprintf(stderr, "usage: tack_stage_replay FILE [--clamp N] [--wind-scale K] [--only BAY:MODULE] [--trace] "
                         "[--gate MM] [--pull-out N]\n");
    return 2;
  }
  double clamp = -1.0, wind_scale = 1.0, gate = 0.67, pull_out = 1000.0, gust = -1.0;
  std::string only;
  bool trace = false;
  for (int i = 2; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--clamp" && i + 1 < argc) clamp = std::atof(argv[++i]);
    else if (a == "--wind-scale" && i + 1 < argc) wind_scale = std::atof(argv[++i]);
    else if (a == "--only" && i + 1 < argc) only = argv[++i];
    else if (a == "--gust" && i + 1 < argc) gust = std::atof(argv[++i]);
    else if (a == "--gate" && i + 1 < argc) gate = std::atof(argv[++i]);
    else if (a == "--pull-out" && i + 1 < argc) pull_out = std::atof(argv[++i]);
    else if (a == "--trace") trace = true;
    else return 2;
  }
  std::ifstream file(argv[1]);
  std::string line;
  int modules = 0, lifted = 0, pulled = 0;
  while (std::getline(file, line)) {
    std::istringstream s(line);
    std::string bay, layout, module, json;
    std::getline(s, bay, '\t');
    std::getline(s, layout, '\t');
    std::getline(s, module, '\t');
    std::getline(s, json);
    if (!only.empty() && only != bay + ":" + module) continue;
    TackStageInput in;
    std::string error;
    if (!TackInputFromJson(json, &in, &error)) {
      std::fprintf(stderr, "tack_stage_replay: %s\n", error.c_str());
      return 1;
    }
    if (clamp >= 0.0) in.clamp_n = clamp;
    in.wind.wind_mps *= wind_scale;
    if (gust >= 0.0) in.wind.wind_mps = gust * 0.781;
    in.trace = trace;
    const TackStageResult r = RunTackStage(in);
    if (!r.ok) {
      std::fprintf(stderr, "tack_stage_replay: %s\n", r.error.c_str());
      return 1;
    }
    double lift = 0.0, pull = 0.0, after = 0.0;
    for (const auto& h : r.holes) {
      lift = std::max(lift, h.lift_mm);
      pull = std::max(pull, h.pull_n);
      after = std::max(after, h.after_mm);  // 515: the hole's move from the entry to the break.
    }
    ++modules;
    lifted += lift > gate;
    pulled += pull > pull_out;
    std::printf("%s %s %s lift %.4f pull %.1f slip %.4f rail %.5f wind %.2f after %.4f\n", bay.c_str(),
                layout.c_str(), module.c_str(), lift, pull, r.slip_mm, r.rail_lift_mm, in.wind.wind_mps, after);
  }
  std::printf("modules %d lifted %d pulled %d\n", modules, lifted, pulled);
  return 0;
}
