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
// the portal, and the baseline's limits are the rover's. Task 178: the
// baseline on 150, 300 and 500 kN/m tyres and three draws on 300, each within
// every limit, and their times bounded to what task 178 reached.
// Task 181: the 8-module bay at hold_2/hold_6, its figures against run 176's
// and its baseline on 150, 300 and 500 kN/m within every limit.
// Task 184: run 179's faster masts (0.40 m/s, 2 m/s^2); task 217 makes them
// the default, and run 158's masts (--slow-masts): both bays' baselines and
// draws 0 to 2 of the 9-module bay on 300 kN/m within every limit, slower.
// Task 185: the controller is not told the tyres (its settings are the same
// on every tyre); each tyre's site first places a bay on the robust table,
// whose release tells the rover its modes (within 2 % of the model's), and
// the baselines and draws are shaped for what it sensed.
// Task 224: on a sensed site, a table only at its own tyre; between two,
// both robustly; a failed fit, the design table (SensedChoiceBetweenTables).
// Task 215: the entry is driven in the scene: its plan is 162's (path,
// times, lowering), and both bays' baselines at 300 kN/m drive it within
// every limit, settle to 1 mm and keep C16's 50 mm; the other placements
// (other tyres, draws, first bays, fast masts) start at the hand-over pose,
// the entry replayed, from which they test the controller (the test's time).
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#include <gtest/gtest.h>

#include "field_placement/bay_figures.h"
#include "field_placement/engage_offset.h"
#include "field_placement/entry_path.h"
#include "field_placement/joint_capture.h"
#include "field_placement/joint_model.h"
#include "field_placement/latch_model.h"
#include "field_placement/placement_run.h"
#include "field_placement/rover_machine.h"
#include "field_placement/shrouds.h"
#include "field_placement/site_shapers.h"
#include "interfaces/rover_envelope.h"

