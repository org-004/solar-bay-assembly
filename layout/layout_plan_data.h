// A plan as data: what a planned bay holds, arm by arm and segment by
// segment, the figures it was made with, how its timings are computed from
// its paths, and its file. The planner (PlanLayout) makes such a Plan, the
// verifier and the player read one, and //layout:plan_layout writes it as
// rover_cell/plans/<name>.json; everything here is what those share, with nothing of
// planning or replay in it.
//
// A configuration (Config) of an arm is its six joints in radians and then
// its track's value in metres (0 for an arm without a track).
//
// The segments of an arm, in time order, each from t0 to t1, t1 of one being
// t0 of the next, the first starting at 0 and the last ending when the bay's
// time ends:
//   wait      the arm stands still at `path[0]`, which is its wait pose or
//             the retreat pose it last came to; `reason` says what it waits
//             for;
//   move      a planned move from path.front() to path.back(): the waypoints
//             found by RRT-Connect and shortening (arm/rrt.h), timed by
//             Trajectory::Plan (arm/path_timing.h) within the arm's limits,
//             then settle_s at rest at the end. It starts at the arm's wait
//             pose, a retreat pose or the tool-change pose and ends at the
//             approach pose of the step it leads to, at the tool-change pose,
//             or at the wait pose;
//   approach  the straight move of the tool's working point from the
//             approach pose to the work pose: `path` holds the checker's
//             samples of the leg, far pose first, work pose last;
//   work      the arm stands at the work pose (or the tool-change pose) for
//             the layout's process time (or tool_change_s);
//   retreat   the straight move from the work pose to the retreat pose:
//             `path` holds the leg's samples, work pose first.
// Two steps of one arm that follow each other at the same work pose (locate
// and pin at one hole) have no retreat, move or approach between them.
// Parking: after its last step of phase "rails" an arm that follows another
// (bolts, pins) and has steps in a later phase moves to its wait pose as
// soon as that step has ended. The move belongs to the arm's next step,
// which is then preceded by two moves, retreat -> wait and wait -> its goal
// (for the arms of these layouts, the tool-change pose), with the arm's
// wait segment between them. The module arm does not park. After the last
// tool change of the bay, which puts the arm's first tool back, the arm
// moves from the tool-change pose to its wait pose: that step's segments
// are move, work, move.
//
// What an arm has and holds. `tool` is on the flange during the whole
// segment and `held` is in it during the whole segment. Things change only
// at the END of a work segment: at a take the part leaves its pallet or
// stock and is held from then on; at a set the part is let go and lies in
// the bay from then on; at a tool change the other tool is on the flange
// from then on.

#ifndef LAYOUT_LAYOUT_PLAN_DATA_H_
#define LAYOUT_LAYOUT_PLAN_DATA_H_

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

#include <Eigen/Core>

#include "core/joint_move.h"
#include "layout/layout_scene.h"
#include "layout/layout_sha256.h"  // Sha256OfFile, for the plan file's layout_sha256

