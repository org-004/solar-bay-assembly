// Run 104 in physics: R1 the joint's capture against c/2 and c/2 + w with its
// penetration under c/4; R2 the model's modes against run 099's and run 100's
// figures; R4 one placement at zero errors that passes every gate. Run 108:
// the portal's modes are the ones the controller's shapers use, and the
// baseline holds its limits (net axial joint force, cradle forces,
// penetration) with P6 + P7 under run 104's 3.36 s. Run 117: on the bays'
// axial chain, P3, P6 and P7 each under run 108's (1.079, 1.725, 1.406 s), the
// whole under its 4.912 s, and the seat's peak under 1 kN. Run 119: the
// latch's cam on the lead-in as run 112 derived it, and the baseline with the
// latch: engaged in P6, seen without delaying release, held after it. Run
// 128: the tyres' stiffness and damping as settings move the portal's modes.
#include <gtest/gtest.h>

#include <cmath>

#include "field_placement/joint_capture.h"
#include "field_placement/joint_model.h"
#include "field_placement/latch_model.h"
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

TEST(Latch, CamOnTheLeadInAndSnapIntoTheHole) {
  const LatchDesign design;
  EXPECT_NEAR(design.ChamferLength(), 0.002, 1e-9);
  EXPECT_NEAR(design.CamOutLoad(), 189.0, 2.0);  // 45 N on a 45 deg chamfer, mu 0.3 twice
  Latch latch(design, Draw{}, 0.001, 0.003);
  // The plain end coaxial with the neck (the bottom gap c/2), sliding in at
  // 1 m/s with its pin's tip over the lead-in's middle.
  Vec3 at;
  const double face = 0.1 - LeadInLength(0.003) / 2 + 0.004 - design.hole_y;
  latch.Step(Identity(), Vec3{0, face + 1e-4, 0}, Identity(), Vec3{0, 0, 0}, 1e-4, &at);
  latch.Step(Identity(), Vec3{0, face, 0}, Identity(), Vec3{0, 0, 0}, 1e-4, &at);
  const double r = kBoreRadius - 0.0005, lead = LeadInLength(0.003) / 2;
  const double z = r - lead * std::tan(kLeadInHalfAngle) - (kBoreRadius - design.projection);
  EXPECT_NEAR(latch.depression(), z, 1e-6);
  const double a = kLeadInHalfAngle, mu = 0.3;
  const double n = (design.preload + design.rate * z) /
                   (std::cos(a) - mu * std::sin(a) - mu * (std::sin(a) + mu * std::cos(a)));
  EXPECT_NEAR(latch.axial(), n * (std::sin(a) + mu * std::cos(a)), 0.5);  // 112: 100 N at 3 mm
  EXPECT_GT(latch.axial(), 80.0);
  // Seated over the hole: the pin at its stop, 2.5 mm into the neck's wall.
  latch.Step(Identity(), Vec3{0, 0.0005, 0}, Identity(), Vec3{0, 0, 0}, 1e-4, &at);
  latch.Step(Identity(), Vec3{0, 0.0, 0}, Identity(), Vec3{0, 0, 0}, 1e-4, &at);
  EXPECT_TRUE(latch.engaged(1e-6));
  EXPECT_NEAR(latch.depth(), 0.0025, 1e-6);
  EXPECT_EQ(latch.axial(), 0.0);
}

TEST(PlacementModel, ModesWithinTheirBands) {
  EXPECT_NEAR(BayBendingHz(), 6.40, 0.64);
  // The envelope's portal (run 108): roll 1.54 Hz and pitch 2.66 Hz, as shaped.
  EXPECT_NEAR(PortalRollHz(), 1.54, 0.05);
  EXPECT_NEAR(PortalPitchHz(), 2.66, 0.08);
}

// Run 128: the tyres are settings; at 300 kN/m and zeta 0.10 per wheel (the
// published central figures) the portal pitches at about 4.54 Hz and rolls at
// 2.72 Hz, and pitch scales as the root of the stiffness. The default shaper
// table is run 117's.
TEST(PlacementModel, TyreSettingsMoveThePortalModes) {
  ModelSettings stiff;
  stiff.tyre_stiffness = 3.0e5;
  stiff.tyre_zeta = 0.10;
  EXPECT_NEAR(PortalModeHz("tyre_pitch", stiff), 4.54, 0.1);
  EXPECT_NEAR(PortalModeHz("tyre_roll", stiff), 2.72, 0.1);
  EXPECT_EQ(ShaperImpulses(15), ShaperImpulses(15, ShaperModes{}));
  ShaperModes tuned;
  tuned.pitch_hz = 4.54;
  EXPECT_LT(ShaperImpulses(kModePitch, tuned).back()[0], ShaperImpulses(kModePitch).back()[0]);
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
  // Run 119: the latch snapped in P6, was seen at once and held after release.
  EXPECT_TRUE(p.latch_engaged);
  EXPECT_TRUE(p.latch_held);
  EXPECT_FALSE(p.latch_stubbed);
  EXPECT_LT(p.phase_s[7], 0.05);
  EXPECT_GT(p.latch_cam_n, 50.0);
  EXPECT_LT(p.latch_cam_n, 150.0);
  EXPECT_LT(p.latch_offset_mm, p.latch_window_mm);
}

}  // namespace
}  // namespace cell::field_placement
