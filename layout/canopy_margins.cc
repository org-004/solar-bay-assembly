// canopy_margins (task 430): a layout's committed plan against its shade
// canopy (layout/layout_canopy.h): the least distance from any arm to the
// canopy and the highest arm point under the roof, against the roof's
// underside less margins.clearance_m. Exit 0 when both hold, 1 when not, 2 on
// an error or a layout without a canopy.
//   bazel run //layout:canopy_margins -- <name> [--plan PATH]
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>

#include "layout/layout.h"
#include "layout/layout_canopy.h"
#include "layout/layout_player.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr ? v : fallback;
}

int Main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: canopy_margins <name> [--plan PATH]\n");
    return 2;
  }
  const std::string name = argv[1];
  std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  for (int i = 2; i + 1 < argc; i += 2) {
    if (std::string(argv[i]) == "--plan") plan_path = argv[i + 1];
  }
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  if (!layout) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  if (!layout->canopy) {
    std::fprintf(stderr, "%s has no canopy\n", name.c_str());
    return 2;
  }
  const std::optional<CheckReport> report = CheckReportOf(
      *layout, Sha256OfFile(layout_path), ModelPaths::FromEnvironment(), ReportDir(), &error);
  if (!report) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  std::ifstream in(plan_path);
  const std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
  const std::optional<Plan> plan = PlanFromJson(text, &error);
  if (!plan) {
    std::fprintf(stderr, "%s: %s\n", plan_path.c_str(), error.c_str());
    return 2;
  }
  auto scene = LayoutScene::Load(*layout, ModelPaths::FromEnvironment(), 5.0, &error);
  if (!scene) {
    std::fprintf(stderr, "%s\n", error.c_str());
    return 2;
  }
  const PlanPlayer player(*scene, *report, *plan);
  const double sample = plan->figures.sample_s > 0.0 ? plan->figures.sample_s : 0.01;
  const CanopyMargins m = CanopyMarginsOf(*scene, player, sample);
  const double c = layout->margins.clearance_m;
  std::printf("layout: %s\nplan: %s\ninstants: %d at %.3f s\n", name.c_str(), plan_path.c_str(),
              m.instants, sample);
  std::printf("least_to_canopy_m: %.4f (limit %.3f) at %.2f s: %s\n", m.least_m, c, m.least_t,
              m.least_pair.c_str());
  std::printf("roof_underside_m: %.3f\nceiling_m: %.3f (underside less clearance_m)\n",
              m.roof_underside_m, m.roof_underside_m - c);
  std::printf("highest_arm_point_m: %.4f at %.2f s: %s (margin %.4f)\n", m.highest_m, m.highest_t,
              m.highest_geom.c_str(), m.roof_underside_m - c - m.highest_m);
  const std::string fault = CanopyFault(*layout, m);
  std::printf("canopy: %s\n", fault.empty() ? "pass" : ("fail: " + fault).c_str());
  return fault.empty() ? 0 : 1;
}

}  // namespace
}  // namespace cell::layout

int main(int argc, char** argv) { return cell::layout::Main(argc, argv); }
