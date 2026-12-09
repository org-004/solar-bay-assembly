// Task 418: the tracker's drive as a placed end (run 416, R2 and R6, branch
// org/416-find-how-a-tracker-row-is, docs/field-placement-row-build-order/):
// rows are built out from the slew drive both ways, and the first bay on
// each side puts its neck into the drive's torque tube adapter (TTA, the
// standard female socket; Nextracker NX Horizon PDM-000176 Rev B, p. 20).
//
// The scene (placement_model.h, ModelSettings::on_drive) puts the TTA where a
// placed bay's end stands, its mouth at Y = 0, rigid and at the row's design
// slope (the scene's ground line: no gravity rise, unlike a placed bay's
// end; along the row it gives as its post bends, ModelSettings::tta_along_k,
// with the drive's mass), with the errors of its post (library field.md, Trina Agile 1P drive
// post: along +-50 mm, across +-15 mm, height +-10 mm; PVH AxoneDuo: at most
// 0.5 deg of roll across the crown). They reuse the draw's own errors so
// that every other error of a draw is the same as on a placed bay
// (placement_run.h, SampleDraw): along pile_a_y (+-50 mm), across pile_a_x
// (+-15 mm), height pile_a_z / 2 (+-10 mm), roll neck_roll / 10 (+-0.5 deg).
//
// The drive (ours unless said, none published): its centre kTtaMouth behind
// the mouth (416's 0.84 m, from NX's 1.813 m module gap, 0.40-0.91 checked);
// its body +-0.15 m along the row (416), +-0.20 m across and +-0.20 m about
// the axis (a slew drive's housing of about 0.40 m, as a 9-inch class
// worm-gear slew drive); its motor beside it, toward +X on the north side
// (the aisle the rover enters from) and -X on the south, 0.20 to 0.55 m off
// the axis, +-0.10 m along, from 0.25 m below the axis to 0.05 m above; the
// TTA a sleeve of the tube's radius from the mouth to the body; the motor pier
// under the drive's centre (a pile for C16, the scene's pile A). The first
// bay on the other side of the drive is taken as already placed (the worse
// case, whichever side goes second): its tube from the other mouth and its
// modules from 0.16 m beyond (the bay's last rail and neck), as obstacles.
// Nothing of the drive stands past the mouth (416).
#ifndef FIELD_PLACEMENT_ROW_DRIVE_H_
#define FIELD_PLACEMENT_ROW_DRIVE_H_

#include <string>

#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

inline constexpr double kTtaMouth = 0.84;         // m, the mouth from the drive's centre (416)
inline constexpr double kDriveHalfAlong = 0.15;   // m (416)
inline constexpr double kDriveHalfAcross = 0.20;  // m (ours)
inline constexpr double kDriveHalfHeight = 0.20;  // m about the axis (ours)
inline constexpr double kMotorNear = 0.20, kMotorFar = 0.55;      // m across from the axis (ours)
inline constexpr double kMotorHalfAlong = 0.10;                    // m (ours)
inline constexpr double kMotorBelow = 0.25, kMotorAbove = 0.05;    // m about the axis (ours)
inline constexpr double kTtaRadius = 0.062;       // m: the socket takes the neck a plain end takes, at its OD (ours)
inline constexpr double kOtherModulesFrom = 0.16; // m past the other mouth: its last rail and neck

// The TTA's mouth (its face's centre) and roll for a draw.
struct TtaPose {
  Vec3 mouth;
  double roll = 0;  // rad
};
TtaPose TtaPoseFor(const Draw& draw, const ModelSettings& settings, double seat_z);

// The drive's scene: the motor pier's site (saddle_a), the TTA (the body
// placed_end, fixed in the world, with the socket: a bore when the new bay's
// neck leads, else a male adapter, the undo of 416 R3 way B), the drive's
// body and motor (no contact; C16 reads their sites) and the sites the
// harness reads. `joint_bits` as the joint model's.
std::string DriveXml(const Draw& draw, const ModelSettings& settings, double seat_z);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ROW_DRIVE_H_
