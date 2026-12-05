// Bays planned back to back: the pieces that turn the plan of one bay
// (layout/layout_plan.h) into a plan of several, so that the cycle is measured
// over more than the first bay.
//
// PlanLayout plans each bay alone, from t = 0 and in the order of the
// checker's steps, as it plans one; what differs from bay to bay is said
// here, and so is how the bays are put on one clock:
//   - numbering: with N steps in a bay (the checker's report.steps, numbered
//     1 .. N), step n of bay b has the number n + b N in the joint plan, in
//     its segments, its events and its steps (StepNumberInBay, BayOfStep,
//     StepOfBay);
//   - takes: bay b takes pallet points 9b .. 9b+8 (9 is ModulesPerBay, the
//     bay's module_take steps), in the layout's order of modules; every
//     other work point is bay 0's (PointIndexInBay, StepsOfBays);
//   - what is built at a move of bay b is bay 0's at the same step, with
//     9b fewer modules left on the pallets (BuiltInBay);
//   - when bay b+1's tube comes in: once bay b's bay_out has ended, since
//     one rover carries the bay out and then drives back for the next tube
//     (layout/layout_rover.h; run 107); with two rovers as the bay_out
//     starts (NextTubeStart, run 173);
//   - R10: in bay b > 0 a step that touches neither the tube nor the bay
//     (TouchesTheBay) may start before the clamp ends, from the tube_in's
//     start; its planner knows where the bay lies on the joint clock
//     (BayClock) and holds it apart from the tube coming in;
//   - JoinBays puts the bays' plans on one clock, labels their events, steps
//     and phases with the bay, and keeps every arm's row without a gap;
//   - CycleFiguresOf gives the cycle of the joint plan.
// The verifier (layout/layout_replay.cc) plays and checks a plan of several
// bays with the same pieces: StepsOfBays for its steps, BetweenBays for R2.

#ifndef LAYOUT_LAYOUT_BAYS_H_
#define LAYOUT_LAYOUT_BAYS_H_

#include <functional>
#include <map>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// ------------------------------------------------------------ numbering

// The modules one bay takes from the pallets: its module_take steps.
int ModulesPerBay(const CheckReport& report);
// Step `number` (1 .. N) of bay `bay` in the joint plan, and back. A number
// of 0 (no step) stays 0.
int StepNumberInBay(int number, int bay, int steps_per_bay);
int BayOfStep(int number, int steps_per_bay);
int StepOfBay(int number, int steps_per_bay);
// The work point a step of the bay works at: a module_take's index moved on
// by the modules the earlier bays took; every other step's own.
int PointIndexInBay(const BayStep& step, int bay, int modules_per_bay);

// A step of one of several bays: the checker's step with its number in the
// joint plan and, for a module_take, its pallet point.
struct StepInBay {
  int bay = 0;
  BayStep step;
};
// Every step of `bays` bays, bay by bay, each bay in the checker's order.
std::vector<StepInBay> StepsOfBays(const CheckReport& report, int bays);
// Every step of the run's bays (layout/layout_plan.h, BayRun), each bay in
// its own report's order, numbered by the run's stride; a take's point is
// moved on by the modules taken before the bay (BayRun::taken).
std::vector<StepInBay> StepsOfBays(const BayRun& run);
// A take's point in a bay that comes after `taken` takes from the pallets;
// every other step's own. And the bay as built then, from bay 0's.
int PointIndexAfter(const BayStep& step, int taken);
Built BuiltAfter(Built bay0, int taken);

// The bay as built at a move of bay `bay`, from bay 0's at the same step:
// the earlier bays' modules are gone from the pallets. (LayoutScene::
// AtWorkPoint of a later bay's pallet point would count all nine modules
// set; it is not used for that.)
Built BuiltInBay(Built bay0, int bay, int modules_per_bay);

// ---------------------------------------------------------------- the ways

// A point at `u` (0 .. 1) of a polyline of offsets, at constant speed: where
// the tube (coming in) or the bay (going out) is along its way.
Eigen::Vector3d WayOffsetAt(const std::vector<Vec3>& path, double u);
// The fraction of a way of `span` seconds that started at t0, at time t.
double WayFraction(double t0, double span, double t);

