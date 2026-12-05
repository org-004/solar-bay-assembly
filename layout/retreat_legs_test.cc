// A layout's retreat_legs (layout/layout.h, run 036): the figures of a leg that
// leaves contact into free air. With the field a retreat is timed at its
// figures and an approach keeps leg_speed and leg_accel; the plan file names
// them and the verifier holds a plan to the layout's. Without it everything
// is as before: a retreat is timed as an approach, the plan file names no
// retreat figure, and a plan that brings one is refused. A layout's
// approach_legs (run 118) does the same for approaches, within bounds of
// their own (run 193), and leaves a retreat's figures alone.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr ? v : fallback;
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

std::string LayoutPath(const std::string& name) {
  return Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

// The layout `name` with its retreat_legs replaced by `legs` (null: none),
// written as <name>.json under the test's own directory and loaded.
std::optional<Layout> WithLegs(const std::string& name, const nlohmann::json& legs,
                               std::string* error) {
  nlohmann::json j = nlohmann::json::parse(ReadFile(LayoutPath(name)));
  j.erase("retreat_legs");
  if (!legs.is_null()) j["retreat_legs"] = legs;
  const std::string path = Env("TEST_TMPDIR", ".") + "/" + name + ".json";
  std::ofstream(path) << j.dump(2);
  return LoadLayout(path, error);
}

// A rover layout without the field (v27), one with it (v28), and the one
// whose committed plan is checked here (v26, without the field).
constexpr const char* kNoLegs = "rover_cell_v2";
constexpr const char* kLegs = "rover_cell_v3";
constexpr const char* kV1 = "rover_cell_v1";

// ArmMotion of the KR 210 of a layout's scene.
ArmMotion KukaMotion(const Layout& layout, const PlanFigures& f) {
  std::string error;
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(layout, ModelPaths::FromEnvironment(), 5.0, &error);
  EXPECT_NE(scene, nullptr) << error;
  for (int i = 0; scene && i < scene->ArmCount(); ++i) {
    if (scene->arm(i).use->model == "kr210_r2700_2") return MotionOf(*scene, i, f);
  }
  ADD_FAILURE() << "no KR 210 in " << layout.name;
  return {};
}

TEST(RetreatLegs, TheFieldIsReadAndBounded) {
  std::string error;
  const std::optional<Layout> no_legs = LoadLayout(LayoutPath(kNoLegs), &error);
  ASSERT_TRUE(no_legs.has_value()) << error;
  EXPECT_FALSE(no_legs->retreat_legs.has_value());
  const std::optional<Layout> fast = LoadLayout(LayoutPath(kLegs), &error);
  ASSERT_TRUE(fast.has_value()) << error;
  ASSERT_TRUE(fast->retreat_legs.has_value());
  EXPECT_EQ(fast->retreat_legs->speed, 0.5);
  EXPECT_EQ(fast->retreat_legs->accel, 3.0);
  // The field alone carries the figures: the layout without it reads none,
  // and the layout without the field given the other's reads its figures.
  // (No two rover layouts differ by this field alone.)
  const std::optional<Layout> legs_without = WithLegs(kLegs, nullptr, &error);
  ASSERT_TRUE(legs_without.has_value()) << error;
  EXPECT_FALSE(legs_without->retreat_legs.has_value());
  const nlohmann::json v3_legs =
      nlohmann::json::parse(ReadFile(LayoutPath(kLegs))).at("retreat_legs");
  const std::optional<Layout> no_legs_with = WithLegs(kNoLegs, v3_legs, &error);
  ASSERT_TRUE(no_legs_with.has_value()) << error;
  ASSERT_TRUE(no_legs_with->retreat_legs.has_value());
  EXPECT_EQ(no_legs_with->retreat_legs->speed, 0.5);
  EXPECT_EQ(no_legs_with->retreat_legs->accel, 3.0);
  const auto legs = [](double speed, double accel) {
    return nlohmann::json{{"speed", speed}, {"accel", accel}, {"basis", "test"}};
  };
  EXPECT_TRUE(WithLegs(kNoLegs, legs(0.25, 1.0), &error).has_value()) << error;
  // Run 193's caps: 2.0 m/s and 10 m/s^2 for a retreat (layout/layout.h).
  EXPECT_EQ(kMaxRetreatSpeed, 2.0);
  EXPECT_EQ(kMaxRetreatAccel, 10.0);
  EXPECT_TRUE(WithLegs(kNoLegs, legs(2.0, 10.0), &error).has_value()) << error;
  EXPECT_FALSE(WithLegs(kNoLegs, legs(2.01, 10.0), &error).has_value());
  EXPECT_NE(error.find("retreat_legs.speed"), std::string::npos) << error;
  EXPECT_NE(error.find("(0, 2] m/s"), std::string::npos) << error;
  EXPECT_FALSE(WithLegs(kNoLegs, legs(2.0, 10.01), &error).has_value());
  EXPECT_NE(error.find("retreat_legs.accel"), std::string::npos) << error;
  EXPECT_NE(error.find("(0, 10] m/s^2"), std::string::npos) << error;
  EXPECT_FALSE(WithLegs(kNoLegs, legs(0.0, 1.0), &error).has_value());
  EXPECT_FALSE(WithLegs(kNoLegs, nlohmann::json{{"speed", 0.5}, {"accel", 3.0}}, &error));
}

TEST(RetreatLegs, ARetreatRunsAtItsFiguresAndAnApproachAtTheLegs) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath(kNoLegs), &error);
  ASSERT_TRUE(l.has_value()) << error;
  PlanFigures f;
  // Without the field the two are one.
  EXPECT_EQ(f.retreat_speed, f.leg_speed);
  EXPECT_EQ(f.retreat_accel, f.leg_accel);
  const ArmMotion m = KukaMotion(*l, f);
  const Config a{0.0, -1.0, 1.0, 0.0, 0.5, 0.0, 0.0};
  Config b = a, c = a;
  b[1] += 0.01;
  c[1] += 0.03;
  for (double length : {0.10, 0.12, 0.15, 0.25, 0.40}) {
    EXPECT_EQ(RetreatDuration({a, b, c}, length, m, f), LegDuration({a, b, c}, length, m, f));
  }
  f.retreat_speed = 0.5;
  f.retreat_accel = 3.0;
  for (double length : {0.10, 0.12, 0.15, 0.25, 0.40}) {
    EXPECT_NEAR(LegDuration({a, b, c}, length, m, f),
                std::max(1.5 * length / 0.25, std::sqrt(6.0 * length / 1.0)), 1e-12);
    EXPECT_NEAR(RetreatDuration({a, b, c}, length, m, f),
                std::max(1.5 * length / 0.5, std::sqrt(6.0 * length / 3.0)), 1e-12);
  }
  // A 0.15 m retreat: 0.95 s by acceleration at the legs' figures, 0.55 s now.
  EXPECT_NEAR(RetreatDuration({a, b, c}, 0.15, m, f), std::sqrt(0.3), 1e-12);
  EXPECT_EQ(RetreatDuration({a, b}, 0.0, m, f), 0.0);
  // A joint's speed still bounds a retreat.
  Config far = a;
  far[0] += 2.0;
  EXPECT_NEAR(RetreatDuration({a, far}, 0.05, m, f), 1.5 * 2.0 / m.limits.velocity[0], 1e-12);
  // And so does its acceleration (run 193): the law's peak is 6 / t^2 of the
  // joint's turn, held to the acceleration its moves are planned with.
  Config turn = a;
  turn[0] += 0.5;
  const double by_accel = std::sqrt(6.0 * 0.5 / m.limits.acceleration[0]);
  ASSERT_GT(by_accel, 1.5 * 0.5 / m.limits.velocity[0]);
  ASSERT_GT(by_accel, std::sqrt(6.0 * 0.05 / 3.0));
  EXPECT_NEAR(RetreatDuration({a, turn}, 0.05, m, f), by_accel, 1e-12);
  EXPECT_NEAR(LegDuration({a, turn}, 0.05, m, f), by_accel, 1e-12);
}

