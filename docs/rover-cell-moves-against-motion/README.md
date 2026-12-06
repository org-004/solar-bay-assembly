# Moves planned against the other arms' timed motion: a negative result (task 230)

Base: main at d3cff68, v41 chosen (`rover_cell_v13`, twin `rover_cell_v13_m8`; committed seed-1
plans 414.51 s at 9 and 377.11 s at 8, bay 0 alone 418.53 and 384.75 s, 46.57 s a module).
The lever: an opt-in layout field `moves_against_motion` under which a block that the scheduler
holds 1 s or more for another arm to pass has its moves planned again against the other arms
where the schedule has them over the move's window, and is kept if it then ends sooner.

**In short.** Screened on bay 0, seed 1, the field takes **0.75 s off bay 0 at 9 and 0.50 s at 8**,
both from one rail-setter move (module_arm, step 72, stage 2). **No pin-arm block gains.** That is
under the task's 1 s dead-end threshold at both types, so no three-bay plan was made (R3, R4) and
the code stays on the branch `org/230-pin-arms-planned-against` (0322423). The pin arms' holds on
v41 come from where the arms *stand and work*, not from their paths: with the held block's moves
made transparent to every other arm (a perfect re-planned path of the same duration), each held
pin-arm block could have started only 0.00-1.75 s sooner (`held_bound_v13.txt`).

## Bay-0 screens (seed 1; `--bays 1`; bay 0 is planned exactly as a one-bay plan)

| layout | modules | field | bay 0 (s) | stage 1 / 2 / 3 (s) | change (s) | pin waits on the path (s) | complete, least clearance |
|---|---:|---|---:|---|---:|---:|---|
| rover_cell_v13 | 9 | off (committed plan) | 418.53 | 149.84 / 114.04 / 127.58 | | 85.00 | yes, 0.0500 m |
| rover_cell_v13 | 9 | on | **417.78** | 149.84 / 113.29 / 127.58 | **-0.75** | **84.25** | yes, 0.0500 m |
| rover_cell_v13_m8 | 8 | off (committed plan) | 384.75 | 149.11 / 118.03 / 90.53 | | 45.50 | yes, 0.0500 m |
| rover_cell_v13_m8 | 8 | on | **384.25** | 149.11 / 117.53 / 90.53 | **-0.50** | **45.00** | yes, 0.0500 m |

"Pin waits on the path": `docs/rover-cell-v41-time/account.py`'s term "pin arms waiting on the
path" for bay 0 (`account_v13_mm.md`, `account_v13_m8_mm.md`; the base figures are 234's
`account_v13*.md`). The 0.75 s that leave it at 9 are stage 2's path being shorter, not a pin
arm re-planned. Pin-arm waiting left: 37.25 / 2.00 / 45.00 s at 9, 32.25 / 6.25 / 6.50 s at 8.

