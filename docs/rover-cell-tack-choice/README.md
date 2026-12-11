# How a module is held until its rivets are set, chosen by the faults on the chosen line (task 500)

Task 454 put the tacked stage into the fault count (a module from its arm's release until its last
finish rivet is set, held by its tack rivets alone; `docs/rover-cell-tack-count/README.md`) and
compared tack patterns on line P. This study does it on the chosen line, line Q docked (v62,
`rover_cell_line_q_dock`, chosen on `main` at `dd831262` when the task started), for three ways
of holding the module:

| pattern | `line.rivets_held` per place | layout |
|---|---|---|
| outer rail (today's) | [2, 3] at place 0, [0, 1] at place 1 | `rover_cell_line_q_dock` (v62) |
| diagonal | [0, 3] at both places | `docs/rover-cell-tack-choice/diag/layout_rover_cell_line_q_dock_diag.json` |
| held through | [0, 1, 2, 3] at both places | `docs/rover-cell-tack-choice/held_v62/layout_rover_cell_line_q_dock_held.json` |

`docs/rover-cell-tack-count/make_tack.py diag|held rover_cell_line_q_dock` writes them (one field
changes); `rover_cell/bay_count/make_m8.py` their twins. Listing all four holes is accepted by the
layout reader (`layout/layout_line.cc`); the module arm then holds its module through every rivet's
set, and the count runs no tacked stage for it (`physics/fault_tack.cc`: "Every rivet set while held:
no stage"). Its grip is in physics for the whole hold (`physics/physics_run.cc`, the release at the
end of the wait), so the count's grip rows (`grip_slip`, wind on the held module) apply to it.
Left out (ours): the finish rivets' capture pushes (12.5 N about 0-25 N, published) on the held
module's cups; the arm's servo holds the module, so a hole cannot move in its slot.

## The program's figure with the stage (R1)

The chosen line's committed record (`rover_cell/faults/rover_cell_line_q_dock.json`, counted on
`main` by the faults workflow at `ee6dbf8c`, task 506's rule: never recounted on a branch) already
has the `tack` block, 153 rows, one a module. Its total is **21 in 153 (137.3 / 1,000)** at the looks
table's rates: 15 `look_retried` (recovered), 4 `tack_corner_lift`, 2 `tack_hole_moved`; at a look
miss of 0 (the program's figure) **6 in 153 = 39.2 / 1,000, all 6 in the tacked stage (100 %)**.
This study's own count of v62 on the same tree (seed 1, 153, `--look-miss 0`) gives the same record
row for row (the 153 tack rows equal).
The line chosen since (v65, below) has the same: its committed record
(`rover_cell/faults/rover_cell_line_q_shaded_dock_seat_rails_hover.json`, 476's count) has the `tack`
block, 153 rows, **21 in 153** at the table's rates and **6 at a look miss of 0, all 6 in the stage**
(3 `tack_corner_lift`, 3 `tack_hole_moved`); recounted here on this tree, the same.

## R2: the three patterns on the same draws

`count_faults NAME --slots 7.1x13.5 --modules 153 --seed 1 --look-miss 0` (the count's default
spreads), the records in `counts/`; seconds from `plan_layout --seed 1|2 --summary`
(`seed1_*.txt`, `seed2_*.txt`), the mix (cycle at 9 + cycle at 8) / 17; mass from
`rover_cell/mass/rows.csv` (the same rows: nothing of the cell changes). `python3 -I
docs/rover-cell-tack-choice/table.py NAME=RECORD:S1,S2:MASS ...`:

| pattern | faults (look miss 0) | per 1,000 (95 %, exact Poisson) | tacked stage | by kind | at the table's look rates | s a module, seed 1 / 2 | platforms a / b kg |
|---|---|---|---|---|---|---|---|
| outer (today's) | 6 in 153 | 39.2 (14.4-85.4) | 6 | tack_corner_lift 4, tack_hole_moved 2 | 21 | 16.482 / 16.502 | 7,229.5 / 6,412.1 |
| diagonal | 1 in 153 | 6.5 (0.2-36.4) | 1 | tack_corner_lift 1 | 16 | 15.882 / 15.948 | 7,229.5 / 6,412.1 |
| held through | **0 in 153** | 0.0 (0.0-24.1) | 0 (no stage) | none | 15 | **17.171 / 17.376** | 7,229.5 / 6,412.1 |

The 15-16 at the table's rates are recovered look retries, the same for each (looks at the table's
1 %, ours). Every pattern, both bay types, seed 1: check rows failed 0 of 955; least clearance
53.0 mm (C16, ≥ 50); work clearance 18.7 mm (≥ 15); torque 0.9112 of 0.93 (nut_arm_0 j2); physics
on bay 0 of each type 0 clips of 131 / 117 steps (worst module_arm_a 0.933 of its motor), physics
share 0.878 / 0.861 (diagonal) and 0.854 / 0.844 (held). Held through costs 0.689 s a module on
seed 1 (0.874 on seed 2), under the 18.0 s gate by 0.829 / 0.624 s.

**The held line's seed 2 at 9 modules needed a planner change.** A module arm that holds its module
until all four rivets are set keeps the next bay's tube waiting at the line's join: the planner puts
the later bay off 0.5 s at a time until the verifier passes, at most 40 times
(`layout/layout_bays_plan.cc`, `kLineDelayTries`). Seed 1 needed 38, seed 2 more than 40 (it ended
`complete: false`, module_arm_b's module 4.5 mm into bay 2's tube at 287.5 s,
`seed2_rover_cell_line_q_dock_held_40tries.txt`); at 80 tries it verifies at 52 (156.71 s a bay).
A plan that verified within 40 tries is unchanged (the loop stops at the first clean verify; the
outer line's plans re-plan byte for byte). Seed 3: 17.249 s a module (`seed3_*.txt`).

## R3: the stage alone at fixed gusts, and the module's twist stiffness

`SBA_TACK_DUMP` from the seed-1 counts, then `tack_stage_replay STAGES --gust V` (each module in
its own drawn direction, the gust at 10 m): modules of 153 whose finish hole lifts past 0.67 mm
(none pulled past 1.0 kN in any row). `counts/outer.gusts`, `counts/diag.gusts`:

| gust at 10 m, m/s | drawn | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| outer | 4 | 1 | 1 | 5 | 5 | 10 | 26 | **46** |
| diagonal | 1 | 0 | 0 | 1 | 2 | 6 | 12 | **28** |
| held through | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** (no stage) |

The held line has no module in the stage at any gust. Its grip instead: the whole count again with
every run's gust fixed at 12 m/s (`--fix wind_gust=12`, `counts/held_g12.json.gz`): **0 faults**, the
cups' worst friction need 0.170 (wet glass 0.20, ours/unmeasured), worst peel 0.254 of a cup's force.

Twist stiffness `module_twist` 5.5 N/mm, drawn 1.1-9.9: **derived** (task 427: 15-136 N lift a
module's corner 13.79 mm with the other three held). Halved and doubled, centre and spread
(`--capture module_twist=2.75 --scale module_twist=0.5`, drawn 0.57-4.94; `=11`, `=2`, drawn
2.30-19.78), the counts at a look miss of 0:

| pattern | half (2.75 N/mm) | as drawn (5.5) | double (11) |
|---|---|---|---|
| outer | 6 (lift 4, moved 2) | 6 | 6 (lift 4, moved 2) |
| diagonal | 2 (lift 2) | 1 | 1 (lift 1) |
| held through | 0 (no stage) | 0 | 0 (no stage) |

Every corner lift is the twist estimate's (rigid lift 0.000-0.0002 mm on each). Outer's four lifts
are 1.56-7.34 mm at 5.5 N/mm, still 0.78-3.67 at double, so its count does not move; two of its six are
holes moved 6.3 and 11.1 mm after their rivet's entry (against 4.0): the module yawing about its two
tacks on one rail. The diagonal's tacks on both rails stop that yaw (its worst 1.77 mm).

## R4: the decision

Today's outer-rail tack is **replaced**. Both the diagonal (1) and held through (0) have fewer faults than
outer (6) on the same draws by more than 2, no kind rises, seconds under 18.0 on both seeds, and
every gate holds. Between them the counts differ by 1, so the 12 m/s row decides: held through 0
modules lifted (no stage; and 0 faults with every gust at 12 m/s), the diagonal 28. **Held through
wins**, for 0.689 s a module (seed 1). The diagonal stays a study in `diag/` (layouts, plans, mixed
runs): 0.6 s a module faster than today, one fault more than held through.

## The winner on the line chosen since (v65)

While this ran, task 476 landed and its shaded docked line was chosen (v65,
`rover_cell_line_q_shaded_dock_seat_rails_hover`: v62 without the canopy, fasteners at the seat, rails
taken as they lie, waits at the approach; today's outer tack). v62's held line carries the canopy, so
`promote.py` would refuse it; it is kept in `held_v62/` (layouts, plans, mixed runs). The winner is
registered instead on v65, the same one field changed: candidate
**`rover_cell_line_q_shaded_dock_seat_rails_hover_held`** (not chosen; v65 stays chosen), with its plans,
bounds, cards, physics, mixed runs and fault record; `promote.py gates` passes every gate but `landed`.

| on v65's tree, 153 modules, look miss 0 | faults seed 1 | seed 2 | by kind (seed 1) | s a module, seed 1 / 2 | mixed runs 999888 / 888999 | platforms a / b kg |
|---|---|---|---|---|---|---|
| v65, outer tack (chosen) | 6 (6 in the stage) | 14 | tack_corner_lift 3, tack_hole_moved 3 | 14.188 / 14.157 | (476's) | 5,679.2 / 4,861.8 |
| v65 held through | **0** | **0** | none | 15.456 / 15.732 | 15.414 / 15.566 | 5,679.2 / 4,861.8 |

v65's count here equals its committed record (21 at the table's rates, the 153 tack rows equal);
its seed 2 is 476's (`docs/rover-cell-line-q-moves/`). v65's stage alone at fixed gusts
(`counts/v65.gusts`): 1 / 1 / 5 / 5 / 10 / 26 / 46 of 153 lifted at 6-12 m/s, as v62's. Held through costs
1.27 s a module here (1.58 at seed 2): the module arm binds every stop and now waits for four rivets.
Its seed-1 plan put the next bay off 26 times, seed 2 24 (under the old cap of 40). Gates: check rows
0, clearance 53.1 mm, work clearance 18.7 mm, torque 0.9112 of 0.93, physics 0 clips on bay 0 of both
types (worst module_arm_a 0.936 of its motor).

## R5: a second count seed (153 modules, seed 2)

| pattern | faults (look miss 0) | per 1,000 (95 %) | by kind | at the table's rates |
|---|---|---|---|---|
| outer (today's) | 14 | 91.5 (50.0-153.5) | tack_hole_moved 9, tack_corner_lift 5 | 25 |
| diagonal | 3 | 19.6 (4.0-57.3) | tack_corner_lift 3 | 14 |
| held through | **0** | 0.0 (0.0-24.1) | none | 11 |

## The five tightest margins of the registered held line (v65's)

| margin | value | limit | where |
|---|---|---|---|
| clearance in the count's physics | 51.14 mm | 50 mm | bay 0 step 30, both seeds |
| motor torque (scorecard, inverse dynamics) | 0.9112 | 0.93 | nut_arm_0 j2, both types |
| module arm's motor in the count's physics | 0.968 | 1.0 | module_arm_a, set step (bay 16) |
| clearance (C16, the plan's verifier) | 53.1 mm | 50 mm | nut_arm_0's nutrunner to rail 8's foot |
| work clearance (C16) | 18.7 mm | 15 mm | rivet_arm_1a's nose to module 4 |

Beside them: the cups' worst friction need 0.153 against wet glass's 0.20 (unmeasured, the program's
caveat), and 15.732 s a module at seed 2 against 18.0.

On v62 (the decision's line) the held line's mixed runs were 9,9,9,8,8,8 142.56 s a bay = 16.772 s a
module and 8,8,8,9,9,9 145.96 s = 17.172 (v62 16.045 / 16.416); the diagonal's 15.418 / 15.821.
