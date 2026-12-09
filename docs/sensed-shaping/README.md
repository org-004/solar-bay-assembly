# Task 396: shaping for the ground the rover senses, not only three stock tyres

A site between the model's tables (150 / 300 / 500 kN/m) was shaped with both tables of its
bracket, robustly (task 224's two ZVs a mode, windows on the slower end). It is now shaped on the
rover's own model at the place it sensed (`field_placement/site_shapers.h`):

- the unladen pitch after a release places the site on the model at 14 tyres (150-500 kN/m, every
  25 to 50; the pitch each rings at, the `site:` line at seed 1);
- each mode there is the model's laden ring-down (`placement_sweep --modes` at those tyres),
  shifted so that at 150 / 300 / 500 it is the table's figure; the yaw is the tables' interpolated;
- the zeta is the sensed roll's ring-down, mapped to 128's zetas (sensed 0.14-0.15 on tyres of 0.14,
  0.10-0.12 on 0.10, 0.05-0.06 on 0.05, over 22 tyres and 3 seeds); 224's interpolation failed on
  the zeta (400 kN/m shaped for 0.073 where the tyres gave 0.05);
- one ZV a mode. A place within 0.05 of a table still gets that table, and a trusted place past the
  tables (below 0, above 2) the bracket's robust pair, so 150, 300 and 500 are unchanged.

Nothing of the scene is read. The first line of each file is its command (`bazel run
--config=opt //field_placement:placement_sweep -- ARGS`). `--tyre-k` takes kN/m (`215`, not
`215e3`, which would be 215 MN/m).

- `before/`: main at the task's start (1928955; its `field_placement/` is 330's). The ten
  standard sweeps before are 330's, `docs/entry-tail/330/sweeps/`.
- `after/`: the landed tree, this change on main after 388 (P1's snapshot in the entry's settle,
  `--mix` 11.940 -> 11.498 s). Main after 388 is shown where 388 ran it (`docs/p1-imu/`).
- `prerebase/`: this change on 1928955, all twelve sweeps; 150, 300 and 500 repeat 330's draw for
  draw (their tables are untouched).

## `--mix`

| tyre kN/m | sensed place | before s | after s | shaped for (after) | prerebase s |
|---|---|---|---|---|---|
| 150 | 0.006 | 13.389 | 13.092 | the 150 table | 13.389 |
| 200 | 0.318 | 13.449 | 11.998 | the model at 200 kN/m, zeta 0.131 | 12.290 |
| **215** (the AF302) | 0.451 | **13.401** | **11.921** | the model at 215 kN/m, zeta 0.131 | 12.345 |
| **300** (the scene's) | 1.021 | **11.940** | **11.498** | the 300 table | 11.940 |
| 400 | 1.534 | 13.035 | 11.625 | the model at 397 kN/m, zeta 0.059 | 11.930 |
| 500 | 2.000 | 11.329 | 11.133 | the 500 table | 11.329 |

At 300 and on the tables the change moves nothing: after is main after 388 (11.498 s). At 215 the
figure falls 1.480 s from the start's, 1.056 s of it this change (prerebase, on 1928955).

## A flip of the sensed place

`--mix --site-place P` at the scene's 300 kN/m (the sensed roll's zeta stays the first bay's 0.10):

| place | before s | after s | prerebase s |
|---|---|---|---|
| 0.90 | 13.681 | 11.627 | 12.073 |
| 1.00 | 11.940 | 11.498 | 11.940 |
| 1.10 | 12.480 | 11.588 | 11.902 |
| spread 0.90-1.10 | **1.741** | **0.129** | 0.171 |

At 500 kN/m: `--mix --site-place 1.90` before 12.600, after 11.152 s; 2.00 11.329 / 11.133 s. The
8 @ 500's draw 39 (`--bay 8 --tyre-k 500 --baseline --draw 39`, the standard sweeps' tightest Z6):
place 2.00 before 11.083 s Z6 2,997 N, after 10.907 s Z6 2,948 N; 1.90 / 1.94 before 12.167 s
Z6 2,684 N (robust), after 10.917 / 10.912 s Z6 2,950 / 2,949 N (limit 3,000).

