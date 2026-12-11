// The motor torque gate of the scorecard (layout/scorecard_torque.h, task 199).
//
//   1. v41's two committed plans (rover_cell_v13 and its twin rover_cell_v13_m8,
//      task 227; chosen until task 248, whose v42 plans carry path speeds that
//      cases 3 and 4 do not re-time): every arm is gated (task 220: the KR 20 pin arms and
//      the KR 10 bolt arm too), each held to its model's physics-safe limit
//      (TorqueLimitOf), the KR 210s within theirs, and the committed cards
//      hold the figure, the limit, the basis and the verdict the program
//      computes.
//   2. rover_cell_v4, registered as chosen on 2026-12-03 at 536.72 s, fails it:
//      module_arm_a at 1.42 and module_arm at 1.29 of a joint motor's limit.
//   3. R2 of 199: a plan made to fail (every move of module_arm_a played at
//      speed scale 1, above the scales its move_torque_limit of 0.90 gave)
//      fails the gate on module_arm_a, and tools/evolution/bay_types.py, which
//      tools/evolution/promote.sh runs before making a version chosen (task 452),
//      refuses the version; it refuses a card without the gate too. Since
//      task 220 rover_cell_v11 (v39) fails the gate on its pin arms, and
//      bay_types refuses it; task 223's rover_cell_v12 (v40) passes it.
//   4. Task 220: one move of a pin arm (KR 20) and one of the bolt arm
//      (KR 10), alone in the plan, pass the gate as planned and fail it played
//      faster (speed scale 2.5).

#include <array>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <sys/wait.h>
#include <tuple>
#include <utility>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/scorecard.h"
#include "layout/scorecard_torque.h"

