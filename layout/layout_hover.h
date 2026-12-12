// A wait at the approach pose: a line's optional field "wait_at_approach"
// (the owner's; layout/layout_line.h), and the one definition of it
// for the planner (layout/layout_plan.cc) and the verifier
// (layout/layout_replay.cc).
//
// The scheduler places a step as one block (its move, approach leg, work
// and retreat leg) and, where the block is not free of the other arms at
// its ready time, starts the whole of it 0.25 s later until it is. Without the
// field a wait can stand only before the move: an arm that brings a module
// to a place whose neighbour is still in the other arm's grip stays at the
// pallet, holding it, and leaves so as to arrive when the grip lets go.
//
// With the field a step that carries a part to its set (rail_set,
// module_set: a move with the part held, then the approach leg) may instead
// be split at the approach pose, where the arm is at rest already (the
// move ends with its settle there, and the leg starts from rest):
//   - the move starts at the block's ready time, or the fewest 0.25 s after
//     it at which the move, and the arm standing at the approach pose after
//     it, are free;
//   - the arm waits at the approach pose, holding its part, until its way
//     down is free: the fewest 0.25 s, then shortened within that last
//     step by halving it four times (to 1/64 s), each length tested;
//   - the approach leg, the work and the retreat leg follow as in the whole block.
// Every instant of the split block is tested as any block's is
// (Planner::Check: clearance_m + plan_pad_m from every other arm and what it
// holds, at every sample), the standing arm included. The approach pose is
// a leg's far pose (layout/layout_parts.h, Margins): no pair by design
// and no working zone there, so the part waits at the full clearance from
// everything.
// The split is taken only where it starts the work earlier than the block
// placed whole would; otherwise the block is placed whole, as without the
// field. The wait is written in the plan as any wait, with the reason "for
// <arm> to pass: <pair> at <t> s".
// Not split: a step whose wait before the move is for an order of work (a
// need of the scheduler's, such as a stop's second set after its first
// set's start) and not for an arm in its way; a take, a fastening, a
// parking move; a wait anywhere but at the approach pose.
//
// The verifier (R21) lets an arm wait at the approach pose between the
// move and the approach leg of one such step, in a layout with the field,
// and refuses the same plan against a layout without it.

#ifndef LAYOUT_LAYOUT_HOVER_H_
#define LAYOUT_LAYOUT_HOVER_H_

#include <cmath>
#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_plan_data.h"

namespace cell::layout {

// The halvings of the last 0.25 s of the wait.
inline constexpr int kHoverHalvings = 4;

// Whether a step of `kind` may wait at its approach pose in this layout: a
// rail_set or a module_set under line.wait_at_approach.
bool HoversAt(const Layout& layout, const std::string& kind);

// The approach segment of a block's segments (times from the block's start)
// before which the arm may wait: one that holds a part and follows a move
// holding it. -1: none.
int HoverApproach(const std::vector<Segment>& segs);

// `segs` with a wait of `wait_s` at the approach pose before segs[at]
// (HoverApproach's), every later segment as much later. The wait is of the
// approach's step, tool and held part; its reason is left empty.
std::vector<Segment> WithHover(const std::vector<Segment>& segs, int at, double wait_s);

// R21: the wait segs[g] stands at the approach pose between the move and the
// approach leg of one step, holding the part the leg holds.
bool WaitBeforeItsApproach(const std::vector<Segment>& segs, int g);

// The scheduler's choice for a block `b` (anything with `segs`) that is
// ready at `ready` and, placed whole, is free first at `whole` (ready plus a
// number of shift_s). `conflict_at(block, start)` is the scheduler's test of
// a block started at `start` (its answer has `any` and the instant `t` of
// the first conflict); `why(conflict)` words a wait's reason.
// Returns the start of the split block and leaves it in *out with its
// wait's reason, and in *before the reason of the wait before its move (""
// if it starts at `ready`); or returns `whole` with *out and *before as they
// were when no split starts the work earlier.
template <typename Block, typename ConflictAt, typename Why>
double HoverAtApproach(const Block& b, double ready, double whole, double shift_s,
                       const ConflictAt& conflict_at, const Why& why, Block* out,
                       std::string* before) {
  const int at = HoverApproach(b.segs);
  const int n = static_cast<int>(std::lround((whole - ready) / shift_s));
  if (at < 0 || n < 1) return whole;
  const double leg = b.segs[static_cast<size_t>(at)].t0;  // The approach's start in the block.
  auto with = [&](double wait_s) {
    Block h = b;
    h.segs = WithHover(b.segs, at, wait_s);
    return h;
  };
  // A start j shift_s after `ready` is dead once its move, or the arm
  // standing after it, is not free: a longer wait stands there too.
  std::vector<std::string> dead(static_cast<size_t>(n));
  std::vector<bool> is_dead(static_cast<size_t>(n), false);
  // The way down starts `total` shift_s late, at most the whole block's n
  // (and then only the shortening can gain).
  for (int total = 1; total <= n; ++total) {
    for (int j = 0; j < total; ++j) {
      if (is_dead[static_cast<size_t>(j)]) continue;
      const double s = ready + j * shift_s;
      double wait_s = (total - j) * shift_s;
      const auto c = conflict_at(with(wait_s), s);
      if (c.any && c.t < s + leg + wait_s) {
        is_dead[static_cast<size_t>(j)] = true;
        dead[static_cast<size_t>(j)] = why(c);
        continue;
      }
      // The way down is not free yet, whenever the move was made.
      if (c.any) break;
      // Free: the wait shortened within its last step.
      double least = wait_s - shift_s;
      for (int k = 0; k < kHoverHalvings; ++k) {
        const double mid = 0.5 * (least + wait_s);
        (conflict_at(with(mid), s).any ? least : wait_s) = mid;
      }
      if (j * shift_s + wait_s > (n - 0.5 / (1 << kHoverHalvings)) * shift_s)
        return whole;  // No earlier: the block whole.
      *out = with(wait_s);
      const auto last = conflict_at(with(least), s);
      out->segs[static_cast<size_t>(at)].reason =
          last.any ? why(last) : "for its way down to clear";
      *before = j > 0 ? dead[static_cast<size_t>(j) - 1] : "";
      return s;
    }
  }
  return whole;
}

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_HOVER_H_
