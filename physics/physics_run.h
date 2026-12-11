// One module's cycle of a layout's committed plan, run in physics.
//
// The plan (layout/layout_plan.h) is kinematic: every pose of every arm at every
// instant, checked for clearance, but never driven. PhysicsRun drives the
// module arm of one module's take and set through the plan's own timing in
// MuJoCo, with its real masses and position servos, and measures how closely
// it follows and how near it comes to everything else.
//
// The model. LoadLayoutModel in the physics state (layout/layout_model.h,
// Physics): the module arm keeps models/arm.xml's six position servos, its
// track gets a servo, and the module it is about to take is a free body of
// 32.4 kg, held on its pallet by a weld until the grip, the weld anchored at
// the module's own origin (task 438: at the model's default, the world's
// origin, the module sank 0.4-0.8 mm about it before the grip). The bay is built as
// the plan has it when the take starts (rails, and the modules set before,
// as far as the builder's contiguous count draws them; they only show).
// Only the carried module touches anything: its geoms against the two rails
// it is set on, with the contact settings of bay/locate_physics_test.cc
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
//     (PlanPlayer::At, the very function the verifier and the viewer play;
//     on an approach or a retreat the same waypoints at the same instants
//     through a cubic spline since task 228, layout/layout_leg_spline.h,
//     SmoothReference) and whose speeds and accelerations are central differences of them
//     over kDifference; its lag compensation and model feedforward are on.
//     The track's servo is driven the same way here: planned position, plus
//     lag times planned speed, plus the force the model says the planned
//     accelerations of all seven axes need (the mass matrix's row of the
//     track, and gravity and bias forces), over its gain; and the follower
//     is given the track's planned acceleration (SetCarrier), which is where
//     most of joint 1's torque comes from;
//   - at the end of the take's work segment the pallet's weld is switched
//     off and Suction::Grip (arm/suction.h) binds the module at its pose as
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
//     the verifier measures it: InstantDistances of layout/layout_player.h on the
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
// Stages (run 204). The model is built from the layout of the steps' stage
// (LayoutOfStage: the tube, the bay built so far and the rover at that
// stage's place); the checker's scene is the first stage's with the tube and
// bay moved by the stage's offset, which the figures follow. A rail set runs
// from its rail's take by the same arm: the free rail rests where it will be
// set until the end of the take's work, when it is put at the gripper as the
// plan holds it and welded there. Each step's record holds the peak torque of
// each motor over its limit and its spans (physics/physics_record.h).
//
// The same run gives the same output on one machine, byte for byte: one
// thread, fixed steps, no clock.

#ifndef PHYSICS_PHYSICS_RUN_H_
#define PHYSICS_PHYSICS_RUN_H_

#include <array>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"
#include "physics/physics_record.h"

