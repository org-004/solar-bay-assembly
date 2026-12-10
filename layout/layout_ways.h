// The two rules of run 222 at a way (a stage's transfer, the bay's going out
// and, for the first stage, its coming in), each an opt-in field of the
// layout (layout/layout.h), and pieces the planner keeps here because
// layout/layout_plan.cc is at its size cap.
//
//   first_rail_early (R1): the first rail_take of each stage may start
//     before the stage opens: from the start of the transfer to it, or for
//     the first stage of bay 0 from the tube_in's start (later bays may
//     already, by R10). Its arm takes the rail and holds it through the rest
//     of the transfer (or the tube_in and the clamp); its next step, the
//     rail's set, waits for the stage to open as before. While the tube
//     moves, the planner keeps the arm and its rail clearance_m + plan_pad_m
//     from the tube, the rails and modules on it and the rover, where they
//     are at each of its instants (AgainstWays); the verifier holds
//     clearance_m at its own (WaysFaults).
//   ways_when_clear (R2): a transfer, and the bay_out, start once every arm
//     still on a "back to wait" step (kind to_wait) of the stages before is
//     clear of the bay and the rover by clearance_m + plan_pad_m where they
//     are through the way, instead of once it is home; at the bay_out also of
//     the next tube and its rover coming in (with two rovers from the
//     bay_out's start), and every arm has its wait pose by the bay_out's end,
//     so that the next bay starts as before (layout/layout_bays.h). Every
//     other step of the stages before still ends before the way starts. The
//     planner finds the earliest such start (ClearWays); the verifier holds
//     each arm off its wait pose through a way at clearance_m (WaysFaults)
//     and lets the to_wait step run into the way (OffWaitInWay,
//     StagedFaults).
// Without either field nothing here is called and every plan is as before.

#ifndef LAYOUT_LAYOUT_WAYS_H_
#define LAYOUT_LAYOUT_WAYS_H_

#include <functional>
#include <map>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_line.h"  // LineOnPallets, used with ModulesBeside by the planner.
#include "layout/layout_player.h"
#include "layout/layout_scene.h"
#include "layout/layout_hover.h"  // wait_at_approach, likewise.
#include "layout/layout_seat.h"  // fasten_at_seat, for the planner and the verifier (both at their size caps).

