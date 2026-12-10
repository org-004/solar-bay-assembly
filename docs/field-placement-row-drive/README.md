# A row built out from its drive, in the scene (task 418)

Task 418 put run 416's row into the placement scene. In that row the neck of each bay leads, pointing
at the drive, and the first bay on each side goes onto the drive's torque tube adapter (TTA). Every case
of 416's R2 table was then placed by the one controller, 100 seeded draws a case and type.
**The neck-leading convention does not land as the default.** The ten standard sweeps cannot hold on it
with the envelope's grip of the 8-module bay, so today's plain-over-neck stays the default and the new
convention is behind `--joint neck` (the task's own fallback). The code, the flags and every record below
are on `main`.

## What the scene found that 416's R2 table did not

416 checked each entry against the piles only. The scene also checks C16 from the rover's masts and the
carried bay to the bay already placed. Two of its "possible" entries are blocked:

1. **An entry heading away from a placed bay is blocked by that bay's modules.** Heading away, the
   rover starts its S beside the placed bay, 1.075 m across the row line. That is inside the placed
   modules' 1.191 m half-width, and the near mast holds the raised bay from below, so it stands through
   the plane of the placed modules. C16 is -1,000 mm (overlap) at t = 0 in 100 of 100 draws, for 9 and 8,
   interior and last bay. Onto the drive, with its 1.813 m module gap, the start is clear, and the
   faults come later in the entry.
2. **The neck-leading 8-module bay at the envelope's grips cannot enter a row.** The envelope grips it at
   hold_2/hold_6 counted from its plain end. With the neck leading, that puts its 3.020 m overhang toward
   the joint. Heading toward, its own pile B stands in the body's path (`body to pile B`, overlap, as 416's
   -0.710 m). Heading away is blocked as in 1. Gripped at hold_2/hold_6 counted from its **neck** (today's
   8 mirrored; `--grips lead`), it enters heading toward and places 100 of 100.

## The cases

Each case is one command, `bazel run --config=opt //field_placement:placement_sweep -- ARGS --sweep 100`
(seed 1, 300 kN/m, 4 threads). Each record in `field_placement/records/row_drive/` opens with its
command line. The columns are:

- **Within:** draws within every gate and every limit.
- **Faults by kind:** draws over each limit, then gates failed. One draw can count more than once.
- **C16 least, mm:** the least clearance to the piles, then the least to the drive or the placed bay
  (limit 50 mm).
- **Median:** seconds a placed bay, with the entry.

| case (record) | ARGS | within | faults by kind (draws) | C16 least, mm: piles / drive or placed bay | median s |
|---|---|---|---|---|---|
| interior, 9 toward (`int9t`) | `--joint neck --bay 9 --heading toward` | **100/100** | none | 67.1 / 57.6 (modules to placed modules) | 12.727 |
| interior, 9 away (`int9a`) | `--joint neck --bay 9 --heading away` | 0/100 | C16 mast to placed modules 100; Z3 > 3 kN 5; Z7 4 | 65.7 / **-1000** | 12.903 |
| interior, 8 away (`int8a`) | `--joint neck --bay 8 --heading away` | 0/100 | C16 mast to placed modules 100; Z2 > 3 kN 12 | 67.7 / **-1000** | 12.141 |
| interior, 8 toward (zero draw) | `--joint neck --bay 8 --heading toward` (`--mix`) | 0/1 | C16 body to pile B | **-1000** / 169.7 | (11.548) |
| last bay, 9 toward (`end9t`) | `--joint neck --row-end yes --bay 9 --heading toward` | **100/100** | none | 67.1 / 57.6 | 12.727 |
| last bay, 9 away (`end9a`) | `... --row-end yes --bay 9 --heading away` | 0/100 | as interior | 65.7 / -1000 | 12.903 |
| last bay, 8 away (`end8a`) | `... --row-end yes --bay 8 --heading away` | 0/100 | as interior | 67.7 / -1000 | 12.141 |
| drive north, 9 toward (`drn9t`) | `--joint neck --onto drive --bay 9 --heading toward` | 77/100 | inserted 13, jammed 5; axial > 1.5 kN 5; drive travel > 0.4 m 3; C16 to the adapter 2 | 67.1 / **28.1** (tube to the adapter) | 12.199 |
| drive north, 9 away (`drn9a`) | `--joint neck --onto drive --bay 9 --heading away` | 43/100 | C16 to the other side's bay 42; inserted 14, jammed 7, latch 1; Z3 7, Z7 4; axial 5; travel 3 | 62.1 / **-84.2** (tube to the other side's modules) | 12.241 |
| drive north, 8 away (`drn8a`) | `--joint neck --onto drive --bay 8 --heading away` | 39/100 | C16 to the other side's bay 47; Z2 18; timeout in P6 11, jammed 7, inserted 6; axial 10; Z6 3, X2 1, X6 1; travel 2 | 62.1 / **-92.6** | 11.711 |
| drive south, 9 toward / 9 away / 8 away (`drs9t`, `drs9a`, `drs8a`) | `... --drive-side south ...` | 77 / 43 / 39 | the same as north, draw for draw (the motor never binds) | as north | as north |

