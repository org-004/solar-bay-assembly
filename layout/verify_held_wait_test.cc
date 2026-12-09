// R21 and the steps that hold their part at their work (HeldAtWork; line I,
// run 303: a rail set under rails_held; lines J and K, run 304: a module set
// under rivet_arms): the arm waits at its work pose before the retreat, and
// the verifier allows such a wait before the retreat of exactly those steps
// (task 343). The same wait before the retreat of any other step is found
// (R21, run 029: the measurer's near pairs allow it everywhere, so only the
// verifier tells). The committed plans of lines I and K, with a wait of no
// length put in before the retreat.

#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"

namespace cell::layout {
namespace {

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
  for (const std::string& f : r.faults) s += "  " + f + "\n";
  return s;
}

// A wait of no length at the work pose just before the retreat, put in after
// the work segment `g` of arm `arm` (before the waits it already has).
Plan WithWait(const Plan& plan, int arm, int g) {
  Plan p = plan;
  std::vector<Segment>& ps = p.arms[arm].segments;
  Segment w;
  w.kind = "wait";
  w.step = ps[g].step;
  w.t0 = w.t1 = ps[g].t1;
  w.tool = ps[g].tool;
  w.held = ps[g].held;
  w.path = {ps[g].path.back()};
  w.reason = "for nothing (a test)";
  ps.insert(ps.begin() + g + 1, w);
  return p;
}

void ExpectWaitBeforeRetreat(const std::string& name, const std::string& held_kind) {
  const std::string layout_path = Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  std::string error;
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout) << error;
  ASSERT_TRUE(HeldAtWork(*layout, held_kind)) << name;
  ASSERT_FALSE(HeldAtWork(*layout, "strap_bolt")) << name;
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json", std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), &error);
  ASSERT_TRUE(plan) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const CheckReport report = CheckLayout(*layout, paths);
  std::map<int, std::string> kind;  // Bay 0's steps are numbered 1 .. N.
  for (const BayStep& s : report.steps) kind[s.number] = s.kind;
  // The first work of a held step, and of a step that is not held, followed
  // (past its own waits) by its retreat.
  int held_arm = -1, held_g = -1, plain_arm = -1, plain_g = -1;
  for (size_t a = 0; a < plan->arms.size(); ++a) {
    const std::vector<Segment>& ps = plan->arms[a].segments;
    for (size_t i = 0; i + 1 < ps.size(); ++i) {
      const auto k = kind.find(ps[i].step);
      if (ps[i].kind != "work" || ps[i].path.empty() || k == kind.end()) continue;
      size_t j = i + 1;
      while (j + 1 < ps.size() && ps[j].kind == "wait") ++j;
      if (ps[j].kind != "retreat") continue;
      if (k->second == held_kind && held_arm < 0) {
        held_arm = static_cast<int>(a), held_g = static_cast<int>(i);
      } else if (!HeldAtWork(*layout, k->second) && j == i + 1 && plain_arm < 0) {
        plain_arm = static_cast<int>(a), plain_g = static_cast<int>(i);
      }
    }
  }
  ASSERT_GE(held_arm, 0) << name << ": no " << held_kind << " work before its retreat";
  ASSERT_GE(plain_arm, 0) << name << ": no unheld work straight before its retreat";
  VerifyOptions o;
  o.schedule = false;
  o.edges = false;
  const std::string sha = Sha256OfFile(layout_path);
  const VerifyReport held = VerifyPlanWithReport(
      *layout, paths, WithWait(*plan, held_arm, held_g), sha, report, o);
  EXPECT_FALSE(AnyFault(held, {"its wait", "stands neither"})) << name << ":\n" << Faults(held);
  const VerifyReport plain = VerifyPlanWithReport(
      *layout, paths, WithWait(*plan, plain_arm, plain_g), sha, report, o);
  EXPECT_TRUE(AnyFault(plain, {"its wait", "stands neither"})) << name << ":\n" << Faults(plain);
}

// Line I: a rail set holds its rail through the strap bolt.
TEST(HeldWait, ARailSetOfLineIVerifies) {
  ExpectWaitBeforeRetreat("rover_cell_line_i", "rail_set");
}

// Line K: a module set holds its module for its tack rivets.
TEST(HeldWait, AModuleSetOfLineKVerifies) {
  ExpectWaitBeforeRetreat("rover_cell_line_k", "module_set");
}

}  // namespace
}  // namespace cell::layout
