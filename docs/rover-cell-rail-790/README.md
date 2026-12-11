# The module rail for the clipped rivet joint at the 790 mm span (task 287)

## Verdict (R6)

**The higher rating (+2,800/−2,400 Pa, holes at the 790 mm span) is reachable on paper with a
rail the line can handle.** The rail is today's hat (top 100, 80 deep, feet 10, top 124 above
the axis), lengthened to **850 mm (today 460)** and thickened to **2.5 mm S350GD+Z275 (today
2.0)**, with a 2.5 mm curved **saddle plate** under the webs that closes the section over the
tube and carries the tab. It weighs **5.12 kg with its strap (today 2.35 kg, ×2.18)** [D]: a
KR 20 carries it with a 10 kg gripper at **15.1 of 20 kg (76 %)** [D].

- Every strength check passes at the test load (1.5 × design) against yield with γM0 = 1.00
  (connections fu/γM2, 1.25). **The binding strength check is the rail top's local bending
  under a clip in downforce: margin 1.62** [D]. The rail's bending at the saddle has 3.00 [D].
- **Tightest margins overall:** the strap's clamp keeps the rail seated against the net uplift
  with **1.30** (8.4 kN against 6.48 kN; if exceeded the rail lifts and the strap carries the
  load, strength margin 1.65) [D]; the **grip at worst-case tolerances is 7.63 mm in
  ABP-4U8-M6's 7.8 mm: 0.17 mm** [D]; then the top under a clip, 1.62 [D].
- If +2,800 Pa were read as the design load (×1.5 = 4,200 Pa), the least downforce margin is
  1.08 [D]: it still passes.
