// The set-down along the tube as planned (task 438): on the chosen version, a
// module run in physics with every part where the plan has it ends on its
// rails within kSetDownAlongBoundMm of its designed place along the tube.
//
// Before task 438 it ended 0.56-0.75 mm off (line P), every module of both
// bay types, the sign following the arm. The arm was not the cause: its tool
// reached the plan's take point within 0.07 mm. The module had sunk on its
// pallet before the grip, held by a weld anchored at the world's origin
// (MuJoCo's default anchor) metres away, and the grip took it as it lay.
// PhysicsRun now anchors the pallet's hold at the module's own origin.
//
// Two takes run here, one of each module arm, the first of each in bay 0;
// rover_cell/physics_check/chosen_physics_test.py holds every module of the
// committed records of both types to the same bound.

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <set>
#include <sstream>
#include <string>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_sha256.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace {

// The bound, in mm; chosen_physics_test.py's SET_DOWN_ALONG_BOUND_MM is the same.
constexpr double kSetDownAlongBoundMm = 0.15;

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  return text.str();
}

TEST(SetDown, TheChosenVersionSetsEachArmsModuleWithinTheBoundAlongTheTube) {
  std::string error;
  const std::optional<std::string> name = ChosenLayout(VersionsPath(), &error);
  ASSERT_TRUE(name.has_value()) << error;
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + *name + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + *name + ".json";
  const std::optional<Layout> layout = LoadLayout(layout_path, &error);
  ASSERT_TRUE(layout.has_value()) << error;
  const std::optional<Plan> plan = PlanFromJson(ReadText(plan_path), &error);
  ASSERT_TRUE(plan.has_value()) << error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::unique_ptr<PhysicsWorld> world = LoadPhysicsWorld(*layout, paths, &error);
  ASSERT_TRUE(world != nullptr) << error;

  // The first take of each arm in bay 0 (the report's steps are bay 0's).
  std::set<std::string> arms;
  int runs = 0;
  for (const BayStep& s : world->report.steps) {
    if (s.kind != "module_take" || !arms.insert(s.arm).second) continue;
    PhysicsOptions options;
    options.take = s.index;
    const PhysicsResult r = RunPhysics(*layout, *plan, *world, paths, options,
                                       Sha256OfFile(layout_path), Sha256OfFile(plan_path));
    ASSERT_TRUE(r.ok) << s.arm << " take " << s.index << ": " << r.error;
    ASSERT_EQ(r.record.takes.size(), 1u);
    const SetDown& d = r.record.takes.front().set_down;
    std::printf("%s: %s take %d, module %d: set-down along %+.4f mm, across %+.4f mm\n",
                name->c_str(), s.arm.c_str(), s.index, r.module, d.along_mm, d.across_mm);
    EXPECT_LE(std::abs(d.along_mm), kSetDownAlongBoundMm)
        << s.arm << " take " << s.index << ", module " << r.module;
    ++runs;
  }
  EXPECT_GE(runs, 2) << "the chosen version has one module arm";
}

}  // namespace
}  // namespace cell::layout
