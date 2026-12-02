// One module's cycle of a layout's committed plan, run in physics.
//
// The plan (src/layout_plan.h) is kinematic: every pose of every arm at every
// instant, checked for clearance, but never driven. PhysicsRun drives the
// module arm of one module's take and set through the plan's own timing in
// MuJoCo, with its real masses and position servos, and measures how closely
// it follows and how near it comes to everything else.
//
// The model. LoadLayoutModel in the physics state (src/layout_model.h,
// Physics): the module arm keeps models/arm.xml's six position servos, its
// track gets a servo, and the module it is about to take is a free body of
// 32.4 kg, held on its pallet by a weld until the grip. The bay is built as
// the plan has it when the take starts (rails, and the modules set before,
// as far as the builder's contiguous count draws them; they only show).
// Only the carried module touches anything: its geoms against the two rails
// it is set on, with the contact settings of tests/locate_physics_test.cc
// scaled to this timestep (solref twice the timestep's four, solimp 0.95 0.99
// 0.0005, elliptic cones, friction kLocateFriction). Nothing else is given
// contacts: what the plan keeps 15 mm apart is measured below, not left to
// collide. The other arms stand where the plan has them at each instant
// (their qpos written every step, at rest): kinematic, as the spec of run
// 019 allows.
//
// The run, in physics time from 0:
//   - hold_s at the take's first pose, the plan's clock stopped, so that the
//     servos' answer to gravity has settled before the plan starts; not
//     counted;
//   - the take step and the set step of the plan, end to end, in the plan's
//     time: from the take step's start (its move from where the arm last
//     was) to the set step's end (its retreat). ArmFollower (src/
//     arm_follower.h) follows a TimedPath whose angles are the plan's
//     (PlanPlayer::At, the very function the verifier and the viewer play)
//     and whose speeds and accelerations are central differences of them
//     over kDifference; its lag compensation and model feedforward are on.
//     The track's servo is driven the same way here: planned position, plus
//     lag times planned speed, plus the force the model says the planned
//     accelerations of all seven axes need (the mass matrix's row of the
//     track, and gravity and bias forces), over its gain; and the follower
//     is given the track's planned acceleration (SetCarrier), which is where
//     most of joint 1's torque comes from;
//   - at the end of the take's work segment the pallet's weld is switched
//     off and Suction::Grip (src/suction.h) binds the module at its pose as
//     found; at the end of the set's work segment Suction::Release lets it
//     go, as the plan's own rule says things change (at the END of a work
//     segment);
//   - settle_s more at the set's retreat pose, then the module's pose on its
//     rails is taken.
//
// The figures, for every segment and every step of the two:
//   - the largest joint tracking error, measured minus planned, in mrad, and
//     the track's in mm;
//   - the largest Cartesian error against the plan of the module's frame
//     while it is held, and otherwise of the tool's working point: in mm and
//     degrees. The plan's is the same frame in the checker's model at the
//     planned configuration. A module is the same turned half round about
//     its normal (its shape and its four holes are symmetric), and the plan
//     takes some modules from the pallet that way round, so its error is
//     the smaller of the two, as is the set-down's yaw below;
//   - the least distance in physics between the module arm with its
//     carriage, tool and held part and everything else (the bay as built,
//     the base, the pallets, the stocks, the items and every other arm), as
//     the verifier measures it: InstantDistances of src/layout_plan.h on the
//     checker's own model (capsules turned into cylinders), with the arm at
//     its measured joints and track, and the module's geoms moved to where
//     the physics has the module, held or set. The same function over the
//     plan's own world at the same instants gives the plan's figure beside
//     it. Sampled every sample_s of plan time;
//   - the peak torque of each motor over its limit.
// And for the run: the module's pose on its two rails after release and
// settling, against its designed place (the checker's module of that
// index): offset in the rails' plane, across and along the tube, yaw about
// the rails' normal, and height. The rails are fixed where the bay puts
// them, so "from the rails as they lie" is from their designed place.
//
// The same run gives the same output on one machine, byte for byte: one
// thread, fixed steps, no clock.

