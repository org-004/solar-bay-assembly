// The player of a plan: where everything is at an instant, and the distances
// there. Split out of layout/layout_plan.h (run 214) so that what only plays
// a plan (layout/layout_critical.h, the physics run, the viewer's playback)
// depends on //layout:layout_player and not on the planner or the verifier
// (layout/layout_plan.h, which includes this). Sources: layout/layout_player.cc
// (the player) and layout/layout_measure.cc (InstantDistances).

#ifndef LAYOUT_LAYOUT_PLAYER_H_
#define LAYOUT_LAYOUT_PLAYER_H_

#include <array>
#include <cstdint>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "arm/path_timing.h"
#include "core/joint_move.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan_data.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// ----------------------------------------------------------------- replay
// (layout/layout_player.cc, layout/layout_measure.cc)

// A move segment's trajectory as the plan plays it: Trajectory::Plan through
// its path with the arm's motion at its speed_scale and, for a time-optimal
// move (Segment::path_speed, task 240), that path at its path speeds on the
// knots Trajectory::Knots(kToppLineStep, kToppBlendIntervals) gives.
// Nothing if it cannot be timed or the speeds do not fit the knots.
inline constexpr double kToppLineStep = 0.004;  // rad (m on the track)
inline constexpr int kToppBlendIntervals = 16;
std::optional<Trajectory> SegmentTrajectory(const Segment& segment, const ArmMotion& motion,
                                            const PlanFigures& f);

// Where one arm is at an instant.
struct ArmAt {
  Config config{};
  std::string tool, held;
  int segment = -1;  // Index into its segments.
  std::string kind;  // The segment's kind.
  int step = 0;
};

// The cell at an instant of a plan.
struct WorldAt {
  double t = 0.0;
  std::vector<ArmAt> arms;  // In the layout's order.
  bool tube = false;        // A tube lies in the holder or is on its way.
  // The offset of the tube (coming in) or of the bay (going out) from its
  // place in the holder; zero when it lies in the holder.
  Eigen::Vector3d way_offset = Eigen::Vector3d::Zero();
  std::string event;  // A BayEvent's kind or "".
  // Staged work: the stage (0-based) and the offset of the tube and the bay
  // from the first stage's place, through a transfer on its way.
  int stage = 0;
  Eigen::Vector3d stage_offset = Eigen::Vector3d::Zero();
  // On "rover_lane": the rover's offset from its place at the first stage,
  // stages and ways in (it holds the tube and the bay, drives back empty
  // between bays: layout/layout_bays.h, RoverOffsetInTubeIn).
  Eigen::Vector3d rover_offset = Eigen::Vector3d::Zero();
  // The bay in the holder or going out: the first whose bay_out has not
  // ended (the last once all are out). What follows is that bay's; the
  // pallet counts on over the bays.
  int bay = 0;
  std::vector<int> rails;         // On the tube.
  std::vector<int> modules;       // On their rails.
  std::vector<int> pallet_taken;  // module_take points already taken (held or set).
  int magazines_taken = 0;
};

// The bays of a plan, each with its layout and the checker's report of it
// (layout/layout_bays.cc): every bay of one layout (SameBays), or, in a
// mixed run (run 206), each bay of the layout of its count, a layout and
// its twin of one cell (rover_cell/bay_count/). Step n of bay b is numbered
// n + b * stride in the plan; stride is the most steps of a bay, so a plan
// of one layout is numbered as it always was. Bay b takes the pallet points
// from taken[b] on: the modules the bays before took, or 0 when fewer are
// left than the bay takes (a full set of pallets comes in between the bays;
// its exchange is not planned). The pointers are the caller's.
struct BayRun {
  std::vector<const Layout*> layouts;
  std::vector<const CheckReport*> reports;
  std::vector<int> taken;
  int stride = 0;
  int Bays() const { return static_cast<int>(reports.size()); }
};
BayRun SameBays(const Layout& layout, const CheckReport& report, int bays);
// One bay of each layout in turn, with its report (layouts[b], reports[b]).
BayRun BaysOf(const std::vector<const Layout*>& layouts,
              const std::vector<const CheckReport*>& reports);

// Plays a plan: where everything is at an instant.
class PlanPlayer {
 public:
  // The report is the checker's for the layout (its steps and points, of
  // one bay); a plan of several bays is played with StepsOfBays.
  PlanPlayer(const LayoutScene& scene, const CheckReport& report, const Plan& plan);
  // A plan of the bays of `run` (a mixed run), in `scene` (a scene of one
  // of its layouts: the arms are one cell's).
  PlanPlayer(const LayoutScene& scene, const BayRun& run, const Plan& plan);
  double duration() const;
  // A step of the plan by its number in the plan, nullptr if none.
  const BayStep* Step(int number) const;
  WorldAt At(double t) const;
  // At(t) with the bay in the holder taken to be `bay` when the layout is a
  // line whose rovers come back to back (layout/layout_line.h): two bays are
  // in the lane at once; elsewhere, or with bay < 0, At(t).
  WorldAt At(double t, int bay) const;
  // Arm i of At(t), the same, without the rest of the world (the bay, its
  // parts, the rover): for a caller that follows one arm at every tick
  // (SmoothReference, task 473).
  ArmAt ArmAtTime(double t, int i) const;
  // Puts every arm's pose of `w` into the data (no kinematics).
  void SetPoses(const WorldAt& w, mjData* d) const;
  // The bay as built at the instant, for LayoutScene::Obstacles.
  Built BuiltAt(const WorldAt& w) const;
  const Plan& plan() const { return plan_; }

