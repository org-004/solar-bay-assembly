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
- `field_placement/records/fault_count_band.txt`: R3b, the joint's draws re-counted at 0.025 ms
  (`fault_count --band field_placement/records/fault_count.txt --dt 0.025`).
- `field_placement/records/fault_count_zero.txt` and `fault_count_dip.txt`: the two checks below.
- `field_placement/records/fault_count_ground_0.5.txt`, `fault_count_ground_2.txt`: the sensitivity of R3.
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
  100 %; passing it is still a fault.
- **R3b's draws**: a bay with an axial or an insertion fault, or a bay within every limit whose tightest margin
  (the drive's left out) is the net axial force within 500 N of its limit. The site's sensing is the count's
  (0.05 ms); only the placement is re-stepped.

## Figures

**105.5 faults per 1,000 bays over the mix** (211 of 2,000): the 9 **192.0** (192 of 1,000), the 8 **19.0**
(19 of 1,000). 121 bays (6.05 %) need a person, so **the rover sets 93.95 %** of bays; 90 are recovered (placed
and fastened, a limit passed). Mean **13.008 s** a bay over the mix on the same draws (9 13.425 s, 8 12.592 s;
gate < 15.0 s: pass). The rover's mass without its bay is the envelope's 2,457.5 kg (gate 2,600 kg: pass).

| bays | counted | faults | per 1,000 | need a person | recovered | mean s a bay placed |
|---|---|---|---|---|---|---|
| 9 modules | 1000 | 192 | 192.0 | 105 | 87 | 13.425 |
| 8 modules | 1000 | 19 | 19.0 | 16 | 3 | 12.592 |
| **mix** | 2000 | 211 | **105.5** | 121 (6.05 %) | 90 | 13.008 |

| case (both types) | bays | faults, per 1,000 | need a person | mean s |
|---|---|---|---|---|
| drive_north | 200 | 51, 255.00 | 45 | 13.255 |
| drive_south | 200 | 59, 295.00 | 52 | 12.801 |
| interior_north | 600 | 37, 61.67 | 12 | 12.945 |
| interior_south | 600 | 37, 61.67 | 8 | 12.998 |
| row_end_north | 200 | 15, 75.00 | 3 | 13.008 |
| row_end_south | 200 | 12, 60.00 | 1 | 13.004 |

| rank | cause (kind, which gate or limit) | bays (9 / 8) | recovered / a person | phases | cases |
|---|---|---|---|---|---|
| 1 | force limit (axial) | 108 (108 / 0) | 81 / 27 | P6.1 84 P7.0 1 P7.1 14 P7.2 9 | drive_north 9 drive_south 8 interior_north 32 interior_south 32 row_end_north 15 row_end_south 12 |
| 2 | not inserted (inserted) | 93 (83 / 10) | 0 / 93 | P8 93 | drive_north 33 drive_south 41 interior_north 9 interior_south 6 row_end_north 3 row_end_south 1 |
| 3 | force limit (drive) | 40 (37 / 3) | 8 / 32 | P6.1 40 | drive_north 17 drive_south 22 interior_north 1 |
| 4 | not fastened (latch: not engaged) | 19 (14 / 5) | 0 / 19 | P8 19 | drive_north 5 drive_south 9 interior_north 3 interior_south 2 |
| 5 | not inserted (insert: jammed on the neck) | 9 (8 / 1) | 0 / 9 | P6 9 | drive_north 7 drive_south 2 |
| 6 | clearance (c16_placed) | 3 (3 / 0) | 3 / 0 | entry 3 | interior_south 3 |
| 7 | force limit (Z_far) | 2 (1 / 1) | 1 / 1 | P2.0 1 P7.1 1 | drive_south 2 |
| 8 | force limit (Z_near) | 2 (2 / 0) | 0 / 2 | P5.1 1 P6.1 1 | drive_north 2 |

Tightest margins among the bays within every limit (the drive's force left out):

- 100.0 % C16 entry to placed bay or drive, 50 mm / least (%) 100 / 100: site 77 bay 7 type 8 interior_south
- 99.9 % C16 entry to placed bay or drive, 50 mm / least (%) 99.9 / 100: site 80 bay 7 type 8 interior_south
- 99.6 % net axial joint force (N) 1493 / 1500: site 45 bay 4 type 9 interior_north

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

**Causes, ranked.** (1) The 9's net axial joint force past 1,500 N, mostly in P6.1 (84 of 108: the slide's
start, the end meeting the neck), most of them recovered; its bays drew the ground farthest out (soft ground: mean
quantile 0.61 against 0.48, every one on the soft side), then the tyre on its ground. (2) Not inserted at P8 (the
face more than 0.43 mm from the shoulder at fastening), four in five onto the drive (74 of 93): the 9 onto the drive fails
so even at zero spread (the post gives along the row, 464); no spread stands out. (3) The drive's force past
2,500 N in P6.1, onto the drive. (4) The latch not engaged at P8, its bays drawing the holes' places and
diameter out. The 8 is 10 times better than the 9 (19 against 192).

**Sensitivity of the axial fault to the ground** (the spread its bays drew farthest out): the 9 on the interior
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

**R3b, the step's band** (`records/fault_count_band.txt`): the 232 bays at the joint's contacts re-counted at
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
as a halving does, so the default stays 0.05 ms with raw peaks. The count also gained `--shard A:B` and `--merge`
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
