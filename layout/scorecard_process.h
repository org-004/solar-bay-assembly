// Process seconds of a bay of a committed plan, and how many of them are
// assumed (task 205; layout/scorecard.md, "Process seconds"). Program 1's P1
// asks how much of the planned figure rests on a process time with no source
// but our own estimate. A source is a vendor's cycle that includes feeding and
// engaging the part ("vendor_fed") or a measurement ("measured"); "ours" is
// assumed (layout/layout.h, ProcessBasisWords).
//
// A process second is a second of a segment of kind "work" of a step of the
// bay (its kind of work from the step's text: "take rail" rail_take, "set
// rail" rail_set, "bolt rail" strap_bolt, "take module" module_take, "set
// module" module_set, "locate", "pin", "swage", "take a pin magazine"
// pins_take, "tool change" tool_change), or of the bay's clamp event (the
// rover's align_s). Its class is the basis of the layout's work row of that
// kind and arm (the rover's align_s figure for the clamp; a tool change, which
// has no row, and a portal holder's clamp are ours): backed when the word is
// measured or vendor_fed, else assumed. Rows of one kind and arm whose words
// differ count as assumed.
//
// The critical path of bay b (run 198's rule) is walked back from the start
// of bay b+1's tube_in (the start of bay b's bay_out in the last bay) to the
// start of bay b's tube_in. At each point it takes a busy activity (a move,
// approach, work or retreat segment of an arm, or a rover event: tube_in,
// clamp, transfer, bay_out) that ends at the point, preferring the resource
// of the link before (an arm, or "rover"), then the resource that the wait of
// that resource ending at the point names (an arm in its reason, the rover for
// the tube, a transfer or the bay out), then the first in the plan's order of
// arms, the rover last. A wait is never on the path; the activity whose end
// released it is. When nothing ends at the point and the resource's wait
// ending there is "for X to pass", the path goes on in X's activity running
// at the point, and only its part before the point counts (a pass link). The
// links join with no gap, so the path's seconds are its span.
//
// Bays 1 and 2 of a back-to-back plan start with their clamp under the bay
// before's bay out, off the path; the scorecard states bay 0.

#ifndef LAYOUT_SCORECARD_PROCESS_H_
#define LAYOUT_SCORECARD_PROCESS_H_

#include <optional>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_plan.h"

namespace cell::layout {

// One link of the critical path, oldest first.
struct PathLink {
  std::string resource;      // An arm's name, or "rover".
  std::string kind;          // move, approach, work, retreat; tube_in, clamp, transfer, bay_out.
  int step = 0;              // The plan step it belongs to.
  double t0 = 0.0, t1 = 0.0; // The part on the path (t1 cut for a pass link).
  bool pass = false;         // Reached through a "for X to pass" wait.
};

// The seconds of one kind of process in the bay.
struct ProcessKind {
  std::string kind;          // A kind of work, tool_change or clamp.
  std::string basis;         // The row's word; "mixed" when its rows differ.
  bool backed = false;
  double all_s = 0.0, critical_s = 0.0;
};

struct ProcessSeconds {
  int bay = 0;
  double span_s = 0.0;       // The path's seconds: tube_in's start to the next's.
  int pass_links = 0;
  double all_s = 0.0, all_assumed_s = 0.0, all_backed_s = 0.0;
  double critical_s = 0.0, critical_assumed_s = 0.0, critical_backed_s = 0.0;
  std::vector<ProcessKind> kinds;  // WorkKinds() order, then tool_change, clamp; only those present.
};

// The critical path of bay `bay` by the rule above. Nothing, and *error set,
// when the plan has no tube_in of that bay or the walk finds nothing to take.
std::optional<std::vector<PathLink>> CriticalPath(const Plan& plan, int bay,
                                                  std::string* error);

// The process seconds of bay `bay` of the plan, all and on the critical path,
// each split by class and kind; seconds rounded to 6 decimals. Nothing, and
// *error set, when the walk fails or a work segment's step maps to no kind.
std::optional<ProcessSeconds> ComputeProcessSeconds(const Layout& layout, const Plan& plan,
                                                    int bay, std::string* error);

// Lines for score_layout: the totals and one line a kind.
std::string ProcessText(const ProcessSeconds& p, const std::string& title);

}  // namespace cell::layout

#endif  // LAYOUT_SCORECARD_PROCESS_H_