namespace cell::field_placement {
namespace {

// Task 178: the baseline's bounds at 150, 300 and 500 kN/m (s; this run:
// 7.358, 6.967 and 6.831 s; task 146: 8.057, 7.457, 7.225), and the median of
// draws 0 to 2 (seed 1) on 300 kN/m (this run: 7.953 s; task 146's 200-draw
// median 7.565 s). Task 185: the same on the modes the rover sensed.
constexpr double kBaselineBound[3] = {7.45, 7.05, 6.95};
constexpr int kTestDraws = 3;
// Task 486: the tests of the controller's tables (ShaperModesFor, the
// sensed site's model) run on the rover those tables were made for: the
// shrouds off the carriage and the Zivid's 0.30 s snapshot (the tables are
// not this task's; ShroudsShiftTheModes shows how far the shrouds move them).
struct ShroudsOff {
  ShroudsOff() { SetShroudsOnCarriage(false); }
  ~ShroudsOff() { SetShroudsOnCarriage(true); }
  ShroudsOff(const ShroudsOff&) = delete;
  ShroudsOff& operator=(const ShroudsOff&) = delete;
};
constexpr double kZividCapture = 0.30;
constexpr double kDrawsMedianBound = 8.05;
// Task 181: the 8-module bay's baseline at 150, 300 and 500 kN/m (s; this
// run: 6.603, 6.146, 6.108).
constexpr double kBaselineBound8[3] = {6.70, 6.25, 6.20};
// Task 217: the fast masts (0.40 m/s, 2 m/s^2, P7 braking 1.0 m/s^2 with
// the overshoot) are the default; run 158's masts on 300 kN/m are slower
// than the default's baselines (s; the 9- and 8-module bays at run 158's
// masts: 6.967 and 6.146; task 305, the placed bay on the row's support:
// the 9's 6.565 against the default's 6.343).
constexpr double kSlowBaselineAbove[2] = {6.50, 6.10};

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
  // table against the model's own ring-downs. Task 486: at 300 kN/m (the
  // scene's default is the envelope's 215 since), the shrouds off.
  const ShroudsOff off;
  ModelSettings ms;
  ms.tyre_stiffness = 300e3;
  ms.tyre_zeta = TyreZetaFor(300e3);
  const ShaperModes shapers = ShaperModesFor(ms.tyre_stiffness);
  const double across = RoverModeHz("tyre_roll", ms), along = RoverModeHz("tyre_y", ms);
  EXPECT_NEAR(across, 1.52, 0.10);  // task 236: 235's masts (640 kN/m); run 160's 1.27 at 52 kN/m
  EXPECT_NEAR(along, 3.05, 0.25);
  EXPECT_NEAR(shapers.across_hz, across, 0.02);
  EXPECT_NEAR(shapers.along_hz, along, 0.02);
}

// Task 185 (R1): the controller is not told the tyres' stiffness. Its
// settings for a run on 150, 200, 400 or 500 kN/m tyres (each with run
// 128's zeta) are those on 300 kN/m, for either bay, at a draw's errors, on
// a site it has not sensed (the robust table over the model's 150-500 kN/m)
// and on one it has (what it sensed at a release there).
TEST(Placement, ControllerNotToldTheStiffness) {
  SiteSense sensed;
  sensed.known = true;
  sensed.roll.hz = 1.8;
  sensed.pitch.hz = 3.0;
  for (const BayFigures& bay : {NineModuleBay(), EightModuleBay()}) {
    const ShaperModes design = DesignShaperModes(bay);
    EXPECT_EQ(design.across_lo_hz, ShaperModesFor(150e3, bay).across_hz);
    EXPECT_EQ(design.across_hz, ShaperModesFor(500e3, bay).across_hz);
    for (const SiteSense& site : {SiteSense{}, sensed}) {
      for (const Draw& draw : {Draw{}, SampleDraw(1, 2)}) {
        RunSettings told;
        told.model.bay = bay;
        told.site = site;
        const ControlSettings want = ControllerSettings(draw, told);
        for (double k : {150e3, 200e3, 400e3, 500e3}) {
          RunSettings rs = told;
          rs.model.tyre_stiffness = k;
          rs.model.tyre_zeta = TyreZetaFor(k);
          const ControlSettings got = ControllerSettings(draw, rs);
          const std::string what = std::to_string(bay.modules) + "-module bay at " +
                                   std::to_string(k / 1e3) + " kN/m, site " +
                                   (site.known ? "sensed" : "unknown");
          const ShaperModes &a = got.shaper_modes, &b = want.shaper_modes;
          for (auto f :
               {&ShaperModes::across_hz, &ShaperModes::along_hz, &ShaperModes::bounce_hz,
                &ShaperModes::yaw_hz, &ShaperModes::overhang_hz, &ShaperModes::bay_hz,
                &ShaperModes::tyre_zeta, &ShaperModes::across_lo_hz, &ShaperModes::along_lo_hz,
                &ShaperModes::yaw_lo_hz, &ShaperModes::overhang_lo_hz, &ShaperModes::lo_zeta,
                &ShaperModes::slide_hz, &ShaperModes::slide_lo_hz})
            EXPECT_EQ(a.*f, b.*f) << what;
          EXPECT_EQ(got.settle_window, want.settle_window) << what;
          EXPECT_EQ(got.settle_window_z, want.settle_window_z) << what;
          EXPECT_EQ(got.slide_period, want.slide_period) << what;
          EXPECT_EQ(got.carriage_height, want.carriage_height) << what;
          EXPECT_EQ(got.fit_window, want.fit_window) << what;
        }
      }
    }
  }
}

// Task 224 (R4): the controller's choice on a sensed site between the
// model's tables. 185 interpolated the tables at the sensed index, and at
// 400 kN/m (index 1.548) its shapers left the across mode ringing (draw 18:
// 5,679 N in P6.1). 224: a place within kOnTable of 0, 1 or 2 gets that
// table; one between got both tables of its bracket, robustly; a fit outside
// the band (SiteTrusted) gets the first bay's design table. Task 396: one
// between the tables gets the model's modes at the sensed place and the
// sensed roll's zeta (site_shapers.h), one ZV a mode; one trusted but past
// the tables (below 0, above 2) keeps the bracket's robust pair.
SiteSense SensedAt(double pitch_hz) {
  SiteSense s;
  s.known = s.roll.found = s.pitch.found = true;
  s.roll.hz = 2.0;
  s.pitch.hz = pitch_hz;
  return s;
}
SiteSense SensedPlace(double place) {
  const double* f = kUnladenPitchHz;
  return SensedAt(place <= 1 ? f[0] + place * (f[1] - f[0]) : f[1] + (place - 1) * (f[2] - f[1]));
}

TEST(Placement, SensedChoiceBetweenTables) {
  for (const BayFigures& bay : {NineModuleBay(), EightModuleBay()}) {
    const ShaperModes soft = RobustShaperModes(150e3, 300e3, bay),
                      stiff = RobustShaperModes(300e3, 500e3, bay);
    // The bracket's robust table spans both its tables' modes and zetas.
    EXPECT_EQ(stiff.across_lo_hz, ShaperModesFor(300e3, bay).across_hz);
    EXPECT_EQ(stiff.across_hz, ShaperModesFor(500e3, bay).across_hz);
    EXPECT_EQ(stiff.lo_zeta, TyreZetaFor(300e3));
    EXPECT_EQ(stiff.tyre_zeta, TyreZetaFor(500e3));
    EXPECT_EQ(soft.across_lo_hz, ShaperModesFor(150e3, bay).across_hz);
    EXPECT_EQ(soft.lo_zeta, TyreZetaFor(150e3));
    struct Case {
      SiteSense site;
      ShaperModes want;
      const char* what;
    };
    const Case cases[] = {
        {SensedPlace(0.0), ShaperModesFor(150e3, bay), "on the 150 table"},
        {SensedPlace(-0.006), ShaperModesFor(150e3, bay), "150 kN/m's sensed place"},
        {SensedPlace(1.0), ShaperModesFor(300e3, bay), "on the 300 table"},
        {SensedPlace(1.04), ShaperModesFor(300e3, bay), "within kOnTable of 300"},
        {SensedPlace(1.973), ShaperModesFor(500e3, bay), "500 kN/m's sensed place (8-module)"},
        {SensedPlace(2.0), ShaperModesFor(500e3, bay), "on the 500 table"},
        {SensedPlace(0.06), SensedShaperModes(SensedPlace(0.06), bay), "just off the 150 table"},
        {SensedPlace(0.382), SensedShaperModes(SensedPlace(0.382), bay), "200 kN/m's sensed place"},
        {SensedPlace(0.451), SensedShaperModes(SensedPlace(0.451), bay), "215 kN/m's sensed place"},
        {SensedPlace(0.94), SensedShaperModes(SensedPlace(0.94), bay), "just below the 300 table"},
        {SensedPlace(1.06), SensedShaperModes(SensedPlace(1.06), bay), "just above the 300 table"},
        {SensedPlace(1.548), SensedShaperModes(SensedPlace(1.548), bay),
         "400 kN/m's sensed place (185's draw 18)"},
        {SensedPlace(1.94), SensedShaperModes(SensedPlace(1.94), bay), "just below the 500 table"},
        {SensedPlace(-0.1), soft, "trusted, softer than 150"},
        {SensedPlace(2.1), stiff, "trusted, stiffer than 500"},
        {SensedAt(1.505), DesignShaperModes(bay), "185's failed fit at 200 kN/m (place -1.12)"},
        {SensedAt(2.04), DesignShaperModes(bay), "185's outlier at 150 kN/m (place -0.50)"},
        {SensedAt(6.0), DesignShaperModes(bay), "a fit at the band's top"},
        {SensedPlace(2.3), DesignShaperModes(bay), "past the band above 500"},
        {SiteSense{}, DesignShaperModes(bay), "not sensed"},
    };
    for (const Case& c : cases) {
      const std::string what = std::to_string(bay.modules) + "-module bay, " + c.what;
      RunSettings rs;
      rs.model.bay = bay;
      rs.site = c.site;
      const ControlSettings got = ControllerSettings(SampleDraw(1, 18), rs);
      const ShaperModes& a = got.shaper_modes;
      for (auto f : {&ShaperModes::across_hz, &ShaperModes::along_hz, &ShaperModes::bounce_hz,
                     &ShaperModes::yaw_hz, &ShaperModes::overhang_hz, &ShaperModes::bay_hz,
                     &ShaperModes::tyre_zeta, &ShaperModes::across_lo_hz, &ShaperModes::along_lo_hz,
                     &ShaperModes::bounce_lo_hz, &ShaperModes::yaw_lo_hz,
                     &ShaperModes::overhang_lo_hz, &ShaperModes::lo_zeta})
        EXPECT_EQ(a.*f, c.want.*f) << what;
      EXPECT_EQ(got.settle_window, 0.5 / c.want.SlowestAcross()) << what;
    }
  }
}

// Task 396: the sensed site's model (site_shapers.h). At the tables' sensed
// pitch it is the table; between, one ZV a mode, its modes between the
// bracket's tables' and rising with the sensed pitch; its zeta the sensed
// roll's, mapped to 128's.
TEST(Placement, SensedShapersFollowTheSite) {
  for (int i = 0; i < 3; ++i)
    EXPECT_DOUBLE_EQ(SensedTyreK(SensedAt(kUnladenPitchHz[i])), kTableTyres[i]);
  EXPECT_DOUBLE_EQ(SensedTyreK(SensedAt(1.0)), 150e3);
  EXPECT_DOUBLE_EQ(SensedTyreK(SensedAt(5.0)), 500e3);
  SiteSense z;
  for (double sensed : {0.05, 0.105, 0.15}) {
    z.roll.zeta = sensed;
    EXPECT_NEAR(SensedTyreZeta(z), sensed == 0.05 ? 0.05 : sensed == 0.105 ? 0.10 : 0.14, 1e-12);
  }
  z.roll.zeta = 0.30;
  EXPECT_NEAR(SensedTyreZeta(z), 0.14, 1e-12);
  for (const BayFigures& bay : {NineModuleBay(), EightModuleBay()}) {
    for (int i = 0; i < 3; ++i) {
      const ShaperModes m = ModelShaperModes(kTableTyres[i], 0.1, bay),
                        t = ShaperModesFor(kTableTyres[i], bay);
      for (auto f : {&ShaperModes::across_hz, &ShaperModes::along_hz, &ShaperModes::bounce_hz,
                     &ShaperModes::yaw_hz, &ShaperModes::overhang_hz, &ShaperModes::bay_hz,
                     &ShaperModes::slide_hz})
        EXPECT_NEAR(m.*f, t.*f, 1e-9) << bay.modules << "-module bay at table " << i;
    }
    double last = 0;
    for (double place = 0.1; place < 1.95; place += 0.1) {
      const ShaperModes m = SensedShaperModes(SensedPlace(place), bay);
      const ShaperModes lo = ShaperModesFor(kTableTyres[place < 1 ? 0 : 1], bay),
                        hi = ShaperModesFor(kTableTyres[place < 1 ? 1 : 2], bay);
      EXPECT_EQ(m.across_lo_hz, 0.0);
      EXPECT_EQ(m.along_lo_hz, 0.0);
      EXPECT_GT(m.across_hz, last) << place;
      EXPECT_GE(m.across_hz, lo.across_hz) << place;
      EXPECT_LE(m.across_hz, hi.across_hz) << place;
      EXPECT_GE(m.along_hz, lo.along_hz) << place;
      EXPECT_LE(m.along_hz, hi.along_hz) << place;
      last = m.across_hz;
    }
  }
}

// Task 185: a site's first bay (seed 1001, draw 0) on the robust table; at
// its release the rover senses the modes the later bays are shaped for.
Placement FirstBay(RunSettings rs) {
  rs.site = {};
  rs.drive_entry = false;  // task 215: what it senses comes from its release
  return RunPlacement(SampleDraw(1001, 0), rs);
}

// Every limit of the placement (task 146's, kept by task 178): the joint's
// net axial force, each cradle's 3 kN, the drive's 2.5 kN, the side-shifts,
// the masts' range, the drive's travel, the roll and the swivel.
void ExpectWithinLimits(const Placement& p, const std::string& what) {
  EXPECT_TRUE(p.counts) << what << ": " << p.gate;
  EXPECT_LE(p.face_gap_mm, 0.43) << what;
  EXPECT_LE(std::abs(p.roll_error_deg), 0.40) << what;
  EXPECT_LT(p.penetration_mm, 0.25) << what;
  EXPECT_LE(p.peak_axial_n, kInsertForce) << what;
  for (int k = 0; k < 4; ++k) EXPECT_LE(p.peak_force[k], 3000.0) << what << ": cradle axis " << k;
  EXPECT_LE(p.peak_force[4], kDriveForce) << what;
  const RoverMachine& r = Rover();
  EXPECT_LE(p.stroke[0], r.side_shift) << what;
  EXPECT_LE(p.stroke[1], r.side_shift) << what;
  EXPECT_LE(p.stroke[2], r.axis_max - kTubeRadius) << what;
  EXPECT_LE(p.stroke[3], r.axis_max - kTubeRadius) << what;
  EXPECT_GE(std::min(p.cradle_low[0], p.cradle_low[1]), r.axis_min - kTubeRadius) << what;
  EXPECT_LE(std::abs(p.stroke[4]), r.axial_travel) << what;
  EXPECT_LE(p.stroke[5], r.roll_max) << what;
  EXPECT_LE(p.swivel, kSwivelMax) << what;
  // Task 215: C16 while the entry drives, and its sway settled at the hand-over.
  if (p.entry.driven) {
    EXPECT_GE(p.entry.pile_mm, 1e3 * kC16) << what << ": " << p.entry.pile_what;
    EXPECT_GE(p.entry.placed_mm, 1e3 * kC16) << what << ": " << p.entry.placed_what;
    // Task 236: settled on what the rover senses (entry_sway.h), not the scene's truth.
    EXPECT_TRUE(p.entry.settled) << what;
    EXPECT_LE(p.entry.sensed_sway_mm, 1e3 * SwayDamperSettings().across_limit) << what;
  }
}

// Task 215: the entry's plan against 162's R2 at 90 deg/s (entry162.py:
// path 4.25 m, drive 5.25 s, 5.41 s to the end of the shaped motion, the
// lowering of 0.139 m ending with the drive; 5.60 s with its 0.19 s settle).
// Task 236: the hand-over 0.010 m higher, so the lowering is 0.129 m.
TEST(Entry, PlannedAs162) {
  const EntryPlan plan(DesignEntryFigures());
  EXPECT_NEAR(plan.length(), 4.246, 0.005);
  EXPECT_NEAR(plan.drive_seconds(), 5.246, 0.01);
  EXPECT_NEAR(plan.seconds(), 5.410, 0.01);
  // The lowering ends with the unshaped drive, at 162's masts (run 158's).
  EXPECT_NEAR(plan.lower_start() + plan.lower_seconds(), plan.drive_seconds(), 1e-9);
  EXPECT_NEAR(plan.lower_start(), 4.401, 0.01);
  EXPECT_NEAR(plan.lower_seconds(), 0.845, 0.01);
  EXPECT_NEAR(plan.peak_steer(), Rover().steering_lock, 1e-9);
  const EntryPose start = plan.PoseAt(0), end = plan.PoseAt(plan.length());
  EXPECT_NEAR(start.x, 1.075, 0.001);  // 162's start offset, the aisle at +X
  EXPECT_NEAR(start.y, 4.041, 0.01);
  EXPECT_NEAR(start.yaw, 0.0, 1e-9);
  EXPECT_NEAR(end.x, 0.0, 1e-9);
  EXPECT_NEAR(end.y, 0.0, 1e-9);
  EXPECT_NEAR(end.yaw, 0.0, 1e-3);
  EXPECT_NEAR(plan.PathAt(plan.seconds()), plan.length(), 1e-9);
  EXPECT_NEAR(plan.RiseAt(0), 0.129, 1e-9);
  EXPECT_NEAR(plan.RiseAt(plan.seconds()), 0.0, 1e-9);
  EXPECT_NEAR(plan.PathAtY(plan.PoseAt(2.0).y), 2.0, 1e-3);
}

// Task 178: the placement at zero errors on 150, 300 and 500 kN/m tyres
// (run 128's range; a site's stiffness is not known) and three draws on 300
// kN/m, each within every limit (task 146: 7.46 s at 300 kN/m, over the
// axial limit at 150 and 500 in its sweeps). Task 464: neck first (the
// default) at 300 and 500 kN/m; at 150 kN/m the plain end first, since neck
// first the 9 seats over the 1.5 kN net axial force there even at zero
// errors (1.62 kN; task 418's sweep 70/100, task 464's
// field_placement/records/neck_default/9_150.txt), a fault the fault count
// (task 414) counts and a later task fixes by its cause.
TEST(Placement, WithinItsLimitsOnEveryTyre) {
  const ShroudsOff off;  // task 486
  const double tyres[3] = {150e3, 300e3, 500e3};
  std::vector<Placement> first(3), base(3), draws(kTestDraws);
  std::vector<RunSettings> set(3);
  std::vector<std::thread> pool;
  for (int i = 0; i < 3; ++i) {
    set[i].model.tyre_stiffness = tyres[i];
    set[i].model.tyre_zeta = TyreZetaFor(tyres[i]);
    set[i].drive_entry = i == 1;  // task 215: the entry driven at 300 kN/m (the test's time)
    set[i].model.bay.neck_leads = i != 0;          // task 464: see above
    set[i].sensor.coarse_capture = kZividCapture;  // task 486
    pool.emplace_back([&, i] { first[i] = FirstBay(set[i]); });
  }
  for (auto& t : pool) t.join();
  pool.clear();
  for (int i = 0; i < 3; ++i) {
    set[i].site = first[i].site;
    pool.emplace_back([&, i] { base[i] = RunPlacement(Draw{}, set[i]); });
  }
  RunSettings replayed = set[1];
  replayed.drive_entry = false;  // task 215: the draws from the hand-over (the test's time)
  for (int i = 0; i < kTestDraws; ++i)
    pool.emplace_back([&, i] { draws[i] = RunPlacement(SampleDraw(1, i), replayed); });
  // Task 215: the 8-module bay's entry driven at 300 kN/m too, then its placement.
  RunSettings eight_set = set[1];
  eight_set.model.bay = EightModuleBay();
  Placement eight;
  pool.emplace_back([&] { eight = RunPlacement(Draw{}, eight_set); });
  for (auto& t : pool) t.join();
  for (const Placement* p : {&base[1], &eight}) {
    EXPECT_TRUE(p->entry.driven);
    EXPECT_GT(p->entry.seconds, EntryPlan(DesignEntryFigures()).seconds() - 1e-3);
  }
  ExpectWithinLimits(eight, "8-module bay, entry driven, zero errors at 300 kN/m");
  EXPECT_LT(eight.seconds, kBaselineBound8[1]);
  for (int i = 0; i < 3; ++i) {
    const Placement& p = base[i];
    const std::string what =
        "zero errors at " + std::to_string(static_cast<int>(tyres[i] / 1e3)) + " kN/m";
    // Task 185: the site's first bay on the robust table within every
    // limit, and what the rover sensed at its release places the site
    // within 0.05 of the model's tyre (0, 1, 2) and gives its modes within 2 %.
    ExpectWithinLimits(first[i], "first bay, " + what);
    ASSERT_TRUE(first[i].site.known) << what;
    EXPECT_NEAR(SiteIndex(first[i].site), i, 0.05) << what;
    const ShaperModes sensed = SiteShaperModes(first[i].site), model = ShaperModesFor(tyres[i]);
    EXPECT_NEAR(sensed.across_hz, model.across_hz, 0.02 * model.across_hz) << what;
    EXPECT_NEAR(sensed.along_hz, model.along_hz, 0.02 * model.along_hz) << what;
    // Task 224: and on that tyre's own table, exactly.
    EXPECT_EQ(sensed.across_hz, model.across_hz) << what;
    EXPECT_EQ(sensed.across_lo_hz, 0.0) << what;
    ExpectWithinLimits(p, what);
    // Every phase P2, P3, P6, P7 and P9 took time; P4 senses the settle
    // window's frames (task 178), P5 is a check at zero errors and P8 the
    // latch's, all instants here; task 388: P1's snapshot is taken in the
    // entry's settle, over by the hand-over or not (P1 0 to the capture's 0.30 s).
    for (int k : {1, 2, 5, 6, 8}) EXPECT_GT(p.phase_s[k], 0.0) << what << ": P" << k + 1;
    EXPECT_LE(p.phase_s[0], kZividCapture + 1e-9) << what;
    EXPECT_NEAR(p.phase_s[8], PlacementController::ReleaseSeconds(), 1e-9) << what;
    EXPECT_GT(p.seconds, 2.0) << what;
    EXPECT_LT(p.seconds, kBaselineBound[i]) << what;
    // Run 119: the latch snapped in P6, was seen at once and held after release.
    EXPECT_TRUE(p.latch_engaged) << what;
    EXPECT_TRUE(p.latch_held) << what;
    EXPECT_FALSE(p.latch_stubbed) << what;
    EXPECT_LT(p.phase_s[7], 0.05) << what;
    EXPECT_GT(p.latch_cam_n, 50.0) << what;
    EXPECT_LT(p.latch_cam_n, 150.0) << what;
    EXPECT_LT(p.latch_offset_mm, p.latch_window_mm) << what;
    // Run 127: no contact along the axis away from the seat, the rim short of
    // the tip until P6.
    EXPECT_EQ(p.peak_catch_n, 0.0) << what;
    EXPECT_GT(p.tip_clear_mm, 0.0) << what;
  }
  std::vector<double> seconds;
  for (int i = 0; i < kTestDraws; ++i) {
    ExpectWithinLimits(draws[i], "draw " + std::to_string(i) + " at 300 kN/m");
    seconds.push_back(draws[i].seconds);
  }
  std::sort(seconds.begin(), seconds.end());
  EXPECT_LT(seconds[kTestDraws / 2], kDrawsMedianBound);
}

// Task 181: the 8-module bay gripped at hold_2/hold_6 (runs 174, 176): its
// figures against run 176's (365.3 kg, CoG 4.736 m from the plain end and
// 0.572 m off the masts' midpoint, masts -2.860 / +1.716 m from it, the near
// mast's share 0.625, 2,240 N) within 1 %, the scene's statics the same, its
// shapers' table against the scene's own ring-downs, and its placement at
// zero errors on 150, 300 and 500 kN/m tyres within every limit, beside the
// 9-module bay's above.
TEST(EightModuleBay, FiguresAndSceneMatchRun176) {
  const BayFigures b = EightModuleBay();
  EXPECT_NEAR(b.mass, 365.3, 0.01 * 365.3);
  EXPECT_NEAR(b.length, 9.472, 1e-9);
  EXPECT_NEAR(b.length / 2.0, 4.736, 1e-9);
  EXPECT_NEAR(b.CgOffset(), 0.572, 1e-6);
  EXPECT_NEAR(-HoldHalfSpan() - b.CgOffset(), -2.860, 1e-6);
  EXPECT_NEAR(HoldHalfSpan() - b.CgOffset(), 1.716, 1e-6);
  EXPECT_NEAR(b.NearOverhang(), 1.876, 1e-6);
  EXPECT_NEAR(b.FarOverhang(), 3.020, 1e-6);
  EXPECT_NEAR(b.FarShare(), 0.625, 0.01 * 0.625);
  // Run 194: its grips and cradles are the envelope's 8-module entry, the
  // same to the micrometre as the holds give them.
  EXPECT_EQ(b.near_hold, EnvelopeBayGrip(8).near_hold);
  EXPECT_EQ(b.far_hold, EnvelopeBayGrip(8).far_hold);
  // Task 464: hold_3/hold_7 from the plain end, the neck leading.
  EXPECT_NEAR(EnvelopeBayGrip(8).cradle_near, -1.716, 1e-9);
  EXPECT_NEAR(EnvelopeBayGrip(8).cradle_far, 2.860, 1e-9);
  EXPECT_EQ(b.near_hold, 3);
  EXPECT_EQ(b.far_hold, 7);
  EXPECT_TRUE(b.neck_leads);
  EXPECT_EQ(b.CgOffset(), MakeBay(8, 3, 7).CgOffset());
  // --joint plain's bay (the scene's before task 464): hold_2/hold_6 from the
  // plain end, the plain end leading, the same figures to the bit.
  BayFigures plain = Mirrored(b);
  plain.neck_leads = false;
  EXPECT_EQ(plain.near_hold, 2);
  EXPECT_EQ(plain.far_hold, 6);
  EXPECT_EQ(plain.CgOffset(), b.CgOffset());
  EXPECT_NO_THROW(plain.Check());
  EXPECT_NO_THROW(b.Check());
  BayFigures moved = b;
  moved.envelope_cg_offset = 0.600;
  EXPECT_THROW(moved.Check(), std::runtime_error);
  const BayFigures nine = NineModuleBay();
  EXPECT_EQ(nine.length, 10.616);
  EXPECT_EQ(nine.mass, 410.3);
  EXPECT_EQ(nine.CgOffset(), 0.0);
  const ShroudsOff off;  // task 486: the tables' rover, at 300 kN/m
  ModelSettings ms;
  ms.bay = b;
  ms.tyre_stiffness = 300e3;
  ms.tyre_zeta = TyreZetaFor(300e3);
  const HeldBay held = HeldBayStatics(ms);
  EXPECT_NEAR(held.mass_kg, 365.3, 0.01 * 365.3);
  EXPECT_NEAR(held.cg_m, 0.572, 0.005);
  EXPECT_NEAR(held.cradle_z[1], 2240.0,
              0.01 * 2240.0);  // the far mast (hold_3 neck first), nearer the CoG
  EXPECT_NEAR(held.cradle_z[0], 1344.0, 0.01 * 1344.0);  // the near mast (hold_7)
  const ShaperModes shapers = ShaperModesFor(ms.tyre_stiffness, b);
  EXPECT_NEAR(shapers.across_hz, RoverModeHz("tyre_roll", ms), 0.02);
  EXPECT_NEAR(shapers.along_hz, RoverModeHz("tyre_y", ms), 0.02);
}

TEST(EightModuleBay, WithinItsLimitsOnEveryTyre) {
  const ShroudsOff off;  // task 486
  const double tyres[3] = {150e3, 300e3, 500e3};
  std::vector<Placement> first(3), base(3);
  std::vector<std::thread> pool;
  for (int i = 0; i < 3; ++i)
    pool.emplace_back([&, i] {
      RunSettings rs;
      rs.drive_entry =
          false;  // task 215: from the hand-over (WithinItsLimitsOnEveryTyre drives it at 300 kN/m)
      rs.model.bay = EightModuleBay();
      rs.model.tyre_stiffness = tyres[i];
      rs.model.tyre_zeta = TyreZetaFor(tyres[i]);
      rs.sensor.coarse_capture = kZividCapture;  // task 486
      first[i] =
          FirstBay(rs);  // task 185: the site's first bay, then the baseline on what it sensed
      rs.site = first[i].site;
      base[i] = RunPlacement(Draw{}, rs);
    });
  for (auto& t : pool) t.join();
  for (int i = 0; i < 3; ++i) {
    const Placement& p = base[i];
    const std::string what = "8-module bay, zero errors at " +
                             std::to_string(static_cast<int>(tyres[i] / 1e3)) + " kN/m";
    ExpectWithinLimits(first[i], "first bay, " + what);
    EXPECT_NEAR(SiteIndex(first[i].site), i, 0.05) << what;
    ExpectWithinLimits(p, what);
    EXPECT_LT(p.seconds, kBaselineBound8[i]) << what;
    EXPECT_TRUE(p.latch_engaged) << what;
    EXPECT_TRUE(p.latch_held) << what;
    EXPECT_EQ(p.peak_catch_n, 0.0) << what;
    EXPECT_GT(p.tip_clear_mm, 0.0) << what;
  }
}

// Task 217: the masts the placement simulates are the envelope's, set by it.
TEST(Masts, AreTheEnvelopes) {
  const auto e = interfaces::RoverEnvelope::Load("interfaces/rover_envelope.json");
  EXPECT_DOUBLE_EQ(e.value("mast_speed"), kMastSpeed);
  EXPECT_DOUBLE_EQ(e.value("mast_accel"), kMastAccel);
  EXPECT_LT(kLowerAccel, kMastAccel);
  EXPECT_DOUBLE_EQ(RunSettings{}.mast_speed, kMastSpeed);
  EXPECT_DOUBLE_EQ(RunSettings{}.lower_accel, kLowerAccel);
  EXPECT_DOUBLE_EQ(RunSettings{}.lower_overshoot, kLowerOvershoot);
}

// Task 217: the fast masts are the default; run 158's masts (--slow-masts)
// still place both bays and the draws within every limit, slower.
TEST(SlowMasts, WithinItsLimitsOn300kNmAndSlower) {
  RunSettings slow;
  slow.drive_entry = false;  // task 215: from the hand-over
  slow.mast_speed = kSlowMastSpeed;
  slow.mast_accel = kSlowMastAccel;
  slow.lower_accel = kSlowLowerAccel;
  slow.lower_overshoot = 0.0;
  slow.site = FirstBay(RunSettings{}).site;  // task 185: the site sensed at the default masts
  RunSettings slow8 = slow;
  slow8.model.bay = EightModuleBay();
  std::vector<Placement> base(2), draws(kTestDraws);
  std::vector<std::thread> pool;
  pool.emplace_back([&] { base[0] = RunPlacement(Draw{}, slow); });
  pool.emplace_back([&] { base[1] = RunPlacement(Draw{}, slow8); });
  for (int i = 0; i < kTestDraws; ++i)
    pool.emplace_back([&, i] { draws[i] = RunPlacement(SampleDraw(1, i), slow); });
  for (auto& t : pool) t.join();
  for (int b = 0; b < 2; ++b) {
    const Placement& p = base[b];
    const std::string what =
        std::string(b == 0 ? "9" : "8") + "-module bay, slow masts, zero errors at 300 kN/m";
    ExpectWithinLimits(p, what);
    EXPECT_NEAR(p.phase_s[8], PlacementController::ReleaseSeconds(kSlowMastSpeed, kSlowMastAccel),
                1e-9)
        << what;
    EXPECT_GT(p.phase_s[8], PlacementController::ReleaseSeconds()) << what;
    EXPECT_GT(p.seconds, kSlowBaselineAbove[b]) << what;
    EXPECT_TRUE(p.latch_engaged) << what;
    EXPECT_TRUE(p.latch_held) << what;
    EXPECT_EQ(p.peak_catch_n, 0.0) << what;
    EXPECT_GT(p.tip_clear_mm, 0.0) << what;
  }
  for (int i = 0; i < kTestDraws; ++i)
    ExpectWithinLimits(draws[i], "slow masts, draw " + std::to_string(i) + " at 300 kN/m");
}

}  // namespace

