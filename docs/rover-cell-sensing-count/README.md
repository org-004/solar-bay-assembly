# Rover cell: camera error and missed looks in the fault count, under the canopy (task 431)

Task 421 found that a camera's noise under a skirted canopy takes at most a third of the
tightest look's room, and that what binds is whether a look returns usable points at all: the
look-miss rate, which no maker publishes and only a bench test can measure. Task 423's canopy C1
(line Q, v60) leaves its worst look at 15.5 klux. This task puts every look's camera error at
that light and a stated miss rate into the fault count (`physics/fault_count.h`, "The looks";
`physics/fault_looks.cc`), gives the cell a defined response to a missed look, and gives the
count at four miss rates so the owner can see what a bench test is worth.

## How to run it

One count of line Q (or of v61, line Q with SAXM cups, below) at seed 1, 153 modules (nine bays of 9 and nine of 8), ~25 minutes at
`--threads 4`, prints every figure below; the four rates add no physics:

    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --threads 4
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_saxm --slots 7.1x13.5 --threads 4

`--write` writes the line's record (`rover_cell/faults/<name>.json`, at the table's rates:
the planning value), which the KPI reads for the chosen version. `--look-miss 0,0.001,0.01,0.05` (the default) sets the sweep's
rates, `--look-target 1` the sensing faults per 1,000 modules R4's target rates are found for.
The target rates need many modules: `--reuse 100` (15,300 modules; the looks' rows enter no
physics, so reusing each bay's physics is exact for them).

The text's section "sensing (task 431)" gives, at the table's rates and at each sweep rate:
all faults and per 1,000, line stops and recovered, the sensing faults (looks retried, missed,
coarse looks off their room, and faults whose largest term is a look's camera row) by look
kind, the seconds the retries add a module and the seconds a module over the mix (the scored
cycle_s of both types over their 17 modules, plus the retries). Then each kind's target rate.

`bazel test //physics:fault_looks_test` checks the response to a miss (AC3): a look missed on
its first try and both retries must be a `look_missed` fault, line-stopping, named by its
kind's miss row, and its modules' later faults must not be counted.

## What changed

- **Each look's camera, at the canopy's light** (`rover_cell/faults/disturbances.csv`). The
  rows 398 took from the Zivid 2+ M60 (shown working at 1.5-3 klux only) are re-based on
  421's recommended set, at 15.5 klux, with 421's `camera_term` (`sensing.py` on branch
  `org/421-find-which-depth-sensors`, 96d16f1):

  | Look | Sensor | Rows | ± (3 σ) mm | σ of the look mm | Room ± mm |
  |---|---|---|---|---|---|
  | L1 rail | Mech-Eye PRO S, 0.50 m | `rail_trueness` 0.10, `rail_fit` 0.0386 (was 0.048) | 0.107 | 0.036 | 0.340 |
  | L2 module | Mech-Eye PRO S, 0.50 m | `kr210_trueness` 0.10 (was 0.06), `kr210_fit` 0.0546 (two fits, was 0.068) | 0.114 | 0.038 | 0.817 |
  | L3 rivet | 2D 5 MP (IDS uEye FA, 12 mm), 0.35 m | `rivet_trueness` 0.10, `rivet_fit` 0.0605 (fit and a 2D look's distance error, was 0.048) | 0.117 | 0.039 | 0.599 |
  | L4 nut | 2D 5 MP, 0.35 m | `nut_trueness` 0.10, `nut_fit` 0.0605 | 0.117 | 0.039 | 0.700 |
  | L5 pallet | ZED X Mini stereo, 1.0 m | `pallet_look` 0.5125 (new) | 0.513 | 0.171 | 10 |
  | L6 rover stop | ZED X Mini stereo, 0.8 m | `rover_stop_look` 0.3924 (new) | 0.392 | 0.131 | 25 |

  The fine looks' rows enter the outcomes they always did (`rail_xy`, `set_xy`, `rivet_xy`,
  `nut_xy`); the coarse looks are held against their room (`captures.csv`
  `pallet_look_room`, `rover_stop_look_room`, 421's) as `coarse_look_off`. The hand-eye,
  repeatability and arm rows are unchanged.
- **A miss a try, per look kind**: `look_miss_rail`, `_module`, `_rivet`, `_nut`, `_pallet`,
  `_rover_stop`, Bernoulli, basis ours, **1 % a try the planning value**. Unmeasured: 421 has it
  0 within a sensor's shown rating (the PRO S at 15.5 klux is within its 80) and unknown for 2D
  and stereo.
- **The cell's response**: a try without points is tried again `look_retries` = 2 times,
  `look_retry_s` = 1.0 s each (a 20 mm step of the camera and a fresh capture; ours, above the
  PRO S's 0.3-0.6 s capture), every retry counted on the line's critical path (an upper bound).
  Saved by a retry: `look_retried`, recovered. Missed on all three tries: `look_missed`, a line
  stop; the cell stops the modules the look serves (a rail's or a nut's look: the modules on
  that rail; a rover stop's: the modules worked at that stage), and their later faults and
  looks are not counted. Which look serves which step: `physics/fault_count.h`.

## Figures

Line Q (v60), seed 1, 153 modules, the rail station level, tab 12, on task 484's grip model
and wet share (the KPI's count, written with `--write`). Seconds a module over the mix: the
scored 16.372 (142.424 s a bay of 9, 135.897 s a bay of 8, over 17 modules) plus the retries'.

| Miss rate a try | All faults | per 1,000 | Line stops | Recovered | Sensing faults | per 1,000 | Retries' s a module | s a module (gate < 18.0) |
|---|---|---|---|---|---|---|---|---|
| 0 | 32 | 209.2 | 32 | 0 | 0 | 0.0 | 0.000 | 16.372 |
| 0.1 % | 33 | 215.7 | 32 | 1 | 1 | 6.5 | 0.007 | 16.378 |
| **1 % (planning value, the record)** | **46** | **300.7** | 32 | 14 | 14 | 91.5 | 0.092 | **16.463** |
| 5 % | 90 | 588.2 | 32 | 58 | 58 | 379.1 | 0.386 | 16.757 |

Sensing faults by look kind and cause: every one is a look retried and saved (`look_retried`,
cause `look_miss_<kind>`); no look missed on all three tries, no coarse look off its room and no
fault whose largest term is a camera row, at any rate.

| Look | Looks made | Retried at 0.1 % | at 1 % | at 5 % |
|---|---|---|---|---|
| rail (L1) | 171 | 1 | 1 | 11 |
| module (L2) | 153 | 0 | 0 | 1 |
| rivet (L3) | 484 | 0 | 8 | 20 |
| nut (L4) | 171 | 0 | 1 | 10 |
| pallet (L5) | 153 | 0 | 4 | 15 |
| rover stop (L6) | 108 | 0 | 0 | 1 |

- **Camera error does not bind.** No fault at any rate has a camera row as its largest term,
  and no coarse look leaves its room (pallet look 0.636 mm of 10; rover stop 0.471 of 25). The
  re-based rows move the tightest margin, the rail tab across, from 0.060 to 0.058 mm of room
  (0.870 of 0.928 mm, bay 1 of 8, rail 1; hole scatter is its largest term, as in 428).
- **Every sensing fault is a recovered retry; no look is missed on all three tries** at any
  rate over 153 modules (1,240 looks). With misses independent, a look is lost at rate³:
  1.25e-4 a look at 5 %.
- **The other faults do not move**: 32 `grip_slip` on wet glass at every rate. Without misses
  the count is main's before this task on this tree (32 in 153 = 209.2; the record committed
  before, 51 in 153 = 333.3, was counted on 419's grip model and was not recounted by 484).
- **Gates at the planning value:** 16.463 s a module (< 18.0); the platforms carry no new
  kilograms (7,104.9 / 6,287.5 kg against 10,700); C16: the least clearance in physics is
  52.240 mm against 50 (2,232 checks): looks and retries add no motion in physics.
- Looks made a module: 8.10 of the 8.94 planned: a module that slipped (32) makes no rivet look.

**Line Q with SAXM cups** (`rover_cell_line_q_saxm`, task 484's line, chosen as v61 while
this task ran; it slips 0 in 153), counted the same way and written as its record (the KPI's
since v61): the same count gives 0 / 1 / 15 / 60 faults at 0 / 0.1 / 1 / 5 % a try (0 / 6.5 / 98.0 /
392.2 per 1,000), every one a recovered retry, and 16.415 + 0.098 = 16.513 s a module at 1 %.
On that line the looks' misses are the whole count.

### What a bench test must show (R4)

The rate a try at which a kind's sensing faults reach 1 per 1,000 modules, the kind alone and
every other kind at 0, from the same count with `--reuse 100` (15,300 modules, 1,800 bays;
16 sensing faults each). Its physics rows are reused, so only its sensing columns are quoted.

| Look | Looks a module | Rate a try for 1 per 1,000 |
|---|---|---|
| rail (L1, PRO S) | 1.12 | 0.066 % |
| module (L2, PRO S) | 1.00 | 0.086 % |
| rivet (L3, 2D) | 3.64 | 0.035 % |
| nut (L4, 2D) | 1.12 | 0.089 % |
| pallet (L5, stereo) | 1.00 | 0.082 % |
| rover stop (L6, stereo) | 0.71 | 0.173 % |
| **every kind at one rate** | 8.58 | **0.011 %** |

So every recovered retry counts, a sensing figure of 1 per 1,000 needs every look to miss
about 1 try in 8,800 (0.011 %), a bench test of tens of thousands of tries a kind to show it.
Line stops alone are far less sensitive: with two retries the same 15,300 modules show
`look_missed` at 0, 0, 0 and 15 (0.98 per 1,000) at 0, 0.1, 1 and 5 % a try. At the planning
value, 1 %, the sensing faults are 85.4 per 1,000 on 15,300 modules (91.5 on the record's 153),
all recovered, +0.087 s a module; at 5 %, 428.7 per 1,000 and +0.452 s (16.824 s a module).

## Assumptions

- One look before each rail set, module set, rivet, strap bolt and module take, and one at
  each rover stop (the clamp and each transfer to a stage): 8.94 looks a module on line Q.
  The rail take from its feed has no look in 421's list and is not counted.
- Each try misses on its own (no correlation between a look's tries or between looks); a real
  cause (a glint at one sun angle) may repeat on a retry. A bench test that records misses by
  try would settle it.
- The miss rate is the same at 15.5 klux for every kind in the sweep; the table's rows let a
  bench figure be set per kind.
- The retries' seconds are all on the critical path, and the line stop's own downtime is not
  in the seconds (it is counted as a fault).
- The look's tilt rows (`look_tilt_take`, `look_tilt_set`) are 398's Zivid hand-eye residuals,
  a calibration figure, kept.
