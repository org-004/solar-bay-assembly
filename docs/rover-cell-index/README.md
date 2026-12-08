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

TABLE_R1

(c) feet: feet down 0.6-1.6 s after the stop (run 160) then the rover is held and the bay rings
on its masts alone; they only add time (low 18.7 s with the mast's ζ 0.005). Parking brakes add
nothing: the servo already holds the wheels and the compliance is in the tyres. Active damping
(ζ 0.30 on the along mode, ours) alone leaves the across mode ringing; with the across ZV it
reaches 3.23 s (3.15-3.39), the narrowest range of any case.

## R5: time-domain check (`--check`)

TABLE_R5

## R3: what each case does to line I

PLANNED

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
