# Keeping modules from slipping in their cups on wet glass (task 471)

A study on a branch: which way of holding, drying or moving a module takes line P's wet-glass grip
slips to near zero, in the fault count (`physics/fault_count.h`), with the gates kept. Nothing is
landed on `main`; the winner is landed on the chosen line by a later task.

**Result.** Sixteen Schmalz SAXM 100 bell cups in place of the sixteen SAB 100 bellows cups
(same 110-111 mm footprint, 412 N against 190 N at the same -0.6 bar) take wet-glass slips on P
from 30 in 153 modules (196 per 1,000; 75 per 1,000 expected at the sourced wet share) to **0 in
153, and 0 expected at any wet share**: the most friction any take needs falls from 0.388 to
0.150, under wet glass's lowest 0.20. With 442's rounded moves it is 0.175, and on line Q (P under
task 430's canopy, chosen as v60 by task 475 while this study ran) 0.177: still 0 faults (Q with
P's cups: 32 in 153, 88 per 1,000 expected). No
second, no kilogram and no new body outside the gripper's modelled boxes. It rests on one figure a
bench must confirm: the cups' friction on wet module glass at least 0.2 (Schmalz's figure for
standard cups; R4 below).

## R1: the share of takes on wet glass

`wet_share.py` (stdlib; `wet_share.sh` fetches ten years of hourly ERA5 at the reference site's
grid point from the Open-Meteo archive and runs `--check`) writes `wet_share.md`. Hours: 2015-2024,
07-18 local every day, less the hours the cell stops for weather (gust > 12 m/s, rain > 1 mm/h,
> 35 °C, thunder: as `site/weather/era5_site.py`). Takes are even over the hours worked.

The glass a module arm grips stood, until the previous take about 30 s before, 30 mm behind the
back of the module in front of it: no sky above it and no rain on it. So it is wet at the take by
what reaches it in those seconds, or by what it brings:

