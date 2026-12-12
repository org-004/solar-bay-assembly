// Task 215: the parallel-park entry as runs 161 and 162 derived it
// (docs/rover-steering-rate/entry162.py on org/162-the-steering-rate-a-rover,
// R2 at STEER_RATE 90, the design case), planned here so that the scene can
// drive it (entry_drive.h): its path, its speed along the path and its
// lowering, from the rover stopped in the aisle beside the bay's position,
// bay raised, to the hand-over pose.
//
// The path (162's family; der): counter-phase four-wheel steer, the rover's
// centre moving along its body axis with curvature 2 tan(delta) / wheelbase;
// the steering angle delta piecewise linear in the distance travelled (a
// clothoid S): a ramp from straight to +delta_p, an arc, a ramp through
// straight to -delta_p, an arc, a ramp back to straight, ending in line with
// the row. The ramps' slope is the steering rate over the speed they are
// driven at; the first arc's length makes the S move the start offset across.
// What 162's optimiser chose at 90 deg/s (its report, its R2 output re-run
// for this task): delta_p at the lock, the ramps at the field speed, no
// steering at rest before the start, no straight at the end, the path's
// position shaped by a ZV on the rover's along mode, and the lowering ending
// when the unshaped drive ends ("overlapped"): 4.246 m, 5.246 s of drive,
// 5.410 s to the end of the shaped motion, 5.60 s with 162's settle to 1 mm
// (which the scene does not wait for: the placement's own phases start at the
// hand-over and meet whatever sway the entry leaves).
//
// Frame (the scene's, relative to the hand-over pose, placement_model.h):
// X across the row, the aisle at +X; Y along the row, the placed bay at -Y;
// the heading is the yaw of the rover from its hand-over heading (+ toward
// +Y's left, a rotation about +Z). 162's frame has the rover heading +Y
// toward the placed bay with psi + toward -X: scene (x, y, yaw) = (x, -y, -psi).
#ifndef FIELD_PLACEMENT_ENTRY_PATH_H_
#define FIELD_PLACEMENT_ENTRY_PATH_H_

#include <vector>

namespace cell::field_placement {

// The figures the entry is planned from, each with its source.
struct EntryFigures {
  // The envelope's (interfaces/rover_envelope.json through Rover()).
  double wheelbase = 4.60;        // m
  double steering_lock = 0.6109;  // rad, 35 deg
  double steering_rate = 1.5708;  // rad/s, 90 deg/s (161/162)
  double speed = 1.0;             // m/s, speed_travel (099)
  double accel = 1.0;             // m/s^2, accel_travel (099)
  // 162's (der): the start offset across that keeps C16 to the piles
  // (swept width 1.60 / 2 + pile 0.075 + pile tolerance 0.05 + path error
  // 0.10 + 50 mm), the lateral acceleration tip allows (run 100's split
  // criterion, 1.33, as 162 computes it), the bay's raise over its seated
  // height while it drives (140: 0.319 m) and at the hand-over
  // (placement_model.h kArrivalRise, 0.190 m since task 236; 162's 0.180 m).
  double start_offset = 1.075;                  // m
  double lateral_accel = 0.578;                 // m/s^2
  double raise = 0.319, handover_rise = 0.190;  // m over the seated axis
  // The masts as 162 lowered (run 158's 0.20 m/s, 1 m/s^2: rover_machine.h
  // kSlowMastSpeed/kSlowMastAccel). The envelope's masts since task 217
  // (0.40 m/s, 2 m/s^2) end the lowering no sooner (it ends with the drive)
  // and took the 8-module bay's hold_6 cradle to 3,023 N (limit 3,000) at
  // 300 kN/m in task 215's screening.
  double mast_speed = 0.20, mast_accel = 1.0;
  // The ZV's mode: 162's along mode of the rover at 300 kN/m (der 158/160:
  // 3.05 Hz, 128's zeta 0.10), the design's, not the scene's (the rover is
  // not told its tyres, task 185).
  double along_hz = 3.05, along_zeta = 0.10;
  // Task 236: the lowering ends this long before the unshaped drive (s; 162: 0).
  double lower_lead = 0.0;
};

// The envelope's figures with 162's.
EntryFigures DesignEntryFigures();

struct EntryPose {
  double x = 0, y = 0, yaw = 0;     // m, m, rad (scene frame, from the hand-over pose)
  double dx = 0, dy = 0, dyaw = 0;  // their derivatives along the path (per m)
  double curvature = 0;             // 1/m
};

// The stop error a draw sets (placement_model.h's Draw: rover_x, rover_y,
// heading at the hand-over pose, the frame the scene's joints are in) is the
// rover's error all along the path (run 166's design error, driving and
// stopped): the path's positions are the row's, moved by the position error,
// and the rover's heading is the path's plus the heading error (it crabs by
// that much). So the plan gives its poses in the hand-over pose's frame,
// turned by `heading` (rad) from the row: the positions turned back by it.
// Task 418: `direction` -1 mirrors the path along the row (the rover comes
// in heading away from the placed end, from -Y; placement_model.h's
// EntryHeading), +1 is 162's (toward it, from +Y).
class EntryPlan {
 public:
  explicit EntryPlan(const EntryFigures& figures, double heading = 0, int direction = 1);
  const EntryFigures& figures() const { return f_; }
  double length() const { return s_.back(); }        // m along the path
  double drive_seconds() const { return t_drive_; }  // unshaped drive
  double seconds() const { return t_end_; }          // to the end of every command
  double lower_start() const { return t_lower_; }
  double lower_seconds() const { return lower_s_; }
  double peak_steer() const { return delta_p_; }
  // The pose at `s` metres along the path (0 the start, length() the end).
  EntryPose PoseAt(double s) const;
  // The distance along the path where the scene's y is `y` (y falls along
  // the path, monotonically: the heading stays within 90 deg; task 418: it
  // rises when the path is mirrored).
  double PathAtY(double y) const;
  // The commanded distance along the path at time t (ZV-shaped) and its speed.
  double PathAt(double t) const;
  double SpeedAt(double t) const;
  // The carriage's height over its hand-over height at time t (m).
  double RiseAt(double t) const;

 private:
  double Unshaped(double t) const;
  EntryFigures f_;
  double delta_p_ = 0;
  std::vector<double> s_, x_, y_, yaw_, kappa_;  // samples along the path
  std::vector<double> ts_, vs_;                  // time and speed at the samples
  double t_drive_ = 0, t_end_ = 0, t_lower_ = 0, lower_s_ = 0, zv_delay_ = 0, zv_a1_ = 1;
  double heading_ = 0;
  double dir_ = 1;  // task 418: -1 mirrored along the row
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ENTRY_PATH_H_