namespace cell::layout {

struct PhysicsOptions {
  // The module_take index whose take and set are run; -1: the take before
  // the set whose carry (the move that holds the module) the planner needed
  // the most collision queries to find, the hardest carry of the plan's
  // first stage (the model's tube is at its place).
  int take = -1;
  // With rail >= 0, the module arm's rail_set of that rail instead (run
  // 074): the step alone, the rail held at the gripper by a weld from the
  // step's start, let go at the end of its work segment and settled on the
  // tube, with contacts against the tube, the holder, the base and the
  // rails already on it.
  int rail = -1;
  double timestep = 0.0005;  // s
  double hold_s = 1.0;       // Before the plan's clock starts.
  double settle_s = 2.0;     // After the set's retreat.
  double sample_s = 0.01;    // Clearance and frame error, in plan time.
  // A disturbed world (physics/fault_count.h, task 410); zero, the default,
  // is the world as planned and changes nothing. The carried module (and a
  // pair's second) turned about its centre where it stands on its pallet,
  // first by module_lean (rad) about its own long side (its x), then by
  // pallet_tilt (a rotation vector in the world frame, rad), and held there
  // until its grip. arm_tilt: the physics arm's base turned by this rotation
  // vector (world frame, rad) about the tool's working point at the run's
  // release, where the arm's look holds the work's place.
  // A pair near by design (a set part on what it is set on) into each other
  // by less than this is resting on it; at least the harness's 1 um. The
  // fault count gives the contact's own softness (its solimp width, 0.5 mm):
  // a part set a little tilted presses into its seat by microns.
  double touch_m = 0.0;
  double module_lean = 0.0;
  std::array<double, 3> pallet_tilt{};
  std::array<double, 3> arm_tilt{};
  // Wind and the suction grip (task 419, physics/physics_wind.cc); zero, the
  // default, changes nothing. A steady gust of wind_mps at the module's
  // height, blowing horizontally towards wind_azimuth (rad, from the world's
  // +x towards +y), pushes every module the run holds, from its grip, and the
  // run's modules once released, to the run's end, with a force normal to the
  // glass of q A (wind_cn sin(a) + c (1 - |sin a|)), where a is the wind's
  // angle to the glass, c is wind_cn_down (> 0) or -wind_cn_up by the sign of
  // wind_flat_sign, and q the gust's dynamic pressure; it acts at
  // wind_cp_chord of the module's chord along the wind from its centre,
  // towards the windward edge, scaled by (1 - |sin a|) (EN 1991-1-4's d/4 on a
  // flat plate, none broadside), as xfrc_applied.
  double wind_mps = 0.0;
  double wind_azimuth = 0.0;
  double wind_flat_sign = 1.0;
  double wind_cn = 1.2;
  double wind_cn_down = 0.65;
  double wind_cn_up = 0.85;
  double wind_cp_chord = 0.25;
  double air_density = 1.20;  // kg/m3
  // The grip's cups on each held module's glass (x along its long side, y
  // along its short side, about the weld's anchor, m); none: no grip figures.
  // Every tick a module is held, the weld's wrench on it is taken to the
  // anchor and shared over the cups (a plane's pull: the pull and the peel
  // moments), and the friction the shear and the twist need over the cups'
  // force less their pull is kept (PhysicsTake::grip).
  std::vector<std::array<double, 2>> cups;
  double cup_force_n = 0.0;  // Each cup's holding force at the vacuum.
  double grip_window_s = 0.02;  // The loads are averaged over this (the cups' bellows).
  // Task 471: the friction the cups need is the exact limit of a rigid plate
  // on its cups (physics/grip_limit.h), each cup holding its force less its
  // own pull. grip_support 1: the cups alone. 2: hooks under the module's long-side
  // frame flange (two a side, clear of the rails) carry the force across the
  // long side and the twist while the module is carried or waits (segments
  // "move" and "wait"); they are open on the take, its retreat and the set's
  // approach and work, where the cups hold alone.
  int grip_support = 1;
  // A rail set's rail as the station holds it against its tube's hole (task
  // 428, physics/rail_hold.h): at its release, turned by rail_round (rad)
  // about the tube's axis (+ carries its top towards the rail's designed +x)
  // and shifted by rail_along_m along it, from its designed place; held so
  // in the gripper from the grip (the arm's change of posture is left out,
  // as for every look's correction). Zero changes nothing.
  double rail_round = 0.0;
  double rail_along_m = 0.0;
  // A rail set's rail held where the gripper lets it go, by its strap,
  // tightened while the arm held it (a line's rails_held, task 428): it does
  // not settle on the tube, which physics has as a ring of boxes with no tab
  // in a hole and no strap (a free rail rocks 0.1-0.3 deg on it). False, the
  // default: let go free, as run_physics records it.
  bool strap_holds_rail = false;
};

// The wind's force on a module whose frame is (p, r), as a run puts it on
// every module it holds or has let go (wind_*, above), and its moment about
// `com` (task 454: the tacked stage, physics/physics_tack.h, puts it the same way).
void ModuleWind(const PhysicsOptions& options, const Eigen::Vector3d& p, const Eigen::Matrix3d& r,
                const Eigen::Vector3d& com, Eigen::Vector3d* force, Eigen::Vector3d* torque);

// Held while a physics model is loaded: runs on several threads load one at
// a time (physics/fault_count.h).
std::mutex& LoadMutex();

// After a run turns its geoms' contype and conaffinity off (all but the
// carried part and what it may touch): each body's, which MuJoCo's broadphase
// reads (mj_setConst made them the OR of the compiled geoms'), made the OR of
// its geoms' again (task 473). A body none of whose geoms can collide then
// leaves the sweep and prune instead of entering it every tick to have all its
// pairs dropped by the geoms' own bits; the contacts are the same, in the same
// order, so the run is the same byte for byte. Margins are left as compiled.
void RefreshBodyContacts(mjModel* m);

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
  // Task 476: the pairs of a fastener waiting at its work point and the part
  // coming down onto it (fasten_at_seat; Closest::seat), each against
  // work_clearance_m: a zone pair's own distance, any other less the zone's
  // relief. kSceneFar where there is none. In clearance_m too, as ever.
  double seat_clearance_m = kSceneFar;
  std::string seat_pair;
  std::array<double, 7> torque_ratio{};  // Six joints, then the track.
};

// With SBA_SEGMENT_TORQUE set to a file, each segment's peak torque_ratio is
// appended to it as a JSON line {"arm", "step", "kind", "t0", "ratio"} (task
// 268: a leg's own physics excess over its inverse dynamics, beside
// torque_steps --segments; docs/rover-cell-v43-legs/). Nothing without it.
void AppendSegmentTorque(const std::string& arm, const PhysicsFigures& f);

