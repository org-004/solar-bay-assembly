// Two pin arms swage one module ("swage_after_pins", layout/layout.h, run 070).
// Without the field each hole step of a module waits for the module's hole
// step before it in the step list, whichever arm does it, so a swage by one
// arm waits for the other arm's swage before it. With it a swage waits only
// for the module's set and its last pin. The flat-rack layout these tests
// planned parts of is retired (run 154); they now read the committed plan
// of rover_cell_v3 (v28), which has the field and borrowed_last: pin arm B
// swages modules 1 and 4's holes 3 and 2, which pin arm A locates and pins,
// and its first of them comes after A's last swage of the module in the
// step list, so under the old rule it would wait for that swage.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_plan.h"

namespace cell::layout {
namespace {

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr ? dir : fallback;
}

std::string LayoutFile(const std::string& name) {
  return Dir("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}

TEST(SwageAfterPins, TheFieldIsReadAndOptional) {
  std::string error;
  std::optional<Layout> l = LoadLayout(LayoutFile("rover_cell_v2"), &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_FALSE(l->swage_after_pins);
  l = LoadLayout(LayoutFile("rover_cell_v3"), &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_TRUE(l->swage_after_pins);
}

// Bay 0's step `what` of the committed plan.
const StepTime* Step(const Plan& p, const std::string& what) {
  for (const StepTime& s : p.steps) {
    if (s.what == what && s.bay == 0) return &s;
  }
  ADD_FAILURE() << "no step " << what;
  return nullptr;
}

// B's swage 3 of module 1 and of module 4 starts when A's last pin of the
// module (pin m/1) ends, while A still swages the module, although it
// comes after A's last swage of the module (m/0) in the step list.
TEST(SwageAfterPins, ASecondArmsSwageWaitsOnlyForTheLastPin) {
  std::ifstream in(Dir("PLAN_DIR", "rover_cell/plans") + "/rover_cell_v3.json", std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  std::string error;
  const std::optional<Plan> p = PlanFromJson(text.str(), &error);
  ASSERT_TRUE(p.has_value()) << error;
  for (int m : {1, 4}) {
    const std::string k = std::to_string(m);
    const StepTime* pin = Step(*p, "pin " + k + "/1");
    const StepTime* a_last = Step(*p, "swage " + k + "/0");
    const StepTime* b_first = Step(*p, "swage " + k + "/3");
    ASSERT_TRUE(pin != nullptr && a_last != nullptr && b_first != nullptr);
    EXPECT_EQ(pin->arm, "pin_arm_a");
    EXPECT_EQ(a_last->arm, "pin_arm_a");
    EXPECT_EQ(b_first->arm, "pin_arm_b");
    std::printf("module %d: A's pin %s/1 ends %.2f s, A's swage %s/0 ends %.2f s, B's swage "
                "%s/3 (step %d) starts %.2f s\n",
                m, k.c_str(), pin->end, k.c_str(), a_last->end, k.c_str(), b_first->number,
                b_first->start);
    EXPECT_GT(b_first->number, a_last->number);    // The old rule's need.
    EXPECT_NEAR(b_first->start, pin->end, 1e-6);   // The new rule's.
    EXPECT_LT(b_first->start, a_last->end);
  }
}

}  // namespace
}  // namespace cell::layout
