# Task 396: shaping for the ground the rover senses, not only three stock tyres

A site between the model's tables (150 / 300 / 500 kN/m) was shaped with both tables of its
bracket, robustly (task 224's two ZVs a mode, windows on the slower end). It is now shaped on the
rover's own model at the place it sensed (`field_placement/site_shapers.h`):

- the unladen pitch after a release places the site on the model at 14 tyres (150-500 kN/m, every
  25 to 50; the pitch each rings at, the `site:` line at seed 1);
- each mode there is the model's laden ring-down (`placement_sweep --modes` at those tyres),
  shifted so that at 150 / 300 / 500 it is the table's figure; the yaw is the tables' interpolated;
- the zeta is the sensed roll's ring-down, mapped to 128's zetas (sensed 0.14-0.15 on tyres of 0.14,
  0.10-0.12 on 0.10, 0.05-0.06 on 0.05, 22 tyres and 3 seeds); 224's interpolation failed on the
  zeta (400 kN/m shaped for 0.073 where the tyres gave 0.05);
- one ZV a mode. A place within 0.05 of a table still gets that table, and a trusted place past the
  tables (below 0, above 2) the bracket's robust pair, so 150, 300 and 500 are unchanged.

Nothing of the scene is read. The first line of each file is its command (`bazel run
--config=opt //field_placement:placement_sweep -- ARGS`); `before_` is main at 1928955 (its
`field_placement/` is 330's), `after_` this change. `--tyre-k` takes kN/m (`215`, not `215e3`).

## `--mix` (mix/)

| tyre kN/m | sensed place | before s | after s | shaped for (after) |
|---|---|---|---|---|
| 150 | 0.006 | 13.389 | 13.389 | the 150 table |
| 200 | 0.318 | 13.449 | 12.290 | the model at 200 kN/m, zeta 0.131 |
| **215** (the AF302) | 0.451 | **13.401** | **12.345** | the model at 215 kN/m, zeta 0.131 |
| **300** (the scene's) | 1.021 | **11.940** | **11.940** | the 300 table |
| 400 | 1.534 | 13.035 | 11.930 | the model at 397 kN/m, zeta 0.059 |
| 500 | 2.000 | 11.329 | 11.329 | the 500 table |

## A flip of the sensed place (pinned/)

`--mix --site-place P` at the scene's 300 kN/m (the sensed roll's zeta stays the first bay's 0.10):

| place | before s | after s |
|---|---|---|
| 0.90 | 13.681 | 12.073 |
| 1.00 | 11.940 | 11.940 |
| 1.10 | 12.480 | 11.902 |
| spread 0.90-1.10 | **1.741** | **0.171** |

At 500 kN/m: `--mix --site-place 1.90` 12.600 -> 11.354 s, 2.00 11.329 both. The 8 @ 500's draw 39
(its Z6 is the standard sweeps' tightest): place 2.00 11.083 s, Z6 2,997 N both; 1.90 / 1.94
before 12.167 s, Z6 2,684 N, after 11.142 / 11.137 s, Z6 2,961 / 2,959 N (limit 3,000).

## `--baseline` (baseline/; the 9-module bay, zero errors)

| tyre kN/m | before placed s (release) | after placed s (release) |
|---|---|---|
| 200 | 13.679 (7.121) | 12.542 (6.271) |
| 400 | 12.765 (6.748) | 11.822 (5.973) |

## The sweeps (sweeps/; 100 draws, seed 1, `--each`)

Before: `docs/entry-tail/330/sweeps/` (main's `field_placement/` is 330's; the 150 sweeps here
repeat them draw for draw) and, at 215, `sweeps/before_*_215.txt`. 300: the `--mix` sweep,
`sweeps/after_mix_300.txt` (`field_placement/records/mix_sweep.txt`). Placed s is the median with
the entry. The drive force reads 2,499 / 2,500 N in every sweep before and after (the entry's
traction at its cap) and is left out of the margins.

| sweep | within before | within after | placed median before s | after s | three tightest after (peak / limit, draw) |
|---|---|---|---|---|---|
| 9 @ 150 | 100 | 100 | 14.826 | 14.826 | Z7 2,651 / 3,000 N d47; axial 1,325 / 1,500 N d63; drive travel 0.370 / 0.4 m d94 |
| 8 @ 150 | 100 | 100 | 14.148 | 14.148 | Z6 2,868 / 3,000 N d89; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 200 | 100 | 100 | 15.206 | 13.645 | drive travel 0.370 / 0.4 m d94; Z3 height 1.910 / 2.2 m d34; Z7 height 1.909 / 2.2 m d34 |
| 8 @ 200 | 100 | 100 | 14.451 | 12.722 | Z6 2,806 / 3,000 N d29; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 215 | 100 | 100 | 15.069 | 13.607 | drive travel 0.370 / 0.4 m d94; Z3 height 1.910 / 2.2 m d34; Z7 height 1.909 / 2.2 m d34 |
| 8 @ 215 | 100 | 100 | 14.391 | 12.640 | Z6 2,803 / 3,000 N d54; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 300 | 100 | 100 | 13.045 | 13.045 | Z3 2,729 / 3,000 N d21; Z7 2,697 / 3,000 N d2; drive travel 0.371 / 0.4 m d94 |
| 8 @ 300 | 100 | 100 | 11.855 | 11.855 | Z6 2,839 / 3,000 N d89; drive travel 0.371 / 0.4 m d94; Z2 height 1.909 / 2.2 m d34 |
| 9 @ 400 | 100 | 100 | 12.883 | 11.977 | Z3 2,800 / 3,000 N d1; drive travel 0.371 / 0.4 m d94; Z7 2,764 / 3,000 N d27 |
| 8 @ 400 | 100 | 100 | 13.010 | 11.967 | Z6 2,942 / 3,000 N d39; drive travel 0.371 / 0.4 m d94; axial 1,312 / 1,500 N d82 |
| 9 @ 500 | 100 | 100 | 12.166 | 12.166 | Z3 2,822 / 3,000 N d47; drive travel 0.371 / 0.4 m d94; Z7 2,700 / 3,000 N d82 |
| 8 @ 500 | 100 | 100 | 11.147 | 11.147 | Z6 2,997 / 3,000 N d39; drive travel 0.371 / 0.4 m d94; axial 1,349 / 1,500 N d82 |

C16 holds in every draw of every sweep (the `within` count includes it).

The record `field_placement/records/mix_sweep.txt` changes in one report line a type: the modes
each draw's own release would shape a next bay for. Those single-draw fits scatter (at 300 kN/m
the 8-module bay's sensed pitch 3.070-3.660 Hz, roll zeta 0.06-0.11): a few would now place the
site near 250-265 kN/m and shape it for that with one ZV, where main gave the bracket's robust
pair. The sweeps shape every draw from the site's first bay, as before; a check of the roll's
place against the pitch's, or a sense kept over several releases, is not in this change.
`docs/site-cost/site_cost.py` prints the same block (its README unchanged).
