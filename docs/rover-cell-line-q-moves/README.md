# The owner's four moves on the shaded docked line, kept only where the faults and margins hold (task 476)

The owner, watching the films on 2026-12-09, found four ways the cell moves badly and fixed them by hand
on line K's cell, planned only: corners rounded (`move_rounding` 0.3), the rail arms' jaws along the
rail at the take with mirrored moves (`pick_x`), the nut and rivet arms at their work poses as their part
comes down (`line.fasten_at_seat`), and a module arm carrying at once and waiting above its place
(`line.wait_at_approach`). This study puts them onto the line the program stands on and counts them in
physics with every row of the count, the suction grip's slip included.

**Result.** Three of the four levers keep the faults and the margins; rounding does not. Registered as a
candidate: `rover_cell_line_q_shaded_dock_seat_rails_hover` (+ `_m8`), **14.188 s a module** over the mix
(the line without the levers 16.128, chosen v62 16.482), **21 faults in 153 modules, as many as the line
without the levers**, every gate passing. It qualifies to be chosen. Rounding takes the mix on to
13.496 s with the same 21 faults, but it raises the worst wet grip need from 0.1528 to 0.1787 (the cups'
wet friction is 0.20 at Schmalz's lowest), three times the run-to-run spread of that margin.

## The lines

`python3 -I docs/rover-cell-line-q-moves/make_base.py` writes the base, line Q docked (v62) without its
canopy or the arms' ceiling, as task 493 took them off v61 (`promote.py` refuses a canopy): it is task
493's shaded line with task 490's docks and re-planned takes, the outer-rail tack (task 454 kept it). The
levers are added by their own studies' makers (`docs/rover-cell-fasten-at-seat/make_seat.py`,
`docs/rover-cell-rail-take/make_rail_take.py`, `docs/rover-cell-move-rounding/make_round.py`,
`docs/rover-cell-wait-at-approach/make_hover.py`; the order is in `make_base.py`), each twin of 8 by
`rover_cell/bay_count/make_m8.py`. The mass rows are v62's less its 16 canopy rows (`cell_mass_test`).

| line | levers | at 9 / at 8, s | mix, s a module | seed 2 | mixed runs 999888 / 888999 |
|---|---|---|---|---|---|
| `rover_cell_line_q_shaded_dock` (base) | none | 142.33 / 131.85 | 16.128 | | |
| `rover_cell_line_q_shaded_dock_round` | rounding | 135.29 / 128.08 | 15.492 | | |
| `rover_cell_line_q_shaded_dock_seat_rails_round_hover` (all four) | all | 120.11 / 109.33 | 13.496 | 13.471 | 13.173 / 13.335 |
| **`rover_cell_line_q_shaded_dock_seat_rails_hover`** (candidate) | seat, rails, hover | 126.32 / 114.88 | **14.188** | 14.157 | 13.774 / 14.109 |

Every plan is three bays planned and verified (`seed1_*.txt`, `seed2_*.txt`; the mixed runs in
`docs/rover-cell-line-mixed/`), so the rail take carries no rail through the bay before's last module
(the verifier would have found it, as it found `--side`'s on K). Both lines with all their gates (cards
`rover_cell/scores/` for the candidate, `scores/` here for the line of all four): every check row passes
(999 at 9, 961 at 8), clearance 53.0 mm, work clearance 18.7 mm, torque 0.9112 of 0.93 (nut_arm_0 j2),
platforms 5,679.2 / 4,861.8 kg, physics on bay 0 of both types with 0 clips.

Only the candidate's plans and records are in `rover_cell/`; the others' plans are gzipped in `plans/`,
their counts in `counts/` (records), `faults_*.txt` (the printed margins) and the line of all four's
physics, cards and bounds in `physics/`, `scores/`, `bound/`.

## The seat rows (R1)

