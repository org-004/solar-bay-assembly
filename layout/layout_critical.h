// The critical path of a committed plan (run 055): for each bay, the chain
// of steps that ends at the bay's release, walked back from the release,
// and for each link why it starts when it does. Worked out from the plan's
// own times and the scheduler's rules (layout/layout_plan.h, "The schedule";
// layout/layout_bays.h), never from the reasons the scheduler wrote on its
// waits: it plans nothing and changes nothing.
//
// A block is what the scheduler places at once: the run of an arm's
// segments of one step between two waits (a step whose arm parks first has
// two, the parking move and the rest). A block of step n of arm A, starting
// at s, may start no earlier than each of
//   arm     the end of A's block before it (A's previous step);
//   need    what step n needs, by the scheduler's rules: a strap bolt its
//           rail's set (the end of the set's work), a hole step its
//           module's set (the end of its work) and the hole step before it
//           in the module's order of holes (its end), the first module take
//           every strap bolt (or, "after_their_rails", the bolts of its two
//           rails; "take_ahead": no bolt, and a module set the bolts of its
//           two rails); a tool change or magazine take of phase "modules", just
//           in time, what A's next hole step needs;
//   clamp   for a step that touches the tube or the bay (TouchesTheBay) and
//           for a parking move, the end of the bay's clamp (in a later bay
//           no earlier than the end of the bay before's bay_out, ArmShift);
//   early   for the first block of an arm in a later bay, the start of the
//           bay's tube_in or the end of the bay before's bay_out, whichever
//           is later (R10).
// The latest of these is the block's ready time, and the one that is
// latest is the link before it in the chain (ties: a need, then the clamp
// or the boundary, then the arm). A block that starts after its ready time
// waited; the wait is named:
//   way     an arm in its way: with the block put k 0.25 s earlier (the
//           scheduler's step of delay), measured at the scheduler's
//           instants (every sample_s of the block and of the plan clock)
//           through InstantDistances, an other arm comes within
//           clearance_m + plan_pad_m of it; the way is the k 0.25 s back
//           from the start, without a break, at which one does, and the
//           arm named is the first found at 0.25 s;
//   hold    the rest of the wait, which the plan's times do not explain
//           (its text still names the torque bound's order, which is gone,
//           so that the printed chains stay as they were).
// The events: the release starts at the end of the bay's last block of
// phase "modules"; the clamp follows the tube_in; a later bay's tube_in
// starts once the bay before's bay_out has ended (one rover takes both
// ways); the bay before's bay_out starts
// at its release's end, later by a wait while an arm is in the bay's way.
// The walk stops at the bay before's release (bay 0: at its tube_in), so a
// chain runs from that release's end to its own release's end: in a later
// bay, the time between the two bay_outs' ends where bay_out follows the
// release at once.
//
// Every link covers the time from the end of the wait before it to the
// moment its successor may start (a set's end of work for a need of
// work_end, else the block's end), and the links and the waits join with
// no gap: the chain's seconds are its span. Each link's seconds are split
// by the kind of its segments: motion (move, approach, retreat) and work
// (slowed_s, of the torque bound that is gone, stays 0); a wait inside a block (none in
// these plans) and the named waits count as wait.
//
// Staged work (layout/layout_plan_stages.h) adds the scheduler's rules of
// stages: a block of a later stage may start no earlier than
//   transfer  the end of the tube's move to its stage (an event
//             "transfer N to stage S"), which starts once every arm has
//             ended every block of the stages before it (the latest of
//             those, the transfer before or the clamp is its link before;
//             a later start is a hold);
// the first module take of each stage needs that stage's strap bolts (not
// the bay's), and a module set needs the stage's magazine parks (an arm's
// park after its pin magazine take, a block of its next step). The magazine
// take itself is not put just in time in staged work.
// Under first_rail_early (layout/layout_ways.h) a stage's first rail take
// may start at its transfer's start (bay 0's first at the tube_in's start),
// and the rail's set then waits for the transfer's end; under
// ways_when_clear a transfer whose start falls inside an arm's "back to
// wait" block links to that block, handed over when it is clear of the way.

#ifndef LAYOUT_LAYOUT_CRITICAL_H_
#define LAYOUT_LAYOUT_CRITICAL_H_

#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"

namespace cell::layout {

// One link of a chain.
struct ChainLink {
  std::string what;  // The step's (or "release", "bay_out", ...).
  std::string arm;   // "" for an event.
  int step = 0;      // Its number in the plan.
  bool event = false;
  double start = 0.0;      // When the block (or event) starts.
  double end = 0.0;        // When its successor in the chain may start.
  double block_end = 0.0;  // When the block (or event) ends.
  // Why it starts then: "arm", "need", "clamp", "early", "tube", "holder",
  // "bay_out", "release", "modules" (the release), "transfer" (staged: the
  // tube's move to its stage), "stage" (a transfer: its stages before are
  // done), "root"; and the wait
  // before it, if any: "way", "hold", "way+hold" or "" (none).
  std::string cause;
  std::string wait_cause;
  double wait_s = 0.0;               // start - the end of the link before it.
  double way_s = 0.0, hold_s = 0.0;  // Its parts; way_s + hold_s = wait_s.
  std::string by;                    // way: the arm (or "the tube") in its way.
  std::string text;                  // The reason in words.
  // The split of [start, end].
  double motion_s = 0.0, work_s = 0.0, slowed_s = 0.0, inner_wait_s = 0.0;
};

// What one arm (or the events, arm "") spends on a chain.
struct ChainArm {
  std::string arm;
  double motion_s = 0.0, work_s = 0.0, slowed_s = 0.0, wait_s = 0.0;
  int links = 0;
};

struct CriticalChain {
  int bay = 0;
  double from_s = 0.0;           // The root's end (0 for bay 0).
  double to_s = 0.0;             // The release's end.
  std::vector<ChainLink> links;  // From the root's successor to the release.
  std::vector<ChainArm> arms;    // In order of first appearance.
  // The other arms' ends: for each arm but the last block's, the end of its
  // last block of phase "modules" in the bay and the span of the chain
  // that ends there (from the same root); latest first.
  struct Next {
    std::string arm;
    int step = 0;
    std::string what;
    double end = 0.0;
    double span_s = 0.0;
    // The last link it shares with the chain of the release, and its end in
    // this chain: a lever before it shortens both chains.
    int shared_step = 0;
    double shared_until = 0.0;
  };
  std::vector<Next> next;
};

// The chain of each bay of the plan the player plays (layout/layout_plan.h,
// PlanPlayer, of `layout`'s scene and the checker's `report`). Returns an
// empty list and sets *error when the plan cannot be read so (a step not
// found, a bay without its release).
std::vector<CriticalChain> CriticalChains(const Layout& layout, const CheckReport& report,
                                          const LayoutScene& scene, const PlanPlayer& player,
                                          std::string* error);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_CRITICAL_H_
