# Task 353: the joint's clearance for the 8's dip limit, and the design case at it

The joint's diametral clearance c is set by the swaged neck's diameter (ours, library parts.md
"use about 117"). Task 305's pitch offset at engage grows with c (`field_placement/engage_offset.h`,
θmax = atan((c − 0.41 mm) / 100 mm)). This task finds the least c at which the 8-module bay crosses
the 0.75° dip at the joint pile that NX XTR publishes, what that c does to the ten standard sweeps
and the joint, and the design case's success rate at it.

**Result.** c* = **1.2 mm**: the 8's dip limit is 0.65 / 0.70 / **0.75** / 0.80° at c = 1.0 / 1.1 /
1.2 / 1.3 mm. On the tree the search ran on (7b88d5b), `--mix` is unchanged (11.9402 → 11.9400 s),
but the 8 @ 500 kN/m sweep is **98/100**: draws 39 and 96 put 3,001 N on the Z6 cradle (limit
3,000 N; 2,997 N at 1.0 mm). Task 388 then landed on main (P1 from the entry's settle, `--mix`
11.498 s). On that tree `--mix` goes 11.4982 → **11.5010 s** (+0.003) and 8 @ 500 is **100/100**
(Z6 2,995 N, d37; 2,996 at 1.0) at c = 1.2 mm. Six of the ten sweeps at 1.2 mm on that
tree finished before the run's time cap (600/600 within every limit), so R4's test (all ten sweeps within every limit) is not
complete on that tree, and the default stays at 1 mm. Only this evidence lands. The 9's dip
limit is **0.70°** at both c: its draw 4 jams on the neck from 0.75° whatever the clearance.
Design case at c = 1.0 / 1.2 mm: 9 160/160 / 160/160; 8 158/160 / 200/200 (the 8's deepest dip
goes from 0.5° to 0.75°).

How each table was made:

- The first line of every file here is its command: `placement_sweep ARGS`, run from a copy of
  the runfiles of `bazel build //field_placement:placement_sweep` (opt) at `origin/main` 7b88d5b.
  Every sweep ran with seed 1, one thread a process and four processes at once, with `--each`.
- The c = 1.0 columns reuse task 330's files (`docs/entry-tail/330/sweeps/`,
  `docs/entry-tail/330/undulation/`). No line of `field_placement/` has changed since 330's
  9d96389, and on this tree `--mix` reproduces the record's 11.9402 s (`mix_c1.0.txt`) and
  r1/'s c = 1.0 points reproduce 305's limit of 0.65°. A sweep's draws do not depend on its
  thread count (the weekly test runs them sharded).
- The tables below are printed by `summarize353.py` (stdlib: `python3 -I docs/rover-undulation/353/summarize353.py [r1|lim9|sweeps|rebased|r3]`).
  Failure phases: a failed draw records no time for the phase it fails in, so the phase given is the
  one after the last phase with time. P6 is the 100 mm slide onto the neck. 'release' is a gate
  checked after P7 ('inserted': the face more than 0.43 mm off its shoulder). "Over a limit" means
  within every gate but past a limit; the table names only the peak draw of each limit.

## R1: the 8's dip limit with the offset (`r1/`)

The basis is 305's: the 8-module bay, 300 kN/m, pile top 1.47 m, 20 draws a point. The limit is
the deepest 0.05° step at 20/20.

| c (mm) | dip (deg) | within | failures (draw, cause, phase) |
|---|---|---|---|
| 1.0 | -0.65 | 20/20 | - |
| 1.0 | -0.70 | 19/20 | d6 timeout in P6 (P6) |
| 1.1 | -0.70 | 20/20 | - |
| 1.1 | -0.75 | 19/20 | d6 timeout in P6 (P6) |
| 1.2 | -0.75 | 20/20 | - |
| 1.2 | -0.80 | 19/20 | d6 inserted (release) |
| 1.3 | -0.80 | 20/20 | - |
| 1.3 | -0.85 | 19/20 | d6 inserted (release) |

| c (mm) | θmax (deg) | dip limit (deg) |
|---|---|---|
| 1.0 | 0.34 | 0.65 (305: 0.65) |
| 1.1 | 0.40 | 0.70 |
| **1.2** | **0.45** | **0.75 = c*** |
| 1.3 | 0.51 | 0.80 |