 private:
  const LayoutScene& scene_;
  const Plan& plan_;
  std::vector<ArmMotion> motions_;
  // What the constructor works out once: one trajectory per move, the
  // instants at which parts are taken and set, the steps by number. Never
  // changed after construction, so several threads may play one player.
  struct Cache;
  std::shared_ptr<const Cache> cache_;
};

// One measured distance at an instant.
struct Closest {
  double distance = kSceneFar;
  double t = 0.0;
  int step = 0;
  std::string arm;         // The arm whose moving set it is.
  std::string a, b;        // The two things (geom names).
  std::string other_arm;   // Set when b belongs to another arm.
  bool by_design = false;  // A pair near by design at that work point.
  // A pair in a working zone (layout/layout_parts.h, Margins): held to
  // work_clearance_m, and `distance` is its own.
  bool zone = false;
  // A pair of a fastener at its work point and the part coming down onto it
  // (fasten_at_seat, layout/layout_seat.h; task 476: counted on its own).
  bool seat = false;
};

// The least distances of the cell at one instant: for every arm against the
// bay, the base, the holder, the pallets, the stocks and the items as they
// are at the instant, and for every pair of arms, each arm with its
// carriage, the tool on its flange, its waiting tools and what it holds.
// Pairs that touch by design are not measured; pairs near by design at the
// arm's work point are returned with by_design set. `adjust`, when given, is
// called after the poses of `w` are set and their kinematics done, before
// anything is measured: a run in physics (physics/physics_run.h) moves the
// geoms of a part to where the physics has it there, so that what it
// measures is measured as the verifier measures.
std::vector<Closest> InstantDistances(const LayoutScene& scene, const CheckReport& report,
                                      const PlanPlayer& player, const WorldAt& w, mjData* d,
                                      const std::function<void(mjData*)>& adjust = {});

// InstantDistances at many instants of one plan (run 252): keeps the moving
// sets and the obstacle lists from one call to the next while nothing they
// depend on changes, as the schedule's samples do, so a walk over many
// instants (layout/layout_critical.cc) does not rebuild them at each.
// Measures what InstantDistances does. `scene` and `player` outlive it.
// `exact` (task 473, physics): each call gives exactly InstantDistances' result
// at the same arguments, byte for byte (its queries start afresh at every
// call; the lists are kept only while all they are made of is the same).
class InstantMeasurer {
 public:
  InstantMeasurer(const LayoutScene& scene, const PlanPlayer& player, bool exact = false);
  ~InstantMeasurer();
  InstantMeasurer(const InstantMeasurer&) = delete;
  InstantMeasurer& operator=(const InstantMeasurer&) = delete;
  std::vector<Closest> Measure(const WorldAt& w, mjData* d,
                               const std::function<void(mjData*)>& adjust = {});

 private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

struct VerifyOptions {
  bool edges = true;               // Every edge of every move, by R16's test.
  bool schedule = true;            // R21 and R22 along the schedule.
  double tolerance_m = 1e-4;       // On distances, for another platform.
  double pose_tolerance_m = 5e-4;  // On a pose's working point.
  double pose_tolerance_deg = 0.2;
  double time_tolerance_s = 1e-3;
  int keep = 20;  // How many least distances to keep.
  // The schedule's samples are taken from from_s to to_s only (to_s < 0:
  // to the end), for a test that looks at one stretch of time.
  double from_s = 0.0, to_s = -1.0;
  // The clearance probe (//:clearance_dips, docs/layout.md): the schedule is
  // sampled every sample_s instead of the plan's figure (0: the plan's), and
  // on_sample, when set, is given every sample's instant and every distance
  // measured there, those near by design included.
  double sample_s = 0.0;
  std::function<void(double, const std::vector<Closest>&)> on_sample;
};

struct VerifyReport {
  bool ok = false;
  std::vector<std::string> faults;  // Each says what, where and when.
  // Least distances over the whole schedule between things not near by
  // design, tightest first, one for each pair of things (when least); `keep` of them.
  std::vector<Closest> least;
  // The least distance of each pair of arms.
  std::vector<Closest> arm_pairs;
  double least_clearance_m = kSceneFar, least_arm_to_arm_m = kSceneFar;  // least.front().distance.
  // first_rail_early or ways_when_clear (layout/layout_ways.h, WaysFaults):
  // the tightest held rail and arm on its way back through a way, in words.
  std::string ways_least;
  // For a layout with margins.work_clearance_m (C16), `least` holds the
  // pairs outside working zones only, and these the pairs inside them, held
  // to work_clearance_m; without it these stay empty and at kSceneFar.
  std::vector<Closest> least_zone;
  double least_work_clearance_m = kSceneFar;  // least_zone.front().distance.
  // The least joint margins over the schedule: degrees from a datasheet
  // limit, with the arm, the joint, the step and the time; five of them.
  struct JointMargin {
    double margin_deg = 0.0;
    std::string arm, joint;
    int step = 0;
    double t = 0.0;
  };
  std::vector<JointMargin> joint_margins;
  double least_joint_margin_deg = 0.0;
  int waits = 0;
  double wait_s = 0.0;
  std::int64_t queries = 0;
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLAYER_H_
