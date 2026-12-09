# Skids for the rover cell: the stiffness the arms need, the lightest skid, setting it without a crane (tasks 325, 344)

Two studies of the rover cell's P0 measure, **total mass in transit**. Run 325 (f2ddc8d, line J)
designed the purpose-built skid, sized its cross members to a rule of ours (0.1 mrad of base tilt
under KUKA's emergency-stop moment, on top of 321's 0.1 mrad pedestal) and found how line J
tolerates platform b off its place (its sections are kept below). Run 344 (line K, the chosen v52;
arms do not move) derives the base stiffness the line actually needs (R1), sizes the lightest
steel skid and pedestals to it and to 325's transit cases (R2) and scores it in
`rover_cell/mass/rows.csv` (R3). **Basis**: *published* (a maker's or a code's figure, linked),
*derived* (computed here from published inputs by a stated rule), *ours* (an estimate with its
reasoning).

## Headline (344)

- **K's skids and pedestals: 8,697.3 -> 6,367.2 kg (−2,330.1)**; K in transit **16,978.5 ->
  14,648.4 kg** (a 8,919.0 -> 7,600.5, b 8,059.5 -> 7,047.9). By item: cross members under the
  arms −1,763, walkway grating (aluminium) −493, welds −87, pedestals −20, a grating support +33.
- **What the line needs (R1)**: the base tilt that *changes during a stop* is the dynamic part of
  an arm's moment, KUKA's published normal-operation tilting moment (KR 210: 28.0 kN m, against
  44.3 at an emergency stop) less the static moment at that pose (17.0 kN m by 321's lever rule):
  **10.96 kN m for a KR 210, 1.00 for a KR 20, 0.17 for a KR 10**. The static part (pose, payload,
  the skid's set) is taken out by the calibration and the cell's sensing. Through pad, members and
  pedestal in series, a quarter of the tightest tolerance at reach gives the steel's allowable
  tilt under M(k max): **module arm (KR 210) 0.436 mrad, rail arm (KR 20) 0.745, rivet arm (KR 20)
  0.076, nut arm (KR 10) 0.912**, against 325+321's 0.1 + 0.1. So 0.1 mrad is not needed under the
  KR 210, rail and nut arms (2-9 times looser), and is **too loose for the rivet arms** (±0.20 mm
  of slot clearance): their mounts get stiffer, not lighter (R2 meets it with a stiffer stub
  pedestal on a light pair).
- **The pad, not the steel, sets the floor**: the shimmed pad rocks the whole skid 0.096 mrad under
  the KR 210's changing moment, half its allowable. At a pad modulus of 50 MN/m³ (ours: 100,
  50-200 plausible) the KR 210 leaves the steel 0.050 mrad and the saving falls to 479 kg; at 200
  it is 2,862. **A plate load test of the pad is the figure that decides.**
- **One arm's moves shake its neighbours' bases through the pad**, whatever the steel: a KR 210
  swinging through its normal moment rocks its skid 0.245 mrad, **0.44 mm at a rivet arm's tool
  against ±0.20 mm of slot clearance** (rail arms 0.44 against ±1.4). A rivet must not be set on a
  skid whose KR 210 is moving (or the rivet nose needs ≥ 0.5 mm of float, or sensing at the
  insert). Not checked against K's plan here; the next line run should.
- **Trucks (R4)**: K now 14,648 kg, both loaded skids on one Landoll 440-53' at 69,541 lb gross
  (each ≤ 9,696 kg: a 7,600, b 7,048). 326's C6 on paper: 10,959 -> 9,914 kg (its KR 210's
  members and the grating). Stowed height unchanged (~279 mm under 13 ft 6 in: same W14 runners,
  same deck, arms and pedestal heights unchanged).
- **Placement window (R5)**: no arm moved, so 325's window (0..+100 mm outward, ±50 along, ±20
  height, ±0.25° tilts, 64 corners) stands for J and was not re-run for K. A softer skid changes
  nothing a winch-off tolerates: the window is geometry, set statically and calibrated; the
  runners move within the rollers' range (−0.89 / +0.83 m) and the jacks, lugs and shims stay.

## Run it

    python3 -I docs/rover-cell-skids/skid.py                     # K: R1, the skids, saving, trucks
    python3 -I docs/rover-cell-skids/skid.py --check docs/rover-cell-skids/README.md
    python3 -I docs/rover-cell-skids/skid.py --rows              # K's rows for rover_cell/mass/rows.csv
    python3 -I docs/rover-cell-skids/skid.py --pad 50            # the pad's modulus, MN/m3
    python3 -I docs/rover-cell-skids/skid.py --share 0.5         # the base's share of a tolerance
    python3 -I docs/rover-cell-skids/skid.py --rule325           # also 325's rule on the same layout

`--check` prints each skid's items and total and R1's allowable per arm class with its basis, and
fails when a table below differs from what the model prints. About 5 s.

## R1 (344): the base stiffness the line needs

**Method.** For each arm class, what moves its tool against the part during a stop is the base's
tilt (and translation) that *changes* between the cell's sensing of the part and the act:

