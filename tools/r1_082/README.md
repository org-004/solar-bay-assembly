# Run 082: a borrower that follows the owner into a shared module (branch only)

`follow_owner` (opt-in layout field, `docs/layout.md` § `follow_owner`, `Planner::Follow` in
`src/layout_plan.cc`): when the scheduler would hold a pin arm's hole step for the arm working
on the same module, the block's fixed part (approach, work, retreat) is checked for its earliest
start, and its move is planned again against the owner's timed poses for earlier starts.

`candidates/`: `_last6_b4_follow` (run 080's `_last6_b4` with the field) and `_follow` (v25 with
the field and `sample_s` 0.05). `plan1.sh` / `plan2.sh` plan one / two bays on one core from a
copied `plan_layout.runfiles` (`BIN` names the binary); `results/*.txt` are `--summary` output
with `PLAN_DEBUG`'s `follow:` lines (the per-move cost lines removed).

## The probe (R1), `_last6_b4_follow`, `sample_s` 0.05, seed 1

| bay | B's swage 6/1 ready | held to (C in the way) | fixed part may run from | earliest gain | a move against C's poses |
|---|---:|---:|---:|---:|---|
| 0 | 344.38 s | 356.88 s (B link 3 to C link 1, 0.0128 m at 347.20 s) | 359.81 s | **0.75 s** | none, any start (goal not free against C) |
| 1 | 343.16 s | 355.66 s (B link 3 to C link 1, 0.0057 m at 346.00 s) | 358.59 s | **0.75 s** | none, any start |

(Bay 1's times are on its own clock.) What stops it: on the approach to hole 6/1, B's arm links 2
and 3 overlap pin arm C's base and link 1 (to -0.155 m) while C works its swages on module 6 from
its carriage on the shared beam; the overlap lasts until 0.75 s before the start the scheduler
already finds (`results/l6f_geo.txt`). The approach is a fixed leg, not a planned move, so no
path for the move can start B more than 0.75 s earlier: the R1 stop (no start more than 3 s
earlier). The screen (R3) and R4 were not run.

v25 with the field, one bay: 401.85 s, verifies, release 356.85 to 361.85 s, as v25
(`results/v25f_bay1.txt`): no hold there meets the field's condition with a gain.
