// Task 418: the row built out from its drive (row_drive.h): the neck-leading
// bay's figures, the mirrored entry, and four placements at zero errors on
// 300 kN/m: the 9-module bay neck first into a placed bay and onto the
// drive's adapter within every limit, and the two entries run 416's R2
// table counted possible that the scene finds blocked (C16): heading away
// from a placed bay (the near mast stands in its modules at the entry's
// start) and the neck-leading 8-module bay at the envelope's grips heading
// toward it (its own pile B in the body's path).
#include <cmath>
#include <string>
#include <thread>
#include <vector>

#include <gtest/gtest.h>

#include "field_placement/entry_path.h"
#include "field_placement/placement_run.h"
#include "field_placement/row_drive.h"

namespace cell::field_placement {
namespace {

TEST(RowDrive, NeckLeadingFigures) {
  BayFigures eight = EightModuleBay();
  eight.neck_leads = true;
  EXPECT_NEAR(eight.CgOffset(), -0.572, 1e-6);  // toward the joint
  EXPECT_NEAR(eight.NearOverhang(), 3.020, 1e-6);
  EXPECT_NEAR(eight.FarOverhang(), 1.876, 1e-6);
  eight.grips_from_lead = true;  // hold_2/hold_6 from its neck: today's 8 mirrored
  EXPECT_NEAR(eight.CgOffset(), 0.572, 1e-6);
  EXPECT_NEAR(eight.NearOverhang(), 1.876, 1e-6);
  BayFigures nine = NineModuleBay();
  nine.neck_leads = true;
  EXPECT_EQ(nine.CgOffset(), 0.0);
  ModelSettings ms;
  EXPECT_EQ(EntryHeading(ms), 1);  // today's: toward
  ms.bay = Leading(EightModuleBay(), eight);
  ms.bay.grips_from_lead = false;
  EXPECT_EQ(EntryHeading(ms), -1);  // the long overhang leads: away
  ms.heading = 1;
  EXPECT_EQ(EntryHeading(ms), 1);
}

TEST(RowDrive, EntryMirrored) {
  const EntryPlan toward(DesignEntryFigures(), 0.0, 1), away(DesignEntryFigures(), 0.0, -1);
  for (const double s : {0.0, 1.0, 2.5, toward.length()}) {
    const EntryPose a = toward.PoseAt(s), b = away.PoseAt(s);
    EXPECT_DOUBLE_EQ(a.x, b.x);
    EXPECT_DOUBLE_EQ(a.y, -b.y);
    EXPECT_DOUBLE_EQ(a.yaw, -b.yaw);
    EXPECT_NEAR(away.PathAtY(b.y), s, 1e-6);
  }
  EXPECT_GT(away.PoseAt(0).y, -5.0);
  EXPECT_LT(away.PoseAt(0).y, -3.5);  // it starts beside the placed end, behind the joint
}

TEST(RowDrive, PlacementsAtZeroErrors) {
  RunSettings neck;
  neck.model.bay.neck_leads = true;  // the 9-module bay, neck first
  {  // the site's first bay (its release senses the modes the others are shaped for), as placement_sweep does
    RunSettings first = neck;
    first.drive_entry = false;
    neck.site = RunPlacement(SampleDraw(1001, 0), first).site;
  }
  RunSettings drive = neck, away = neck, eight = neck;
  drive.model.on_drive = true;
  away.model.heading = -1;
  eight.model.bay = Leading(EightModuleBay(), neck.model.bay);
  eight.model.heading = 1;
  const RunSettings* sets[4] = {&neck, &drive, &away, &eight};
  Placement p[4];
  std::vector<std::thread> pool;
  for (int i = 0; i < 4; ++i) pool.emplace_back([&, i] { p[i] = RunPlacement(Draw{}, *sets[i]); });
  for (auto& t : pool) t.join();
  for (int i = 0; i < 2; ++i) {
    const std::string what = i == 0 ? "neck into a placed bay" : "neck into the drive's adapter";
    EXPECT_TRUE(p[i].counts) << what << ": " << p[i].gate;
    EXPECT_LE(p[i].peak_axial_n, kInsertForce) << what;
    for (int k = 0; k < 4; ++k) EXPECT_LE(p[i].peak_force[k], 3000.0) << what;
    EXPECT_GE(p[i].entry.pile_mm, 1e3 * kC16) << what << ": " << p[i].entry.pile_what;
    EXPECT_GE(p[i].entry.placed_mm, 1e3 * kC16) << what << ": " << p[i].entry.placed_what;
  }
  EXPECT_LT(p[2].entry.placed_mm, 0.0);
  EXPECT_EQ(p[2].entry.placed_what, "mast to placed modules");
  EXPECT_LT(p[3].entry.pile_mm, 0.0);
  EXPECT_EQ(p[3].entry.pile_what, "body to pile B");
}

}  // namespace
}  // namespace cell::field_placement
