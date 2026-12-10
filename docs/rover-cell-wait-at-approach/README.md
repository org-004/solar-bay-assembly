# A wait at the approach pose: the second module arm carries at once and waits above its place

The owner watched the film (2026-12-09) and saw the second module arm stand at the pallet with its
module until the first arm had finished, and only then carry. The cause was in the scheduler: a
step (carry, approach leg, set, retreat) was one rigid block, and a block in another arm's way was
started 0.25 s later until the whole of it was free, so a wait could only stand before the carry.
The owner: a step should not be one block when only its end is in the way.

This is the scheduler able to do it, proved, and measured on v57's cell (line K with its rails
taken as they lie and its moves rounded, `rover_cell_line_k_seat_rails_round`). It is an opt-in
field; nothing is registered (no change to `rover_cell/versions.json`, the landing films or the
README clips). **What it buys: 0.067 s a module on seed 1 and 0.020 s on seed 2, not beyond the
seeds' spread (v57's own mix moves 0.068 s between the two seeds).** What it changes for certain:
every stop's second module is seated 3.16 to 3.18 s after the first (v57: 3.16 to 3.41 s), and
the arm that sets it stands above its place, not at the pallet.

## The rule (`line.wait_at_approach`, `layout/layout_hover.h`)

An optional boolean of a line (`layout/layout_line.h`, with the line's other fields; absent or
false, every plan is as before). With it, a `rail_set` or `module_set` whose block, placed whole,
had to start later than its ready time for another arm in its way may be split at its approach
pose, where the arm is at rest already (its carry ends with its settle there):

- the carry starts at the block's ready time, or the fewest 0.25 s after it at which the carry and
  the arm standing at the approach pose after it are free;
- the arm waits at the approach pose, holding its part, until its way down is free: the fewest
  0.25 s, then shortened within that last step by halving it four times (to 1/64 s);
- the approach leg, the work and the retreat leg follow unchanged.

Every instant of the split block is tested as any block is (`Planner::Check`: `clearance_m +
plan_pad_m` from every other arm and what it holds, at every sample), the standing arm included.
The split is taken only where the work then starts earlier than with the block whole. The wait is
written as any wait, with the reason "for <arm> to pass: <pair> at <t> s".

Not split: a wait for an order of work (`for step N ...`, such as a stop's second set after the
first set's start), a take, a fastening, a parking move; a wait anywhere but at the approach pose;
a move slowed or stopped in mid-path (out of scope: the wait stands only where the arm rests).

## What it is tested against

The verifier (R21 in `layout/layout_replay.cc`) accepts a wait inside a step only between its
move and its approach leg, at the pose where the move ended and the leg starts, holding the leg's
part, and only in a layout with the field. The replay samples the standing arm like any other
segment. Tests:

- `//layout:layout_hover_test` (8 cases, a world of time windows): which steps may split, the
  block split at its approach with every later segment as much later, R21's predicate true only
  for that wait (not one off the pose, empty-handed, across two steps, or before the move), the
  scheduler's choice (the way down taken: carry at once, wait above; the move in the way: later
  move, rest of the wait above; the pose above taken: wait before the move; no gain: no split).
