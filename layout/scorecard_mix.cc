// The owner's mix of bay types on a scorecard (layout/scorecard.h, Mix;
// layout/scorecard.md, "The mix"): seconds a module over three bays of 8
// modules and three of 9, from a 9-module layout's card and the committed
// plan of its 8-module twin, and the lower bound for the same mix from the
// two layouts' bound files (rover_cell/bound/, bound::Compute).
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_plan.h"
#include "layout/scorecard.h"
#include "rover_cell/bound/bound.h"

namespace cell::layout {

namespace {

constexpr int kModulesOfMix = 8 + 9;  // One bay of each type; three of each is the same ratio.

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

bool Exists(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return file.good();
}

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
}

double Round6(double v) { return std::round(v * 1e6) / 1e6; }

Measure Make(const std::string& name, const std::string& rank, std::optional<double> value,
             const std::string& known, const std::string& basis) {
  Measure m;
  m.name = name;
  m.rank = rank;
  if (value) m.value = Round6(*value);
  m.unit = "s";
  m.better = "lower";
  m.known = known;
  m.basis = basis;
  return m;
}

// bound_s of a bound file, or nothing when there is none.
std::optional<double> BoundOf(const std::string& path, std::string* sha, std::string* error) {
  if (!Exists(path)) return std::nullopt;
  *sha = Sha256OfFile(path);
  try {
    return bound::Compute(bound::ReadParams(path)).bound_s;
  } catch (const std::exception& e) {
    *error = path + ": " + e.what();
    return std::nullopt;
  }
}

std::string Fixed(double v, int decimals) {
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%.*f", decimals, v);
  return buf;
}

}  // namespace

std::optional<Mix> ComputeMix(const Scorecard& card, int bay_modules, std::string* error) {
  error->clear();
  if (bay_modules != 9) return std::nullopt;
  const Measure* cycle = FindMeasure(card, "cycle_s");
  if (cycle == nullptr || !cycle->value) return std::nullopt;
  Mix mix;
  mix.layout_m8 = card.layout + "_m8";
  const std::string layout_path = Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + mix.layout_m8 + ".json";
  const std::string plan_path = Dir("PLAN_DIR", "rover_cell/plans") + "/" + mix.layout_m8 + ".json";
  if (!Exists(layout_path) || !Exists(plan_path)) return std::nullopt;
  const std::optional<Layout> twin = LoadLayout(layout_path, error);
  if (!twin) return std::nullopt;
  if (BayModules(*twin) != 8) {
    *error = layout_path + " is a bay of " + std::to_string(BayModules(*twin)) + " modules, not 8";
    return std::nullopt;
  }
  const std::optional<Plan> plan = PlanFromJson(ReadFile(plan_path), error);
  if (!plan) {
    *error = plan_path + ": " + *error;
    return std::nullopt;
  }
  mix.process_m8 = ComputeProcessSeconds(*twin, *plan, 0, error);
  if (!mix.process_m8) {
    *error = plan_path + ": " + *error;
    return std::nullopt;
  }
  const CycleFigures figures = CycleFiguresOf(*plan);
  mix.layout_m8_sha256 = Sha256OfFile(layout_path);
  mix.plan_m8_sha256 = Sha256OfFile(plan_path);
  mix.cycle_s_m9 = *cycle->value;
  mix.cycle_s_m8 = Round6(figures.bays > 0 ? figures.cycle_s : plan->bay_planned_s);
  const std::string bound_dir = Dir("BOUND_DIR", "rover_cell/bound");
  mix.bound_s_m9 = BoundOf(bound_dir + "/" + card.layout + ".json", &mix.bound_sha256, error);
  if (!error->empty()) return std::nullopt;
  mix.bound_s_m8 = BoundOf(bound_dir + "/" + mix.layout_m8 + ".json", &mix.bound_m8_sha256, error);
  if (!error->empty()) return std::nullopt;
  if (mix.bound_s_m9) mix.bound_s_m9 = Round6(*mix.bound_s_m9);
  if (mix.bound_s_m8) mix.bound_s_m8 = Round6(*mix.bound_s_m8);

  const double m9 = mix.cycle_s_m9 / 9.0, m8 = mix.cycle_s_m8 / 8.0;
  std::optional<double> bound;
  if (mix.bound_s_m9 && mix.bound_s_m8) bound = (*mix.bound_s_m9 + *mix.bound_s_m8) / kModulesOfMix;
  const std::string both = "cycle_s at 9 (" + card.layout + ") " + Fixed(mix.cycle_s_m9, 2) +
                           " s, at 8 (" + mix.layout_m8 + ") " + Fixed(mix.cycle_s_m8, 2) + " s";
  mix.measures = {
      Make("s_per_module", "P0", (mix.cycle_s_m9 + mix.cycle_s_m8) / kModulesOfMix, "planned",
           "three bays of 8 modules and three of 9 back to back, all the seconds over all 51 "
           "modules: (cycle_s at 8 + cycle_s at 9) / 17; " + both),
      Make("s_per_module_m9", "beside", m9, "planned", "cycle_s at 9 / 9, " + card.layout),
      Make("s_per_module_m8", "beside", m8, "planned",
           "cycle_s at 8 / 8, " + mix.layout_m8 + "'s committed plan"),
      Make("s_per_module_worse", "beside", std::max(m8, m9), "planned",
           std::string("the larger of the two types' seconds a module: ") +
               (m8 > m9 ? "8 modules" : "9 modules")),
      Make("s_per_module_bound", "beside", bound, bound ? "counted" : "none",
           bound ? "(bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of "
                   "rover_cell/bound/<layout>.json: " + Fixed(*mix.bound_s_m8, 2) + " and " +
                   Fixed(*mix.bound_s_m9, 2) + " s"
                 : "a bound file of one of the two layouts is missing"),
  };
  return mix;
}

std::string MixText(const Mix& mix) {
  std::string out = "# seconds a module over the mix of 8 and 9 module bays (" + mix.layout_m8 + " at 8)\n";
  size_t width = 0;
  for (const Measure& m : mix.measures) width = std::max(width, m.name.size());
  for (const Measure& m : mix.measures) {
    out += m.name + std::string(width - m.name.size() + 2, ' ') +
           (m.value ? Fixed(*m.value, 6) : std::string("none")) + "  " + m.basis + "\n";
  }
  return out;
}

}  // namespace cell::layout
