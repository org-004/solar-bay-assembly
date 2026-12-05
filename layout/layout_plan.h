// One whole bay of a layout as planned motion: every move of every arm
// planned free of collision, all arms on one clock, and the test of both.
//
// PlanLayout takes a layout that passes the checker (layout/layout_check.h),
// plans every move of every arm for one bay (or several back to back, as
// below) in the order of the bay's steps, times it, and schedules the arms
// so that they work at the same time without meeting. The result is a Plan: for every arm a row of segments
// that covers the bay's time without a gap. //layout:plan_layout prints it and
// writes it as rover_cell/plans/<name>.json; VerifyPlan checks a plan without planning
// anything, and //layout:plan_replay_test runs it on the committed plan of the
// chosen layout; PlanPlayer says where everything is at an instant, for the
// verifier and for the viewer's playback, so what is watched is what was
// checked. Kinematic only: nothing here steps the physics.
//
// What moves, what is there, what touches and what is near by design, and
// the one distance function are layout/layout_scene.h's. The poses are the
// checker's (CheckReport::points): the work pose of every work point, and
// the samples of its approach and retreat legs.
//
// What a plan holds, segment by segment, what an arm has and holds in
// each, its figures and timings and its file are layout/layout_plan_data.h's.
//
// Bays back to back (layout/layout_bays.h; PlanOptions::bays, 1 by default,
// 3 for //layout:plan_layout). Each bay is planned as one is, from t = 0, and the
// plan holds them on one clock. With N steps in a bay (the checker's), step
// n of bay b has the number n + bN in segments, events and steps; events,
// steps and phases carry their `bay`. Bay b takes pallet points 9b .. 9b+8
// (the checker solves all 36) in the layout's order of modules: one pallet
// of 36, 27 used by three bays. The rails come from the stock's 40 at its
// one pick pose, 10 a bay, 30 used, with no refill. The pin magazines are
// refilled for each bay through the port item:pin_feeder, so every bay
// takes its magazines at bay 0's pins_take points. A move of bay b is
// planned in bay 0's bay at that step with 9b fewer modules on the pallets.
// The bay's own events (BayEvent): tube_in and clamp before any arm of the
// bay moves (but for R10's early steps, below), release and bay_out after
// the last. During tube_in and bay_out every other arm stands at its wait
// pose, so the `ways` rows of the checker, which sweep the tube and the bay
// past the arms at their wait poses, hold for the schedule as they are.
// Between bay b and bay b+1:
//   - bay b+1's tube_in does not start before the holder is empty, when bay
//     b has been lifted out of the saddles: the end of the first (lift) leg
//     of the layout's bay_out.path;
//   - bay b+1's tube_in starts no earlier than bay b's bay_out ends: one
//     rover carries the bay out and drives back for the next tube;
//   - no arm starts a step of bay b+1 before bay b's bay_out has ended, and
//     a step that touches the tube or the bay not before bay b+1's clamp
//     has ended. R10: a step that touches neither (a take from a stock or
//     the pallet, a magazine take, a tool change; layout/layout_bays.h,
//     TouchesTheBay) may start from bay b+1's tube_in on (not during bay
//     b's bay_out), and its arm then waits where the rules above allow (a
//     rail held where its take's retreat ended) for the clamp. While the
//     tube comes in, the schedule holds such an arm clearance_m +
//     plan_pad_m from the tube where it is on its way, at every sample, and
//     the verifier measures it so (PlanOptions::early_steps, on by default;
//     bay 0 starts every arm after its clamp, as before).
// Staged work (a layout's "staging"): stage by stage, with a transfer
// between stages, layout/layout_plan_stages.h; without it nothing changes.
// There an arm takes its pin magazine before its stage's first module set
// and parks at its wait pose, and the stage's module sets wait for that.
// The verifier holds all three (layout/layout_bays.h, BetweenBays, and its own
// check of each bay's events: at its wait pose the checker's ways rows hold
// an arm); it checks each bay's events, order of work
// and phases on their own, and a later bay's moves and design pairs as bay
// 0's at the same step, with the pallet counting on.
//
// The planning world of a move (R16): the moving set is the arm's links,
// carriage, the tool on its flange and the part it holds (LayoutScene::
// Moving); the obstacles are LayoutScene::Obstacles for the move's `built`,
// with no pair by design, and the other arms where they wait (links,
// carriages, first tools on the flange, beams and waiting tools), so that
// no move passes through an arm that stands at its wait pose. A
// configuration is free when the least distance is at least clearance_m;
// the planner plans at clearance_m + plan_pad_m, and the schedule holds the
// arms that far apart, so that what is verified at clearance_m has room.
// C16 (layout/layout_parts.h, Margins): a free-air move and arm to arm are
// outside every working zone, so with work_clearance_m all of this holds at
// clearance_m + plan_pad_m as before; the zones are on the approach and
// retreat legs and at the work, the checker's straight lines, which the
// checker holds at work_clearance_m for the zone's pairs (and its approach
// and retreat poses, where the free-air moves begin and end, at clearance_m
// with no pair by design) and the verifier replays: a sample of a leg, of
// the work or of a wait at the work measures the zone's pairs on their own
// against work_clearance_m (VerifyReport::least_zone) and every other pair
// against clearance_m.
// `built` is the bay as it is when the move's step begins by the checker's
// rule and, for an arm that follows another (bolts, pins), also every part
// the leading arm may set before the move ends: all rails for a move of the
// rail phase, all rails and all nine modules for a move of the module phase.
// More parts are more obstacles, so a move free in its world is free against
// the bay at any earlier state of it.
//
// The schedule (R21, R22). Each arm does its steps in the order of the bay's
// steps. A strap bolt's step starts only after its rail's set has ended; a
// hole's step (locate, pin, swage) only after its module's set has ended and
// after the step before it in the module's order of holes has ended; the
// first module is taken only when every strap bolt is driven. Just in
// time: a step of phase modules of an arm that is neither a take nor a set
// (its tool change, the take of its pin magazine) starts only when what
// that arm's next hole step waits for has happened, so that the arm does
// not stand over the lane before its module is set. Release follows the
// last step of the module phase and bay_out starts when release has ended
// and every arm stands at its wait pose with its first tool. An arm whose
// next step may not start yet waits where it is, and the wait is a segment
// with its reason. An arm waits only at its wait pose, where a retreat of
// its own has just ended, or at the tool-change pose where it has just
// changed its tool (the verifier holds all three).
//
// The order of work (the layout's optional field "order", layout/layout.h
// WorkOrder, run 018). What is said above is the order without it; each
// member changes one rule, and the verifier (layout/layout_replay.cc) holds
// the same:
//   modules        the modules are set in this order: the k-th module taken
//                  is pallet module k (the nearest left), and it is set as
//                  bay module modules[k]; its holes follow its set as
//                  above. The bay's steps (layout/layout_check.h, BaySteps),
//                  and so each arm's order, follow it; what is built at
//                  each work point follows it (layout/layout_scene.h).
//   modules_start  "after_all_bolts": the first module is taken only when
//                  every strap bolt is driven (as above);
//                  "after_their_rails": the take of module m starts only
//                  when the strap bolts of rails m and m+1, the two it lies
//                  on, are driven, so that modules start while the other
//                  rails are still being bolted. The phase "rails" still
//                  ends with the last bolt and "modules" is counted from
//                  there, so with overlap the rails' phase holds the first
//                  sets. "take_ahead" (run 192): a take waits for no bolt;
//                  the set of module m waits for the bolts of rails m and
//                  m+1, the arm holding the module where the take's retreat
//                  left it (RailsBoltedBefore, layout/layout_plan_stages.h).
//   pin_tools      "just_in_time" as above; "early": the rule of just in
//                  time is not applied, so a pin arm changes to its pin
//                  tool and takes its magazine as soon as its bolts are
//                  driven, and then waits for its first module where the
//                  magazine take's retreat left it (or, if another arm is in
//                  its way, at the tool-change pose).
// Which pin arm works which hole is the layout's `work` list, as before.
// At every instant, sampled every sample_s, every arm with its carriage, the tool on its flange, its waiting tools and what
// it holds is at least clearance_m from every other arm with the same, and
// from the bay, the pallets and the stocks as they are at that instant;
// while an arm is on a leg or at work, the pairs that touch or are near by
// design at that work point (LayoutScene::AtWorkPoint) are held as the
// checker's approach rows hold them: never into each other. Where two arms
// would come too near, the one that is scheduled later waits and the wait's
// reason names the other arm. The blocks are placed one at a time: of the
// arms whose next block may start, the one that can start earliest (ties by
// the layout's order of arms), put off by 0.25 s at a time while another
// arm is in its way. Ready blocks are tried in order of their earliest
// start; one that meets an arm standing still for good, or that 2,000
// delays of 0.25 s do not clear, gives way to the next, and the schedule
// is blocked only when no ready block can start, unless one can be given
// way: the first ready block that met an arm standing for good at the end
// of that arm's last block has the schedule taken back to before that
// block, which is placed again only after it (once for each pair of
// blocks; the first bay of the chosen layout never needs it, its later
// bays do). No evasive move is made. The verifier needs no check of giving
// way: it decides only the order in which blocks are placed, and what is
// placed holds every rule above. A block is checked at instants sample_s
// apart from its start and at the plan clock's k sample_s, the verifier's
// instants (for a later bay, the instants its arms will have once joined:
// PlanBays tells the planner where they start).
//
// Repeatable (R18). Every move has a seed drawn through
// core/portable_random.h from PlanFigures::seed and the move's ordinal, and
// iteration budgets only (no time limit), so a move's result depends on
// nothing but the layout and the figures. Moves are planned on several
// threads and put together in order: the plan does not depend on the number
// of threads. A move not found with one budget is tried with the next.
//
// The same on every platform. A plan is made on one machine and replayed on
// others: VerifyPlan compares poses through forward kinematics with
// tolerances and recomputes timings with tolerances; it never compares a
// freshly planned path with the stored one.