namespace cell::layout {

// ------------------------------------------------ the planner's own pieces

// The union of a work point's one or two states of the bay.
Built UnionOfBuilt(const std::vector<Built>& states);
// modules_while_bolting (layout/layout.h, run 130): the latest step of each
// arm that the take of module m waits for: the bolts of rails m and m + 1
// (modules_start "after_their_rails"; with "take_ahead" the set), and, as an
// arm bolts in its order and each bolt waits for its rail's set, the set of
// every rail that arm bolts up to them. Places in `steps`.
// `gate` is the kind the set (or take) waits for (RailStepBefore,
// layout/layout_plan_stages.h): "strap_bolt", or "rail_set" (task 262).
std::map<std::string, size_t> BesideModuleLatest(const std::vector<BayStep>& steps, int m,
                                                 const std::string& gate = "strap_bolt");
// The modules arm `arm` plans its moves of step `si` (of `steps`) beside:
// in ModuleOrder, those before the first whose BesideModuleLatest of the
// layout's gate names this arm at si or later; with module_set_after
// "rail_sets" (task 262) none of a stage after si's, since an arm no set
// waits for would otherwise take every module.
std::vector<int> ModulesBeside(const Layout& layout, const std::vector<BayStep>& steps,
                               const std::string& arm, size_t si);
// A line (layout/layout_line.h, run 284): two rail arms and two module arms
// work at once, each module arm from its own pallet, so `arm`'s move of step
// si is planned with the rails and modules the other arms set in steps
// before si or at si's stage, and with the other pallet's points
// LineOnPallets keeps. Nothing without a line. b is bay 0's world; the bay
// is `taken` (BayClock::taken) points on, and LineOnPallets reads the
// points there: after a change of count (a mixed run, run 295) the pallets
// no longer follow bay 0's pattern.
void LineBeside(const Layout& layout, const std::vector<BayStep>& steps, const ArmUse& arm,
                size_t si, int pallet_total, int taken, Built* b);
// takes_early (run 290): the modules the bays before took that `arm`'s
// moves count as gone from the pallets (BuiltAfter). An arm that takes no
// module keeps the bay before's modules: a later bay's first rail take may
// start while the bay before's last module takes have not yet left
// (LineBeside gives it full pallets before this), so `before`, what the bays
// before that took (BayClock::taken_before; a mixed run's bays differ, run
// 295). Else `taken`.
int LineTaken(const Layout& layout, const ArmUse& arm, int taken, int before);

// ------------------------------------------------------------- the rules

// A line (run 290): the module set that comes before `step` (a module_set)
// in the layout's order of modules at the same stop when another arm makes
// it, whose start `step`'s block waits for, so that the arms set a stop's
// modules in that order (line G: module_arm_a swings its module past module
// place 1 before module_arm_b sets there); its step number, or -1.
int LineSetBefore(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step);
// A line with rails_held (run 303): for a rail_set of an arm named in
// line.held_after_swing, the first module set of its stop in the layout's
// order of modules, whose start its block waits for, so that the module arm
// swings past the rail place before the rail is held there; or -1.
int HeldRailSetAfter(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step);
// A step that ends at its work holding its part (HeldAtWork,
// layout/layout_line.h): the steps whose work must have ended before it lets
// go, its rail's strap_bolt (rails_held) or its module's rivets (rivet_arms,
// run 304; with line.rivets_held only those holes', run 319); else none.
std::vector<int> HeldUntil(const Layout& layout, const std::vector<BayStep>& steps, const BayStep& step);

// A pair line's takes ahead (run 331, layout/layout_pair.h): with
// takes_early, a module_take of a pair arm at stage k > 0 may start with
// stage k - 1 (its transfer's end, or the clamp's), while that stage's last
// rivets run and through the transfer; the planner checks it against the bay
// standing at stage k - 1 (a still WayWindow) and the verifier against the
// bay where it is (WaysFaults).
bool TakesAhead(const Layout& layout, const BayStep& step);

// R1: whether `step` (one of a bay's `steps`) is the first rail_take of its
// stage and the layout has first_rail_early.
bool FirstRailEarly(const Layout& layout, const std::vector<BayStep>& steps,
                    const BayStep& step);
// R2: whether an arm may still be on `step` while a way runs: a "back to
// wait" step (kind to_wait) under ways_when_clear.
bool BackThroughWay(const Layout& layout, const BayStep& step);

// The bay where it is on a way, in the first stage's scene: the tube, the
// rails and modules of `built` moved by `bay`, the rover (on "rover_lane")
// by `rover`; as the verifier's PlanPlayer::At places them.
struct BayWhere {
  Built built;
  Eigen::Vector3d bay = Eigen::Vector3d::Zero();
  Eigen::Vector3d rover = Eigen::Vector3d::Zero();
};
// At fraction u (0 .. 1) of the transfer from stage `from` (0-based).
BayWhere InTransfer(const Layout& layout, int from, double u, const Built& built);
// At fraction u of the bay_out, from the last stage's place.
BayWhere GoingOut(const Layout& layout, double u, const Built& built);
// The bare tube at fraction u of its tube_in, with its rover.
BayWhere ComingIn(const Layout& layout, double u);
// The least distance from `moving` (posed in d, kinematics done) to the bay
// at `w`, out to `far`; the geoms are put back.
Nearest AgainstTheBay(const LayoutScene& scene, mjData* d, const std::vector<MovingGeom>& moving,
                      const BayWhere& w, double far);

// ------------------------------------------------------------ planning

// R1: a way on one bay's clock that a block may overlap: [t0, t1), and the
// transfer's stage before (0-based), or -1 for the tube coming in; the
// parts on the tube.
struct WayWindow {
  double t0 = 0.0, t1 = 0.0;
  int from = -1;
  Built built;
  bool still = false;  // The bay standing at stage `from` (TakesAhead); no horizon.
};
// The bay at instant t where a window says it is; kSceneFar when t is in
// none.
Nearest AgainstWays(const LayoutScene& scene, mjData* d, const std::vector<MovingGeom>& moving,
                    const std::vector<WayWindow>& ways, double t, double far);
// The end of the window an instant `end` lies in, or `end`: a block that
// ends during a way stands there until the way has ended.
double WaysHorizon(const std::vector<WayWindow>& ways, double end);
// TakesAhead: the bay standing at stage `stage` - 1 from its start `from`
// until the transfer to `stage` starts (`moved` its end; < 0 while unknown:
// for good), the parts of `stage`'s start on it (all the stage before sets).
WayWindow AheadWay(const Layout& layout, int stage, double from, double moved, const Built& built);

// R2: an arm's to_wait block on the planner's clock.
struct ArmBack {
  int arm = -1;
  double t0 = 0.0, t1 = 0.0;
};
// Poses arm `arm` as it is at instant t of the schedule in d (no
// kinematics) and gives its moving set.
using PoseAtFn = std::function<const std::vector<MovingGeom>&(int arm, double t, mjData* d)>;

class ClearWays {
 public:
  // `shift`: the joint clock's time of the bay's 0 (BayClock::shift), whose
  // instants k sample_s the verifier samples.
  ClearWays(const Layout& layout, const LayoutScene& scene, const PlanFigures& f, double shift);
  // The earliest start T >= ready of the transfer from stage `from`
  // (0-based), or with from < 0 of the bay_out (then T >= home - its time),
  // at which every arm of `back` is clear of the bay (and, out, of the next
  // tube) by clearance_m + plan_pad_m at every instant of [T, T + the way's
  // time] that its block still runs; `home`, when every block has ended,
  // needs no check. `built` is on the tube.
  double Start(int from, const Built& built, double ready, double home,
               const std::vector<ArmBack>& back, const PoseAtFn& pose);