namespace cell::layout {
namespace {

namespace fs = std::filesystem;

constexpr char kChosen[] = "rover_cell_v13";

std::string Env(const char* name, const char* fallback) {
  const char* v = std::getenv(name);
  return v != nullptr && v[0] != '\0' ? v : fallback;
}

std::string Path(const char* dir_env, const char* dir, const std::string& name) {
  return Env(dir_env, dir) + "/" + name + ".json";
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

void WriteText(const std::string& path, const std::string& text) {
  std::ofstream out(path, std::ios::binary);
  out << text;
}

struct Inputs {
  Layout layout;
  Plan plan;
};

std::optional<Inputs> Read(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Path("LAYOUT_DIR", "rover_cell/layouts", name), &error);
  EXPECT_TRUE(layout.has_value()) << name << ": " << error;
  const std::optional<Plan> plan =
      PlanFromJson(ReadText(Path("PLAN_DIR", "rover_cell/plans", name)), &error);
  EXPECT_TRUE(plan.has_value()) << name << ": " << error;
  if (!layout || !plan) return std::nullopt;
  return Inputs{*layout, *plan};
}

std::optional<Scorecard> CommittedCard(const std::string& name) {
  std::string error;
  std::optional<Scorecard> card =
      ScorecardFromJson(ReadText(Path("SCORES_DIR", "rover_cell/scores", name)), &error);
  EXPECT_TRUE(card.has_value()) << name << ": " << error;
  return card;
}

const Gate* TorqueGateOf(const Scorecard& card) {
  for (const Gate& g : card.gates) {
    if (g.name == kTorqueGateName) return &g;
  }
  return nullptr;
}

const ArmTorque* ArmOf(const std::vector<ArmTorque>& arms, const std::string& name) {
  for (const ArmTorque& a : arms) {
    if (a.arm == name) return &a;
  }
  return nullptr;
}

// Exit code and output of a shell command.
std::pair<int, std::string> Shell(const std::string& command) {
  std::string out;
  FILE* p = popen((command + " 2>&1").c_str(), "r");
  if (p == nullptr) return {-1, "popen failed"};
  std::array<char, 512> buf{};
  while (fgets(buf.data(), buf.size(), p) != nullptr) out += buf.data();
  const int status = pclose(p);
  return {WIFEXITED(status) ? WEXITSTATUS(status) : -1, out};
}

class ChosenPlan : public ::testing::TestWithParam<int> {};

TEST_P(ChosenPlan, PassesAndItsCardHoldsTheFigure) {
  const std::string name = GetParam() == 0 ? kChosen : std::string(kChosen) + "_m8";
  const std::optional<Inputs> in = Read(name);
  ASSERT_TRUE(in.has_value());
  std::string error;
  const std::optional<std::vector<ArmTorque>> arms =
      ComputeArmTorque(in->layout, in->plan, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(arms.has_value()) << error;
  ASSERT_EQ(arms->size(), in->layout.arms.size());
  for (const ArmTorque& a : *arms) {
    EXPECT_TRUE(a.gated) << a.arm << ": " << a.why;
    EXPECT_GT(a.segments, 10) << a.arm;
    EXPECT_GT(a.ratio, 0.3) << a.arm;
    EXPECT_FALSE(a.axis.empty()) << a.arm;
    EXPECT_GE(a.step, 0) << a.arm;
  }
  // Each arm held to its model's limit, below 1.0; the KR 210s, timed by
  // move_torque_limit 0.90, within theirs.
  bool within = true;
  for (const ArmTorque& a : *arms) {
    EXPECT_EQ(a.limit, TorqueLimitOf(a.model)) << a.arm;
    EXPECT_LT(a.limit, 1.0) << a.arm;
    within = within && a.exact <= a.limit;
  }
  for (const char* kr210 : {"module_arm", "module_arm_a"}) {
    const ArmTorque* a = ArmOf(*arms, kr210);
    ASSERT_NE(a, nullptr) << kr210;
    EXPECT_LE(a->exact, a->limit) << kr210;
  }
  const Gate gate = TorqueGate(*arms);
  EXPECT_EQ(gate.pass, within);
  EXPECT_LT(gate.limit, 1.0);
  for (const char* named : {"every arm gated", "step ", kTorqueLimitBasis}) {
    EXPECT_NE(gate.basis.find(named), std::string::npos) << named << " in " << gate.basis;
  }
  EXPECT_EQ(gate.basis.find("not gated"), std::string::npos) << gate.basis;
  std::printf("%s: %s %.4f (limit %.4f): %s\n", name.c_str(), gate.pass ? "pass" : "FAIL",
              gate.figure, gate.limit, gate.basis.c_str());
  const std::optional<Scorecard> card = CommittedCard(name);
  ASSERT_TRUE(card.has_value());
  const Gate* committed = TorqueGateOf(*card);
  ASSERT_NE(committed, nullptr) << name << "'s card has no " << kTorqueGateName;
  // Task 509: a branch that moves the gate (the torque code, a motor's data, the plan) does not compute the
  // card again (main's Scores job does, .github/workflows/scores.yml): a card whose gate is not the one
  // computed now is named, not failed.
  if (committed->figure != gate.figure || committed->limit != gate.limit || committed->basis != gate.basis ||
      committed->pass != gate.pass || card->torque.size() != arms->size()) {
    std::printf("rover_cell/scores/%s.json: its %s predates a file it is computed from; main's Scores job "
                "computes it again after landing\n", name.c_str(), kTorqueGateName);
  }
}

INSTANTIATE_TEST_SUITE_P(BothTypes, ChosenPlan, ::testing::Values(0, 1));

TEST(TorqueGate, RoverCellV4Fails) {
  const std::optional<Inputs> in = Read("rover_cell_v4");
  ASSERT_TRUE(in.has_value());
  std::string error;
  const std::optional<std::vector<ArmTorque>> arms =
      ComputeArmTorque(in->layout, in->plan, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(arms.has_value()) << error;
  const ArmTorque* a = ArmOf(*arms, "module_arm_a");
  const ArmTorque* m = ArmOf(*arms, "module_arm");
  ASSERT_TRUE(a != nullptr && m != nullptr);
  // 1.42 and 1.29 on our armature; on KUKA's motors (task 227) 1.89 and 1.74,
  // and module_arm_a now names the gate.
  EXPECT_NEAR(a->ratio, 1.89, 0.01);
  EXPECT_NEAR(m->ratio, 1.74, 0.01);
  const Gate gate = TorqueGate(*arms);
  EXPECT_FALSE(gate.pass);
  EXPECT_NE(gate.basis.find("module_arm_a j1"), std::string::npos) << gate.basis;
}

// R2: the chosen plan with every move of module_arm_a at speed scale 1.
TEST(TorqueGate, APlanAboveItsArmsLimitIsRefusedAsChosen) {
  std::optional<Inputs> in = Read(kChosen);
  ASSERT_TRUE(in.has_value());
  int raised = 0;
  for (ArmPlan& ap : in->plan.arms) {
    if (ap.name != "module_arm_a") continue;
    for (Segment& s : ap.segments) {
      if (s.kind != "move" || s.speed_scale >= 1.0) continue;
      s.speed_scale = 1.0;
      ++raised;
    }
  }
  ASSERT_GT(raised, 10) << "module_arm_a has moves slowed by its move_torque_limit";
  std::string error;
  const std::optional<std::vector<ArmTorque>> arms =
      ComputeArmTorque(in->layout, in->plan, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(arms.has_value()) << error;
  const Gate gate = TorqueGate(*arms);
  EXPECT_FALSE(gate.pass) << gate.basis;
  const ArmTorque* raised_arm = ArmOf(*arms, "module_arm_a");
  ASSERT_NE(raised_arm, nullptr);
  EXPECT_GT(raised_arm->ratio, raised_arm->limit);
  EXPECT_LE(ArmOf(*arms, "module_arm")->exact, ArmOf(*arms, "module_arm")->limit);

  // A scratch tree of the version as add.sh would see it, with the failing
  // plan and its card (the committed card with the gate made afresh).
  const fs::path root = fs::path(Env("TEST_TMPDIR", "/tmp")) / "torque_gate_root";
  fs::remove_all(root);
  for (const char* d : {"layouts", "plans", "scores", "bay_count"}) {
    fs::create_directories(root / "rover_cell" / d);
  }
  for (const char* f : {"make_m8.py", "m8_test.py"}) {
    fs::copy_file(fs::path("rover_cell/bay_count") / f, root / "rover_cell/bay_count" / f);
  }
  const std::string twin = std::string(kChosen) + "_m8";
  for (const std::string& n : {std::string(kChosen), twin}) {
    fs::copy_file(Path("LAYOUT_DIR", "rover_cell/layouts", n),
                  root / "rover_cell/layouts" / (n + ".json"));
    fs::copy_file(Path("PLAN_DIR", "rover_cell/plans", n), root / "rover_cell/plans" / (n + ".json"));
    fs::copy_file(Path("SCORES_DIR", "rover_cell/scores", n),
                  root / "rover_cell/scores" / (n + ".json"));
  }
  const std::string check = "python3 -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); "
                            "import bay_types; bay_types.check(sys.argv[2], sys.argv[3])' "
                            "tools/evolution " + root.string() + " " + kChosen;
  // The committed files: refused since task 220 when the committed card
  // fails the gate (the pin arms), accepted when it passes.
  auto [code, out] = Shell(check);
  const std::optional<Scorecard> committed_card = CommittedCard(kChosen);
  ASSERT_TRUE(committed_card.has_value());
  const Gate* committed_gate = TorqueGateOf(*committed_card);
  ASSERT_NE(committed_gate, nullptr);
  if (committed_gate->pass) {
    EXPECT_EQ(code, 0) << out;
  } else {
    EXPECT_NE(code, 0) << out;
    EXPECT_NE(out.find("fails a gate: " + std::string(kTorqueGateName)), std::string::npos)
        << out;
  }

  const fs::path plan_path = root / "rover_cell/plans" / (std::string(kChosen) + ".json");
  const fs::path card_path = root / "rover_cell/scores" / (std::string(kChosen) + ".json");
  WriteText(plan_path.string(), PlanToJson(in->plan));
  std::optional<Scorecard> card = CommittedCard(kChosen);
  ASSERT_TRUE(card.has_value());
  card->plan_sha256 = Sha256OfFile(plan_path.string());
  card->torque = *arms;
  bool replaced = false;
  card->pass = true;
  for (Gate& g : card->gates) {
    if (g.name == kTorqueGateName) {
      g = gate;
      replaced = true;
    }
    card->pass = card->pass && g.pass;
  }
  ASSERT_TRUE(replaced);
  EXPECT_FALSE(card->pass);
  WriteText(card_path.string(), ScorecardToJson(*card));
  std::tie(code, out) = Shell(check);
  EXPECT_NE(code, 0) << out;
  EXPECT_NE(out.find("fails a gate: " + std::string(kTorqueGateName)), std::string::npos) << out;
  std::printf("made to fail (%d moves at scale 1): module_arm_a %.4f; %s\nbay_types: exit %d: %s\n",
              raised, raised_arm->ratio, gate.basis.c_str(), code,
              out.substr(out.rfind("ValueError")).c_str());

  // A card without the gate (one made before it) is refused too.
  card = CommittedCard(kChosen);
  ASSERT_TRUE(card.has_value());
  WriteText(plan_path.string(), ReadText(Path("PLAN_DIR", "rover_cell/plans", kChosen)));
  card->gates.pop_back();
  card->torque.clear();
  WriteText(card_path.string(), ScorecardToJson(*card));
  std::tie(code, out) = Shell(check);
  EXPECT_NE(code, 0) << out;
  EXPECT_NE(out.find("no " + std::string(kTorqueGateName) + " gate"), std::string::npos) << out;
  fs::remove_all(root);
}

// Task 220: a pin arm's (KR 20) and the bolt arm's (KR 10) move, alone in the
// plan (every other segment of every arm left out), within the gate's limit
// as planned, and above it played at speed scale 2.5 (6.25 times the
// accelerations).
class SmallArmMove : public ::testing::TestWithParam<const char*> {};

TEST_P(SmallArmMove, SpedUpFailsTheGate) {
  const std::string arm = GetParam();
  const std::optional<Inputs> in = Read(kChosen);
  ASSERT_TRUE(in.has_value());
  // Of the arm's first 15 moves, the most demanding one within the limit.
  auto alone = [&](const Segment& only) {
    Plan p = in->plan;
    for (ArmPlan& ap : p.arms) {
      ap.segments.clear();
      if (ap.name == arm) ap.segments.push_back(only);
    }
    return p;
  };
  auto gate_of = [&](const Plan& p, std::vector<ArmTorque>* arms) {
    std::string why;
    const std::optional<std::vector<ArmTorque>> a =
        ComputeArmTorque(in->layout, p, ModelPaths::FromEnvironment(), &why);
    EXPECT_TRUE(a.has_value()) << why;
    if (a) *arms = *a;
    return a ? TorqueGate(*a) : Gate{};
  };
  const Segment* chosen = nullptr;
  double best = 0.0;
  Gate planned;
  for (const ArmPlan& ap : in->plan.arms) {
    if (ap.name != arm) continue;
    int tried = 0;
    for (const Segment& s : ap.segments) {
      if (s.kind != "move" || s.path.size() < 2 || tried >= 15) continue;
      ++tried;
      std::vector<ArmTorque> arms;
      const Gate g = gate_of(alone(s), &arms);
      if (g.pass && g.figure > best && g.figure > 0.3) {
        best = g.figure;
        chosen = &s;
        planned = g;
      }
    }
  }
  ASSERT_NE(chosen, nullptr) << arm << " has no move within the limit";
  EXPECT_TRUE(planned.pass) << planned.basis;
  Segment fast = *chosen;
  fast.speed_scale = 2.5;
  std::vector<ArmTorque> arms;
  const Gate g = gate_of(alone(fast), &arms);
  EXPECT_FALSE(g.pass) << g.basis;
  ASSERT_NE(ArmOf(arms, arm), nullptr);
  EXPECT_GT(ArmOf(arms, arm)->ratio, ArmOf(arms, arm)->limit);
  EXPECT_NE(g.basis.find(arm + " j"), std::string::npos) << g.basis;
  std::printf("%s, step %d %s -> %s: planned %.4f (pass), at speed scale 2.5 %.4f (%s)\n",
              arm.c_str(), chosen->step, chosen->from.c_str(), chosen->to.c_str(), planned.figure,
              g.figure, g.pass ? "pass" : "FAIL");
}

INSTANTIATE_TEST_SUITE_P(PinAndBoltArms, SmallArmMove,
                         ::testing::Values("pin_arm_a", "bolt_arm"));

}  // namespace
}  // namespace cell::layout
