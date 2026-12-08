// The torque a timed move of the module arm demands of its motors (run 045).
//
// The planner times every move from the datasheet's joint speeds and
// accelerations (arm/path_timing.h, ArmMotion) and knows neither the payload
// nor the motors. In physics (physics/physics_run.h) the chosen layout's module
// arm runs joint 1 at its torque limit. ArmDynamics measures, before any
// physics run, what the plan's timing asks of the motors: inverse dynamics
// (mj_inverse) of the module arm along the timed path.
//
// The model. LoadLayoutModel in the physics state (layout/layout_model.h): the
// module arm with models/arm.xml's links, armature, damping and torque
// limits, its track with its servo's force limit (kTrackForce), the tool on
// its flange with the tool's mass, and, while the segment holds a module,
// the held module of the checker's model, 32.4 kg, rigid at the tool's
// working point (the physics run's suction weld holds it there, within the
// grip's offset of a few mm). One model per tool and held part, loaded once.
// Constraints and contacts are switched off in the private copies, so that
// qfrc_inverse is M qacc + bias - passive: the force each axis must give
// for the planned angle, speed and acceleration, its damping included. The
// other arms' trees share no axis with the module arm's and do not enter.
//
// The demand. For each instant, |qfrc_inverse| over the motor's limit
// (actuator_forcerange times the gear), for the six joints and then the
// track. A move's trajectory is sampled every kTorqueSampleS of its own
// time and at its end, with the trajectory's own speeds and accelerations.
// A leg (approach or retreat) is sampled as the
// physics run follows it: central differences of ConfigAt over
// kDifference (physics/physics_run.h's figure, the same 1 ms). A work segment
// stands still: gravity alone, once.

#ifndef LAYOUT_LAYOUT_TORQUE_H_
#define LAYOUT_LAYOUT_TORQUE_H_

#include <array>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "core/mj_handles.h"
#include "arm/path_timing.h"

namespace cell::layout {

inline constexpr double kTorqueSampleS = 0.005;  // s of a move's own time.
// The physics run's timestep (physics/physics_run.h, PhysicsOptions; a test
// holds them equal): an arm's move_servo_inertia (layout/layout_parts.h)
// counts h (kv + damping) qdd on each axis, what MuJoCo's implicitfast
// integrator asks of a position servo with velocity gain kv besides the
// inverse dynamics (task 264).
inline constexpr double kServoTimestep = 0.0005;  // s
inline constexpr double kTorqueDifference = 1e-3;  // s, as physics_run's kDifference.

// The peak demand over limit of a stretch of motion: six joints, then the
// track.
struct TorqueDemand {
  std::array<double, 7> ratio{};
  double Worst() const;
  int WorstAxis() const;  // 0..5 the joints, 6 the track.
};

// The arm that sets the modules ("" if none).
std::string ModuleArm(const Layout& layout);

// A move's trajectory as the plan times it (layout/layout_replay.cc's own).
std::optional<Trajectory> MoveTrajectory(const std::vector<Config>& path,
                                         const ArmMotion& motion, const PlanFigures& f);

// ArmDynamics::LargestScale's scales: k / kTorqueScaleSteps, k from
// kMinTorqueScaleK to kTorqueScaleSteps (0.30 to 1 by 0.01).
inline constexpr int kTorqueScaleSteps = 100, kMinTorqueScaleK = 30;

class ArmDynamics {
 public:
  // Nullptr with *error set on a fault (no such arm, not a KUKA).
  static std::unique_ptr<ArmDynamics> Create(const Layout& layout, const ModelPaths& paths,
                                             const std::string& arm, std::string* error);
  ~ArmDynamics();
  ArmDynamics(const ArmDynamics&) = delete;
  ArmDynamics& operator=(const ArmDynamics&) = delete;
  ArmDynamics(ArmDynamics&&) = delete;
  ArmDynamics& operator=(ArmDynamics&&) = delete;

  // The limits: six joints in N m, then the track in N.
  const std::array<double, 7>& limits() const { return limits_; }
  // |force| over limit at one instant. False with *error on a fault.
  bool Ratio(const std::string& tool, const std::string& held, const Config& q,
             const Config& v, const Config& a, std::array<double, 7>* ratio,
             std::string* error);
  // The signed force of each axis at one instant (qfrc_inverse: N m, then N).
  bool Inverse(const std::string& tool, const std::string& held, const Config& q,
               const Config& v, const Config& a, std::array<double, 7>* force,
               std::string* error);
  // Along a move's trajectory.
  bool AlongMove(const Trajectory& trajectory, const std::string& tool,
                 const std::string& held, TorqueDemand* demand, std::string* error);
  // Along any segment of a plan (a move at its own speed_scale).
  // With smooth legs (opt-in, off by default: the gate and the planner's
  // move_torque_limit read ConfigAt, so that no plan changes) a leg is read
  // on the reference a physics run plays since task 228
  // (layout/layout_leg_spline.h, SmoothLegAt).
  void set_smooth_legs(bool on) { smooth_legs_ = on; }
  bool AlongSegment(const Segment& segment, const ArmMotion& motion, const PlanFigures& f,
                    TorqueDemand* demand, std::string* error);
  // The largest speed scale k / kTorqueScaleSteps, k from kMinTorqueScaleK up,
  // at which the move along `path`, timed with `motion` played at that scale
  // (ScaledMotion), asks at most `limit` of every axis's motor: one pass at 1,
  // then a bisection over k, the demand taken to fall as the scale does (only
  // the found scale's demand is claimed, and it is measured). Its demand in
  // *demand. False with *error on a fault or when even the least scale asks more.
  bool LargestScale(const std::vector<Config>& path, const std::string& tool,
                    const std::string& held, const ArmMotion& motion, const PlanFigures& f,
                    double limit, double* scale, TorqueDemand* demand, std::string* error);

