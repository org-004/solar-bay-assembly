// The program score_layout (layout/score_layout.cc, whose work is
// RunScoreLayout of layout/scorecard.h): its exit codes, the rows it prints for
// a layout, --all and --json. It runs in the test's own process with the
// test's environment (LAYOUT_DIR, PLAN_DIR, SCORES_DIR from BUILD.bazel), so
// it reads the committed scorecards; nothing is written.

#include <cstddef>
#include <cstdlib>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/scorecard.h"

namespace cell::layout {
namespace {

struct Result {
  int exit_code = -1;
  std::string out;
};

Result Score(const std::vector<std::string>& args) {
  Result run;
  run.exit_code = RunScoreLayout(args, &run.out);
  return run;
}

// The line of the output that starts with `name` ("" if none).
std::string LineFrom(const std::string& out, const std::string& name) {
  const std::size_t at = out.find("\n" + name + " ");
  if (at == std::string::npos) return "";
  const std::size_t end = out.find('\n', at + 1);
  return out.substr(at + 1, end == std::string::npos ? std::string::npos : end - at - 1);
}

// The first line of the output with `name` as a word of it.
std::string RowOf(const std::string& out, const std::string& name) {
  std::size_t at = 0;
  while (at < out.size()) {
    std::size_t end = out.find('\n', at);
    if (end == std::string::npos) end = out.size();
    const std::string line = out.substr(at, end - at);
    if (line.compare(0, name.size() + 1, name + " ") == 0 ||
        line.find(" " + name + " ") != std::string::npos) {
      return line;
    }
    at = end + 1;
  }
  return "";
}

TEST(ScoreLayout, PrintsEveryMeasureAndGateOfTheChosenLayout) {
  // The chosen layout since task 227 (v41, on the motors from KUKA's data):
  // every arm's moves timed within its torque, so every gate passes, the
  // torque gate on every arm at its physics-safe limit (task 220, measured
  // again by tasks 228 and 227: KR 210 0.88, KR 20 0.90, KR 10 0.93).
  const Result run = Score({"rover_cell_v13"});
  EXPECT_EQ(run.exit_code, 0) << run.out;
  for (const char* name :
       {"cycle_s", "failures_per_bay", "physics_share", "part_count", "arms", "driven_axes",
        "placement_mm", "mass_in_transit_kg", "input_tolerance", "plan_s"}) {
    EXPECT_FALSE(RowOf(run.out, name).empty()) << name << " in\n" << run.out;
  }
  // Beside cycle_s, not ranked.
  for (const char* name : {"one_bay_s", "interval_s"}) {
    EXPECT_FALSE(RowOf(run.out, name).empty()) << name << " in\n" << run.out;
  }
  for (const char* name :
       {"check_rows_failed", "least_clearance_m", "mass_in_transit_kg", "motor_torque_ratio"}) {
    EXPECT_NE(run.out.find(std::string("\n") + name), std::string::npos) << name;
    EXPECT_EQ(LineFrom(run.out, name).find("FAIL"), std::string::npos) << name;
  }
  EXPECT_NE(run.out.find(" pass "), std::string::npos);
  // The torque gate names the arm, joint, step, ratio and limit, every arm
  // gated, and the limits' basis.
  const std::string torque = LineFrom(run.out, "motor_torque_ratio");
  for (const char* part : {" pass", " j", ", step ", "against its limit", "every arm gated",
                           "KR 210 0.88", "KR 20 0.90", "KR 10 0.93"}) {
    EXPECT_NE(torque.find(part), std::string::npos) << part << " in " << torque;
  }
  EXPECT_EQ(run.out.find("not gated"), std::string::npos) << run.out;
  // So does the twin's, on the card of the 9-module layout.
  const std::string twin_line = "the twin's motor_torque_ratio (its card): ";
  const std::size_t at = run.out.find(twin_line);
  ASSERT_NE(at, std::string::npos) << run.out;
  const std::string twin = run.out.substr(at, run.out.find('\n', at) - at);
  EXPECT_NE(twin.find(" <= 0.90 pass"), std::string::npos) << twin;
  EXPECT_EQ(twin.find("FAIL"), std::string::npos) << twin;
}

TEST(ScoreLayout, ATorqueInfeasibleVersionFails) {
  // rover_cell_v4, chosen on 2026-12-03 at 536.72 s with its KR 210s at up to
  // 1.42 of a motor's limit: the motor torque gate fails it (task 199).
  const Result run = Score({"rover_cell_v4"});
  EXPECT_EQ(run.exit_code, 1) << run.out;
  const std::string torque = LineFrom(run.out, "motor_torque_ratio");
  EXPECT_NE(torque.find("FAIL"), std::string::npos) << torque;
  // On KUKA's motors (task 227) the KR 210 module_arm_a asks 1.89 and names it.
  EXPECT_NE(torque.find("module_arm_a j1"), std::string::npos) << torque;
}

TEST(ScoreLayout, NoPlanNoScorecard) {
  // A layout without a committed plan.
  EXPECT_EQ(Score({"rover_cell_first"}).exit_code, 2);
  EXPECT_EQ(Score({"no_such_layout"}).exit_code, 2);
}

TEST(ScoreLayout, AllListsEveryScoredLayout) {
  const Result run = Score({"--all"});
  // v1 to v4 (and v4's twin) fail the motor torque gate (task 199), and
  // since task 220 every version before v40 (rover_cell_v12, task 223) does,
  // on its pin and bolt arms; since task 227 (KUKA's motors) v40 does too, on
  // its KR 210s, and v41 (rover_cell_v13) passes.
  EXPECT_EQ(run.exit_code, 1) << run.out;
  for (const char* name : {"rover_cell_v4", "rover_cell_v11", "rover_cell_v11_m8", "rover_cell_v12",
                           "rover_cell_v12_m8"}) {
    EXPECT_NE(RowOf(run.out, name).find("FAIL: motor_torque_ratio"), std::string::npos)
        << name << " in\n"
        << run.out;
  }
  for (const char* name : {"rover_cell_v13", "rover_cell_v13_m8"}) {
    EXPECT_FALSE(RowOf(run.out, name).empty()) << name << " in\n" << run.out;
    EXPECT_EQ(RowOf(run.out, name).find("FAIL"), std::string::npos) << name << " in\n" << run.out;
  }
  for (const char* name : {"rover_cell_v1", "rover_cell_v2", "rover_cell_v3", "rover_cell_v4"}) {
    EXPECT_FALSE(RowOf(run.out, name).empty()) << name << " in\n" << run.out;
  }
  for (const char* name : {"cycle_s", "one_bay_s", "interval_s"}) {
    EXPECT_NE(run.out.find(name), std::string::npos) << name << " in\n" << run.out;
  }
}

// Task 509: an existing card is computed again on main by the Scores workflow,
// run by hand (.github/workflows/scores.yml), but a new layout's first card is its
// branch's: every committed plan has its committed card.
TEST(ScoreLayout, EveryPlanHasItsCard) {
  const char* plans = std::getenv("PLAN_DIR");
  const char* scores = std::getenv("SCORES_DIR");
  ASSERT_TRUE(plans != nullptr && scores != nullptr);
  int seen = 0;
  for (const auto& e : std::filesystem::directory_iterator(plans)) {
    if (!e.is_regular_file() || e.path().extension() != ".json") continue;
    ++seen;
    const std::string name = e.path().stem().string();
    EXPECT_TRUE(std::filesystem::is_regular_file(std::string(scores) + "/" + name + ".json"))
        << "rover_cell/plans/" << name << ".json has no card: bazel run --config=opt "
        << "//layout:score_layout -- " << name
        << " --write (a new layout's first card is its branch's)";
  }
  EXPECT_GT(seen, 0);
}

TEST(ScoreLayout, JsonReadsBack) {
  const Result run = Score({"rover_cell_v4", "--json"});
  EXPECT_EQ(run.exit_code, 1);
  std::string error;
  const std::optional<Scorecard> card = ScorecardFromJson(run.out, &error);
  ASSERT_TRUE(card.has_value()) << error;
  EXPECT_EQ(card->layout, "rover_cell_v4");
  EXPECT_EQ(card->measures.size(), 10u);
  ASSERT_EQ(card->figures.size(), 2u);
  EXPECT_EQ(card->figures[0].name, "one_bay_s");
  EXPECT_EQ(card->figures[1].name, "interval_s");
}

}  // namespace
}  // namespace cell::layout
