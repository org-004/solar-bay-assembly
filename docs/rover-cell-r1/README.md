# The rover cell re-based on the rover beneath the modules (run 163)

Runs 163 and 166 wrote this on their branches (`org/163-the-rover-cell-re-based-on`, `org/166-the-rover-s-place-and`); run 173 carried it onto `main` (below). The tables of 163 and 166 are their record: commands that name `drive_out_r1`, `ROVER_PLACE` or `ROVER_HEADING_DEG` run on those branches only.
`rover_cell/layouts/rover_cell_r1.json` is v4 (`rover_cell_v4.json`) re-based on
`interfaces/rover_envelope.json` (run 145): lane 1.75 m, the pin arms, bolt arm and pin lane
moved from the portal's lane floor onto the platforms' decks, the rover in the body form.

| Step | Command | Gives |
|---|---|---|
| R1 lane | `python3 -I docs/rover-cell-r1/lane.py` | 1.750 m nominal (1.725 at the narrowest set-down) |
| R5 layout | `python3 -I docs/rover-cell-r1/make_r1.py` | writes `rover_cell_r1.json` from v4 |
| R5 check | `bazel run --config=agent //layout:check_layout -- rover_cell_r1 > docs/rover-cell-r1/check_r1.csv` | 1,016 rows, 0 failed (about 5 min) |
| R2/R7 table | `python3 -I docs/rover-cell-r1/r2_table.py docs/rover-cell-r1/check_r1.csv` | reach per arm and kind, worst joint margin, clearances |
| R3 drive-out | `bazel run --config=agent //layout:drive_out_r1 -- rover_cell_r1 > docs/rover-cell-r1/drive_out_r1.csv` | least distance from the laden rover to each station, wait and stow poses, +-0.10 m across |
| R4 bound | `python3 -I docs/rover-cell-r1/bound_r1.py > docs/rover-cell-r1/bound_r1.out` | writes `rover_cell/bound/rover_cell_r1*_{one,two}.json`, runs `cycle_bound` on each and `--levers` |
| R7 picture | `python3 -I docs/rover-cell-r1/end_view.py` | end view at hold_3 |

`layout/drive_out_r1.cc` (and its target in `layout/BUILD.bazel`) was a probe for this run, on
its branch only; on `main` the checker's ways rows and heading variants measure the drive (run 173).

## Run 166: the rover's heading error (branch `org/166-the-rover-s-place-and`)

r1's lane counted the across error (0.10 m) but no heading. Run 166 turns the rover and the bay
it carries by the heading about the body's centre, in the drive-out probe and in the checker
(the tube's place gains a yaw, set only by `MovedRover`; at zero yaw every figure is as
before, bit for bit). Design error (report R1): driving and stopped ±0.10 m across, ±1.0°
heading; the tube after the masts' align ±0.010 m, ±0.25°.

| Step | Command | Gives |
|---|---|---|
| R2 lane | `python3 -I docs/rover-cell-r1/lane.py --heading` | 1.8405 m at ±0.10 m, ±1.0° (r1 1.750) |
| R2 drive-out | `bazel run --config=agent //layout:drive_out_r1 -- rover_cell_r1 0.025 1.0 0.10 > docs/rover-cell-r1/drive_out_r1_h1.csv` | least distances at across {0, ±0.10} x heading {0, ±1°} |
| R2 table | `python3 -I docs/rover-cell-r1/drive_table.py docs/rover-cell-r1/drive_out_r1_h1.csv` | per station nominal / worst / at the narrowest set-down, against 0.050 m |
| R3 places | `python3 -I docs/rover-cell-r1/r3_places.py rover_cell_r1 > docs/rover-cell-r1/r3_places_r1.out` | working rows at each corner of the still error (`ROVER_PLACE=dx,dy,yaw_deg`), about 2.5 min |
| R3 variants | `ROVER_HEADING_DEG=1.0 ROVER_ACROSS_M=0.10 bazel run --config=agent //layout:check_layout -- rover_cell_r1 --checks rover > docs/rover-cell-r1/check_r1_heading.csv` | the rover rows with heading variants, about 2 min |
| R4 layout | `python3 -I docs/rover-cell-r1/make_r1h.py` | writes `rover_cell_r1h.json`: lane 1.841 m, bolt arm out 0.0455 m, `bays_out` zone 2.80 m |
| R4 check | `bazel run --config=agent //layout:check_layout -- rover_cell_r1h > docs/rover-cell-r1/check_r1h.csv`, then `r2_table.py` on it | every row; reach and joint margins per arm |
| R4 drive-out | as R2 with `rover_cell_r1h` into `drive_out_r1h_h1.csv`; R3 likewise into `r3_places_r1h.out`, `check_r1h_heading.csv` | |

## Run 192: a module taken before its rails are bolted (`rover_cell_v6_two_ta_sw`)

`order.modules_start: "take_ahead"` (`layout/layout.h`, `WorkOrder`; the rule in one place:
`RailsBoltedBefore`, `layout/layout_plan_stages.h`): module_arm_a takes a module without waiting
for any bolt, holds it where the take's 0.40 m retreat left it above the pallet, and sets it once
the strap bolts of its two rails are driven. The planner, the verifier and the critical path
(`layout/layout_critical.cc`) hold the same rule. `make_v6_ta.py --take-ahead [--swage-split]`
writes the variants of v6_two (`_ta`, `_sw`, `_ta_sw`; `--swage-split` alone `_sw`); only
`_ta_sw` is committed. Three bays at sample_s 0.01, every plan complete and verified at C16
(least clearance 0.0500 m, joint margin 6.00°), the same code:

| Layout | seed 1 `cycle_s` | seed 2 `cycle_s` | seed 1 `one_bay_s` |
|---|---|---|---|
| `rover_cell_v6_two` (v32) | 551.42 | 551.73 | 555.14 |
| `_ta` (take ahead) | 526.42 | 526.79 | 531.15 |
| `_sw` (run 188's swage split) | 524.96 | 526.16 | 528.72 |
| `_ta_sw` (both) | 499.96 | 501.14 | 504.72 |

The arm waits holding its module about 84 s a bay (bay 0: 36.1 s before module 0's set, 17.3 s
before module 3's, 29.9 s before module 7's, 1.0 s for pin arm A to pass). The floor
(`rover_cell/bound/rover_cell_v6_two_ta_sw.json`) is v6_two's 215.36 s: the bound leaves a
module's wait for its rails' bolts out on purpose, and its one pin-arm group does not see which
arm drives a swage.
