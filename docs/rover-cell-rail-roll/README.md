# Rover cell: is a module riveted onto two rails up to 1° apart in roll a fault? (task 427)

Each module's long sides lie on two rails (hat sections running across the tube, 1,144 apart),
and four blind rivets (ABP-4U8-M9) pull its bottom flanges onto the rail tops at the 400 span,
or 790 with clip plates. A rail turns round the tube by its hole's error (424), so a module's two
rails may differ in **roll** (rotation about the tube's axis): each rail top then slopes along its
length, and the module must twist to lie on both. Nextracker's manual asks for a module's two
rails to be "level within 1°" (`bay/sources.md` [S7]); 424 counted that as a fault and it
dominated its count. Tube bow (420) adds up to 0.81° of **yaw** kink between neighbouring rails.
This page finds what is published (R1), what the twist does to the rivets, frame and laminate
(R2), the rule the fault count should use (R3) and the test that would settle it (R4).

    python3 -I docs/rover-cell-rail-roll/roll.py           # every R2 table, under 1 s
    python3 -I docs/rover-cell-rail-roll/roll.py --check   # exit 0: the tables match and the claims hold

Basis words as in `library/parts.md`: **published** (P, read in a public source, linked),
**derived** (D, computed here), **ours** (O, assumed here).

## Findings

1. **A module maker publishes a stricter limit than the tracker maker.** Canadian Solar's current
   installation manual (v3.3, July 2026, section 6.4 "Single-axis tracker") says: "The maximum
   allowable twist angle of the module is 0.5 degree" (the same sentence is in its bifacial manual
   of 2020). Nextracker's 1° is looser than that. The only standard figure is the **twist test of
   1.2°** ("simulates the non-planar mounting of a photovoltaic module"), still in ASTM E1830 and
   in IEC 61215's first edition (1993); IEC 61215:2005 and later have no twist test. Jinko, Trina,
   LONGi and First Solar give no figure: "do not twist the module frame" (Jinko), "must provide a
   flat plane ... must not cause any twist" (First Solar).
2. **Twist does not damage the module at any roll the cell can make.** Modules are soft in
   twist: at 1° of relative roll a rivet needs 15 to 136 N to pull its flange flat (laminate
   unbonded to fully bonded glass-glass, glass-backsheet between), against a design uplift of
   1,621 N a rivet. Glass stays under 4.3 MPa (heat-strengthened glass: 70), cells under 60 µε,
   the frame under 4.5 MPa (6063-T5 yield: 110). The first damage limit is at **4.75°** (cells,
   with our low fracture stress); glass 5.46°, frame 7.59°.
3. **What 1° does do is leave a gap under a rivet before it sets.** The fourth rivet point is
   6.98 mm off the plane of the other three at 1° (400 span; 13.79 at 790). The module's own
   weight (79.5 N a corner) pulls it flat up to **0.59°** in the stiffest case; beyond that a gap
   opens: **2.91 mm at 1°**, against the ABP-4U8-M9's 0.67 mm of grip left above the stack at its
   top tolerance (0.68° uses it up). A bulbing rivet's pull (≥ 1,000 N, ours) would close it, but
   the spec's own reading is that a rivet cannot shim a gap and no maker publishes the ABP-4U8's
   gap take-up: setting a rivet over a gap is unproven.
4. **The 0.81° yaw kink is not a twist.** A sideways bow turns the rails in plan; their tops stay
   in one plane and only the pins' play is used (420: 1.28 of 1.70 with the module fitted to the
   rails' yaw). A sagging bow tilts each rail about its own length: 0.40 mm at the flange's edge,
   inside the grip spare even if never closed.
5. **Rule (R3): count a module as a fault when its two rails differ in roll by more than 0.5°.**
   Basis: Canadian Solar's published 0.5° (a condition of its warranty for that maker's modules,
   and the strictest figure any maker publishes), which our derivation meets independently: up to
   0.59° the module lies flat on all four rivet points under its own weight, so no rivet is set
   over a gap. Relative **yaw** needs no rule of its own: count the pins' play as 420 does.
   With rails held level inside the tab's play (424's P2), the count moves from 0.00 to 0.02
   faults a 1,000 modules on class 2 tubes and from 5.95 to 54.5 on class 1; the 10 mm tab
   424 offered brings class 1 back to 0.42.

