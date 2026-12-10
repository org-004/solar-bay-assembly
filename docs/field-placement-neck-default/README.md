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
  (`8_300` repeats 418's `int8lt`, `9_300` its `int9t`).
- `--joint plain` keeps the convention of before this task, the 8 gripped at hold_2/hold_6 from its plain end
  (`Mirrored()`, `--grips envelope|mirrored`): `placement_sweep --mix --joint plain` prints **11.498 s**, main's figure
  before. At the envelope's new grips the plain end first cannot be placed (the 8 fails C16: no mix figure), so that
  convention would need a second grip of the 8 the cell does not make. 418's records keep their commands
  (`--grips lead` is now `--grips mirrored` with the opposite sense: see `field_placement/sweep_args.cc`).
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

TABLE

## The reference row

416's row: 10 bays, 5 a side of a mid-row drive, out from the drive 8, 9, 8, 9, 8 on each side. The share set by
the rover is the sum of each bay's within-limits rate (418's method): the two 8s beside the drive at the rate onto
the drive, the four 9s and the four other 8s at their interior rates (the last bay's records repeat the interior
ones draw for draw, 418).

ROW

## The cell

CELL

## Not done (the task's SHOULDs, dropped in its order)

- R8, the bay's hand in the envelope, and R7, a published drive post: not done. The post stays 418's W6x12
  (1.737 MN/m, ours); one search found no maker's drive post section.
- R6, the 9 at 150 kN/m: not done. Neck first it seats over the 1.5 kN net axial force in 25 draws and stops short
  of the face gate in 8 (`9_150`, as 418's `int9t150`), even at zero errors (1.62 kN), so
  `Placement.WithinItsLimitsOnEveryTyre` holds the plain end first at 150 kN/m. The fault count (414) counts it.