| rule | basis | share of takes |
|---|---|---|
| W1 drizzle: 0.1-1 mm in the hour (more stops the cell); the exposed face wet all hour | ERA5 precipitation; "all hour" ours | 8.87 % |
| W2 sweat: the stack colder than the air's dew point when uncovered | condensation when p_sat(T_d) > p_sat(T_c) (Vuollekoski et al. 2015, HESS 19:601, eq. 8); the stack lags the air by C/(hA), h of Richards 2009 (their eq. 5), ERA5 T, T_d, wind; 18 modules, 850 J/kg K (derived) | 3.40 % |
| **wet, no roof (W1 or W2)** | | **12.14 %** |
| **wet, roof over the pallets (W2 only)** | a roof stops drizzle on a vertical stack (ours); the stack's lag is to the air, so sweat stays | **3.40 %** |
| W0 dew on open vertical glass (not a take's case: 1 module in 36 stands open overnight) | Vuollekoski's energy balance, sky long-wave from ERA5 T, T_d, cloud (Brutsaert 1975 clear sky × (1 + 0.22 N²), Bolz) | 4.57 % |

Sensitivity: the stack's lag ×0.5 / ×2 gives 10.57 / 14.54 % (roof 1.75 / 5.94 %); counting sweat
only 0.5 K below the dew point 10.99 %. Winter months carry it (June-August 20-22 %, sweat 8-10 %).
`rover_cell/faults/disturbances.csv` `glass_wet` is now **0.1214** (was 0.15, ours: dew on half the
nights x 6 of 20 hours). ERA5 is known to drizzle too often; W1 is the upper side.

## R2: task 419's cup loads against task 442's held loads

Both read one physics run: `count_faults rover_cell_line_p --slots 7.1x13.5 --zero --modules 1`
with `SBA_GRIP_TRACE` and `SBA_HELD_LOADS` set, 11 takes, 233,792 ticks judged;
`grip_models.py` compares them on the same ticks.

| model of the friction the cups need | median of takes | max |
|---|---|---|
| **exact limit, weld's load over 20 ms (the count since 471)** | 0.313 | 0.364 |
| task 419's sum, 20 ms | 0.349 | 0.379 |
| exact limit, no window | 0.320 | 0.366 |
| no twist (442's form), 20 ms | 0.200 | 0.221 |
| task 442's held loads (Newton-Euler, no twist, no window) | | 0.224 |

- **The loads agree**: the weld's constraint force (419) and Newton-Euler on the free module
  (442) peak at 628 / 635 N shear and 282 / 283 N m twist. The weld's force is the one to use: it
  includes the wind, which Newton-Euler on the module alone does not separate.
- **Twist is the difference.** 442 left it out; the module's turn in its own plane (peak 282 N m,
  about 15 rad/s² on its 18.8 kg m²) is 36 % of the need at the median take (no-twist / exact
  0.64). 419 added it as a sum of the cups' elastic shares, which reads 20 % high at the median
  (0.95-1.29 per take) and holds pure twist too lightly. The count now takes the exact limit of a
  rigid plate on 16 Coulomb cups (`physics/grip_limit.h`, lower-bound theorem; each cup holds its
  force less its own share of pull and peel), tested against hand cases (`//physics:grip_limit_test`).
- **The window does not matter**: no window reads 0.2-2.4 % higher per take (median 1.0 %). 20 ms stays
  (`captures.csv` `grip_window`: the module on 100 N/mm cups swings at 8.8 Hz).
- So 442's "2,730-2,940 N needed at mu 0.25" is low by the twist; 419's "needs 0.379" was high by
  the sum. The count judges every 4th tick (2 ms).

## R3: four ways of holding, compared by the count

Each row is one count of line P, 18 bays, 153 modules, seed 1, `--threads 4`, run by
`count_option.sh OPTION` (from the root). Every fault in every count is a `grip_slip` with cause
`glass_wet`; **no other fault of any kind appeared in any count**. The count's own draws put 35 of
153 takes (4 bays) on wet glass, twice the share, so beside it: P(slip | wet) and P(slip | dry)
over the 153 takes' needs (wet friction uniform 0.2-0.3) and the per 1,000 they give at the
sourced shares (`expected.py`).

| option | count: slips / 153 (per 1,000) | other faults | most friction needed | P(slip\|wet) | per 1,000 at 12.14 % / 3.40 % wet | s a module (mix) | kg a platform | sources |
|---|---|---|---|---|---|---|---|---|
| base: P's 16 SAB 100 | 30 (196.1) | 0 | 0.388 | 0.617 | 74.9 / 21.0 | 16.034 | 0 | Schmalz 10.01.06.00853, 190 N |
| (a) hooks under the long-side flange in carries and waits | 1 (6.5) | 0 | 0.215 | 0.015 | 1.8 / 0.5 | 16.03-16.34 (ours: opens in the move's 0.3 s settle, or adds it) | +8 on the tool (ours; not in physics' tool mass) | ours (flange 28 x 1.7, Jinko) |
| **(b) 16 SAXM 100 ED-85, 412 N** | **0 (0.0)** | 0 | **0.150** | **0** | **0 / 0** | 16.034 | ~0 (33.8 g a cup) | Schmalz 10.01.19.00009 |
| (c) module arms' torque cap 0.70 | 22 (143.8) | 0 | 0.307 | 0.420 | 51.0 / 14.3 | 16.647 | 0 | planner (`make_slow.py`) |
| (c) cap 0.65 (the least that plans) | 20 (130.7) | 0 | 0.298 | 0.321 | 39.0 / 10.9 | 16.941 | 0 | planner |
| (d) roof over the pallets (wet 3.40 %) | 6 (39.2) | 0 | 0.388 | 0.617 | 21.0 | 16.034 | 0 on the platforms (site roof; 430's canopy) | `wet_share.md` |
| (d) air knife on the next face before each take (wet 0) | 0 (0.0) | 0 | 0.388 | (0.617) | 0 if it leaves no film (ours) | 16.034 (sweeps 1.134 m in ~6 s while the arm is away, ours) | ~+100 (knife, blower, axis; ours) | glass washer-dryers dry with air knives at 12-15 m/min (vendor) |

- (a) The one slip (bay 8, set module 3, step 76, 0.212 against 0.201) is in the set's approach,
  where the hooks are open: there the module comes down 10 mm from the last one set. They are open
  on the take's retreat too, between the module's pallet neighbours.
- (b) Schmalz's SAXM 100: suction force 412 N at -0.6 bar, Ø 111.1 mm, 39.4 high, 17.1 mm
  stroke, 33.8 g, "very dynamic handling of smooth and oily workpieces"; lateral force 230 N dry,
  414 N oily (https://www.schmalz.com/en/10.01.19.00009). The SAB 100's bellows give 190 N from the
  same diameter. The count keeps Schmalz's generic wet 0.2-0.3 (the cup's oily figure, μ ≈ 1.0, is
  for oiled sheet metal and is not used). Four across at 111.1 mm need 0.444 m of the gripper's
  0.6 m plate against the 0.44 m envelope 419 gave (ours): `cup_pitch_short` 0.112.
- (c) The cap is the module arms' `move_torque_limit`, `move_time_optimal` and `leg_time_optimal`
  (0.86 on P); below 0.65 the takes' legs cannot be timed (axis 2 needs 0.60-0.63 of its limit for
  the module's weight). The fastest cap the gate allows still leaves 39 per 1,000: the module's
  weight and its turn in its own plane are a large part of the need at any speed.
- (d) A roof leaves sweat (W2); a knife on the exposed face removes the film just before the grip.
  A stack below the dew point wets again at ~0.005 g/m² s a kelvin (eq. 8): the seconds between
  knife and grip are ours, untested.

## R4: the one to land, and what a bench must show

**Land (b): 16 Schmalz SAXM 100 ED-85 at -0.6 bar** on the module gripper, at a short pitch of
0.112 m. Nothing else; (d)'s roof is not needed for the count but halves the hours a
wet-friction doubt applies (12.14 → 3.40 %).

| | P (v58) | P rounded (442, v59) | Q (v60, chosen by 475) |
|---|---|---|---|
| count, share 12.14 %, slips / 153 | **0** | **0** | **0** (P's cups: 32) |
| wet (every take wet): P(slip), per 1,000 | 0, 0 | 0, 0 | 0, 0 (P's cups: 0.725, 725) |
| dry: P(slip), per 1,000 | 0, 0 | 0, 0 | 0, 0 |
| most friction needed (wet floor 0.20, dry 0.5) | 0.150 | 0.175 | 0.177 (P's cups: 0.403) |
| other faults | 0 | 0 | 0 |
| s a module, mix (< 18.0) | 16.034 | 15.246 | 16.337 |
| platforms a / b (≤ 10,700 each) | 5,554.6 / 4,737.2 kg | the same | 7,104.9 / 6,287.5 kg |
| least clearance in physics (C16 50 mm) | 53.02 mm | 52.97 mm | 52.24 mm |
| KR 210 worst in physics | 0.965 | 0.959 | 0.966 |

C16: the cups sit inside the 1.2 x 0.6 m gripper plate the layout models; no part is added
outside it, and the count's clearances are those of the base count. Wet and dry figures are from
the same counts' per-take needs (`expected.py`).

**Bench test to trust it** (one gripper, real modules): (1) each cup's pull-off on the module's
AR-coated glass at -0.6 bar ≥ 412 N; (2) lateral force on glass sprayed wet and on glass fogged
from a stack below the dew point, ≥ 0.2 of the cup's force (the count's floor) and, for
Schmalz's 1.5 safety at P's worst 0.150 (0.175 rounded), ≥ 0.23 (0.26); (3) a carry of P's
worst take (module 1, step 47 of bay 0) on a wet module with the gripper's cups: no slip
measured on the glass (< 1 mm); (4) the bell cups seal on a module leaning 1° in its pallet.

## R5: dry margin of the winner

Dry glass 0.5 over the most friction needed: **3.33 on P, 2.86 rounded, 2.83 on Q**, against
Schmalz's 1.5 for smooth dense parts (P's SAB 100 cups: 1.29; Q's 1.24). Wet at Schmalz's lowest
0.2: 1.33 / 1.14 / 1.13; at 0.25: 1.67 / 1.43 / 1.41.

## Reproduce

```
docs/rover-cell-wet-grip/wet_share.sh                       # R1: fetch ERA5, --check
docs/rover-cell-wet-grip/count_option.sh base   OUT_DIR     # R3: also a, b, c70, c65, d_roof, d_knife, round_b, q_base, q_b
python3 -I docs/rover-cell-wet-grip/expected.py OUT_DIR/*.json
python3 -I docs/rover-cell-wet-grip/grip_models.py GRIP_TRACE HELD_CSV   # R2
bazel test //physics:grip_limit_test
```

`count_option.sh` prints the count's text (faults by kind and cause) and writes its record.
`counts/` holds this study's texts (`P_<option>.txt`, `Pround_b.txt`, `Q_base.txt`, `Q_b.txt`), records (`.json.gz`), and
the outputs of `expected.py` and `grip_models.py`. Counts
took 38-75 min each, two at a time (2.5 GB each). c70 / c65 plan their layouts first (3.7 min a
type; `make_slow.py`, `rover_cell/bay_count/make_m8.py`); the plans are not committed.

## Ours, said so

The drizzle hour wets the face all hour; the stack's mass and the half-used pallet; a roof stops
all drizzle; the hooks' 8 kg and their timing; the knife's mass, timing and that no film re-forms;
the 0.444 m cup row; P's 16 cups and their pitch (419's).