// Task 305: 300's pitch offset at engage: atan((c - s) / L), s the bought
// profiler's 3-sigma budget (0.41 mm); on only as far as the far point needs.
TEST(EngageOffset, FromTheClearanceAndTheSensingBudget) {
  const double deg = 3.14159265358979 / 180.0;
  const SensorSettings s;
  const double sigma = s.angle_sigma_deg * deg;
  EXPECT_NEAR(EngageOffsetMax(0.0010, kNeckLength, s.neck_sigma, sigma) / deg, 0.337, 0.002);
  EXPECT_NEAR(EngageOffsetMax(0.0015, kNeckLength, s.neck_sigma, sigma) / deg, 0.623, 0.002);
  EXPECT_EQ(EngageOffsetMax(0.0004, kNeckLength, s.neck_sigma, sigma), 0.0);
  const double max = EngageOffsetMax(0.0010, kNeckLength, s.neck_sigma, sigma);
  const std::array<double, 6> hold{}, aligned{};
  // The seat 60 mm under the far point: clear, no offset; 5 mm over it: the
  // offset raises the far point (8.6 m from the end) by 15 mm; 60 mm over: capped.
  EXPECT_EQ(EngagePitchOffset(hold, aligned, 4.4, -4.2, 0.0, -0.060, max), 0.0);
  EXPECT_NEAR(EngagePitchOffset(hold, aligned, 4.4, -4.2, 0.0, 0.005, max) * 8.6, 0.015, 1e-9);
  EXPECT_EQ(EngagePitchOffset(hold, aligned, 4.4, -4.2, 0.0, 0.060, max), max);
  EXPECT_EQ(EngagePitchOffset(hold, aligned, 4.4, -4.2, 0.0, 0.060, 0.0), 0.0);
}

