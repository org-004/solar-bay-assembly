# Faults in placing a bay as a site leaves it (task 414)

The program's measure since 2026-12-09 is **faults per 1,000 bays placed, toward zero**. This page is its first
figure: one population of sites and arrivals drawn from sourced spreads, both bay types placed on every draw by
one controller in the placement scene (the default since task 464: neck first, heading toward the placed bay,
the 8 at hold_3/hold_7 from its plain end), and one count of faults by kind.

## The command and its records

    bazel run --config=opt //field_placement:fault_count -- --bays 1000 \
        --record $PWD/field_placement/records/fault_count.txt [--threads 4] [--cache FILE]

- `field_placement/faults/spreads.csv`: **the spreads, one table**, a row each with its distribution, its centre
  and bounds, what it enters in the scene, its basis (pub, der, ours) and its source. The count reads it; nothing
  else holds a spread.
- `field_placement/fault_count.cc` (the runs), `fault_spreads.h` (the table and the draws), `fault_record.h` (the
  record), `placement_limits.h` (the gates and limits, moved out of `placement_sweep.cc` unchanged and shared).
- `field_placement/records/fault_count.txt`: the count of record, 1,000 bays of each type, seed 1. A line a bay
  (`bay site bay-of-row type case ok|fault placed-s axial-N tightest-limit %-used gate kinds`), a line a fault
  (kind, phase, which gate or limit, recovered or a person), the totals (`measure faults ...`, which
  `kpi/field_placement.py` reads), the causes ranked and the tightest margins. Same seed, same bytes: the record
  does not depend on `--threads` or on `--cache` (a rerun with the cache of a broken run writes the same record).