// Task 476: the seat's pairs of `arm` among `all` (Closest::seat) into
// f->seat_clearance_m and seat_pair, the least kept; a pair near by design
// only when into each other by more than touch_m.
void SeatFigures(const std::vector<Closest>& all, const std::string& arm, double relief, double touch_m,
                 PhysicsFigures* f);

struct PhysicsResult {
  bool ok = false;
  std::string error;
  std::string layout, arm;
  int take = -1, module = -1;
  int rail = -1;                         // A rail set's rail, else -1.
  int take_step = 0, set_step = 0;       // A rail set has set_step only.
  std::vector<PhysicsFigures> segments;  // In time order.
  std::vector<PhysicsFigures> steps;     // The take, then the set.
  PhysicsFigures settle;                 // After the set's retreat.
  SetDown set_down;
  RailSetPose rail_pose;                 // A rail set's, unrounded.
  int rail_tube_contacts = 0;            // Its contacts with the tube at the end.
  double rail_speed_mm_s = 0.0;          // Its speed at the end.
  double grip_offset_mm = 0.0;           // Tool tip to glass at the grip.
  // A pair gripper's second module (run 369, physics/physics_pair.cc): its
  // module, its module_take, its set-down and its frame's grip; -1 without.
  int pair_module = -1, pair_take = -1;
  SetDown pair_set_down;
  double pair_grip_offset_mm = 0.0;
  PhysicsRecord record;                  // The record of these figures.
  double one_bay_s = 0.0;                // The plan's bay_planned_s: bay 0.
};

// The checker's world of one layout: its report and the scene built from it.
// Loaded once per invocation and shared, read only, by every PhysicsRun of a
// bay and by BayTakes and BayRails (the checker takes minutes on a rover layout).
struct PhysicsWorld {
  CheckReport report;
  std::unique_ptr<LayoutScene> scene;
};
// Runs CheckLayout once and loads the scene. nullptr, with *error set, on a fault.
std::unique_ptr<PhysicsWorld> LoadPhysicsWorld(const Layout& layout, const ModelPaths& paths,
                                               std::string* error);

class PhysicsRun {
 public:
  // Puts the arm at the take's first pose. `world` is the layout's
  // (LoadPhysicsWorld) and must outlive the run. Returns nullptr and sets
  // *error on a fault.
  static std::unique_ptr<PhysicsRun> Create(const Layout& layout, const Plan& plan,
                                            const PhysicsWorld& world,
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

// The whole run, as //physics:run_physics does it, and its record.
// layout_sha256 and plan_sha256 are those of the files, for the record.
PhysicsResult RunPhysics(const Layout& layout, const Plan& plan,
                         const PhysicsWorld& world, const ModelPaths& paths, const PhysicsOptions& options,
                         const std::string& layout_sha256,
                         const std::string& plan_sha256);

// The figures as text, the same for the same result.
std::string PhysicsText(const PhysicsResult& result);
// The same for a rail set (physics/physics_bay.cc).
std::string PhysicsRailText(const PhysicsResult& result);

// The module_take indices of the bay (the checker's steps: bay 0 of the
// plan), in the bay's order. Empty, with *error set, on a fault.
std::vector<int> BayTakes(const CheckReport& report, std::string* error);

// The rails of the bay's rail_set steps of the arm that takes the modules
// (the module arm), in the bay's order; when that arm sets none, of the arms
// that do (run 187: rover_cell_v6's module_arm). Empty when there are none.
std::vector<int> BayRails(const CheckReport& report, std::string* error);

// Several takes of one bay, each run as RunPhysics runs it (from the plan's
// state at the take's start, on its own; a pair gripper's frame 2 take with
// its pair's first, physics/physics_pair.cc), then the rail sets of `rails`
// the same way, and their records joined as one (physics/physics_record.h,
// JoinPhysicsRecords) whose command is `command`. physics/physics_bay.cc.
struct PhysicsBayResult {
  bool ok = false;
  std::string error;
  std::vector<PhysicsResult> runs;  // One per take, in the order given.
  PhysicsRecord record;             // The joined record.
  double one_bay_s = 0.0;
};
PhysicsBayResult RunPhysicsTakes(const Layout& layout, const Plan& plan,
                                 const PhysicsWorld& world, const ModelPaths& paths, const PhysicsOptions& options,
                                 const std::vector<int>& takes, const std::vector<int>& rails,
                                 const std::string& command,
                                 const std::string& layout_sha256,
                                 const std::string& plan_sha256);

// Each run's text, then a table of the takes, one of the rail sets, and the
// share they count.
std::string PhysicsBayText(const PhysicsBayResult& result);

}  // namespace cell::layout

#endif  // PHYSICS_PHYSICS_RUN_H_