// On "rover_lane" (layout/layout_rover.h) the rover's moves inside a way:
// a tube_in is the drive back empty from the drop-off to the feeder, the
// grip and then the tube along tube_in.path; a bay_out is the bay along
// bay_out.path and then the release. These give the fraction of the way's
// path done at fraction `u` (0 .. 1) of its event, so that the tube, the
// bay and the rover are where the rover's moves put them. Elsewhere `u`.
double TubeInPathFraction(const Layout& layout, double u);
double BayOutPathFraction(const Layout& layout, double u);
// On "rover_lane": the rover's offset from its place at the first stage at
// fraction `u` of a tube_in (from the drop-off, the end of bay_out.path at
// the last stage, to the feeder, then with the tube). Zero elsewhere.
Eigen::Vector3d RoverOffsetInTubeIn(const Layout& layout, double u);

// When bay b+1's tube_in starts after bay b's bay_out: at its end with one
// rover, at its start when a second rover follows the first in
// (layout/layout_rover.h, "Two rovers").
double NextTubeStart(const Layout& layout, const BayEvent& bay_out);

// When the holder is empty: the end of the first leg of bay_out.path (the
// lift out of the saddles), at the way's constant speed.
double HolderEmptyAt(const Layout& layout, const BayEvent& bay_out);

// ------------------------------------------------------------ joining

// When bay b+1's tube_in starts, given bay b's bay_out on the joint clock.
using NextTubeStartFn = std::function<double(const BayEvent& bay_out)>;

// One plan of the bays' plans, each scheduled from t = 0 as one bay is,
// steps_per_bay steps each. Bay 0 is as it was. Bay b > 0: its tube_in and
// clamp start at next_start(bay b-1's bay_out); its arms, steps, release
// and bay_out are put off by as much, and further, if need be, so that no
// arm starts before bay b-1's bay_out has ended. Numbers are moved on by
// b N; events, steps and phases carry their bay. Each arm's row stays
// without a gap: bay b's first wait is cut to start where the arm's row of
// bay b-1 ends, or that row's last wait is drawn out to where it starts;
// where an arm's first block of bay b starts before its row of bay b-1 ends,
// that row's trailing waits end where the block starts.
// The joint plan is complete when every bay's is. A wait's reason names
// steps and instants on its own bay's clock. One plan is returned as it is.
Plan JoinBays(const std::vector<Plan>& bays, int steps_per_bay,
              const NextTubeStartFn& next_start);

// Where bay b's arms start on the joint clock: its tube's start, put off so
// that no arm starts (at the clamp's end, `clamp_end` after the tube's
// start) before the bay before is out.
double ArmShift(double tube_start, double clamp_end, const BayEvent& last_out);

// The cycle of a plan: one_bay_s, bay 0 from the start of its tube_in to
// the end of its bay_out; cycle_s, from bay 0's tube_in to the last bay's
// bay_out, over the number of bays; interval_s, from the end of the last
// but one bay's bay_out to the end of the last one's. A plan of one bay has
// cycle_s = one_bay_s and interval_s 0.
struct CycleFigures {
  int bays = 0;
  double one_bay_s = 0.0;
  double cycle_s = 0.0;
  double interval_s = 0.0;
};
CycleFigures CycleFiguresOf(const Plan& plan);

// The changeover of a plan of several bays (run 206; layout/scorecard.md,
// "The changeover"). A bay's interval runs from its tube_in's start to the
// next bay's (the last bay's to when the next tube would start,
// NextTubeStart of its bay_out). The steady interval of a count is the mean
// of the intervals of its bays that follow a bay of the same count; the
// changeover from count a to b is the interval of the first bay of b after
// a bay of a, less b's steady interval (nothing when b has no steady bay).
// span_s: from bay 0's tube_in to the end of bay `upto`'s bay_out (the
// whole plan when upto < 0), over its modules.
struct Changeover {
  std::vector<int> modules;        // Each bay's count.
  std::vector<double> interval_s;  // Each bay's.
  std::map<int, double> steady_s;  // By count.
  std::map<std::pair<int, int>, double> changeover_s;  // By (from, to).
  double span_s = 0.0;
  int span_modules = 0;
};
Changeover ChangeoverOf(const Layout& layout, const Plan& plan, int upto = -1);

