**Withdrawn on 2026-12-10:** the cell is assumed shaded (shade set up on site, not part of the product; task 493); kept as a record.

# Line Q: line P under the shade canopy (task 430)

Task 423 designed a skirted shade canopy for the stations (C1, `docs/rover-cell-canopy/`). It
works only if the arms stay under a 3.40 m ceiling, and line K's committed plan swung a module arm
to 4.725 m. Line Q is line P (task 409, v58) with C1 on its platforms as the layout's `canopy`
(`layout/layout_parts.h`, `Canopy`). The arms are planned under the canopy, and Q
landed as a candidate version (`rover_cell/versions/rover_cell_line_q.json`, v60). Task 475 removed
the scheduler's give-way cycle that blocked its bay of 8 at seed 2, and promoted it: see "Seed 2"
below.

    python3 -I docs/rover-cell-line-q/make_line_q.py          # rover_cell/layouts/rover_cell_line_q.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_q
    bazel run //layout:canopy_margins -- rover_cell_line_q    # least distance to the canopy, highest arm point

## How the canopy is in the layout

- **Deployed** (the working model): each platform has its half of the roof (a 0.20 m box, underside
  3.45 m, x ±4.80, y −4.60 .. 3.90, split at x = +0.15), a side skirt down to 2.75 m, a +Y end
  skirt down to 2.40 m (open over |x| ≤ 1.34 for the bay), and two 0.25 m masts from the deck to the
  roof. There is also the arms' **ceiling**, a thin box at 3.45 m over x and y ±10 m. This is 423's
  monitored workspace limit (KUKA SafeOperation class). Every one of these is an obstacle to every
  arm, its tool and its held part at `margins.clearance_m` (C16's 50 mm). That holds in the checker,
  the planner's `PairQuery`, the verifier and the physics run, because they all take their
  obstacles from `LayoutScene::Obstacles`.
- **Stowed** (the transport model): the mast nests (to 2.55 m) and a 0.65 m band along each
  platform's outer edge (to 2.85 m). The checker's envelope, its "on the deck" rows and its rack mass
  rows count them. The scorecard's platform loads come from `rover_cell/mass/rows.csv`: P's rows
  plus 423's eight canopy rows a platform, 1,550.3 kg (the layout's own figure is 1,550.2, unrounded), each row with its own basis.
- **Resized to P.** P's arms sweep the same plan as K's: `sweep.py` puts every arm's x and y
  extremes within 0.03 m of K's. So the footprint, the hems and the roof height stand as designed.
  The masts do not:
  - At C1's (−3.25, −1.45), module_arm_a's link 2 came within 27.6 mm of the mast at its wait pose
    (the checker, against 50 mm). `sweep.py`'s 0.30 m capsules miss the KR 210's counterbalance.
  - At x ±3.25 the 250 mm nest stood 16.5 mm outside the 2.438 m platform, and b's at y ±2.95 stood
    46 mm past its end.
  - So the masts are at a (−3.23, −0.40), (−3.23, 2.85) and b (3.23, ±2.85).
  - The spine's −Y cantilever grows from 3.15 m to 4.20 m. 423's wind case does not size the spine,
    and neither does this task.

## Figures (P → Q, the committed plans, seed 1)

| | P (v58) | Q |
|---|---|---|
| bay of 9, cycle_s | 140.444 s | 142.424 s |
| bay of 8, cycle_s | 132.139 s | 135.300 s |
| mix, s a module (gate < 18.0) | 16.034 | 16.337 |
| mixed runs 999888 / 888999, s a module | 15.649 / 15.786 | 15.899 / 15.926 |
| platform a / b in transit (gate 10,700 kg) | 5,554.6 / 4,737.2 kg | 7,104.9 / 6,287.5 kg |
| checker rack mass rows a / b | 3,150.8 / 2,556.8 kg | 4,701.0 / 4,107.0 kg |
| assumed kg (P1) | 6,520.9 | 9,621.5 |
| highest arm point | 4.725 m (K, `sweep.py`) | 3.3966 m (`canopy_margins`; ceiling 3.400) |
| least distance arm to canopy | (none) | 0.0534 m, rail_arm_0's jaws to roof a |
| least clearance / work clearance | 0.0530 / 0.0187 m | 0.0531 / 0.0187 m |
| torque gate, tightest | nut_arm_0 0.9112 / 0.93 | nut_arm_0 0.9112 / 0.93 |
| physics bay 0, clips; KR 210 / KR 20 / KR 10 worst | 0; 0.959 / 0.863 / 0.904 | 0; 0.959 / 0.874 / 0.904 |
| faults in 153 modules (`count_faults --slots 7.1x13.5`, task 419's table) | 49, all grip slips on wet glass | 51, all grip slips on wet glass |
| physics_share 9 / 8 | 0.881 / 0.855 | 0.878 / 0.856 |
| stowed top on the LCG deck | 4.0738 m (41 mm under 13 ft 6 in) | 4.0738 m: the arms' 2.8736 m, the canopy's band 2.850 m |

The ceiling costs 0.303 s a module over the mix (1.9 %). Most of it is in the bay of 8 (+3.16 s a
bay against +1.98 s at 9). Seconds and kilograms are spent inside the gates, as the intent allows.

Q's transport run (`tools/video/transport.sh rover_cell_line_q`, both LCG rollbacks legal, drive
tandem 28,512 / 26,609 lb) is kept as `transport_rover_cell_line_q.json`; `docs/transport/` stays
the chosen version's until Q is promoted.