 private:
  bool Clear(int from, const Built& built, double T, double home,
             const std::vector<ArmBack>& back, const PoseAtFn& pose);
  const Layout& layout_;
  const LayoutScene& scene_;
  const double apart_, step_, shift_;
  DataPtr data_;
  std::map<std::vector<double>, double> cache_;
};

// ------------------------------------------------------------ verifying

// Whether segment `s` of an arm (`segs` its row) may be off its wait pose,
// or have another tool, during event `e` (tube_in, clamp or bay_out) of the
// run's plan: R10 (a later bay's steps that touch neither tube nor bay, and
// waits), R1 (in bay 0, before its clamp ends, from the start of the first
// rail take of its first stage on) or R2 (a bay_out: a to_wait step).
bool OffWaitInWay(const BayRun& run, const Plan& plan, const BayEvent& e,
                  const std::vector<Segment>& segs, const Segment& s);

// The verifier's check of R1 and R2 for a plan of the run: at every instant
// k sample_s of each way that a field opens (bay 0's tube_in and clamp and
// each transfer under first_rail_early; each transfer and bay_out under
// ways_when_clear), each arm off its wait pose stays clearance_m (less
// tolerance_m) from the bay and the rover where they are, and during a
// bay_out from the next bay's tube coming in. The faults, and in *least the
// tightest of the arms holding a part (R1's rail) and of those holding
// nothing (R2's on their way back, R1's on its way to the take), for the
// record (run 222, R6). Each bay is measured in its own layout's first stage
// scene, bay_scenes[b]->front() (task 267: a mixed run's bays of the twin hold
// the tube where its rover grips it, at other masts); where that is `scene`
// itself, as in every plan of one layout, nothing changes.
std::vector<std::string> WaysFaults(const LayoutScene& scene,
                                    const std::vector<const std::vector<std::unique_ptr<LayoutScene>>*>& bay_scenes,
                                    const BayRun& run, const Plan& plan, const VerifyOptions& options,
                                    std::string* least);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_WAYS_H_
