# The tacked stage in the count, and the tack pattern by its faults (task 454)

Between the module arm's release and the last finish rivet's set, a module is held by its tack
rivets alone. Task 443 (`docs/rover-cell-tack-hold/` on `org/443-find-what-holds-a-tacked`) found
that stage the cell's weakest. The count (`//physics:count_faults`) now runs it for every module
whose take ended in place (`physics/physics_tack.{h,cc}`, `physics/fault_tack.cc`); the method is in
`layout/scorecard.md` ("The tacked stage (task 454)"), the values with their bases in
`rover_cell/faults/{disturbances,captures,fault_kinds}.csv`.

## The three patterns

`make_tack.py` writes them from line P (v58), changing only `rivets_held` (the planner sets those
first, the module arm lets go after them):

| pattern | layout | `rivets_held` per place (holes 0-1 on rail m, 2-3 on rail m+1; 0, 2 at -x) |
|---|---|---|
| outer rail (today's) | `rover_cell_line_p` | [2, 3] at place 0, [0, 1] at place 1: both on the outer rail (v58, and Q, v60) |
| diagonal | `rover_cell_line_p_diag` | [0, 3] at both places: one on each rail, at opposite ends |
| one tack | `one/layout_rover_cell_line_p_one` | [3] at place 0, [1] at place 1, on the outer rail |

The one-tack layouts and plans are kept in `one/` (not registered); copy them to
`rover_cell/{layouts,plans}/rover_cell_line_p_one{,_m8}.json` to count them again.

## R3: the count, 153 modules, seed 1, the count's spreads

`count_faults -- NAME --slots 7.1x13.5 --modules 153` on each, on main's tables and task 484's grip
model; seconds from the planner's `--summary` (`plan_*.txt` seed 1, `seed2_*.txt` seed 2), the mix
(cycle at 9 + cycle at 8) / 17. `python3 -I docs/rover-cell-tack-count/table.py
outer=rover_cell/faults/rover_cell_line_p.json:16.034,16.092 diag=...:15.521,15.608 one=REC:16.034,16.119`:

| pattern | faults | per 1,000 | 95 % interval | tacked stage (kinds) | per 1,000 (95 %) | s a module, seed 1 / 2 |
|---|---|---|---|---|---|---|
| outer | 32 | 209.2 | 143.1-295.3 | 2 (tack_corner_lift 2) | 13.1 (1.6-47.2) | 16.034 / 16.092 |
| diagonal | 33 | 215.7 | 148.5-302.9 | 3 (tack_corner_lift 3) | 19.6 (4.0-57.3) | 15.521 / 15.608 |
| one tack | 34 | 222.2 | 153.9-310.5 | 4 (tack_corner_lift 3, tack_pulled 1) | 26.1 (7.1-66.9) | 16.034 / 16.119 |

The other 30 in each are `grip_slip` on wet glass; they end the take before release, so 123
modules a pattern run the stage. Every tack-stage fault's cause is `wind_gust`. Under 419's grip
model (49 grip slips, 104 modules in the stage) the counts were 51 / 51 / 52 with 2 / 2 / 3 in the
stage. Line Q with SAXM cups (no grip slip, all 153 in the stage, outer tack) counted 6, all in the
stage: 3 corner lifts and 3 holes moved, the module yawing in its two tacks' slip room (one rail)
under a near-full capture push and swinging its free edge 11 mm into its neighbour's gap.

**The patterns tie within noise**, so today's outer-rail tack stays chosen. The diagonal is
registered as a candidate only, for its 0.5 s a module less, its fewer lifts at the site's working
gust (below) and its two rails' tacks against the yaw, not for its count.

Tightest margins of the stage over the 153 (`count_faults` "margins"):

| margin | outer | diagonal | one tack | limit |
|---|---|---|---|---|
| a finish hole's lift while its rivet is in it | 1.83 | 5.12 | 90.6 | 0.67 mm (`tack_lift_gap`) |
| pull on a set rivet (20 ms mean) | 168 | 344 | 2,135 | 1,000 N (`tack_pull_out`) |
| a hole's move to its tip, after entry | 0.655 | 0.657 | 0.655 | 1.4 mm (`rivet_tip`) |
| a tack's slip along with the joint's closure | 2.014 | 1.997 | 2.015 | 3.65 mm (`tack_room_along`) |
| a hole's move after its rivet's entry | 0.326 | 0.601 | 1.640 | 4.0 mm (`rivet_float`) |

The diagonal's record (`rover_cell/faults/rover_cell_line_p_diag.json`) has the tack rows'
sensitivity (twice `tack_break_time`'s spread: 42; the others within 1). The full row list (v58's
rows, the tack rows, `wind_gust`) ran under 419's grip model: twice the gust's spread 145-187, the
rest within 1 except `glass_wet` and `tube_hole_across`/`tube_hole_round`.

## R5: the stage alone at fixed gusts and clamps

`SBA_TACK_DUMP=FILE count_faults ...` writes each module's stage input; `//physics:tack_stage_replay
FILE --gust V | --clamp N` runs them again alone (no tip or joint checks), every module in its own
drawn wind direction, the gust at 10 m, on the 104 modules of 419's grip model's counts. Modules of 104 whose finish hole lifts past 0.67 mm (pulled
past 1.0 kN):

| gust at 10 m, m/s | 6 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|
| outer | 0 | 1 | 2 | 4 | 13 | 30 |
| diagonal | 0 | 0 | 1 | 5 (1) | 9 | 21 |
| one tack | 0 | 1 | 1 | 5 | 18 | 33 (3) |

The first tack-stage fault appears at a gust of 8 m/s for outer and one tack, 9 m/s for the
diagonal (each module's own direction; 443's 9.5 m/s was the worst direction). A retained clamp
does not bring the lifts to 0 at any value to 443's bound of 7.12 kN (at the drawn gusts: outer 2 lifted at
every clamp, one tack 2, the diagonal 2 at 0 and 1 from 100 N; at 12 m/s outer 30 and 28 at 1 kN): a clamp holds the tack in its plane by friction, while the lift is
the module twisting about its tacks under the gust's uplift. The count reads a set rivet's load as
the larger of its clamp and its pull, so a clamp above the 1.0 kN pull-out reads as an overloaded
tack by itself (all 104 at 3 kN): a coupon test that shows the clamp should also show the
pull-out with a clamp in the rivet.
