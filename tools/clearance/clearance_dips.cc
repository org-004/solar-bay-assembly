// The clearance probe: how far clearance dips between the verifier's samples.
//
// It replays a committed plan with the verifier (VerifyPlan, schedule only,
// the edges check off since it does not depend on the interval) at a sample
// interval given on the command line instead of the plan's sample_s, and
// prints, from every distance the verifier measures at every sample (pairs
// near by design left out, as the verifier's least distances leave them
// out): the least over the whole plan, the number of samples with any pair
// below the clearance, the number of pair-samples below it, and for each step
// its least distance with the instant and the pair. Nothing committed is
// changed; the plan is read from PLAN_DIR and the layout from LAYOUT_DIR.
//
//   clearance_dips <layout name> <interval s> [<from s> <to s>]
//
// Output: lines "# key value" for the whole plan, then one tab-separated
// row per step: step, arm, t, distance, a, b, other arm; then rows "pair"
// with the same fields, the least of each pair within each step, for the
// pairs whose least is below 0.020 m (CLEARANCE_DIPS_PAIRS_BELOW to change it).
// CLEARANCE_DIPS_TRACE=<text>: also a row "trace" t, distance, a, b at every
// sample for each pair whose names contain the text.

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "src/layout.h"
#include "src/layout_plan.h"

using namespace cell::layout;

int main(int argc, char** argv) {
  if (argc != 3 && argc != 5) {
    std::fprintf(stderr, "usage: clearance_dips <layout name> <interval s> [<from s> <to s>]\n");
    return 2;
  }
  const std::string name = argv[1];
  const double interval = std::atof(argv[2]);
  const char* ldir = std::getenv("LAYOUT_DIR");
  const char* pdir = std::getenv("PLAN_DIR");
  const std::string lpath = std::string(ldir ? ldir : "layouts") + "/" + name + ".json";
  const std::string ppath = std::string(pdir ? pdir : "plans") + "/" + name + ".json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(lpath, &error);
  if (!layout) {
    std::fprintf(stderr, "clearance_dips: %s\n", error.c_str());
    return 2;
  }
  std::ifstream file(ppath, std::ios::binary);
  const std::string text((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
  const std::optional<Plan> plan = PlanFromJson(text, &error);
  if (!plan) {
    std::fprintf(stderr, "clearance_dips: %s: %s\n", ppath.c_str(), error.c_str());
    return 2;
  }
  const double clearance = plan->figures.clearance_m;
  const double tolerance = VerifyOptions{}.tolerance_m;
  const char* below_env = std::getenv("CLEARANCE_DIPS_PAIRS_BELOW");
  const double pairs_below = below_env ? std::atof(below_env) : 0.020;
  const char* trace_env = std::getenv("CLEARANCE_DIPS_TRACE");
  const std::string trace = trace_env ? trace_env : "";
  std::vector<std::string> traced;
  Closest least;
  std::map<int, Closest> by_step;
  std::map<std::pair<int, std::string>, Closest> by_pair;
  long samples = 0, samples_below = 0, pair_samples_below = 0, verifier_faults = 0;
  VerifyOptions o;
  o.edges = false;
  o.sample_s = interval;
  if (argc == 5) {
    o.from_s = std::atof(argv[3]);
    o.to_s = std::atof(argv[4]);
  }
  o.on_sample = [&](double t, const std::vector<Closest>& cs) {
    ++samples;
    bool below = false;
    for (const Closest& c0 : cs) {
      if (c0.by_design) continue;
      Closest c = c0;
      c.t = t;
      if (!trace.empty() && (c.a + "|" + c.b).find(trace) != std::string::npos) {
        char line[512];
        std::snprintf(line, sizeof line, "trace\t%.3f\t%.6f\t%s\t%s\n", t, c.distance,
                      c.a.c_str(), c.b.c_str());
        traced.push_back(line);
      }
      if (c.distance < clearance) {
        below = true;
        ++pair_samples_below;
      }
      if (c.distance < clearance - tolerance) ++verifier_faults;
      if (c.distance < least.distance) least = c;
      auto it = by_step.find(c.step);
      if (it == by_step.end() || c.distance < it->second.distance) by_step[c.step] = c;
      const std::pair<int, std::string> key{c.step, c.a + "|" + c.b};
      auto pt = by_pair.find(key);
      if (pt == by_pair.end() || c.distance < pt->second.distance) by_pair[key] = c;
    }
    if (below) ++samples_below;
  };
  const auto t0 = std::chrono::steady_clock::now();
  const VerifyReport r = VerifyPlan(*layout, ModelPaths::FromEnvironment(), *plan,
                                    Sha256OfFile(lpath), o);
  const double wall =
      std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  std::printf("# layout %s\n# interval_s %g\n# clearance_m %g\n# verify_ok %d\n# faults %zu\n",
              name.c_str(), interval, clearance, r.ok ? 1 : 0, r.faults.size());
  for (size_t i = 0; i < r.faults.size() && i < 12; ++i) {
    std::printf("# fault %s\n", r.faults[i].c_str());
  }
  std::printf("# samples %ld\n# samples_below %ld\n# pair_samples_below %ld\n"
              "# pair_samples_below_verifier %ld\n# wall_s %.1f\n",
              samples, samples_below, pair_samples_below, verifier_faults, wall);
  std::printf("# least %.6f step %d t %.3f arm %s other %s %s to %s\n", least.distance,
              least.step, least.t, least.arm.c_str(), least.other_arm.c_str(), least.a.c_str(),
              least.b.c_str());
  for (const auto& [step, c] : by_step) {
    std::printf("%d\t%s\t%.3f\t%.6f\t%s\t%s\t%s\n", step, c.arm.c_str(), c.t, c.distance,
                c.a.c_str(), c.b.c_str(), c.other_arm.c_str());
  }
  for (const auto& [key, c] : by_pair) {
    if (c.distance >= pairs_below) continue;
    std::printf("pair\t%d\t%s\t%.3f\t%.6f\t%s\t%s\t%s\n", key.first, c.arm.c_str(), c.t,
                c.distance, c.a.c_str(), c.b.c_str(), c.other_arm.c_str());
  }
  for (const std::string& line : traced) std::fputs(line.c_str(), stdout);
  return 0;
}
