// A give-way cycle in the scheduler (task 475; Planner::Schedule,
// layout/layout_plan.cc).
//
// When no ready block can be placed and the first one's conflict is with an
// arm that stands (it has no later block placed yet), the scheduler takes
// that arm's last block back and places it again only after the block it
// was in the way of ("giving way", Block::after). That helps when the block
// given way to can then start. It cannot when that block itself waits,
// through the arm order, its needs or a stage's transfer, for the block that
// gave way: the schedule then stops with every arm waiting ("the schedule is
// blocked"), one of them "after another block, not yet placed". Line Q's
// bay of 8 at seed 2 (task 430) did so in bay 1: nut_arm_0 back at its wait
// pose (step 83) stood 0.0530 m from module_arm_b's held module 6 (step 96)
// against the schedule's 0.053 (clearance_m + plan_pad_m); step 83 gave way
// to step 96, which waits for the tube's move to stage 5, which waits for
// every arm at its wait pose: step 83 again.
//
// StuckGiveWay finds such a cycle in a schedule that cannot go on: an
// unplaced block ordered after a block that is not placed either. Its pair
// (the block given way to, the arm that gave way) is then resolved: the
// whole bay is scheduled again with that block held from that arm, while the
// arm stands, at clearance_m, the verifier's own limit, instead of
// clearance_m + plan_pad_m. The pad is the scheduler's room over the
// verifier; a move is planned against the other arms at their wait poses at
// clearance_m + plan_pad_m at its RRT's edge points, and its timed path may
// pass a little nearer between them, at samples that the joint clock of a
// later bay lands on. The verifier checks every instant the scheduler does
// (the joint clock's), so a plan so resolved is verified as any other. A
// cycle whose conflict is under clearance_m stays blocked (each pair is
// resolved once). A schedule that never meets a cycle is not changed.
#ifndef LAYOUT_LAYOUT_GIVE_WAY_H_
#define LAYOUT_LAYOUT_GIVE_WAY_H_

#include <utility>
#include <vector>

namespace cell::layout {

// The first unplaced, in-range block (by index) that gave way to a block
// that is not placed: {that block, the block it gave way to}, or {-1, -1}.
// Block: any type with `in_range`, `placed` and `after` (an index or -1).
template <typename Block>
std::pair<int, int> StuckGiveWay(const std::vector<Block>& blocks) {
  for (int k = 0; k < static_cast<int>(blocks.size()); ++k) {
    const Block& b = blocks[k];
    if (b.in_range && !b.placed && b.after >= 0 && !blocks[b.after].placed) return {k, b.after};
  }
  return {-1, -1};
}

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_GIVE_WAY_H_