// ------------------------------------------------------------ early steps

// R10: a step that touches neither the tube nor the bay (a take from a stock
// or the pallet, a magazine take, a tool change) may start in bay b > 0
// before the bay's clamp has ended: from its tube_in's start, and not before
// bay b-1 is out, so that of the ways only the tube coming in moves while it
// runs. Every other step starts when the clamp has ended. Bay 0 starts as
// it always has, every arm after the clamp.
bool TouchesTheBay(const std::string& kind);

// Where a bay lies on the joint clock, for its planner (PlanBays). Times
// but `shift` are on the bay's own clock, whose 0 is its arms' start.
struct BayClock {
  double shift = 0.0;       // The joint clock's time of the bay's own 0.
  double tube_start = 0.0;  // Its tube_in's start (start - shift, at most 0).
  bool early = false;       // Steps that do not touch the bay may start early,
  double early_from = 0.0;  // from here.
  int taken = 0;            // Modules taken from the pallets before the bay.
};

// The least distance from `moving` (posed in d) to the tube at `u` (0 .. 1)
// of its tube_in way, out to `far`; the tube's geoms are put back.
Nearest AgainstTheTubeComingIn(const LayoutScene& scene, mjData* d,
                               const std::vector<MovingGeom>& moving, double u, double far);

// ------------------------------------------------------------ checking

// R2 between the bays of a plan, for the verifier (layout/layout_replay.cc),
// as faults; none for one bay. For each bay b > 0: its tube_in starts when
// the holder is empty (HolderEmptyAt), and not before bay b-1's bay_out
// ends (tolerance_m is not used); and no arm starts a segment of bay b's
// steps but a wait before bay b's clamp ends, unless the step touches
// neither the tube nor the bay (R10, TouchesTheBay). With two rovers the
// tube_in starts not before bay b-1's bay_out starts, in place of the first
// two rules (layout/layout_rover.h). `report` is the
// checker's, of one bay. That every arm stands at its
// wait pose with its first tool during each tube_in and bay_out is the
// verifier's own check of each bay's events.
std::vector<std::string> BetweenBays(const LayoutScene& scene, const Plan& plan,
                                     const CheckReport& report, double tolerance_s,
                                     double tolerance_m);
// The same for the bays of a run (a mixed run's, run 206).
std::vector<std::string> BetweenBays(const LayoutScene& scene, const Plan& plan,
                                     const BayRun& run, double tolerance_s,
                                     double tolerance_m);

// ------------------------------------------------------------ planning

// Plans one bay of `layout` (layout/layout_plan.cc's planner, without the
// verifier) with the checker's report and where the bay lies on the joint
// clock (BayClock).
using PlanOneBayFn = std::function<PlanResult(int bay, const Layout& layout,
                                              const CheckReport& report, const BayClock& clock)>;
PlanResult PlanOneBay(const Layout& layout, const ModelPaths& paths, const std::string& sha,
                      const PlanOptions& options, int bay, const CheckReport& report,
                      const BayClock& clock);

// Checks the layout (and the twin, if a bay is of its count) once, plans
// options.bays bays (or one of each count of options.bay_modules: a bay of
// the layout's count the layout's, of another the twin's) one after another
// with `plan_bay`, each knowing where it starts (the end of the bay
// before's bay_out, ArmShift), and joins them. Rows' steps are numbered in
// the joint plan and a bay's faults are named with it; the first bay that
// is not complete ends planning, and its plan is returned. `reports` gets
// the checker's reports, the layout's and then the twin's when checked;
// those it holds on entry are taken as the checker's (a test's).
// Neither the wall time nor the verifier is this function's.
PlanResult PlanBays(const Layout& layout, const Layout* twin, const ModelPaths& paths,
                    const PlanOptions& options, const PlanOneBayFn& plan_bay,
                    std::vector<CheckReport>* reports);

// PlanLayout and PlanMixed of several bays: PlanBays with layout/
// layout_plan.cc's planner, then the verifier with the checker's reports.
PlanResult PlanRun(const Layout& layout, const Layout* twin, const ModelPaths& paths,
                   const std::string& layout_sha256, const std::string& twin_sha256,
                   const PlanOptions& options);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_BAYS_H_
