// Every committed mixed run (rover_cell/plans/mixed/<name>_mix.json, run 206: bays
// of 9 and 8 modules back to back on one cell, layout/scorecard.md, "The
// changeover") verifies against its layout and its twin, each bay against
// the layout of its count; each bay holds its own count in its steps (its
// rails and modules taken, set and bolted); and the run has both directions
// of the changeover. The checker's reports are read as the committed plans'
// test reads them (layout/layout_report_file.h).
//
// Run 225: WEEKLY_CHECK_REPORTS names, space-separated, the layouts whose
// reports are made only in the weekly run (bazel/check_reports.bzl). With
// MIXED_RUNS=push (the push's target) a run whose layout or twin is one of
// them is left out; with MIXED_RUNS=weekly (plan_replay_mixed_weekly_test)
// only those runs are verified; unset, every run.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <sstream>
#include <string>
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

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
}

std::vector<std::string> MixedRuns() {
  std::vector<std::string> out;
  std::error_code ec;
  for (const auto& entry :
       std::filesystem::directory_iterator(Dir("PLAN_DIR", "rover_cell/plans") + "/mixed", ec)) {
    const std::string name = entry.path().filename().string();
    if (name.size() > 9 && name.substr(name.size() - 9) == "_mix.json") out.push_back(entry.path());
  }
  return out;
}

std::vector<std::string> Words(const char* variable) {
  std::vector<std::string> out;
  std::istringstream words(Dir(variable, ""));
  for (std::string w; words >> w;) out.push_back(w);
  return out;
}

// Whether this target verifies a run of `layout` and `twin`.
bool Verified(const std::string& layout, const std::string& twin) {
  const std::vector<std::string> weekly = Words("WEEKLY_CHECK_REPORTS");
  const bool is_weekly = std::find(weekly.begin(), weekly.end(), layout) != weekly.end() ||
                         std::find(weekly.begin(), weekly.end(), twin) != weekly.end();
  const std::string which = Dir("MIXED_RUNS", "");
  if (which == "push") return !is_weekly;
  if (which == "weekly") return is_weekly;
  return true;
}

int Count(const Plan& plan, int bay, const std::string& prefix) {
  int n = 0;
  for (const StepTime& s : plan.steps) n += s.bay == bay && s.what.rfind(prefix, 0) == 0 ? 1 : 0;
  return n;
}

TEST(MixedRun, EveryCommittedRunVerifiesAndEachBayHoldsItsCount) {
  const std::vector<std::string> runs = MixedRuns();
  EXPECT_FALSE(runs.empty()) << "no mixed run is committed";
  for (const std::string& path : runs) {
    SCOPED_TRACE(path);
    std::string error;
    const std::optional<Plan> plan = PlanFromJson(ReadFile(path), &error);
    ASSERT_TRUE(plan.has_value()) << error;
    ASSERT_FALSE(plan->bay_modules.empty()) << "a mixed run names each bay's count";
    ASSERT_EQ(static_cast<int>(plan->bay_modules.size()), plan->bays);
    if (!Verified(plan->layout, plan->twin)) {
      std::printf("%s: left out here (MIXED_RUNS=%s)\n", path.c_str(), Dir("MIXED_RUNS", "").c_str());
      continue;
    }
    const std::string dir = Dir("LAYOUT_DIR", "rover_cell/layouts");
    const std::optional<Layout> layout = LoadLayout(dir + "/" + plan->layout + ".json", &error);
    ASSERT_TRUE(layout.has_value()) << error;
    const std::optional<Layout> twin = LoadLayout(dir + "/" + plan->twin + ".json", &error);
    ASSERT_TRUE(twin.has_value()) << error;
    const std::string sha = Sha256OfFile(dir + "/" + plan->layout + ".json");
    const std::string twin_sha = Sha256OfFile(dir + "/" + plan->twin + ".json");
    const ModelPaths paths = ModelPaths::FromEnvironment();
    const std::optional<CheckReport> report = CheckReportOf(*layout, sha, paths, ReportDir(), &error);
    ASSERT_TRUE(report.has_value()) << error;
    const std::optional<CheckReport> twin_report =
        CheckReportOf(*twin, twin_sha, paths, ReportDir(), &error);
    ASSERT_TRUE(twin_report.has_value()) << error;
    EXPECT_TRUE(report->pass);
    EXPECT_TRUE(twin_report->pass);
    const VerifyReport v = VerifyRunWithReports(*layout, &*twin, paths, *plan, sha, twin_sha,
                                                *report, &*twin_report);
    EXPECT_TRUE(v.ok) << (v.faults.empty() ? "" : v.faults.front());
    EXPECT_GE(v.least_clearance_m, layout->margins.clearance_m - 1e-9);
    std::printf("%s: %d bays, least clearance %.4f m, work clearance %.4f m, joint margin %.2f "
                "deg, faults %zu\n",
                path.c_str(), plan->bays, v.least_clearance_m, v.least_work_clearance_m,
                v.least_joint_margin_deg, v.faults.size());
    // Each bay's steps: its count's rails and modules, and nothing of the other's.
    for (int b = 0; b < plan->bays; ++b) {
      const int m = plan->bay_modules[b];
      EXPECT_EQ(Count(*plan, b, "set module "), m) << "bay " << b;
      EXPECT_EQ(Count(*plan, b, "take module "), m) << "bay " << b;
      EXPECT_EQ(Count(*plan, b, "set rail "), m + 1) << "bay " << b;
      EXPECT_EQ(Count(*plan, b, "bolt rail "), m + 1) << "bay " << b;
    }
    const Changeover c = ChangeoverOf(*layout, *plan);
    EXPECT_EQ(c.changeover_s.count({9, 8}), 1u);
    EXPECT_EQ(c.changeover_s.count({8, 9}), 1u);
  }
}

}  // namespace
}  // namespace cell::layout
