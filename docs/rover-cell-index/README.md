# The rover's index: how long until a laden bay is still enough for the stations (task 309)

```
python3 -I docs/rover-cell-index/index_time.py            # R1 table, R2, R3 arithmetic (0.5 s)
python3 -I docs/rover-cell-index/index_time.py --sweep    # + R4 sensitivity
python3 -I docs/rover-cell-index/index_time.py --check    # R5 RK4 check (6 s)
python3 -I docs/rover-cell-index/index_time.py --params   # every input, value, basis
python3 -I docs/rover-cell-index/planned_effect.py PLAN_DIR...   # R3 from re-planned line I
```

Standard library only. Basis: **pub** published, **der** derived, **ours** assumed.
Nothing under `layout/`, `rover_cell/layouts/` or the scorecard is changed (task 304 owns them).

## Answer

| | index, drive start to still + one locate (bay of 9, 2.288 m) |
|---|---|
| Today's model | 3.63 s (drive 2.139 der + 1.487 ours) |
| (a) today's triangle at 2 m/s², free decay | **5.41 s** (3.77-10.49) |
| (b) shaped move (ZVD on the along mode x ZV across x 0.135 s S-curve) | **3.29 s** (3.29-5.59) |
| (c) shaped move + stations that re-sense up to touch | 2.89 s (2.89-3.24) |

- The bay is "still" (R2) when its residual motion is ≤ **0.5 mm along and ≤ 0.3 mm across** at
  the rail and module places: a third of the rails' ±1.4 mm along by sensing and the rail tab's
  ±0.93 mm across in its hole (`library/parts.md`), the other two thirds left to the camera and
  the arm (ours). Modules' ±3.65 / ±2.20 mm are looser. The tube is axially rigid (EA 2.4·10⁸ N),
  so every place moves along with the bay; across is the 1.27 Hz across mode. One depth-camera
  locate (0.30 s, ours; 0.15-0.87 s pub) follows, then an arm may touch.
- Free decay is **longer** than today's figure: the triangle leaves 7-10 mm ringing at 3.05 Hz
  and ζ 0.05 takes ~3 s to bring it under 0.5 mm. A shaped move removes it for +0.85 s of drive.
- **Most sensitive input (R4):** the along mode's damping for free decay (ζ 0.031 → 7.60 s,
  0.10 → 4.25 s) and its frequency for a shaped move (2.56 Hz → 4.29 s, i.e. a shaper tuned to
  the wrong frequency). Both are settled by **one measurement**: a laden rover stopped from
  2 m/s² on the cell floor with an accelerometer at a mast head (frequency and decay of the along
  mode), or the tyre maker's fore-aft stiffness and damping for a 6.50-10 at 727 kg on concrete.
- `index_settle_s` should carry **1.15 s** (der) if the rover's drive runs the shaped move
  (it is software in the drive: no hardware), 3.28 s (der) if it runs today's triangle. Not
  1.487: that is a guess that fits neither.
- **On line I the index is mostly hidden** (re-planned, R3): the arms take during the index and
  first reach the bay 5.0 s after today's index ends, so the steady stop stays 23.91 s at any
  index from 2.14 to 6.54 s. The shaped move gives −0.008 s a module (−0.02 at the 2.14 s floor:
  no lever of ~1 s exists); free decay at central values costs +0.26 s a module (+1.5 at its slow
  end), not the 1.05 / 1.7 that paying every index in full implies.

## Model (`index_time.py`)

- The drive servoes the wheels, so the commanded profile is the base of a 2-DOF chain: chassis
  (1,500 kg, `rover_envelope.json`) on the tyres' fore-aft compliance, bay (410.3 / 365.3 kg) on
  the masts' along compliance. k_masts from "rover held rigid: 6.96 Hz along", k_tyres fitted
  so the first mode is the library's along mode (2.56 / 3.05 / 3.39 Hz, run 160). The coupled
  second mode lands at ~8.05 Hz. Neither replaces a library number; both are fitted to them.
