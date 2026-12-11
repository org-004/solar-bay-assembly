# What a joint fault is, and whether the count converges in the step (task 501)

**Verdict: the task's dead end.** On task 414's 232 band bays (`field_placement/records/fault_count_band.txt`'s
draws: an axial or insertion fault, or an axial margin within 500 N), no step down to 0.00625 ms makes the joint's
verdicts converge bay by bay, and no judged force with a published basis does either. A further halving of the step
flips far more verdicts than the square root of the fault count, at every step and on every judging tried. A
control shows why: changing one sensor's noise by 0.01 % at 0.05 ms flips as many verdicts as halving the step.
The joint's verdict is not a property of the draw. The count's default stays **0.05 ms with raw peaks**, and the KPI
stays 414's **105.5**. Landed: the instrument below, the table, and R5's shards and merge.

The fault **rate** does settle. Judged through SAE J211's CFC 60, the band's faults are 105 / 93 / 93 at
0.05 / 0.025 / 0.0125 ms. Judged on raw peaks they are 184 / 140 / 135. The 0.05 ms raw figure is the outlier:
sub-millisecond contact spikes make it 36 % high on the band.

## How it was run

- `fault_count --band field_placement/records/fault_count.txt --contact-dt S --judge raw --cache FILE`. The approach
  (entry, P1-P5) stays at 0.05 ms, where task 461 shows Z, C16 and seconds converge. From P6 on (slide, lower, fasten,
  and the latch's hold after release) the step is S. Each site's sensing is shared from the 0.05 ms run.
- Each cache line keeps the outcome, the joint's signals and the placement's CPU time (`field_placement/joint_signal.h`).
  The signals are the net axial and the drive's force: raw peak, time past the limit, moving means over 1-20 ms,
  two-stage low-passes at 30-1,000 Hz, and CFC 60. The cache line also keeps the face's gap to the shoulder, the
  latch's depth and offset, and the release time.
- `python3 -I compare.py 0.05=data/band050.txt:data/c050.cache 0.025=data/band025.txt:data/c025.cache
  0.0125=data/band0125.txt:data/c0125.cache` prints every table below. Its verdicts equal the band records' on all
  232 bays at each step. `data/c00625.cache` holds 0.00625 ms on the first 40 sites (45 band bays, `--shard 0:40`).
  `data/cpert.cache` holds the control: 0.05 ms with `--scale sensor_neck=1.0001` on the same 40 sites.
- The 0.05 ms run reproduces 414's verdicts on all 232 bays: `data/band050.txt` has 0 changes.
- Machine: 4 cores, about 1.9 of them delivered (host load 9-13). CPU-s a placement on the band (thread CPU,
  contended): 21.8 / 31.9 / 51.2 / 87.6 at 0.05 / 0.025 / 0.0125 / 0.00625 ms from P6 on.

## R1: faults by kind and step (232 band bays, raw peaks, the count's judging)

| kind | 0.05 ms | 0.025 ms | 0.0125 ms |
|---|---|---|---|
| force limit: net axial | 108 | 66 | 70 |
| not inserted: inserted (face > 0.43 mm at P8) | 93 | 80 | 77 |
| force limit: drive | 28 | 26 | 26 |
| not inserted: jammed on the neck | 9 | 8 | 9 |
| force limit: Z near / Z far | 2 / 2 | 1 / 1 | 1 / 1 |
| C16 placed, latch not engaged, timeout in P6 | 1, 1, 0 | 1, 1, 1 | 1, 1, 1 |
| **bays faulted** | **184** | **140** | **135** |

On the 45 bays of sites 0-39, the four steps give 37 / 30 / 31 / 27 faulted bays (raw) and 29 / 25 / 29 / 24
(CFC 60). The inserted gate gives 28 / 24 / 27 / 22 and the axial 23 / 16 / 19 / 16.

Peaks, median over the 232 bays, and the |change| to the next step (median / p90 / max):

| quantity | 0.05 | 0.025 | 0.0125 | 0.05 -> 0.025 | 0.025 -> 0.0125 |
|---|---|---|---|---|---|
| net axial, raw (N) | 1,466 | 1,198 | 1,224 | 93 / 679 / 3,610 | 62 / 558 / 4,900 |
| net axial, CFC 60 (N) | 1,143 | 938 | 967 | 70 / 505 / 2,740 | 42 / 440 / 2,320 |
| drive, raw (N) | 1,963 | 1,953 | 1,944 | 0 / 197 / 733 | 0 / 227 / 777 |
| drive, CFC 60 (N) | 1,570 | 1,556 | 1,561 | 0 / 157 / 856 | 0 / 198 / 1,100 |
| insertion: face to shoulder at P8 (mm) | 0.187 | 0.068 | 0.079 | 0.006 / 0.39 / 49.9 | 0.002 / 0.49 / 105 |
| latch: pin depth (mm) | 2.493 | 2.493 | 2.493 | 0.00004 / 0.0018 / 0.008 | 0.00002 / 0.0013 / 2.5 |

Flips between 0.025 and 0.0125 ms on raw judging: 39 bays. Axial was gained on 19 and lost on 15, the inserted gate
gained on 8 and lost on 11, the drive gained on 5 and lost on 5. `compare.py` lists each with its gap and axial peaks.

## R2: what each joint limit is judged on

| limit | value and basis | signal checked | the failing peaks |
|---|---|---|---|
| net axial joint force | 1,500 N, **ours** (run 104: the insertion axis's force limit, `kInsertForce`; no published figure) | the sum along the neck's axis of every joint contact's force and the latch's, **each physics step**, arrival to release; no filter | at 0.05 ms, 66 of the 108 are past 1,500 N for **under 1 ms** (median longest stretch 0.90 ms; 89 under 2.1 ms); none of those 66 passes through CFC 60; 18 last over 5 ms, 11 over 90 ms (to 252 ms: P7.2's friction) |
| drive force | 2,500 N, the model's (run 140's traction, `kDriveForce`) | the drive servo's force net of the grade force, each step (and the entry's traction) | **all 28 pass by 0.002-0.05 N**: the servo is capped there by design, and its `forcerange` is written at 0.1 N resolution about the grade's centre (`placement_model.cc`), so a saturated drive passes the limit by rounding |
| inserted | 0.43 mm, the rivet holes' axial play (field.md, der) | the face rim's nearest point to the shoulder at release and 0.5 s after (geometry) | bimodal: a failing face stops 0.5-1.5 mm out, a passing one sits ~0.01 mm; a halving moves bays between the two states |
| latched | the pin at its stop in the neck's hole at release, not stubbed, held 2 s (run 119, geometry) | truth of the latch model | converged: pin depth changes 0.00002 mm (median) a halving; 1 fault at every step |

Physical responses against the sub-millisecond axial peaks: the joint's contact time constant is 1 ms (`kJointSolref`,
ours). The tube's first free axial mode is c / 2L = 5,048 / (2 x 10.616) = 238 Hz, with a half period of 2.1 ms
(steel, parts.md). The controller reads its load cells every 0.5 ms. **61 % of 414's axial faults in the band are
peaks shorter than the contact model's own time constant and than half the tube's axial period**: they belong to
the contact model, not to a load the rover or the tube carries.