With the C13 change named below (`--grips lead`; not the envelope's):

| case (record) | ARGS | within | faults by kind | C16 least, mm | median s |
|---|---|---|---|---|---|
| interior, 8 toward (`int8lt`) | `--joint neck --grips lead --bay 8` | **100/100** | none | 60.4 / 57.3 | 11.597 |
| drive north, 8 toward (`drn8lt`) | `--joint neck --grips lead --onto drive --bay 8` | 87/100 | inserted 9; drive travel 3; axial 2; C16 to the adapter 1 | 60.4 / 28.4 | 11.151 |

**The ten standard sweeps on the convention** (neck first, heading toward):

| tyres kN/m | 9 neck first, heading toward | C16 least to the placed bay, mm | 8 neck first, envelope grips |
|---|---|---|---|
| 150 (`int9t150`) | **70/100**: net axial joint force over 25, inserted 8; 14.338 s | 52.4 (d88) | blocked (C16, as above) |
| 200 (`int9t200`) | 100/100, 13.438 s | 55.7 (d47) | blocked |
| 300 (`int9t`) | 100/100, 12.727 s | 57.6 (d88) | 0/100 (`int8a`) |
| 400 (`int9t400`) | 100/100, 12.207 s | 57.8 (d88) | blocked |
| 500 (`int9t500`) | 100/100, 11.571 s | 57.5 (d88) | blocked |

The 8's four other sweeps were not run, because its entry is blocked by geometry before the tyres act.
On 150 kN/m tyres the 9 neck first fails 30 draws: it seats too hard (over the 1.5 kN net axial force)
or stops short of the face gate. Today's convention keeps its own records, unchanged by this task.

**Today's convention on the same tree:**
- `--mix` prints 11.498 s, main's own figure.
- `--mix --sweep 100` repeats `field_placement/records/mix_sweep.txt` draw for draw: 9 100/100, 8 100/100,
  medians 12.731 / 11.560 s. Only the label of the C16 row changed, to "placed bay or drive".
- `--mix --joint neck` gives no mix figure (the 8 fails C16).
- `--mix --joint neck --grips lead` prints 11.633 s.
- `--mix --joint neck --grips lead --onto drive` prints 10.921 s.

The commands and their output are in `mix_now.txt` in this directory.

## Onto the drive: what binds

The drive (`field_placement/row_drive.h`) has these parts:

- the TTA mouth 0.84 m from the drive's centre;
- the body: +-0.15 m along the row, +-0.20 m across and in height;
- the motor: 0.20 to 0.55 m to one side;
- the post's errors: along +-50 mm, across +-15 mm, height +-10 mm, roll +-0.5 deg;
- the first bay on the other side, taken as already placed.

Everything but the 0.84 m and the +-0.15 m (416's) and the post's errors (the task's) is ours. The
faults heading toward are of three kinds:

- **Inserted** (the face more than 0.43 mm off the shoulder after release) and **jammed.** These follow
  the post's give along the row. A rigid post seats the 9 at 2.8 kN (zero draw). A W6x12 bending as a
  1.47 m cantilever (1.737 MN/m, the default, ours) gives 77/100. At 1e7 N/m it is 84/100 for the 9 and
  91/100 for the 8 with `--grips lead` (`drn9tk1e7`, `drn8ltk1e7`). The real post's stiffness is not
  known here.
- **Drive travel** (0.41 of 0.40 m) and **C16 to the adapter** (28 mm, draw 88). Both come from the
  mouth's +-50 mm along the row, which uses up the arrival gap (`kArrivalGap` 0.170 m) when it falls
  toward the rover.

Heading away onto the drive also fails C16 in 42-47 draws: the carried tube passes over the other
side's first bay (least -92.6 mm, draw 56).

**R8, the adapter's roll** (`--joint neck --onto drive --bay 9 --baseline --tta-roll DEG`, `tta_roll_*.txt`):
the joint seats and the rivet holes stay in roll at 0.5, 2, 5, 10, 14, 16 and 20 deg (relative roll at
most 0.065 deg). Insertion fails between 14 and 16 deg, where the adapter's roll passes the rover's
14.5 deg roll range. PVH holds the drive to 0.5 deg, so roll is not a fault this scene finds.

## The share of a reference row's bays

416's reference row has 10 bays, 5 a side of a mid-row drive. On each side, going out from the drive,
they are 8, 9, 8, 9, 8: an 8 beside the drive, two interior 9s, an interior 8, and an 8 as the last bay.
The 9s enter heading toward the placed bay. The share expected per row is the sum of each bay's
within-limits rate at 300 kN/m:

| convention | the 2 drive 8s | the 4 interior 9s | the 4 other 8s | bays a row | left to people |
|---|---|---|---|---|---|
| today's default (one-end build, unchanged by this task) | (no drive: built from one end) | | | 9 of 10 (416) | the row's first bay |
| neck first, envelope grips (416's convention as asked) | 2 x 0.39 | 4 x 1.00 | 0 (C16 blocked) | **about 4.8 of 10 (48 %)** | the 4 outer 8s, and 61 % of the drive 8s |
| neck first, the 8 gripped from its neck (C13 change) | 2 x 0.87 | 4 x 1.00 | 4 x 1.00 | **about 9.7 of 10 (97 %)** | 13 % of the drive 8s: retry or a person |

The last bay's 8 is counted at the interior rate. The last-bay records repeat the interior ones draw
for draw (pile C never binds), and `--row-end yes` was run for the 9 and for the 8 heading away.
The 9s heading toward the placed bay means that, building out from the drive, the rover enters every
bay driving back toward the drive. The site model's aisle travel would have to count that.

## What a C13 change would need (not made here)

- The envelope's `bays` 8-module entry would count its `grips` from the bay's leading end (the neck):
  hold_2/hold_6 from the neck, which is hold_3/hold_7 from the plain end. Its cradles would move from
  -2.860 / +1.716 to -1.716 / +2.860 m about the bay's centre.
- A bay would also need to name its hand: which end is the neck, relative to the modules.
- The cell builds both hands of bay (Program 1).

## Assumptions (ours unless said)

- The drive: the mouth 0.84 m (416); the body +-0.15 m along (416); the body +-0.20 m across and in
  height, and the motor, are ours.
- The adapter's sleeve has the tube's radius.
- The post's along-row stiffness is a W6x12 (a section Nextracker's patents name as the conventional
  tracker pile), strong axis, from the ground to the 1.47 m pile top.
- The drive's moving mass is 120 kg: 416's 99 kg drive assembly, plus the adapter.
- A mast's section is 0.20 m square.
- The latch's plunger is banded on the placed plain end, and on the adapter at the drive.
- The TTA's errors reuse the draw's pile A errors, scaled: along +-50, across +-15, height +-10 mm, roll
  +-0.5 deg. Every other error of a draw stays as on a placed bay.
- The other side's first bay is taken as placed, the worse case.
- Pile C, the next bay's pile, is one spacing past pile B unless `--row-end yes`. It never binds: the
  last-bay records repeat the interior ones.
