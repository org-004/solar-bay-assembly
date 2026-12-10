# Neck first by default, the 8 gripped from its neck (task 464)

Task 418 put the row built out from its drive into the placement scene behind flags (`docs/field-placement-row-drive/README.md`).
This task makes it the scene's default:

- **The envelope's 8-module bay is gripped at hold_3/hold_7 counted from its plain end**, hold_2/hold_6 counted
  from its neck (`interfaces/rover_envelope.json`; the change and what each program gains and loses:
  `interfaces/README.md`, Changes, task 464). Its cradles move from -2.860 / +1.716 to -1.716 / +2.860 m about the
  bay's centre (`masts_midpoint_y` -0.572 -> +0.572 m). `pile_top_max` stays 1.66 m, re-derived for the new grips
  (`pile_top_max.py`).
- **The scene's default is the neck first, heading toward the placed bay**, the 8 at the envelope's grips
  (`field_placement/bay_figures.h`, `placement_model.h`). Neck first, the 8 leads with its short overhang (1.876 m),
  as the 8 did plain end first at hold_2/hold_6, so the scene computes 418's `--joint neck --grips lead` bit for bit
  (`8_300` repeats 418's `int8lt` and `9_300` its `int9t` draw for draw; only the labels differ).
- `--joint plain` keeps the convention of before this task, the 8 gripped at hold_2/hold_6 from its plain end
  (`Mirrored()`, `--grips envelope|mirrored`): `placement_sweep --mix --joint plain` prints **11.498 s**, main's figure
  before. At the envelope's new grips the plain end first cannot be placed (the 8 fails C16: no mix figure), so that
  convention would need a second grip of the 8 the cell does not make. 418's records keep their commands
  (`--grips lead` is gone: `--joint neck --grips mirrored` is 418's `--joint neck` at the old grips).
- The records' cradle names follow the neck: neck first the near cradle grips hold_7 (X7/Z7) and the statics name
  it so (`BayFigures::NearName`); 418's neck-first records named the near cradle hold_3, and the sweep header named the
  8 a bay of 9 modules. The sweeps here ran before that fix and were relabelled by `relabel.py` (a swap of names only;
  on 3-draw runs of each kind, 8, 9, the drive and `--mix --each`, it gives the fixed program's output byte for byte).
- **R5, onto the drive the rover stops from the mouth it sensed** from the aisle (`--mouth sensed`, the default;
  `--mouth nominal` is 418's stop). The post's +-50 mm along the row no longer eats the arrival gap or adds to the
  travel. It costs no second in the scene: the look is the snapshot camera's from the aisle before the S-curve,
  whose error (a few mm, ours) is left out beside the stop's +-0.10 m.

`placement_sweep --mix` prints **11.633 s** a bay over the mix (9 11.801 s, 8 11.464 s; 5.614 s without the
entry), against 11.498 s before: +0.135 s, under the 15.0 s gate by 3.367 s. The rover's mass is unchanged
(nothing of the rover changes). `records/mix_sweep.txt` and `records/mix_sweep_draws.txt` are the new default's:
9 100/100 (median 12.727 s with the entry), 8 100/100 (11.597 s).

## The sweeps

Each record is in `field_placement/records/neck_default/` and opens with its command, run from the tree's root as
`bazel run --config=opt //field_placement:placement_sweep -- ARGS` (seed 1, 100 draws). Within: draws within every
gate and every limit. Faults by kind: draws over each limit, then gates failed (one draw can count twice). The
three tightest margins of each sweep leave out the drive's force, which the entry drives at its 2.5 kN traction by
design (100 % in every record). Median: seconds a bay placed with the entry. The table is printed by
`python3 -I docs/field-placement-neck-default/table.py`.

| record | command | within | faults by kind (draws) | three tightest margins | median s |
|---|---|---|---|---|---|
| `8_150` | `placement_sweep --bay 8 --tyre-k 150 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2866 / 3000 (d54); drive travel 0.3708 / 0.4 (d94); C16 to placed bay or drive 56.9 mm (d88) | 13.868 |
| `8_200` | `placement_sweep --bay 8 --tyre-k 200 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2834 / 3000 (d96); drive travel 0.3706 / 0.4 (d94); C16 to placed bay or drive 57.2 mm (d88) | 12.406 |
| `8_215` | `placement_sweep --bay 8 --tyre-k 215 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2839 / 3000 (d39); drive travel 0.3706 / 0.4 (d94); C16 to placed bay or drive 57.3 mm (d88) | 12.226 |
| `8_300` | `placement_sweep --bay 8 --tyre-k 300 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2864 / 3000 (d16); drive travel 0.3706 / 0.4 (d94); C16 to placed bay or drive 57.3 mm (d88) | 11.597 |
| `8_400` | `placement_sweep --bay 8 --tyre-k 400 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2931 / 3000 (d36); drive travel 0.3708 / 0.4 (d94); C16 to placed bay or drive 57.5 mm (d88) | 11.722 |
| `8_500` | `placement_sweep --bay 8 --tyre-k 500 --sweep 100 --threads 3` | 100/100 | none | cradle Z3 force 2993 / 3000 (d37); drive travel 0.3707 / 0.4 (d94); C16 to placed bay or drive 57.2 mm (d88) | 10.954 |
| `8_drive_215` | `placement_sweep --onto drive --bay 8 --tyre-k 215 --sweep 100 --threads 3` | 92/100 | net axial joint force 1; inserted 7; latch: not engaged 1 | drive travel 0.3712 / 0.4 (d94); cradle Z3 force 2722 / 3000 (d77); cradle Z7 height over its top 1.909 / 2.2 (d34) | 11.778 |
| `8_drive_300` | `placement_sweep --onto drive --bay 8 --tyre-k 300 --sweep 100 --threads 3` | 91/100 | net axial joint force 1; inserted 9 | drive travel 0.3709 / 0.4 (d94); cradle Z3 force 2727 / 3000 (d47); cradle Z7 height over its top 1.909 / 2.2 (d34) | 11.088 |
| `9_150` | `placement_sweep --bay 9 --tyre-k 150 --sweep 100 --threads 3` | 70/100 | net axial joint force 25; inserted 8 | C16 to placed bay or drive 52.4 mm (d88); drive travel 0.3702 / 0.4 (d94); cradle Z3 force 2651 / 3000 (d47) | 14.338 |
| `9_200` | `placement_sweep --bay 9 --tyre-k 200 --sweep 100 --threads 3` | 100/100 | none | drive travel 0.3703 / 0.4 (d94); C16 to placed bay or drive 55.7 mm (d47); cradle Z7 height over its top 1.91 / 2.2 (d34) | 13.438 |
| `9_215` | `placement_sweep --bay 9 --tyre-k 215 --sweep 100 --threads 3` | 100/100 | none | drive travel 0.3704 / 0.4 (d94); C16 to placed bay or drive 55.4 mm (d47); cradle Z7 height over its top 1.91 / 2.2 (d34) | 13.312 |
| `9_300` | `placement_sweep --bay 9 --tyre-k 300 --sweep 100 --threads 3` | 100/100 | none | drive travel 0.3705 / 0.4 (d94); cradle Z7 force 2729 / 3000 (d21); cradle Z3 force 2693 / 3000 (d82) | 12.727 |
| `9_400` | `placement_sweep --bay 9 --tyre-k 400 --sweep 100 --threads 3` | 100/100 | none | cradle Z7 force 2797 / 3000 (d87); drive travel 0.3706 / 0.4 (d94); cradle Z3 force 2752 / 3000 (d27) | 12.207 |
| `9_500` | `placement_sweep --bay 9 --tyre-k 500 --sweep 100 --threads 3` | 100/100 | none | cradle Z7 force 2822 / 3000 (d47); drive travel 0.3707 / 0.4 (d94); cradle Z3 force 2687 / 3000 (d82) | 11.571 |
| `9_drive_215` | `placement_sweep --onto drive --bay 9 --tyre-k 215 --sweep 100 --threads 3` | 50/100 | net axial joint force 4; insert: jammed on the neck 4; inserted 39; latch: not engaged 5; timeout in P6 1 | cradle Z7 force 2838 / 3000 (d78); drive travel 0.3709 / 0.4 (d94); cradle Z7 height over its top 1.91 / 2.2 (d34) | 12.778 |
| `9_drive_300` | `placement_sweep --onto drive --bay 9 --tyre-k 300 --sweep 100 --threads 3` | 83/100 | net axial joint force 8; insert: jammed on the neck 2; inserted 12; timeout in P6 2 | cradle Z7 force 2936 / 3000 (d32); drive travel 0.366 / 0.4 (d82); cradle Z3 force 2656 / 3000 (d55) | 12.217 |

The ten standard sweeps are the records `9_K` and `8_K`, K = 150, 200, 300, 400, 500 kN/m; `9_215` and `8_215` give
the interior rates at the envelope's tyre (215 kN/m) for the reference row; the drive cases are `9_drive_K` and
`8_drive_K` (`--onto drive`, heading toward, the mouth sensed). Cradle names are the holds counted from the plain end:
neck first the near cradle is at hold_7 (X7/Z7), the far one, nearer the CoG, at hold_3.

**Tightest over all the sweeps** (% of the limit used): 8_500 cradle Z3 force 2993 / 3000 (d37) (99.8 %); 9_drive_300 cradle Z7 force 2936 / 3000 (d32) (97.9 %); 8_400 cradle Z3 force 2931 / 3000 (d36) (97.7 %); 8_150 cradle Z3 force 2866 / 3000 (d54) (95.5 %); 8_300 cradle Z3 force 2864 / 3000 (d16) (95.5 %).

**Onto the drive, R5's sensed mouth against 418's nominal stop** (300 kN/m, 418's `drn9t`, `drn8lt`): the 9 77 ->
**83**/100, the 8 87 -> **91**/100; the drive's travel past 0.40 m (3 and 3 draws) and C16 to the adapter (2 and 1)
are gone. What is left is 418's other kind, the joint not seated (inserted, jammed, axial) as the post gives along
the row (W6x12, ours). Its seconds: medians 12.199 -> 12.217 s (9) and 11.151 -> 11.088 s (8), noise of the
draws; the look is not timed (above). At 215 kN/m the 9 onto the drive is 50/100 (inserted 39): the softer tyres
and the post's give together; the 8 92/100.

**Faults left for the fault count (414)** (the task: a sweep below 100/100 does not stop the landing): the 9 at 150
kN/m (30 draws: 25 over the 1.5 kN net axial force, 8 not inserted), and the drive cases above.

## The reference row

416's row: 10 bays, 5 a side of a mid-row drive, out from the drive 8, 9, 8, 9, 8 on each side. The share set by
the rover is the sum of each bay's within-limits rate (418's method): the two 8s beside the drive at the rate onto
the drive, the four 9s and the four other 8s at their interior rates (the last bay's records repeat the interior
ones draw for draw, 418).

- At at 300 kN/m: 2 x 0.91 (drive 8s) + 4 x 1.00 (9s) + 4 x 1.00 (other 8s) = 9.82 of 10
- At at 215 kN/m: 2 x 0.92 (drive 8s) + 4 x 1.00 (9s) + 4 x 1.00 (other 8s) = 9.84 of 10
- Today's default before this task: 9 of 10 (the row built from one end, its first bay set by a crew, 416).

| tyres | the 2 drive 8s | the 4 interior 9s | the 4 other 8s | **bays a row set by the rover** | left to people |
|---|---|---|---|---|---|
| 300 kN/m (the scene's) | 2 x 0.91 | 4 x 1.00 | 4 x 1.00 | **9.82 of 10** | 9 % of the drive 8s |
| 215 kN/m (the envelope's tyre) | 2 x 0.92 | 4 x 1.00 | 4 x 1.00 | **9.84 of 10** | 8 % of the drive 8s |

Both are above 9 of 10 and the mix's 11.633 s is under 15.0 s, so the landing rule (task 464 R4, manager turn 518)
holds and the default lands. The 9s onto the drive (83 and 50 of 100) are not in this row, whose drive bays are 8s.

## The cell

The cell builds the 8-module bay gripped where it builds the 9 (`rover_cell/bay_count/make_m8.py`: the twin keeps the
9's stretches 3 and 7). The chosen version's twin is made anew and planned again, not re-stamped: line P's twin
(v58, chosen when this task began) re-gripped on its old plan passed the rivet arms' tools **23.5 mm** from the cradle
at hold_3 (`run_physics` replay; C16 50 mm). Line Q (v60) was chosen on main during this task (475), so the twin
carried through is `rover_cell_line_q_m8`; line P's, re-planned here first (cycle 132.139 -> 132.736 s, mix 16.034 ->
16.069 s a module), was put back as registered, superseded like the others.

| `rover_cell_line_q_m8` | before (hold_2/hold_6) | after (hold_3/hold_7) |
|---|---:|---:|
| cycle_s, 3 bays, seed 1 | 135.300 s | **135.897 s** |
| one bay planned (`bay_planned_s`) | 150.913 s | 151.324 s |
| seconds a module at 8 | 16.912 | 16.987 |
| seconds a module over the mix (with `rover_cell_line_q` 142.42 s) | 16.337 | **16.372** (gate 18) |
| least clearance in the plan's verify | | 53.0 mm (C16 50 mm) |
| fault count, both types (`rover_cell/faults/rover_cell_line_q.json`) | 51 over 153 modules (333.3 per 1,000) | **51** (333.3 per 1,000; unchanged) |

Its bound, card, physics record and fault count are rewritten, and v60's source
(`rover_cell/versions/rover_cell_line_q.json`) records the twin's new sha256s with the old ones and the reason under
`rehashed` (task 452's rule: the version, its cell and its 9-module files, is unchanged; `rover_cell/versions.json`
follows on main). The twins of the other versions registered (v34-v58, v59's `rover_cell_line_p_round_m8`, the
candidates' twins) keep hold_2/hold_6 with their plans, records and cards as registered (`make_m8.py --legacy` makes
them byte for byte); `layout/envelope_bays_test.cc` and `rover_cell/bay_count/m8_test.py` hold the chosen version's
twin to the envelope, so a version promoted later needs a twin at hold_3/hold_7. The per-push reference
`rover_cell_v17_legs_m8` (v46) is one of those kept.

## Not done (the task's SHOULDs, dropped in its order)

- R8, the bay's hand in the envelope, and R7, a published drive post: not done. The post stays 418's W6x12
  (1.737 MN/m, ours); one search found no maker's drive post section.
- R6, the 9 at 150 kN/m: not done. Neck first it seats over the 1.5 kN net axial force in 25 draws and stops short
  of the face gate in 8 (`9_150`, as 418's `int9t150`), even at zero errors (1.62 kN), so
  `Placement.WithinItsLimitsOnEveryTyre` holds the plain end first at 150 kN/m. The fault count (414) counts it.