 private:
  ArmDynamics() = default;
  struct Model {
    ModelPtr model;
    DataPtr data;
    std::array<int, 7> qpos{}, dof{};
    // h (kv + damping) of each axis (kServoTimestep), N m s^2 or kg.
    std::array<double, 7> servo{};
  };
  // With move_servo_inertia, servo[j] a[j] added to each axis's force.
  void AddServo(const Model& m, const Config& a, std::array<double, 7>* force) const;
  Model* Get(const std::string& tool, const std::string& held, std::string* error);

  const Layout* layout_ = nullptr;
  ModelPaths paths_;
  std::string arm_;
  std::array<double, 7> limits_{};
  std::map<std::pair<std::string, std::string>, Model> models_;
  bool smooth_legs_ = false;
  bool servo_inertia_ = false;  // The arm's move_servo_inertia.
};

// The largest k from kMinTorqueScaleK to kTorqueScaleSteps for which
// `holds` (true: the demand at scale k / kTorqueScaleSteps is within the
// limit; nullopt: a fault) is true, by one pass at the top and a bisection;
// its demand in *demand. -1 on a fault, 0 when even the least fails (its
// demand in *demand).
int LargestTorqueK(const std::function<std::optional<bool>(int, TorqueDemand*)>& holds,
                   TorqueDemand* demand);

// The planner's timing of a move under an arm's move_torque_limit
// (layout/layout_parts.h, run 187): one ArmDynamics for each arm that has one,
// made when first asked. Not thread-safe; the planner asks in move order.
class MoveTorqueTimer {
 public:
  MoveTorqueTimer(const Layout& layout, const ModelPaths& paths) : layout_(layout), paths_(paths) {}
  // For a found move of arm `arm` timed with the arm's `motion`: *scale, and
  // *duration (MoveDuration, without the settle) at it. An arm without
  // move_torque_limit leaves both. False with *error on a fault.
  // An arm with move_time_optimal (layout/layout_parts.h, task 240) has the
  // move timed time-optimally (layout/layout_topp.h, ToppTime): *scale 1 and
  // its path speeds in *path_speed; a move it cannot so time (ToppTime fails)
  // is timed by one scale as without it.
  bool Time(const std::string& arm, const std::vector<Config>& path, const std::string& tool,
            const std::string& held, const ArmMotion& motion, const PlanFigures& f,
            double* scale, double* duration, std::string* error,
            std::vector<double>* path_speed = nullptr);
  // The same for a leg (an approach, or with `retreat` a retreat) of
  // length_m: its law (LegDuration, RetreatDuration) with the arm's motion
  // at the scale, whose joint terms grow as the scale falls (run 193 holds
  // a leg to the arm's joint speeds and accelerations), the largest scale
  // at which the leg as the plan plays it asks at most the limit.
  // An arm with leg_time_optimal (layout/layout_parts.h, task 268) has the
  // leg also timed time-optimally (layout/layout_topp.h, LegToppTime) and,
  // where that is quicker than the law at its scale, *scale 1 and its path
  // speeds in *path_speed (else *path_speed is left empty).
  bool Leg(const std::string& arm, const std::vector<Config>& path, double length_m,
           bool retreat, const std::string& tool, const std::string& held,
           const ArmMotion& motion, const PlanFigures& f, double* scale, double* duration,
           std::string* error, std::vector<double>* path_speed = nullptr);
  // Frees every arm's models (a whole layout's each, ~0.16 GB for line J's), as
  // the planner does once its moves are timed (run 304: 14 arms ran out of memory
  // in the verifier); a later Time or Leg makes them again.
  void Release() { dynamics_.clear(); }

 private:
  // The arm's dynamics and limit; nullptr (no error) for an arm without one.
  ArmDynamics* Of(const std::string& arm, double* limit, std::string* error);

  const Layout& layout_;
  ModelPaths paths_;
  std::map<std::string, std::unique_ptr<ArmDynamics>> dynamics_;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_TORQUE_H_