- `field_placement/count_rates.py`: the rule two counts are compared by (task 513, "Comparing two counts").
- `--judge frame|raw|cfc60`: what the net axial joint force is judged on (task 513: `frame`, the default; "What
  each limit protects"); `--merge CACHE --judge J` judges a count's cache again without placing.
- `field_placement/records/fault_count_band.txt`: R3b, the joint's draws re-counted at 0.025 ms
  (`fault_count --band field_placement/records/fault_count.txt --dt 0.025`).
- `field_placement/records/fault_count_zero.txt` and `fault_count_dip.txt`: the two checks below.
- `field_placement/records/fault_count_ground_0.5.txt`, `fault_count_ground_2.txt`: the sensitivity of R3 (414's, raw peaks).
- `docs/field-placement-fault-count/tables.py` prints the tables below from the records.

## What a site is

A site is a reference row of 10 bays (the table's share rows): **2 onto the drive** (one each way), **6 interior**
(3 each way) and **2 ending the row**, every bay entering heading toward the placed bay (heading away is blocked
by geometry, 418). Site *k*'s bay *p* is draw 10 *k* + *p*; both types are placed on the same draw. A site's tyre
and ground are drawn once a site; every other row once a bay (a pile row once for each pile: A under the placed
bay's neck end, B under the new bay, and the previous bay's), all of them at once. Each site first senses its
tyres as `placement_sweep`'s first bay does (task 185: the 9 placed at the site's tyre and ground, entry not
driven; not counted), and that shapes every bay of the site.

| group | rows | distribution, basis |
|---|---|---|
| piles (standard post) | along ±50, across ±15, top ±20 mm, plumb N-S ±3°, E-W ±1.5°, twist ±5° | uniform within Trina Agile 1P's published tolerances (pub) |
| drive post | along ±50, across ±15, top ±10 mm | Trina Agile 1P drive post (pub) |
| the placed bay's end | its pile's across and top as above; its holes' roll ±5° | Trina's twist (pub) |
| undulation at the joint | crest or dip, \|bend\| past 0.3/0.49/0.94/1.5/2° on 11.5/4.8/0.85/0.17/0.06 % | Wright, NX XTR 2023, module tops (pub bounds); log-linear between; sign even (ours) |
| ground | grade ±15 %, cross 0-5 % (uphill aisle), pile height 1.21-1.47 m | uniform over the design case (ours) |
| tyre and ground | tyre 195-235 kN/m about the envelope's 215; ground of cone index 0.5-3.0 MPa in series (2Ea/(1-ν²), E = 3 CI) | der / ours |
| the rover's stop | ±0.10 m across and along, ±1° heading, ±1.1° pitch | run 166 (ours) |
| latch holes | diameter 13.868-14.757 mm, places ±0.135-0.6 mm | run 119 (der / ours) |
| sensors | neck 0.05 mm, angle 0.05°, saddle 0.5 mm, pin 0.05 mm, P1 0.17 mm and 0.05° (σ a frame) | the bought set (ours); P1 from 421 (der) |

17 of the 31 drawn rows are ours (`placement_assumed_spreads`).

## Readings

- **A fault** is a bay not placed within every gate and every limit (`WithinLimits`: inserted, roll, seated,
  latched, the controller not stopped; the net axial force, each cradle axis, the drive, the roll bearing, the
  strokes, the swivel and C16 in the entry). A bay counts once however many limits it passed; each kind is listed.
- **Needs a person**: a gate failed (the bay is not inserted, seated or fastened, or the controller stopped).
  **Recovered**: every gate held, so the controller as written placed and fastened the bay, but a limit was passed
  on the way. Both are faults.
- **Plumb N-S and twist are drawn but enter nothing**: the scene's saddle is a 0.3 m V; turned 3° along the row or
  5° about the vertical it wedges the tube 5-13 mm high and fails "seated: saddle" in 34 of 40 bays of a pilot,
  a fault of the V, not of a site: Trina's half-sphere seat and NX's pin bearing turn with the tube. Plumb E-W
  rolls the saddle about the seated tube's axis.
- **The ground is a spring in series with each tyre**, its centre rigid ground (the scene's). Soft ground is
  where the 9's axial faults come from (below), and its spring rests on an assumed E = 3 CI.
- **Zero spread is the scene's nominal**: the centres are flat ground, the 1.47 m pile top, the envelope's
  215 kN/m tyre on rigid ground and noiseless sensors, so that `--zero` is `placement_sweep --mix` at those
  settings.
- **Margins leave the drive's force out**: the drive is driven at its 2,500 N limit by design (464), every bay at
  100 %. **Since 513 a drive at its rating is at the limit, not past it**: a0's `forcerange` is written to 0.1 N
  about the grade's force (`placement_model.cc`), so a saturated drive read up to 0.05 N past 2,500 N, and every
  drive fault of 414's count was that (501). A force within 0.1 N of its limit is judged at it (`AtLimit`,
  `joint_signal.h`), on every judging. A drive held at its rating is **not a fault for any time**: 2,500 N is its
  rated traction (run 140), which it holds continuously, and it cannot pass its `forcerange`. What saturation costs
  (a slower move, a bay not inserted or seated) is judged by the gates and the seconds.
- **R3b's draws**: a bay with an axial or an insertion fault, or a bay within every limit whose tightest margin
  (the drive's left out) is the net axial force within 500 N of its limit. The site's sensing is the count's
  (0.05 ms); only the placement is re-stepped.

## What each limit protects (task 513)

The net axial joint force (the sum along the neck's axis of every joint contact's force and the latch's) was judged
on each physics step's value against 1,500 N, a limit of ours with no time scale (run 104, "the insertion axis's
limit"). 501 found 61 % of its faults past 1,500 N for under 1 ms, shorter than the contact's own time constant.
What that force could harm, the load that harms it and the time it must act (pub: published; der: derived here
from published figures; ours: assumed):

| what | the load that harms it | figure | time scale | basis |
|---|---|---|---|---|
| plain end (124 x 3.0, A500 grade B) | section yield, Fy A | 331 kN (Fy 290 MPa, A 1,140 mm²) | none (yield) | Fy pub (`parts.md` S11); A der |
| swaged neck (~117 x 3.0) | section yield | 312 kN (A 1,074 mm²) | none | der |
| the carried tube between end and grip | Euler buckling, free end to the grip 3.02 m, K = 2 | 113 kN (I 2.09e6 mm⁴, E 200 GPa) | none | der |
| rivet holes (1/2 in, 6 a joint) | bearing, 2.4 d t Fu (AISC 360 J3.10) | 36.6 kN a hole (Fu 400 MPa) | none; not loaded while inserting (rivets set at P8) | pub formula, der |
| modules and their clamps | the bay's acceleration in the modules' plane past what the clamps hold at the ±60° stow (0.87 g) | 3.5 kN (9, 410 kg) / 3.1 kN (8, 365 kg), held | the load reaches them through the tube (axial half period 2.1 ms); a 1 ms 3 kN peak gives the bay 7 mm/s | tilt pub (`parts.md`), der |
| grips (SCHUNK PGN-plus-P 200-2, 6.5 kN each) | slip along the tube, μ x 13 kN | 1.3-3.9 kN (μ 0.1-0.3) | the frame's, below | grip force pub (158); μ ours; the scene's grips are rigid |
| **the insertion path: the masts' along frame, its guide and the drive behind it** | the force the frame carries | **1,500 N** | **T = 1/ω of the frame's along mode: 6.96 Hz, 22.9 ms** | limit ours (run 104); mode der (run 160; the scene's `kMastAlongK` = 450 kg (2π 6.96)²) |

Every part the raw contact peak reaches directly (the neck, the plain end, the holes) takes two orders more than
the peaks (the largest raw peak of the count below is in its figures). The 1,500 N belongs to the rover's insertion
path, which takes the joint's force only through the gripped bay's mass on the frame's along spring. A frame of
mode ω at rest, struck by a pulse shorter than 1/ω, carries ω times the pulse's impulse; held longer than that,
it carries the force itself. The mean over T = 1/ω reads both ends exactly (impulse I: I / T = ω I; held: F), so
**the count judges the net axial force's mean over 22.9 ms against 1,500 N** (`Judged::kFrame`, `--judge frame`,
the default; `joint_signal.h`'s `kFrameWindow`). The scene's held masses (555 kg the 8, ~600 kg the 9) give 6.27 /
6.03 Hz (25.4 / 26.4 ms): 6.96 Hz, the shorter window, is the stricter. The window is not chosen on the count:
it is 1/ω of a mode the scene already has. Beyond it the mean reads a held force as the raw peak does; a lightly
damped frame struck by a sudden step of about half its period (72 ms) would carry up to twice that, and neither
judging sees it. `--judge raw` (each step's value, 414's) and `--judge cfc60` (501's) remain; each cache line
keeps the net axial and drive values on all three, so `fault_count --merge CACHE --judge raw` judges a count again
without placing.

## Comparing two counts (task 513)

The joint's verdicts are chaotic in the draw (501): a bay's verdict is not a property of its draw, so counts are
never compared bay by bay, only as rates with their scatter. **The rule**: `python3
field_placement/count_rates.py A.txt [B.txt] [--sites A:B]` prints each count's faults per 1,000 by type and over
the mix with its 95 % interval, and the difference B - A with its 95 % interval; a count **moved the figure** when
that interval excludes zero.

- The interval is over **sites**, not bays: a site's bays share its tyres, ground and sensing, and the 9 and the 8
  are placed on the same draw. One count: f_s faults of n_s bays at site s, p = F / N, var(p) = S / (S - 1) Σ (f_s
  - p n_s)² / N². The binomial sqrt(p (1 - p) / N) is printed beside: on 414's count the site interval is 1.18
  times it over the mix.
- **On the same bays** (the same seed and sites, as wind, ruts and the ground will count against this count): the
  difference is paired by site, d_s = f_s(B) - f_s(A) on the bays both hold, var(d) = S / (S - 1) Σ (d_s - d n_s)²
  / N². Pairing takes out the draws' spread; the chaotic flips stay in it, as they must. McNemar's bay-level
  figure is printed beside.
- **On different bays**: var = var(A) + var(B).
- 95 %: 1.96 standard errors.

**The scatter, measured** (R3; `data/`: the count's cache and two counts of its first 20 sites, 200 bays of each
type, on this tree). The control is 501's: the neck profiler's noise times 1.0001 (`--scale sensor_neck=1.0001`),
nothing physical. The step: 0.025 ms from P6 on (`--contact-dt 0.025`), the approach at 0.05 ms.

| on the first 400 bays (20 sites) | frame (the default) | raw peaks |
|---|---|---|
| faults per 1,000 at 0.05 ms | 90.0 (36) | 132.5 (53) |
| noise control: rate, B - A (95 %) | 87.5, -2.5 (-19.1..+14.1) | 132.5, 0.0 (-25.6..+25.6) |
| noise control: bays flipped | **9 (2.25 %**; 4 gained, 5 lost; 9: 4.5 %, 8: 0) | **18 (4.50 %**; 9 / 9) |
| 0.025 ms from P6: rate, B - A (95 %) | 82.5, **-7.5 (-23.8..+8.8)** | 130.0, -2.5 (-31.4..+26.4) |
| 0.025 ms from P6: bays flipped | 11 (2.75 %; 4 gained, 7 lost) | 27 (6.75 %; 13 / 14) |
| SD of one count's rate from chaos alone (noise control's paired se / √2) | 6.0 | 9.2 |
| binomial SD at 400 bays | 14.3 | 17.0 |
| SD over sites at 400 bays (x binomial) | 30.3 (x2.11) | 30.2 (x1.78) |
| **over the whole count, 2,000 bays: SD over sites (x binomial)** | **7.47 (x1.38)** | 8.29 (x1.22) |

Read so: on fixed bays a count's rate jitters by about 6 per 1,000 at 400 bays from chaos alone (raw: 9), under a
fifth of the binomial variance (raw: three tenths); what makes a count's interval wider than binomial is that a
site's bays fault together (onto the drive above all), not the chaos. On the frame judging the step's halving
flips about as many bays as the 1e-4 noise does (11 against 9), and moves the rate by less than its interval: **the
judged rate is converged in the step** to within the count's scatter. The whole count at 0.025 ms from P6 on is
estimated at 62.5 - 7.5 = 55.0 per 1,000, inside 62.5's interval (47.9-77.1).

## Figures

**Since task 513: 62.5 faults per 1,000 bays over the mix** (125 of 2,000; 95 % 47.9-77.1 over sites): the 9
**109.0** (95 % 85.2-132.8), the 8 **16.0** (7.3-24.7). The same 2,000 bays as 414 (seed 1), the scene unchanged:
judged on raw peaks (`--judge raw`) the same placements give **102.0**, 414's verdicts on every bay but the 7 that
faulted on the drive's rounding alone (105.5 - 3.5). The net axial force judged as the masts' frame carries it
takes 79 bays of the 9 off (102.0 -> 62.5, paired by site -39.5, 95 % -48.9..-30.1); none on the 8. 121 bays
(6.05 %) need a person, as before: **the rover sets 93.95 %**; 4 are recovered (90 before: all but 4 recovered
faults were the axial force's or the drive's). Mean **13.008 s** a bay over the mix (gate < 15.0 s: pass); the
rover's mass without its bay is the envelope's 2,457.5 kg (gate 2,600 kg: pass).

The judged rate does not hang on the window: the net axial force's mean over 5, 10, 20 or 22.9 ms, a 30 Hz
low-pass or CFC 60 all give 62.5 on these bays (from the cache's signals); the mean over 1 ms gives 92.5, the raw
peak 102.0. The largest raw peak is 9,561 N (site 23 bay 0, the 9), 8 % of the 113 kN the carried tube takes in
buckling; the largest frame mean is 3,241 N. Of the 15 bays past 1,500 N on the frame, every one also fails a
gate (a person is needed for each); 9 are in P7.2, the joint's friction under the bay's moment as it is set down.

| bays | counted | faults | per 1,000 | need a person | recovered | mean s a bay placed |
|---|---|---|---|---|---|---|
| 9 modules | 1000 | 109 | 109.0 | 105 | 4 | 13.425 |
| 8 modules | 1000 | 16 | 16.0 | 16 | 0 | 12.592 |
| **mix** | 2000 | 125 | **62.5** | 121 (6.05 %) | 4 | 13.008 |

| case (both types) | bays | faults, per 1,000 | need a person | mean s |
|---|---|---|---|---|
| drive_north | 200 | 45, 225.00 | 45 | 13.255 |
| drive_south | 200 | 53, 265.00 | 52 | 12.801 |
| interior_north | 600 | 12, 20.00 | 12 | 12.945 |
| interior_south | 600 | 11, 18.33 | 8 | 12.998 |
| row_end_north | 200 | 3, 15.00 | 3 | 13.008 |
| row_end_south | 200 | 1, 5.00 | 1 | 13.004 |

| rank | cause (kind, which gate or limit) | bays (9 / 8) | recovered / a person | phases | cases |
|---|---|---|---|---|---|
| 1 | not inserted (inserted) | 93 (83 / 10) | 0 / 93 | P8 93 | drive_north 33 drive_south 41 interior_north 9 interior_south 6 row_end_north 3 row_end_south 1 |
| 2 | not fastened (latch: not engaged) | 19 (14 / 5) | 0 / 19 | P8 19 | drive_north 5 drive_south 9 interior_north 3 interior_south 2 |
| 3 | force limit (axial) | 15 (15 / 0) | 0 / 15 | P6.1 4 P7.1 2 P7.2 9 | drive_north 2 drive_south 1 interior_north 5 interior_south 4 row_end_north 2 row_end_south 1 |
| 4 | not inserted (insert: jammed on the neck) | 9 (8 / 1) | 0 / 9 | P6 9 | drive_north 7 drive_south 2 |
| 5 | clearance (c16_placed) | 3 (3 / 0) | 3 / 0 | entry 3 | interior_south 3 |
| 6 | force limit (Z_far) | 2 (1 / 1) | 1 / 1 | P2.0 1 P7.1 1 | drive_south 2 |
| 7 | force limit (Z_near) | 2 (2 / 0) | 0 / 2 | P5.1 1 P6.1 1 | drive_north 2 |

Tightest margins among the bays within every limit (the drive's force left out):

- 100.0 % C16 entry to placed bay or drive, 50 mm / least (%) 100 / 100: site 77 bay 7 type 8 interior_south
- 99.9 % C16 entry to placed bay or drive, 50 mm / least (%) 99.9 / 100: site 80 bay 7 type 8 interior_south
- 99.4 % C16 entry to placed bay or drive, 50 mm / least (%) 99.44 / 100: site 63 bay 2 type 9 interior_north

R3b: 232 bays re-counted; faults among them 184 at 0.050 ms, 138 at 0.025 ms; 10 kinds of change

- fault -> ok (force_limit:axial): 33
- fault -> ok (force_limit:axial,force_limit:Z_far): 1
- fault -> ok (not_inserted:insert:_jammed_on_the_neck): 1
- fault -> ok (not_inserted:inserted): 10
- fault -> ok (not_inserted:inserted,force_limit:Z_near): 1
- fault -> ok (not_inserted:inserted,force_limit:axial): 2
- fault -> ok (not_inserted:inserted,force_limit:drive): 4
- ok -> fault (force_limit:axial): 3
- ok -> fault (not_inserted:inserted): 2
- ok -> fault (not_inserted:inserted,force_limit:drive): 1

**Before task 513** (414, `8b08602d`: raw peaks, the drive's rounding a fault): **105.5** (211 of 2,000; the 9
192.0, the 8 19.0); 90 recovered. Its causes: the net axial force 108 (81 recovered; 84 in P6.1), not inserted
93, the drive's force 40, the latch 19, jammed 9, C16 3, Z 4.

**Sensitivity of the axial fault to the ground** (414, raw peaks) (the spread its bays drew farthest out): the 9 on the interior
bays of the first 15 sites (90 bays, the same draws), the ground's compliance scaled:

| ground's compliance | faults of 90 | axial | needs a person | mean s |
|---|---|---|---|---|
| half (`records/fault_count_ground_0.5.txt`) | 2 | 2 | 0 | 13.184 |
| as drawn (`records/fault_count_ground_1.txt`, from the count) | 15 | 14 | 9 | 13.326 |
| twice (`records/fault_count_ground_2.txt`) | 15 | 14 | 1 | 14.006 |

Halving the ground's give takes the 9's axial faults from 14 to 2 of 90; doubling it (cone index down to
0.25 MPa, below the envelope's working floor) does not add any, and the bays that need a person fall from 9 to 1,
so verdicts move draw by draw (461's scatter at the joint). Only this sensitivity was run: the other kinds' were
dropped for the caps (the machine gave about 2 cores, below).

**R3b, the step's band** (414, raw peaks; `records/fault_count_band.txt`, kept as 414 wrote it): the 232 bays at the joint's contacts re-counted at
0.025 ms: **105.5 per 1,000 at 0.05 ms, 82.5 at 0.025 ms** (211 and 165 of 2,000; the 9 192 -> 148, the 8
19 -> 17). 58 of the 232 verdicts differ: 52 faults become placements, 6 placements faults. By kind among those
bays (0.05 -> 0.025 ms): axial 108 -> 73 (40 gone, 5 new), not inserted at P8 93 -> 79 (22 gone, 8 new), the
drive's force 28 -> 24 (7, 3), jammed on the neck 9 -> 7, the cradles' Z 4 -> 1, latch and C16 unchanged.
**No joint kind is converged in the step**: the move (46 faults) is three times the count's own scatter (about 15
faults, the square root of 211). The Z cradles, C16, the latch and the seconds are converged (461). The KPI is the
0.05 ms figure; the band is printed beside it.

**Task 501** (`docs/field-placement-joint-step/README.md`) re-counted these 232 bays with the step refined from P6 on
(0.05 / 0.025 / 0.0125 ms, 0.00625 on 45). It also judged the forces through SAE J211's CFC 60. No step and no
judging makes the joint's verdicts converge bay by bay. A 0.01 % change in one sensor's noise flips as many of them
as a halving does, so the default stays 0.05 ms with raw peaks. Task 513 keeps 0.05 ms and judges the net axial force on the masts' frame (above). The count also gained `--shard A:B` and `--merge`
(R5).

## Checks (AC3)

- `fault_count --zero --case interior --bays 3`: 0 faults, mean **12.025 s** a bay over the mix, as
  `placement_sweep --mix --tyre-k 215 --neck-sigma 0 --angle-sigma 0 --saddle-sigma 0 --pin-sigma 0
  --coarse-sigma 0 --coarse-angle 0` (9 12.106 s, 8 11.945 s); the record is the same at one thread and two.
  Onto the drive the 9 is not inserted even at zero spread (its joint is not seated as the post gives, 464), so
  the zero check is over the interior bays `--mix` places.
- The 8's dip limit on the default (neck first, zero errors, 215 kN/m): within at 1.2° (Z7 1,637 N), past at 1.6°
  (Z7 3,415 N) on `placement_sweep --baseline --bay 8 --crest -X`; 353's 0.65° (plain over a neck, 1.0 mm) does not hold neck first: the 8 takes a deeper dip.
- `fault_count --zero --fix undulation=-1.6 --case interior --bays 3` (`records/fault_count_dip.txt`): the 9 is
  placed, the 8 `fault ... | not inserted | P6 | insert: jammed on the neck | needs a person`.

## Cost (R5)

A placement costs **23.4 CPU-s** at 0.05 ms (the count: 2,000 bays and 100 sites' sensing, 49,000 CPU-s), 10-16
MB. This machine gave the count about **2 cores** of its 4 (load 8: the host is shared; 461 saw 2.2), so 2,000
bays took 9 h 51 min of wall time, and the band's 232 bays at 0.025 ms about 2.5 h more beside it.

A count over **10,000 bays of each type** is 21,000 placements, about **136 CPU-h**, and R3b's band about 13 % of
the bays at twice the CPU (+35 CPU-h): 3.5 days on such a machine, 1.8 days on 4 free cores. The cheapest sound
way is the process layout: every placement is its own single-threaded simulation, so the count splits by site
across slots and machines with no change to its figures (the cache's lines are the outcomes; a run that reads
the caches of the others writes the same record), e.g. 10 slots of 4 single-thread processes in about 4 h. The
compiler's flags are the other way (460 gave 0.864x for MuJoCo at -O3); a further flag that changes rounding moves
every record. A coarser step is not (461).

## Left out

Wind (no install limit published; 437's loads are not in the scene), mud and ruts, damaged or out-of-round tubes
(EN 10219-2's 2 % alone closes c = 1 mm), sun and look misses (no sensor shown working at the joint by day), the
drive post's plumb and twist, piles' lean in the entry's C16, the joint's clearance (1.0 mm, the scene's; 1.2 is
the design), the rover leaving (not simulated), the site's first bay, grip slip (rigid grips). 415's rows extend
the table when they land.
