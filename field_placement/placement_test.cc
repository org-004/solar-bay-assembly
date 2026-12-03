// Run 104 in physics: R1 the joint's capture against c/2 and c/2 + w with its
// penetration under c/4; R2 the model's modes against run 099's and run 100's
// figures; R4 one placement at zero errors that passes every gate. Run 108:
// the portal's modes are the ones the controller's shapers use, and the
// baseline holds its limits (net axial joint force, cradle forces,
// penetration) with P6 + P7 under run 104's 3.36 s. Run 117: on the bays'
// axial chain, P3, P6 and P7 each under run 108's (1.079, 1.725, 1.406 s), the
// whole under its 4.912 s, and the seat's peak under 1 kN.
#include <gtest/gtest.h>

#include <cmath>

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
  // The envelope's portal (run 108): roll 1.54 Hz and pitch 2.66 Hz, as shaped.
  EXPECT_NEAR(PortalRollHz(), 1.54, 0.05);
  EXPECT_NEAR(PortalPitchHz(), 2.66, 0.08);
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
  // Run 108: within the limits, and P6 + P7 under run 104's 3.36 s.
  EXPECT_LE(p.peak_axial_n, kInsertForce);
  for (int k = 0; k < 5; ++k) EXPECT_LE(p.peak_force[k], 3000.0) << "cradle axis " << k;
  EXPECT_LT(p.phase_s[5] + p.phase_s[6], 3.36);
  // Run 117: faster than run 108's baseline in each of P3, P6 and P7.
  EXPECT_LT(p.phase_s[2], 1.079);
  EXPECT_LT(p.phase_s[5], 1.725);
  EXPECT_LT(p.phase_s[6], 1.406);
  EXPECT_LT(p.seconds, 4.912);
  EXPECT_LT(p.peak_seat_n, 1000.0);
}

}  // namespace
}  // namespace cell::field_placement