1. *Changing moment* (derived): KUKA publishes each foundation load twice, "normal" (what
   operation generates) and "max" (EMERGENCY STOP, "only rarely") ([KUKA MA KR QUANTEC-2 K+P V6,
   4.7.4](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf),
   KR 210 R3300-2 K, the heavier sister of K's R2700-2: an upper bound, as 321 used). The static
   moment of the stretched arm with its payload (321's rule: its mass at a quarter reach; ours) is
   constant at a pose and taken out by calibration and sensing; the rest, M(k normal) − static,
   is the start/stop's inertial moment. KR 20 and KR 10: 321's scaling of the KR 210's (ours).
2. *Series compliance*: the whole skid rocking on its shimmed runners (325's pad model, 100 MN/m³
   ours) + the cross members (beam model) + the pedestal (321's column), each per N m.
3. *Tolerance at reach* (parts.md): the arm's tightest placement at its published reach; the
   changing tilt x reach plus the pedestal's translation may take **25 %** (ours; the rest is the
   arm's repeatability, ±0.05-0.06 mm published for the KR QUANTEC-2 family, the sensing and the parts' play).
4. Allowable steel compliance = tolerance share / reach / changing moment − pad; expressed as a
   tilt under M(k max) to compare with the 0.1 mrad rule.

Not in it: the arm's own joint compliance (KUKA's model takes its own sag at a pose; its change
during a stop is the arm's, not the base's), runner torsion and connection slip (flatter the
steel), the skid sliding on the pad (Fh normal 8.2 kN against ~35 kN of friction on a 7 t loaded skid at μ 0.5, ours).

<!-- r1 -->
| Arm class | Model, reach m | Tightest tolerance it serves | Tilt it may change, mrad (25 % at reach) | M(k) normal / static / changing, kN m | Pad alone, mrad | **Steel allowable, mrad under M(k max)** (M(k max) kN m) | 325+321's rule |
|---|---|---|---|---|---|---|---|
| module | kr210_r2700_2, 2.701 | module on its rails across the tube, ±2.20 mm (hole play; parts.md, derived) | 0.2036 | 28.00 / 17.04 / 10.96 | 0.0957 | **0.436** (44.30) | 0.1 + 0.1 |
| rail | kr20_r1810_2, 1.813 | rail along the tube, ±1.4 mm by sensing (parts.md, 2.8 mm window) | 0.1931 | 2.56 / 1.56 / 1.00 | 0.0088 | **0.745** (4.05) | 0.1 + 0.1 |
| rivet | kr20_r1810_2, 1.813 | rivet body 6.60 mm into a 7.0 mm slot, ±0.20 mm (parts.md, derived) | 0.0276 | 2.56 / 1.56 / 1.00 | 0.0088 | **0.076** (4.05) | 0.1 + 0.1 |
| nut | kr10_r1100_2, 1.101 | socket onto the strap's M8 nut, ±1.0 mm (ours: a socket's chamfer) | 0.2271 | 0.44 / 0.27 / 0.17 | 0.0015 | **0.912** (0.70) | 0.1 + 0.1 |

**Another arm on the same skid** (the pad rocks the whole skid; no member choice changes it):

<!-- cross -->
| Arm class | KR 210 on its skid swinging through M(k normal): skid tilt mrad | at the tool mm | its share (25 %) mm | tolerance mm |
|---|---|---|---|---|
| rail | 0.245 | 0.44 | 0.35 | ±1.40 |
| rivet | 0.245 | 0.44 | 0.05 | ±0.20 |
| nut | 0.245 | 0.27 | 0.25 | ±1.00 |