// Task 486: the envelope's rover (1.29 m body, 215 kN/m, the shrouds J and F
// on the carriage, the PRO S after J's skirts) places both bays at zero
// errors, the entry driven, within every limit, the shrouds' C16 included;
// P1 starts after the skirts close and takes the PRO S's capture.
TEST(Shrouds, TheEnvelopesRoverPlacesBothBays) {
  std::vector<Placement> p(2);
  std::vector<std::thread> pool;
  for (int k = 0; k < 2; ++k)
    pool.emplace_back([&, k] {
      RunSettings rs;
      if (k == 1) rs.model.bay = EightModuleBay();
      p[k] = RunPlacement(Draw{}, rs);
    });
  for (auto& t : pool) t.join();
  for (int k = 0; k < 2; ++k) {
    const std::string what = k == 0 ? "9-module bay" : "8-module bay";
    ExpectWithinLimits(p[k], what);
    ASSERT_TRUE(p[k].shroud.on) << what;
    EXPECT_GE(p[k].shroud.j.least_mm, p[k].shroud.j.limit_mm) << what << ": " << p[k].shroud.j.what;
    EXPECT_GE(p[k].shroud.f.least_mm, p[k].shroud.f.limit_mm) << what << ": " << p[k].shroud.f.what;
    EXPECT_GE(p[k].phase_s[0], 0.0)
        << what;  // at zero errors the skirts and the capture fit in the settle
    EXPECT_LE(p[k].phase_s[0], Rover().shroud_close + Rover().snapshot_capture + 1e-9) << what;
  }
}

