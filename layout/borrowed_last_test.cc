// Borrowed work after an arm's own modules ("borrowed_last", layout/layout.h,
// run 072). With swage_after_pins two pin arms may swage one module; without
// borrowed_last the arm that borrows a swage does it at its module's place
// in set order, before its own next module; with it the checker's step list
// (layout/layout_check.cc, SolveAll), which the planner, the verifier and
// the critical-chain walk follow, puts the arm's borrowed hole steps after
// its own last module of the stage. The flat-rack layout these tests used is
// retired (run 154): they use rover_cell_v3 (v28), where pin arm B swages
// modules 1 and 4's holes 3 and 2, which A locates, and A swages module 7's
// holes 1 and 0, which B locates; its step list with the field is its
// committed checker report's, without it a checker run of a copy.

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <tuple>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_report_file.h"

namespace cell::layout {
namespace {

std::string LayoutFile(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  return std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json";
}

// The checker's steps of one bay of rover_cell_v3, with or without the field.
std::vector<BayStep> Steps(bool borrowed_last) {
  std::string error;
  std::optional<Layout> l = LoadLayout(LayoutFile("rover_cell_v3"), &error);
  EXPECT_TRUE(l.has_value()) << error;
  if (!l) return {};
  EXPECT_TRUE(l->borrowed_last);
  if (borrowed_last) {
    const std::optional<CheckReport> r = CheckReportOf(
        *l, Sha256OfFile(LayoutFile("rover_cell_v3")), ModelPaths::FromEnvironment(), ReportDir(),
        &error);
    EXPECT_TRUE(r.has_value()) << error;
    return r ? r->steps : std::vector<BayStep>{};
  }
  l->borrowed_last = false;
  CheckOptions options;
  options.checks = {"time"};
  const CheckReport r = CheckLayout(*l, ModelPaths::FromEnvironment(), options);
  EXPECT_TRUE(r.error.empty()) << r.error;
  return r.steps;
}

int Number(const std::vector<BayStep>& steps, const std::string& what) {
  for (const BayStep& s : steps) {
    if (s.what == what) return s.number;
  }
  ADD_FAILURE() << "no step " << what;
  return -1;
}

// The hole steps of `arm`, in the order of the step list.
std::vector<std::string> Holes(const std::vector<BayStep>& steps, const std::string& arm) {
  std::vector<std::string> out;
  for (const BayStep& s : steps) {
    if (s.arm == arm && (s.kind == "locate" || s.kind == "pin" || s.kind == "swage")) {
      out.push_back(s.what);
    }
  }
  return out;
}

TEST(BorrowedLast, TheFieldIsReadAndOptional) {
  std::string error;
  std::optional<Layout> l = LoadLayout(LayoutFile("rover_cell_v2"), &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_FALSE(l->borrowed_last);
}

// Without the field B's borrowed swages 1/3 and 1/2 stand at module 1's
// place, before B's own module 2; with it they follow B's swage 2/0, the
// last of its own module of stage 1, and A's 7/1 and 7/0 follow its 6/0.
// The step list has the same steps, and the bolt and module arms' and B's
// own hole steps keep their order.
TEST(BorrowedLast, TheStepListPutsBorrowedSwagesAfterTheArmsOwnModules) {
  const std::vector<BayStep> before = Steps(false);
  const std::vector<BayStep> after = Steps(true);
  ASSERT_EQ(before.size(), after.size());
  ASSERT_FALSE(after.empty());
  EXPECT_LT(Number(before, "swage 1/3"), Number(before, "locate 2/0"));
  EXPECT_GT(Number(after, "swage 1/3"), Number(after, "swage 2/0"));
  EXPECT_GT(Number(after, "swage 1/2"), Number(after, "swage 1/3"));
  EXPECT_GT(Number(after, "swage 7/1"), Number(after, "swage 6/0"));
  EXPECT_LT(Number(before, "swage 7/1"), Number(before, "locate 8/0"));
  std::vector<std::string> a = Holes(before, "pin_arm_b"), b = Holes(after, "pin_arm_b");
  std::sort(a.begin(), a.end());
  std::sort(b.begin(), b.end());
  EXPECT_EQ(a, b);
  for (const char* arm : {"bolt_arm", "module_arm"}) {
    EXPECT_EQ(Holes(before, arm), Holes(after, arm)) << arm;
  }
}

std::optional<Plan> CommittedPlan(const std::string& name, std::string* error);

// In v3's committed plan B swages 1/3 after its swage 2/0 has ended, and A
// swages 7/1 after its 6/0, then 7/0.
TEST(BorrowedLast, APlanDoesTheBorrowedSwagesAfterTheOwnLastModule) {
  std::string error;
  const std::optional<Plan> p = CommittedPlan("rover_cell_v3", &error);
  ASSERT_TRUE(p.has_value()) << error;
  auto step = [&](const std::string& what) -> const StepTime* {
    for (const StepTime& s : p->steps) {
      if (s.what == what && s.bay == 0) return &s;
    }
    ADD_FAILURE() << "no step " << what;
    return nullptr;
  };
  for (const auto& [own, borrowed, next] :
       {std::tuple<const char*, const char*, const char*>{"swage 2/0", "swage 1/3", "swage 1/2"},
        {"swage 6/0", "swage 7/1", "swage 7/0"}}) {
    const StepTime* o = step(own);
    const StepTime* b = step(borrowed);
    const StepTime* n = step(next);
    ASSERT_TRUE(o != nullptr && b != nullptr && n != nullptr);
    EXPECT_EQ(o->arm, b->arm);
    std::printf("%s: %s ends %.2f s; borrowed %s %.2f to %.2f s, %s from %.2f s\n",
                b->arm.c_str(), own, o->end, borrowed, b->start, b->end, next, n->start);
    EXPECT_GE(b->start, o->end - 1e-6);
    EXPECT_GE(n->start, b->end - 1e-6);
  }
}

// The landed rover layout with borrowed_last, v28 (rover_cell_v3): pin arm
// B swages modules 1 and 4's holes 2 and 3, which A locates, and A swages
// module 7's holes 0 and 1, which B locates, each after its own modules.
// Its committed plan (seed 1, sample_s 0.01) verifies whole, its schedule
// included, with its figures; its cycle is below v27's (rover_cell_v2,
// without the field).
constexpr const char* kLanded = "rover_cell_v3";
constexpr const char* kBefore = "rover_cell_v2";

std::optional<Plan> CommittedPlan(const std::string& name, std::string* error) {
  const char* dir = std::getenv("PLAN_DIR");
  std::ifstream in(std::string(dir != nullptr ? dir : "rover_cell/plans") + "/" + name + ".json",
                   std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  return PlanFromJson(text.str(), error);
}

TEST(BorrowedLast, TheLandedPlanVerifiesWithItsFigures) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutFile(kLanded), &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_TRUE(l->swage_after_pins);
  EXPECT_TRUE(l->borrowed_last);
  ASSERT_EQ(l->sample_s, 0.01);
  const std::optional<Plan> p = CommittedPlan(kLanded, &error);
  ASSERT_TRUE(p.has_value()) << error;
  EXPECT_EQ(p->figures.seed, 1u);
  EXPECT_EQ(p->figures.sample_s, 0.01);
  EXPECT_TRUE(p->complete);
  EXPECT_EQ(p->bays, 3);
  const std::string sha = Sha256OfFile(LayoutFile(kLanded));
  const std::optional<CheckReport> report =
      CheckReportOf(*l, sha, ModelPaths::FromEnvironment(), ReportDir(), &error);
  ASSERT_TRUE(report.has_value()) << error;
  const VerifyReport r = VerifyPlanWithReport(*l, ModelPaths::FromEnvironment(), *p, sha, *report,
                                              VerifyOptions{});
  std::string faults;
  for (const std::string& f : r.faults) faults += "  " + f + "\n";
  EXPECT_TRUE(r.ok) << faults;
  const std::optional<Plan> before = CommittedPlan(kBefore, &error);
  ASSERT_TRUE(before.has_value()) << error;
  const CycleFigures b = CycleFiguresOf(*before);
  const CycleFigures c = CycleFiguresOf(*p);
  std::printf("seed %u, bays %d: one bay %.2f s, cycle %.2f s, interval %.2f s (v27 %.2f s)\n",
              p->figures.seed, c.bays, c.one_bay_s, c.cycle_s, c.interval_s, b.cycle_s);
  EXPECT_NEAR(c.cycle_s, 556.67, 0.01);
  EXPECT_NEAR(c.interval_s, 556.52, 0.01);
  EXPECT_NEAR(c.one_bay_s, 556.80, 0.01);
  EXPECT_LT(c.cycle_s, b.cycle_s);
}

}  // namespace
}  // namespace cell::layout