- **Checker:** `layout/layout_seat_pairs.h` (`SeatRows`): for each strap bolt and rivet under
  `fasten_at_seat`, the fastener at its work pose and its part walked down its set's approach leg; the
  tool's body against the part at the working zone's 15 mm, the nose only when into it, the fastener's
  links at 50 mm. Rows `approach,seat <fastening> as <set> comes down`. `//layout:layout_seat_pairs_test`:
  36 rivet rows pass on `rover_cell_line_k_seat` (least 106.0 mm) and all 36 fail with the rivet tool's
  body 95 mm taller (11.0 mm, the module's flange to the body). On the candidate the least is 35.7 mm
  (a rail's web to nut_arm_0's link 4, less the zone's relief).
- **Count:** `Closest::seat` marks the pairs `InstantDistances` measures under the seat rule; physics
  keeps their least on its own (`seat_clearance_m` of a step, written only where there is one), and the
  count holds it against `work_clearance_m` as fault kind `seat_clearance` with the margin `seat tool`
  (`physics/fault_step.h`, `//physics:fault_step_test`), not counted again as `clearance_c16`. On line K's
  seat candidate (17 modules, `faults_rover_cell_line_k_seat_17.txt`): 89 checks, least 35.5 mm; on the
  candidate 801 checks, least 35.5 mm, 0 faults.

## The count (R3): same tree, rows, seed 1 and slots 7.1x13.5, 153 modules

`python3 -I docs/rover-cell-line-q-moves/table.py LABEL=RECORD,TEXT ...` makes the table.

| | base | rounding only | all four | candidate (no rounding) |
|---|---|---|---|---|
| faults (per 1,000) | **21** (137.3) | **21** | **21** | **21** |
| look_retried (recovered) | 15 | 15 | 15 | 15 |
| tack_corner_lift | 4 | 4 | 3 | 3 |
| tack_hole_moved | 2 | 2 | 3 | 3 |
| grip_slip | 0 | 0 | 0 | 0 |
| grip need, dry (cups 0.50) | 0.1530 | 0.1769 | 0.1769 | 0.1530 |
| grip need, wet (cups 0.20; task 0.18) | **0.1528** | **0.1787** | **0.1787** | **0.1528** |
| peel, wet (of 1) | 0.316 | 0.369 | 0.369 | 0.316 |
| least clearance (50 mm) | 52.455 | 52.889 | 52.889 | 52.455 |
| set-down gate offset (3 mm) | 1.0750 | 1.0748 | 1.0852 | 1.0851 |
| set-down along / across, physics | -0.912 / 0.201 | -0.912 / 0.201 | -0.923 / 0.201 | -0.923 / 0.201 |
| joint along (3.65 mm) | 2.0512 | 2.0509 | 2.0598 | 2.0602 |
| rail tab across (1.928 mm) | 1.0673 | 1.0673 | 1.0762 | 1.0762 |
| module arms' motors | 0.968 / 0.958 | 0.961 / 0.948 | 0.961 / 0.948 | 0.968 / 0.958 |
| seat tool (15 mm) | - | - | 35.51 | 35.51 |

Causes: look misses 15 in each (rivet 9, pallet 4, nut 1, rail 1); the tacked stage's 6 split between
the stage's hole and the gust. No lever adds a fault, so no removal ladder was needed for faults; for the
grip, the rounding-only line names the lever: it alone gives the 0.1787.

**Run-to-run spread** (the base counted at count seeds 1, 2, 3; max - min of each room): gate offset
0.014 mm, joint 0.066, set-down along 0.209, across 0.011, clearance 0.288, grip wet need 0.0089. At seed
2 the candidate again counts as the base (25 = 25), its gate offset 0.008 mm and joint 0.002 mm narrower.

**Why rounding raises the grip need** (`SBA_HELD_LOADS`, `docs/rover-cell-line-p-round/held.py`): the
held module's peak acceleration falls (19.14 to 17.77 m/s²) but the twist about the cups' axis rises
(275 to 344 N m, module_arm_b's carry of module 4; peel 290 to 326 N m): the carry is 2.5 s instead of
3.55 s and its wrist turn is quicker. Task 442 saw the same on line P. A cap on the held module's
acceleration at the base's peak would not bind (17.77 is under 19.14); a cap on its twist would. R4's
trigger (wet need past 0.18, or a slip) is not reached, so no capped variant was made.

## Physics on bay 0 (R7)

| | base | all four | candidate |
|---|---|---|---|
| clips (9 / 8) | 0 / 0 | 0 / 0 | 0 / 0 |
| worst KR 210 (module arms a / b), bay of 9 | 0.951 / 0.950 | 0.949 / 0.942 | 0.951 / 0.950 |
| worst KR 20 rail / KR 10 nut, rivet | 0.863 / 0.904, 0.892 | 0.863 / 0.904, 0.892 | 0.863 / 0.904, 0.892 |
| set-down along / across max, mm | 0.011 / 0.074 | 0.009 / 0.074 | 0.010 / 0.074 |
| held carry: total s, peak a m/s², twist N m | 34.80, 19.14, 275 | 25.55, 17.77, 344 | 34.80, 19.14, 275 |

## Not done

- R6 (a rail carry that does not cross module_arm_b's): not tried.
- A rounding with its carries' twist capped: the seconds rounding gains (0.69 s a module) are the
  headroom it would give; it needs a planner cap the layouts do not have.