## The 9's dip limit with the offset (`lim9/`, needed by R3)

Same basis, with the 9-module bay. The 9 is not monotone in the dip. Draw 4 jams on the neck in
P6 at 0.75, 0.80 and 0.90-1.10°, yet passes at 0.85°. From 0.95° its failure is the same at both c
to the newton (1,250 N at 100.2 mm), so the offset does not reach it. **The dip limit is 0.70° at
both c**: the deepest step with every shallower step at 20/20. The 0.85° points are 20/20 at both
c but sit between failing steps. 300's estimate of 1.26° does not hold.

| c (mm) | dip (deg) | within | failures (draw, cause, phase) |
|---|---|---|---|
| 1.0 | -0.65 | 20/20 | - |
| 1.0 | -0.70 | 20/20 | - |
| 1.0 | -0.75 | 17/20 | d4 insert: jammed on the neck (P6), 2 over a limit (peak net axial joint force (N) 1924 / 1500 d2) |
| 1.0 | -0.80 | 18/20 | d4 insert: jammed on the neck (P6), 1 over a limit (peak net axial joint force (N) 3492 / 1500 d6) |
| 1.0 | -0.85 | 20/20 | - |
| 1.0 | -0.90 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.0 | -0.95 | 18/20 | d4 insert: jammed on the neck (P6), d6 timeout in P6 (P6) |
| 1.0 | -1.00 | 18/20 | d4 insert: jammed on the neck (P6), d6 insert: jammed on the neck (P6) |
| 1.0 | -1.10 | 17/20 | d2 insert: jammed on the neck (P6), d4 insert: jammed on the neck (P6), d6 insert: jammed on the neck (P6) |
| 1.0 | -1.20 | 16/20 | d2 insert: jammed on the neck (P6), d6 timeout in P6 (P6), d10 insert: jammed on the neck (P6), 1 over a limit (peak drive travel (m) 2.416 / 0.4 d6; cradle Z7 force (N) 5491 / 3000 d6; net axial joint force (N) 2427 / 1500 d2; cradle Z3 force (N) 4319 / 3000 d6; cradle X7 force (N) 3111 / 3000 d2) |
| 1.0 | -1.30 | 14/20 | d2 insert: jammed on the neck (P6), d4 insert: jammed on the neck (P6), d6 insert: jammed on the neck (P6), d10 timeout in P6 (P6), d16 insert: jammed on the neck (P6), 1 over a limit (peak drive travel (m) 0.6912 / 0.4 d10; cradle Z7 force (N) 4710 / 3000 d10; cradle Z3 force (N) 4595 / 3000 d6; cradle X7 force (N) 3997 / 3000 d2) |
| 1.2 | -0.65 | 20/20 | - |
| 1.2 | -0.70 | 20/20 | - |
| 1.2 | -0.75 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -0.80 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -0.85 | 20/20 | - |
| 1.2 | -0.90 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -0.95 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -1.05 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -1.10 | 19/20 | d4 insert: jammed on the neck (P6) |
| 1.2 | -1.20 | 18/20 | d2 insert: jammed on the neck (P6), d6 insert: jammed on the neck (P6) |
| 1.2 | -1.30 | 18/20 | d2 insert: jammed on the neck (P6), d6 timeout in P6 (P6) |

## R2: the ten standard sweeps at c = 1.0 (330's files) and c* = 1.2 mm (`sweeps/`)

Each sweep is 100 draws, seed 1. `sweeps/mix_300.txt` is `--mix --sweep 100` (9 @ 300 and 8 @ 300).
The three tightest leave out the drive force: every sweep at both c holds it at 2,499 / 2,500 N,
its own cap. C16 needs at least 50 mm.