Which blocks were re-planned (`replans.txt`, PLAN_DEBUG): at 9, 11 held blocks tried (up to 3 windows each);
only step 72 (module_arm, 1.00 s sooner) is found and kept. Every pin-arm attempt fails with its
goal (the next hole's approach pose) not free against the other arms over the window: the
other pin arm is working at the neighbouring module.

## Why: what holds the pin arms

`held_bound_v13.txt` (patch `held_bound.patch` on 0322423): for each held block at 9, the
earliest start at which the block meets no other arm *outside its moves* (approach, work,
retreat, standing at its end pose). That is the most any re-planned path of the same duration
could give that block:

| step | arm | held (s) | bound gain (s) |
|---:|---|---:|---:|
| 60 | pin_arm_c (magazine take; bolt_arm passing) | 26.75 | 1.75 |
| 52 | pin_arm_a | 10.50 | 0.50 |
| 111 | pin_arm_a | 2.00 | 0.25 |
| 106 | pin_arm_b | 2.25 | 0.50 |
| 148 | pin_arm_b | 4.75 | 0.50 |
| 150 | pin_arm_b | 2.25 | 0.00 |
| 170 | pin_arm_c (swage 6/3; pin_arm_b at module 7) | 16.00 | 0.75 |
| 171 | pin_arm_a (swage 7/1; pin_arm_c) | 31.75 | 0.75 |
| 172 | pin_arm_c (swage 7/3; pin_arm_b at module 8) | 28.25 | 0.75 |

Stage 3's 44 s of pin waiting is pin_arm_c and pin_arm_a waiting for pin_arm_b to finish module 8's
pins: for 17 s pin_arm_c's swage 7/3 *retreat pose* is in pin_arm_b's way (the scheduler holds an
arm at its end pose until its next block), then its *work* at 7/3, and only the last 7-8 s its
move. That is the split and order of the holes (out of scope here), not the planner's paths.

Two oracles (`oracle.patch`, physically invalid, plans refused by the verifier) bound every
path-level lever on bay 0:

| oracle | 9: bay 0 (s), change | 8: bay 0 (s), change | stage changes at 9 |
|---|---:|---:|---|
| the moving arm's own moves meet nothing (`PLAN_ORACLE=self`) | 410.69, -7.84 | not run | -5.84 / -1.25 / -0.75 |
| no move meets anything, either side (`PLAN_ORACLE=1`) | 409.94, -8.59 | 376.66, -8.09 | -6.09 / -1.50 / -1.00 |

At 9 the oracle's stage 1 gain is the rail setter's (module_arm step 7, held 5.25 s by pin_arm_c,
whose own magazine take is held by bolt_arm); stage 3, where the pin side binds, moves 0.75-1.00 s
even when no move can meet anything. Pin waits on the path under the all-moves oracle: 50.50 s at
9, 11.50 s at 8 (from 85.00, 45.50), the rest work and standing poses.

## The pin side's floor against the plan (field on; `pin_floor.py`, 234)

| type | stage | plan span | floor free | floor as set | plan's split as set | plan - best as set |
|---|---:|---:|---:|---:|---:|---:|
| 9 | 1 / 2 / 3 | 149.84 / 113.29 / 127.58 | 71.05 / 72.09 / 61.93 | 127.77 / 99.97 / 95.39 | 130.10 / 102.52 / 104.16 | 22.07 / 13.32 / 32.18 |
| 8 | 1 / 2 / 3 | 149.11 / 117.53 / 90.53 | 71.23 / 72.09 / 43.51 | 127.20 / 99.57 / 69.16 | 129.32 / 102.63 / 71.17 | 21.90 / 17.96 / 21.38 |

Sums: 9: plan 390.70, floor as set 323.13; 8: plan 357.17, floor as set 295.93 s
(`pin_floor_v13_mm.md`, `pin_floor_v13_m8_mm.md`). The floor knows no arm-to-arm clearance; at 9,
stage 3's 32.18 s over the floor as set is 8.77 s of split (104.16 vs 95.39) and 23.42 s more in the plan
(127.58 vs 104.16), mostly the pin arms in each other's way at their work, which this lever does not reach.

## Field off

With the field off the branch's planner replans v41 at 9 and 8 (three bays, seed 1)
byte-identically to `rover_cell/plans/rover_cell_v13.json` (414.51 s) and
`rover_cell/plans/rover_cell_v13_m8.json` (377.11 s): `cmp` equal.

## Commands

```
git checkout org/230-pin-arms-planned-against   # 0322423: the field, layout/layout_timed.*
bazel build --config=agent //layout:plan_layout
# a copy of the layouts with "moves_against_motion": true, named rover_cell_v13_mm, rover_cell_v13_m8_mm
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=/tmp/lay PLAN_DEBUG=1 ../../plan_layout rover_cell_v13_mm --bays 1 --seed 1 --threads 3 \
    --summary --out /tmp/out/v13_mm_b0.json 2> /tmp/out/v13_mm_b0.err   # 450 s on 3 cores, 3 GB
cd -
python3 -I docs/rover-cell-v41-time/account.py /tmp/out/v13_mm_b0.json \
    docs/rover-cell-v41-time/bound_v13.txt rover_cell/bound/rover_cell_v13.json
python3 -I docs/rover-cell-v41-time/pin_floor.py /tmp/out/v13_mm_b0.json /tmp/lay/rover_cell_v13_mm.json
python3 docs/rover-cell-moves-against-motion/held.py rover_cell/plans/rover_cell_v13.json \
    /tmp/out/v13_mm_b0.json 418.5   # moves re-planned, passing waits by arm
# bounds: git apply docs/rover-cell-moves-against-motion/{held_bound,oracle}.patch, rebuild,
# PLAN_ORACLE=self|1 on rover_cell_v13 --bays 1
```

| File | What it is |
|---|---|
| `screen_*.txt`, `oracle_*.txt` | `plan_layout --summary` of each bay-0 plan (oracle faults left out) |
| `account_*.md`, `pin_floor_*.md` | 234's account and pin floor of the field-on plans |
| `replans.txt` | Each re-plan attempt: instants in its window, and found or why not |
| `held_bound_v13.txt`, `held_bound.patch` | The per-block bound above, and the probe that printed it |
| `oracle.patch` | The two oracles |
| `held.py` | Moves whose path changed between two plans, and each arm's passing waits |
