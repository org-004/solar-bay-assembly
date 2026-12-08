# Skids for the rover cell: how they are built, delivered and set without a crane (task 325)

Design study for the rover-cell's P0 measure, **total mass in transit**, on line J (v51,
`rover_cell/layouts/rover_cell_line_j.json` at `016337e`), using run 321's mass ledger and base
loads (`docs/rover-cell-mass/` on branch `org/321-find-what-the-whole-cell`, `358765c`). Nothing on
main changes; checker runs use copies of J in a temporary directory; run 319's files are not touched.
**Basis**: *published* (a maker's or a code's figure, linked), *derived* (computed here from
published inputs by a stated rule), *ours* (an estimate with its reasoning).

## Headline

- **The skid is the 20 ft unit** (the owner's concept holds): two W14x26 runners 6.058 m long at
  ±0.86 m from the centre line, so they land on a Landoll kicker-roller package; W12/W14 cross
  members under each arm sized to a stiffness target; W12x26 end headers with winch padeyes;
  1 in bar-grating walkway; six levelling screw jacks; four push-screw lugs. **Skid a 3,205 kg,
  skid b 2,933 kg**, against run 321's 3,890 kg a platform (flat rack + W10 skids + sub-frame):
  **−1,643 kg for the cell**. With run 321's carried generator dropped (site power), line J
  travels at **19,995 kg** (run 321: 23,588).
- **Line J tolerates platform b off its place** (checker pose rows on moved copies, and the
  lane row): across **−25 mm** inward (the lane row, the layout's own 25 mm band) to **+150 mm**
  outward (reach); along −153 / ≥ +300 mm; height **−34 / +64 mm**; heading **±0.47°** (the lane:
  b's end corner moves 3.03 m × sin h); tilt across −1.1 / ≥ +3°, along −2.8 / +1.4°. All at
  once, the window **"b's inner side 0 to +100 mm outward of nominal at both ends, along ±50 mm,
  height ±20 mm, tilts ±0.25°"** passes every pose row at all 64 corners. The binding arm is
  `rivet_arm_13` (b, x 1.9, base 0.65 m) in every failing corner.
- **Recommendation: the cell tolerates that window after this setup**: winch-off onto a pad
  graded to ±13 mm, between two surveyed marks; measure the lane at both ends of the skid with a
  tape; trim with the skid's push screws against two short posts the site's GPS pile driver sets
  (or a skid-steer bump when within 25 mm); level on the six jacks to ≤ 0.1°; pack steel shims
  under the runners and back the jacks off; then calibrate. No tie frame (300 kg carried for
  what stops and screws do), no crane.
- **Mounting cost**: an arm's extra steel depends on where it stands: a KR 210 needs 328 kg of
  cross members beside a runner and 861 kg mid-width (where both of J's stand today); a low
  KR 20 110 kg over or beside a runner and 617 kg mid-width (table R5).
- **Trucks**: both of J's skids on one Landoll 440-53' weigh 81,328 lb gross, **1,328 lb over**
  80,000: one truck needs ≤ 9,696 kg a skid with its load (the pair −603 kg). Run 319's four
  rivet arms (about −3,000 kg by run 321's R4) would make it one truck.

## Run it

    python3 -I docs/rover-cell-skids/skid.py                 # skid mass, mounting cost, trucks (R4-R6)
    python3 -I docs/rover-cell-skids/skid.py --check docs/rover-cell-skids/README.md
    python3 -I docs/rover-cell-skids/skid.py --theta 0.2     # the skid's share at 0.2 mrad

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

## R1: practice, sourced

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

## R2: placement tolerance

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

## R3: what line J tolerates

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

## R4: the recommended skid for line J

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
under the KR 210; at 0.2 mrad for the steel the skids weigh 2,504 / 2,376 kg (`--theta 0.2`).

<!-- runner -->
| Skid | Load kg (321, no generator) | of it on arms, pedestals, feeders | Runner | Worst stress MPa (x1.5) | Case | Deflection mm (ends, L/300 = 20.2) |
|---|---|---|---|---|---|---|
| a | 7212.5 | 5367.0 | W14x26 (38.7 kg/m, d 353 mm) | 79 of 207 | ends | 5.8 |
| b | 6645.1 | 4687.0 | W14x26 (38.7 kg/m, d 353 mm) | 82 of 207 | ends | 5.6 |

<!-- arms -->
| Skid | Arm | Model | x from centre line m (+ away from lane) | y m | Pedestal plate m | Mk kN m | Members (a pair unless said) | Rotation mrad |
|---|---|---|---|---|---|---|---|---|
| a | rail_arm_0 | kr20_r1810_2 | -0.839 | +0.856 | 0.65 | 4.05 | W12x19 | 0.088 |
| a | rail_arm_1 | kr20_r1810_2 | -0.839 | +2.000 | 0.65 | 4.05 | W12x19 | 0.088 |
| a | module_arm_a | kr210_r2700_2 | +0.160 | -2.004 | 0.85 | 44.30 | 2 pairs W14x61 | 0.086 |
| a | rivet_arm_00 | kr20_r1810_2 | -0.639 | -1.050 | 0.44 | 4.05 | W12x22 | 0.093 |
| a | rivet_arm_02 | kr20_r1810_2 | -0.539 | -0.312 | 0.44 | 4.05 | W14x30 | 0.096 |
| a | rivet_arm_10 | kr20_r1810_2 | -0.919 | -2.600 | 0.44 | 4.05 | W12x22 | 0.090 |
| a | rivet_arm_12 | kr20_r1810_2 | -0.899 | -1.820 | 0.44 | 4.05 | W12x22 | 0.087 |
| b | nut_arm_0 | kr10_r1100_2 | -1.019 | +0.856 | 0.48 | 0.70 | W8x10 | 0.091 |
| b | nut_arm_1 | kr10_r1100_2 | -1.019 | +2.000 | 0.48 | 0.70 | W8x10 | 0.091 |
| b | module_arm_b | kr210_r2700_2 | +0.160 | -0.860 | 0.85 | 44.30 | 2 pairs W14x61 | 0.086 |
| b | rivet_arm_01 | kr20_r1810_2 | -0.899 | -1.050 | 0.44 | 4.05 | W12x22 | 0.087 |
| b | rivet_arm_03 | kr20_r1810_2 | -0.919 | -0.312 | 0.44 | 4.05 | W12x22 | 0.090 |
| b | rivet_arm_11 | kr20_r1810_2 | -0.740 | -2.552 | 0.44 | 4.05 | W12x19 | 0.077 |
| b | rivet_arm_13 | kr20_r1810_2 | -0.240 | -2.100 | 0.55 | 4.05 | 2 pairs W14x22 | 0.089 |

**Mass of each skid, item by item** (members by `skid.py`; fittings ours):

<!-- mass -->
| Item | Skid a kg | Skid b kg |
|---|---|---|
| runners W14x26, 2 x 6.058 m | 468.8 | 468.8 |
| cross members under arms W12x19, 4 x 2.438 m | 275.7 | - |
| cross members under arms W12x22, 3 x 2.438 m | 239.5 | - |
| end headers W12x26, 2 x 2.438 m | 188.7 | 188.7 |
| cross members under arms W14x30, 2 x 2.438 m | 217.7 | - |
| cross members under arms W14x61, 4 x 2.438 m | 885.3 | 885.3 |
| stiffeners, cap plates, welds (5 % of members) | 113.8 | 100.4 |
| walkway grating 19-W-4 1 x 3/16 in, 12.4 m2 | 442.9 | - |
| winch/tow padeyes, both ends of each runner (89 kN winch line, x2), 4 | 60.0 | 60.0 |
| runner nose plates (sled ends, 30 deg), 4 | 48.0 | 48.0 |
| levelling screw jacks: M42 screw, welded nut block, 300 mm foot, 6 | 120.0 | 120.0 |
| push-screw lugs for trimming (M36 screw against a stop), 4 | 32.0 | 32.0 |
| transport tie-down rings, 8 | 24.0 | 24.0 |
| edge angle L3x3x1/4, both long sides, 2 | 88.3 | 88.3 |
| cross members under arms W12x22, 1 x 2.438 m | - | 79.8 |
| cross members under arms W14x22, 3 x 2.438 m | - | 239.5 |
| cross members under arms W8x10, 4 x 2.438 m | - | 145.1 |
| walkway grating 19-W-4 1 x 3/16 in, 12.7 m2 | - | 452.7 |
| **skid total** | **3204.6** | **2932.6** |
| run 321: flat rack 2,890 + W10x33 skids 750 + sub-frame 250 | 3890.0 | 3890.0 |
| **change a skid** | **-685.4** | **-957.4** |

<!-- pad -->
| Arm | Mk kN m | Skid on its runners' flanges, mrad | Skid on six jack feet only, mrad |
|---|---|---|---|
| kr210_r2700_2 | 44.30 | 0.387 | 1.109 |
| kr20_r1810_2 | 4.05 | 0.035 | 0.101 |
| kr10_r1100_2 | 0.70 | 0.006 | 0.017 |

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

## R5: steel cost of an arm's mounting position

Extra skid steel for one arm (its cross members less the grating supports they displace, + 5 %
for stiffeners and welds), at the stiffness target; the pedestal (run 321) is apart. "Over a
runner": the plate centred on the runner (the inner runner's 0.36 m overhang toward the lane
makes this soft for a big plate); "beside a runner": the plate between the runners with one bolt
line on the runner; "mid-width": on the skid's centre line; "at an end": mid-width over the end
header, which is one of its members.

<!-- cost -->
| Arm (base z) | Mk kN m | Pedestal kg (321) | Over a runner: members, extra kg | Beside a runner (bolt line on it) | Mid-width | At an end (mid-width) |
|---|---|---|---|---|---|---|
| kr210_r2700_2 (1.20) | 44.30 | 730 | 2 pairs W14x61, 861 | 2 pairs W14x26, 328 | 2 pairs W14x61, 861 | 2 pairs W14x61, 796 |
| kr20_r1810_2 (1.10) | 4.05 | 225 | W12x19, 110 | W12x14, 72 | W14x30, 194 | W14x30, 130 |
| kr20_r1810_2 (0.65) | 4.05 | 145 | W12x19, 110 | W12x14, 72 | W14x48, 331 | W14x48, 267 |
| kr20_r1810_2 (0.45) | 4.05 | 125 | W12x19, 110 | W10x19, 110 | 3 pairs W14x30, 617 | 3 pairs W14x30, 552 |
| kr10_r1100_2 (0.85) | 0.70 | 75 | W8x10, 42 | W6x9, 34 | W12x19, 110 | W12x19, 72 |

As a rule for the lightest-stations study: **stand an arm with one bolt line on a runner**. At
mid-width the KR 210 costs 861 kg and a low KR 20 617 kg (the small plate's bolt lines bend the
1.72 m cross member near its middle); beside a runner 328 and 110 kg. J's two KR 210s stand at
+0.16 m from the centre line: moving each to the outer runner (+0.485 m) saves ~530 kg of skid
steel, if their reach holds (unchecked).

## R6: trucks against mass

Run 321's road figures (Landoll 440-53' 19,610 lb published; tractor 8,000 kg ours), with the new
skids and the generator off:

<!-- road -->
| Case | kg | lb | vs 80,000 lb |
|---|---|---|---|
| skid a + its load on a Landoll 440-53' | 10417 (gross 27312) | 60213 | -19787 |
| skid b + its load on a Landoll 440-53' | 9578 (gross 26473) | 58362 | -21638 |
| both skids on a Landoll 440-53' | 19995 (gross 36890) | 81328 | +1328 |
| one truck for both: the pair at most | 19392 (9696 a skid with its load) | | |

Both skids fit one 53 ft deck by length (2 × 6.058 m on the 13.16 m tilting deck) and its roller
capacity (8 × 10,000 lb), but not by gross weight: **1,328 lb over**. One truck needs the pair at
≤ 19,392 kg, ≤ 9,696 kg a skid with its load. Axle groups were not checked. **Width**: the legal
102 in (2.591 m) leaves 153 mm beyond today's 2.438 m: a skid 2.59 m wide would give 76 mm more
walkway each side at ~+20 kg (grating, longer members), and the trailer's rollers would still
take the runners.

## Readings and assumptions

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

## What a quote or a test would settle

A fabricator's drawing and weight of the skid; KUKA's foundation loads for the floor KR 210
R2700-2, KR 20 and KR 10 (run 321's are a sister model's and scaled); the pad's modulus (a plate
load test); a dealer's word on the Landoll's winch and kicker rollers for a 10 t skid; a timed
winch-off to marks.
