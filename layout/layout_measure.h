// The distances of a plan's cell at instants (layout/layout_plan.h,
// InstantDistances) and R22 along a plan's schedule, the verifier's
// (layout/layout_replay.cc); out of it since run 206.

#ifndef LAYOUT_LAYOUT_MEASURE_H_
#define LAYOUT_LAYOUT_MEASURE_H_

#include <vector>

#include "layout/layout_player.h"

namespace cell::layout {

// R21 (run 029): the wait segs[g] stands at the pose of the work just
// before it and just after it, between two work steps at one pose (the
// locate, pin and swage of one hole): it is part of that work. Between the
// work and its retreat it is so only where `retreat_held` (the step of that
// work is HeldAtWork in its layout, layout/layout_line.h: runs 303, 304); the
// measurer's near pairs leave it true, the verifier gives the layout's answer.
bool WaitAtItsWork(const std::vector<Segment>& segs, int g, bool retreat_held = true);

// R22 along the schedule up to `end`, and the least distances and joint
// margins, into `r`. `scene_of`: each bay's first scene; the bay in the
// holder or going out is measured in its own (a mixed run's bays are of
// two layouts, run 206).
void ScheduleDistances(const std::vector<const LayoutScene*>& scene_of, const BayRun& run,
                       const Plan& plan, const VerifyOptions& o, double end, VerifyReport* r);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_MEASURE_H_