#ifndef SRC_PHYSICS_RUN_H_
#define SRC_PHYSICS_RUN_H_

#include <array>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include <mujoco/mujoco.h>

#include "src/layout.h"
#include "src/layout_model.h"
#include "src/layout_plan.h"
#include "src/physics_record.h"

namespace cell::layout {

struct PhysicsOptions {
  // The module_take index whose take and set are run; -1: the take before
  // the set whose carry (the move that holds the module) the planner needed
  // the most collision queries to find, the hardest carry of the plan.
  int take = -1;
  // With rail >= 0, the module arm's rail_set of that rail instead (run
  // 074): the step alone, the rail held at the gripper by a weld from the
  // step's start, let go at the end of its work segment and settled on the
  // tube, with contacts against the tube, the holder, the base and the
  // rails already on it.
  int rail = -1;
  // With holes >= 0, the hole steps of that module of bay 0 instead (run
  // 081): every locate, pin and swage of its holes by the arm that locates
  // its first hole, end to end in the plan's time (they must follow one
  // another in that arm's steps), with the module set where module_at puts
  // it against its designed place (the record's take's set-down) and welded
  // there. Holes are sites: nothing touches anything.
  int holes = -1;
  SetDown module_at;
  double timestep = 0.0005;  // s
  double hold_s = 1.0;       // Before the plan's clock starts.
  double settle_s = 2.0;     // After the set's retreat.
  double sample_s = 0.01;    // Clearance and frame error, in plan time.
};

// Central differences of the plan's angles, for speed and acceleration.
inline constexpr double kDifference = 1e-3;  // s

// The figures of one segment (or, summed up, of a step).
struct PhysicsFigures {
  int step = 0;
  std::string kind;              // The segment's kind, or "step".
  double t0 = 0.0, t1 = 0.0;     // Plan time.
  double joint_error_mrad = 0.0;
  double track_error_mm = 0.0;
  double frame_error_mm = 0.0;
  double frame_error_deg = 0.0;
  bool frame_is_module = false;  // Else the tool's working point.
  double clearance_m = kSceneFar;
  std::string clearance_pair;
  double clearance_t = 0.0;
  double plan_clearance_m = kSceneFar;
  std::array<double, 7> torque_ratio{};  // Six joints, then the track.
  // The worst joint: its distance from the middle of its range over half
  // the range (1 at a limit).
  double joint_ratio = 0.0;
  // A hole step's work segments: the tool against its hole (src/
  // physics_record.h, the hole gate), the worst of the samples.
  double hole_across_mm = 0.0, hole_along_mm = 0.0, hole_tilt_deg = 0.0;
};

struct PhysicsResult {
  bool ok = false;
  std::string error;
  std::string layout, arm;
  int take = -1, module = -1;
  int rail = -1;                         // A rail set's rail, else -1.
  int holes = -1;                        // Hole steps' module, else -1.
  int take_step = 0, set_step = 0;       // A rail set has set_step only.
  std::vector<PhysicsFigures> segments;  // In time order.
  std::vector<PhysicsFigures> steps;     // The take, then the set.
  PhysicsFigures settle;                 // After the set's retreat.
  SetDown set_down;
  RailSetPose rail_pose;                 // A rail set's, unrounded.
  int rail_tube_contacts = 0;            // Its contacts with the tube at the end.
  double rail_speed_mm_s = 0.0;          // Its speed at the end.
  double grip_offset_mm = 0.0;           // Tool tip to glass at the grip.
  PhysicsRecord record;                  // The record of these figures.
  double one_bay_s = 0.0;                // The plan's bay_planned_s: bay 0.
};

class PhysicsRun {
 public:
  // Loads everything and puts the arm at the take's first pose. Returns
  // nullptr and sets *error on a fault.
  static std::unique_ptr<PhysicsRun> Create(const Layout& layout, const Plan& plan,
                                            const ModelPaths& paths,
                                            const PhysicsOptions& options,
                                            std::string* error);
  ~PhysicsRun();
  PhysicsRun(const PhysicsRun&) = delete;
  PhysicsRun& operator=(const PhysicsRun&) = delete;
  PhysicsRun(PhysicsRun&&) = delete;
  PhysicsRun& operator=(PhysicsRun&&) = delete;