TEST(RetreatLegs, ThePlanFileNamesThemOnlyWhenTheyDiffer) {
  // A committed plan without the figures reads them as the legs' and is
  // written again byte for byte.
  const std::string text = ReadFile(Env("PLAN_DIR", "rover_cell/plans") + "/" + kV1 + ".json");
  std::string error;
  std::optional<Plan> p = PlanFromJson(text, &error);
  ASSERT_TRUE(p.has_value()) << error;
  EXPECT_EQ(text.find("retreat_speed"), std::string::npos);
  EXPECT_EQ(p->figures.retreat_speed, p->figures.leg_speed);
  EXPECT_EQ(p->figures.retreat_accel, p->figures.leg_accel);
  EXPECT_EQ(PlanToJson(*p), text);
  p->figures.retreat_speed = 0.5;
  p->figures.retreat_accel = 3.0;
  const std::string fast = PlanToJson(*p);
  EXPECT_NE(fast.find("\"retreat_speed\":0.5,\"retreat_accel\":3,"), std::string::npos);
  const std::optional<Plan> back = PlanFromJson(fast, &error);
  ASSERT_TRUE(back.has_value()) << error;
  EXPECT_EQ(back->figures.retreat_speed, 0.5);
  EXPECT_EQ(back->figures.retreat_accel, 3.0);
  EXPECT_EQ(back->figures.leg_speed, 0.25);
  EXPECT_EQ(PlanToJson(*back), fast);
}