| sweep | c (mm) | within | median s | joint tilt med/max deg | net axial max N | latch engaged | latch window least mm | C16 piles / placed mm | three tightest (% used, draw) | failures |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 @ 300 | 1.0 | 100/100 | 6.882 | 0.591 / 0.597 | 1072 | 100/100 | 0.200 | 67.1 / 71.7 | drive travel (m) 0.3705/0.4 92.6% d94; cradle Z3 force (N) 2729/3000 91.0% d21; cradle Z7 force (N) 2697/3000 89.9% d2 | - |
| 9 @ 300 | 1.2 | 100/100 | 6.827 | 0.713 / 0.719 | 1110 | 100/100 | 0.205 | 67.1 / 71.7 | drive travel (m) 0.3705/0.4 92.6% d94; cradle Z3 force (N) 2729/3000 91.0% d21; cradle Z7 force (N) 2670/3000 89.0% d82 | - |
| 8 @ 300 | 1.0 | 100/100 | 5.739 | 0.580 / 0.593 | 1158 | 100/100 | 0.198 | 60.4 / 74.0 | cradle Z6 force (N) 2839/3000 94.6% d89; drive travel (m) 0.371/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 300 | 1.2 | 100/100 | 5.726 | 0.644 / 0.715 | 1224 | 100/100 | 0.205 | 60.4 / 74.0 | cradle Z6 force (N) 2837/3000 94.6% d89; drive travel (m) 0.371/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 150 | 1.0 | 100/100 | 7.581 | 0.591 / 0.597 | 1325 | 100/100 | 0.201 | 67.3 / 69.1 | drive travel (m) 0.3702/0.4 92.5% d94; cradle Z7 force (N) 2651/3000 88.4% d47; net axial joint force (N) 1325/1500 88.3% d63 | - |
| 9 @ 150 | 1.2 | 100/100 | 7.577 | 0.713 / 0.719 | 1329 | 100/100 | 0.203 | 67.3 / 69.1 | drive travel (m) 0.3702/0.4 92.5% d94; net axial joint force (N) 1329/1500 88.6% d63; cradle Z7 force (N) 2651/3000 88.4% d47 | - |
| 8 @ 150 | 1.0 | 100/100 | 6.882 | 0.572 / 0.593 | 1117 | 100/100 | 0.167 | 59.8 / 73.5 | cradle Z6 force (N) 2868/3000 95.6% d89; drive travel (m) 0.3708/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 150 | 1.2 | 100/100 | 6.882 | 0.635 / 0.715 | 1342 | 100/100 | 0.210 | 59.8 / 73.5 | cradle Z6 force (N) 2866/3000 95.5% d39; drive travel (m) 0.3708/0.4 92.7% d94; net axial joint force (N) 1342/1500 89.5% d32 | - |
| 9 @ 200 | 1.0 | 100/100 | 8.602 | 0.591 / 0.597 | 1283 | 100/100 | 0.199 | 67.9 / 71.8 | drive travel (m) 0.3703/0.4 92.6% d94; cradle Z7 force (N) 2607/3000 86.9% d61; cradle Z3 height over its top (m) 1.91/2.2 86.8% d34 | - |
| 9 @ 200 | 1.2 | 100/100 | 8.609 | 0.714 / 0.719 | 1268 | 100/100 | 0.204 | 67.9 / 71.8 | drive travel (m) 0.3703/0.4 92.6% d94; cradle Z7 force (N) 2607/3000 86.9% d61; cradle Z3 height over its top (m) 1.91/2.2 86.8% d34 | - |
| 8 @ 200 | 1.0 | 100/100 | 7.768 | 0.575 / 0.593 | 1164 | 100/100 | 0.139 | 60.2 / 74.1 | drive travel (m) 0.3707/0.4 92.7% d94; cradle Z6 force (N) 2724/3000 90.8% d39; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 200 | 1.2 | 100/100 | 7.721 | 0.649 / 0.715 | 963 | 100/100 | 0.201 | 60.2 / 74.1 | drive travel (m) 0.3707/0.4 92.7% d94; cradle Z6 force (N) 2720/3000 90.7% d39; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 400 | 1.0 | 100/100 | 6.817 | 0.591 / 0.597 | 1368 | 100/100 | 0.199 | 67.2 / 71.9 | drive travel (m) 0.3706/0.4 92.6% d94; net axial joint force (N) 1368/1500 91.2% d85; cradle Z3 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 400 | 1.2 | 100/100 | 6.821 | 0.714 / 0.719 | 1406 | 100/100 | 0.205 | 67.2 / 71.9 | net axial joint force (N) 1406/1500 93.8% d61; drive travel (m) 0.3706/0.4 92.6% d94; cradle Z3 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 400 | 1.0 | 100/100 | 6.262 | 0.581 / 0.595 | 1087 | 100/100 | 0.124 | 60.5 / 74.0 | drive travel (m) 0.3706/0.4 92.7% d94; cradle Z6 force (N) 2725/3000 90.8% d34; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 400 | 1.2 | 100/100 | 6.219 | 0.641 / 0.716 | 1099 | 100/100 | 0.207 | 60.5 / 74.0 | drive travel (m) 0.371/0.4 92.7% d94; cradle Z6 force (N) 2725/3000 90.8% d34; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 500 | 1.0 | 100/100 | 5.985 | 0.591 / 0.597 | 1205 | 100/100 | 0.200 | 67.2 / 71.6 | cradle Z3 force (N) 2822/3000 94.1% d47; drive travel (m) 0.3707/0.4 92.7% d94; cradle Z7 force (N) 2700/3000 90.0% d82 | - |
| 9 @ 500 | 1.2 | 100/100 | 5.987 | 0.713 / 0.719 | 1255 | 100/100 | 0.205 | 67.2 / 71.6 | cradle Z3 force (N) 2822/3000 94.1% d47; drive travel (m) 0.3707/0.4 92.7% d94; cradle Z7 force (N) 2705/3000 90.2% d82 | - |
| 8 @ 500 | 1.0 | 100/100 | 5.533 | 0.580 / 0.594 | 1349 | 100/100 | 0.206 | 60.5 / 73.8 | cradle Z6 force (N) 2997/3000 99.9% d39; drive travel (m) 0.3708/0.4 92.7% d94; net axial joint force (N) 1349/1500 89.9% d82 | - |
| 8 @ 500 | 1.2 | 98/100 | 5.515 | 0.639 / 0.716 | 1343 | 100/100 | 0.209 | 60.5 / 73.8 | cradle Z6 force (N) 3001/3000 100.0% d39; drive travel (m) 0.371/0.4 92.7% d94; net axial joint force (N) 1343/1500 89.5% d82 | 2 over a limit (peak cradle Z6 force (N) 3001 / 3000 d39) |