#ifndef LAYOUT_LAYOUT_PLAN_H_
#define LAYOUT_LAYOUT_PLAN_H_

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

#include "core/joint_move.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan_data.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// --------------------------------------------------------------- planning
// (layout/layout_plan.cc)

// One move's world: R16's test of a configuration. Between its calls on
// one mjData nothing but the arm's pose may change in that data (the
// caller sets the other arms once, AllAtWait, before the first call): it
// measures through a PairQuery (layout/layout_scene.h), which then places only
// the arm's geoms again. Its answers are LeastDistance's, bit for bit. One
// MoveWorld per thread.
class MoveWorld {
 public:
  MoveWorld(const LayoutScene& scene, int arm, const std::string& tool,
            const std::string& held, const Built& built, double clearance_m);
  // The least distance at the configuration, out to `far`.
  Nearest Least(mjData* d, const Config& c, double far) const;
  bool Free(mjData* d, const Config& c) const;

 private:
  const LayoutScene& scene_;
  int arm_;
  double clearance_m_;
  mutable PairQuery query_;
};

// One row of //layout:plan_layout's table.
struct MoveRow {
  int step = 0;
  std::string arm, from, to;
  bool found = false;
  int budget = 0;
  int waypoints = 0;
  std::int64_t queries = 0;
  double planned_s = 0.0, model_s = 0.0;
  std::string note;        // Why it was not found.
};

