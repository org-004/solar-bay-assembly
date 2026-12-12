// fasten_at_seat in the verifier (layout/layout_seat.h): the plan of line K
// with its fasteners at the seat verifies, every strap bolt and rivet starting
// its work no earlier than its part is seated and its tools standing at their
// work poses before then; and the same plan read without the field is found
// at each of the three things the field allows: the wait at the work pose
// before the work, the work before the set has ended, and the tool nearer the
// held part than two arms may be.

#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"
#include "layout/layout_seat.h"

namespace cell::layout {
namespace {

const char kName[] = "rover_cell_line_k_seat";

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

bool AnyFault(const VerifyReport& r, const std::vector<std::string>& words) {
  for (const std::string& f : r.faults) {
    bool all = true;
    for (const std::string& w : words) all = all && f.find(w) != std::string::npos;
    if (all) return true;
  }
  return false;
}

std::string Faults(const VerifyReport& r) {
  std::string s;
  for (size_t i = 0; i < r.faults.size() && i < 12; ++i) s += "  " + r.faults[i] + "\n";
  return s;
}

TEST(VerifySeat, ThePlanVerifiesAndWithoutTheFieldIsFound) {
  const std::string layout_path = Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + kName + ".json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout) << error;
  ASSERT_TRUE(FastensAtSeat(*layout));
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/" + kName + ".json", std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  ASSERT_TRUE(plan) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport report = CheckLayout(*layout, paths);
  const std::string sha = Sha256OfFile(layout_path);

  // Bay 0 (its steps are numbered 1 .. N): each fastening's work against its part's seat.
  std::map<int, const BayStep*> step;
  for (const BayStep& s : report.steps) step[s.number] = &s;
  std::map<int, std::pair<double, double>> work;  // Step to its work's start and end.
  int waits_before_work = 0;
  for (const ArmPlan& a : plan->arms) {
    for (size_t g = 0; g < a.segments.size(); ++g) {
      const Segment& s = a.segments[g];
      if (s.kind == "work") work.emplace(s.step, std::make_pair(s.t0, s.t1));
      if (step.count(s.step) > 0 && WaitBeforeItsWork(a.segments, static_cast<int>(g))) {
        EXPECT_TRUE(SeatFastening(*layout, step[s.step]->kind)) << a.name << " at " << s.t0;
        if (s.t1 > s.t0) ++waits_before_work;
      }
    }
  }
  int fastenings = 0, with_the_set = 0;
  for (const auto& [n, f] : step) {
    if (!SeatFastening(*layout, f->kind) || work.count(n) == 0) continue;
    for (const auto& [m, s] : step) {
      if (!FastensPartOf(*f, *s) || work.count(m) == 0) continue;
      ++fastenings;
      EXPECT_GE(work[n].first, work[m].first - 1e-6)
          << f->what << " before " << s->what << " is seated";
      if (work[n].first < work[m].second - 1e-6) ++with_the_set;
    }
  }
  // Ten strap bolts and 36 rivets; each rail's bolt and each module's two tack
  // rivets run while the part is being set. Every tack rivet's arm is there
  // before its module and waits for it; a nut arm may arrive as its rail does
  // (one of the ten does, 0.05 s after the seat).
  EXPECT_EQ(fastenings, 46);
  EXPECT_GE(with_the_set, 10 + 2 * 9);
  EXPECT_GE(waits_before_work, 8 + 2 * 9);

  const VerifyReport with = VerifyPlanWithReport(*layout, paths, *plan, sha, report, {});
  EXPECT_TRUE(with.ok) << Faults(with);
  EXPECT_TRUE(with.faults.empty()) << Faults(with);
  EXPECT_GE(with.least_clearance_m, layout->margins.clearance_m - 1e-4);
  EXPECT_GE(with.least_arm_to_arm_m, layout->margins.clearance_m - 1e-4);
  EXPECT_GE(with.least_work_clearance_m, layout->margins.work_clearance_m - 1e-4);

  // The same cell and plan without the field: line K's rules.
  Layout without = *layout;
  without.line->fasten_at_seat = false;
  const VerifyReport found = VerifyPlanWithReport(without, paths, *plan, sha, report, {});
  EXPECT_FALSE(found.ok);
  EXPECT_TRUE(AnyFault(found, {"its wait", "stands neither"})) << Faults(found);
  EXPECT_TRUE(AnyFault(found, {"starts", "set has ended"})) << Faults(found);
  EXPECT_TRUE(AnyFault(found, {"and arm", "held_", "below"})) << Faults(found);
}

}  // namespace
}  // namespace cell::layout
