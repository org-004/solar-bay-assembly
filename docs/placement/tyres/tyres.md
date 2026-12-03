# What the rover's tyres give the portal (run 128)

Run 108 put the portal on four tyres of 100 kN/m per wheel with a damping ratio of 0.05 (ours,
`placement_model.h`). The portal's pitch on them (2.66 Hz) is what binds P6's contact speed, and
the per-axis shapers built for those modes (run 117) set P3. This page gives what published tyre
data say those two figures are for this machine, the modes the model has at them, and the
placement time and margins at them, with the shapers retuned to the new modes.

Branch `org/128-what-the-rover-s-tyres-give`, from `main` at `8f0723d` (run 119). Defaults are
unchanged; the tyres and the shapers are flags:

    bazel run --config=opt //field_placement:placement_sweep -- --modes --tyre-k 300 --tyre-zeta 0.10
    bazel run --config=opt //field_placement:placement_sweep -- --baseline \
        --tyre-k 300 --tyre-zeta 0.10 --shaper-hz 6.40,3.04,2.72,4.54 --shaper-zeta 0.10
    python3 -I docs/placement/tyres/tyre_table.py   # R1's table arithmetic, < 1 s

Basis: **pub** published, **der** derived here from published figures, **ours** chosen.

## R1: published stiffness and damping of tyres that carry the portal

The load per wheel at rest is (2,500 + 410.3) / 4 = 727.6 kg, 7.14 kN (der). At 100 kN/m a tyre
would sink 71.4 mm under it. No tyre in the makers' tables below deflects more than 46 mm at its
own rated load.

### Makers' load-deflection figures (pub rows; stiffness der by `tyre_table.py`)

A maker lists the static loaded radius (SLR) at a reference load and pressure; the deflection is
overall diameter / 2 - SLR. "own p" is the stiffness at the row's pressure (load / deflection; a
pneumatic tyre is close to linear at fixed pressure); "p to our load" assumes the pressure is
lowered until 727.6 kg gives the same deflection, as load-inflation tables are built to do
(ours).

| tyre (maker) | ply | bar | ref. load kg | deflection mm | k at own p, kN/m | k, p to our load, kN/m |
|---|---|---|---|---|---|---|
| 7.50-16SL Triple Rib F-2 (Goodyear, Titan Ag Databook vol. 19) | 8 | 3.86 | 776 | 26.7 | 285 | 268 |
| 11L-15SL Farm Utility I-1 (same) | 8 | 2.48 | 1,152 | 45.7 | 247 | 156 |
| 11L-15SL Farm Utility I-1 (same) | 10 | 3.03 | 1,320 | 41.9 | 309 | 170 |
| 26x12.00-12NHS R4T (same) | 6 | 2.07 | 975 | 36.8 | 260 | 194 |
| 31x13.50-15NHS Terra-Rib (same) | 8 | 3.10 | 1,179 | 31.8 | 364 | 225 |
| 7.50-16 tractor front (Alliance Technical Catalogue, 2025) | 8 | 3.7 | 875 | 16.7 | 514 | 427 |
| 7.50-16 free rolling (same) | 10 | 4.7 | 1,030 | 25.5 | 396 | 280 |
| 10.0/75-15.3 IMP implement (same) | 12 | 4.7 | 1,700 | 45.0 | 371 | 159 |
| 10.0/75-15.3 IMP (same) | 14 | 5.5 | 1,900 | 30.0 | 621 | 238 |
| 10.0/75-15.3 IMP (same) | 18 | 7.1 | 2,180 | 27.0 | 792 | 264 |

These are static secant figures. A standing tyre's dynamic stiffness is higher: non-rolling
free vibration gave stiffness about 50 % above load-deflection for a 9.5-20 bias drive tyre
(Taylor 1996, below), and dynamic stiffness is commonly taken as about 10 % above static. The
portal stands still while it places, so the static figures are a lower bound on what it rings on.