- **What the line pays:** rails 2.18× heavier and 1.85× longer (sweep radius 428 mm, today
  235) [D]; **neighbouring rails must be placed within 2.8 mm along the tube (today 7.3)** [D],
  because the rivet's 13.0 mm head [P] cannot bridge today's 13 mm slots; four clips a module,
  **+2.0 s a module at the module place (283's estimate) [E], ≈ +1.06 s a module on line F
  (10.96 → 12.02 s)** [D]; the rivet heads at the 790 span clear a passing mast by 0.245 m,
  **0.195 m beyond C16 (281's 400 span: 0 mm)** [D]; a bay of 9 goes from 410.3 to 438.3 kg [D].
- **What would settle it:** 283's coupon pull-out test settles the flange. This rail adds two
  tests: (1) a **rail bend test**: three rails strapped on a 1 m tube stub, loaded through
  clips at X = ±395 to 2 × 1,891 N a side down and 2 × 1,621 N a side up, measuring
  deflection (0.63 / 0.52 mm predicted [D]), lift-off at the strap and any yield at the top
  under the clip; (2) in the coupon pulls, use a **rail end with its 7.0 × 9.0 slot 30 mm from
  the end** rather than a flat coupon, so the top's local bending (margin 1.72 under a head) is
  tested with the flange. Then MQT 16 on a module on two rails (283).

Paper only: beam and plate arithmetic in `rail.py` (stdlib); no finite elements (the spec
asks for FE only below 1.2). Nothing in `layout/`, the planner or any registered version
changed; the next layout run adopts the figures under R1 and R4.

```
python3 -I docs/rover-cell-rail-790/rail.py                               # R2's tables, verbatim below
python3 -I docs/rover-cell-rail-790/rail.py --svg docs/rover-cell-rail-790/rail.svg   # the drawing
```

Tags: **[P]** published (source and date read under "Sources"); **[D]** derived (arithmetic
here or in `rail.py`, which prints it); **[E]** estimate, including every dimension chosen in
this design ("ours").

## R1: the rail

| Figure | Value | Tag |
|---|---|---|
| Profile | hat, open side down: top 100, overall depth 80, feet 10 (as today) | E (ours, as `bay/bay_hardware.h`) |
| Top above the tube's axis | 124, unchanged, so module heights and the layout's Z stay | P `bay/bay_hardware.h` `kRailTopHeight` |
| Sheet, material | 2.5 mm S350GD+Z275 (EN 10346), fy 350, fu 420 | E (ours) / P (grade figures, EN 10346 via EN 1993-1-3 table 3.1b) |
| Length | 850 (≥ 840, 283): slot centres at ±395 leave 30 mm (4.3 d) to each end | E (ours); D 425 − 395 |
| Slots, 790 span | 4 of 7.0 (X) × 9.0 (Y) at X = ±395, Y = ±24 | E (ours); Y ±24 D = (1,144 − 1,096)/2 |
| Slots, 400 span | 4 of 7.0 × 9.0 at X = ±200, Y = ±24: one rail for both spans | E (ours) |
| Saddle | webs cut to R65; saddle plate 2.5 mm S350GD, 100 wide, R62.5 inside over X = ±47.8, then 15 mm flat under each foot; joined to the webs' arcs and the feet (projection welds or clinching, then zinc repair) | E (ours); D 47.8 = √(65² − 44²) |
| Tab | 12 (X) × 2.5 (Y) × 6 deep, lanced from the saddle plate into the tube's Ø14 hole | E (ours; size as today) |
| Strap | as today: 40 × 2.5 round the lower half, one M8 8.8 at Z −80, 17.6 N m; pins Ø8 at X = ±66 | P/E parts.md; pin Ø8 and X E |
| Rail mass | 4.67 kg (today's 460 × 2.0 rail 1.90 kg) | D `rail.py` (7,850 kg/m³, developed width × length − cuts − slots + plate) |
| Mass with strap, pins, bolt | **5.12 kg** (today 2.35) | D: 4.67 + (2.35 − 1.90) |

Why a saddle plate: without it the section over the tube is a channel 61.5 deep with no bottom
flange: 305 MPa at X = 0 under downforce (margin 1.15) [D], with the webs' cut edges free in
compression. With the plate it is a box: 97 MPa (3.60) [D], and the tab moves to the plate.
Why 2.5 mm: at 2.0 mm the top's local bending under a clip (P2) falls to 1.62 × (2.0/2.5)² =
1.04 [D], with no room for the yield-line estimate's error.

## R2: strength

Loads at the test load, inner rail (two modules, two fasteners of each on it): uplift
4 × 1,621 N [P/D 282] at X = ±395, held by the strap's pins at X = ±66; downforce
2,800 Pa × 2.701 m² / 4 = 1,891 N a clip [D], entering at the clips (the clip's lower leg lifts
the frame 1.5 mm off the rail elsewhere), reacted at the axis (conservative for the saddle
moment). Shear ≤ 190 N a fastener [P/D 282].

Printed by `rail.py`, verbatim:

R2 strength at the test load (1.5 x design), resistance at fy / gamma_M0 (1.00) or for
connections fu / gamma_M2 (1.25); inner rail, 790 mm span. Margin = resistance / action.

| id | check | action | resistance | unit | margin | basis |
|---|---|---|---|---|---|---|
| B1 | downforce bending, open hat at the box's end, X = +/-47.8 | 117 | 350 | MPa | **3.00** | M = 2 x 1891 N x (395 - abs X) = 1313 N m; effective section at fy |
| B2 | downforce bending, box over the saddle, X = 0 | 97 | 350 | MPa | **3.60** | M = 2 x 1891 N x (395 - abs X) = 1494 N m; effective section at fy |
| B3 | uplift bending, open hat at the strap pins, X = +/-66 | 96 | 350 | MPa | **3.63** | M = 2 x 1,621 N x (395 - 66) = 1067 N m; top effective at fy |
| B4 | uplift bending, box over the saddle, X = 0 | 69 | 350 | MPa | **5.05** | M = 2 x 1,621 N x (395 - 66) = 1067 N m; top effective at fy |
| B5 | downforce bending, net top at the 400 slots | 41 | 350 | MPa | **8.59** | M = 737 N m, two 9 mm slots out of the top |
| L1 | top flange buckling under uplift (k 4) | 55 | 526 | MPa | **9.52** | internal element b/t = 38 |
| L2 | feet buckling under downforce (k 0.43) | 117 | 5101 | MPa | **43.67** | outstand b/t = 4 |
| L3 | saddle plate buckling under downforce (k 4) | 90 | 526 | MPa | **5.84** | plate between the webs, b/t = 38 |
| L4 | web buckling in bending (k 23.9) | 117 | 5040 | MPa | **43.15** | web d/t = 30, psi -1 |
| V1 | web shear, downforce | 10 | 202 | MPa | **20.04** | V = 3782 N on two webs |
| P1 | top plate under a rivet head, uplift | 1621 | 2793 | N | **1.72** | yield lines: 2 m_p w / a, a 23.5, w 60.0, m_p 547 N mm/mm |
| P2 | top plate under a clip, downforce | 1891 | 3072 | N | **1.62** | as P1 with the clip's 25 mm, w 66.0 |
| S1 | strap gross section (preload + a side's uplift) | 14242 | 35000 | N | **2.46** | 11.0 kN + 3,242 N on 40 x 2.5 |
| S2 | strap net section at the bolt hole | 14242 | 23436 | N | **1.65** | 0.9 fu A_net / gamma_M2 |
| S3 | strap pin bearing in the rail web | 7442 | 14000 | N | **1.88** | EN 1993-1-3 table 8.4, d 8 (E), e1 20 |
| S4 | rail stays seated: strap clamp against net uplift | 6484 | 8400 | N | **1.30** | 2 x 4.2 kN clamp (265) vs 4 x 1,621 N; no factor |
| T1 | tab shear (rotation, no friction) | 61 | 202 | MPa | **3.32** | 94 N m -> 1520 N at r 62; the 10 mm tab since task 489 (12 mm: 51 MPa, 3.99) |
| T2 | tab bearing on the tube's hole edge | 203 | 435 | MPa | **2.15** | on 2.5 x 3.0 wall; 1.5 fy (EN 1993-1-8 table 3.10) |
| R1 | rivet tension | 1621 | 5693 | N | **3.51** | ABP-4U8 min 1,600 lbf / gamma_M2 |

```
Tightest: S4 1.30 (the rail stays seated; not strength). Binding strength check: P2 1.62; next S2 1.65, P1 1.72.
If +2,800 Pa were the design load (x1.5 = 4,200 Pa): least downforce margin 1.08.

Deflection at X = 395 relative to the centre (gross section, rail alone):
  downforce 0.63 mm, uplift 0.52 mm; L/150 of the 395 mm arm = 2.63 mm

Sections (gross): open hat A 688 mm2, I 568398 mm4, centroid Z 94.6; box at X 0 A 782, I 510536, Z 93.2
Top at fy: lambda_p 0.816, rho 0.895; box ends at |X| = 47.8

Grip: 790 stack 7.2 (tolerances 6.81 .. 7.63) in ABP-4U8-M6 5.8-7.8: margin 0.17 to the top
      400 bare 4.2 in ABP-4U8-M4 3.8-5.8; head 13.0 over slot 7.0 x 9.0: side overlap 2.80
      play along the tube: rail slot +/-1.20, frame slot +/-0.20 -> +/-1.40 a joint

Mass: today's rail sheet 1.90 kg (+ strap, pins, bolt 0.45 = 2.35); new rail 4.67 kg,
      with strap 5.12 kg; clip 10.1 g (40 g a module, 0.36 kg a bay of 9)
      KR 20: 5.12 + 10.0 kg gripper (E, 237) = 15.12 of 20 kg (76 %)
      bay of 9: 410.3 -> 438.3 kg

Line: rail sweep radius 428 (today 235); two rail places 1,144 apart leave 288 mm
      rivet units at 790: beams to X = +/-0.365 m, mast face 0.120: gap 0.245 m, C16 margin 0.195 m (281 at 400: 0.000)
```

Deflection at X = 395 relative to the centre, rail alone: **0.63 mm down, 0.52 mm up** [D]
(moment-area over the varying section), against 2.63 mm (L/150 of the arm, a limit we chose
[E]). Lateral-torsional buckling is not checked: a 0.35 m arm whose top is held by the frames
through the clips and rivets [E]. Rotation (T1, T2) is carried by the strap's friction; the tab
alone holds 94 N m (4 × 190 N at the module plane, 124 mm up) only if friction is lost.

The outer (end) rail carries one module: half of every action above. The 400 mm span on the
same rail (±1,800 Pa, 1,216 N a fastener [P/D 282] at X = ±200) moves every bending action
down by at least (1,216 × 195)/(1,891 × 347) = 0.36× [D].

## Grip, holes and play

| Figure | Value | Tag |
|---|---|---|
| Stack at 790 | rail 2.5 + clip 1.5 + flange 1.7 + clip 1.5 = **7.2** in ABP-4U8-M6, 5.8-7.8 | D; P grip (Howmet) |
| Stack with tolerances | 6.81 to 7.63 (sheet ±0.17 [E, EN 10143 class], zinc 0.04, clip ±0.06, flange ±0.10 [E]) | D |
| -M7 | 6.8-8.8 [P]: the stack's low end (6.81) sits 0.01 inside it; -M6 is the length | D |
| Stack at 400, bare (282's joint) | 2.5 + 1.7 = 4.2 in ABP-4U8-M4, 3.8-5.8 | D; P |
| Rivet | ABP-4U8: body ≤ 6.60, hole 6.63-6.91, head 13.0 nominal, head 3.3 high, tension ≥ 1,600 lbf (7.12 kN), 400-series stainless; "for oversized, misaligned or slotted holes" | P Howmet |
| Head over the rail's slot | 7.0 × 9.0 slot: the head overlaps its long sides by 2.80 [D]; bearing 1,621 N on ≈72 mm² ≈ 23 MPa [D] | D |
| Play along the tube a joint | rail slot ±1.20 + frame slot (7.0) ±0.20 = ±1.40 → neighbouring rails within **2.8 mm** along the tube (today's pins: 7.3) | D; P program page |
| Play across the tube | rail ±0.20 + frame slot (10) ±1.70 = ±1.90 (today ±2.20) | D |

Today's 7.1 × 13 rail slots do not work with this rivet: its 13.0 mm head [P] would not bear
on a 13 mm slot. A head of ≥ 17 mm (13 + 2 × 2 mm bearing [E]) would restore 13 mm slots and
today's 7.3 mm; Howmet publishes no larger protruding head for the ¼ in Auto-Bulb [P].

## R3: the clip

| Figure | Value | Tag |
|---|---|---|
| Material, thickness | 1.4310 (301) spring-temper stainless strip (EN 10151), 1.5 | E (ours); 1.5 from 283 |
| Shape | **U** round the frame's bottom-flange lip, legs 17 deep (lip edge to 8 mm past the hole centre, which is 9 mm from the lip: (1,134 − 1,096)/2 = 19 from the frame's outer edge, flange 28) [D], 25 wide along X | E (ours) |
| Holes | lower leg 7.0 × 10 slot (as the frame's); upper leg 7.0 (Y) × 9.0 (X) slot, so the clip may sit ±1.2 along X | E (ours) |
| Mass | 10.1 g; 40 g a module; 0.36 kg a bay of 9 | D `rail.py` |
| Where on the module | on each long frame's lip at X = ±395 from the module's centre, the four 790 mm slots | D |
| Retention while lifted and turned | legs pre-closed to a 1.2 mm gap on the 1.7 flange: each leg (cantilever 17, 25 × 1.5) deflects 0.25 at k = 3EI/L³ ≈ 829 N/mm → ≈ 207 N grip a face; μ 0.2 [E] on two faces ≈ 83 N against ≈ 0.3 N inertia of 10 g at 30 m/s² [E]; plus one lanced barb on the lower leg biting the flange's underside (as a U-type speed nut) | D/E |
| Bight | stops the clip on the lip edge; the lower leg (1.5) props the frame 1.5 mm above the rail except at the clips | D |

Where it is put on (seconds and parts):

| Where | Seconds | Parts | Verdict |
|---|---|---|---|
| At the pallet | — | — | not reachable: modules stand on edge, 36 packed (parts.md [P]); the lips face the neighbour or the pallet [E] |
| A presenter beside each module place | ≈ 2.5 s a clip off-station (283 [E]): 10 s a module, off the line's path only if something other than the KR 210 loads the presenter; if the KR 210 puts down and picks up, its 18.72 s cycle grows | 2 presenters, 2 clip pushers with feeders | if 281's presenter lever is taken |
| **The rivet heads** (a pusher and feeder beside each head; the KR 210 holds the module ≈ 25 mm [E] above the rails while the pushers slide the clips onto the lips from inside the frame, then lowers it) | **+2.0 s a module at the place** (283 [E]) → **≈ +1.06 s a module over the mix on line F** (2.0 × 281's 0.53 s a module per second at the place [D]) | 4 pushers + feeders a module place, 8 on line F | **recommended** for the next layout run: no new station |

## R4: what the rail changes in the line

| Figure | Today (460) | This rail (850) | Tag / rests on |
|---|---|---|---|
| Mass with strap | 2.35 kg | 5.12 kg | D |
| KR 20 payload with a 10 kg rail gripper | 12.35 of 20 kg (62 %) | 15.12 of 20 kg (76 %) | P 20 kg (KUKA via `arm/arm_catalog.h`); E gripper 10 kg (237) |
| Rail's inertia about its centre (yaw) | 0.034 kg m² | 0.281 kg m² (×8.4) | D m L²/12; the KR 20's wrist load diagram was not read (question below) |
| Sweep radius (half diagonal, 850 × 100) | 235 | 428 | D |
| Two rail places 1,144 apart, both yawing | 674 clear | 288 clear (C16 50) | D |
| Rail magazine (281's 0.6 × 0.9 m) | fits | rails 850 in 900: needs ≥ 0.95 m [E] | E |
| Rail placement along the tube | rails within 7.3 mm | **within 2.8 mm of their neighbours**: tighter than the tab's ±2.61 [P/D parts.md], so the rail station must set each rail by sensing and hold it while strapped (it already holds from above) | D |
| Rivet heads vs a passing mast (281's sketch: beams end 0.03 inside the heads; mast 0.24 wide, ours) | heads ±0.200: 0.050 gap, 0 mm beyond C16 | heads ±0.395: beams to ±0.365, **0.245 m gap, 0.195 m beyond C16** | D on 281's sketch figures |
| Heads drop out of the hat for an index | 0.14 m (hat 80 + foot 10 + C16 50) | unchanged (hat depth unchanged) | D |
| Heads vs the strap and its ears (X ≈ ±0.07) | 0.1 m (281) | ≈ 0.33 m | D 0.395 − 0.066 |
| Module height | flange on the rail | +1.5 mm at the clips | D |
| Bay of 9 | 410.3 kg | 438.3 kg (+10 × 2.77 + 0.36 clips) | D; the rover's "about 450 kg at the grip" (rover.md) leaves ≈ 12 kg |

## The 1,400 mm span

Not worth a longer rail: the maker gives 1,400 mm the same +2,800/−2,400 Pa as 790 mm [P CS
v3.3, parts.md], while a rail with holes at ±700 would carry (700 − 48)/(395 − 48) ≈ 1.9× the
saddle moment [D] on a 1,450 mm rail, about twice the mass.

## Questions for vendors (not sent)

- Howmet (Auto-Bulb): formed bulb diameter of ABP-4U8-M6 at a 7.2 mm grip; pull-out over a
  1.5 mm stainless plate with a 7 × 9 slot; any large-flange head (≥ 17 mm); whether the
  400-series body meets a module maker's "stainless" hardware text, or a 300-series equivalent
  (283 also named Gesipa G-Bulb A2 6.4).
- KUKA: KR 20 R1810-2 wrist load diagram for 15.1 kg with its centre of mass ≈ 0.1 m from the
  flange and 0.28 kg m² about it (A5/A6 torque and inertia).
- A press shop: an 850 mm hat in 2.5 mm S350GD+Z275 with a projection-welded saddle plate, and
  the zinc repair it needs; thickness tolerance class (EN 10143) they hold.
- Clip maker: 1.4310 U clip, 1.5 mm, legs pre-closed to 1.2 mm with a barb; push-on force on an
  anodized 1.7 mm flange.

## Readings of the task

- "+2,800 Pa downforce at its 1.5 test factor": +2,800 Pa is already the test load (= 1.5 ×
  design), as −2,400 Pa is for the 1,621 N uplift (parts.md). The margin at 4,200 Pa is given too.
- "Against the material's yield with the factor you name": actions at the test load, resistance
  fy/γM0 with γM0 = 1.00 for members, fu/γM2 with γM2 = 1.25 for connections (EN 1993-1-3
  recommended values). A margin ≥ 1.00 passes; the margin against design load is 1.5× each.
- "Strap and tab as today unless the loads say otherwise": the strap is unchanged; the tab keeps
  its size but moves to the saddle plate, which the saddle's bending needed.
- Downforce enters at the clips: the clip's lower leg props the frame 1.5 mm above the rail
  between them, so the frame bears at X = ±395 (as in the maker's bolted test).
- The strap's pins at X = ±66 and Ø8 are ours; the uplift side adds all of its 3,242 N to the
  strap's 11.0 kN preload (an upper bound).

## Sources (read 2026-12-08)

- Howmet Fastening Systems, *Huck Auto-Bulb brochure* (2023),
  https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf: grip ranges
  of ABP-4U8-M2..M16, hole 0.261-0.272 in, A 0.260, B 0.512, C 0.130 in; tension (min) 1,600 lbf,
  shear 2,600 lbf for 400-series stainless ¼ in; "oversized, misaligned, or slotted holes".
- Library pages `parts.md` and `mechanisms-and-fastening.md` (runs 265, 282, 283, 237), the
  program page (rails within 7.3 mm), `rover.md` (450 kg at the grip); `bay/bay_hardware.h`
  (rail top 124, slots, strap); `docs/rover-cell-line-floor/` (281: line F, 0.53 s a module per
  second at the module place, the sketch's heads, beams and mast).
- EN 1993-1-1 (E 210,000, ν 0.3), EN 1993-1-3 (table 3.1b S350GD fyb 350 / fu 420; γM0 1.00,
  γM2 1.25; table 8.4 bearing), EN 1993-1-5 4.4 (effective width), EN 1993-1-8 table 3.10 (pin
  bearing 1.5 fy), EN 1991-1-1 (steel 7,850 kg/m³), EN 10346, EN 10143, EN 10151: values as the
  standards publish them, quoted from their public text and summaries, not re-fetched this run.

## Files

| File | What it is |
|---|---|
| `rail.py` | Inputs with tags, the design, every R2 check, grip, mass and line figures; `--svg` writes the drawing |
| `rail.svg` | Elevation along the rail with the saddle plate and strap pins, plan of the top with slots, frames and clips, section through a joint (R5) |

![The rail](rail.svg)