- Across: the 1.27 Hz across mode (1.23-1.31) forced by κ = sin(heading error) of the along
  acceleration, 1.0 / 0.5 / 0° (ours, from 166's ±1.0° design error).
- Damping: along ζ 0.031 / 0.05 / 0.10 (pub: loaded forklift mast; tyre on hard ground; tyre
  central, 128); mast mode 0.005 / 0.031 / 0.05 (rover.md's bracket); across as along.
- The response to a piecewise-constant acceleration is exact segment by segment; shapers are
  impulse trains convolved with the profile (S-curve = a 24-step moving average). "Still" is
  when the sum of the modes' decaying envelopes at the bay falls below the tolerance; each case
  is the worst over its frequency ±5 % so no row rests on a lucky stopping phase.
- low = slow end of every range at once; high = fast end; the shapers are always designed at
  the central 3.05 Hz, ζ 0.05 (the designer does not know the true values).

## R1: index time by case (s), still = 0.5 mm along / 0.3 mm across, + 0.30 s locate

low = slow end of every range (f_along 2.56 Hz, zeta 0.031, mast zeta 0.005, kappa 1 deg);
central = 3.05 Hz, 0.05, 0.031, 0.5 deg; high = 3.39 Hz, 0.10, 0.05, 0 deg; each the worst
over its frequency +-5 %. 'still' = along <= 0.5 mm and across <= 0.3 mm at the bay.

| bay | m | case | drive s | residual at stop along / across mm (central) | index low | central | high | binds (central) | basis |
|---|---|---|---|---|---|---|---|---|---|
| 9 | 2.288 | (a) today's triangle/trapezoid at 2 m/s2, free decay | 2.139 | 9.8 / 0.63 | 10.49 | **5.41** | 3.77 | along | der (ours: ranges) |
| 9 | 2.288 | (b) S-curve, jerk time 1/f_along = 0.328 s | 2.460 | 0.4 / 0.43 | 7.62 | **3.64** | 2.88 | across | der |
| 9 | 2.288 | (b) ZV shaper on the along mode (3.05 Hz, zeta 0.05) | 2.303 | 0.2 / 0.47 | 8.13 | **3.73** | 2.97 | across | der |
| 9 | 2.288 | (b) ZVD shaper on the along mode | 2.467 | 0.0 / 0.36 | 6.97 | **3.23** | 2.77 | across | der |
| 9 | 2.288 | (b) ZVD along x ZV across x S-curve 0.135 s (mast mode) | 2.988 | 0.0 / 0.02 | 5.59 | **3.29** | 3.29 | along | der |
| 9 | 2.288 | (c) drive damps the along mode (zeta 0.30), triangle | 2.139 | 6.5 / 0.63 | 8.68 | **4.25** | 2.88 | across | der + ours (zeta) |
| 9 | 2.288 | (c) active along + ZV across + S-curve 0.135 s | 2.660 | 2.2 / 0.04 | 3.39 | **3.23** | 3.15 | along | der + ours (zeta) |
| 9 | 2.288 | (c) feet down after the stop (0.6-1.6 s), then free decay | 2.139 | 9.8 / 0.40 | 18.69 | **4.87** | 3.75 | along | der (160) + ours |
| 9 | 2.288 | (c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm) | 2.594 | 0.0 / 0.31 | 3.24 | **2.89** | 2.89 | along | der + ours (tol) |
| 9 | 1.144 | (a) today's triangle/trapezoid at 2 m/s2, free decay | 1.513 | 11.5 / 0.02 | 7.64 | **4.98** | 3.22 | along | der (ours: ranges) |
| 9 | 1.144 | (b) S-curve, jerk time 1/f_along = 0.328 s | 1.834 | 0.7 / 0.01 | 4.64 | **2.46** | 2.34 | along | der |
| 9 | 1.144 | (b) ZV shaper on the along mode (3.05 Hz, zeta 0.05) | 1.677 | 0.9 / 0.01 | 5.33 | **2.55** | 2.44 | along | der |
| 9 | 1.144 | (b) ZVD shaper on the along mode | 1.841 | 0.1 / 0.05 | 3.04 | **2.14** | 2.14 | along | der |
| 9 | 1.144 | (b) ZVD along x ZV across x S-curve 0.135 s (mast mode) | 2.362 | 0.0 / 0.00 | 2.66 | **2.66** | 2.66 | along | der |
| 9 | 1.144 | (c) drive damps the along mode (zeta 0.30), triangle | 1.513 | 7.3 / 0.09 | 2.55 | **2.33** | 2.25 | along | der + ours (zeta) |
| 9 | 1.144 | (c) active along + ZV across + S-curve 0.135 s | 2.033 | 2.2 / 0.01 | 2.76 | **2.60** | 2.53 | along | der + ours (zeta) |
| 9 | 1.144 | (c) feet down after the stop (0.6-1.6 s), then free decay | 1.513 | 11.5 / 0.01 | 12.76 | **4.37** | 3.20 | along | der (160) + ours |
| 9 | 1.144 | (c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm) | 1.968 | 0.0 / 0.05 | 2.27 | **2.27** | 2.27 | along | der + ours (tol) |
| 8 | 2.288 | (a) today's triangle/trapezoid at 2 m/s2, free decay | 2.139 | 9.9 / 0.63 | 10.24 | **5.40** | 3.73 | along | der (ours: ranges) |
| 8 | 2.288 | (b) S-curve, jerk time 1/f_along = 0.328 s | 2.460 | 0.4 / 0.43 | 7.62 | **3.64** | 2.87 | across | der |
| 8 | 2.288 | (b) ZV shaper on the along mode (3.05 Hz, zeta 0.05) | 2.303 | 0.4 / 0.47 | 7.82 | **3.73** | 2.96 | across | der |
| 8 | 2.288 | (b) ZVD shaper on the along mode | 2.467 | 0.0 / 0.36 | 6.97 | **3.23** | 2.77 | across | der |
| 8 | 2.288 | (b) ZVD along x ZV across x S-curve 0.135 s (mast mode) | 2.988 | 0.0 / 0.02 | 5.05 | **3.29** | 3.29 | along | der |
| 8 | 2.288 | (c) drive damps the along mode (zeta 0.30), triangle | 2.139 | 6.2 / 0.63 | 8.68 | **4.25** | 2.86 | across | der + ours (zeta) |
| 8 | 2.288 | (c) active along + ZV across + S-curve 0.135 s | 2.660 | 2.1 / 0.04 | 3.38 | **3.22** | 3.14 | along | der + ours (zeta) |
| 8 | 2.288 | (c) feet down after the stop (0.6-1.6 s), then free decay | 2.139 | 9.9 / 0.40 | 18.09 | **4.88** | 3.72 | along | der (160) + ours |
| 8 | 2.288 | (c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm) | 2.594 | 0.0 / 0.31 | 2.89 | **2.89** | 2.89 | along | der + ours (tol) |
| 8 | 1.144 | (a) today's triangle/trapezoid at 2 m/s2, free decay | 1.513 | 11.3 / 0.03 | 6.67 | **4.97** | 3.18 | along | der (ours: ranges) |
| 8 | 1.144 | (b) S-curve, jerk time 1/f_along = 0.328 s | 1.834 | 0.8 / 0.01 | 3.72 | **2.59** | 2.33 | along | der |
| 8 | 1.144 | (b) ZV shaper on the along mode (3.05 Hz, zeta 0.05) | 1.677 | 1.1 / 0.01 | 4.22 | **2.78** | 2.43 | along | der |
| 8 | 1.144 | (b) ZVD shaper on the along mode | 1.841 | 0.0 / 0.05 | 2.14 | **2.14** | 2.14 | along | der |
| 8 | 1.144 | (b) ZVD along x ZV across x S-curve 0.135 s (mast mode) | 2.362 | 0.0 / 0.00 | 2.66 | **2.66** | 2.66 | along | der |
| 8 | 1.144 | (c) drive damps the along mode (zeta 0.30), triangle | 1.513 | 7.0 / 0.09 | 2.47 | **2.30** | 2.23 | along | der + ours (zeta) |
| 8 | 1.144 | (c) active along + ZV across + S-curve 0.135 s | 2.033 | 2.1 / 0.01 | 2.74 | **2.59** | 2.51 | along | der + ours (zeta) |
| 8 | 1.144 | (c) feet down after the stop (0.6-1.6 s), then free decay | 1.513 | 11.3 / 0.02 | 10.94 | **4.39** | 3.17 | along | der (160) + ours |
| 8 | 1.144 | (c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm) | 1.968 | 0.0 / 0.05 | 2.27 | **2.27** | 2.27 | along | der + ours (tol) |

(c) feet: feet down 0.6-1.6 s after the stop (run 160) then the rover is held and the bay rings
on its masts alone; they only add time (low 18.7 s with the mast's ζ 0.005). Parking brakes add
nothing: the servo already holds the wheels and the compliance is in the tyres. Active damping
(ζ 0.30 on the along mode, ours) alone leaves the across mode ringing; with the across ZV it
reaches 3.23 s (3.15-3.39), the narrowest range of any case.

## R5: time-domain check (`--check`)

| | peak along after the stop, mm | last time x_bay beyond +-0.5 mm, s after the stop |
|---|---|---|
| RK4 on the physical 2-DOF (h = 10 us) | 7.24 | 2.69 |
| modal envelope (this model, exact segments) | 7.59 (envelope) | 2.82 (envelope) |

Modes at the central case: 3.05 Hz (bay share 1.17), 8.05 Hz (bay share -0.17)
(The envelope bounds the motion: its time is the later of the two by up to a half period.)
Case (a) through this check's single-frequency path: index 5.26 s (row above: the worst of +-5 %).

## R3: what each case does to line I

Arithmetic if every index were paid in full (the task's premise): d(s a module) =
d(index) x 5 x 2 bays / 17 modules = 0.588 x d(index) on the mix (the task's 5.4/9 = 0.60).
Planned: line I re-planned with each index (the column 'planned').

| case (2.288 m, central, bay of 9) | index s | d index s | steady stop s, paid in full | d s a module, paid in full | d s a module, planned | index_settle_s it implies |
|---|---|---|---|---|---|---|
| (a) today's triangle/trapezoid at 2 m/s2, free decay | 5.41 (3.77-10.49) | +1.79 | 25.69 | +1.05 | +0.262 (+0.021 to +1.534) | 3.28 |
| (b) S-curve, jerk time 1/f_along = 0.328 s | 3.64 (2.88-7.62) | +0.02 | 23.92 | +0.01 | +0.003 (-0.013 to +0.815) | 1.50 |
| (b) ZV shaper on the along mode (3.05 Hz, zeta 0.05) | 3.73 (2.97-8.13) | +0.11 | 24.01 | +0.06 | +0.016 (-0.012 to +0.943) | 1.60 |
| (b) ZVD shaper on the along mode | 3.23 (2.77-6.97) | -0.40 | 23.50 | -0.23 | -0.009 (-0.015 to +0.651) | 1.09 |
| (b) ZVD along x ZV across x S-curve 0.135 s (mast mode) | 3.29 (3.29-5.59) | -0.34 | 23.56 | -0.20 | -0.008 (-0.008 to +0.305) | 1.15 |
| (c) drive damps the along mode (zeta 0.30), triangle | 4.25 (2.88-8.68) | +0.62 | 24.52 | +0.37 | +0.091 (-0.013 to +1.080) | 2.11 |
| (c) active along + ZV across + S-curve 0.135 s | 3.23 (3.15-3.39) | -0.39 | 23.51 | -0.23 | -0.009 (-0.010 to -0.006) | 1.10 |
| (c) feet down after the stop (0.6-1.6 s), then free decay | 4.87 (3.75-18.69) | +1.24 | 25.14 | +0.73 | +0.182 (+0.018 to +3.593) | 2.73 |
| (c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm) | 2.89 (2.89-3.24) | -0.73 | 23.17 | -0.43 | -0.013 (-0.013 to -0.009) | 0.75 |

planned = line I's mix re-planned at five index values, interpolated linearly (extrapolated past 6.54 s on the last slope, 0.25 s a module per s of index).
Re-plans: index 2.139 s -> 14.830 s a module, index 3.289 s -> 14.845 s a module, index 3.626 s -> 14.853 s a module, index 5.419 s -> 15.116 s a module, index 6.539 s -> 15.397 s a module
The steady stop (index start to the next index start) stays 23.91 s at every value: arms take during the index (takes_early) and first reach the bay 5.0 s after today's index ends, so the stop absorbs the index; the mix moves only through the first and last stops of a bay and the 8s' bay changes.

Line I re-planned (`plan_layout`, three bays at 9 and at 8, scratch copies of the two layouts
with only `index_settle_s` changed; nothing committed), read by `planned_effect.py`:

| index_settle_s | index s | cycle at 9 s | at 8 s | s a module | steady stop s | first arm reaches the bay after the index s |
|---|---|---|---|---|---|---|
| 0 | 2.139 | 130.12 | 121.99 | 14.830 | 23.91 | 6.50 |
| 1.15 | 3.289 | 130.04 | 122.33 | 14.845 | 23.91 | 5.35 |
| 1.487 (today) | 3.626 | 130.03 | 122.47 | 14.853 | 23.91 | 5.01 |
| 3.28 | 5.419 | 130.96 | 126.01 | 15.116 | 23.91 | 3.22 |
| 4.4 | 6.539 | 133.03 | 128.72 | 15.397 | 23.91 | 2.10 |

- Shortening the index is **not a lever on line I**: the whole 1.487 s removed gives 0.023 s a
  module (paid in full it would be 0.87). The arms take during the index and the module
  station binds the stop; the stop absorbs the index.
- Lengthening it costs about **0.25 s a module per second of index** above ~3.6 s (planned),
  a third to a half of the 0.588 paid-in-full arithmetic; free decay at the central values
  (5.42 s) costs +0.26 s a module, at its slow end (10.5 s) about +1.5.

## R4: sensitivity (`--sweep`, bay of 9, 2.288 m, one input at a time from central)

| input | low end | high end | index s at low / high, (a) | (b) ZVD x |
|---|---|---|---|---|
| (central) | | | 5.41 | 3.29 |
| zeta_along | 0.031 | 0.1 | 7.60 / 4.25 | 3.29 / 3.29 |
| f_along Hz | 2.56 | 3.39 | 7.15 / 5.44 | 4.29 / 3.29 |
| f_along hard floor | 3.82 | 3.82 | 4.25 / 4.25 | 3.29 / 3.29 |
| m_rover kg | 1000 | 1500 | 5.40 / 5.41 | 3.29 / 3.29 |
| tol along/across mm | 0.25/0.15 | 1.0/0.6 | 6.11 / 4.72 | 3.29 / 3.29 |
| zeta_mast | 0.005 | 0.05 | 5.65 / 5.41 | 3.29 / 3.29 |
| kappa | 0.0175 | 0.0 | 5.98 / 5.41 | 3.29 / 3.29 |
| zeta_across | 0.031 | 0.1 | 5.89 / 5.41 | 3.29 / 3.29 |

## R6: published figures

- No published settle time of an AGV or straddle carrier stopping a long flexible load was found
  (searches 2026-12-08). The nearest: a heavy industrial AGV docking at an assembly station to
  ~1 cm and 0.05° (MDPI Sensors 25(19) 6108, pub); mechanical docking ±3 mm, ±0.5 mm with
  locating features (US 8,509,981, pub); ASTM F3499-21 tests an A-UGV's stopped repeatability
  but publishes no times. Input shaping on mobile bases: ZV/ZVD/EI theory and robustness
  (Singhose; Specified-duration shapers, PMC9704665) and a mobile platform with a flexible beam
  (search results) — methods, not settle figures for a rover like ours.
- Locate time: Zivid 2+ R-series capture < 150 ms (pub, press release); Zivid's calculator's
  3-acquisition example 870 ms (pub).