## R1: what is published

| Source | What it says | Figure | Basis | Link |
|---|---|---|---|---|
| Canadian Solar, Installation Manual PV Modules v3.3 (EN-Rev IM/GN-EU/3.3, July 2026), §6.4 single-axis tracker | "The maximum allowable twist angle of the module is 0.5 degree. Please contact the tracker manufacturer and Canadian Solar's technical support department for details in regard to specific projects." Also: max deflection at the corners under own weight on a tracker 25 mm; "Do not ... twist the module" | **0.5°**, angle not defined | P | [CS v3.3](https://static.csisolar.com/wp-content/uploads/sites/2/2026/07/31124738/CS_Installation-Manual_PV-Modules_EN-v3.3-EN.pdf) |
| Canadian Solar, Bifacial Module Installation Manual (EN-Rev IM/GN-BM-EN/1.6, May 2020), after its tracker table | "The allowable maximum twist angle of the module is 0.5 degree." | 0.5° | P | [CS bifacial 2020](https://ressupply.com/documents/canadian_solar/Bifacial_Module_Installation_Manual.pdf) |
| JinkoSolar Global Installation Manual (2026-05, A1.8) | "do not twist the module frame"; the installer's design "must take into consideration module's bent/torsion" | none | P | [Jinko](https://www.jinkosolar.com/uploads/%5BFINAL%5D%20JinkoSolar%20Global%20Installation%20Manual_202605_A1.8-EN.pdf) |
| Trina Vertex user manual UM-M-0002; Trina IEC/UL manual 2017 | clamps "must not deform the frame"; no twist or flatness figure | none | P | [Trina Vertex](https://www-cdn.trinasolar.com/wwwstorage/sites/5/UM-M-0002-PP7-Trina-Solar-Vertex-Series-User-Manual_EN.pdf) |
| LONGi installation manual V17; LONGi user manual (DGBG 1.0, 2026) | gap between modules from "deformation of the mounting bracket"; no twist figure | none | P | [LONGi V17](https://static.longi.com/V17_24315d429c.pdf) |
| First Solar Series 2 user guide (EU); Series 6 user guide PD-5-200-06 rev 7 | "All mounting structures must provide a flat plane for the modules to be mounted on, and must not cause any twist or stress"; Series 6: floating mounts isolated from "wave-induced torsion"; no figure | none | P | [FS Series 2](https://firstsolar.com/-/media/First-Solar/Technical-Documents/User-Guides/FS-Series-2-PV-Module-User-Guide-EU.ashx?la=en) |
| Nextracker NX Horizon manual, task H.2 (`bay/sources.md` [S7]) | a module's two rails level within 1° of each other, checked with a digital level; no reason given | 1° | P | `bay/sources.md` [S7] |
| ASTM E1830-15 (2019), Mechanical integrity of PV modules, §1.1.3, §4.2.4 | "A twist test is used to simulate the non-planar mounting of a photovoltaic module by subjecting it to a twist angle of 1.2°"; "one of the fastening points is displaced"; sets no pass level | **1.2°** | P (abstract) | [ASTM E1830](https://store.astm.org/e1830-15.html) |
| IEC 61215 ed. 1 (1993), 10.15 twist test | deformation 1.2° (a secondary summary; the 1993 text was not reachable) | 1.2° | P (secondary) | [UTS summary](https://eif-wiki.feit.uts.edu.au/_media/technical:renewables:iec_61215_61646_en.pdf) |
| IEC 61215:2005 ed. 2, contents | tests 10.1 to 10.18; no twist test (mechanical load 10.16, hail 10.17); today's IEC 61215-2:2021 adds cyclic load, still no twist | none | P (preview) | [IEC 61215:2005 preview](https://cdn.standards.iteh.ai/samples/11866/6d08481470c64ef99ca57b3bac38393d/IEC-61215-2005.pdf) |
| IEC 61730, UL 2703, UL 3703 | not read (paywalled); no twist or mounting-plane test is named in any public summary found | none | - | - |
| Cell cracks under twist | Fraunhofer CSP offers a "torsion test" as a service; no published result with an angle was found | none | P (service page) | [Fraunhofer CSP](https://www.csp.fraunhofer.de/en/about-us/key-topics/pv-module-component-defects.html) |

**Reading of the angles (ours).** None of the three figures defines its angle. This page reads a
module's twist angle as the relative roll of the two lines it is fastened along (its long sides
on the two rails), the same angle as Nextracker's rule. Read by the short edges the same twist is
2.17 times larger (so CS's 0.5° would be 0.23° of rail roll), read by the diagonal 0.90 times
(0.56°): the geometry table gives all three. The reason for Nextracker's 1° is not published;
it sits between CS's 0.5° and the qualification test's 1.2°.

Searched without a figure (2026-12-09): Jinko, Trina, LONGi and First Solar manuals (text searched
for twist, torsion, flat, planar, deform); racking installation guides (rail "same plane" by
straight edge, no figure); cell-crack studies under torsion.

## R2: what the twist does

**Model (D, each assumption stated).** Rails at the hole rows (1,096 apart) with relative roll θ
set the module's twist rate k = tan θ / 1,096. The module is given the pure-twist shape
w = k·x·y over its whole 2,382 x 1,134 area: both long frame members stay straight (each lies on
its rail top along the whole rail) and the short members twist by θ. That shape is a Ritz field,
so the stiffness it gives is an **upper bound** (the forces below are at most these). Energy:
laminate D(1-ν)k²·A·B, frame short members G·J·θ²/1,134 each. The four rivet forces P (up, down,
up, down) do work P·Δ/2 where Δ = 400 tan θ is the fourth rivet's mismatch. Stresses: glass
E/(1+ν)·z·k at its surface plus the twisted strip's membrane strain k²B²/12 (E·ε); cells z·k plus
the same membrane strain; frame the larger of the closed chamber's Bredt shear (√3·τ) and the
membrane stress.

Assumptions (O): glass-glass 2.0 + 2.0 mm (Jinko's BDV modules) bounded by plies that slide
(lower) and a fully bonded 5.2 mm section (upper); glass-backsheet 3.2 mm for comparison; frame
torsion J 150 mm⁴ (open) or 3,000 mm⁴ (a closed chamber 18.5 x 8.5, wall 1.5); stack 9.7 mm
(287's 790 stack 7.2 plus 292's 2.5 mm caged plate), 10.13 at its top tolerance; a bulbing
rivet pulls at least 1,000 N while its bulb forms (no figure is published for the ABP-4U8; the
battery tool gives 20 kN); cell fracture at 100 MPa (low for sawn mono wafers). Published:
module 32.4 kg, M9 grip 8.8-10.8, glass strengths EN 1863-1 (70 MPa) and EN 12150-1 (120 MPa),
6063-T5 yield 110 MPa (ASTM B221).

**Geometry.** What a relative roll asks of the module, and the three readings of a twist angle.

<!-- roll:geometry -->
| Relative roll of the two rails | Mismatch at the 4th rivet, 400 span (mm) | at 790 span | Module corner off the plane of the other three (mm) | Twist by a short edge (°) | by the diagonal (°) |
|---|---|---|---|---|---|
| 0.25° | 1.75 | 3.45 | 10.4 | 0.54 | 0.23 |
| 0.50° | 3.49 | 6.89 | 20.8 | 1.09 | 0.45 |
| 1.00° | 6.98 | 13.79 | 41.6 | 2.17 | 0.90 |
| 1.50° | 10.47 | 20.69 | 62.4 | 3.26 | 1.35 |
| 2.00° | 13.97 | 27.59 | 83.2 | 4.34 | 1.81 |
<!-- roll:geometry:end -->

**Stiffness at 1°**, each laminate and frame (the worst row is used below).

<!-- roll:stiffness -->
| Laminate | Frame | Force a rivet at 1°, 400 span (N) | at 790 span (N) | Energy at 1° (N mm) |
|---|---|---|---|---|
| glass-glass 2.0+2.0, plies slide (lower bound) | open section | 15.3 | 7.8 | 53 |
| glass-glass 2.0+2.0, plies slide (lower bound) | closed box chamber | 21.0 | 10.6 | 73 |
| glass-glass 2.0+2.0, bonded (upper bound) | open section | 130.6 | 66.1 | 456 |
| glass-glass 2.0+2.0, bonded (upper bound) | closed box chamber | 136.3 | 69.0 | 476 |
| glass-backsheet 3.2 | open section | 31.0 | 15.7 | 108 |
| glass-backsheet 3.2 | closed box chamber | 36.8 | 18.6 | 128 |
<!-- roll:stiffness:end -->

**Forces, gap and stresses**, worst laminate and frame. "Gap left under its weight": the module
lying on its rails, its weight a corner (79.5 N) against the force to twist it flat.

<!-- roll:forces -->
| Relative roll | Force a rivet, worst case (N) | / own weight a corner (79.5 N) | Gap left under its weight (mm) | Gap vs M9 spare (1.10 nominal, 0.67 at the stack's top) | / rivet pull 1,000 N | / design uplift 1,621 N | Glass stress (MPa) | Cell strain (µε) | Frame stress (MPa) |
|---|---|---|---|---|---|---|---|---|---|
| 0.25° | 34.1 | 0.43 | 0.00 | within | 0.034 | 0.021 | 0.71 | 10 | 1.10 |
| 0.50° | 68.2 | 0.86 | 0.00 | within | 0.068 | 0.042 | 1.66 | 23 | 2.21 |
| 1.00° | 136.3 | 1.72 | 2.91 | over | 0.136 | 0.084 | 4.28 | 60 | 4.41 |
| 1.50° | 204.5 | 2.57 | 6.40 | over | 0.205 | 0.126 | 7.85 | 110 | 6.62 |
| 2.00° | 272.7 | 3.43 | 9.90 | over | 0.273 | 0.168 | 12.37 | 174 | 8.83 |
<!-- roll:forces:end -->

**The roll at which each thing fails** (linear; the membrane term is in), and the published limits.

<!-- roll:limits -->
| What fails | Relative roll at which it does (linear, worst laminate and frame) | Basis |
|---|---|---|
| Own weight no longer seats the 4th corner (gap opens) | 0.59° | D / O |
| Gap under its weight over the M9's spare (rivet set without closing) | 0.68° | D / O |
| A rivet's 1,000 N cannot pull the flange down | 7.30° | D / O |
| Twist preload is 10 % of a rivet's design uplift | 1.19° | D / O |
| Frame yields (6063-T5, 110 MPa) | 7.59° | D (published limit, our stiffness) |
| Heat-strengthened glass at its characteristic 70 MPa | 5.46° | D (published limit, our stiffness) |
| Cells at 770 µε (100 MPa, ours) | 4.75° | D (published limit, our stiffness) |
| Canadian Solar manual v3.3 (2026), single-axis trackers | 0.50° | P |
| NX Horizon manual, rails level within | 1.00° | P |
| ASTM E1830 / IEC 61215:1993 twist test | 1.20° | P |
<!-- roll:limits:end -->

**Yaw kink of 0.81° (420).**

<!-- roll:yaw -->
| Kink of 0.81° between a module's two rails | Twist of the module | Gap at the flange (mm) | What uses it |
|---|---|---|---|
| In plan (yaw, a sideways bow) | none: rail tops stay in one plane | 0.00 | pins' play across: 1.28 of 1.70 fitted (420); flange slides 2.83 across a hat top 80 wide |
| In elevation (a sagging bow: each rail turns about its own length) | none | 0.40 at the flange's edge, 0.20 at the rivet | within the M9's spare (0.67) even if never closed |
<!-- roll:yaw:end -->

Reading: nothing breaks. The frame and laminate would take several degrees; the joint's load
rises by 8 % of its design uplift at 1° (the twist preload is held by the rivets for life, and
adds to the wind's pull at the corners that pull up). What binds first is setting a rivet over a
gap: 0.59° in the stiffest case, where the module stops lying flat under its own weight. For the
softer laminates the module lies flat to 2.17° (glass-backsheet) or 3.78° (plies slide); the
stiff, bonded glass-glass case is used because a bonded laminate at installation temperature is
the one a maker ships and it is the conservative one.

## R3: the rule the fault count should use

**Count a fault when a module's two rails differ in roll by more than 0.5°, measured as Nextracker
measures it (the rails' tops along their length).** Basis:

- **Published:** Canadian Solar's 0.5° maximum twist on single-axis trackers (manual v3.3, 2026,
  and 2020). It is the only module maker's figure and the strictest published; a module installed
  outside its maker's manual is outside its warranty, which is a bay not built right for an owner
  who wants a robust cell. Jinko (the bay's reference module) publishes no figure, so 0.5° is
  used for the whole mix until a maker approves more.
- **Derived:** up to 0.59° (stiffest laminate) the module's weight lays it flat on all four rivet
  points, so no rivet is set over a gap and the ABP-4U8-M9's grip is never stretched. At 1° a gap
  of up to 2.91 mm is left that only an unproven rivet pull-down could close.
- **Not damage:** frame, glass and cells stay far from their limits to beyond 4°. So the 1° rule
  is neither too strict (as a damage rule) nor safe (as a maker's rule); 0.5° replaces it.

**Yaw:** no separate rule. A relative yaw of the rails does not twist the module; count only the
pins' play across with the module set at its rails' sensed yaw (420, 425). A relative pitch of the
rails about their own length (a sagging bow) up to 0.81° leaves 0.20 mm at a rivet: not a fault.

**What it does to the count (424's model, its σ; a module's two holes independent):**

<!-- roll:rates -->
| Tube holes (424's σ) | Rail follows its hole (P1): 1° / 0.5° | Rail held level within the tab's ±0.93 (P2): 1° / 0.5° | P2 with a 10 mm tab (±1.93): 1° / 0.5° |
|---|---|---|---|
| EN 1090-2 class 2 (σ 0.333) | 21.6 / 250.6 | 0.00 / 0.02 | 0.00 / 0.00 |
| EN 1090-2 class 1 (σ 0.667) | 251.3 / 566.2 | 5.95 / 54.51 | 0.01 / 0.42 |
<!-- roll:rates:end -->

So the rail station's policy decides it: rails held level inside the tab's play (424's
recommendation) keep class 2 tubes at 0.02 a 1,000 modules under the 0.5° rule; class 1 tubes need
424's 10 mm tab (0.42). A rail that follows its hole fails a quarter of modules or more.

**How it compares with the 1° rule:** half of it. 1° stays acceptable only for modules whose
maker approves it in writing (CS invites a project-specific request), and then only with the
module pressed flat before the last rivet sets or with a proven rivet take-up (R4).

## R4: what would settle it, and what it costs

| Test | What it settles | Cost (ours) |
|---|---|---|
| Ask Canadian Solar's and Jinko's technical support for the twist each allows on a 1P tracker and how they measure the angle | whether 0.5° is the limit for the mix, and which edge it is measured by (0.23° if by the short edges) | the owner's emails; days |
| Coupon: the ABP-4U8-M9 set through flange, clip, rail and plate with a 0, 1, 2, 3 mm shim gap held open by 150 N; section and pull | whether a bulbing rivet takes up a gap (then up to 1° is fine for the joint) | 20 rivets, a rig, a lab pull: about $1-2k, joins 283's coupon plan |
| Bench twist: two real modules riveted onto two rails at 0, 0.5, 1, 2° roll; EL images before, after setting and after 50 thermal cycles or MQT 16 | whether a twisted module cracks cells or loses power; the measured twist stiffness (this page's 15-136 N) | 4 modules, a rail jig, EL at a lab (e.g. Fraunhofer CSP's torsion test): about $5-15k |
| Physics: a shell model of the module (frame, glass, interlayer) in an FE code, twisted by the rails | narrows 15-136 N to one figure; MuJoCo has no flexible module | one task, about $5 |

## Deviations and readings

- The twist angle in all three published figures is undefined; read as the relative roll of the
  two fastened lines (rails). The short-edge reading would halve the allowed roll again (0.23°).
- No figure for frame torsional stiffness was found; it is estimated (open 150, closed 3,000 mm⁴)
  and matters little: the laminate carries 71-99.8 % of the twist energy, and the worst case
  (bonded glass-glass) is 96 % laminate.
- 424's level counts are reproduced by integration: 21.6 and 251.3 (424: 21.6 and 249.1) and 5.95
  (424: 6.03); the differences are 424's sampling.
