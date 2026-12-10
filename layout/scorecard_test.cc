// The scorecard (layout/scorecard.h): every committed rover_cell/scores/<name>.json is what
// score_layout computes for the layout, its plan and the rates as they are,
// every step of every plan maps to a kind of operation, and the counting
// rules give the figures they should on the committed layouts.

#include "layout/scorecard.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/cell_mass.h"
#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"
#include "physics/physics_record.h"

namespace cell::layout {
namespace {

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)),
                     std::istreambuf_iterator<char>());
}

struct Inputs {
  Layout layout;
  Plan plan;
  std::vector<Rate> rates;
  std::string layout_sha, plan_sha, rates_sha;
  // rover_cell/physics/<name>.json when the layout has one (none is committed yet).
  std::optional<PhysicsRecord> physics;
  std::string physics_sha;
};

std::optional<Inputs> Read(const std::string& name) {
  Inputs in;
  std::string error;
  const std::string layout_path = Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  const std::string plan_path = Dir("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  const std::string rates_path = Dir("SCORES_DIR", "rover_cell/scores") + "/rates.json";
  const auto layout = LoadLayout(layout_path, &error);
  EXPECT_TRUE(layout.has_value()) << error;
  const auto plan = PlanFromJson(ReadFile(plan_path), &error);
  EXPECT_TRUE(plan.has_value()) << plan_path << ": " << error;
  const auto rates = LoadRates(rates_path, &error);
  EXPECT_TRUE(rates.has_value()) << error;
  if (!layout || !plan || !rates) return std::nullopt;
  in.layout = *layout;
  in.plan = *plan;
  in.rates = *rates;
  in.layout_sha = Sha256OfFile(layout_path);
  in.plan_sha = Sha256OfFile(plan_path);
  in.rates_sha = Sha256OfFile(rates_path);
  const std::string physics_path =
      Dir("PHYSICS_DIR", "rover_cell/physics") + "/" + name + ".json";
  const std::string physics_text = ReadFile(physics_path);
  if (!physics_text.empty()) {
    in.physics = PhysicsRecordFromJson(physics_text, &error);
    EXPECT_TRUE(in.physics.has_value()) << physics_path << ": " << error;
    in.physics_sha = Sha256OfFile(physics_path);
  }
  return in;
}

std::optional<Scorecard> ComputeUncached(const std::string& name) {
  const std::optional<Inputs> in = Read(name);
  if (!in) return std::nullopt;
  std::string error;
  // A one-posture layout's checker report is the file its check_report rule
  // made once (layout/layout_report_file.h, run 039); the others' are computed.
  const std::optional<CheckReport> report = CheckReportOf(
      in->layout, in->layout_sha, ModelPaths::FromEnvironment(), ReportDir(), &error);
  EXPECT_TRUE(report.has_value()) << name << ": " << error;
  if (!report) return std::nullopt;
  auto card = ComputeScorecardWithReport(
      in->layout, in->plan, in->rates, ModelPaths::FromEnvironment(),
      in->layout_sha, in->plan_sha, in->rates_sha,
      in->physics ? &*in->physics : nullptr, *report, &error);
  EXPECT_TRUE(card.has_value()) << name << ": " << error;
  if (card) {
    card->physics_sha256 = in->physics_sha;
    card->mix = ComputeMix(*card, BayModules(in->layout), &error);
    EXPECT_TRUE(error.empty()) << name << ": " << error;
    EXPECT_TRUE(ApplyCellMassFile(&*card, &error)) << name << ": " << error;
  }
  return card;
}

// Computing takes about 12 s, so each layout's card is computed once.
std::optional<Scorecard> Compute(const std::string& name) {
  static std::map<std::string, std::optional<Scorecard>> cache;
  const auto found = cache.find(name);
  if (found != cache.end()) return found->second;
  return cache[name] = ComputeUncached(name);
}

// The committed plans, every one of three bays and with its scorecard.
std::vector<std::string> PlanNames() { return ListLayouts(Dir("PLAN_DIR", "rover_cell/plans")); }

StepTime Step(const std::string& what) {
  StepTime s;
  s.what = what;
  return s;
}

// One test per committed plan, so that the test's shards share the cards
// out. The parameter is the plan's index in PlanNames()
// (::testing::ValuesIn over strings makes GCC 14.2 crash).
class CommittedFile : public ::testing::TestWithParam<int> {};

TEST_P(CommittedFile, IsWhatTheProgramComputes) {
  const std::vector<std::string> names = PlanNames();
  ASSERT_LT(static_cast<size_t>(GetParam()), names.size());
  const std::string& name = names[GetParam()];
  const std::optional<Scorecard> card = Compute(name);
  ASSERT_TRUE(card.has_value());
  std::string committed =
      ReadFile(Dir("SCORES_DIR", "rover_cell/scores") + "/" + name + ".json");
  // rover_cell_v1's plan meets the lane's platforms since the rewrite made
  // them obstacles (plan_replay_staged_test, V1Plan, run 154): its card,
  // which a registered version keeps, is of the plan before.
  if (name == "rover_cell_v1") {
    for (const Gate& g : card->gates) {
      if (g.name == "least_clearance_m") EXPECT_FALSE(g.pass) << g.basis;
    }
    GTEST_SKIP() << name << ": its plan no longer verifies; its committed card is kept";
  }
  // Cards written before the rewrite name the rule's place then.
  for (size_t at = committed.find("docs/scorecard.md"); at != std::string::npos;
       at = committed.find("docs/scorecard.md", at)) {
    committed.replace(at, 4, "layout");
  }
  std::string error;
  const std::optional<Scorecard> recorded = ScorecardFromJson(committed, &error);
  ASSERT_TRUE(recorded.has_value()) << "rover_cell/scores/" << name << ".json: " << error;
  EXPECT_EQ(committed, ScorecardToJson(*card))
      << "rover_cell/scores/" << name
      << ".json is not what score_layout computes for rover_cell/layouts/" << name
      << ".json and rover_cell/plans/" << name << ".json as they are (layout sha256 now "
      << card->layout_sha256 << ", recorded " << recorded->layout_sha256
      << "; plan sha256 now " << card->plan_sha256 << ", recorded "
      << recorded->plan_sha256 << "; rates sha256 now " << card->rates_sha256
      << ", recorded " << recorded->rates_sha256
      << "). Run: bazel run --config=opt //layout:score_layout -- " << name
      << " --write";
}

INSTANTIATE_TEST_SUITE_P(EveryPlan, CommittedFile,
                         ::testing::Range(0, static_cast<int>(PlanNames().size())),
                         [](const ::testing::TestParamInfo<int>& i) {
                           return PlanNames()[i.param];
                         });

TEST(Scorecard, ThereAreCommittedPlans) { EXPECT_FALSE(PlanNames().empty()); }

TEST(Scorecard, EveryStepOfEveryPlanMaps) {
  for (const std::string& name : PlanNames()) {
    const std::optional<Inputs> in = Read(name);
    ASSERT_TRUE(in.has_value());
    std::string error;
    const auto counts = CountOperations(in->plan, in->rates, &error);
    ASSERT_TRUE(counts.has_value()) << name << ": " << error;
    int total = 0;
    for (const OperationCount& c : *counts) total += c.count;
    int steps = 0;  // One bay's: bay 0's.
    for (const StepTime& t : in->plan.steps) steps += t.bay == 0 ? 1 : 0;
    EXPECT_GE(total, steps) << name;
    // Every step of every bay maps, though only bay 0's are counted.
    for (const StepTime& t : in->plan.steps) {
      EXPECT_FALSE(OperationKinds(t).empty()) << name << " step " << t.number;
    }
  }
}

// cycle_s, one_bay_s and interval_s of every committed card are the plan's
// CycleFiguresOf, rounded as the card rounds them.
TEST(Scorecard, TheCycleFiguresAreThePlans) {
  for (const std::string& name : PlanNames()) {
    const std::optional<Inputs> in = Read(name);
    ASSERT_TRUE(in.has_value()) << name;
    std::string error;
    const std::optional<Scorecard> card = ScorecardFromJson(
        ReadFile(Dir("SCORES_DIR", "rover_cell/scores") + "/" + name + ".json"), &error);
    ASSERT_TRUE(card.has_value()) << name << ": " << error;
    const CycleFigures cycle = CycleFiguresOf(in->plan);
    ASSERT_EQ(cycle.bays, 3) << name;
    auto rounded = [](double v) { return std::round(v * 1e6) / 1e6; };
    const Measure* m = FindMeasure(*card, "cycle_s");
    ASSERT_NE(m, nullptr) << name;
    EXPECT_EQ(m->value, rounded(cycle.cycle_s)) << name;
    EXPECT_EQ(m->known, "planned");
    ASSERT_EQ(card->figures.size(), 2u) << name;
    EXPECT_EQ(card->figures[0].name, "one_bay_s");
    EXPECT_EQ(card->figures[0].value, rounded(cycle.one_bay_s)) << name;
    EXPECT_EQ(card->figures[0].value, rounded(in->plan.bay_planned_s)) << name;
    EXPECT_EQ(card->figures[1].name, "interval_s");
    EXPECT_EQ(card->figures[1].value, rounded(cycle.interval_s)) << name;
  }
}

// failures_per_bay counts one bay: bay 0's steps, one tube in and one bay out.
// A staged layout's transfer of the tube counts as one more unclamp, tube_in
// and clamp each.
TEST(Scorecard, TheOperationsAreOneBays) {
  for (const std::string& name : PlanNames()) {
    const std::optional<Inputs> in = Read(name);
    ASSERT_TRUE(in.has_value()) << name;
    int transfers = 0;
    for (const StepTime& step : in->plan.steps) {
      if (step.bay == 0 && step.what.rfind("move the tube to stage ", 0) == 0) {
        ++transfers;
      }
    }
    std::string error;
    const auto counts = CountOperations(in->plan, in->rates, &error);
    ASSERT_TRUE(counts.has_value()) << name << ": " << error;
    for (const OperationCount& c : *counts) {
      if (c.kind == "bay_out") EXPECT_EQ(c.count, 1) << name << " " << c.kind;
      if (c.kind == "tube_in" || c.kind == "clamp" || c.kind == "unclamp") {
        EXPECT_EQ(c.count, 1 + transfers) << name << " " << c.kind;
      }
      // Four a module: 36 in a bay of nine ("bay_modules", run 141).
      if (c.kind == "locate") EXPECT_EQ(c.count, PointCount(in->layout, "locate")) << name;
    }
  }
}

TEST(Scorecard, OperationKindsOfSteps) {
  using Kinds = std::vector<std::string>;
  EXPECT_EQ(OperationKinds(Step("tube in")), Kinds({"tube_in"}));
  EXPECT_EQ(OperationKinds(Step("clamp")), Kinds({"clamp"}));
  EXPECT_EQ(OperationKinds(Step("take rail 3")), Kinds({"grip", "arm_move"}));
  EXPECT_EQ(OperationKinds(Step("take a pin magazine")),
            Kinds({"grip", "arm_move"}));
  EXPECT_EQ(OperationKinds(Step("set module 4")),
            Kinds({"set_down", "arm_move"}));
  EXPECT_EQ(OperationKinds(Step("pin 5/2")), Kinds({"pin_set", "arm_move"}));
  EXPECT_EQ(OperationKinds(Step("tool change")),
            Kinds({"tool_change", "arm_move"}));
  EXPECT_EQ(OperationKinds(Step("back to wait")), Kinds({"arm_move"}));
  EXPECT_EQ(OperationKinds(Step("release")), Kinds({"unclamp"}));
  EXPECT_EQ(OperationKinds(Step("bay out")), Kinds({"bay_out"}));
  EXPECT_EQ(OperationKinds(Step("move the tube to stage 2")),
            Kinds({"unclamp", "tube_in", "clamp"}));
  EXPECT_TRUE(OperationKinds(Step("move the tube")).empty());
  EXPECT_TRUE(OperationKinds(Step("juggle 3")).empty());
  EXPECT_TRUE(OperationKinds(Step("")).empty());
}

TEST(Scorecard, AnUnknownStepIsAnErrorThatNamesIt) {
  const std::optional<Inputs> in = Read("rover_cell_v4");
  ASSERT_TRUE(in.has_value());
  Plan plan = in->plan;
  StepTime odd = Step("juggle 3");
  odd.number = 777;
  plan.steps.push_back(odd);
  std::string error;
  EXPECT_FALSE(CountOperations(plan, in->rates, &error).has_value());
  EXPECT_NE(error.find("777"), std::string::npos) << error;
  EXPECT_NE(error.find("juggle 3"), std::string::npos) << error;
}

TEST(Scorecard, TheChosenLayoutsCard) {
  const std::optional<Inputs> in = Read("rover_cell_v4");
  ASSERT_TRUE(in.has_value());
  const std::optional<Scorecard> card = Compute("rover_cell_v4");
  ASSERT_TRUE(card.has_value());
  auto value = [&](const std::string& name) {
    const Measure* m = FindMeasure(*card, name);
    EXPECT_NE(m, nullptr) << name;
    return m != nullptr ? m->value : std::nullopt;
  };
  ASSERT_EQ(card->measures.size(), 10u);
  EXPECT_EQ(value("arms"), 5.0);
  // One bay is bay 0 of v29's committed plan, its bay_planned_s.
  ASSERT_EQ(card->figures.size(), 2u);
  EXPECT_EQ(card->figures[0].name, "one_bay_s");
  EXPECT_EQ(card->figures[0].value, 536.72865);
  EXPECT_EQ(card->figures[1].name, "interval_s");
  EXPECT_LT(value("cycle_s"), 536.72865);
  EXPECT_EQ(value("physics_share"), 0.0);
  EXPECT_FALSE(value("placement_mm").has_value());
  EXPECT_FALSE(value("input_tolerance").has_value());
  EXPECT_FALSE(value("plan_s").has_value());
  // v4 was chosen on 2026-12-03 although its KR 210s asked up to 1.42 and
  // 1.29 of a joint motor's limit (run 154): since task 199 the motor torque
  // gate fails it, and only it.
  ASSERT_EQ(card->gates.size(), 4u);
  for (const Gate& g : card->gates) {
    EXPECT_EQ(g.pass, g.name != kTorqueGateName) << g.name << ": " << g.basis;
  }
  EXPECT_EQ(card->gates.back().name, kTorqueGateName);
  // Since task 220 every arm is gated; on KUKA's motors (task 227) the worst
  // against its limit is module_arm_a's KR 210, 1.89 against 0.88 (1.42 on
  // our armature).
  EXPECT_NEAR(card->gates.back().figure, 1.89, 0.01);
  for (const ArmTorque& t : card->torque) {
    if (t.arm == "module_arm_a") EXPECT_NEAR(t.ratio, 1.89, 0.01);
  }
  EXPECT_FALSE(card->pass);
  const std::optional<double> mass = value("mass_in_transit_kg");
  ASSERT_TRUE(mass.has_value());
  // Within the gate's limit, the owner's for one platform (10,700 kg, run
  // 413), and v29's figure as score_layout computes it.
  EXPECT_LE(*mass, 10700.0);
  EXPECT_NEAR(*mass, 6260.0, 0.05);
  double sum = 0.0;
  for (const MassPart& p : card->mass_in_transit) {
    sum += p.mass_kg;
    // The names of the arms ("module_arm", "pin_arm_a") are not bay parts.
    // Nor are the arms' tools ("module_gripper"); the longest names first.
    std::string name = p.name;
    std::vector<std::string> names;
    for (const ArmUse& arm : in->layout.arms) {
      names.push_back(arm.name);
      for (const Tool& t : arm.tools) names.push_back(t.name);
    }
    std::sort(names.begin(), names.end(),
              [](const std::string& x, const std::string& y) { return x.size() > y.size(); });
    for (const std::string& n : names) {
      for (size_t at = name.find(n); at != std::string::npos; at = name.find(n)) {
        name.erase(at, n.size());
      }
    }
    for (const char* word :
         {"module", "rail", "tube", "bolt", "pallet", "base"}) {
      EXPECT_EQ(p.component.find(word), std::string::npos) << p.component;
      EXPECT_EQ(name.find(word), std::string::npos) << p.name;
    }
    EXPECT_NE(p.component, "stocks inside");
  }
  EXPECT_NEAR(sum, *mass, 0.05);
  ASSERT_EQ(card->mass_left_out.size(), 2u);
  for (const MassLeftOut& p : card->mass_left_out) {
    EXPECT_EQ(p.part.component, "stocks inside");
    EXPECT_FALSE(p.why.empty());
  }
}

TEST(Scorecard, CountingRulesOnTheChosenLayout) {
  const std::optional<Inputs> in = Read("rover_cell_v4");
  ASSERT_TRUE(in.has_value());
  auto count = [](const std::vector<Count>& counts, const std::string& kind) {
    for (const Count& c : counts) {
      if (c.kind == kind) return c.count;
    }
    return -1;
  };
  const std::vector<Count> parts = PartCount(in->layout);
  EXPECT_EQ(count(parts, "arm"), 5);
  EXPECT_EQ(count(parts, "holder_stand"), count(parts, "holder_grip"));
  EXPECT_EQ(count(parts, "holder_end_unit"), 1);
  EXPECT_EQ(count(parts, "item"), 2);
  EXPECT_EQ(count(parts, "pin_magazine"), 4);
  const std::vector<Count> axes = DrivenAxes(in->layout);
  EXPECT_EQ(count(axes, "arm_joint"), 30);
  EXPECT_EQ(count(axes, "holder_angle_pin"), 1);
}

// v28 (rover_cell_v3, four arms) and v29 (rover_cell_v4, the same cell with
// a second module arm).
TEST(Scorecard, FewerArmsLessEverything) {
  const std::optional<Scorecard> two = Compute("rover_cell_v3");
  const std::optional<Scorecard> three = Compute("rover_cell_v4");
  ASSERT_TRUE(two.has_value());
  ASSERT_TRUE(three.has_value());
  auto value = [](const Scorecard& card, const char* name) {
    const Measure* m = FindMeasure(card, name);
    EXPECT_NE(m, nullptr) << card.layout << " has no measure " << name;
    EXPECT_TRUE(m != nullptr && m->value.has_value())
        << card.layout << ": " << name << " is not known";
    return m != nullptr ? m->value.value_or(0.0) : 0.0;
  };
  for (const char* name : {"part_count", "arms", "mass_in_transit_kg"}) {
    EXPECT_LT(value(*two, name), value(*three, name)) << name;
  }
  EXPECT_GT(value(*two, "cycle_s"), value(*three, "cycle_s"));
}

TEST(Scorecard, JsonRoundTrips) {
  const std::optional<Scorecard> card = Compute("rover_cell_v4");
  ASSERT_TRUE(card.has_value());
  const std::string text = ScorecardToJson(*card);
  std::string error;
  const std::optional<Scorecard> back = ScorecardFromJson(text, &error);
  ASSERT_TRUE(back.has_value()) << error;
  EXPECT_EQ(ScorecardToJson(*back), text);
  EXPECT_FALSE(ScorecardFromJson("{}", &error).has_value());
}

TEST(Scorecard, RatesAreChecked) {
  std::string error;
  EXPECT_TRUE(LoadRates(Dir("SCORES_DIR", "rover_cell/scores") + "/rates.json", &error)
                  .has_value())
      << error;
  EXPECT_FALSE(LoadRates("no/such/rates.json", &error).has_value());
}

}  // namespace
}  // namespace cell::layout