namespace cell::layout {

// Six joints (rad), then the track's value (m).
using Config = std::array<double, 7>;

// The figures a plan was made with. All but the margins are ours.
struct PlanFigures {
  double clearance_m = 0.010;        // The checker's, for this layout.
  double joint_margin_deg = 5.0;     // The checker's, for this layout.
  // Moves are planned, and the schedule's arms are held apart, at
  // clearance_m + plan_pad_m, because the schedule is sampled between the
  // planner's checked points and a shortened path runs along its obstacles
  // at exactly the clearance it was planned with (ours). The verifier keeps
  // clearance_m.
  double plan_pad_m = 0.003;
  double to_full_speed_s = 0.3;      // A joint reaches its datasheet speed in this.
  double jerk_rise_s = 0.1;          // Jerk builds the acceleration in this.
  double settle_s = 0.3;             // At rest after a planned move.
  double leg_speed = 0.25;           // m/s of the working point on a leg.
  double leg_accel = 1.0;            // m/s^2 of the working point on a leg.
  // A retreat's (a leg out of contact into free air): the layout's
  // retreat_legs (layout/layout.h) when it has them, else leg_speed and
  // leg_accel. A plan file names them only when they differ from those.
  double retreat_speed = 0.25;
  double retreat_accel = 1.0;
  double max_deviation = 0.002;      // rad, Trajectory::Plan's blend limit (a move's own: Segment::rounding).
  double edge_resolution = 0.010;    // m of weighted motion between checked points.
  int shorten_tries = 200;
  int path_tries = 1;                // The layout's path_tries (layout/layout.h), else 1.
  std::vector<int> budgets = {5000, 40000, 160000};  // RRT iterations, in turn.
  std::uint32_t seed = 1;            // Every move's seed is drawn from this.
  double sample_s = 0.05;            // The schedule is checked this often.
};

// How one arm moves: its limits for Trajectory::Plan and its weights for the
// planner's distance (metres a point of the arm can move for one radian of
// each joint; 1 for the track). Seven entries each, as a Config.
struct ArmMotion {
  JointLimits limits;                // velocity, acceleration, jerk.
  Eigen::VectorXd weights;
  Eigen::VectorXd lower, upper;      // Where a planner may put the arm.
};
// From the catalogue's datasheet speeds, the layout's track and the figures.
ArmMotion MotionOf(const LayoutScene& scene, int arm, const PlanFigures& f);

struct Segment {
  std::string kind;        // "wait", "move", "approach", "work", "retreat".
  int step = 0;            // The BayStep::number it belongs to; a wait, the step it waits for.
  double t0 = 0.0, t1 = 0.0;
  std::string tool;        // On the flange during the segment ("" bare).
  std::string held;        // "module", "rail", "pin magazine" or "".
  std::vector<Config> path;  // See the opening comment for each kind.
  // A move only.
  std::string from, to;    // "wait", "tools", "<item> retreat", "<item> approach".
  bool found = false;
  int budget = 0;          // The budget that found it; 0: the straight line was free.
  std::int64_t queries = 0;  // Collision queries spent on it.
  double planned_s = 0.0;  // Its duration without the settle.
  double model_s = 0.0;    // The time model's figure for the same two poses.
  std::uint32_t seed = 0;
  Built built;             // The bay it was planned in.
  // A move's or a leg's own fraction of the arm's limits (velocity x s,
  // acceleration x s^2, jerk x s^3; SegmentMotion; a leg's law takes them,
  // LegDuration), in (0, 1]: an arm with move_torque_limit
  // (layout/layout_parts.h) times each move and leg at the largest that keeps
  // its motors within that fraction of their limits (run 187). 1 otherwise;
  // the plan file names it only when it is not 1.
  double speed_scale = 1.0;
  // A move of an arm with move_time_optimal (layout/layout_parts.h, task
  // 240): its path speed at each of its trajectory's knots (SegmentTrajectory,
  // layout/layout_player.h); empty otherwise, and then not in the plan file.
  // A leg of an arm with leg_time_optimal (task 268) that is quicker so: the
  // speed of its fraction s (1/s) at s = k / kLegToppIntervals (LegToppFraction).
  std::vector<double> path_speed;
  // A move of a layout with "move_rounding" (layout/layout_rounding.h): its
  // corners are rounded within this many radians of its waypoints' polyline,
  // in place of the figures' max_deviation, and the rounded path is free by
  // R16's test as its edges are. 0: the figures'; the plan file names it only
  // when it is not 0.
  double rounding = 0.0;
  // A wait only.
  std::string reason;
};

// The same paths played slower: velocity x s, acceleration x s^2, jerk x s^3.
ArmMotion ScaledMotion(const ArmMotion& motion, double s);
// The arm's motion for one segment: a move's or a leg's own speed_scale applied.
ArmMotion SegmentMotion(const ArmMotion& motion, const Segment& segment);

struct ArmPlan {
  std::string name;
  std::vector<Segment> segments;
};

struct BayEvent {
  std::string kind;        // "tube_in", "clamp", "transfer", "release", "bay_out".
  int step = 0;
  double t0 = 0.0, t1 = 0.0;
  int bay = 0;             // Which of the plan's bays (layout/layout_bays.h).
  int from_stage = 0, to_stage = 0;  // A transfer's, counted from 1.
};

// When a step of the bay starts (its move, or its approach or work where it
// has no move) and ends (its retreat, or its work where it has none).
struct StepTime {
  int number = 0;
  std::string what;
  std::string arm;
  double start = 0.0, end = 0.0;
  int bay = 0;
};

struct PhaseTime {
  std::string name;        // "tube in", "clamp", "rails", "modules", "end", "transfer".
  double planned_s = 0.0;
  double model_s = 0.0;
  int bay = 0;             // One set of phases for each bay.
};

struct Plan {
  std::string layout;          // The layout's name.
  std::string layout_sha256;   // Of the layout's file as it was planned.
  PlanFigures figures;
  std::vector<ArmPlan> arms;   // In the layout's order.
  std::vector<BayEvent> events;  // Bay by bay.
  std::vector<StepTime> steps; // Every step of each bay, in the steps' order.
  std::vector<PhaseTime> phases;
  int bays = 1;                // Bays planned back to back (layout/layout_bays.h).
  // A mixed run (run 206): each bay's count of modules, bay by bay; empty
  // when every bay is the layout's. The bays of another count than the
  // layout's are its twin's (`twin`, e.g. <layout>_m8; one cell).
  std::vector<int> bay_modules;
  std::string twin, twin_sha256;
  double bay_planned_s = 0.0;  // Bay 0, from its tube_in to its bay_out.
  double bay_model_s = 0.0;
  bool complete = false;       // Every move found and the schedule exists.
};

// ----------------------------------------------------------------- motion
// (layout/layout_replay.cc)

// The figures with a move's own rounding (Segment::rounding) as their
// max_deviation; the figures themselves when it is 0.
inline PlanFigures RoundedFigures(PlanFigures f, double rounding) {
  if (rounding > 0.0) f.max_deviation = rounding;
  return f;
}

// How long a planned move takes without its settle (and at time scale 1): Trajectory::Plan's duration through the waypoints; negative if the path cannot be timed.
double MoveDuration(const std::vector<Config>& path, const ArmMotion& motion,
                    const PlanFigures& f);
// The index of the quickest of `paths` by MoveDuration (path_tries), the first of equals; -1: none.
int QuickestPath(const std::vector<std::vector<Config>>& paths, const ArmMotion& motion, const PlanFigures& f);
// How long a leg takes. The arm runs through the leg's samples by straight
// joint-space pieces, at the fraction s(u) = 3u^2 - 2u^3 of the path's
// joint-space length, u = (t - t0) / T. T is the largest of
// 1.5 * length_m / leg_speed (the working point's peak speed is leg_speed;
// `length_m` is the rule's distance of the leg), sqrt(6 * length_m /
// leg_accel) (its peak acceleration is leg_accel) and what keeps every joint
// within its speed and its acceleration (the moves' limits, ArmMotion; run
// 193) on every piece. A leg of zero length takes 0.
double LegDuration(const std::vector<Config>& path, double length_m,
                   const ArmMotion& motion, const PlanFigures& f);
// The same with retreat_speed and retreat_accel in place of leg_speed and
// leg_accel: the duration of a retreat.
double RetreatDuration(const std::vector<Config>& path, double length_m,
                       const ArmMotion& motion, const PlanFigures& f);
// A leg timed time-optimally (task 268, Segment::path_speed on an approach
// or a retreat, layout/layout_topp.h, LegToppTime): its fraction s of the
// path's joint-space length (as the law's) has the speed path_speed[k] at
// s = k / kLegToppIntervals and a constant acceleration between knots.
inline constexpr int kLegToppIntervals = 64;
// Its duration: the sum of 2 ds / (v_k + v_k+1); negative when the speeds
// are not kLegToppIntervals + 1 or an interval cannot be passed.
double LegToppDuration(const std::vector<double>& path_speed);
// Its fraction at time tau from its start, clamped to [0, 1].
double LegToppFraction(const std::vector<double>& path_speed, double tau);
// A leg segment's duration as the plan plays it: LegToppDuration of its path
// speeds, or else its law (LegDuration; RetreatDuration with `retreat`) at
// its speed_scale (SegmentMotion).
double LegSegmentDuration(const Segment& segment, double length_m, bool retreat,
                          const ArmMotion& motion, const PlanFigures& f);
// What is wrong with a leg's path speeds (task 268), "" if nothing or it has
// none: the arm has leg_time_optimal (`field`), its speed_scale is 1, and its
// working point (length_m times the fraction) keeps the leg's speed and
// acceleration caps (the plan's figures) within 1e-3 of them at every knot.
std::string LegToppFault(const Segment& segment, double length_m, bool retreat, bool field,
                         const PlanFigures& f);
// A move segment's duration without the settle: MoveDuration at its speed_scale,
// or its time-optimal timing's (Segment::path_speed; SegmentTrajectory, layout/layout_player.h).
double SegmentMoveDuration(const Segment& segment, const ArmMotion& motion, const PlanFigures& f);
// Where the arm is at time t of a segment (t0 <= t <= t1; clamped).
Config ConfigAt(const Segment& segment, const ArmMotion& motion,
                const PlanFigures& f, double t);

// ------------------------------------------------------------- plan file
// (layout/layout_plan_file.cc)

// The plan as text, the same for the same plan on one machine, and back.
std::string PlanToJson(const Plan& plan);
std::optional<Plan> PlanFromJson(const std::string& text, std::string* error);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLAN_DATA_H_
