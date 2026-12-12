// A move's own rounding (layout/layout_rounding.h) in a world of one ball:
// seven joints, the first two a plane with a ball in it, a path of one
// corner that turns round the ball.

#include "layout/layout_rounding.h"

#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "arm/rrt.h"
#include "layout/layout.h"
#include "layout/layout_plan_data.h"

namespace cell::layout {
namespace {

ArmMotion Motion() {
  ArmMotion m;
  m.limits.velocity = Eigen::VectorXd::Constant(7, 2.0);
  m.limits.acceleration = Eigen::VectorXd::Constant(7, 6.0);
  m.limits.jerk = Eigen::VectorXd::Constant(7, 60.0);
  m.weights = Eigen::VectorXd::Ones(7);
  m.lower = Eigen::VectorXd::Constant(7, -10.0);
  m.upper = Eigen::VectorXd::Constant(7, 10.0);
  return m;
}

Config At(double x, double y) { return Config{x, y, 0.0, 0.0, 0.0, 0.0, 0.0}; }

// Free outside the ball of `radius` at (1.5, 0.25) of the first two joints.
IsFree Ball(double radius) {
  return
      [radius](const Eigen::VectorXd& q) { return std::hypot(q[0] - 1.5, q[1] - 0.25) >= radius; };
}

// Up to the corner at (1.5, 0.6) and down again, a turn of 44 degrees: the
// ball is inside the turn, its centre 0.325 from each edge and 0.35 from the
// corner.
const std::vector<Config> kCorner = {At(0.0, 0.0), At(1.5, 0.6), At(3.0, 0.0)};

TEST(Rounding, TheFiguresTakeAMovesOwn) {
  const PlanFigures f;
  EXPECT_EQ(RoundedFigures(f, 0.0).max_deviation, f.max_deviation);
  EXPECT_EQ(RoundedFigures(f, 0.075).max_deviation, 0.075);
  EXPECT_EQ(RoundedFigures(f, 0.075).edge_resolution, f.edge_resolution);
}

TEST(Rounding, CornersMoveOutOfTheirTurns) {
  const std::vector<Config> out = CornersOut(kCorner, 0.3);
  ASSERT_EQ(out.size(), 3u);
  EXPECT_EQ(out.front(), kCorner.front());
  EXPECT_EQ(out.back(), kCorner.back());
  EXPECT_NEAR(out[1][0], 1.5, 1e-12);
  EXPECT_NEAR(out[1][1], 0.9, 1e-12);
  // Straight through and straight back: nowhere to move to.
  const std::vector<Config> line = {At(0.0, 0.0), At(1.0, 0.0), At(2.0, 0.0)};
  EXPECT_EQ(CornersOut(line, 0.3), line);
  const std::vector<Config> back = {At(0.0, 0.0), At(1.0, 0.0), At(0.5, 0.0)};
  EXPECT_EQ(CornersOut(back, 0.3), back);
}

TEST(Rounding, ARoundedPathIsTestedWhereItLeavesItsEdges) {
  const ArmMotion m = Motion();
  const PlanFigures f;
  const IsFree ball = Ball(0.2);
  std::int64_t queries = 0;
  // Within the figures' 0.002 rad the path is its edges, which are free.
  EXPECT_TRUE(RoundedPathIsFree(kCorner, m, f, ball, &queries));
  EXPECT_GT(queries, 300);  // 3.23 rad of edges at 0.010.
  // Within 0.3 rad the blend passes through the ball.
  EXPECT_FALSE(RoundedPathIsFree(kCorner, m, RoundedFigures(f, 0.3), ball, &queries));
  // And within 0.05 rad 0.3 from its centre.
  EXPECT_TRUE(RoundedPathIsFree(kCorner, m, RoundedFigures(f, 0.05), ball, &queries));
  // No test at all without a resolution.
  PlanFigures none = f;
  none.edge_resolution = 0.0;
  EXPECT_FALSE(RoundedPathIsFree(kCorner, m, none, ball, &queries));
}

TEST(Rounding, AMoveTakesTheQuickestFreeRounding) {
  const ArmMotion m = Motion();
  const PlanFigures f;
  const double stopped = MoveDuration(kCorner, m, f);
  ASSERT_GT(stopped, 0.0);
  // No ball: a rounding that is quicker than the stop at the corner.
  {
    std::vector<Config> path = kCorner;
    const double r =
        RoundMove(&path, m, f, 0.3, [](const Eigen::VectorXd&) { return true; }, nullptr);
    EXPECT_GT(r, 2.0 * f.max_deviation);
    EXPECT_LE(r, 0.3);
    EXPECT_LT(MoveDuration(path, m, RoundedFigures(f, r)), stopped);
  }
  // The ball inside the turn: a rounding whose path is free, and quicker
  // than the stop at the corner. The edges stay free.
  {
    const IsFree ball = Ball(0.2);
    std::vector<Config> path = kCorner;
    std::int64_t queries = 0;
    const double r = RoundMove(&path, m, f, 0.3, ball, &queries);
    EXPECT_GT(r, 2.0 * f.max_deviation);
    EXPECT_LE(r, 0.3);
    EXPECT_GT(queries, 0);
    EXPECT_TRUE(RoundedPathIsFree(path, m, RoundedFigures(f, r), ball, nullptr));
    EXPECT_TRUE(RoundedPathIsFree(path, m, f, ball, nullptr));
    EXPECT_LT(MoveDuration(path, m, RoundedFigures(f, r)), stopped);
    EXPECT_EQ(path.front(), kCorner.front());
    EXPECT_EQ(path.back(), kCorner.back());
    // The plan file's six decimals hold it exactly.
    EXPECT_EQ(std::floor(r * 1e6 + 0.5) / 1e6, r);
  }
  // Nothing to round, or nothing allowed.
  std::vector<Config> line = {At(0.0, 0.0), At(2.0, 0.0)};
  EXPECT_EQ(RoundMove(&line, m, f, 0.3, Ball(0.2), nullptr), 0.0);
  std::vector<Config> path = kCorner;
  EXPECT_EQ(RoundMove(&path, m, f, 0.0, Ball(0.2), nullptr), 0.0);
  EXPECT_EQ(path, kCorner);
}

TEST(Rounding, TheQuickestOfSeveralPathsIsJudgedRounded) {
  const ArmMotion m = Motion();
  const PlanFigures f;
  const IsFree ball = Ball(0.2);
  // Over the ball, and under it the long way.
  const std::vector<std::vector<Config>> given = {kCorner,
                                                  {At(0.0, 0.0), At(1.5, -0.9), At(3.0, 0.0)}};
  // Without a rounding it is QuickestPath, and the paths are as given.
  std::vector<std::vector<Config>> paths = given;
  double rounding = -1.0;
  EXPECT_EQ(QuickestRounded(&paths, m, f, 0.0, ball, &rounding), QuickestPath(given, m, f));
  EXPECT_EQ(rounding, 0.0);
  EXPECT_EQ(paths, given);
  // With one, each path has its own (RoundMove) and the quickest so timed wins.
  const int best = QuickestRounded(&paths, m, f, 0.3, ball, &rounding);
  ASSERT_GE(best, 0);
  std::vector<double> seconds;
  for (size_t i = 0; i < given.size(); ++i) {
    std::vector<Config> path = given[i];
    const double r = RoundMove(&path, m, f, 0.3, ball, nullptr);
    EXPECT_EQ(paths[i], path);
    seconds.push_back(MoveDuration(path, m, RoundedFigures(f, r)));
    if (static_cast<int>(i) == best) EXPECT_EQ(rounding, r);
  }
  EXPECT_LE(seconds[static_cast<size_t>(best)], seconds[static_cast<size_t>(1 - best)]);
  std::vector<std::vector<Config>> none;
  EXPECT_EQ(QuickestRounded(&none, m, f, 0.3, ball, &rounding), -1);
}

TEST(Rounding, TheVerifierSaysWhatIsWrong) {
  const ArmMotion m = Motion();
  const PlanFigures f;
  const IsFree ball = Ball(0.2);
  Segment s;
  s.kind = "move";
  s.path = kCorner;
  EXPECT_EQ(RoundingFault(s, m, f, 0.0, ball, nullptr), "");  // No rounding: nothing to hold.
  s.rounding = 0.05;
  EXPECT_EQ(RoundingFault(s, m, f, 0.3, ball, nullptr), "");
  EXPECT_NE(RoundingFault(s, m, f, 0.0, ball, nullptr).find("move_rounding allows up to"),
            std::string::npos);
  EXPECT_NE(RoundingFault(s, m, f, 0.025, ball, nullptr).find("move_rounding allows up to"),
            std::string::npos);
  s.rounding = 0.3;
  EXPECT_NE(RoundingFault(s, m, f, 0.3, ball, nullptr).find("is not free"), std::string::npos);
}

std::string Dir(const char* var, const char* fallback) {
  const char* dir = std::getenv(var);
  return dir != nullptr ? dir : fallback;
}

// A layout of main with move_rounding set to `value` (null: without it).
std::optional<Layout> WithRounding(const nlohmann::json& value, std::string* error) {
  std::ifstream in(Dir("LAYOUT_DIR", "rover_cell/layouts") + "/rover_cell_line_k_seat_rails.json");
  nlohmann::json j = nlohmann::json::parse(in);
  if (!value.is_null()) j["move_rounding"] = value;
  const std::string path = Dir("TEST_TMPDIR", ".") + "/rover_cell_line_k_seat_rails.json";
  std::ofstream(path) << j.dump(2);
  return LoadLayout(path, error);
}

TEST(Rounding, TheLayoutsFieldIsReadAndBounded) {
  std::string error;
  const std::optional<Layout> without = WithRounding(nullptr, &error);
  ASSERT_TRUE(without) << error;
  EXPECT_EQ(without->move_rounding, 0.0);
  for (double ok : {0.0021, 0.3, kMaxMoveRounding}) {
    const std::optional<Layout> l = WithRounding(ok, &error);
    ASSERT_TRUE(l) << ok << ": " << error;
    EXPECT_EQ(l->move_rounding, ok);
  }
  for (const nlohmann::json& bad :
       {nlohmann::json(0.0), nlohmann::json(0.002), nlohmann::json(-0.1),
        nlohmann::json(kMaxMoveRounding + 0.01), nlohmann::json("0.3")}) {
    EXPECT_FALSE(WithRounding(bad, &error)) << bad;
    EXPECT_NE(error.find("move_rounding"), std::string::npos) << error;
  }
}

TEST(Rounding, ThePlanFileKeepsAMovesRounding) {
  Plan plan;
  plan.layout = "none";
  ArmPlan arm;
  arm.name = "arm";
  Segment s;
  s.kind = "move";
  s.t1 = 1.0;
  s.path = kCorner;
  arm.segments.push_back(s);
  s.rounding = 0.009375;
  arm.segments.push_back(s);
  plan.arms.push_back(arm);
  const std::string text = PlanToJson(plan);
  EXPECT_EQ(text.find("\"rounding\":0.000000"), std::string::npos);  // Named only when it has one.
  std::string error;
  const std::optional<Plan> read = PlanFromJson(text, &error);
  ASSERT_TRUE(read) << error;
  ASSERT_EQ(read->arms.size(), 1u);
  ASSERT_EQ(read->arms[0].segments.size(), 2u);
  EXPECT_EQ(read->arms[0].segments[0].rounding, 0.0);
  EXPECT_EQ(read->arms[0].segments[1].rounding, 0.009375);
  // Not one a layout could allow.
  std::string wide = text;
  const size_t at = wide.find("\"rounding\":0.009375");
  ASSERT_NE(at, std::string::npos);
  wide.replace(at, 19, "\"rounding\":0.750000");
  EXPECT_FALSE(PlanFromJson(wide, &error));
  EXPECT_NE(error.find("rounding"), std::string::npos) << error;
}

}  // namespace
}  // namespace cell::layout