## `--baseline` (the 9-module bay, zero errors; R6)

| tyre kN/m | before placed s (release) | after placed s (release) | prerebase placed s (release) |
|---|---|---|---|
| 200 | 13.679 (7.121) | 12.264 (5.993) | 12.542 (6.271) |
| 400 | 12.765 (6.748) | 11.512 (5.663) | 11.822 (5.973) |

## The sweeps (100 draws, seed 1, `--each`)

Placed s is the median with the entry. The drive force reads 2,499 / 2,500 N in every sweep
before and after (the entry's traction at its cap) and is left out of the margins. Every sweep
here is 100 / 100 within every gate and limit, C16 included. 300: the `--mix` sweep
(`after/sweep_mix_300.txt` is `field_placement/records/mix_sweep.txt`; the rest `after/sweep_B_K.txt`). At 150 and 500, shaped on
their tables, the landed tree was not swept: the column gives main after 388's sweeps
(`docs/p1-imu/sweeps/`), and prerebase shows the change leaves those sweeps as they were.

| sweep | placed before s | main after 388 s | **after s** | prerebase s | three tightest after (peak / limit, draw) |
|---|---|---|---|---|---|
| 9 @ 150 | 14.826 | 14.469 | (14.469) | 14.826 | (388) axial 1,372 / 1,500 N d42; Z7 2,651 / 3,000 N d47; drive travel 0.370 / 0.4 m d94 |
| 8 @ 150 | 14.148 | 13.883 | (13.883) | 14.148 | (388) Z6 2,897 / 3,000 N d39; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 200 | 15.206 | 14.834 | 13.461 | 13.645 | drive travel 0.370 / 0.4 m d94; Z3 height 1.910 / 2.2 m d34; Z7 height 1.909 / 2.2 m d34 |
| 8 @ 200 | 14.451 | 14.191 | 12.393 | 12.722 | Z6 2,846 / 3,000 N d89; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 215 | 15.069 | - | 13.337 | 13.607 | drive travel 0.370 / 0.4 m d94; Z3 height 1.910 / 2.2 m d34; Z7 height 1.909 / 2.2 m d34 |
| 8 @ 215 | 14.391 | - | 12.120 | 12.640 | Z6 2,835 / 3,000 N d89; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 300 | 13.045 | 12.731 | 12.731 | 13.045 | Z3 2,729 / 3,000 N d21; Z7 2,699 / 3,000 N d2; drive travel 0.371 / 0.4 m d94 |
| 8 @ 300 | 11.855 | 11.560 | 11.560 | 11.855 | Z6 2,844 / 3,000 N d36; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 400 | 12.883 | 12.535 | 12.192 | 11.977 | Z3 2,800 / 3,000 N d1; Z7 2,764 / 3,000 N d27; drive travel 0.371 / 0.4 m d94 |
| 8 @ 400 | 13.010 | 12.711 | 11.663 | 11.967 | Z6 2,934 / 3,000 N d37; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 500 | 12.166 | 11.565 | (11.565) | 12.166 | (388) Z3 2,822 / 3,000 N d47; Z7 2,705 / 3,000 N d82; drive travel 0.371 / 0.4 m d94 |
| 8 @ 500 | 11.147 | 10.935 | (10.935) | 11.147 | (388) Z6 2,996 / 3,000 N d37; axial 1,426 / 1,500 N d82; drive travel 0.371 / 0.4 m d94 |

## Not in this change

The record changes in one report line a type: the modes each draw's own release would shape a
next bay for. Those single-draw fits scatter (at 300 kN/m the sensed pitch 3.07-4.53 Hz, roll zeta
0.05-0.27 over 100 draws; the next bay's across mode from them 1.32-1.98 Hz where the site's is 1.52-1.56): a few would now place the site near 240-265 kN/m and shape it with one
ZV for that, where main gave the bracket's robust pair. The sweeps shape every draw from the site's
first bay, as before; a check of the roll's place against the pitch's, or a sense kept over several
releases, is the next step. `docs/site-cost/site_cost.py` prints the same block (README unchanged).
