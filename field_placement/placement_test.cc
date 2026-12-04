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
// 127: P2 ends at the neck's tip and the lead-in is crossed at entry speed: no
// contact along the axis away from the seat (the lead-in's ridge), the rim
// short of the tip until P6, P6 under 1.2 s and the whole under 4.0 s.
// Task 146: the scene and controller rebuilt on the rover beneath the
// modules; the portal's modes and its time bounds (runs 108-127) went with
// the portal, and the baseline's limits are the rover's.
#include <gtest/gtest.h>

#include <algorithm>
#include <cmath>

#include "field_placement/joint_capture.h"
#include "field_placement/joint_model.h"
#include "field_placement/latch_model.h"
#include "field_placement/placement_run.h"
#include "field_placement/rover_machine.h"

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
  // Task 146: the rover's roll across and its surge along on 300 kN/m tyres
  // against run 160's 12-DOF model (1.27 and 3.05 Hz), and the shapers'
  // table against the model's own ring-downs.
  ModelSettings ms;
  const ShaperModes shapers = ShaperModesFor(ms.tyre_stiffness);
  const double across = RoverModeHz("tyre_roll", ms), along = RoverModeHz("tyre_y", ms);
  EXPECT_NEAR(across, 1.27, 0.10);
  EXPECT_NEAR(along, 3.05, 0.25);
  EXPECT_NEAR(shapers.across_hz, across, 0.02);
  EXPECT_NEAR(shapers.along_hz, along, 0.02);
}

// Task 146: one placement at zero errors on the rover beneath the modules
// counts, within every force limit of run 127's model and every stroke of the
// envelope's rover (interfaces/rover_envelope.json).
TEST(Placement, BaselineAtZeroErrorsCounts) {
  const Placement p = RunPlacement(Draw{}, RunSettings{});
  EXPECT_TRUE(p.counts) << p.gate;
  EXPECT_LE(p.face_gap_mm, 0.43);
  EXPECT_LE(std::abs(p.roll_error_deg), 0.40);
  EXPECT_LT(p.penetration_mm, 0.25);
  // Every phase P1 to P7 and P9 took time; P5 is a check at zero errors and
  // P8 the latch's, both instants here.
  for (int i : {0, 1, 2, 3, 5, 6, 8}) EXPECT_GT(p.phase_s[i], 0.0) << "P" << i + 1;
  EXPECT_NEAR(p.phase_s[8], PlacementController::ReleaseSeconds(), 1e-9);
  EXPECT_GT(p.seconds, 2.0);
  EXPECT_LT(p.seconds, 9.0);  // task 146: 7.29 s
  // Forces: the joint's axial limit, each cradle's 3 kN, the drive's 2.5 kN.
  EXPECT_LE(p.peak_axial_n, kInsertForce);
  for (int k = 0; k < 4; ++k) EXPECT_LE(p.peak_force[k], 3000.0) << "cradle axis " << k;
  EXPECT_LE(p.peak_force[4], kDriveForce);
  // Strokes: the side-shifts, the masts' range, the drive's travel, the roll
  // and the swivel.
  const RoverMachine& r = Rover();
  EXPECT_LE(p.stroke[0], r.side_shift);
  EXPECT_LE(p.stroke[1], r.side_shift);
  EXPECT_LE(p.stroke[2], r.axis_max - kTubeRadius);
  EXPECT_LE(p.stroke[3], r.axis_max - kTubeRadius);
  EXPECT_GE(std::min(p.cradle_low[0], p.cradle_low[1]), r.axis_min - kTubeRadius);
  EXPECT_LE(std::abs(p.stroke[4]), r.axial_travel);
  EXPECT_LE(p.stroke[5], r.roll_max);
  EXPECT_LE(p.swivel, kSwivelMax);
  // Run 119: the latch snapped in P6, was seen at once and held after release.
  EXPECT_TRUE(p.latch_engaged);
  EXPECT_TRUE(p.latch_held);
  EXPECT_FALSE(p.latch_stubbed);
  EXPECT_LT(p.phase_s[7], 0.05);
  EXPECT_GT(p.latch_cam_n, 50.0);
  EXPECT_LT(p.latch_cam_n, 150.0);
  EXPECT_LT(p.latch_offset_mm, p.latch_window_mm);
  // Run 127: no contact along the axis away from the seat, the rim short of
  // the tip until P6.
  EXPECT_EQ(p.peak_catch_n, 0.0);
  EXPECT_GT(p.tip_clear_mm, 0.0);
}

}  // namespace
}  // namespace cell::field_placement