// Task 486: the shrouds' masses on the carriage, and how far they move the
// rover's modes from the tables the controller was given (made without them).
TEST(Shrouds, ShroudsShiftTheModes) {
  const BayFigures nine = NineModuleBay();
  EXPECT_NEAR(ShroudMassOf('J', nine).mass, 38.8, 1e-9);
  EXPECT_NEAR(ShroudMassOf('F', nine).mass, 18.8, 1e-9);
  EXPECT_NEAR(ShroudsMass(nine).mass, Rover().shroud_joint_mass + Rover().shroud_far_mass, 1e-9);
  EXPECT_EQ(ShroudParts(nine).size(), 28u);
  // J's centre beyond the near cradle, F's beyond the far one (m from the masts' midpoint).
  EXPECT_LT(ShroudMassOf('J', nine).centre.y, -HoldHalfSpan());
  EXPECT_GT(ShroudMassOf('F', nine).centre.y, HoldHalfSpan());
  ModelSettings ms;
  ms.tyre_stiffness = 300e3;
  ms.tyre_zeta = TyreZetaFor(300e3);
  const double along_on = RoverModeHz("tyre_y", ms);
  double along_off = 0;
  {
    const ShroudsOff off;
    along_off = RoverModeHz("tyre_y", ms);
  }
  EXPECT_NEAR(along_off, ShaperModesFor(300e3).along_hz, 0.02);
  EXPECT_LT(along_on, along_off - 0.1);  // 2.71 against 2.92 Hz at 300 kN/m (task 486)
}

}  // namespace cell::field_placement
