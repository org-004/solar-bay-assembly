// The verifier and the pin chain V1 (order.pin_chain, layout/pin_chain.h, task
// 277): stage 1 of bay 0 of the candidate rover_cell_v15_legs_v1d as planned
// (docs/rover-cell-v1-planned/, `plan_layout --first-step 1 --last-step 68`),
// in which pin_arm_d locates and pins h3 of modules 0, 2 and 1 while pin_arm_a
// or pin_arm_b locates and pins h1. With the layout's field the verifier finds
// that order sound; on the same layout without it (serial) it refuses the hole
// steps that the serial chain would have waited (pin_arm_d's work comes last in
// the step list under borrowed_last, so serially its locate of h3 waits for the
// owner's last swage). Only the order of work is
// looked at (the plan is a part of the bay; schedule and edges are not replayed).

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_pin_chain.h"
#include "layout/layout_plan.h"
#include "layout/pin_chain.h"

namespace cell::layout {
namespace {

const char* kDir = "docs/rover-cell-v1-planned";

std::string Read(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// Faults of the order of a module's hole steps: "arm A starts step N (locate
// m/h) at T s, before step K (pin m/h') has ended at T' s" (StepName's form).
int HoleOrder(const VerifyReport& r) {
  int n = 0;
  for (const std::string& f : r.faults) {
    const size_t at = f.find(", before step ");
    if (at == std::string::npos || f.find(" has ended") == std::string::npos) continue;
    bool step = false, before = false;
    for (const char* k : {"(locate ", "(pin ", "(swage "}) {
      const size_t i = f.find(k);
      step = step || (i != std::string::npos && i < at);
      before = before || f.find(k, at) != std::string::npos;
    }
    if (step && before && n++ == 0) std::printf("first: %s\n", f.c_str());
  }
  return n;
}

TEST(PinChainVerify, AV1OrderIsRefusedWithoutTheField) {
  const std::string layout_path = std::string(kDir) + "/candidates/rover_cell_v15_legs_v1d.json";
  std::string error;
  const std::optional<Layout> v1 = LoadLayout(layout_path, &error);
  ASSERT_TRUE(v1.has_value()) << error;
  ASSERT_TRUE(PinChainV1(*v1));
  const std::optional<Plan> plan = PlanFromJson(Read(std::string(kDir) + "/plans/stage1_v1d_s1.json"), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport report = CheckLayout(*v1, paths);
  ASSERT_TRUE(report.error.empty()) << report.error;
  VerifyOptions o;
  o.schedule = false;
  o.edges = false;
  const std::string sha = Sha256OfFile(layout_path);
  const VerifyReport with = VerifyPlanWithReport(*v1, paths, *plan, sha, report, o);
  EXPECT_EQ(HoleOrder(with), 0);
  Layout serial = *v1;
  serial.order.pin_chain = kPinChainSerial;
  const VerifyReport without = VerifyPlanWithReport(serial, paths, *plan, sha, report, o);
  const int refused = HoleOrder(without);
  std::printf("hole steps out of the serial order: %d (with the field: 0)\n", refused);
  EXPECT_GE(refused, 3);  // At least one for each of the stage's three modules.
}

}  // namespace
}  // namespace cell::layout