- **8 @ 500, c = 1.2 mm: 98/100.** Two draws are over a limit: Z6 3,001 N at d39 (2,997 at 1.0)
  and d96 (`Z 1772 3001 N` on its draw line). Every other sweep is 100/100 within every limit,
  C16 included. The least C16 is 59.8 mm (8 @ 150), the same as at 1.0.
- `--mix` (one zero-error draw a type, `mix_c1.0.txt`, `mix_c1.2.txt`): 11.9402 → **11.9400 s**.
  9 12.1140 → 12.3635 and 8 11.7665 → 11.5165: P6's creep onto the seat (`v_seat`) swaps
  between the types, 9 0.023 → 0.262 s and 8 0.304 → 0.049 s. The 100-draw medians move by at
  most 0.055 s (9 @ 300 6.882 → 6.827, 8 @ 300 5.739 → 5.726).
- **The joint at c = 1.2 mm.** The seated tilt rises to 0.71 / 0.72° on the 9 (from 0.59 / 0.60)
  and to 0.64 / 0.72° on the 8 (from 0.58 / 0.59), as library field.md's 1.08 c/L predicts
  (0.74°). The latch engages in 100/100 in every sweep. The least latch window less offset is
  0.201-0.210 mm (0.124-0.206 at 1.0). The largest net axial force is 1,406 N (9 @ 400 d61),
  against 1,368 N at 1.0. There are no seat or latch failures in any sweep. At the dips the only
  seat failure is r1's 'inserted' past the limit (face over 0.43 mm off its shoulder at release,
  8 at 0.80° d6).

## R2 on main after 388 (`sweeps_rebased/`)

The same sweeps on the binary rebased onto main after task 388 (324373f; 432's b794946 changes
only the drawing and leaves `--mix` byte-identical). Each c = 1.2 mm sweep ran alone with
`--threads 4`. The c = 1.0 columns are 388's own after-* files (`docs/p1-imu/sweeps/`) on the same
`field_placement/` code; `--mix` reproduces 388's 11.4982 s.