struct PlanOptions {
  int threads = 3;
  // Only the steps numbered first..last are planned and scheduled (0, 0:
  // the whole bay): for trying a part of the bay. A part is never complete.
  int first_step = 0, last_step = 0;
  // The RRT iteration budgets, in turn; empty: PlanFigures' own. The
  // budgets used go into the plan's figures.
  std::vector<int> budgets;
  // Bays planned back to back (layout/layout_bays.h); a part is one bay.
  int bays = 1;
  // A mixed run (run 206): each bay's count of modules in turn (bays is
  // their number); a bay of another count than the layout's is its twin's.
  std::vector<int> bay_modules;
  // R10: in bays after the first, steps that touch neither the tube nor the
  // bay may start before the clamp has ended (layout/layout_bays.h).
  bool early_steps = true;
  // The plan's seed (PlanFigures::seed), from which every move's is drawn:
  // another seed is another draw of the same plan (run 173).
  std::uint32_t seed = 1;
};

// PlanResult and PlanLayout are declared at the end, after VerifyReport.


// ----------------------------------------------------------------- replay
// (layout/layout_replay.cc)

// Where one arm is at an instant.
struct ArmAt {
  Config config{};
  std::string tool, held;
  int segment = -1;        // Index into its segments.
  std::string kind;        // The segment's kind.
  int step = 0;
};