  // The physics model and its state, for a viewer.
  const mjModel& model() const;
  mjData* data();
  // The plan time of the current state.
  double PlanTime() const;
  // One control tick and one physics step, with the measurements due.
  // False once the run has ended or failed.
  bool Step();
  bool Ended() const;
  // Runs to the end and returns the figures. Also after some Steps.
  PhysicsResult Finish();

 private:
  PhysicsRun();
  struct Impl;
  std::unique_ptr<Impl> impl_;
};

// The whole run, as //:run_physics does it, and its record.
// layout_sha256 and plan_sha256 are those of the files, for the record.
PhysicsResult RunPhysics(const Layout& layout, const Plan& plan,
                         const ModelPaths& paths, const PhysicsOptions& options,
                         const std::string& layout_sha256,
                         const std::string& plan_sha256);

// A step of the record from its figures, rounded as the record holds them,
// its times the plan's (src/physics_holes.cc).
PhysicsStep RecordedStep(const Plan& plan, const PhysicsFigures& f);

// The result of a run of hole steps: `segments` in time order widened into
// their steps, and its record of the hole steps by the hole gate; `holes`
// gives each hole step's module and hole by step number
// (src/physics_holes.cc).
PhysicsResult HoleResult(PhysicsResult out, const std::vector<PhysicsFigures>& segments,
                         const std::map<int, std::pair<int, int>>& holes, const Plan& plan,
                         double clearance_m);

// The figures as text, the same for the same result.
std::string PhysicsText(const PhysicsResult& result);
// The same for a rail set (src/physics_bay.cc) and for hole steps
// (src/physics_holes.cc).
std::string PhysicsRailText(const PhysicsResult& result);
std::string PhysicsHoleText(const PhysicsResult& result);
// The hole steps' table of a record, as PhysicsBayText ends with it.
std::string HoleTable(const PhysicsRecord& record);

// The module of the bay's last module_set (the module arm's), whose hole
// steps --bay 0 runs; -1, with *error set, on a fault.
int BayHoleModule(const Layout& layout, const ModelPaths& paths, std::string* error);

// The module_take indices of the bay (the checker's steps: bay 0 of the
// plan), in the bay's order. Empty, with *error set, on a fault.
std::vector<int> BayTakes(const Layout& layout, const ModelPaths& paths, std::string* error);

// The rails of the bay's rail_set steps of the arm that takes the modules
// (the module arm), in the bay's order. Empty when there are none.
std::vector<int> BayRails(const Layout& layout, const ModelPaths& paths, std::string* error);

// Several takes of one bay, each run as RunPhysics runs it (from the plan's
// state at the take's start, on its own), then the rail sets of `rails`
// the same way, then, with holes >= 0, the hole steps of module `holes`
// with the module where its take of this run left it, and their records joined as one (src/physics_record.h,
// JoinPhysicsRecords) whose command is `command`. src/physics_bay.cc.
struct PhysicsBayResult {
  bool ok = false;
  std::string error;
  std::vector<PhysicsResult> runs;  // One per take, in the order given.
  PhysicsRecord record;             // The joined record.
  double one_bay_s = 0.0;
};
PhysicsBayResult RunPhysicsTakes(const Layout& layout, const Plan& plan,
                                 const ModelPaths& paths, const PhysicsOptions& options,
                                 const std::vector<int>& takes, const std::vector<int>& rails,
                                 int holes, const std::string& command,
                                 const std::string& layout_sha256,
                                 const std::string& plan_sha256);

// Each run's text, then a table of the takes, one of the rail sets, and the
// share they count.
std::string PhysicsBayText(const PhysicsBayResult& result);

}  // namespace cell::layout

#endif  // SRC_PHYSICS_RUN_H_