## Seed 2 (task 452's promotion gate; task 475)

`promote.py gates` also asks for `plan_layout --seed 2 --summary` of both types. The bay of 9 plans
(`seed2_rover_cell_line_q.txt`: exit 0, complete, cycle 141.88 s). Task 430 found the bay of 8
blocked: in bay 1 nut_arm_0, back at its wait pose (step 83), stood 0.0530 m from module_arm_b's
held module 6 (step 96), against the schedule's 0.053 (`clearance_m` + `plan_pad_m`). The scheduler
gave way: it took step 83 back to place it after step 96. But step 96 waits for the tube's move to
stage 5, which waits for every arm at its wait pose, step 83's arm among them; and rail 8's set
(step 93), and so nut_arm_0's next step (94, bolt rail 8), wait for module 6's set (`LineSetBefore`).
No order of steps clears it: step 96 has to pass nut_arm_0 at its wait pose, the pose its move was
planned against. The move was found free at 0.053 at its RRT's edge points; its timed path passes
0.0530 m (under 0.053, over the verifier's 0.050) between them, at a sample of bay 1's joint clock
that bay 0's misses.

Task 475 makes the scheduler resolve such a cycle (`layout/layout_give_way.h`): when the schedule
cannot go on and a block that gave way waits for a block that is not placed, the bay is scheduled
again with that block held from that arm, while the arm stands, at `clearance_m`, the verifier's
own limit, instead of `clearance_m` + `plan_pad_m`. The verifier checks every instant the scheduler
does, so the plan is verified as any other; a cycle under `clearance_m` stays blocked. A schedule
that never meets a cycle is unchanged: P and P_m8 at seeds 1 and 2, and Q and Q_m8 at seed 1,
replan byte for byte as before (Q's seed-1 plans are the committed ones but for the planner's
`queries` counts, as are P's). `//layout:give_way_cycle_test` plans Q_m8's two bays at seed 2.

| seed 2 | bay of 9 | bay of 8 | mix, s a module |
|---|---|---|---|
| P (v58) | 140.65 s | 132.91 s | 16.092 |
| Q, before (task 430) | 141.88 s | blocked (exit 1) | - |
| Q, task 475 | 141.88 s | 134.54 s, complete, verified | 16.260 |

Q_m8 at seed 2: least clearance 0.0530 m (module_arm_b's held module to nut_arm_0's link 2, the
resolved pair) against 0.050. Q then passes every gate of `promote.py gates rover_cell_line_q`, and
`tools/evolution/promote.sh rover_cell_line_q` made it the chosen version.

## Faults, Q against P (task 475, R4)

From the committed counts (`rover_cell/faults/rover_cell_line_{p,q}.json`, `count_faults --slots
7.1x13.5`, seed 1, task 419's table, 153 modules a layout, the same 18 bays and draws) and bay 0's
held loads in physics (`SBA_HELD_LOADS`, `docs/rover-cell-line-p-round/held.py`; P's
`held_rover_cell_line_p*.json` from task 442, Q's `held_rover_cell_line_q*.json` here).

| cause (kind, outcome) | P (v58) | Q |
|---|---|---|
| glass_wet (grip_slip, line stops) | 49 | 51 |
| any other row | 0 | 0 |
| per 1,000 modules | 320.3 | 333.3 |

| grip | P | Q |
|---|---|---|
| dry takes (101): least margin, friction 0.5 less the friction the load needs | 0.108 (bay 1 of 8, module 5) | 0.066 (bay 9 of 8, module 1) |
| dry takes: median margin | 0.155 | 0.163 |
| wet takes (52, the same 6 bays and wet friction): held / slipped | 3 / 49 | 1 / 51 |
| wet takes: best / median / worst margin | +0.027 / −0.097 / −0.185 | +0.019 / −0.115 / −0.222 |
| friction needed, mean of 153 takes | 0.317 | 0.341 |
| held module's peak acceleration on a carry, bay 0, largest / mean (9; 8), m/s² | 18.2 / 14.7; 18.2 / 14.4 | 17.0 / 13.0; 17.0 / 12.5 |
| twist at the cups on a carry, bay 0 of 9, largest, N m | 283 | 349 |

Where 49 → 51 comes from: the same wet draw (same bays, same wet friction a bay), with each carry's
load changed by the paths under the ceiling, not a higher load overall. Three wet takes slip on Q
that held on P (bay 2 module 4: friction needed 0.245 → 0.329 against 0.263; bays 3 and 5 module 6:
0.192 → 0.255 against 0.219 and 0.214) and one that slipped on P holds on Q (bay 2 module 2: 0.291 →
0.244 against 0.263). By module the need rises 15-34 % on modules 1, 3, 4, 8 (and 6 at 8) and falls
11-16 % on 2 and 5: it follows the twist and the peak acceleration of each carry. Q's carries are
slower on the whole (peak acceleration −12 % on the mean) but twist the module more (module 1:
349 against 212 N m, module 3: 330 against 256). The dry margin falls from 0.108 to 0.066; no dry
take slips.

## Skids, masts, spine and wind with the moved masts (task 475, R5)

`python3 -I docs/rover-cell-line-q/r5_canopy_skid.py` reruns task 344's `skid.py` on Q and task
423's wind check with 430's masts and Q's rows (1,550.3 kg of canopy a platform; a 7,104.9 kg,
b 6,287.5 kg in all). Its header gives each rule and basis.

- **Skids:** `skid.py --layout rover_cell_line_q` sizes Q's skids at 5,791.3 kg with pedestals
  (+126.4 kg on the rows, which are P's): runners W14x26, worst stress 60 / 63 MPa (x1.5) of 207,
  deflection 4.5 / 4.1 mm of 20.2 (a / b). With the canopy where it rides (each mast and its base
  frame at the mast, the rest in the 0.65 m band along the outer edge) instead of spread: 59 / 65 MPa,
  4.2 / 4.3 mm. The runners do not change. The transit gate is not moved (+126 kg on 3,595 kg spare).
- **Masts:** 423 shared a platform's mast moment equally. With a's masts at y −0.40 and 2.85 under a
  roof over −4.60 .. 3.90 one mast takes up to 1.51 of the uplift (lever rule, the resultant shifted
  0.2 of the roof's length; 423's places give 1.25 the same way). The side force binds, not the
  uplift: inner stage 12 / 34 / 77 MPa (x1.5) at 12 / 20 / 30 m/s against 150 (423's sharing: 12 /
  33 / 73).
- **Overturning** (x1.5, Q's own platform weight): 0.10 / 0.28 / 0.63 of the restoring moment at
  12 / 20 / 30 m/s (platform b).
- **Spine** (not sized by 423; its section is ours, four 50 x 4 mm 6061-T6 chords 0.25 m apart):
  a's −Y cantilever is 4.20 m (423: 3.15). Its dead weight alone gives 32 MPa (x1.35); uplift less
  dead weight 36 MPa at 20 m/s (x1.5) and 126 MPa at 30 m/s against 140. Under 423's strike rule
  (lower at 20 m/s) it holds with 3.9x; at C1's rated 30 m/s it is within 10 %, on our section.
- Least margins: the spine at 30 m/s (126 of 140 MPa, our section), the mast's inner stage at 30 m/s
  (77 of 150), the skid's runners (65 of 207 MPa). None fails; Q is promoted.

## Light (R5, `docs/rover-cell-canopy/canopy.py`)

P's looks are at K's places (rails at y 0.856 and 2.0, modules at −0.86 and −2.004), and the roof,
skirts and hems are C1's. The masts are not in the light model. Under C1, no direct sun reaches any
rail or module look at any of the 3,581 sun positions at or above 15° over the year at Bomen. The
worst look is L2 module 1 on its −y face, at 15.5 klux (summer noon); the rest are 8.1-10.6 klux.
That assumes the cell is set down with its bay-exit end toward the pole: 423's site rule, not a
layout one.

## Limits

- The canopy's structure is 423's design on paper (ours). The skid rows are P's; `skid.py` on Q
  (task 475) sizes the same runners, +126.4 kg, which is not in the rows.
- The transport check places the canopy rows mid-skid (they name no item). The masts are near the
  platform's middle in y, so this is close.
- The ceiling is a planning and verification limit. On the arms it is a monitored workspace
  (KUKA SafeOperation class, not fetched here), as 423 proposed.
