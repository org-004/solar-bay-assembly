// A take's leg in its pallet's own frame (task 387, layout/layout_line.h,
// PalletLegDirection): the retreat draws the module out of its stack at any
// pallet yaw. A world-frame leg written for yaw 90 does not at yaw 180.

#include <cmath>
#include <numbers>
#include <string>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_line.h"
#include "layout/layout_read.h"

namespace cell::layout {
namespace {

constexpr double kR = 0.70710678118654752;
// Lines L, M and N: out of the stack toward +X and up at 45 degrees, in the
// world, for pallets at yaw 90.
const Vec3 kWorldRetreat{kR, 0.0, kR};
// The same retreat in the pallet's frame: toward the glass (-y) and up.
const Vec3 kPalletRetreat{0.0, -kR, kR};

Layout TwoPallets(double yaw0, double yaw1) {
  Layout l;
  for (const double yaw : {yaw0, yaw1}) {
    Pallet p;
    p.yaw_deg = yaw;
    p.modules = 36;
    p.stands = "on_long_edge";
    p.pitch = 0.03;
    l.pallets.push_back(p);
  }
  return l;
}

// The glass's normal of a module standing on a pallet at `yaw_deg`: the
// pallet's -y in the world (layout/layout_model.cc).
Vec3 Glass(double yaw_deg) {
  const double a = yaw_deg * std::numbers::pi / 180.0;
  return {std::sin(a), -std::cos(a), 0.0};
}

double Dot(const Vec3& a, const Vec3& b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

// The direction the checker walks a take's retreat in (layout_check.cc,
// WalkLeg): a "pallet" leg through PalletLegDirection, a "world" leg as is.
Vec3 Walked(const Layout& l, const std::string& frame, int index, const Vec3& dir) {
  return frame == "pallet" ? PalletLegDirection(l, "module_take", index, dir) : dir;
}

TEST(PalletFrame, RetreatLeavesTheStackAtAnyYaw) {
  for (const double yaw : {0.0, 90.0, 135.0, 180.0, 270.0}) {
    const Layout l = TwoPallets(90.0, yaw);
    for (int i = 36; i < 72; ++i) {  // Pallet 1's points.
      const Vec3 d = Walked(l, "pallet", i, kPalletRetreat);
      EXPECT_NEAR(Dot(d, Glass(yaw)), kR, 1e-9) << "yaw " << yaw << " point " << i;
      EXPECT_NEAR(d[2], kR, 1e-12);
    }
  }
}

TEST(PalletFrame, AtYawNinetyItIsTheLinesWorldLeg) {
  const Layout l = TwoPallets(90.0, 90.0);
  for (const int i : {0, 35, 36, 71}) {
    const Vec3 d = PalletLegDirection(l, "module_take", i, kPalletRetreat);
    for (int k = 0; k < 3; ++k) EXPECT_NEAR(d[k], kWorldRetreat[k], 1e-12);
  }
}

// Task 382's probe: pallet 1 at yaw 180 beyond platform a's -Y end. The old
// world-frame leg moves along the stack (into the next module), not out of it.
TEST(PalletFrame, TheWorldLegDragsThroughTheStackAtYaw180) {
  const Layout l = TwoPallets(90.0, 180.0);
  EXPECT_NEAR(Dot(Walked(l, "world", 36, kWorldRetreat), Glass(180.0)), 0.0, 1e-12);
  EXPECT_NEAR(Dot(Walked(l, "pallet", 36, kPalletRetreat), Glass(180.0)), kR, 1e-9);
}

TEST(PalletFrame, OnlyATakeFromAPalletHasAPalletFrame) {
  const Layout l = TwoPallets(90.0, 180.0);
  const Vec3 zero{0.0, 0.0, 0.0};
  EXPECT_EQ(PalletLegDirection(l, "module_set", 0, kPalletRetreat), zero);
  EXPECT_EQ(PalletLegDirection(l, "module_take", 72, kPalletRetreat), zero);
}

TEST(PalletFrame, TheReaderTakesThePalletFrame) {
  nlohmann::json j = {{"kind", "module_take"},
                      {"approach_frame", "tool"},
                      {"approach_dir", {0, 0, -1}},
                      {"approach_m", 0.15},
                      {"retreat_frame", "pallet"},
                      {"retreat_dir", {0.0, -kR, kR}},
                      {"retreat_m", 0.4},
                      {"note", "test"},
                      {"basis", "ours"}};
  EXPECT_EQ(ReadApproach(j, "approaches[0]").retreat_frame, "pallet");
  j["retreat_frame"] = "stack";
  EXPECT_THROW(ReadApproach(j, "approaches[0]"), LayoutError);
}

}  // namespace
}  // namespace cell::layout