## R3: no converged default

Converged means that a further halving flips fewer of the 232 verdicts than the square root of their fault count.

| judged on | faults 0.05 / 0.025 / 0.0125 | flips 0.05 -> 0.025 | flips 0.025 -> 0.0125 | flips 0.0125 -> 0.00625 (45 bays) |
|---|---|---|---|---|
| raw peak (414) | 184 / 140 / 135 | 60 (sqrt 11.8) | 39 (sqrt 11.6) | 8 (sqrt 5.2) |
| **CFC 60** (SAE J211-1, NHTSA's class for barrier-face force; pub) | 105 / 93 / 93 | 24 (sqrt 9.6) | 24 (sqrt 9.6) | 7 (sqrt 4.9) |
| mean over 5, 10 or 20 ms | 105 / 91 / 89 | 22 (sqrt 9.5) | 24 (sqrt 9.4) | 6 (sqrt 4.9) |
| low-pass 300 Hz | 116 / 100 / 103 | 34 (sqrt 10.0) | 31 (sqrt 10.1) | 6 (sqrt 4.9) |
| mean over 1 ms / low-pass 1 kHz | 165 / 124 / 126; 173 / 127 / 127 | 57; 62 | 38; 40 | 8; 8 |

None converges. No filter or window helps the gates: 21 of CFC 60's 24 flips (0.025 -> 0.0125 ms) involve a
gate, mostly the inserted one, a position.

Controls at the same steps:

- **Sensor noise**: 0.05 ms against 0.05 ms with the neck profiler's sigma times 1.0001 (0.05 -> 0.050005 mm) flips
  **6 of 43** bays (raw; 4 on CFC 60). The square root of their faults is 5.7. A halving flips 8 of 45.
- **The approach's step**: 414's band (0.025 ms throughout) against this one (0.025 ms from P6 on, the approach at
  0.05 ms, where Z, C16 and seconds converge) differs on **38 of 232** verdicts.

So a perturbation far below anything physical moves the joint's verdicts as much as the step does. The joint's
outcome (a face home or held about 1 mm short; an axial peak through or under 1,500 N) is chaotic in the draw. No
step makes it a per-bay property. The faults per 1,000 over many bays is the stable quantity. Under CFC 60 it
agrees across the steps within the count's scatter (105 / 93 / 93).

What the band implies for the whole 2,000-bay count (outside the band unchanged, an estimate): **105.5** raw at
0.05 ms; **81.0** raw at 0.0125 ms (82.5 at 0.025, 414); **66.0** on CFC 60 at 0.05 ms; **60.0** on CFC 60 at 0.0125 ms.

## R5: shards

`fault_count ... --shard A:B --cache FILE` places only sites A to B-1, with their sensing. `fault_count ... --merge
FILE --merge FILE` writes the record from the shards, placing nothing, and fails if a bay is missing.
`//field_placement:fault_count_shard_test` (in `tools/check.sh`) counts the north row-end 8s of two sites both ways
and finds the records byte-identical. Unchanged: `fault_count --zero --case interior --bays 3` still writes
`field_placement/records/fault_count_zero.txt` byte for byte.

## Next

- The drive's 0.002-0.05 N passes are rounding. Write `forcerange` exactly, or judge the drive with its 0.05 N
  rounding. In 414's count 7 bays fault on the drive alone (3.5 per 1,000); 30 more carry it beside another kind.
- Make the measure a rate with its chaotic scatter, not bay-by-bay verdicts. For example, judge forces on CFC 60 and
  pair changes by rate over enough bays, with the scatter taken from the sensor-noise control.
- The inserted gate's bistable face, held 0.5-1.5 mm short, is the largest joint cause that survives every judging:
  77-93 of the band's faults. Find what holds the face there (the latch pin's cam, the lead-in's ridge, the staves).
