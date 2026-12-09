// Task 215: the parallel-park entry driven in the scene (placement_model.h
// with ModelSettings::entry_joints), from the rover stopped in the aisle with
// the bay raised to the hand-over pose, before the placement's controller
// starts (placement_run.h). Nothing of it is replayed: its time, its end
// state and the sway it leaves are the scene's.
//
// How it is driven (task 215's choice): the scene has no steered wheels, so
// the body is driven along the planned path (entry_path.h) through its tyre
// springs: the drive (car_y, the wheels' place along the row, servo a0 with
// the drive's 2.5 kN) follows the path's ZV-shaped position in time; the
// wheels' place across (entry_x, a6) and their heading (entry_yaw, a7) follow
// the path's geometry at the drive's actual position along it, as four-wheel
// steering on the ground holds a rover to its path whatever its speed; the
// masts lower the bay on 162's trapezoid. The body, the masts and the bay
// ride on the tyres' and masts' springs, so the turns and the braking ring
// the rover and the bay as they do in the placement. A wheel model with
// contact and slip would need a tyre model the scene has nowhere else.
// Each servo's command carries its speed's feedforward (kv / kp times the
// path's speed: the servos are proportional-derivative to rest).
//
// The entry's path is in the frame of the hand-over pose that the draw sets
// (its stop errors as before): the whole S moves with the stop error.
//
// The entry ends as 162's does, once the bay's sway is within 1 mm
// (kHandOverSway). Task 236: judged from what the rover senses, not the
// scene's truth: the swivel damps the yaw sway from a gyro at the grip,
// during the motion and after it, and the entry hands over at the first
// control step after the motion in which an inertial unit's bounds on the
// ends' motion over one period of the slowest across mode are within their
// limits (entry_sway.h). 215
// held every command and judged the bay's ends from the scene's truth over
// kSwayWindow. RunSettings::entry_settle false hands over at the end of the
// motion instead.
//
// Reported (EntryReport): the entry's seconds, the drive's traction and the
// wheels' cornering force, the pose at the hand-over against the hand-over
// pose, the sway it leaves and C16's least clearances while driving.
#ifndef FIELD_PLACEMENT_ENTRY_DRIVE_H_
#define FIELD_PLACEMENT_ENTRY_DRIVE_H_

#include <cstdint>
#include <functional>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "field_placement/bay_figures.h"
#include "field_placement/entry_path.h"
#include "field_placement/entry_sway.h"
#include "field_placement/p1_imu.h"

namespace cell::field_placement {

// C16 (directives/constraints.md, the owner 2026-12-03): 50 mm while driving.
inline constexpr double kC16 = 0.050;
// The sway at the hand-over (162's R_ACC, the residual the placement was
// assumed to accept: 1 mm at the bay).
inline constexpr double kHandOverSway = 0.001;
// The window over which the sway at the hand-over is measured, the commands
// held (s; about one period of the slowest across mode, 0.98 Hz at 150 kN/m).
inline constexpr double kSwayWindow = 1.2;
// The longest the entry waits for the sway to settle (s, ours).
inline constexpr double kSettleMax = 20.0;

struct EntryReport {
  bool driven = false;
  double seconds = 0;         // start to the hand-over, as driven
  double motion_s = 0;        // start to the end of every command (the plan's end)
  double settle_s = 0;        // the end of the motion to the hand-over
  bool settled = false;       // the sensed bounds within their limits at the hand-over (task 236)
  double sensed_sway_mm = 0;  // the gyro's bound on the ends' sway at the hand-over (entry_sway.h)
  double swivel_deg = 0;      // the swivel's command at the hand-over
  // The sensed bound's parts at the end of the motion (mm): across + yaw,
  // vertical + pitch, along, yaw alone (entry_sway.h).
  double motion_parts_mm[4] = {0, 0, 0, 0};
  double planned_s = 0;       // the plan's end of commands (entry_path.h)
  double path_m = 0, peak_steer_deg = 0;
  double traction_n = 0;      // the drive's force along the heading, peak
  double cornering_n = 0;     // the wheels' force across the heading, peak
  double drive_n = 0;         // a0's force (along the row), peak (limit 2.5 kN)
  // At the hand-over, against the hand-over pose: the wheels across and
  // along (mm), the heading (deg), the carriage's height (mm).
  double pose_x_mm = 0, pose_y_mm = 0, pose_yaw_deg = 0, pose_z_mm = 0;
  // The report's truth (task 236: never the decision's): the bay's ends'
  // (the plain end's face and the far point over pile B) largest half-range
  // over one period of the slowest yaw mode (entry_sway.h) after the end of
  // the motion, the swivel damping (mm), the end and direction it is on; and
  // over the same window before the hand-over.
  double sway_mm = 0, handover_sway_mm = 0;
  std::string sway_where;
  // C16 while driving: the least clearance (mm) to the piles (the body to
  // piles A and B, the tube to saddle B) and to the placed bay (the tube to
  // its neck and its tube, the modules to its modules), what and when (s).
  double pile_mm = 1e9, placed_mm = 1e9, pile_t = 0, placed_t = 0;
  std::string pile_what, placed_what;
};

// Sets the scene at the entry's start (the joints of the drive, the
// carriage's height and the bay with them, so that the clamp holds as it
// is) and returns the actuators' commands there, for the pre-roll.
std::vector<double> SetEntryStart(const mjModel* m, mjData* d, const EntryPlan& plan);

// Drives the entry from the scene's state (settled at its start) to the
// hand-over: the plan's motion, then (settle) the wait until the sensed
// bounds are within their limits, as 162's entry ends, the swivel damping it
// throughout (`damping`; `seed` the gyro's noise); `each_step` is called
// after every physics step (the harness's truth: forces and strokes).
// d->time runs from 0 to the entry's seconds. Task 388: `imu`, when given,
// takes the unit's sensed rates every control step (p1_imu.h).
EntryReport DriveEntry(const mjModel* m, mjData* d, const EntryPlan& plan, const BayFigures& bay, bool settle,
                       const SwayDamperSettings& damping, std::uint32_t seed, const std::function<void()>& each_step,
                       ImuTrack* imu = nullptr);

// The report as lines of text for placement_sweep (each line indented by `indent`).
std::string EntryText(const EntryReport& r, const char* indent = "");
// Over a sweep's draws: the entry's seconds, settle and sway, its forces and
// C16's least clearances with the draw they came from.
std::string EntrySweepText(const std::vector<EntryReport>& draws);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ENTRY_DRIVE_H_
