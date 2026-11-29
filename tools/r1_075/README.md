# Run 075: the scheduler gap after a borrowed swage

The candidates are run 073's (`tools/r1_073/candidates`, `..._a2_b2`, `_s2`, `_s3`).
`plan.sh <runfiles copy> <prefix> <tag>...` plans them three bays (`BAYS=2` for two) from a
copied `plan_layout.runfiles`, one at a time. `land.py` writes the landed layout
`..._pallet_near_borrowed_early` and its plan from seed 1's plan. `results/`:
`new_<tag>.log` the fixed planner's summaries (seeds 1-3, all verify), `old2_a2_b2.log` the
planner before the fix on two bays (the fault at 355.25 s, step 166, reproduced),
`landed.margins`, `landed.torque` and `landed.chain` of the committed plan.