**Sensitivity** (`--pad`, `--share`): the K skids + pedestals saving is 479 kg at 50 MN/m³, 1,922
at 70, 2,330 at 100, 2,862 at 200; at a 25 % share 2,330, at 20 % 1,902, at 15 % 235 (under
R6's 300 kg), at 50 % 3,247. At 50 MN/m³ or a 15 % share, 325's own skid misses R1 too (the KR
210's pad rocking alone eats the allowable), so the comparison holds: the steel needed follows
the pad and the share, and both are ours.

## R2 (344): the lightest skid for K's arms

The skid stays 325's concept (two W14 runners 6.058 m, deck 0.37 m, W12x26 end headers, padeyes,
jacks, push-screw lugs, edge angles: 325's fittings unchanged). Candidates tried, item by item:

| Candidate | Taken | Why |
|---|---|---|
| Lighter cross members at R1's allowable, strong at 1.5 x M(k max) (Fy) | yes | the KR 210 needs one pair of W14x26 (beside a 780 kg pedestal) instead of two pairs of W14x61; rail arms W8x10, nut arms W6x9 |
| A bolt line on a runner, the runners anywhere the kicker rollers take them (centres 0.77-0.95 m, 2 cm steps, each runner apart) | yes | the lightest pair: inner −0.89 m (a rivet arm's outer bolt line at −0.955 m, a rail arm centred near it), outer +0.83 m (toward the KR 210's bolt line at +0.56 m) |
| Pedestals at R1's allowable (321's sections, any stiffness; the lightest pedestal + members together) | yes | rail 225 -> 170, nut 75 -> 60 kg; the KR 210's 730 -> 780 (a stiffer column with a wider plate saves more in members); rivet 125 -> 130 (a stiffer stub for the rivet's 0.076 mrad) |
| Walkway only where a person must stand | no | the deck carries the feeders, cabinets, compressor and stands (rows; run 345 places them) and maintenance reaches every arm's base; an open frame of 0.35 m deep members at ≤ 1.2 m is a fall and trip hazard |
| A lighter grating (a walkway carries no arm) | **yes: aluminium** | 19-4 swaged 1-1/4 x 3/16 in, 3.20 lb/ft² = 15.6 kg/m² ([Metals Depot 19AS4](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating), published; our check 2.8 + cross bars) against steel 35.6; at the same 1.2 m spans it deflects 4.4 mm under 100 psf (NAAMM's 6.4 mm) at 32 MPa (derived, below). FRP grating is as light but its spans are shorter (more supports) and it is not sourced here |


<!-- runner -->
| Skid | Load kg (rows, less skid; new pedestals) | Runners at (inner, outer) m | Runner | Worst stress MPa (x1.5) | Case | Deflection mm (ends, L/300 = 20.2) | Pad rocking, mrad per 10 kN m |
|---|---|---|---|---|---|---|---|
| a | 5664.3 | -0.89, +0.83 | W14x26 (38.7 kg/m) | 61 of 207 | ends | 4.6 | 0.0873 |
| b | 5156.9 | -0.89, +0.83 | W14x26 (38.7 kg/m) | 72 of 207 | ends | 4.6 | 0.0873 |

<!-- arms -->
| Skid | Arm | Class | x m (+ away from lane) | Pedestal kg (column, plate m) | Members | Tilt under M(k max) mrad: pedestal + members | Changing tilt mrad: pad + steel | At the tool mm (share) | Base moves mm (horizontal, vertical) |
|---|---|---|---|---|---|---|---|---|---|
| a | rail_arm_0 | rail | -0.839 | 170 (SHS 250x8.0, 0.55) | W8x10 | 0.228 + 0.361 | 0.0088 + 0.1457 | 0.305 (0.350) | 0.025, 0.009 |
| a | rail_arm_1 | rail | -0.839 | 170 (SHS 250x8.0, 0.55) | W8x10 | 0.228 + 0.361 | 0.0088 + 0.1457 | 0.305 (0.350) | 0.025, 0.009 |
| a | module_arm_a | module | +0.160 | 780 (SHS 600x20.0, 0.90) | W14x26 | 0.071 + 0.351 | 0.0957 + 0.1045 | 0.548 (0.550) | 0.008, 0.051 |
| a | rivet_arm_0a | rivet | -0.740 | 130 (SHS 250x10.0, 0.55) | W12x19 | 0.006 + 0.069 | 0.0088 + 0.0187 | 0.050 (0.050) | 0.000, 0.009 |
| a | rivet_arm_1a | rivet | -0.740 | 130 (SHS 250x10.0, 0.55) | W12x19 | 0.006 + 0.069 | 0.0088 + 0.0187 | 0.050 (0.050) | 0.000, 0.009 |
| b | nut_arm_0 | nut | -1.019 | 60 (SHS 100x6.0, 0.40) | W6x9 | 0.561 + 0.167 | 0.0015 + 0.1801 | 0.239 (0.250) | 0.039, 0.003 |
| b | nut_arm_1 | nut | -1.019 | 60 (SHS 100x6.0, 0.40) | W6x9 | 0.561 + 0.167 | 0.0015 + 0.1801 | 0.239 (0.250) | 0.039, 0.003 |
| b | module_arm_b | module | +0.160 | 780 (SHS 600x20.0, 0.90) | W14x26 | 0.071 + 0.351 | 0.0957 + 0.1045 | 0.548 (0.550) | 0.008, 0.051 |
| b | rivet_arm_0b | rivet | -0.740 | 130 (SHS 250x10.0, 0.55) | W12x19 | 0.006 + 0.069 | 0.0088 + 0.0187 | 0.050 (0.050) | 0.000, 0.009 |
| b | rivet_arm_1b | rivet | -0.740 | 130 (SHS 250x10.0, 0.55) | W12x19 | 0.006 + 0.069 | 0.0088 + 0.0187 | 0.050 (0.050) | 0.000, 0.009 |

**Each skid, item by item** (members by `skid.py`; fittings 325's, ours):

<!-- mass -->
| Item | Skid a kg | Skid b kg |
|---|---|---|
| runners W14x26, 2 x 6.058 m | 468.8 | 468.8 |
| end headers W12x26, 2 x 2.438 m | 188.7 | 188.7 |
| cross members under arms W14x26, 2 x 2.438 m | 188.7 | 188.7 |
| cross members under arms W12x19, 4 x 2.438 m | 275.7 | 275.7 |
| cross members under arms W8x10, 4 x 2.438 m | 145.1 | - |
| grating supports W6x9, 1 x 2.438 m | 32.7 | - |
| stiffeners, cap plates, welds (5 % of members) | 65.0 | 62.6 |
| walkway grating aluminium 19-4 swaged 1-1/4 x 3/16 in, 12.7 m2 | 199.2 | - |
| winch/tow padeyes, both ends of each runner (89 kN winch line, x2), 4 | 60.0 | 60.0 |
| runner nose plates (sled ends, 30 deg), 4 | 48.0 | 48.0 |
| levelling screw jacks: M42 screw, welded nut block, 300 mm foot, 6 | 120.0 | 120.0 |
| push-screw lugs for trimming (M36 screw against a stop), 4 | 32.0 | 32.0 |
| transport tie-down rings, 8 | 24.0 | 24.0 |
| edge angle L3x3x1/4, both long sides, 2 | 88.3 | 88.3 |
| cross members under arms W6x9, 4 x 2.438 m | - | 130.6 |
| walkway grating aluminium 19-4 swaged 1-1/4 x 3/16 in, 13.0 m2 | - | 203.6 |
| **skid total** | **1936.1** | **1891.1** |
| pedestals | 1380 | 1160 |
| **skid + pedestals** | **3316.1** | **3051.1** |

**Against the scored rows** (J's skid and 321's pedestals, rows.csv at f9056df):

<!-- saving -->
| Item | Rows before, a / b kg | This skid, a / b kg | Change kg |
|---|---|---|---|
| runners | 468.8 / 468.8 | 468.8 / 468.8 | -0.0 |
| cross members under arms | 1618.2 / 1349.7 | 609.5 / 595.0 | -1763.4 |
| end headers | 188.7 / 188.7 | 188.7 / 188.7 | -0.1 |
| grating supports | 0.0 / 0.0 | 32.7 / 0.0 | +32.7 |
| stiffeners | 113.8 / 100.4 | 65.0 / 62.6 | -86.6 |
| walkway grating | 442.9 / 452.7 | 199.2 / 203.6 | -492.8 |
| fittings and edge angles | 372.3 / 372.3 | 372.3 / 372.3 | +0.1 |
| pedestals | 1430 / 1130 | 1380 / 1160 | -20 |
| **skids + pedestals** | **8697.3** | **6367.2** | **-2330.1** |

<!-- grating -->
Aluminium grating bar at 1.2 m under 100 psf: 4.4 mm, 32 MPa.

## R4 (344): trucks and height

Run 321's road figures (Landoll 440-53' 19,610 lb published; tractor 8,000 kg ours); one truck
carries both skids when the pair is ≤ 19,392 kg and each loaded skid ≤ 9,696 kg (325). C6 on
paper: 326's figures with this run's two changes that apply without its plans (its KR 210's
members at R1's allowable; the aluminium grating); its other arms' members are left as 326 has
them, so it is high.

<!-- c6 -->
C6 on paper: the KR 210's members 2 pairs W14x48 -> 1 pairs W12x26 (-533.3 kg), grating -255.6 kg a skid.

<!-- road -->
| Case | kg | gross lb | vs 80,000 lb | each loaded skid ≤ 9696 kg |
|---|---|---|---|---|
| rover_cell_line_k, rows before: a 8919.0 + b 8059.5 on one Landoll 440-53' | 16978.5 | 74678 | -5322 | yes |
| rover_cell_line_k, this skid: a 7600.4 + b 7048.0 on one Landoll 440-53' | 14648.4 | 69541 | -10459 | yes |
| 326's C6 (paper): a 7215.0 + b 3744.0 on one Landoll 440-53' | 10959.0 | 61407 | -18593 | yes |
| 326's C6 with this skid's changes (paper): a 6426.0 + b 3488.4 on one Landoll 440-53' | 9914.4 | 59105 | -20895 | yes |

## Run 325's study (line J, f2ddc8d)

Sections of run 325 kept as it wrote them, on line J with its rule. Its generated tables (the
skid's runner, arms, mass, pad, mounting cost and road tables, J's skid a 3,204.6 / b 2,932.6
kg) are at f2ddc8d; `skid.py --rule325 --layout rover_cell_line_j` re-runs that rule close to
them (loads from the rows, pedestals from 321's sections, runners no shallower than the members).

R3's offsets (about 4 min for the grid and edges, 90 s for the corners, at 4 cores):

    git apply docs/rover-cell-skids/rack_pose.patch          # a probe only: moves b's rack members
    bazel build --config=agent //layout:check_layout
    mkdir -p /tmp/probe && cp -rL bazel-bin/layout/check_layout bazel-bin/layout/check_layout.runfiles /tmp/probe/
    git apply -R docs/rover-cell-skids/rack_pose.patch
    P="--checker /tmp/probe/check_layout --runfiles /tmp/probe/check_layout.runfiles/_main"
    python3 -I docs/rover-cell-skids/offsets.py $P --edges   # the grid, then each way's first failing offset
    python3 -I docs/rover-cell-skids/offsets.py $P --corners --window 100,50,20,0.25

`offsets.py` writes copies of J with every rack-"b" arm, item and the pallet dock beside b moved
rigidly about the centre of b's deck top, and runs `check_layout --checks reach,clearance,approach`
on each. The checker places the racks' members from the lane width and reads no pose for them, so
the patch (`SBA_B_POSE`) moves b's deck and rails with it; without it, height and tilt rows of b's
arms against their own rack are wrong (they are flagged). The lane row is computed as
`layout/layout_rover_rows.cc` does, with b's inner side where it stands.
### 325 R1: practice, sourced

| Topic | What practice says | Source |
|---|---|---|
| Skids on tilt-deck trailers | Landoll's kicker-roller package lets a skid be winched on at a 6° load angle; hydraulic rollers stored below the deck rise 2½ in; on a 102 in trailer the rollers span 53 to 83 in (15 in wide), 8 rollers (front 4 / rear 4), 10,000 lb each; **6 skid alignment receivers and pins** | [Landoll 400 Kicker Roller](https://landoll.com/wp-content/uploads/2023/10/Printable-400-KickerRoller-Landoll-Trailers-0223.pdf), [CCJ on the 455](https://www.ccjdigital.com/business/product/14926214/landoll-trailer-now-available-with-hydraulic-kicker-roller) |
| Landoll 440 | 80,000 lb frame, 6.5° load angle, 37 in deck, 102 in wide, 16,820-19,610 lb | run 321 (Landoll 440/455 brochure) |
| Runners and frame | Inner runners carry the load; outrigger runners give width and hold-downs; no splices in runners, headers or cross beams; headers perpendicular to runners, not beyond them | [TM 38-260 skid spec](https://miscpartsmanuals2.tpub.com/TM-38-260/TM-38-2600155.htm) |
| Design basis | Skids to ABS/API/AISC; stiffness and vibration are design concerns; the foundation (concrete, gravel, steel, piles) changes the skid's dynamic stiffness | [Wood, skid design](https://vdn.woodplc.com/services/skid-design-and-analysis) |
| Member sizes | A welded I-beam skid with cross-stiffening is often enough for low-power machines, even on a gravel pad; a project skid spec caps deflection at L/300 (weak provenance); no published sizing table for ~10 t was found, so sizes here are computed (R4) | [Turbomachinery](https://www.turbomachinerymag.com/myth-busters-a-good-foundation-is-hard-to-build/), [skid spec (scribd)](https://www.scribd.com/document/444500536/B15-ECU-20-SP-009-0) |
| Robots on frames | KUKA: on a steel structure "the substructure [must be] able to withstand safely the forces occurring during operation"; fixed by hexagon bolts with conical washers and locating pins to a dimensioned drawing; KUKA's own KS pedestals are FEM-checked | [KUKA KR QUANTEC extra spec, machine frame mounting](https://manualslib.com/manual/2060660/Kuka-Kr-Quantec-Extra.html?page=105), [KUKA KS pedestal](https://www.kuka.com/en-hu/products/production-systems/standard-products-for-automation/ks-robot-pedestal) |
| How stiff | A stand that is not stiff enough deflects so the arm misses its path; resonance ≥ 45 Hz; loads × 2.5 (Universal Robots; KUKA publishes no figure we found). KUKA's base loads: KR 210 (R3300-2 K) Fv 25.7 kN, Fh 19.9 kN, Mk 44.3 kN m | [UR, dimensioning the stand](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/guide-inst_man_g-series/dimension_stand.htm); run 321 |
| Levelling on a pad | Gravel base ≥ 3 in, compacted and level, set checked with a level, material placed under the base as needed, anchoring advised; levelling bolts through the skid into isolators; shims at every mount to 0-0.015 in; bolt the skid to a base of sufficient mass and stiffness | [Powermate](https://www.manualsdir.com/manuals/171721/powermate-pm401211.html?page=8), [Multiquip](https://caraudio.manualsonline.com/manuals/mfg/multiquip/mqp40iz.html?p=35), [TM 9-6115-604-34](https://dieselgenerators.tpub.com/TM-9-6115-604-34/css/TM-9-6115-604-34_88.htm), [GE H301](https://Manualslib.com/manual/1978453/Ge-H301-Series.html?page=50) |
| Pad grade | Subgrade ±½ in from grade; base course ≤ ½ in under a 10 ft straightedge | [NCDOT 500](https://connect.ncdot.gov/resources/Specifications/2006%20Specifications%20Books/05.%20Subgrade,%20Bases,%20and%20Shoulders.pdf), [FHWA FP-14 301](https://highways.fhwa.dot.gov/federal-lands/specs/wfl-los/fp-14-library/301fp14.docx), [CDOT 304](https://codot.gov/business/designsupport/cdot-construction-specifications/2023-construction-specifications/2023-specs-book/2023-division-300) |

**Runners and shims vs jacks.** Practice levels a skid on shims under its bearing members (or
grout), with levelling bolts to set it; jacks set the level, shims carry the load. The figures
below agree: on six 0.3 m jack feet alone a gravel pad lets the whole skid rock 1.1 mrad under the
KR 210's Mk, on its runners' flanges 0.39 mrad (subgrade modulus 100 MN/m³, ours; 50-200
plausible). So: level on jacks, then shim under the runners every ≤ 1 m, then back the jacks off.

### 325 R2: placement tolerance

No maker or code publishes what a winch-off achieves; the figures marked *ours* are reasoning.

| Method | Equipment | What it achieves | Time | Risk | Basis |
|---|---|---|---|---|---|
| Winch-off from a tilt deck | the trailer, its winch; a spotter | across ±100-150 mm (where the driver stops; the skid is pinned square on the deck by the alignment receivers), along ±150 mm (where the winch stops), heading ±1° (the trailer's heading), level = the pad (±13 mm grade: up to ~0.3° over 2.4 m) | 20-40 min a skid | low; the tail touches first, 0.11 g on the tilt (run 321) | ours; pad grade published |
| Toe jacks / push jacks | 10-20 t toe jacks (Enerpac SOH236: 20 t, 157 mm stroke) and a reaction point | mm-order positioning (Konno); needs something to push against on a gravel pad | 15-30 min | load slip; jacks on gravel | [Konno](https://directindustry.com/prod/konno-corporation/product-4600882-2714986.html), [Enerpac](https://www.enerpac.com/en-us/toe-jacks/machine-lift/SOH236) |
| Push-pull skidding | skid track + cylinders (Enerpac LHS: 25 t push, 11 t pull, < 5 % friction) | precise, but brings track and power pack: built for heavier loads | 1-2 h | low | [Enerpac LHS4-2](https://blog.enerpac.com/lhs4-2-the-next-generation-low-height-skidding-system/) |
| Jacking screws against pad anchors / stops | 4 M36 push screws in lugs on the runner ends; 2 posts | ±2-3 mm, ±0.05° (one screw turn = 4 mm) | 30-60 min | low; posts must take ~30 kN | ours |
| Surveyed stops or guides on the pad | posts driven by the site's GPS pile driver (~1 in, Trimble customer), or set by total station (1" angle: 0.03 mm at 6 m) and bolted plates | ±25 mm as driven; ±3 mm with adjustable plates surveyed after driving | 1-2 h, once a site | low; stops stay on site (0 kg in transit) | [Trimble GPS pile driving](https://www.trimble.com/en/resources/construction/customer-story/gps-pile-driving-equipment-for-solar), [Trimble S7](https://cdn.shopify.com/s/files/1/1726/7267/files/TrimbleS7_DataSheet_USL_0619_LRsec.pdf), [total-station pile layout](https://rpls.com/?p=1520814) |
| Tie frame between the skids | two bolted ties across the lane at the ends (~150 kg each, carried) | across and heading to fabrication (±2 mm, ±0.05°); not height or tilt; the rover must cross it | 1 h | rover crossing, tie lost; +300 kg in transit | ours |
| Skid steer / forklift bump | the site's skid steer or telehandler | ±25-50 mm, heading ±0.5°: coarse, by eye | minutes | runner or pad damage; uncontrolled | ours (the owner: skid steers / forklifts on site) |

**What solar sites already have**: GNSS rovers and total stations for layout, GPS-guided pile
drivers, laser levels, skid steers, telehandlers and forklifts (Trimble; the owner's site setup).
A post driven by the pile driver beside the pad is the cheapest stop; a laser level and a tape
check the result.

### 325 R3: what line J tolerates

Platform a and the tube stay; platform b (its 7 arms, 11 items and the pallet dock beside it)
moves. The checker solves its poses in the world, which stands for the calibration the owner
describes (each system knows the others' world positions): what is left to fail is geometry.
Nominal: 706 pose rows pass; the lane row 0.0752 m (limit 0.050).

Pose rows (reach, clearance, approach) failing that pass at nominal, and the lane row:

| Offset of b | −10 mm / −0.25° | −25 / −0.5 | −50 / −1.0 | −100 | +10 / +0.25 | +25 / +0.5 | +50 / +1.0 | +100 |
|---|---|---|---|---|---|---|---|---|
| across (− toward the lane) | pass | pass (lane 0.0502) | **lane 0.0252** | **lane −0.0248** | pass | pass | pass | pass |
| along | pass | pass | pass | pass | pass | pass | pass | pass |
| height (b's deck vs a's) | pass | pass | **2 rows**: `rivet_arm_13` wait pose 0.035 m to the rover body | **3 rows**, 0.024 m | pass | pass | pass | **44 rows**: `module_arm_b`'s held module 0.039 m to `rivet_arm_01` link 3 |
| heading | pass (lane 0.0620) | **lane 0.0488** | **lane 0.0224** | | pass (lane 0.0620) | **lane 0.0488** | **lane 0.0224** | |
| tilt across | pass | pass | pass | | pass | pass | pass | |
| tilt along | pass | pass | pass | | pass | pass | pass | |

First failing offset each way (`--edges`, bisected to 1 mm / 0.01°; pose rows to 300 mm / 3°):

| Offset of b | − way: first failing | Row and why | + way: first failing | Row and why |
|---|---|---|---|---|
| across | −26 mm (lane); pose rows −161 mm | lane: the rover's body (1.40 m turned 1°, ±0.10 m) to b; `rivet_arm_13` wait pose to the rover body (clearance) | +151 mm | `rivet_arm_13`, stage 3 rivet 1/3: not reached (reach) |
| along | −154 mm | `rivet_arm_13` link 3 to `rivet_arm_01` link 3 (clearance) | none to +300 mm | |
| height | −35 mm | `rivet_arm_13` wait pose to the rover body (clearance) | +65 mm | `rivet_arm_03` link 3 to module 2's flange (clearance) |
| heading | ±0.48° (lane); pose rows none to ±3° | b's end corner moves 3.029 m × sin h toward the rover | same | |
| tilt across | −1.11° | `rivet_arm_13` wait pose to the rover body | none to +3° | |
| tilt along | −2.80° | `rivet_arm_11` link 3 to module 3's flange | +1.41° | `rivet_arm_13` wait pose to the rover body |

All offsets at once (`--corners`: the four plan cases — inner side at 0 or the limit at both
ends, or its mid with the heading that puts one end at 0 and the other at the limit — times ±along,
±height, ±tilt across, ±tilt along: 64 runs):

<!-- windows -->
| Window: inner side 0 to +mm at both ends, along ±mm, height ±mm, each tilt ±° | Corners with failing pose rows | First failing row |
|---|---|---|
| 80, 50, 20, 0.25 | 0 of 64 | |
| **100, 50, 20, 0.25 (recommended)** | **0 of 64** | |
| 80, 100, 20, 0.25 | 2 | `rivet_arm_13` link 3 to `rivet_arm_01` link 3, stage 3 rivet 1/3, 0.046 m (along −100 mm with 0.76° heading) |
| 100, 100, 25, 0.25 | 14 | `rivet_arm_13` wait pose to the rover body, 0.046 m (height −25 mm with both tilts) |
| 80, 50, 25, 0.4 | 8 | `rivet_arm_13` wait pose to the rover body, 0.037 m |

### 325 R4: the recommended skid for line J

**Concept** (the owner's, kept): the skid *is* the platform. No flat rack: the runners are the
main members and the deck is a walkway on the frame. Arms bolt to pedestals (run 321's), and
pedestals bolt over cross members framed between the runners. A Landoll-type tilt deck carries
it pinned in its alignment receivers, tilts, and winches it off onto the pad; no crane.

| Part | What | Why |
|---|---|---|
| Runners | 2 × W14x26, 6.058 m, at ±0.86 m from the centre line (1.72 m apart), nosed ends | land on Landoll's kicker rollers (53-83 in on a 102 in trailer); W14 keeps the grating's top at ~0.37 m, today's deck height, so J's arm heights and run 321's pedestals stand; checked below for the winch-off and roller cases |
| Cross members | a pair under each arm's pedestal plate (bolt lines 0.10 m inside the plate), full width so they also carry the grating; 2-3 pairs (a grillage) where one pair is too soft; merged when within 0.10 m | the stiffness target below |
| End headers | W12x26 at both ends | the winch line and pushes |
| Walkway | 19-W-4 1 × 3/16 in bar grating (35.6 kg/m², [Russel Metals](https://www.russelmetals.com/en/product/grating-mesh-and-perforated/bar-grating/)) between pedestal plates, supports ≤ 1.2 m (ours, [load tables at 100 psf](https://www.mcnichols.com/blog/bar-grating-load-tables-explained)); edge angles | the owner's steel walkway |
| Tow / winch points | a padeye at each end of each runner, for an 89 kN (20,000 lb class) winch line × 2 | winch on and off either way |
| Supports in operation | 6 screw jacks (3 a runner, one under each end and one mid; M42 through welded nut blocks, 0.3 m feet) to level; then steel shim packs under the runners every ≤ 1 m and the jacks backed off; under each KR 210, packs under both ends of its cross members | see the pad table: shims under the runners, not jack feet, carry the moments |
| Trimming | 4 push-screw lugs (M36) on the runner ends, pushing against posts | the setup method |

**Runner check** (`skid.py`): the skid's load from run 321 (less platform, skids, generator),
arms + pedestals + rivet feeds at their places, the rest spread; each runner takes its share by
the lever rule. Handling cases × 1.5 (ours): supported at its two ends (bridging the tilt deck's
tail and the ground), on two roller rows 3 m apart, and on one end and a third point. Allowable
0.6 Fy (A992, 207 MPa); deflection on the end supports ≤ L/300.

**Stiffness target per arm** (ours): the skid's share of the base rotation under KUKA's Mk max
is **≤ 0.1 mrad**, as run 321 gave the pedestal another 0.1 mrad: k ≥ Mk / 0.1 mrad, so
**KR 210 443 MN m/rad, KR 20 40.5, KR 10 7.0**. A KR 210's flange at 2.7 m then moves 0.27 mm
for the skid's share at its emergency-stop moment. The pad adds its own rocking (table "pad"):
0.39 mrad for the KR 210 on shimmed runners, so the **pad, not the steel, is the softest link**
under the KR 210; at 0.2 mrad for the steel the skids weigh 2,504 / 2,376 kg (325's `--theta 0.2`, at f2ddc8d).

**Recommended tolerance and setup (X after Y).** The cell tolerates **X: b's inner side 0 to
+100 mm outward of nominal at both ends of the skid (the lane 1.841-1.941 m at each end), along
±50 mm, b's deck within ±20 mm of a's height, each tilt within ±0.25°** (64 corners pass; the
25 mm lane band of the layout stays unused as a margin) **after Y**:

1. Before delivery: grade the pad to ±13 mm (½ in) and compact; mark both skids' corners and
   the lane line with the site's GNSS rover or total station; drive two short posts (the site's
   pile driver) 0.3 m beyond b's outer side near its two ends, as stops for b's push screws.
2. Platform a first: back the tilt deck to a's marks, tilt, winch off (≈ 20-40 min). It is the
   reference: only its level is trimmed.
3. Platform b: winch off to its marks, aiming its inner side at +50 mm outward (lane 1.891 m).
4. Tape the lane at both ends of b. If an end is outside 1.851-1.931 m (the window less 10 mm for
   the tape), trim that end: inward with the push screws against the posts (mm steps), outward
   with a screw strut across the empty lane from a's runner; a skid-steer bump for > 50 mm.
5. Level each skid on its six jacks to ≤ 0.1° (digital level), b's deck to a's within ±10 mm
   (laser level).
6. Pack steel shims under the runners every ≤ 1 m and under each KR 210's cross-member ends;
   back the jacks off; re-check level and lane.
7. Calibrate (the cell's own step): each system learns the others' world positions.

Why this pair: the window is ±50 mm about its centre, or ±0.95° of heading when centred, so a careful
winch-off often lands in it, and the push screws make up the rest without the tie frame's
300 kg in transit or a skidding track. If a later line narrows the window (run 319 moves the
rivet arms), the posts become precise stops (surveyed plates, ±3 mm) at no transit mass.

**What building the layout for a wider tolerance costs.** Today's layout is built for the window
above. The binding arm in every failing corner is `rivet_arm_13` (b, 0.24 m from the skid's
centre line, base 0.65 m): with 100 mm inner side, ±100 mm along and ±25 mm height the corners
fail on its wait pose against the rover body (0.046 m) and its reach. A layout built to take a
raw winch-off (±150 mm, ±1° as reasoned in R2) would need the lane widened by ~130 mm and
b's rivet arms re-placed to reach 300 mm across: a station redesign, not steel; not done here.

### 325 R5: steel cost of an arm's mounting position

Extra skid steel for one arm (its cross members less the grating supports they displace, + 5 %
for stiffeners and welds), at the stiffness target; the pedestal (run 321) is apart. "Over a
runner": the plate centred on the runner (the inner runner's 0.36 m overhang toward the lane
makes this soft for a big plate); "beside a runner": the plate between the runners with one bolt
line on the runner; "mid-width": on the skid's centre line; "at an end": mid-width over the end
header, which is one of its members.

### 325 Readings and assumptions

- "Offset platform b against a": a and the tube stay; b moves rigidly with its arms, items and its
  pallet dock (read as pinned to b's skid: it is set with the skid). The rovers' own error stays in
  the lane row as the layout gives it (±0.10 m, 1°).
- Height and tilt need b's rack members moved too: `rack_pose.patch` is a local probe of the
  checker, never for main (the task forbids changing the checker); item boxes keep their axes
  (a 1.0 m box turned 1° is 9 mm off at a corner).
- Loads per skid are run 321's (line J with eight rivet arms, KR C4 cabinets) less the generator
  (objectives.md: site power). The skid keeps today's 20 ft footprint and 0.37 m deck.
- Unsourced and ours: winch-off accuracy, the 1.5 handling factor, the 0.1 mrad share, the
  subgrade modulus, fittings' masses, the 5 % allowance. W shapes are AISC's
  ([Shapes Database v16.0](https://www.aisc.org/publications/steel-construction-manual-resources/16th-ed-steel-construction-manual/aisc-shapes-database-v16.0/)).
- Hand calculations only (beam elements for cross members and runners; runner torsion, plate
  flexibility and connection slip ignored, which flatters the steel).

### What a quote or a test would settle

A fabricator's drawing and weight of the skid; KUKA's foundation loads for the floor KR 210
R2700-2, KR 20 and KR 10 (run 321's are a sister model's and scaled); the pad's modulus (a plate
load test); a dealer's word on the Landoll's winch and kicker rollers for a 10 t skid; a timed
winch-off to marks.

