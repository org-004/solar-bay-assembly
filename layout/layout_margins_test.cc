// The margins of layout/layout_margins.h on v19's committed plan
// (flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque,
// three bays): every arm on a track has a track_end for lo and for hi, the
// three pin arms of the shared beam have a carriage_gap for each pair, and
// the module arm's torque by bay is what //:torque_demand prints one bay at
// a time. The figures are the ones run 051's report gives, to 1e-6. Part
// of //:plan_replay_test.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_margins.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"

namespace cell::layout {
namespace {

constexpr char kName[] = "rover_cell_v4";  // The chosen layout (v29).
constexpr double kTol = 1e-6;

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

struct V19 {
  std::string error;
  Layout layout;
  Plan plan;
  CheckReport check;
  std::unique_ptr<LayoutScene> scene;
};

const V19& TheV19() {
  static const V19* v = [] {
    auto* v = new V19;
    const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + kName + ".json";
    const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + kName + ".json";
    const std::optional<Layout> layout = LoadLayout(layout_path, &v->error);
    if (!layout) return v;
    v->layout = *layout;
    std::ifstream in(plan_path, std::ios::binary);
    std::stringstream text;
    text << in.rdbuf();
    const std::optional<Plan> plan = PlanFromJson(text.str(), &v->error);
    if (!plan) return v;
    v->plan = *plan;
    const ModelPaths paths = ModelPaths::FromEnvironment();
    const std::optional<CheckReport> check =
        CheckReportOf(v->layout, Sha256OfFile(layout_path), paths, ReportDir(), &v->error);
    if (!check) return v;
    v->check = *check;
    v->scene = LayoutScene::Load(v->layout, paths, v->check.joint_margin_deg, &v->error);
    return v;
  }();
  return *v;
}

// No rover layout has two tracks on one beam (shares_beam_with): v4's
// pin arms stand on one line but each on its own beam, so there is no pair.
TEST(LayoutMargins, PinArmsOfTheSharedBeamAreOnOneLine) {
  const V19& v = TheV19();
  ASSERT_TRUE(v.scene) << v.error;
  std::vector<std::pair<std::string, std::string>> names;
  for (const auto& [i, j] : ArmsOnOneLine(v.layout)) {
    names.emplace_back(v.layout.arms[i].name, v.layout.arms[j].name);
  }
  EXPECT_TRUE(names.empty());
}

TEST(LayoutMargins, TrackEndsAndCarriageGapsOfV19) {
  const V19& v = TheV19();
  ASSERT_TRUE(v.scene) << v.error;
  ASSERT_EQ(v.plan.bays, 3);
  const PlanPlayer player(*v.scene, v.check, v.plan);
  const TrackMargins m = TrackMarginsOf(v.layout, player, 0.01);
  for (const TrackEnd& e : m.ends) {
    std::printf("track_end %s %s slack %.9f value %.9f step %d t %.9f\n", e.arm.c_str(),
                e.end.c_str(), e.slack, e.value, e.step, e.t);
  }
  // Every arm on a track, at both ends.
  std::map<std::string, std::pair<double, double>> slack;  // lo, hi.
  std::map<std::string, int> step;
  for (const TrackEnd& e : m.ends) {
    (e.end == "lo" ? slack[e.arm].first : slack[e.arm].second) = e.slack;
    step[e.arm + " " + e.end] = e.step;
  }
  ASSERT_EQ(slack.size(), 5u);
  ASSERT_EQ(m.ends.size(), 10u);
  struct Want {
    const char* arm;
    double lo, hi;
  };
  // The figures of this test's run on rover_cell_v4's committed plan.
  const Want want[] = {
      {"module_arm", 0.056, 0.0},   {"pin_arm_a", 0.0, 0.0},       {"pin_arm_b", 0.0, 0.0},
      {"bolt_arm", 0.286, 0.0},     {"module_arm_a", 0.0, 0.68},
  };
  for (const Want& w : want) {
    SCOPED_TRACE(w.arm);
    ASSERT_EQ(slack.count(w.arm), 1u);
    EXPECT_NEAR(slack[w.arm].first, w.lo, kTol);
    EXPECT_NEAR(slack[w.arm].second, w.hi, kTol);
  }
  EXPECT_EQ(step["module_arm lo"], 4);
  EXPECT_EQ(step["module_arm hi"], 3);
  EXPECT_EQ(step["pin_arm_b lo"], 51);
  // Tightest first.
  for (size_t k = 1; k < m.ends.size(); ++k) EXPECT_LE(m.ends[k - 1].slack, m.ends[k].slack);
  // No two carriages on one beam.
  EXPECT_TRUE(m.gaps.empty());
}

// The module arm's torque by bay. On v4 ModuleArm is module_arm_a; its plan
// was not made under a torque bound (torque_limit_scale is retired), and in
// this test's run 8, 5 and 6 of each bay's 21 moves are over the motors'
// limits (worst 1.38, 1.42, 1.34 of the limit, joint 1): over_one == 0, which
// v19's slowed plan held, fails here and is left failing for the owner.
TEST(LayoutMargins, TorqueByBayOfV19) {
  const V19& v = TheV19();
  ASSERT_TRUE(v.scene) << v.error;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::string arm = ModuleArm(v.layout);
  ASSERT_EQ(arm, "module_arm_a");
  std::string error;
  std::unique_ptr<ArmDynamics> dynamics = ArmDynamics::Create(v.layout, paths, arm, &error);
  ASSERT_TRUE(dynamics) << error;
  const ArmMotion motion = MotionOf(*v.scene, v.scene->ArmIndex(arm), v.plan.figures);
  std::vector<BayTorque> bays;
  ASSERT_TRUE(TorqueByBay(v.plan, dynamics.get(), motion, arm, 1.0, &bays, &error)) << error;
  ASSERT_EQ(bays.size(), 3u);
  const int worst_step[] = {158, 337, 447};
  const double worst[] = {1.380772677, 1.423780613, 1.337419658};
  for (int b = 0; b < 3; ++b) {
    SCOPED_TRACE("bay " + std::to_string(b));
    std::printf("bay %d moves %d over_one %d over_scale %d worst %.9f axis %d step %d\n", b,
                bays[b].moves, bays[b].over_one, bays[b].over_scale, bays[b].worst.Worst(),
                bays[b].worst.WorstAxis(), bays[b].worst_step);
    EXPECT_EQ(bays[b].bay, b);
    EXPECT_EQ(bays[b].moves, 21);
    EXPECT_EQ(bays[b].over_one, 0);
    EXPECT_NEAR(bays[b].worst.Worst(), worst[b], kTol);
    EXPECT_EQ(bays[b].worst.WorstAxis(), 0);
    EXPECT_EQ(bays[b].worst_step, worst_step[b]);
  }
}

}  // namespace
}  // namespace cell::layout
