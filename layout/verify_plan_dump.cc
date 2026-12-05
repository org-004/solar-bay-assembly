// Replays a committed plan through the verifier (VerifyPlanWithReport, with
// the layout's checker report as the tests take it) and prints every figure
// of the report to stdout, doubles to 17 digits, so that two builds' dumps
// can be diffed; the verify's wall time goes to stderr. Run 186 used it to
// show a faster verifier changes nothing:
//   bazel run --config=opt //layout:verify_plan_dump -- rover_cell_v3 [repeat]
// LAYOUT_DIR and PLAN_DIR as the tests take them.

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_report_file.h"

namespace cell::layout {
namespace {

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

void Print(const char* what, const Closest& c) {
  std::printf("%s %.17g t=%.17g step=%d arm=%s a=%s b=%s other=%s design=%d zone=%d\n", what,
              c.distance, c.t, c.step, c.arm.c_str(), c.a.c_str(), c.b.c_str(),
              c.other_arm.c_str(), c.by_design ? 1 : 0, c.zone ? 1 : 0);
}

int Main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: verify_plan_dump <layout name> [repeat]\n");
    return 2;
  }
  const std::string name = argv[1];
  const int repeat = argc > 2 ? std::atoi(argv[2]) : 1;
  const std::string layout_path = Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  std::string why;
  std::optional<Layout> layout = LoadLayout(layout_path, &why);
  if (!layout) {
    std::fprintf(stderr, "%s: %s\n", layout_path.c_str(), why.c_str());
    return 2;
  }
  const std::string sha = Sha256OfFile(layout_path);
  std::optional<CheckReport> report =
      CheckReportOf(*layout, sha, ModelPaths::FromEnvironment(), ReportDir(), &why);
  if (!report) {
    std::fprintf(stderr, "no checker report: %s\n", why.c_str());
    return 2;
  }
  const std::string plan_path = Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  std::ifstream in(plan_path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  std::optional<Plan> plan = PlanFromJson(text.str(), &why);
  if (!plan) {
    std::fprintf(stderr, "%s: %s\n", plan_path.c_str(), why.c_str());
    return 2;
  }
  VerifyOptions options;
  options.keep = 20;
  VerifyReport r;
  for (int i = 0; i < repeat; ++i) {
    const auto start = std::chrono::steady_clock::now();
    r = VerifyPlanWithReport(*layout, ModelPaths::FromEnvironment(), *plan, sha, *report,
                             options);
    const std::chrono::duration<double> took = std::chrono::steady_clock::now() - start;
    std::fprintf(stderr, "verify %s: %.3f s, %lld queries\n", name.c_str(), took.count(),
                 static_cast<long long>(r.queries));
  }
  std::printf("plan %s\nok %d\n", name.c_str(), r.ok ? 1 : 0);
  for (const std::string& f : r.faults) std::printf("fault %s\n", f.c_str());
  for (const Closest& c : r.least) Print("least", c);
  for (const Closest& c : r.arm_pairs) Print("arm_pair", c);
  for (const Closest& c : r.least_zone) Print("least_zone", c);
  std::printf("least_clearance_m %.17g\nleast_arm_to_arm_m %.17g\nleast_work_clearance_m %.17g\n",
              r.least_clearance_m, r.least_arm_to_arm_m, r.least_work_clearance_m);
  for (const VerifyReport::JointMargin& j : r.joint_margins) {
    std::printf("joint_margin %.17g arm=%s joint=%s step=%d t=%.17g\n", j.margin_deg,
                j.arm.c_str(), j.joint.c_str(), j.step, j.t);
  }
  std::printf("least_joint_margin_deg %.17g\nwaits %d\nwait_s %.17g\n", r.least_joint_margin_deg,
              r.waits, r.wait_s);
  return 0;
}

}  // namespace
}  // namespace cell::layout

int main(int argc, char** argv) { return cell::layout::Main(argc, argv); }