Main moved under `field_placement/` once more before landing: task 396 shapes a site between the
tables. On the landed tree `--mix` prints the same 11.4982 s at c = 1.0 and 11.5010 s at 1.2 mm
(`mix_main_c1.0.txt`, `mix_main_c1.2.txt`). The sweeps were not re-run on that tree.
A row marked "(not run)" did not
finish before the run's time cap.

| sweep | c (mm) | within | median s | joint tilt med/max deg | net axial max N | latch engaged | latch window least mm | C16 piles / placed mm | three tightest (% used, draw) | failures |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 @ 300 | 1.0 | 100/100 | 6.642 | 0.591 / 0.597 | 1140 | 100/100 | 0.201 | 67.1 / 71.7 | drive travel (m) 0.3705/0.4 92.6% d94; cradle Z3 force (N) 2729/3000 91.0% d21; cradle Z7 force (N) 2699/3000 90.0% d2 | - |
| 9 @ 300 | 1.2 | 100/100 | 6.549 | 0.713 / 0.719 | 1137 | 100/100 | 0.204 | 67.1 / 71.7 | drive travel (m) 0.3705/0.4 92.6% d94; cradle Z3 force (N) 2729/3000 91.0% d21; cradle Z7 force (N) 2674/3000 89.1% d82 | - |
| 8 @ 300 | 1.0 | 100/100 | 5.491 | 0.580 / 0.593 | 1021 | 100/100 | 0.202 | 60.4 / 74.0 | cradle Z6 force (N) 2844/3000 94.8% d36; drive travel (m) 0.3706/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 300 | 1.2 | 100/100 | 5.464 | 0.639 / 0.715 | 1063 | 100/100 | 0.215 | 60.4 / 74.0 | cradle Z6 force (N) 2855/3000 95.2% d54; drive travel (m) 0.3706/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 150 | 1.0 | 100/100 | 7.275 | 0.591 / 0.597 | 1372 | 100/100 | 0.202 | 67.3 / 69.1 | drive travel (m) 0.3701/0.4 92.5% d94; net axial joint force (N) 1372/1500 91.5% d42; cradle Z7 force (N) 2651/3000 88.4% d47 | - |
| 9 @ 150 | 1.2 | 100/100 | 7.303 | 0.713 / 0.719 | 1350 | 100/100 | 0.203 | 67.3 / 69.1 | drive travel (m) 0.3701/0.4 92.5% d94; net axial joint force (N) 1350/1500 90.0% d84; cradle Z7 force (N) 2651/3000 88.4% d47 | - |
| 8 @ 150 | 1.0 | 100/100 | 6.652 | 0.573 / 0.593 | 1227 | 100/100 | 0.188 | 59.8 / 73.5 | cradle Z6 force (N) 2897/3000 96.6% d39; drive travel (m) 0.3708/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 150 | 1.2 | 100/100 | 6.652 | 0.638 / 0.716 | 1338 | 100/100 | 0.213 | 59.8 / 73.5 | cradle Z6 force (N) 2905/3000 96.8% d39; drive travel (m) 0.3708/0.4 92.7% d94; net axial joint force (N) 1338/1500 89.2% d32 | - |
| 9 @ 200 | 1.0 | 100/100 | 8.252 | 0.591 / 0.597 | 1199 | 100/100 | 0.202 | 67.9 / 71.8 | drive travel (m) 0.3703/0.4 92.6% d94; cradle Z3 height over its top (m) 1.91/2.2 86.8% d34; cradle Z7 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 200 | 1.2 | (not run) |||||||||
| 8 @ 200 | 1.0 | 100/100 | 7.516 | 0.575 / 0.593 | 1182 | 100/100 | 0.147 | 60.2 / 74.1 | drive travel (m) 0.3707/0.4 92.7% d94; cradle Z6 force (N) 2704/3000 90.1% d54; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 200 | 1.2 | (not run) |||||||||
| 9 @ 400 | 1.0 | 100/100 | 6.499 | 0.591 / 0.597 | 1407 | 100/100 | 0.201 | 67.2 / 71.9 | net axial joint force (N) 1407/1500 93.8% d62; drive travel (m) 0.3705/0.4 92.6% d94; cradle Z3 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 9 @ 400 | 1.2 | (not run) |||||||||
| 8 @ 400 | 1.0 | 100/100 | 5.941 | 0.579 / 0.595 | 1175 | 100/100 | 0.204 | 60.5 / 74.0 | drive travel (m) 0.3705/0.4 92.6% d94; cradle Z6 force (N) 2725/3000 90.8% d34; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |
| 8 @ 400 | 1.2 | (not run) |||||||||
| 9 @ 500 | 1.0 | 100/100 | 5.762 | 0.591 / 0.597 | 1165 | 100/100 | 0.202 | 67.2 / 71.6 | cradle Z3 force (N) 2822/3000 94.1% d47; drive travel (m) 0.3707/0.4 92.7% d94; cradle Z7 force (N) 2705/3000 90.2% d82 | - |
| 9 @ 500 | 1.2 | 100/100 | 5.782 | 0.713 / 0.719 | 1176 | 100/100 | 0.203 | 67.2 / 71.6 | cradle Z3 force (N) 2822/3000 94.1% d47; drive travel (m) 0.3707/0.4 92.7% d94; cradle Z7 force (N) 2706/3000 90.2% d82 | - |
| 8 @ 500 | 1.0 | 100/100 | 5.305 | 0.582 / 0.594 | 1426 | 100/100 | 0.209 | 60.5 / 73.8 | cradle Z6 force (N) 2996/3000 99.9% d37; net axial joint force (N) 1426/1500 95.1% d82; drive travel (m) 0.3707/0.4 92.7% d94 | - |
| 8 @ 500 | 1.2 | 100/100 | 5.305 | 0.634 / 0.715 | 1202 | 100/100 | 0.215 | 60.5 / 73.8 | cradle Z6 force (N) 2995/3000 99.8% d37; drive travel (m) 0.3708/0.4 92.7% d94; cradle Z2 height over its top (m) 1.909/2.2 86.8% d34 | - |

