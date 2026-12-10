# Line Q: line P under the shade canopy (task 430)

Task 423 designed a skirted shade canopy for the stations (C1, `docs/rover-cell-canopy/`). It
works only if the arms stay under a 3.40 m ceiling, and line K's committed plan swung a module arm
to 4.725 m. Line Q is line P (task 409, v58) with C1 on its platforms as the layout's `canopy`
(`layout/layout_parts.h`, `Canopy`). The arms are planned under the canopy, and Q
lands as a candidate version (`rover_cell/versions/rover_cell_line_q.json`, numbered on main). It
is not promoted: see "Seed 2" below.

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

## Seed 2 (task 452's promotion gate)

`promote.py gates` also asks for `plan_layout --seed 2 --summary` of both types. The bay of 9 plans
(`seed2_rover_cell_line_q.txt`: exit 0, complete). The bay of 8 does not
(`seed2_rover_cell_line_q_m8.txt`: exit 1): in bay 1 the scheduler deadlocks. nut_arm_0's step 83
(back to wait) gives way to module_arm_b's step 96 (set module 6), whose held module passes
0.0530 m from nut_arm_0's link 2, and step 96 waits behind the tube's move to stage 5, which waits
for every arm at its wait pose. P_m8 plans at seed 2 (cycle 132.91 s), so the lower paths under the
ceiling expose it; it is a give-way cycle in the scheduler (`layout/layout_plan.cc`), not a fault of
the canopy's clearances. Until it is fixed, or Q's layout is changed and re-planned, Q cannot be
promoted, and line P stays the chosen version.

## Light (R5, `docs/rover-cell-canopy/canopy.py`)

P's looks are at K's places (rails at y 0.856 and 2.0, modules at −0.86 and −2.004), and the roof,
skirts and hems are C1's. The masts are not in the light model. Under C1, no direct sun reaches any
rail or module look at any of the 3,581 sun positions at or above 15° over the year at Bomen. The
worst look is L2 module 1 on its −y face, at 15.5 klux (summer noon); the rest are 8.1-10.6 klux.
That assumes the cell is set down with its bay-exit end toward the pole: 423's site rule, not a
layout one.

## Limits

- The canopy's structure is 423's design on paper (ours). The skid rows are P's, and the skid is
  not re-sized for 1.55 t at its outer edge (`skid.py` was not re-run).
- The transport check places the canopy rows mid-skid (they name no item). The masts are near the
  platform's middle in y, so this is close.
- The ceiling is a planning and verification limit. On the arms it is a monitored workspace
  (KUKA SafeOperation class, not fetched here), as 423 proposed.
