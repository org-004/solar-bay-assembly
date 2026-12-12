// A module on a part-emptied pallet in physics (task 487, physics/
// pallet_stack.h): 26 of 36 taken in calm air, the front one of the ten left
// tips toward the arm under a 8 m/s gust at 10 m from behind the stack and
// stands under none; leaned back 15 deg on a backstop it stands under the gust.

#include "physics/pallet_stack.h"

#include <numbers>
#include <vector>

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

std::vector<StackTake> Takes(double gust) {
  std::vector<StackTake> t(27);
  for (int i = 0; i < 27; ++i) {
    t[i].module = i;
    t[i].stand_s = 0.2;  // Calm, quick takes down to ten left.
  }
  t[26].gust_10m = gust;
  t[26].azimuth = -std::numbers::pi / 2.0;  // Blowing toward -y: from behind, toward the arm.
  t[26].stand_s = 6.0;
  return t;
}

StackOptions Options() {
  StackOptions o;
  o.work_s = 0.2;
  return o;
}

TEST(PalletStack, TheFrontModuleOfTenTipsUnderAGustAndStandsUnderNone) {
  const StackResult calm = RunPalletStack(Options(), Takes(0.0));
  ASSERT_TRUE(calm.ok) << calm.error;
  EXPECT_TRUE(calm.faults.empty());
  ASSERT_EQ(calm.worst_turn_deg.size(), 27u);
  for (const double turn : calm.worst_turn_deg) EXPECT_LT(turn, 0.1);

  const StackResult windy = RunPalletStack(Options(), Takes(8.0));
  ASSERT_TRUE(windy.ok) << windy.error;
  ASSERT_FALSE(windy.faults.empty());
  const StackFault& f = windy.faults.front();
  EXPECT_EQ(f.take, 26);       // Found before the 27th take,
  EXPECT_EQ(f.slot, 26);       // of the front module,
  EXPECT_EQ(f.left, 10);       // ten on the pallet,
  EXPECT_TRUE(f.fallen);       // fallen toward the arm
  EXPECT_FALSE(f.after_take);  // in the gust's stand.
  EXPECT_GT(f.turn_deg, 30.0);
}

TEST(PalletStack, LeanedBackOnABackstopItStandsUnderTheGust) {
  StackOptions o = Options();
  o.hold.backstop = true;
  o.hold.back_tilt_deg = 15.0;
  const StackResult r = RunPalletStack(o, Takes(8.0));
  ASSERT_TRUE(r.ok) << r.error;
  EXPECT_TRUE(r.faults.empty());
}

}  // namespace
}  // namespace cell::layout