## R3: the design case at c = 1.0 and 1.2 mm (`r3/`)

The points are 285's crests (8: 1 and 2°; 9: 0.75 and 1.5°) at pile tops 1.21 and 1.47 m, and dips
at 0.25° steps up to each bay's limit at that c: 8 0.65° at 1.0 and 0.75° at 1.2; 9 0.70°. That
gives 8 dips to 0.5° at 1.0 and to 0.75° at 1.2, and 9 dips to 0.5°. Each point is 20 draws at
300 kN/m, seed 1. Dips at 1.47 m past 0.5° come from the limit searches (r1/, lim9/).

| bay | c (mm) | pile top m | crest/dip deg | within | failures (draw, cause, phase) | file |
|---|---|---|---|---|---|---|
| 9 | 1.0 | 1.21 | 0.75 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.21_c0.75.txt |
| 9 | 1.0 | 1.21 | 1.5 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.21_c1.5.txt |
| 9 | 1.0 | 1.21 | -0.25 | 20/20 | - | r3/c1.0_b9_p1.21_c-0.25.txt |
| 9 | 1.0 | 1.21 | -0.5 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.21_c-0.5.txt |
| 9 | 1.0 | 1.47 | 0.75 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.47_c0.75.txt |
| 9 | 1.0 | 1.47 | 1.5 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.47_c1.5.txt |
| 9 | 1.0 | 1.47 | -0.25 | 20/20 | - | r3/c1.0_b9_p1.47_c-0.25.txt |
| 9 | 1.0 | 1.47 | -0.5 | 20/20 | - | ../../entry-tail/330/undulation/und_b9_p1.47_c-0.5.txt |
| 9 | 1.2 | 1.21 | 0.75 | 20/20 | - | r3/c1.2_b9_p1.21_c0.75.txt |
| 9 | 1.2 | 1.21 | 1.5 | 20/20 | - | r3/c1.2_b9_p1.21_c1.5.txt |
| 9 | 1.2 | 1.21 | -0.25 | 20/20 | - | r3/c1.2_b9_p1.21_c-0.25.txt |
| 9 | 1.2 | 1.21 | -0.5 | 20/20 | - | r3/c1.2_b9_p1.21_c-0.5.txt |
| 9 | 1.2 | 1.47 | 0.75 | 20/20 | - | r3/c1.2_b9_p1.47_c0.75.txt |
| 9 | 1.2 | 1.47 | 1.5 | 20/20 | - | r3/c1.2_b9_p1.47_c1.5.txt |
| 9 | 1.2 | 1.47 | -0.25 | 20/20 | - | r3/c1.2_b9_p1.47_c-0.25.txt |
| 9 | 1.2 | 1.47 | -0.5 | 20/20 | - | r3/c1.2_b9_p1.47_c-0.5.txt |
| 8 | 1.0 | 1.21 | 1 | 20/20 | - | ../../entry-tail/330/undulation/und_b8_p1.21_c1.txt |
| 8 | 1.0 | 1.21 | 2 | 20/20 | - | ../../entry-tail/330/undulation/und_b8_p1.21_c2.txt |
| 8 | 1.0 | 1.21 | -0.25 | 19/20 | 1 over a limit (peak net axial joint force (N) 1551 / 1500 d2) | ../../entry-tail/330/undulation/und_b8_p1.21_c-0.25.txt |
| 8 | 1.0 | 1.21 | -0.5 | 20/20 | - | r3/c1.0_b8_p1.21_c-0.5.txt |
| 8 | 1.0 | 1.47 | 1 | 20/20 | - | ../../entry-tail/330/undulation/und_b8_p1.47_c1.txt |
| 8 | 1.0 | 1.47 | 2 | 20/20 | - | ../../entry-tail/330/undulation/und_b8_p1.47_c2.txt |
| 8 | 1.0 | 1.47 | -0.25 | 19/20 | 1 over a limit (peak net axial joint force (N) 1631 / 1500 d2) | ../../entry-tail/330/undulation/und_b8_p1.47_c-0.25.txt |
| 8 | 1.0 | 1.47 | -0.5 | 20/20 | - | r3/c1.0_b8_p1.47_c-0.5.txt |
| 8 | 1.2 | 1.21 | 1 | 20/20 | - | r3/c1.2_b8_p1.21_c1.txt |
| 8 | 1.2 | 1.21 | 2 | 20/20 | - | r3/c1.2_b8_p1.21_c2.txt |
| 8 | 1.2 | 1.21 | -0.25 | 20/20 | - | r3/c1.2_b8_p1.21_c-0.25.txt |
| 8 | 1.2 | 1.21 | -0.5 | 20/20 | - | r3/c1.2_b8_p1.21_c-0.5.txt |
| 8 | 1.2 | 1.21 | -0.75 | 20/20 | - | r3/c1.2_b8_p1.21_c-0.75.txt |
| 8 | 1.2 | 1.47 | 1 | 20/20 | - | r3/c1.2_b8_p1.47_c1.txt |
| 8 | 1.2 | 1.47 | 2 | 20/20 | - | r3/c1.2_b8_p1.47_c2.txt |
| 8 | 1.2 | 1.47 | -0.25 | 20/20 | - | r3/c1.2_b8_p1.47_c-0.25.txt |
| 8 | 1.2 | 1.47 | -0.5 | 20/20 | - | r3/c1.2_b8_p1.47_c-0.5.txt |
| 8 | 1.2 | 1.47 | -0.75 | 20/20 | - | r1/c1.2_m0.75.txt |

| bay | c (mm) | dips to (deg) | within | success |
|---|---|---|---|---|
| 9 | 1.0 | 0.70 | 160/160 | 100.0 % |
| 9 | 1.2 | 0.70 | 160/160 | 100.0 % |
| 8 | 1.0 | 0.65 | 158/160 | 98.8 % |
| 8 | 1.2 | 0.75 | 200/200 | 100.0 % |

- **The 8's dip failures at c = 1.0** are 330's d2 at 0.25° (P7.2 net axial 1,551 / 1,631 N). Both
  pass at c = 1.2: the looser joint lowers P7.2's friction.
- **Past the 9's limit**, 9 at 0.75° dip, failures at P6 (jammed on the neck) or over the axial
  limit: c = 1.0 1.21 m 20/20, 1.47 m 17/20; c = 1.2 1.21 m 20/20, 1.47 m 19/20
  (`r3/c1.0_b9_p1.21_c-0.75.txt`, `r3/c1.2_b9_p1.21_c-0.75.txt`, `lim9/`).

## R5: a published bearing length

None found. Searches of tracker makers' pile bearings, housings and saddles (NX, GameChange,
Array, Nextracker, igus) returned patents and product pages without dimensions. The scene's
0.3 m V-block stays as it is.