// The cell at an instant of a plan.
struct WorldAt {
  double t = 0.0;
  std::vector<ArmAt> arms;     // In the layout's order.
  bool tube = false;           // A tube lies in the holder or is on its way.
  // The offset of the tube (coming in) or of the bay (going out) from its
  // place in the holder; zero when it lies in the holder.
  Eigen::Vector3d way_offset = Eigen::Vector3d::Zero();
  std::string event;           // A BayEvent's kind or "".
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
  std::vector<int> rails;      // On the tube.
  std::vector<int> modules;    // On their rails.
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
  PlanPlayer(const LayoutScene& scene, const CheckReport& report,
             const Plan& plan);
  // A plan of the bays of `run` (a mixed run), in `scene` (a scene of one
  // of its layouts: the arms are one cell's).
  PlanPlayer(const LayoutScene& scene, const BayRun& run, const Plan& plan);
  double duration() const;
  // A step of the plan by its number in the plan, nullptr if none.
  const BayStep* Step(int number) const;
  WorldAt At(double t) const;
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
std::vector<Closest> InstantDistances(
    const LayoutScene& scene, const CheckReport& report,
    const PlanPlayer& player, const WorldAt& w, mjData* d,
    const std::function<void(mjData*)>& adjust = {});

struct VerifyOptions {
  bool edges = true;       // Every edge of every move, by R16's test.
  bool schedule = true;    // R21 and R22 along the schedule.
  double tolerance_m = 1e-4;       // On distances, for another platform.
  double pose_tolerance_m = 5e-4;  // On a pose's working point.
  double pose_tolerance_deg = 0.2;
  double time_tolerance_s = 1e-3;
  int keep = 20;           // How many least distances to keep.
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
  std::vector<std::string> faults;      // Each says what, where and when.
  // Least distances over the whole schedule between things not near by
  // design, tightest first, one for each pair of things (when least); `keep` of them.
  std::vector<Closest> least;
  // The least distance of each pair of arms.
  std::vector<Closest> arm_pairs;
  double least_clearance_m = kSceneFar, least_arm_to_arm_m = kSceneFar;  // least.front().distance.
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

// Checks a plan against its layout without planning anything: that it was
// made for this layout's file (`layout_sha256`: of the file as it is now),
// that the segments of every arm cover the time without a gap and in the
// order of the bay's steps, that every move starts and ends at the poses the
// steps give, that every edge of every move is free by R16's test at the
// plan's edge resolution, that every timing is what its figures give, that
// the order of R21 holds and that the clearances of R22 hold at every
// sample.
VerifyReport VerifyPlan(const Layout& layout, const ModelPaths& paths,
                        const Plan& plan, const std::string& layout_sha256,
                        const VerifyOptions& options = {});
// VerifyPlan of a mixed run (Plan::bay_modules, run 206): each bay against
// the layout of its count, `twin` (with its file's `twin_sha256`) for the
// bays of the twin's count, the bays on one clock as in any plan.
VerifyReport VerifyMixedPlan(const Layout& layout, const Layout& twin, const ModelPaths& paths,
                             const Plan& plan, const std::string& layout_sha256,
                             const std::string& twin_sha256, const VerifyOptions& options = {});

// --------------------------------------------------------------- planning
// (layout/layout_plan.cc)

struct PlanResult {
  Plan plan;
  std::vector<MoveRow> rows;   // Every move, in the order of the steps.
  std::int64_t queries = 0;    // All collision queries of planning.
  double seconds = 0.0;        // Wall time of planning (steady clock).
  std::vector<std::string> faults;  // Why the plan is not complete.
  VerifyReport verify;         // VerifyPlan's report on the plan, when run.
};

// Plans and schedules one bay, or options.bays back to back. `layout_sha256`
// goes into the plan. The figures' margins are the checker's for the layout.
// The plan is complete when every move is found, every bay is scheduled
// and the verifier finds no fault.
PlanResult PlanLayout(const Layout& layout, const ModelPaths& paths,
                      const std::string& layout_sha256,
                      const PlanOptions& options = {});
// A mixed run (options.bay_modules, run 206): the bays of the layout's count
// are the layout's, the others `twin`'s (one cell, another count; its file's
// sha256 `twin_sha256`). The plan is the layout's and names its twin.
PlanResult PlanMixed(const Layout& layout, const Layout& twin, const ModelPaths& paths,
                     const std::string& layout_sha256, const std::string& twin_sha256,
                     const PlanOptions& options);

// Why the moves that lead to the given steps are (or are not) found, as
// plain lines (//layout:plan_layout --why): for each move its arm, tool and held
// part, its ends and their joint differences, the least distance and pair
// at each end, where the straight line is first blocked marched from each
// end, and, when it is not found, each budget's RRT report. Plans no other
// move. Uses the options' budgets.
std::vector<std::string> WhyMoves(const Layout& layout, const ModelPaths& paths,
                                  const std::vector<int>& steps,
                                  const PlanOptions& options = {});

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLAN_H_
