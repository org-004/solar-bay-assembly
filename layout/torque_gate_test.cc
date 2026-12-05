// The motor torque gate of the scorecard (layout/scorecard_torque.h, task 199).
//
//   1. The chosen version's two committed plans (rover_cell_v11 and its twin
//      rover_cell_v11_m8) pass, and their committed cards hold the figure the
//      program computes; the arms without motor torque limits are named as not
//      gated.
//   2. rover_cell_v4, registered as chosen on 2026-12-03 at 536.72 s, fails it:
//      module_arm_a at 1.42 and module_arm at 1.29 of a joint motor's limit.
//   3. R2: a plan made to fail (every move of module_arm_a played at speed
//      scale 1, above the scales its move_torque_limit of 0.90 gave) fails the
//      gate, and tools/evolution/bay_types.py, which add.sh and pages.py add
//      run before registering a version as chosen, refuses the version; it
//      refuses a card without the gate too, and accepts the committed files.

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

constexpr char kChosen[] = "rover_cell_v11";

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
  for (const char* gated : {"module_arm", "module_arm_a"}) {
    const ArmTorque* a = ArmOf(*arms, gated);
    ASSERT_NE(a, nullptr) << gated;
    EXPECT_TRUE(a->gated) << gated;
    EXPECT_GT(a->segments, 100) << gated;
    EXPECT_GT(a->ratio, 0.5) << gated;
    EXPECT_LE(a->ratio, 1.0) << gated;
    EXPECT_FALSE(a->axis.empty());
    EXPECT_GE(a->step, 0);
  }
  for (const char* not_gated : {"pin_arm_a", "pin_arm_b", "bolt_arm"}) {
    const ArmTorque* a = ArmOf(*arms, not_gated);
    ASSERT_NE(a, nullptr) << not_gated;
    EXPECT_FALSE(a->gated) << not_gated;
    EXPECT_NE(a->why.find("no motor torque limits"), std::string::npos) << a->why;
  }
  const Gate gate = TorqueGate(*arms);
  EXPECT_TRUE(gate.pass) << gate.basis;
  EXPECT_LE(gate.figure, 1.0);
  for (const char* named : {"pin_arm_a", "pin_arm_b", "bolt_arm", "not gated", "step "}) {
    EXPECT_NE(gate.basis.find(named), std::string::npos) << named << " in " << gate.basis;
  }
  const std::optional<Scorecard> card = CommittedCard(name);
  ASSERT_TRUE(card.has_value());
  const Gate* committed = TorqueGateOf(*card);
  ASSERT_NE(committed, nullptr) << name << "'s card has no " << kTorqueGateName;
  EXPECT_EQ(committed->figure, gate.figure);
  EXPECT_EQ(committed->basis, gate.basis);
  EXPECT_TRUE(committed->pass);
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
  EXPECT_NEAR(a->ratio, 1.42, 0.01);
  EXPECT_NEAR(m->ratio, 1.29, 0.01);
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
  EXPECT_GT(gate.figure, 1.0);
  EXPECT_NE(gate.basis.find("module_arm_a j"), std::string::npos) << gate.basis;
  EXPECT_LE(ArmOf(*arms, "module_arm")->ratio, 1.0);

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
  // The committed files pass.
  auto [code, out] = Shell(check);
  EXPECT_EQ(code, 0) << out;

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
  std::printf("made to fail (%d moves at scale 1): %s\nbay_types: exit %d: %s\n", raised,
              gate.basis.c_str(), code, out.substr(out.rfind("ValueError")).c_str());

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

}  // namespace
}  // namespace cell::layout