- `//layout:verify_hover_test`: the candidate's committed plan verifies; module_arm_a waits above
  its place 10 times at 9 (none in v57), each with a reason naming an arm; no set starts later than
  in v57; its module keeps at least 0.1204 m from module_arm_b's module and 0.2834 m from its
  gripper while it stands there. The verifier's own samples of one such wait (226 samples) measure
  the standing arm against all 9 other arms and the cell, least 0.0700 m, no working-zone pair;
  asked for a clearance 2 mm above that, it refuses the plan with faults inside the wait; the same
  wait moved past the approach leg, onto the work pose, is refused ("stands neither at the arm's
  wait pose ..."); the plan against the layout without the field is refused the same way.
- With the field absent, every committed plan re-plans byte-identically and verifies:
  `//layout:plan_replay_weekly_test` passed on the landed tree (`tools/check.sh`).

## The candidates and the figures (task 444, R3)

`rover_cell_line_k_seat_rails_round_hover` and `_m8`: v57's cell and its twin of 8 with the field
and nothing else changed (`make_hover.py`, then `rover_cell/bay_count/make_m8.py`). Three bays
back to back at 9 and at 8, seeds 1 and 2. Seed 1's plans are the committed ones
(`rover_cell/plans/`, scored on their cards); seed 2's are in `seed2/` (`plan_layout <name>
--seed 2`), v57's beside them. Read them with `python3 -I docs/rover-cell-wait-at-approach/waits.py`.

| | v57 s1 | hover s1 | v57 s2 | hover s2 |
|---|---|---|---|---|
| cycle at 9, s | 114.14 | 113.33 | 113.78 | 113.66 |
| cycle at 8, s | 105.34 | 105.02 | 104.55 | 104.33 |
| mix, s a module | 12.911 | 12.844 (−0.067) | 12.843 | 12.823 (−0.020) |
| second module seated after the first, at 9 (12 stops) | 3.31 (3.17–3.41) | 3.17 (3.16–3.18) | 3.24 (3.16–3.35) | 3.17 (3.16–3.17) |
| the same at 8 (9 stops) | 3.27 (3.18–3.40) | 3.17 (3.16–3.18) | 3.27 (3.16–3.38) | 3.17 (3.16–3.18) |
| module_arm_a at 9: waits before the carry (n, mean, range) | 12, 3.81 (0.25–5.49) | 11, 2.08 (0.29–4.02) | 12, 3.95 (0.25–5.65) | 11, 2.10 (0.30–3.15) |
| module_arm_a at 9: waits at the approach pose | 0 | 10, 2.11 (0.05–2.56) | 0 | 11, 2.13 (0.22–2.48) |
| module_arm_a at 8: waits before the carry | 9, 3.04 (0.25–4.00) | 8, 0.89 (0.01–1.57) | 9, 3.01 (1.00–4.90) | 8, 1.38 (0.00–3.04) |
| module_arm_a at 8: waits at the approach pose | 0 | 9, 2.14 (0.19–2.56) | 0 | 7, 2.15 (0.83–2.59) |
| rail_arm_0 at 9 / 8: waits before the carry | 15, 2.85 / 15, 2.30 | the same | 15, 3.02 / 15, 2.12 | the same |
| rail_arm_1 at 9 / 8: waits before the carry | 14, 2.67 / 9, 2.50 | the same | 14, 2.73 / 9, 2.34 | the same |
| rail arms, module_arm_b: waits at the approach pose | 0 | 0 | 0 | 0 |
| standing module to module_arm_b's module / gripper, m (9 and 8) | — | 0.1204 / 0.2834 | — | 0.1204 / 0.2834 |
| check rows failed (of 951) | 0 | 0 | 0 | 0 |
| least clearance, m (≥ 0.05), 9 / 8 | 0.0530 / 0.0530 | 0.0531 / 0.0531 | 0.0530 / 0.0530 | 0.0530 / 0.0530 |
| least arm to arm, m, 9 / 8 | 0.0541 / 0.0549 | 0.0540 / 0.0560 | 0.0530 / 0.0530 | 0.0530 / 0.0530 |
| least work clearance, m (≥ 0.015) | 0.0189 | 0.0189 | 0.0189 | 0.0189 |
| motor torque ratio (≤ 0.88) | 0.87 | 0.87 | 0.87 | 0.87 |
| least joint margin, deg (≥ 5) | 8.65 | 8.65 | 8.65 | 8.65 |

module_arm_b, which sets each stop's first module, never waits with a module in hand. Means and
ranges are of the waits that are there (a carry with no wait is not counted). The standing
distances are the same in every plan: the arm stands at the same approach pose each time.

**Is there a gain beyond the seeds' spread? No:** the same-seed gains (−0.067 and −0.020 s a
module) are of one sign but no larger than v57's own move between seeds (0.068 s), and the
library's line N spread is 0.43 s over seeds 1-3.

Why it is small, from the plans: the second module may not come within 0.053 m of the first
while the first arm grips it, and the first arm lets go 3.0 s after seating, when its tack rivets
are set. In v57 the second arm's way down already started −0.15 to +0.10 s from that release
(`waits.py`: "the second module's way down starts after the first is let go"); with the field it
starts at −0.16 to −0.14 s in every stop: only the 0.25 s shift's residue was there to win.

## The rail arms (R6): why no rail carry is split

Both rail arms wait before most carries (2.12 to 3.02 s a carry), but none of that wait is of the
kind the rule frees:

- for the tube (`while the tube moves ...`, `for the tube to come in ...`) and for order
  (`for step N (set module k) by module_arm_b`, `held_after_swing`): about two thirds of it;
  order waits are not split (below). At 9, seed 1, they are 78 % (rail_arm_0) and 93 %
  (rail_arm_1) of the waits before the carry;
- for module_arm_b to pass (10 and 6 carries at 9): the rule was tried on each of these 16 blocks
  and refused every start. Traced at 9, seed 1 (a print in `HoverAtApproach`, not kept): of the
  49 conflicts it met, 48 lie inside the rail's 1.79 s carry (0.81 to 1.56 s into it: the rail
  arm's carry crosses module_arm_b carrying its module) and one where the rail arm would stand at
  the approach pose. The carry itself is in the way, not the way down. For the module arm the
  same trace splits 10 of 12 blocks and finds no gain in 2.

So the same rule frees no rail carry, and no code was changed for them.

## Waits for order (R7)

What splitting them would take: a set's ready time is one instant in `Planner::Schedule`, the
latest of its arm's last block and its needs (`needs_of`, `LineSetBefore`). The carry could start
at the arm's own ready time only if the scheduler kept the two apart (arm free; the order's need)
and held the approach leg, not the carry, to the need. That is a change to how `layout/layout_plan.cc`
computes readiness, a file at its size cap.

What the plans say it could buy: nothing worth it. In v57 the second module arm waits for order
before 11 of 12 carries at 9 (17.2 s in all); its way down then starts 1.47 s later in all than
the earliest it starts after a wait above (0.88 s at seed 2). With the field those order waits are
still there but cost 0.01 s or less per three bays at 9 and at 8, both seeds: the arm carries
after the order is met and still arrives in time to wait above its place. No code was changed.

## What it does not do

- It does not move the second seat earlier than the first arm's release: the 3.2 s between the
  two seats is the rivets' set time and the 0.053 m held to a module another arm grips (C16, task
  443's tack pattern; both out of scope here).
- It does not split order waits, takes, fastenings or parking moves, nor slow a move in mid-path.
- It is not on the chosen line (task 409's), not in physics, not in the fault count; a later task
  takes v57's levers to the chosen line together.

## Files

- `layout/layout_hover.{h,cc}`: the rule; `layout/layout_plan.cc` calls it (no line added),
  `layout/layout_replay.cc` (R21) accepts the wait.
- `make_hover.py`: writes the candidate from v57's layout; `waits.py`: the figures above.
- `seed2/`: the seed-2 plans of both cells, for `waits.py` (not read by any test).
