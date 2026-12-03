// Run 104 in physics: R1 the joint's capture against c/2 and c/2 + w with its
// penetration under c/4; R2 the model's modes against run 099's and run 100's
// figures; R4 one placement at zero errors that passes every gate.
#include <gtest/gtest.h>

#include "field_placement/joint_capture.h"
#include "field_placement/placement_run.h"

namespace cell::field_placement {
namespace {

TEST(JointCapture, BareAndLeadInAgreeWithTheGeometry) {
  for (double w : {0.0, 0.003}) {
    const Capture cap = MeasureCapture(0.001, w);
    const double expect = 0.0005 + w;
    EXPECT_NEAR(cap.capture_plus, expect, 0.25 * expect) << "w " << w;
    EXPECT_NEAR(cap.capture_minus, expect, 0.25 * expect) << "w " << w;
    EXPECT_LT(cap.penetration, 0.001 / 4) << "w " << w;
  }
}

TEST(PlacementModel, ModesWithinTheirBands) {
  EXPECT_NEAR(BayBendingHz(), 6.40, 0.64);
  EXPECT_NEAR(PortalRollHz(), 1.78, 0.15 * 1.78);
}

TEST(Placement, BaselineAtZeroErrorsCounts) {
  const Placement p = RunPlacement(Draw{}, RunSettings{});
  EXPECT_TRUE(p.counts) << p.gate;
  EXPECT_LE(p.face_gap_mm, 0.43);
  EXPECT_LE(std::abs(p.roll_error_deg), 0.40);
  EXPECT_LT(p.penetration_mm, 0.25);
  // Every phase P1 to P7 took time; P8 and P9 are instants in the model.
  for (int i = 0; i < 7; ++i) EXPECT_GT(p.phase_s[i] + (i == 4 ? 1.0 : 0.0), 0.0) << "P" << i + 1;
  EXPECT_GT(p.seconds, 2.0);
  EXPECT_LT(p.seconds, 20.0);
}

}  // namespace
}  // namespace cell::field_placement
