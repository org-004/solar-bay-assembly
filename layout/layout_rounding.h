// A move's own rounding (the layout's "move_rounding", layout/layout.h).
//
// The planner's search gives a move a polyline of waypoints, each edge free by
// R16's test (layout/layout_plan.h). Trajectory::Plan (arm/path_timing.h)
// rounds each corner within the plan's max_deviation, 0.002 rad, small enough
// that the rounded path needs no test of its own; within it a sharp corner is
// a stop. A layout with move_rounding lets a move's corners be rounded more:
// the rounded path leaves the polyline, so it is tested itself, piece by
// piece, by the test the edges passed, and the move takes the rounding only
// if that path is free and quicker. The verifier tests it again
// (layout/layout_replay.cc), in the same world.

#ifndef LAYOUT_LAYOUT_ROUNDING_H_
#define LAYOUT_LAYOUT_ROUNDING_H_

#include <cstdint>
#include <string>
#include <vector>

#include "arm/rrt.h"
#include "layout/layout_plan_data.h"

namespace cell::layout {

// Whether the path Trajectory::Plan builds through `path` within
// f.max_deviation is free: every straight piece by EdgeIsFree at
// f.edge_resolution and the motion's weights, and every blend at its ends
// and at points along it no farther apart than f.edge_resolution by the same
// weights. False if the path cannot be built. Counts into *queries.
bool RoundedPathIsFree(const std::vector<Config>& path, const ArmMotion& motion,
                       const PlanFigures& f, const IsFree& is_free, std::int64_t* queries);

// The path with each corner moved out of its turn by `out` (rad of joint
// space): a waypoint that is not an end goes to w + out * unit(in - out),
// `in` and `out` the unit directions into and out of it; a waypoint the path
// goes straight through, or back on itself at, stays. Why: a shortened path
// turns where it meets what it goes round, which is then on the inside of the
// turn, where a blend would cut; moved out by the blend's reach, the rounded
// path passes where the corner was.
std::vector<Config> CornersOut(const std::vector<Config>& path, double out);

// Gives a move its rounding: of most, most / 2, most / 4 ... above twice
// f.max_deviation (each to the plan file's six decimals), each with the path as it is and with its corners out by
// the same (CornersOut, kept only inside the motion's range with every edge
// free), the candidate whose MoveDuration is least among those whose rounded
// path is free (RoundedPathIsFree), if that is less than the path's duration
// within f.max_deviation. Then *path is that candidate's and its rounding is
// returned; else *path is unchanged and 0 is returned (the figures' own): so
// for a path without a corner or `most` not above f.max_deviation.
double RoundMove(std::vector<Config>* path, const ArmMotion& motion, const PlanFigures& f,
                 double most, const IsFree& is_free, std::int64_t* queries);

// The index of the quickest of `paths` (the layout's path_tries), each given
// its rounding first (RoundMove, which may change it) and timed with it; the
// first of equals, -1 if none can be timed. *rounding is that path's. With
// `most` 0 it is QuickestPath and *rounding 0.
int QuickestRounded(std::vector<std::vector<Config>>* paths, const ArmMotion& motion,
                    const PlanFigures& f, double most, const IsFree& is_free, double* rounding);

// What is wrong with a move's rounding, "" if nothing or it has none: the
// layout has move_rounding (`most`) and the rounding is at most it, and the
// path rounded within it is free (RoundedPathIsFree). The verifier's.
std::string RoundingFault(const Segment& segment, const ArmMotion& motion, const PlanFigures& f,
                          double most, const IsFree& is_free, std::int64_t* queries);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_ROUNDING_H_
