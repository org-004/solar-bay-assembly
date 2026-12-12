// The tacked stage in the fault count (task 454): BayFaults runs each
// module's tacked stage (physics/fault_tack.cc, physics/physics_tack.h) and
// counts its faults. A bay of one module, planned by hand: held by its two
// tacks on its rail at +y (holes 2, 3), its finish rivets (0, 1) set after
// its arm lets go. If the stage leaves the count, these fail.

#include <memory>
#include <optional>
#include <string>

#include <gtest/gtest.h>

#include "physics/fault_count.h"

namespace cell::layout {
namespace {

FaultTables Tables() {
  std::string error;
  const std::optional<FaultTables> t = ReadFaultTables("rover_cell/faults", &error);
  EXPECT_TRUE(t.has_value()) << error;
  return t.value_or(FaultTables{});
}

BayType OneModule() {
  BayType type;
  type.name = "one_module";
  type.layout.bay_modules = 1;
  type.world = std::make_unique<PhysicsWorld>();
  auto step = [&](int number, const std::string& kind, int index, const std::string& arm) {
    BayStep s;
    s.number = number;
    s.kind = kind;
    s.index = index;
    s.arm = arm;
    s.what = kind + " " + std::to_string(index);
    type.world->report.steps.push_back(s);
  };
  step(1, "module_take", 0, "module_arm");
  step(2, "module_set", 0, "module_arm");
  ArmPlan arm{"module_arm", {}};
  auto seg = [](const std::string& kind, int step_number, double t0, double t1) {
    Segment s;
    s.kind = kind;
    s.step = step_number;
    s.t0 = t0;
    s.t1 = t1;
    return s;
  };
  arm.segments = {seg("approach", 2, 5.0, 6.0), seg("work", 2, 6.0, 7.0),
                  seg("retreat", 2, 10.0, 10.3)};
  type.plan.arms.push_back(arm);
  for (int hole = 0; hole < 4; ++hole) {
    step(3 + hole, "rivet", hole, "rivet_arm");
    const bool tack = hole >= 2;
    ArmPlan r{"rivet_arm_" + std::to_string(hole), {}};
    r.segments = tack ? std::vector<Segment>{seg("approach", 3 + hole, 6.5, 7.0),
                                             seg("work", 3 + hole, 7.0, 10.0)}
                      : std::vector<Segment>{seg("approach", 3 + hole, 10.5, 11.0),
                                             seg("work", 3 + hole, 11.0, 14.3)};
    type.plan.arms.push_back(r);
  }
  type.tack_plans = TackPlans(type.layout, type.plan, type.world->report);
  return type;
}

std::vector<FaultRun> Runs() {
  FaultRun run;
  run.ok = true;
  run.take = 0;
  run.arm = "module_arm";
  PhysicsTake t;
  t.module = 0;
  t.take = 0;
  run.record.takes.push_back(t);
  return {run};
}

TEST(TackFaults, ThePlanGivesTheTacksAndTheStage) {
  const BayType type = OneModule();
  ASSERT_EQ(type.tack_plans.size(), 1u);
  const TackPlan& p = type.tack_plans[0];
  EXPECT_EQ(p.release, 10.0);
  ASSERT_EQ(p.rivets.size(), 4u);
  for (const auto& r : p.rivets) EXPECT_EQ(r.tack, r.hole >= 2) << r.hole;
}

TEST(TackFaults, AsPlannedTheStageRunsAndHolds) {
  const FaultTables tables = Tables();
  const BayType type = OneModule();
  const Draws zero(tables, 1, {}, true);
  std::vector<TackFigure> tack;
  FaultMargins margins;
  const std::vector<Fault> f =
      BayFaults(type, 0, Runs(), zero, 3.65, &margins, nullptr, nullptr, nullptr, &tack);
  EXPECT_TRUE(f.empty()) << f.front().kind << " " << f.front().value;
  ASSERT_EQ(tack.size(), 1u);
  EXPECT_TRUE(tack[0].stage.ok) << tack[0].stage.error;
  EXPECT_EQ(margins.count("tack lift"), 1u);
  EXPECT_EQ(margins.count("tack pull"), 1u);
  EXPECT_GT(margins["tack lift"].room, 0.0);
}

// A 15 m/s gust (above the site's limit) lifting the module's untacked edge,
// with the finish rivets' push: the outer-rail tack lets it tip.
TEST(TackFaults, AGustBeyondTheLimitTipsTheOuterRailTack) {
  const FaultTables tables = Tables();
  const BayType type = OneModule();
  int lifted = 0;
  for (int bay = 0; bay < 12; ++bay) {
    const Draws windy(tables, 1, {}, false, {{"wind_gust", 15.0}, {"wind_direction", 90.0}});
    for (const Fault& f : BayFaults(type, bay, Runs(), windy, 3.65)) {
      if (f.kind == "tack_corner_lift") {
        ++lifted;
        EXPECT_EQ(f.outcome, "line_stops");
        EXPECT_FALSE(f.cause.empty());
      }
    }
  }
  EXPECT_GT(lifted, 0);
}

}  // namespace
}  // namespace cell::layout