### Measured stiffness and damping (pub)

| source | tyre, pressure, load | stiffness kN/m | damping |
|---|---|---|---|
| Keen, Harper Adams, FISITA EAEC 2001 paper 01041 (abstract) | 495/70 R24 XM47, 1 to 3 bar, 1,600 kg | 328 (1 bar) to 645 (3 bar) | - |
| Review of more than 10 tractor tyres, forced vibration, quoted in IJABE 2021 (ijabe.org article 5799, cleat test) | tractor tyres | 300 to 500 | 1.5 to 3.5 kN s/m |
| IJABE 2021 (same paper), dynamic cleat test | tractor front / rear | 486 to 571 / 409 to 484 | 4.02 to 4.52 / 2.21 to 2.67 kN s/m |
| Taylor, R.K., "Dynamic response of small agricultural drive tires", PhD, U. Nebraska 1996 | 9.5-20 bias and radial, three pressures | non-rolling above load-deflection above rolling; bias about 40 % stiffer than radial | non-rolling damping 50 to 70 % above rolling |
| Do Minh Cuong, Nguyen Thi Ngoc, Ma Ran, Zhu Sihong, Coupled Systems Mechanics 7(4) 395-406, 2018 | 7.50-20 R1, 364 kg, 60 to 180 kPa, free-vibration log decrement | - | ζ 0.121 (60 kPa) to 0.077 (180 kPa) tyre alone; on paddy soil 37.9 % moisture, 80 mm: 0.140 to 0.105; wetter soil up to 0.257 |
| same | 6.00-12 R1, 246 kg, 60 to 180 kPa | - | ζ 0.118 to 0.069 tyre alone; 0.130 to 0.102 on soil |

The coefficients of 1.5 to 3.5 kN s/m on this wheel's 727.6 kg give ζ 0.072-0.168 at 150 kN/m,
0.051-0.118 at 300 and 0.039-0.092 at 500 (der, `tyre_table.py`).

### The range (ours, from the rows above)

| | stiffness per wheel | damping ratio | what it is |
|---|---|---|---|
| low | **150 kN/m** | 0.14 | a wide farm tyre (11L-15, 10.0/75-15.3) run at the pressure our load needs (156-170 der), on soil (ζ 0.14 tyre-soil at low pressure, Cuong 2018) |
| central | **300 kN/m** | **0.10** | a tyre sized for 730 kg at its rated pressure (7.50-16SL 8 ply 285, 11L-15 10 ply 309 der); the lower end of measured tractor tyres (300-500, 328 at 1 bar); ζ of a tyre alone at 60-90 kPa (0.12-0.10) and of 1.5-3.5 kN s/m on this wheel |
| high | **500 kN/m** | 0.05 | a 7.50-16 at 3.7 bar (514 der), measured tractor fronts (486-571); ζ of the stiffest pairing (0.039-0.092 der; 0.069-0.077 measured at 180 kPa) |

