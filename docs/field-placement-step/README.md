# Task 461: can a placement be simulated at 0.1 ms instead of 0.05 ms without changing which bays fault?

**Answer: no, verdict (c).** On the same 480 draws (R1's populations, seed 1) the 0.1 ms step changes the verdict
of **6 draws** (24 faults at 0.05 ms, 28 at 0.1 ms) for **0.513x** the CPU. A screen (place at 0.1 ms, re-place at
0.05 ms every draw near a limit) cannot give the 0.05 ms fault count for less: one faulting draw
(9-module bay, 1.3° dip, pile top 1.47 m, draw 16) faults at 0.05 ms on a 1,747 N seat spike (limit 1,500 N)
and places at 0.1 ms with **475 N**, 1,025 N inside the limit. The net axial peak moves by up to **1,272 N**
between the steps (591 N without that draw), so a screen whose band covers it re-runs every draw
(**1.513x** the CPU of 0.05 ms alone), and one built on the other draws' band re-runs 36 % (0.879x) and still
miscounts that draw. The step is not fit as the counting step, nor as a screen.

A control at 0.025 ms (below) splits the flips in two. At 8 @ 500 the finer step agrees with 0.05 ms on all 100
draws, so 0.1 ms's two Z6 faults (+6 and +14 N over 3,000 N) are its error. On the dips past the limit, 0.05 ms is not
converged either: 0.025 ms changes 5 of the 60 verdicts there and agrees with 0.1 ms on three of the four dip flips,
the 1,747 N fault included. The fault count at the joint's contacts depends on the step at every step tried.

Tree: `origin/main` **fde5dca** (2026-12-10), unchanged except the local patch below. Nothing on `main` changes.

## How it was run

- `placement_sweep` built with `bazel build --config=opt //field_placement:placement_sweep` and
  `local_patch.diff` applied (one `D461|...` line a draw under `--each`: verdict, gate, time, every limit row's value
  and limit, the phase of each peak, C16's least clearances; the patch stays local).
- The step change is `--dt 0.1`, the sweep's existing flag (`ModelSettings::timestep`, which every model of the run reads).
  Checked: 8 @ 500 draw 37 at `--dt 0.1` gives the same `D461` line, digit for digit, as a binary with
  `timestep = 0.0001` in `field_placement/placement_model.h` (Z6 3,002.69 N, axial 944.834 N).
- `run_pairs.sh BIN RUNFILES_MAIN OUTDIR 4` runs every case at both steps, one thread a process, four processes;
  `draws/<case>_dt<step>_f<first>.txt` are its outputs (first line: the command; last line: `CPU|user=..`, from `/usr/bin/time`).
- `python3 -I compare_steps.py draws` prints every table below (`--band-without CASE:K` builds the screen's bands without a draw).
- Memory: 10-16 MB a process (maxrss), so four at once in a 6.5 GiB slot is far from any limit. The container had 4 cores
  but gave ~2.2 cores of throughput (cgroup `cpu.stat`); CPU-s below are user + sys of each process.

Populations (seed 1, `--each`; "Z6" is read as the far cradle's Z force: Z6 on the 8, Z7 on the 9):

| population | cases | draws |
|---|---|---|
| `k500` | `--bay 8 --tyre-k 500` (the record's Z6 2,996 N d37, axial 1,426 N d82) | 100 |
| `k400` | `--bay 8 --tyre-k 400` | 100 |
| `und` | the design case (296/397's twelve points): 8 at pile top 1.21/1.47 m, crest −0.25/1/2°; 9 at 1.21/1.47, −0.5/0.75/1.5° | 12 x 10 |
| `dip` | real faults today: dips past each bay's limit (353): 8 at −0.75/−1°, 9 at −1/−1.3°, pile top 1.21/1.47 m | 8 x 20 |
| `first` (R4) | `--first-bay`: 9 @ 300 and 8 @ 500 | 2 x 10 |

## R1: verdicts per case

"within" = every gate and every limit (`WithinLimits`, C16 included), as the sweeps count it.

| population | draws | within 0.05 ms | within 0.1 ms | verdicts differ | CPU-s 0.05 | CPU-s 0.1 | ratio |
|---|---|---|---|---|---|---|---|
| k500 | 100 | 100 | 98 | 2 | 2,680 | 1,375 | 0.513 |
| k400 | 100 | 100 | 100 | 0 | 2,791 | 1,438 | 0.515 |
| und (design case) | 120 | 120 | 120 | 0 | 3,886 | 1,987 | 0.511 |
| dip (faulting) | 160 | 136 | 134 | 4 | 4,349 | 2,236 | 0.514 |
| **R1 total** | **480** | **456** | **452** | **6** | **13,706** | **7,035** | **0.513** |
| first (R4) | 20 | 20 | 20 | 0 | 636 | 328 | 0.516 |

Per case (dips): 8 −0.75° 18/18 at both pile tops; 8 −1° 1.21 m 16 → 14, 1.47 m 16 → 15; 9 −1° 19/19 at both;
9 −1.3° 1.21 m 15/15, 1.47 m 15 → 16. Each design-case point 10/10 at both steps. Faults in the dips at 0.05 / 0.1 ms:
jammed on the neck 16 / 20, timeout in P6 7 / 5, inserted 0 / 1, axial limit 1 / 0.

Every draw whose verdict differs:

| case | draw | 0.05 ms | 0.1 ms | what moved (phase 0.05 / 0.1) |
|---|---|---|---|---|
| 8 @ 500 | 37 | within | **fault**: Z6 3,002.69 / 3,000 N | Z6 2,996.48 → 3,002.69 N (P7.1 / P7.1) |
| 8 @ 500 | 86 | within | **fault**: Z6 3,000.06 / 3,000 N | Z6 2,986.45 → 3,000.06 N (P7.1 / P7.1) |
| 8, dip −1°, 1.21 m | 16 | within | **fault**: timeout in P6 | axial 463 → 7,032 N (P7.2 / P6.1) |
| 8, dip −1°, 1.21 m | 18 | within | **fault**: gate 'inserted' | the face not home after P7 |
| 8, dip −1°, 1.47 m | 16 | within | **fault**: jammed on the neck | gate in P6 |
| 9, dip −1.3°, 1.47 m | 16 | **fault**: axial 1,747 / 1,500 N (P6.1) | within | axial 1,747 → 475 N (P6.1 / P7.2) |

## R2: the paired difference (0.1 ms − 0.05 ms)

Over the 474 R1 draws that pass every gate at both steps (`d` signed; the band is the largest |d|, with its draw).

| quantity | mean d | p99 \|d\| | max \|d\| = band | at |
|---|---|---|---|---|
| Z6/Z7, far cradle Z force | +3.1 N | 60.7 N | **119.2 N** | und 9 1.21 m +1.5° d1 (2,568 → 2,687) |
| Z2/Z3, near cradle Z force | +2.9 N | 94.8 N | 156.6 N | 8 @ 500 d48 (1,670 → 1,826) |
| net axial joint force (P7.1/P7.2 peak; P6.1 on d16) | +27.7 N | 341 N | **1,272 N** | dip 9 −1.3° 1.47 m d16 (1,747 → 475) |
| ... without that draw | | | 591 N | 8 @ 500 d82 (1,426 → 835) |
| C16 least clearance in the entry | −0.002 mm | 0.032 mm | 0.18 mm | dip 9 −1° 1.21 m d1 |
| time to place (arrival to release) | +0.006 s | 0.70 s | 2.24 s | dip 9 −1.3° 1.47 m d16 (15.84 → 13.61) |

By population, max |d| (Z far / axial): k500+k400 68.5 / 591 N; design case 119 / 327 N; first bay 14.7 / 274 N.
The other limit rows' bands (cradle X 126-260 N, roll torque 90 N m, strokes < 14 mm, swivel 0.11°) are far from
their limits. C16 and time to place barely move: a 0.1 ms C16 is good to 0.2 mm and the mean time to place to 0.01 s.
The net axial peak is the one that moves: it is set by the joint's friction under the bay's moment in P7.2 and by
contact spikes in P6, and it does not shift by a bias (mean +28 N) but scatters (p99 341 N) on a 1,500 N limit.

## R3: verdict (c), not fit

Screen: place at 0.1 ms; re-place at 0.05 ms every draw that faults at 0.1 ms or comes within F x band of any limit
(every limit row; the drive force is left out: its servo is capped at the limit in the scene, so it sits at 2,499 N by
design and can never pass). Over R1's 480 draws (24 faults at 0.05 ms):

| band | F | re-run | screened faults | wrong verdicts | CPU / 0.05 ms alone |
|---|---|---|---|---|---|
| all draws (axial 1,272 N) | 1.0 | 480 (100 %) | 24 | 0 | 1.513 |
| without dip 9 −1.3° d16 (axial 591 N) | 1.0 | 174 (36.2 %) | 23 | 1 (that draw) | 0.879 |
| without d16 | 1.5 | 447 (93.1 %) | 23 | 1 | 1.447 |
| without d16 | 2.0 | 480 (100 %) | 24 | 0 | 1.513 |

0.1 ms alone: 28 faults for 24 (+4 net, 6 flips), 0.513x CPU. The screen is exact only when it re-runs everything,
and its one saving (0.879x, re-running a third of the draws) is a band the data already break. The first-bay draws
(R4) at the same band re-run 45 % (0.973x). This answers the task's stop rule: a faulting draw flips with a margin
(1,025 N inside the limit at 0.1 ms) far outside the band the others give (591 N).

## R4: the first bay (`--first-bay`)

20 draws (9 @ 300, 8 @ 500; 10 each): 20/20 within at both steps, no verdict differs, CPU 0.516x. Axial max |d| 274 N
(8 @ 500 d2: 852 → 1,126 N), Z far 14.7 N, time to place 0.29 s. The benchmark's 144 N on six draws is not the largest shift.

## Control: 0.025 ms against 0.05 ms

The same draws at 0.025 ms (20 substeps a control period; `run_pairs.sh ... control`), on the four cases where
verdicts differ. CPU at 0.025 ms: 1.97x that of 0.05 ms (8 @ 500: 5,267 vs 2,680 CPU-s).

| case | draws | within 0.025 / 0.05 / 0.1 | 0.025 vs 0.05 differ | 0.025 vs 0.1 differ | axial max \|d\| 0.025−0.05 | Z far max \|d\| |
|---|---|---|---|---|---|---|
| 8 @ 500 | 100 | 100 / 100 / 98 | 0 | 2 (d37, d86) | 434 N (d82: 1,426 → 992) | 122 N |
| 8, dip −1°, 1.21 m | 20 | 13 / 16 / 14 | 3 (d0, d16, d18) | 1 (d0) | 3,223 N (d0: 969 → 4,192, P6.1) | 14 N |
| 8, dip −1°, 1.47 m | 20 | 16 / 16 / 15 | 0 | 1 (d16) | 348 N | 296 N |
| 9, dip −1.3°, 1.47 m | 20 | 15 / 15 / 16 | 2 (d5, d16) | 1 (d5) | 1,094 N (d16: 1,747 → 654) | 8 N |

The draws whose verdict differs at any of the three steps (0.025 | 0.05 | 0.1 ms):

- 8 @ 500 d37, d86: within | within | Z6 fault (3,002.69 / 3,000.06 N): **0.1 ms is wrong**, 0.05 is converged.
- 8, dip −1°, 1.21 m d0: axial 4,192 N fault (P6.1) | within | within.
- 8, dip −1°, 1.21 m d16: 'inserted' | within | timeout in P6; d18: 'inserted' | within | 'inserted'.
- 8, dip −1°, 1.47 m d16: within | within | jammed on the neck.
- 9, dip −1.3°, 1.47 m d5: 'inserted' | within | within; d16: within | axial 1,747 N fault | within.

So the 0.1 ms step is wrong where a peak sits a few newtons from a smooth limit (Z6 at 8 @ 500: 0.025 and 0.05 agree),
but on the dips past the limit the 0.05 ms verdicts are not converged either: 0.025 ms changes 5 of their 60 verdicts
(fault counts 16 / 13 / 15 at 0.025 / 0.05 / 0.1 ms), and sides with 0.1 ms on three of the four dip flips, the
1,747 N fault included. The net axial peak (P6's contact spikes, P7.2's friction) moves by hundreds of newtons for any
halving of the step. Per-draw verdicts at the joint's contacts are not a property of the draw at these steps, so
"the same verdict on every draw" cannot be asked of 0.1 ms there; it can be asked of Z6, and 0.1 ms fails it.

## Notes

- The scene writes the step into MuJoCo's XML with `%.6f` (`placement_model.cc`): a step that is not a whole number
  of 0.001 ms (e.g. 0.0495 ms) is silently rounded (to 0.000050, the default). A step must also divide the controller's
  0.5 ms period (`placement_run.cc` rounds the substeps), or the controller's rate changes with it.
- Design case: 10 draws a point (120) rather than 397's 20 (240), and the first bay 20 draws, for the run's time on a
  container with ~2.2 cores of throughput.
