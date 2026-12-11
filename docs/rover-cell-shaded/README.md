# The shaded line: line Q with SAXM cups without its canopy (task 493)

The cell is assumed to work in shade set up on site, which is not part of the product and is not drawn
(the owner, 2026-12-10; the sentence the README's rover-cell section and `rover_cell/progress.md` are
written from is `rover_cell/versions/directions.json`'s `assumed`). This line is line Q with SAXM cups
(task 484, v61) without task 430's shade canopy: no masts, roof or skirts on the decks (1,550.3 kg a
platform), and no ceiling on the arms (the canopy's `ceiling_m` 3.45). Nothing else changes.

    python3 -I docs/rover-cell-shaded/make_line_shaded.py      # rover_cell/layouts/rover_cell_line_q_shaded.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_q_shaded

Both types re-planned (seed 1 committed in `rover_cell/plans/`, summaries `seed1_*.txt`; seed 2
`seed2_*.txt`; mixed runs `docs/rover-cell-line-mixed/rover_cell_line_q_shaded_{999888,888999}.txt`),
physics on bay 0 of both types (`rover_cell/physics/`), bounds (`rover_cell/bound/`), cards
(`rover_cell/scores/`), the fault count (`rover_cell/faults/rover_cell_line_q_shaded.json`), and
registered as a candidate competing with v61. The canopy code stays: v60 and v61 keep their layouts,
plans and recordings. `tools/evolution/promote.py` refuses to choose a layout that carries a `canopy`
(gate `no canopy`, naming the owner's rule; `//rover_cell:bay_count_register_test`).

## What the site's shade must clear

`bazel run //layout:shade_envelope -- <name>` plays the committed plan at its 0.01 s samples and
bounds every arm's geoms (links, tool, held part; a mesh by its vertices, a box by its corners): the
highest point any arm reaches and the plan-view extent of the arms' sweeps (x across the lane, y
along it; the cell's frame, the lane's centre at x 0). On v61 it gives the canopy tool's highest arm
point, 3.3966 m, to the digit.

| | Bay of 9 | Bay of 8 | Both types |
|---|---|---|---|
| highest arm point | 4.7247 m (module_arm_a's held module, 213.10 s) | 4.7418 m (module_arm_b's held module, 177.60 s) | **4.742 m** |
| arms' sweeps, x | -4.270 .. 4.360 m | -4.277 .. 4.270 m | **-4.277 .. 4.360 m (8.637 m)** |
| arms' sweeps, y | -5.358 .. 3.740 m | -5.341 .. 3.740 m | **-5.358 .. 3.740 m (9.098 m)** |
| platform a's arms (x, y) | -4.270 .. 1.382, -5.358 .. 3.740 | -4.277 .. 1.382, -5.341 .. 3.740 | |
| platform b's arms (x, y) | -1.296 .. 4.360, -2.672 .. 2.603 | -1.305 .. 4.270, -2.672 .. 2.586 | |

So a site shade over the cell must leave the space from the deck to 4.75 m clear over at least
8.64 x 9.10 m (x -4.28 .. 4.36, y -5.36 .. 3.74), with C16's 50 mm added on every side: under the
canopy (v61, bay of 9) the arms reached 3.3966 m over 8.815 x 9.279 m. The rover, the tube and the bay are not
arms and are not in these figures; they stay lower than the arms' held modules.

## Figures (committed plans, cards, physics and counts; seed 1 unless said)

| | P (v58) | Q with SAXM cups (v61) | Shaded line |
|---|---|---|---|
| s a module over the mix (< 18.0) | 16.034 | 16.415 | **16.045** |
| at 9 / at 8 (s a module) | 15.605 / 16.517 | 15.903 / 16.992 | 15.605 / 16.540 |
| cycle_s, bay of 9 / 8 | 140.44 / 132.14 | 143.13 / 135.93 | 140.44 / 132.32 |
| seed 2: bay of 9 / 8, mix | -, 16.092 (task 409) | 141.88 / 134.38, 16.251 | 140.79 / 133.33, 16.125 |
| mixed runs 999888 / 888999, s a module | 15.649 / 15.786 | 15.973 / 15.964 | 15.678 / 15.796 |
| platforms a / b (<= 10,700 kg) | 5,554.6 / 4,737.2 | 7,105.5 / 6,288.1 | 5,555.2 / 4,737.8 |
| highest arm point (both types) | 4.742 m | 3.3966 m (ceiling 3.45 less 50 mm) | 4.742 m |
| least clearance, plan (C16 50 mm) | 53.0 mm | 53.1 / 53.0 mm | 53.0 mm (seed 2 53.1) |
| least work clearance (15 mm) | 18.7 mm | 18.7 mm | 18.7 mm |
| motor torque ratio (worst, limit) | 0.9112 / 0.93 (nut_arm_0 j2) | 0.9112 / 0.93 | 0.9112 / 0.93 (nut_arm_0 j2) |
| physics bay 0, worst torque KR 210 / KR 20 / KR 10 (9; 8) | 0.936 / 0.861 / 0.904; 0.944 | 0.937 / 0.866 / 0.904; 0.937 | 0.936 / 0.861 / 0.904; 0.944 |
| physics clips, bay 0 of both types | 0 | 0 | 0 |
| physics_share (9 / 8) | 0.881 / 0.855 | 0.869 / 0.857 | 0.881 / 0.854 |
| fault count, 153 modules, by kind (`main` after task 454) | 368: `pallet_fallen` 240, `pallet_moved` 82, `grip_slip` 30, `look_retried` 14, `tack_corner_lift` 2 | 343: `pallet_fallen` 240, `pallet_moved` 82, `look_retried` 15, `tack_corner_lift` 4, `tack_hole_moved` 2 | **343**, the same kinds |
| most friction a take needs (wet floor 0.20) | 0.388 | 0.1769 | 0.1503 |

P's seed 2 mix is task 409's (its types' cycles not kept, its twin before task 464's); P's highest arm point is measured here
by `shade_envelope` on its committed plans. The shaded line's bay of 9 plans to P's cycle (140.444 s)
and its physics, clearance and torque figures are P's: P and this line differ only by the gripper's
cups and their box (task 484), so without the ceiling the planner finds P's paths again. The ceiling
cost v61 2.68 s a bay of 9 and 3.62 s a bay of 8 (0.370 s a module over the mix at seed 1, 0.126 at
seed 2); the mixed runs gain 0.30 and 0.17 s a module.

## The fault count

`count_faults rover_cell_line_q_shaded --slots 7.1x13.5 --threads 4 --write` (seed 1, 18 bays, 153
modules; task 471's grip model and wet share, task 428's hole scatter, task 431's looks at 1 % a try,
task 490's opened pallet's modules, task 454's tacked stage; about 35 min) on `main` after task 454:
**343 in 153, 2,241.8 per 1,000: `pallet_fallen` 240 (spoilt), `pallet_moved` 82 (line stops),
`look_retried` 15 (recovered), `tack_corner_lift` 4 and `tack_hole_moved` 2 (line stops)**; no
`grip_slip`. v61 counted again on the same tree with the same rows (tables sha256 `627df44e6f80...`),
seed and slots (`counts/rover_cell_line_q_saxm.json.gz`, `--out`): 343 in 153, kind by kind the same
(written here as its committed record `rover_cell/faults/rover_cell_line_q_saxm.json`; task 490's, 337, predated task 454's stage). Line P on the same tree:
368 in 153 (`counts/rover_cell_line_p.json.gz`: `pallet_fallen` 240,
`pallet_moved` 82, `grip_slip` 30, `look_retried` 14, `tack_corner_lift` 2; its committed record is
task 454's 32, counted before tasks 431 and 490 reached its tree). On the trees before (task 431's, task 490's) this line and v61 counted the same as each
other too: 15 and 15, then 337 and 337.

Both were counted at `main` 05129c37 with the rail's 12 mm tab; task 489 (10 mm tab, the count's
default since) and task 506 (records other than the chosen one's are frozen as counted) landed after.
On v62, task 489 found the tab's width moves only `rail_roll` at class 1 holes, none here at class 2.

So the shaded line's count equals v61's: the canopy carries no fault and none comes from the arms'
new heights. Its pallets are v61's (no dock): line Q docked (task 490, v62, chosen while this ran)
counts 15 on task 490's tree with its pallets on a dock. The shade-free line with that dock is a task
of its own. With the looks' retries the mix is 16.143 s a module (v61 16.513).

Tightest rooms in the count: module_arm_a's motor 0.9646 of its limit (v61 0.9662), module_arm_b
0.9591 (as v61), physics clearance 53.02 mm against 50 (v61 52.24), a rail's tab across 0.8703 of
0.9282 mm (as v61).

## Whether it qualifies to be chosen

Every gate of a chosen version passes (`promote.py gates rover_cell_line_q_shaded`: all but `landed`,
which passes once the publish job numbers it) and its count, 343 in 153, is no higher than v61's 343
on the same tree: it qualifies by task 493's rule. It is registered as a candidate only (competing
with v61); v62 (line Q docked, 15) is chosen and has the canopy, which `promote.py` now refuses.

## Tightest margins (shaded line)

- Motor torque: nut_arm_0 j2 0.9112 of its 0.93 (KR 10), both types; as P and v61.
- Clearance: 53.0 mm against C16's 50 (nut_arm_0's nutrunner to rail 8's foot), both types, seed 1.
- Work clearance: 18.7 mm against 15 (rivet_arm_1a's nose to module 4's frame).
- Physics: KR 210 module_arm_a 0.944 of its peak torque on the bay of 8 (clip at 1.0).