Stiffness and damping are paired as tyres pair them: lower pressure gives a softer tyre with more
damping (Cuong 2018; IJABE 2021's abstract and the Hue 2013 study of three tractor tyres). Soil
adds damping (Cuong 2018, every case) and, in series, compliance; no published figure for the
series stiffness of a tyre on field soil was found, so the low case stands for soil and the high
case for a hard surface.

**Neither guess lies inside the range.** 100 kN/m is below the softest pneumatic tyre that can
carry the load (156 kN/m der; 71 mm of sink against at most 46 mm in any table). ζ 0.05 is below
every measured tyre-alone ratio (0.069-0.121) and at the bottom of the coefficient range on this
wheel; it fits only the stiffest tyre on a hard surface. Solid industrial tyres would be stiffer
still and are not in the range (the field is soil).

## R2: the portal's modes at those tyres (`--modes`, ring-downs, Hz)

`placement_sweep --modes --tyre-k K --tyre-zeta Z`; outputs in docs/placement/tyres/out/modes_K.txt.

| tyres (per wheel) | roll | pitch | bounce | overhangs opposite | bay bending |
|---|---|---|---|---|---|
| 100 kN/m, ζ 0.05 (run 108's guess, default) | 1.539 | 2.655 | 1.781 | 3.105 | 6.392 |
| low: 150 kN/m, ζ 0.14 | 1.972 | 3.009 | 2.261 | 2.854 | 6.372 |
| central: 300 kN/m, ζ 0.10 | 2.717 | 4.536 | 3.118 | 3.041 | 6.401 |
| high: 500 kN/m, ζ 0.05 | 3.363 | 6.726 | 3.943 | 3.081 | 6.420 |

The portal's modes go as the root of the stiffness: at the central figure the pitch is 1.71 times
the guess's, the roll 1.77 times. At the high figure the pitch (6.73 Hz) sits beside the bay's own
bending (6.42 Hz).

## How the shapers were retuned

1. **Frequencies.** Each ZV shaper's frequency is set to the mode `--modes` reports at those
   tyres (`--shaper-hz BAY,OVERHANG,ROLL,PITCH`, printed by `--modes`), and the portal's two
   shapers take the tyres' ζ (`--shaper-zeta`). Not retuning is unfair and breaks a limit: at
   300 kN/m with run 117's frequencies the zero-error seat peaks at 1,508 N
   (`docs/placement/tyres/out/baseline_300_unretuned.txt`).
2. **Which axis is shaped for which mode (`kAxisModes`).** Run 117 chose its table on 40 draws at
   100 kN/m. With it and the new frequencies, 300 and 500 kN/m leave a lightly damped ring of
   about 2.3 Hz (ζ about 0.02, the bay's) in the end's X and Z through P3 in some draws (`--draw
   33 --lumped --trace`; not one of the five modes `--modes` reads), so P3 runs to 1.4-2.0 s and
   P5 adds a second fine move; Z3 and the seat then break their limits. The table was screened
   again the way 117 did, 40 draws, seed 1, on `--lumped` (300 kN/m, ζ 0.10):

| `--axis-modes` (Y X Z yaw pitch roll) | median | p95 | max | P3 p95 |
|---|---|---|---|---|
| 10 05 11 11 11 05 (run 117) | 4.180 | 4.962 | 6.747 | 1.375 |
| all four on every axis (`--all-axes-shaped`) | 4.311 | 4.513 | 4.922 | 0.867 |
| roll added to Z, yaw, pitch | 4.307 | 4.512 | 4.614 | 0.867 |
| roll added to Z and pitch | 4.358 | 5.295 | 5.876 | 1.387 |
| roll added to Z | 4.371 | 5.302 | 6.190 | 1.375 |
| roll added to pitch | 4.358 | 5.299 | 5.877 | 1.387 |
| roll added to yaw | 4.371 | 5.439 | 5.695 | 1.596 |
| overhang and pitch added to X and roll | 4.368 | 5.146 | 6.114 | 1.365 |
| roll added to Y | 4.288 | 5.406 | 6.309 | 1.381 |
| **roll added to yaw and pitch (10 05 11 15 15 05, chosen)** | **4.311** | **4.501** | **4.614** | 0.867 |

   The chosen table holds at 500 kN/m too (lumped: 4.190 / 4.985 / 5.566 against 117's table
   4.107 / 5.865 / 6.476) and is wrong for the guessed tyre (100 kN/m lumped: 4.624 / 6.815 /
   7.144 against 117's 4.279 / 4.945 / 5.053): the table belongs to the tyres. At 150 kN/m 117's
   table left no tail (P3 p95 0.751 s on the chain) and was kept.

Nothing else in the controller changed.

## R3: placement at the central and the high tyres, beside run 119

High is the worse of low and high: with 117's table low (150 kN/m) holds every limit and is
faster than the guess in every figure (40 draws: 4.182 / 4.716 / 4.940 s; axial 1,397 N, Z3
2,887 N; `docs/placement/tyres/out/sweep40_150.txt`), while high breaks the axial limit in 7 of 40 draws and Z3 in one.

### Zero errors (`--baseline`, c 1 mm, 3 mm lead-in, latch), s

| case | P2 | P3 | P6 | P7 | rest | total | axial / seat N | Z3 / Z7 N |
|---|---|---|---|---|---|---|---|---|
| run 119, 100 kN/m ζ 0.05 | 0.580 | 0.750 | 1.558 | 1.351 | 0.121 | **4.359** | 1,376 / 629 | 2,511 / 2,634 |
| central 300 ζ 0.10, retuned (chosen table) | 0.580 | 0.860 | 1.560 | 1.288 | 0.121 | **4.409** | 1,415 / 887 | 2,598 / 2,611 |
| central, frequencies only (117's table) | 0.580 | 0.680 | 1.496 | 1.289 | 0.121 | 4.166 | 1,430 / 893 | 2,562 / 2,602 |
| central stiffness, ζ 0.05 (117's table) | 0.580 | 0.680 | 1.582 | 1.288 | 0.121 | 4.251 | 1,411 / 1,090 | 2,613 / 2,602 |
| 100 kN/m, ζ 0.10 (117's table) | 0.580 | 0.750 | 1.537 | 1.345 | 0.121 | 4.333 | 1,374 / 584 | 2,487 / 2,606 |
| high 500 ζ 0.05, retuned (chosen table) | 0.580 | 0.790 | 1.261 | 1.284 | 0.121 | **4.036** | 1,412 / 1,337 | 2,484 / 2,602 |
| high, frequencies only (117's table) | 0.580 | 0.640 | 1.329 | 1.284 | 0.121 | 3.954 | 1,412 / 1,304 | 2,498 / 2,625 |
| low 150 ζ 0.14 (117's table) | 0.580 | 0.750 | 1.489 | 1.311 | 0.121 | 4.251 | 1,381 / 999 | 2,451 / 2,637 |

### 40 draws (`--sweep 40 --seed 1 --each`, axial chain, c 1 mm, 3 mm lead-in)

| case | success | median s | p95 s | max s | axial max N (limit 1,500) | Z3 max N (3,000) | Z7 max N | Y stroke m (0.40) |
|---|---|---|---|---|---|---|---|---|
| run 119, 200 draws (library) | 100 % | 4.233 | 4.695 | 5.364 | 1,409 | 2,936 | 2,832 | 0.3785 |
| 100 kN/m, same 40 draws | 100 % | 4.280 | 5.067 | 5.075 | 1,375 | 2,904 | 2,818 | 0.3706 |
| **central, retuned** | 100 % | **4.310** | **4.600** | **4.650** | 1,429 | 2,828 | 2,672 | 0.3704 |
| central, 117's table | 100 % | 4.173 | 5.379 | 5.685 | **1,586** (1 draw) | **3,023** | 2,669 | 0.3704 |
| **high, retuned** | 100 % | **4.193** | **4.811** | **5.240** | **2,004** (7 draws over) | 2,907 | 2,627 | 0.3704 |
| high, 117's table | 100 % | 4.110 | 6.412 | 6.517 | **1,792** (7 draws over) | **3,097** | 2,680 | 0.3706 |

Three tightest margins, central retuned: net axial joint force 1,429 of 1,500 N (P7.2, 95 %);
cradle Z3 2,828 of 3,000 N (P3.0, 94 %); Y stroke 0.3704 of 0.40 m (93 %). Run 119's: Z3 2,936
(98 %), Y stroke 0.3785 (95 %), axial 1,409 (94 %). The latch's least window margin is 0.207 mm
in both. High retuned: the seat's axial force in P6.1 (2,004 N, over), Z3 2,907 N (97 %), Y stroke.

## R4: verdict

**About the same in time; not the same machine.** With the shapers retuned so that every limit
holds, the published central tyre places the bay in 4.409 s at zero errors against the guess's
4.359 s (+0.05 s), and over the same 40 draws in a median of 4.310 s against 4.280 s (+0.03 s),
with a shorter tail (p95 4.600 against 5.067 s; run 119's 200-draw p95 4.695 s). Over the
published range the median moves by -0.10 s (low) to -0.09 s (high), within 0.1 s of the guess.
The guess does not hold the simulation back by more than about 0.1 s.

What does change is what binds:

- The pitch the program calls binding is 4.54 Hz on published tyres, not 2.66 Hz; the roll is
  2.72 Hz, not 1.54. Its residual at the joint 0.5 s after P2 falls from 0.480 to 0.154 mm
  (40-draw medians; 0.095 mm at 500 kN/m), so its speed at the joint falls from about 8.0 to
  4.4 mm/s (der, 2πf × residual).
- P3's shaper table must change with the tyres: run 117's table, kept, breaks Z3 and the axial
  limit at 300 and 500 kN/m.
- On stiff tyres (500 kN/m, a hard surface) the P6 seat breaks the axial limit in 7 of 40 draws
  whatever the table: the seat, not the settle, is then the risk, and it is the P6 controller's
  (task 127's) to answer.

**Proposed defaults (not changed on `main`):** `tyre_stiffness` 300 kN/m and `tyre_zeta` 0.10
(R1's central figures: a tyre sized for 730 kg at its rated pressure, the low end of measured
tractor tyres, the measured ζ of a standing tyre); the shapers at 6.40 / 3.04 / 2.72 / 4.54 Hz
with ζ 0.10 on the portal's modes; `kAxisModes` {Y overhang+pitch, X bay+roll, Z bay+overhang+pitch,
yaw all four, pitch all four, roll bay+roll}. Keep 500 kN/m, ζ 0.05 as a check case for any P6
change. Land it after task 127, and re-judge 127's P6 on it.

## R5: run 123's breakdown at the published tyres

The binding mode moves a lot (2.66 to 4.54 Hz). Of docs/placement/floor/floor.md (branch
`org/123-where-the-last-1-75-s-of`):

- **P3's per-axis shaper tails (0.43 s in 123)** change: 0.426 s (Z, yaw, pitch) at the guess;
  0.353 s with 117's table at 300 kN/m; 0.534 s with the retuned table (yaw and pitch carry the
  roll's 0.185 s). Measured P3 0.750 to 0.860 s. The 0.30 s settle window (ours) does not change.
- **P6's pieces** (approach 0.38 s shaped for the overhangs only, lead-in 0.47 s at 6 mm/s for
  the box rings' catch, slide 0.45 s at 2 m/s², seat zones 0.25 s) are speed and geometry
  choices that do not depend on the tyres: measured P6 1.558 to 1.560 s. The reason given for the
  3 mm/s seat speed (the pitch's contact speed) weakens at 4.54 Hz; the seat's peak rises at
  500 kN/m.
- **P7** (the turn under cradle Z, the unload at the seated pair's 2.53 Hz, which is set by the
  plain end's fixity, not the tyres) changes little: 1.351 to 1.288 s.
- **The floor** (P3+P6+P7 ≥ 0.663 s) does not use the tyres (the inclinometer cancels the pitch)
  and does not change.

## Assumptions (ours)

- The load per wheel is the portal's 2,500 kg and the bay's 410.3 kg shared equally; the carriage
  is in the portal's mass.
- A pressure set to the load keeps about the maker's reference deflection; the static figures are
  taken as a lower bound on the standing tyre's dynamic stiffness.
- Stiffness and damping are paired (soft with well damped, stiff with lightly damped) as tyres
  pair them; the cases are not a full grid.
- One tyre per corner, vertical stiffness only; the tyre's lateral and longitudinal stiffness,
  which the model does not have, are not part of this.
