# Seconds the module arm can win back on line N (task 402)

A planning study on line N (v55, chosen) as it stood at this run's start, `main` at `88ea762`
(the commit after N's `2a39d81`; its planner change keeps plans byte-identical: N's committed
plans of both types re-planned here to the byte on seed 1). Nothing under `rover_cell/` changes:
each probe is N with one change to the module arm's work, written by `probes.py` into a scratch
`LAYOUT_DIR`, planned three bays a type by `run_probes.sh` (`plan_layout --seed S --threads 4`,
about 4 min and 2.9 GB a plan, one at a time), its plan kept here as an extract
(`plans/*.json.gz`: events, steps and each arm's segments without paths; a full plan is 4 MB),
with the KR 210's inverse-dynamics torque on every segment of every bay (`torque.py`, from
`torque_steps --segments`, the gate's figures). Every table below is printed by a script from
those committed files:

    python3 -I docs/rover-cell-module-seconds/probes.py DIR        # the probe layouts
    BIN=... LAYOUTS=DIR OUT=... docs/rover-cell-module-seconds/run_probes.sh SEED PROBE...
    python3 -I docs/rover-cell-module-seconds/table.py --check README.md   # R1, R4 (exit 0)
    python3 -I docs/rover-cell-module-seconds/gripper.py                   # R2

## The answer

- **Lever 1, the light pair gripper (58 kg): open, 0.48 s a module, once its module arm is timed
  at 0.87** (0.39 / 0.57 on seeds 1 / 2). Timed as N (0.88 for the closed pair and empty moves)
  it wins 0.53 s (0.41 / 0.60 / 0.59 on three seeds) and passes the inverse-dynamics gate, but
  **clips in physics** on the bay of 8: step 95 (the pair's set of module 6) reads 1.000 at j6
  at the same 0.879 inverse-dynamics ratio that reads 0.9952 with N's 90 kg gripper, so the
  lighter load's excess is at least +0.121, more than the 0.88 limit allows. At 0.87 the same
  step reads 0.9911, 0 clips. Its first bending mode under the pair is about 18 Hz, above the
  10 Hz the planner's moves excite (R2).
- **Lever 2, the off-axis hold: closed.** Its ceiling (the off-axis segments timed at 0.88 like
  the rest, as if no take held a module off the axis) wins 0.045 / 0.044 s a module, under the
  0.05 s line, and as planned that timing fails the 0.86 gate (0.879 off the axis). 385's
  ~0.06 s estimate is confirmed as an upper bound.
- **Lever 3, the tack hold:**
  - **3a, two tacks a stop instead of four: closed (+0.002 / +0.006 s).** A module's two tacks
    (holes 2 and 3) are set at once by its two rivet arms, so dropping one does not shorten the
    hold: the hold is one tack's set.
  - **3b, faster tacks or letting go during the tack: 0.59 s a module for each second taken off
    a stop's hold** (−1.00 s a stop exactly, both seeds: the hold is on the module arm's critical
    path second for second). Open only on a measured tack: the 3.0 s set is ours (no maker
    publishes a battery tool's cycle, run 350), and letting go before the tack's mandrel breaks
    needs the joint to hold an untacked module.
- **Lever 4 (found here), the module arm's wait pose lowered toward pallet 0's take: open, 0.21 s
  a module** (0.10 / 0.29 / 0.23 on three seeds). N parks 25° of j3 above the stop's first take
  and spends 0.85 s a stop dropping onto it; lowering the wait pose 60 % of the way (j3 155° →
  140°) passes the checker, plans and verifies on all six draws, and leaves physics as N's
  (bay of 8: 0.9952, 0 clips). The whole way (j3 130°) fails the checker (the beam within 50 mm
  of pallet 0's module frame).
- **Best combination with no assumed process time: 1′ + 4, 0.63 s a module** (0.54 / 0.73;
  seed 1: 17.388 → 16.843 s), physics on bay 0 of both types 0 clips (worst 0.9867 at 9,
  0.9911 at 8). With 3b's 1.0 s off the hold, about 0.59 s more, on an assumed tack.

N itself moves 17.388 / 17.630 / 17.821 s a module on seeds 1 / 2 / 3 (0.43 s apart): every
change above is against N on the same seed, never against the committed 17.388.

## R1: the levers on two seeds (three for 1, 4 and N)

Each change is the probe's mix (3 × (cycle at 9 + cycle at 8) / 51) less N's on the same seed.
Torque: the KR 210's worst inverse-dynamics ratio over every segment of every bay of both types
and every seed, off the axis (holding one module: frame 1's alone or the pair open) against 0.86
and otherwise against 0.88 (`layout/torque_limits.h`). Verdict rule: closed if any seed wins
under 0.05 s or the gate fails.

| probe | seed | cycle 9 / 8, s | s a module (mix) | N same seed | change |
|---|---|---|---|---|---|
| N (v55) | 1 | 149.62 / 145.97 | 17.388 | 17.388 | +0.000 |
| N (v55) | 2 | 153.64 / 146.07 | 17.630 | 17.630 | +0.000 |
| N (v55) | 3 | 154.65 / 148.32 | 17.821 | 17.821 | +0.000 |
| 1. light pair gripper (58 kg, 392), N's 0.86 / 0.88 | 1 | 146.17 / 142.43 | 16.976 | 17.388 | -0.411 |
| 1. light pair gripper (58 kg, 392), N's 0.86 / 0.88 | 2 | 148.35 / 141.17 | 17.031 | 17.630 | -0.599 |
| 1. light pair gripper (58 kg, 392), N's 0.86 / 0.88 | 3 | 149.43 / 143.57 | 17.236 | 17.821 | -0.586 |
| 1'. light pair gripper, closed pair and empty at 0.87 | 1 | 146.41 / 142.62 | 17.001 | 17.388 | -0.386 |
| 1'. light pair gripper, closed pair and empty at 0.87 | 2 | 148.62 / 141.39 | 17.060 | 17.630 | -0.571 |
| 2. off-axis hold removed (ceiling: off-axis at 0.88) | 1 | 149.24 / 145.59 | 17.343 | 17.388 | -0.045 |
| 2. off-axis hold removed (ceiling: off-axis at 0.88) | 2 | 153.28 / 145.69 | 17.586 | 17.630 | -0.044 |
| 3a. one tack a module (two a stop) | 1 | 149.62 / 146.00 | 17.390 | 17.388 | +0.002 |
| 3a. one tack a module (two a stop) | 2 | 153.64 / 146.18 | 17.636 | 17.630 | +0.006 |
| 3b. tacks 2.0 s (or let go 1.0 s into the tack) | 1 | 144.62 / 140.97 | 16.799 | 17.388 | -0.588 |
| 3b. tacks 2.0 s (or let go 1.0 s into the tack) | 2 | 148.64 / 141.07 | 17.042 | 17.630 | -0.588 |
| 1 + 3b | 1 | 141.17 / 137.43 | 16.388 | 17.388 | -1.000 |
| 1 + 3b | 2 | 143.35 / 136.17 | 16.443 | 17.630 | -1.188 |
| 4. module arm's wait pose lowered (j3 155 -> 140 deg) | 1 | 150.83 / 143.02 | 17.285 | 17.388 | -0.102 |
| 4. module arm's wait pose lowered (j3 155 -> 140 deg) | 2 | 151.00 / 143.76 | 17.339 | 17.630 | -0.291 |
| 4. module arm's wait pose lowered (j3 155 -> 140 deg) | 3 | 152.83 / 146.30 | 17.596 | 17.821 | -0.225 |
| 1 + 4 | 1 | 145.99 / 139.93 | 16.819 | 17.388 | -0.569 |
| 1 + 4 | 2 | 146.58 / 140.32 | 16.877 | 17.630 | -0.754 |
| 1' + 4 | 1 | 146.25 / 140.09 | 16.843 | 17.388 | -0.544 |
| 1' + 4 | 2 | 146.85 / 140.54 | 16.905 | 17.630 | -0.725 |

| lever | change on each seed (1 / 2 / 3), s a module | mean | KR 210 worst ratio: off the axis; otherwise | verdict |
|---|---|---|---|---|
| N (v55), the base | 0 | 0 | 0.8592 / 0.86 (j6 m8 step 217 s2); 0.8800 / 0.88 (j3 m9 step 204 s1) | base |
| 1. light pair gripper (58 kg, 392), N's 0.86 / 0.88 | -0.411 / -0.599 / -0.586 | -0.532 | 0.8593 / 0.86 (j1 m8 step 267 s3); 0.8800 / 0.88 (j3 m9 step 292 s1) | closed as timed: clips in physics (m8 step 95 j6) |
| 1'. light pair gripper, closed pair and empty at 0.87 | -0.386 / -0.571 | -0.478 | 0.8591 / 0.86 (j1 m9 step 157 s1); 0.8700 / 0.88 (j3 m9 step 232 s1) | **open: 0.48 s a module** |
| 2. off-axis hold removed (ceiling: off-axis at 0.88) | -0.045 / -0.044 | -0.044 | 0.8791 / 0.86 (j1 m9 step 41 s2); 0.8800 / 0.88 (j3 m9 step 204 s1) | closed: wins under 0.05 s on a seed, and as planned it fails the 0.86 gate |
| 3a. one tack a module (two a stop) | +0.002 / +0.006 | +0.004 | 0.8592 / 0.86 (j6 m8 step 217 s2); 0.8800 / 0.88 (j3 m9 step 204 s1) | closed: wins under 0.05 s on a seed |
| 3b. tacks 2.0 s (or let go 1.0 s into the tack) | -0.588 / -0.588 | -0.588 | 0.8592 / 0.86 (j6 m8 step 217 s2); 0.8800 / 0.88 (j3 m9 step 204 s1) | open with 0.59 s a module, the 2.0 s tack is assumed (no maker publishes the tool's cycle, run 350): open only on a measured tack |
| 1 + 3b | -1.000 / -1.188 | -1.094 | 0.8591 / 0.86 (j1 m9 step 157 s1); 0.8800 / 0.88 (j3 m9 step 292 s1) | open with 1.09 s a module, as 3b, and with lever 1 timed as N, which clips in physics on the bay of 8 (1 + 4's record): 1' (0.87) is the one to add to 3b |
| 4. module arm's wait pose lowered (j3 155 -> 140 deg) | -0.102 / -0.291 / -0.225 | -0.206 | 0.8592 / 0.86 (j1 m9 step 177 s3); 0.8800 / 0.88 (j3 m9 step 204 s1) | **open: 0.21 s a module** |
| 1 + 4 | -0.569 / -0.754 | -0.661 | 0.8591 / 0.86 (j1 m9 step 157 s1); 0.8800 / 0.88 (j3 m9 step 390 s1) | closed as timed: clips in physics (m8 step 95 j6) |
| 1' + 4 | -0.544 / -0.725 | -0.635 | 0.8591 / 0.86 (j1 m9 step 157 s1); 0.8700 / 0.88 (j3 m9 step 312 s1) | **open: 0.63 s a module** |

| probe (bay of 9, bay 1, stop 4, seed 1 / 2 / 3) | stop s | module arm busy / hold / idle, s |
|---|---|---|
| N (v55) | 27.22 / 30.06 / 28.63 | 23.79 / 3.43 / 0.00 ; 26.64 / 3.43 / 0.00 ; 25.20 / 3.43 / 0.00 |
| 1. light pair gripper (58 kg, 392), N's 0.86 / 0.88 | 26.44 / 26.95 / 27.83 | 23.01 / 3.43 / 0.00 ; 23.52 / 3.43 / 0.00 ; 24.40 / 3.43 / 0.00 |
| 1'. light pair gripper, closed pair and empty at 0.87 | 26.47 / 26.98 | 23.05 / 3.43 / 0.00 ; 23.56 / 3.43 / 0.00 |
| 2. off-axis hold removed (ceiling: off-axis at 0.88) | 27.11 / 29.95 | 23.68 / 3.43 / 0.00 ; 26.53 / 3.43 / 0.00 |
| 3a. one tack a module (two a stop) | 27.46 / 30.07 | 24.03 / 3.43 / 0.00 ; 26.64 / 3.43 / 0.00 |
| 3b. tacks 2.0 s (or let go 1.0 s into the tack) | 26.22 / 29.06 | 23.79 / 2.43 / 0.00 ; 26.64 / 2.43 / 0.00 |
| 1 + 3b | 25.44 / 25.95 | 23.01 / 2.43 / 0.00 ; 23.52 / 2.43 / 0.00 |
| 4. module arm's wait pose lowered (j3 155 -> 140 deg) | 29.79 / 28.50 / 28.16 | 26.36 / 3.43 / 0.00 ; 25.08 / 3.43 / 0.00 ; 24.74 / 3.43 / 0.00 |
| 1 + 4 | 27.38 / 26.67 | 23.96 / 3.43 / 0.00 ; 23.25 / 3.43 / 0.00 |
| 1' + 4 | 27.42 / 26.72 | 24.00 / 3.43 / 0.00 ; 23.30 / 3.43 / 0.00 |

Steady stop (R4): the bay of 9, bay 1, stop 4, index included, as `docs/rover-cell-line-m/compare.py`
counts it (hold = the wait at the work pose holding the pair). The module arm is never idle in
any probe: it binds every stop.

## The probes

| probe | change to N (`probes.py`) | basis |
|---|---|---|
| 1 `light` | pair gripper `mass_kg` 90 → 58.0; the planner spreads it over the same boxes by volume (`layout/layout_model.h`), which gives 392's loaded 122.8 kg / 82.2 kg m² (82.1 in 392) | derived (392) |
| 2 `offaxis` | `off_axis_torque_limit` 0.86 → 0.88: the ceiling of any take order without an off-axis hold; `plan_layout` refuses it, so it was planned with `no_refusal.patch` (probe-only, not on this branch's code) | ceiling |
| 3a `onetack` | `line.rivets_held` [[2,3],[2,3]] → [[2],[2]]: one tack a module, two a stop; hole 3 becomes a finish | the task's |
| 3b `tack2` | each tack's `rivet` work 3.0 → 2.0 s (the finishes stay 3.0 s; a work row split per arm) | assumed |
| 1′ `light87` | `light`, and the module arm's `move_torque_limit`, `move_time_optimal`, `leg_time_optimal` 0.88 → 0.87 (off-axis stays 0.86), after `light` clipped in physics | derived (this run's physics) |
| 4 `wait` | module arm `wait_joints_deg` [150, −65, 155, 62, −76, 246] → [148.8, −66.8, 140, 61.4, −76, 246], 60 % of the way to take 14's approach in N's plan | found here |

## R2: the light pair gripper

Run 392's derived gripper (branch `org/392-find-a-lighter-way-to-set`, `1fdb78c`): 80/20 1530
profile for frames and beam, the rest ours. Loaded inertia by the planner's rule (above).

| Light pair gripper part | kg | basis |
|---|---|---|
| frames, 2 x 4.8 m of 80/20 1530 at 3.60 kg/m | 34.6 | derived |
| cups, hoses, manifold, 2 frames | 4.0 | ours |
| beam, 2 x 1.444 m of 80/20 1530 | 10.4 | derived |
| spreading slide, 40 mm | 4.0 | ours |
| flange adapter and standoff | 5.0 | ours |
| **total** | **58.0** | derived 45.0, ours 13.0 |

| Loaded pair | kg | Iz about the flange axis, kg m2 |
|---|---|---|
| line N's 90 kg gripper | 154.8 | 95.1 |
| light gripper 58.0 kg | 122.8 | 82.2 |

| First bending mode under the pair | k, N/m | moving kg | f1, Hz | static deflection at 6.2 m/s2, mm | residual of a 0.1 s jerk rise |
|---|---|---|---|---|---|
| beam, weak axis (as laid in the layout) | 697987 | 52.5 | 18.3 | 0.47 | 0.086 |
| beam, strong axis (on edge) | 2610505 | 52.5 | 35.5 | 0.12 | 0.089 |
| frame, its own (three 1.2 m members, weak axis) | | | 63.5 | | |

f1 18.3 Hz against 10.0 Hz excited (1 / jerk_rise_s): above

Method of the mode: the beam is two 1530 bars laid flat (the layout's beam box is 40 mm deep);
each half is a cantilever from the standoff's face (0.08 m off the axis) to its frame's centre
(0.572 m), L = 0.492 m, k = 2 × 3EI/L³ about the weak axis (I = 0.4824 in⁴, 8020.net's 1530
listing; E = 69 GPa, 6063-T6), carrying its frame, cups and module (51.7 kg) plus 0.236 of the
beam over L (Rayleigh). Standoff, adapter and flange are taken as rigid, which overstates the
mode; the frame's own mode (three 1.2 m members cantilevered 0.5 m each side) is 63.5 Hz. The
planner's moves rise in jerk over `jerk_rise_s` 0.1 s and settle in 0.3 s, so their content
falls off above 10 Hz: **f1 ≈ 18 Hz is above it** (1.8×), and a 0.1 s jerk ramp leaves about
0.09 of the 0.47 mm static deflection at 6.2 m/s², about 0.04 mm, against the rivet noses'
capture of millimetres. Not built, not tested: a measured mode (tap test) or an FE model of the
real frames is what would settle it; at 10-18 Hz the settle time, not the seconds, would move.


## R3: physics on bay 0 of each type

`run_physics -- <name> --bay 0 --write` on the seed-1 plans (about 5 min and 1.2 GB a type), the
records in `physics/` with N's committed ones for reference. Every arm other than the module
arm reads as on N (rivet arms at most 0.892, nut arms 0.904, rail arms 0.874).

| physics, bay 0, seed 1 | steps | module arm worst: ratio, joint, step | clips (any arm) |
|---|---|---|---|
| rover_cell_line_n | 127 | 0.9891 j3, step 41 (take module 1) | 0 |
| rover_cell_line_n_light87_m8 | 114 | 0.9911 j6, step 95 (set module 6) | 0 |
| rover_cell_line_n_light87_wait | 127 | 0.9867 j3, step 41 (take module 1) | 0 |
| rover_cell_line_n_light87_wait_m8 | 114 | 0.9911 j6, step 95 (set module 6) | 0 |
| rover_cell_line_n_light_m8 | 114 | 1.0000 j6, step 95 (set module 6) | module_arm step 95 j6 |
| rover_cell_line_n_light_wait | 127 | 0.9867 j3, step 41 (take module 1) | 0 |
| rover_cell_line_n_light_wait_m8 | 114 | 1.0000 j6, step 95 (set module 6) | module_arm step 95 j6 |
| rover_cell_line_n_m8 | 114 | 0.9952 j6, step 95 (set module 6) | 0 |
| rover_cell_line_n_wait_m8 | 114 | 0.9952 j6, step 95 (set module 6) | 0 |

- The light gripper at N's timing (`light`, `light_wait`) clips at the pair's set on the bay of 8;
  the lowered wait pose alone (`wait`) changes nothing there (0.9952, as N).
- **1′ + 4 has 0 clips on both types**: tightest 0.9911 j6 on the bay of 8 (N: 0.9952) and
  0.9867 j3 at step 41 on the bay of 9 (N: 0.9891).
- The limits are N's except 1′'s 0.87, set from this one clip: the light gripper's own excess
  table (385's `excess.py` over its record) is not made here.