bool AnyFault(const VerifyReport& r, const std::string& words) {
  for (const std::string& f : r.faults) {
    if (f.find(words) != std::string::npos) return true;
  }
  return false;
}

std::string Faults(const VerifyReport& r) {
  std::string s;
  for (const std::string& f : r.faults) s += "  " + f + "\n";
  return s;
}

// The verifier holds the plan's retreat figures to the layout's, on the
// committed plan of rover_cell_v1 (three bays, without the schedule).
TEST(RetreatLegs, TheVerifierHoldsThePlanToTheLayout) {
  std::string error;
  const std::optional<Layout> l = LoadLayout(LayoutPath(kV1), &error);
  ASSERT_TRUE(l.has_value()) << error;
  const std::optional<Plan> plan =
      PlanFromJson(ReadFile(Env("PLAN_DIR", "rover_cell/plans") + "/" + kV1 + ".json"), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const std::string sha = Sha256OfFile(LayoutPath(kV1));
  VerifyOptions quick;
  quick.schedule = false;
  quick.edges = false;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::optional<CheckReport> checked = CheckReportOf(*l, sha, paths, ReportDir(), &error);
  ASSERT_TRUE(checked.has_value()) << error;
  const CheckReport& report = *checked;
  // As committed: it passes.
  const VerifyReport ok = VerifyPlanWithReport(*l, paths, *plan, sha, report, quick);
  EXPECT_TRUE(ok.ok) << Faults(ok);
  // A plan that brings faster retreats to a layout without the field.
  Plan faster = *plan;
  faster.figures.retreat_speed = 0.5;
  faster.figures.retreat_accel = 3.0;
  const VerifyReport r1 = VerifyPlanWithReport(*l, paths, faster, sha, report, quick);
  EXPECT_FALSE(r1.ok);
  EXPECT_TRUE(AnyFault(r1, "the plan's figure retreat_speed is 0.5, not ours, 0.25")) << Faults(r1);
  EXPECT_TRUE(AnyFault(r1, "the plan's figure retreat_accel is 3, not ours, 1")) << Faults(r1);
  // And the retreats, timed at the leg's figures, are not what those give.
  EXPECT_TRUE(AnyFault(r1, "the retreat's law")) << Faults(r1);
  // A layout with the field and a plan without it.
  Layout with = *l;
  with.retreat_legs = RetreatLegs{0.5, 3.0, "test"};
  const VerifyReport r2 = VerifyPlanWithReport(with, paths, *plan, sha, report, quick);
  EXPECT_FALSE(r2.ok);
  EXPECT_TRUE(AnyFault(r2, "the plan's figure retreat_speed is 0.25, not ours, 0.5")) << Faults(r2);
  // Both agree but the segments were timed at the legs' figures.
  const VerifyReport r3 = VerifyPlanWithReport(with, paths, faster, sha, report, quick);
  EXPECT_FALSE(AnyFault(r3, "retreat_speed")) << Faults(r3);
  EXPECT_TRUE(AnyFault(r3, "the retreat's law")) << Faults(r3);
  // An approach is still timed at leg_speed: no approach is at fault.
  for (const std::string& f : r3.faults) {
    EXPECT_EQ(f.find("approach"), std::string::npos) << f;
  }
}

// approach_legs (layout/layout.h, run 118): read within its own bounds (193),
// and the verifier holds the plan's leg figures to it.
TEST(ApproachLegs, TheFieldIsReadBoundedAndHeldByTheVerifier) {
  std::string error;
  auto with = [&](const nlohmann::json& legs) {
    nlohmann::json j = nlohmann::json::parse(ReadFile(LayoutPath(kV1)));
    j["approach_legs"] = legs;
    const std::string path = Env("TEST_TMPDIR", ".") + "/" + kV1 + ".json";
    std::ofstream(path) << j.dump(2);
    return LoadLayout(path, &error);
  };
  const auto legs = [](double speed, double accel) {
    return nlohmann::json{{"speed", speed}, {"accel", accel}, {"basis", "test"}};
  };
  const std::optional<Layout> plain = LoadLayout(LayoutPath(kV1), &error);
  ASSERT_TRUE(plain.has_value()) << error;
  EXPECT_FALSE(plain->approach_legs.has_value());
  const std::optional<Layout> fast = with(legs(0.5, 3.0));
  ASSERT_TRUE(fast.has_value()) << error;
  ASSERT_TRUE(fast->approach_legs.has_value());
  EXPECT_EQ(fast->approach_legs->speed, 0.5);
  EXPECT_FALSE(fast->retreat_legs.has_value());
  // Run 193's caps: 1.0 m/s and 6 m/s^2 for an approach, below a retreat's.
  EXPECT_EQ(kMaxApproachSpeed, 1.0);
  EXPECT_EQ(kMaxApproachAccel, 6.0);
  EXPECT_TRUE(with(legs(1.0, 6.0)).has_value()) << error;
  EXPECT_FALSE(with(legs(1.01, 6.0)).has_value());
  EXPECT_NE(error.find("approach_legs.speed"), std::string::npos) << error;
  EXPECT_NE(error.find("(0, 1] m/s"), std::string::npos) << error;
  EXPECT_FALSE(with(legs(1.0, 6.01)).has_value());
  EXPECT_NE(error.find("approach_legs.accel"), std::string::npos) << error;
  EXPECT_FALSE(with(legs(2.0, 10.0)).has_value());  // A retreat's figures are not an approach's.
  EXPECT_FALSE(with(nlohmann::json{{"speed", 0.5}, {"accel", 3.0}}).has_value());

  const std::optional<Plan> plan =
      PlanFromJson(ReadFile(Env("PLAN_DIR", "rover_cell/plans") + "/" + kV1 + ".json"), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const std::string sha = Sha256OfFile(LayoutPath(kV1));
  VerifyOptions quick;
  quick.schedule = false;
  quick.edges = false;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::optional<CheckReport> checked = CheckReportOf(*plain, sha, paths, ReportDir(), &error);
  ASSERT_TRUE(checked.has_value()) << error;
  const CheckReport& report = *checked;
  // A layout with the field and a plan timed without it.
  Layout l = *plain;
  l.approach_legs = RetreatLegs{0.5, 3.0, "test"};
  const VerifyReport r1 = VerifyPlanWithReport(l, paths, *plan, sha, report, quick);
  EXPECT_FALSE(r1.ok);
  EXPECT_TRUE(AnyFault(r1, "the plan's figure leg_speed is 0.25, not ours, 0.5")) << Faults(r1);
  EXPECT_TRUE(AnyFault(r1, "the plan's figure leg_accel is 1, not ours, 3")) << Faults(r1);
  // The plan's figures agree, but its approaches were timed at the old ones;
  // its retreats keep theirs (0.25 and 1, the default) and are not at fault.
  Plan faster = *plan;
  faster.figures.leg_speed = 0.5;
  faster.figures.leg_accel = 3.0;
  faster.figures.retreat_speed = 0.25;
  faster.figures.retreat_accel = 1.0;
  const VerifyReport r2 = VerifyPlanWithReport(l, paths, faster, sha, report, quick);
  EXPECT_FALSE(AnyFault(r2, "leg_speed")) << Faults(r2);
  EXPECT_FALSE(AnyFault(r2, "retreat")) << Faults(r2);
  EXPECT_TRUE(AnyFault(r2, "approach")) << Faults(r2);
  // The plan file names the retreat's figures, which now differ from the legs'.
  const std::string text = PlanToJson(faster);
  EXPECT_NE(text.find("\"retreat_speed\":0.25,\"retreat_accel\":1,"), std::string::npos);
  const std::optional<Plan> back = PlanFromJson(text, &error);
  ASSERT_TRUE(back.has_value()) << error;
  EXPECT_EQ(back->figures.leg_speed, 0.5);
  EXPECT_EQ(back->figures.retreat_speed, 0.25);
}

}  // namespace
}  // namespace cell::layout
