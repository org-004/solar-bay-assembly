# The lightest stations that keep the line under 18 s a module (task 326)

Paper study for the rover-cell's P0 measure, **total mass in transit**, under the gate of
**< 18.0 s a module** over the mix (three bays of 8 and three of 9). It asks which stations would
make the line lightest while a derived figure stays **under 17.0 s** (1 s of margin under the
gate). Every candidate is a full set of stations with **four rivet arms at most** (the owner,
2026-12-08). Line J (v51, `016337e`) is the reference. Line I is not a candidate: v50 ran 14.85 s
a module at 18,481 kg (321's racks, no generator).

Nothing on main changes and run 319's files are not touched. This branch merges run 321's
`docs/rover-cell-mass/` and run 325's `docs/rover-cell-skids/`, because the script reads both.

## Answer

| Rank (lightest first, under 17.0 s) | Id | Mass in transit | vs J | Derived s a module | Its own risk |
|---|---|---|---|---|---|
| 1 (**recommended to plan**) | C6 | 10,959 kg | −9,035 kg (−45 %) | 16.74 | two "ours" factors: loaded moves × 1.30 (break-even 1.40) and the tack's 1.00 s move |
| 2 | C5 | 11,659 | −8,336 | 16.74 | as C6, with the KR 210 on J's pedestal |
| 3 (fallback) | C3 | 13,334 | −6,661 | 16.78 | needs no new tool and no planner change; the arm and its load are J's |
| 4 | C2 | 14,778 | −5,217 | 16.78 | the KR 10's payload (8 kg gun, 5 kg rated, 11.1 max) |
| 5 | C1 | 16,171 | −3,824 | 16.78 | 319's line K as built (the four-arm reference) |
| over 17.0 | C4 | 12,315 | −7,680 | 17.36 | GP88's loaded moves; it is at 17.0 only if they match the KR 210's (× 1.09) |

- **The lightest candidate under 17.0 s is C6**: one KR 210 bolted straight to skid a (no
  pedestal), with a two-module gripper that sets both modules of a stop at once, and four KR 10
  rivet arms that tack, then finish. It weighs **10,959 kg, 9,035 kg less than J**. Its derived
  figure is **16.74 s a module**: 0.26 s under 17.0 and 1.26 s under the gate.
- **Four rivet arms cost about 1.1 s a module** against J's eight: C1 is at 16.78 s, J at 15.64.
  With two arms a place, a module's four rivets are a tack (the module arm holds for 4.31 s), then
  a finish that the stop must wait for (5.60 s more). J's eight arms ended 8.3-8.7 s after the set.
  That cost is why every candidate sits within 0.3 s of 17.0. Starting the tack move during the
  module's swing (J's README, "Not done") is the first thing to win back.
- **Every candidate rides on one truck.** The pair is ≤ 19,392 kg and each loaded skid ≤ 9,696 kg
  (325 R6). J does not.
- Margins are thin. If the tack move is J's slowest planned move (1.64 s) rather than its mean
  (1.00 s), C1-C3 reach 17.14 and C5-C6 reach 17.11. C6 holds 17.0 only while its loaded moves are at
  most 1.40 × J's.

**What the next line run must plan to confirm C6** (and C3 as the fallback, in parallel):
1. Line K (319) with the KR 10 option (`make_line_k.py --model kr10`), planned and scored. That
   measures the four-arm rivet station's real cost in place of this study's 5.60 s finish and
   4.31 s tack. Every candidate rests on it.
2. C3: K-kr10 with both KR 210 off their pedestals at |x| 1.85 m, base 0.41 m (layout change only):
   reach rows at the set and to the pallet's far modules (move the docks about 0.5 m in if needed),
   clearance to the KR 10 rivet arms 0.77 m inboard on the same y (plates 0.09 m apart), transport rows.
3. C6: one arm and a **two-module set**, which is a planner change: a module-set step that carries
   modules m and m+1 at once, and the C16 reading for two modules held rigidly at their 10 mm
   design gap. Also: the gripper's 90 kg and the 154.8 kg load against the KR 210's torque gate
   (0.88; J's module arm is at 0.870 with 68.4 kg), the two takes from one pallet, and the
   gripper's stowed place on skid b. The planned mix must be below 17.0. Read the loaded-move
   factor off the plan against the 1.30 used here.

## Run it

    python3 -I docs/rover-cell-light-stations/stations.py           # every table below
    python3 -I docs/rover-cell-light-stations/stations.py --check docs/rover-cell-light-stations/README.md
    python3 -I docs/rover-cell-light-stations/stations.py --stops C6 # one candidate, stop by stop

Run it from the repository's root. It takes about 20 s and uses the standard library only. It reads
`rover_cell/plans/rover_cell_line_j{,_m8}.json` (J's committed plans),
`rover_cell/layouts/rover_cell_line_j.json`, `docs/rover-cell-mass/rows.csv` (321) and the arms'
models, and it imports `docs/rover-cell-skids/skid.py` (325) and `docs/rover-cell-mass/pedestal.py` (321).

## How the figures are derived

**Mass.** The basis is line J's rows from 321's `rows.csv`, with three changes. The 1,950 kg
generator is dropped (site power). 321's flat rack, W10 skids and sub-frame are replaced by 325's
skids (a 3,204.6 / b 2,932.6 kg). That gives J's 19,995 kg, the figure in the program and in 325's
README. A candidate removes J's rows for the stations it changes and adds rows for its own in
321's form: arm, pedestal, controller, pendant, cable, camera, tool, feeder, hose. Each row keeps
its basis. Its skid steel is J's skid less the mount steel of every removed arm, plus that of
every added arm, by 325's rule (R5): `skid.py`'s `member_for` at the arm's real place and its
stiffness target, less the grating supports it displaces, plus 5 %. Pedestals use 321's derived
masses where 325's table has them. Otherwise `pedestal.py`'s rule gives them: the GP88 at 1.20 m
is 540 kg, with its loads scaled from the KR 210 R3300-2 K by 321's rule (Mk 14.0 kN m); the
KR 10 at 0.90 m is 85 kg. An arm "on the skid" bolts to one adapter plate, which is
`pedestal.py`'s top plate: for a KR 210 that is 0.854 m square, 40 mm thick, 229 kg.

**Seconds a module.** J's committed plans at 9 and at 8 are re-timed stop by stop, with J's line
rules. A stop departs when its latest visit has retreated (`line_bound.h`). Bays run back to back:
the next tube comes in and aligns when the leader reaches its last stop, and it indexes once the
leader is out. Indexes and the exchange are J's as planned. The rail station's end in each stop
is J's as planned; no candidate changes it. For each stop the script recomputes:
- **Module arm**: its set move starts at max(J's planned start, ready). "Ready" is the arm's own
  last release plus J's planned back-to-pallet move and take, with one more take (+18 % on the move,
  ours) when it carries two modules. With two arms, the second place's set comes down only after
  the first place's set work, J's planned gap kept (C16: two adjacent places do not set at once).
  The set move is J's × f_load, the loaded-move factor (1.0 for a KR 210 with J's load). Approach
  and the 3.0 s set are J's.
- **Rivets, four arms (319's tack then finish)**: the module arm holds for the tack, which is the
  rivet arm's move from its wait (J's mean planned move, 1.00 s), its approach (0.31 s) and the
  rivet (3.0 s): 4.31 s. Then the arm retreats (J's 0.25 s). The rivet arm then retreats, moves to
  its second hole (1.80 s, ours, a KR 20 rail arm's planned move), approaches and sets: 5.60 s more,
  and the stop cannot depart before it ends.
- **J**: the plan as it is. The model gives back 136.17 / 129.71 s a bay and 15.64 s a module,
  J's scored figures.

The figure is a bay's time (the last bay out, over 3 bays) at 9 and at 8. The mix is
(3 × T9 + 3 × T8) / 51 modules. The bound's terms (`rover_cell/bound/rover_cell_line_j.json`):
the leg law, settle 0.3 s, index 3.626 s. They are inside J's planned segments, which are reused,
not re-planned. The bound itself (9.64 s a module, the rail station's chain) does not move: no
candidate changes the rail station.

## The candidates

The rail station is J's in every candidate. It has two KR 20 rail arms on 1.10 m pedestals, which
they need to set rails from above, and two KR 10 nut arms. It weighs about 1,520 kg with its
controllers, cables, grippers and nutrunners, plus about 300 kg of skid steel. The module and
rivet stations change.

<!-- candidates -->
| Id | Stations | Mass in transit kg | vs J kg | Skid a / b with load kg | One truck (pair ≤ 19,392, a skid ≤ 9,696) | At 9 / at 8 s a bay | **s a module (mix)** | Loaded-move factor used / at 17.0 s | Arms / driven axes / models / rivet feeders | kg on `ours` |
|---|---|---|---|---|---|---|---|---|---|---|
| J | line J as chosen (v51): two KR 210 on pedestals, eight KR 20 rivet arms | 19995 | +0 | 10417 / 9578 | no | 136.17 / 129.71 | **15.64** | - | 14 / 84 / 3 / 8 | 2776 |
| C1 | J's module and rail stations, four KR 20 rivet arms (319's line K form) | 16171 | -3824 | 8568 / 7602 | yes | 143.04 / 142.22 | **16.78** | 1.00 / 1.09 | 10 / 60 / 3 / 4 | 2628 |
| C2 | C1 with four KR 10 rivet arms (319's smaller-arm screen) | 14778 | -5217 | 7860 / 6917 | yes | 143.04 / 142.22 | **16.78** | 1.00 / 1.09 | 10 / 60 / 3 / 4 | 2600 |
| C3 | C2 with both KR 210 off their pedestals, on the skid near the lane | 13334 | -6661 | 7161 / 6172 | yes | 143.04 / 142.22 | **16.78** | 1.00 / 1.09 | 10 / 60 / 3 / 4 | 2600 |
| C4 | C2 with two Yaskawa GP88 module arms on pedestals | 12315 | -7680 | 6629 / 5686 | yes | 147.31 / 147.86 | **17.36** | 1.25 / 1.09 | 10 / 60 / 3 / 4 | 2600 |
| C5 | C2 with one KR 210 (J's pedestal and place) setting both modules at once with a two-module gripper | 11659 | -8336 | 7914 / 3744 | yes | 142.99 / 141.67 | **16.74** | 1.30 / 1.40 | 9 / 55 / 3 / 4 | 2301 |
| C6 | C5 with its KR 210 off the pedestal, on the skid near the lane | 10959 | -9035 | 7215 / 3744 | yes | 142.99 / 141.67 | **16.74** | 1.30 / 1.40 | 9 / 55 / 3 / 4 | 2301 |

"Loaded-move factor used / at 17.0 s": the factor this study applies to J's planned set moves,
and the factor at which the candidate's figure reaches 17.0 s. For C1-C3, 1.09 means they hold
17.0 only while the arm's moves are J's (which they are). "Arms / driven axes / models / rivet
feeders": six axes an arm, plus the two-module gripper's spreading axis.

| Id | Module station | Rivet station | What binds | We design and make | How it stows (envelope 6.058 × 2.438 × 2.896 m from the ground) | Needs proving |
|---|---|---|---|---|---|---|
| C1 | J's: two KR 210 R2700-2 on 730 kg pedestals, \|x\| 2.30 m, mid-width (861 kg of steel each) | four KR 20 R1810-2 on 125 kg pedestals at \|x\| 1.40-1.50 m, base 0.45 m, one a place a side (319's places); four GAV HF units | the finish rivet at the later-set place, in every module stop (51 of 51 sets); at 8, the leader's exit then delays the next bay's first index | nothing beyond J and 319 | KR 210 in J's stow pose (J's transport rows pass); rivet KR 20 turned along the platform and folded (319's `STOWS`): top 2.00 m (2.18 with link width), from the base −0.47..+0.70 m along y | 319's plan of K; the 4.31 s tack and 5.60 s finish |
| C2 | as C1 | four KR 10 R1100-2 at \|x\| 1.08 m, base 0.90 m (319's KR 10 screen), 85 kg pedestals, KR C4 compact cabinets (33 kg) | as C1 | as C1 | rivet KR 10 folded along the platform (319's): top 1.69 m (1.79), −0.20..+0.56 m along y | the KR 10 carrying an 8 kg gun and mount (ours) against 5 kg rated, 11.1 kg max (catalogue), plus the hose's drag and inertia; 319's KR 10 screen planned |
| C3 | C2's, with both KR 210 off their pedestals: base 0.41 m on a 229 kg adapter plate at \|x\| 1.85 m, two pairs W14x48 under it (663 kg, by 325's rule at that place) | as C2 | as C1 (f_load 1.0: same arm, same load) | adapter plate; the module places re-laid | J's stow pose 0.79 m lower: top 1.91 m (2.21), −0.85..+1.17 m along the platform, 0.60 m wide; its plate 0.09 m from the KR 10's pedestal plate | reach at the set (wrist about 1.5 m out and 1.4 m above A2: 2.05 m against 2.37 m) and to the far modules of a pallet whose dock is at \|x\| 4.45 m (move it about 0.5 m in); the KR 210's links over the waiting KR 10s; the pad under a low KR 210 (325: the pad is the softer link) |
| C4 | two Yaskawa GP88 (88 kg, 2,236 mm, 630 kg; YRC1000 85 kg) on 540 kg pedestals (321's rule) at \|x\| 1.90 m, J's 36 kg gripper (68.4 kg, 78 % of payload; wrist 297-334 of 408 N m) | as C2 | the finish rivet; loaded moves × 1.25 (ours: 78 % of payload against the KR 210's 33 %) | the arm's model, catalogue entry and torque limits in our tools | like a KR 210 on a pedestal, shorter links (reach 2.24 against 2.70 m), so within J's stow box; not computed (no model in the repository) | the GP88's moves with 68 kg (no Yaskawa dynamics public); its reach at the set (1.9 m out against 2.236); a second controller family on the cell |
| C5 | **one** KR 210 on J's pedestal and place (platform a) with a **two-module gripper**: two vacuum frames on a 1.1 m spreading axis, 90 kg (ours); sets both modules of a stop at once (154.8 kg, 74 % of 210); takes both from pallet a | as C2; the four arms tack both modules at once | the finish rivet; the arm's return and two takes set the set's start in 13 of 30 sets; loaded moves × 1.30 (ours: about twice J's load) | the two-module gripper; a planner step that sets two modules at once | arm as J; gripper off the arm and flat on skid b where module_arm_b stood: 2.3 × 1.1 × 0.3 m at \|x\| 1.45-2.55 m, y −0.25..−2.55 m, top 0.67 m; 0.30 m from b's rivet feeders, 0.13 m from the stowed KR 10s | two modules set together at their 10 mm design gap under C16; torque with 155 kg (J's arm is at 0.870 of 0.88 with 68 kg); two takes from one pallet (a pallet every 4 bays instead of 8); tacking two modules at once |
| C6 | C5's arm off its pedestal, as in C3: base 0.41 m on the 229 kg plate, \|x\| 1.85 m on skid a | as C2 | as C5 | as C5, plus the adapter plate | arm as C3; gripper as C5 | C5's list, plus C3's reach and pad checks |

**Considered, not tabulated:**
- **A gantry or purpose-built module setter.** A portal over the lane needs 4.2 m of height (the
  retired straddle form). A cantilever setter needs a column and a beam above the built bay, above
  the 2.896 m envelope, so it would have to fold. Its mass would be ours throughout (about a low
  KR 210's, by our estimate), with nothing in J's plans to derive its time from.
- **One module arm setting the two places in turn**: about 2 × 20 s a stop, over the gate.
- **Fewer controllers or feeders**: a KUKA cabinet drives one robot, and Gesipa's supply unit
  feeds one gun (321). The KR C5 cabinet's mass is still not published. The KR C5 micro is
  9.8 kg in a KUKA catalogue, but it drives only small arms. KR C5 cabinets for the KR 210 would be
  a further lever once KUKA publishes the mass.

## Stowage and site setup (R3)

<!-- stow -->
| Arm, base height | Stow joints deg | Highest joint origin above ground m / + link half-width (ours) (envelope 2.896) | Extent from the base axis with half-width, x / y m |
|---|---|---|---|
| KR 210 on its 1.20 m pedestal (J; C1, C2, C5) | [0, -140, 150, 0, 15, 0] | 2.70 / 3.00 | -0.85..+1.17 / -0.30..+0.30 |
| KR 210 on the skid, 0.41 m (C3, C6) | [0, -140, 150, 0, 15, 0] | 1.91 / 2.21 | -0.85..+1.17 / -0.30..+0.30 |
| KR 20 rail arm, 1.10 m (all) | [-175, -90, 90, 0, 0, 0] | 2.55 / 2.73 | -1.35..+0.18 / -0.18..+0.28 |
| KR 10 nut arm, 0.85 m (all) | [0, -150, 140, 0, 60, 0] | 1.64 / 1.74 | -0.56..+0.20 / -0.10..+0.19 |
| KR 20 rivet arm, 0.45 m, 319's stow (C1) | [90, -150, 120, 0, 0, 0] | 2.00 / 2.18 | -0.18..+0.18 / -0.47..+0.70 |
| KR 10 rivet arm, 0.90 m, 319's stow (C2-C6) | [90, -150, 140, 0, 60, 0] | 1.69 / 1.79 | -0.10..+0.19 / -0.20..+0.56 |

The highest joint origins come from forward kinematics of the repository's models
(`models/arm.xml`, `kr20_r1810_2.xml`, `kr10_r1100_2.xml`). The link half-width is ours. J's KR 210
pose passes the checker's transport rows with the real geometry, although 2.70 + 0.30 is over
2.896: the 0.30 m overstates the wrist.

- **Height**: taking the KR 210 off its pedestal (C3, C6) lowers its stowed top by 0.79 m. The
  other candidates stow as J does: 325's skid keeps the deck at 0.37 m and leaves about 279 mm under
  13 ft 6 in.
- **Trucks**: J needs two trucks (the pair 19,995 kg, over 19,392). Every candidate fits on one
  Landoll 440-53'. C5 and C6 load skid a with 7.2-7.9 t and skid b with 3.7 t; both are within
  9,696 kg each.
- **Site setup** (no crane; calibration by hand or by the cell). Arms to calibrate: J 14, C1-C4 10,
  C5/C6 9. Pallet docks set by forklift beside the platforms: J 2, C5/C6 1, with a pallet change
  every 4 bays instead of 8. Every arm, pedestal, feeder and gripper travels bolted or strapped on
  its skid. The C5/C6 gripper is fitted to the arm on site, with the arm's tool changer and no
  lifting gear. The low KR 210 (C3, C6) puts more of the KR 210's moment through the pad, so the
  pad's grading and shims (325's steps 1, 5, 6) matter more.

## Tables

Mass in transit by item: what each candidate removes (−) and adds (+) against the candidate it
is built from ("from"); C1 is built from J's rows, and rows not listed are unchanged.

<!-- rows -->
| Id (from) | Platform | Item | Qty | kg each | Basis | Change kg |
|---|---|---|---|---|---|---|
| C1 (J) | a | − 3D camera (Zivid 2+ M60 class), rivet arms (rivet_arm_00/02/10/12) | 4 | 1.0 | published | -4.0 |
| C1 (J) | a | − Gesipa GAV HF supply unit (rivet_feed_*) | 4 | 270.0 | published | -1080.0 |
| C1 (J) | a | − KR C4 smallsize-2 cabinet, rivet arms (rivet_arm_00/02/10/12) | 4 | 60.0 | published | -240.0 |
| C1 (J) | a | − KUKA KR 20 R1810-2: rivet arms (rivet_arm_00/02/10/12) | 4 | 255.0 | published | -1020.0 |
| C1 (J) | a | − arm-to-cabinet cables (motor, data), rivet arms (rivet_arm_00/02/10/12) | 4 | 15.0 | ours | -60.0 |
| C1 (J) | a | − camera mount and cable, rivet arms (rivet_arm_00/02/10/12) | 4 | 2.0 | ours | -8.0 |
| C1 (J) | a | − pedestal, rivet arms (rivet_arm_00/02/10/12), base at 0.45 m | 4 | 125.0 | derived | -500.0 |
| C1 (J) | a | − rivet feed and hydraulic hose package | 4 | 12.0 | ours | -48.0 |
| C1 (J) | a | − rivet gun GAV HF + mount (rivet_arm_00/02/10/12) | 4 | 8.0 | ours | -32.0 |
| C1 (J) | a | − smartPAD teach pendant, rivet arms (rivet_arm_00/02/10/12) | 4 | 1.1 | published | -4.4 |
| C1 (J) | b | − 3D camera (Zivid 2+ M60 class), rivet arms (rivet_arm_01/03/11) | 3 | 1.0 | published | -3.0 |
| C1 (J) | b | − Gesipa GAV HF supply unit (rivet_feed_*) | 4 | 270.0 | published | -1080.0 |
| C1 (J) | b | − KR C4 smallsize-2 cabinet, rivet arms (rivet_arm_01/03/11) | 3 | 60.0 | published | -180.0 |
| C1 (J) | b | − KUKA KR 20 R1810-2: rivet arms (rivet_arm_01/03/11) | 3 | 255.0 | published | -765.0 |
| C1 (J) | b | − arm-to-cabinet cables (motor, data), rivet arms (rivet_arm_01/03/11) | 3 | 15.0 | ours | -45.0 |
| C1 (J) | b | − camera mount and cable, rivet arms (rivet_arm_01/03/11) | 3 | 2.0 | ours | -6.0 |
| C1 (J) | b | − pedestal, rivet arm (rivet_arm_13), base at 0.65 m | 1 | 145.0 | derived | -145.0 |
| C1 (J) | b | − pedestal, rivet arms (rivet_arm_01/03/11), base at 0.45 m | 3 | 125.0 | derived | -375.0 |
| C1 (J) | b | − rivet feed and hydraulic hose package | 4 | 12.0 | ours | -48.0 |
| C1 (J) | b | − rivet gun GAV HF + mount (rivet_arm_01/03/11/13) | 4 | 8.0 | ours | -32.0 |
| C1 (J) | b | − smartPAD teach pendant, rivet arms (rivet_arm_01/03/11) | 3 | 1.1 | published | -3.3 |
| C1 (J) | a | + 3D camera (Zivid 2+ M60 class): rivet_arm_0a | 1 | 1.0 | published | +1.0 |
| C1 (J) | a | + 3D camera (Zivid 2+ M60 class): rivet_arm_1a | 1 | 1.0 | published | +1.0 |
| C1 (J) | a | + Gesipa GAV HF supply unit (one a gun): rivet_arm_0a | 1 | 270.0 | published | +270.0 |
| C1 (J) | a | + Gesipa GAV HF supply unit (one a gun): rivet_arm_1a | 1 | 270.0 | published | +270.0 |
| C1 (J) | a | + KR C4 smallsize-2 cabinet: rivet_arm_0a | 1 | 60.0 | published | +60.0 |
| C1 (J) | a | + KR C4 smallsize-2 cabinet: rivet_arm_1a | 1 | 60.0 | published | +60.0 |
| C1 (J) | a | + KUKA KR 20 R1810-2: rivet_arm_0a | 1 | 255.0 | published | +255.0 |
| C1 (J) | a | + KUKA KR 20 R1810-2: rivet_arm_1a | 1 | 255.0 | published | +255.0 |
| C1 (J) | a | + arm-to-cabinet cables (motor, data): rivet_arm_0a | 1 | 15.0 | ours | +15.0 |
| C1 (J) | a | + arm-to-cabinet cables (motor, data): rivet_arm_1a | 1 | 15.0 | ours | +15.0 |
| C1 (J) | a | + camera mount and cable: rivet_arm_0a | 1 | 2.0 | ours | +2.0 |
| C1 (J) | a | + camera mount and cable: rivet_arm_1a | 1 | 2.0 | ours | +2.0 |
| C1 (J) | a | + pedestal at base 0.45 m: rivet_arm_0a | 1 | 125.0 | derived | +125.0 |
| C1 (J) | a | + pedestal at base 0.45 m: rivet_arm_1a | 1 | 125.0 | derived | +125.0 |
| C1 (J) | a | + rivet feed and hydraulic hose package: rivet_arm_0a | 1 | 12.0 | ours | +12.0 |
| C1 (J) | a | + rivet feed and hydraulic hose package: rivet_arm_1a | 1 | 12.0 | ours | +12.0 |
| C1 (J) | a | + rivet gun GAV HF + mount: rivet_arm_0a | 1 | 8.0 | ours | +8.0 |
| C1 (J) | a | + rivet gun GAV HF + mount: rivet_arm_1a | 1 | 8.0 | ours | +8.0 |
| C1 (J) | a | + teach pendant: rivet_arm_0a | 1 | 1.1 | published | +1.1 |
| C1 (J) | a | + teach pendant: rivet_arm_1a | 1 | 1.1 | published | +1.1 |
| C1 (J) | b | + 3D camera (Zivid 2+ M60 class): rivet_arm_1b | 1 | 1.0 | published | +1.0 |
| C1 (J) | b | + Gesipa GAV HF supply unit (one a gun): rivet_arm_0b | 1 | 270.0 | published | +270.0 |
| C1 (J) | b | + Gesipa GAV HF supply unit (one a gun): rivet_arm_1b | 1 | 270.0 | published | +270.0 |
| C1 (J) | b | + KR C4 smallsize-2 cabinet: rivet_arm_1b | 1 | 60.0 | published | +60.0 |
| C1 (J) | b | + KUKA KR 20 R1810-2: rivet_arm_1b | 1 | 255.0 | published | +255.0 |
| C1 (J) | b | + arm-to-cabinet cables (motor, data): rivet_arm_1b | 1 | 15.0 | ours | +15.0 |
| C1 (J) | b | + camera mount and cable: rivet_arm_1b | 1 | 2.0 | ours | +2.0 |
| C1 (J) | b | + pedestal at base 0.45 m: rivet_arm_0b | 1 | 125.0 | derived | +125.0 |
| C1 (J) | b | + pedestal at base 0.45 m: rivet_arm_1b | 1 | 125.0 | derived | +125.0 |
| C1 (J) | b | + rivet feed and hydraulic hose package: rivet_arm_0b | 1 | 12.0 | ours | +12.0 |
| C1 (J) | b | + rivet feed and hydraulic hose package: rivet_arm_1b | 1 | 12.0 | ours | +12.0 |
| C1 (J) | b | + rivet gun GAV HF + mount: rivet_arm_0b | 1 | 8.0 | ours | +8.0 |
| C1 (J) | b | + rivet gun GAV HF + mount: rivet_arm_1b | 1 | 8.0 | ours | +8.0 |
| C1 (J) | b | + teach pendant: rivet_arm_1b | 1 | 1.1 | published | +1.1 |
| C2 (C1) | a | − KR C4 smallsize-2 cabinet: rivet_arm_0a | 1 | 60.0 | published | -60.0 |
| C2 (C1) | a | − KR C4 smallsize-2 cabinet: rivet_arm_1a | 1 | 60.0 | published | -60.0 |
| C2 (C1) | a | − KUKA KR 20 R1810-2: rivet_arm_0a | 1 | 255.0 | published | -255.0 |
| C2 (C1) | a | − KUKA KR 20 R1810-2: rivet_arm_1a | 1 | 255.0 | published | -255.0 |
| C2 (C1) | a | − pedestal at base 0.45 m: rivet_arm_0a | 1 | 125.0 | derived | -125.0 |
| C2 (C1) | a | − pedestal at base 0.45 m: rivet_arm_1a | 1 | 125.0 | derived | -125.0 |
| C2 (C1) | b | − KR C4 smallsize-2 cabinet: rivet_arm_0b | 1 | 60.0 | published | -60.0 |
| C2 (C1) | b | − KR C4 smallsize-2 cabinet: rivet_arm_1b | 1 | 60.0 | published | -60.0 |
| C2 (C1) | b | − KUKA KR 20 R1810-2: rivet_arm_0b | 1 | 255.0 | published | -255.0 |
| C2 (C1) | b | − KUKA KR 20 R1810-2: rivet_arm_1b | 1 | 255.0 | published | -255.0 |
| C2 (C1) | b | − pedestal at base 0.45 m: rivet_arm_0b | 1 | 125.0 | derived | -125.0 |
| C2 (C1) | b | − pedestal at base 0.45 m: rivet_arm_1b | 1 | 125.0 | derived | -125.0 |
| C2 (C1) | a | + KR C4 compact cabinet: rivet_arm_0a | 1 | 33.0 | published | +33.0 |
| C2 (C1) | a | + KR C4 compact cabinet: rivet_arm_1a | 1 | 33.0 | published | +33.0 |
| C2 (C1) | a | + KUKA KR 10 R1100-2: rivet_arm_0a | 1 | 55.0 | published | +55.0 |
| C2 (C1) | a | + KUKA KR 10 R1100-2: rivet_arm_1a | 1 | 55.0 | published | +55.0 |
| C2 (C1) | a | + pedestal at base 0.90 m: rivet_arm_0a | 1 | 85.0 | derived | +85.0 |
| C2 (C1) | a | + pedestal at base 0.90 m: rivet_arm_1a | 1 | 85.0 | derived | +85.0 |
| C2 (C1) | b | + KR C4 compact cabinet: rivet_arm_0b | 1 | 33.0 | published | +33.0 |
| C2 (C1) | b | + KR C4 compact cabinet: rivet_arm_1b | 1 | 33.0 | published | +33.0 |
| C2 (C1) | b | + KUKA KR 10 R1100-2: rivet_arm_0b | 1 | 55.0 | published | +55.0 |
| C2 (C1) | b | + KUKA KR 10 R1100-2: rivet_arm_1b | 1 | 55.0 | published | +55.0 |
| C2 (C1) | b | + pedestal at base 0.90 m: rivet_arm_0b | 1 | 85.0 | derived | +85.0 |
| C2 (C1) | b | + pedestal at base 0.90 m: rivet_arm_1b | 1 | 85.0 | derived | +85.0 |
| C3 (C2) | a | − pedestal, module arm (module_arm_a), base at 1.20 m | 1 | 730.0 | derived | -730.0 |
| C3 (C2) | b | − pedestal, module arm (module_arm_b), base at 1.20 m | 1 | 730.0 | derived | -730.0 |
| C3 (C2) | a | + adapter plate on the skid (no pedestal) at base 0.41 m: module_arm_a | 1 | 229.0 | derived | +229.0 |
| C3 (C2) | b | + adapter plate on the skid (no pedestal) at base 0.41 m: module_arm_b | 1 | 229.0 | derived | +229.0 |
| C4 (C2) | a | − KR C4 cabinet, module arm (module_arm_a) | 1 | 150.0 | published | -150.0 |
| C4 (C2) | a | − KUKA KR 210 R2700-2: module arm (module_arm_a) | 1 | 1077.0 | published | -1077.0 |
| C4 (C2) | a | − pedestal, module arm (module_arm_a), base at 1.20 m | 1 | 730.0 | derived | -730.0 |
| C4 (C2) | b | − KR C4 cabinet, module arm (module_arm_b) | 1 | 150.0 | published | -150.0 |
| C4 (C2) | b | − KUKA KR 210 R2700-2: module arm (module_arm_b) | 1 | 1077.0 | published | -1077.0 |
| C4 (C2) | b | − pedestal, module arm (module_arm_b), base at 1.20 m | 1 | 730.0 | derived | -730.0 |
| C4 (C2) | a | + Yaskawa MOTOMAN-GP88: module_arm_a | 1 | 630.0 | published | +630.0 |
| C4 (C2) | a | + Yaskawa YRC1000 controller: module_arm_a | 1 | 85.0 | published | +85.0 |
| C4 (C2) | a | + pedestal at base 1.20 m: module_arm_a | 1 | 540.0 | derived | +540.0 |
| C4 (C2) | b | + Yaskawa MOTOMAN-GP88: module_arm_b | 1 | 630.0 | published | +630.0 |
| C4 (C2) | b | + Yaskawa YRC1000 controller: module_arm_b | 1 | 85.0 | published | +85.0 |
| C4 (C2) | b | + pedestal at base 1.20 m: module_arm_b | 1 | 540.0 | derived | +540.0 |
| C5 (C2) | a | − module vacuum gripper (module_arm_a) | 1 | 36.0 | ours | -36.0 |
| C5 (C2) | b | − 3D camera (Zivid 2+ M60 class), module arm (module_arm_b) | 1 | 1.0 | published | -1.0 |
| C5 (C2) | b | − KR C4 cabinet, module arm (module_arm_b) | 1 | 150.0 | published | -150.0 |
| C5 (C2) | b | − KUKA KR 210 R2700-2: module arm (module_arm_b) | 1 | 1077.0 | published | -1077.0 |
| C5 (C2) | b | − arm-to-cabinet cables (motor, data), module arm (module_arm_b) | 1 | 40.0 | ours | -40.0 |
| C5 (C2) | b | − camera mount and cable, module arm (module_arm_b) | 1 | 2.0 | ours | -2.0 |
| C5 (C2) | b | − module pallet dock (pallet 1, beside platform b) | 1 | 250.0 | ours | -250.0 |
| C5 (C2) | b | − module vacuum gripper (module_arm_b) | 1 | 36.0 | ours | -36.0 |
| C5 (C2) | b | − pedestal, module arm (module_arm_b), base at 1.20 m | 1 | 730.0 | derived | -730.0 |
| C5 (C2) | b | − smartPAD teach pendant, module arm (module_arm_b) | 1 | 1.1 | published | -1.1 |
| C5 (C2) | b | − vacuum pump for module gripper b | 1 | 25.0 | ours | -25.0 |
| C5 (C2) | a | + two-module vacuum gripper with a spreading axis (module_arm_a) | 1 | 90.0 | ours | +90.0 |
| C6 (C5) | a | − pedestal at base 1.20 m: module_arm_a | 1 | 730.0 | derived | -730.0 |
| C6 (C5) | a | + adapter plate on the skid (no pedestal) at base 0.41 m: module_arm_a | 1 | 229.0 | derived | +229.0 |

Skid steel: each removed and added arm's mount (against the candidate it is built from) by 325's rule at its place (J's skids a 3,204.6 / b 2,932.6 kg).

<!-- steel -->
| Id (from) | Skid | Arm | Model | abs x m | base z m | Members | Steel kg |
|---|---|---|---|---|---|---|---|
| C1 (J) | a | - rivet_arm_00 | kr20_r1810_2 | 1.50 | 0.45 | W12x22 | -133.3 |
| C1 (J) | b | - rivet_arm_01 | kr20_r1810_2 | 1.24 | 0.45 | W12x22 | -133.3 |
| C1 (J) | a | - rivet_arm_02 | kr20_r1810_2 | 1.60 | 0.45 | W14x30 | -194.3 |
| C1 (J) | b | - rivet_arm_03 | kr20_r1810_2 | 1.22 | 0.45 | W12x22 | -133.3 |
| C1 (J) | a | - rivet_arm_10 | kr20_r1810_2 | 1.22 | 0.45 | W12x22 | -133.3 |
| C1 (J) | b | - rivet_arm_11 | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | -110.5 |
| C1 (J) | a | - rivet_arm_12 | kr20_r1810_2 | 1.24 | 0.45 | W12x22 | -133.3 |
| C1 (J) | b | - rivet_arm_13 | kr20_r1810_2 | 1.90 | 0.65 | 2 pairs W14x22 | -301.0 |
| C1 (J) | a | + rivet_arm_0a | kr20_r1810_2 | 1.50 | 0.45 | W12x22 | +133.3 |
| C1 (J) | b | + rivet_arm_0b | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | +110.5 |
| C1 (J) | a | + rivet_arm_1a | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | +110.5 |
| C1 (J) | b | + rivet_arm_1b | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | +110.5 |
| C1 | | **skid steel a / b** | | | | | **2854.1 / 2475.5** |
| C2 (C1) | a | C1's + rivet_arm_0a withdrawn | kr20_r1810_2 | 1.50 | 0.45 | W12x22 | -133.3 |
| C2 (C1) | a | C1's + rivet_arm_1a withdrawn | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | -110.5 |
| C2 (C1) | b | C1's + rivet_arm_0b withdrawn | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | -110.5 |
| C2 (C1) | b | C1's + rivet_arm_1b withdrawn | kr20_r1810_2 | 1.40 | 0.45 | W12x19 | -110.5 |
| C2 (C1) | a | + rivet_arm_0a | kr10_r1100_2 | 1.08 | 0.90 | W8x10 | +41.9 |
| C2 (C1) | b | + rivet_arm_0b | kr10_r1100_2 | 1.08 | 0.90 | W8x10 | +41.9 |
| C2 (C1) | a | + rivet_arm_1a | kr10_r1100_2 | 1.08 | 0.90 | W8x10 | +41.9 |
| C2 (C1) | b | + rivet_arm_1b | kr10_r1100_2 | 1.08 | 0.90 | W8x10 | +41.9 |
| C2 | | **skid steel a / b** | | | | | **2694.1 / 2338.3** |
| C3 (C2) | a | - module_arm_a | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C3 (C2) | b | - module_arm_b | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C3 (C2) | a | + module_arm_a | kr210_r2700_2 | 1.85 | 0.41 | 2 pairs W14x48 | +662.9 |
| C3 (C2) | b | + module_arm_b | kr210_r2700_2 | 1.80 | 0.41 | 3 pairs W14x30 | +617.1 |
| C3 | | **skid steel a / b** | | | | | **2496.0 / 2094.5** |
| C4 (C2) | a | - module_arm_a | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C4 (C2) | b | - module_arm_b | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C4 (C2) | a | + module_arm_a | gp88 | 1.90 | 1.20 | W14x48 | +331.4 |
| C4 (C2) | b | + module_arm_b | gp88 | 1.90 | 1.20 | W14x48 | +331.4 |
| C4 | | **skid steel a / b** | | | | | **2164.6 / 1808.8** |
| C5 (C2) | a | - module_arm_a | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C5 (C2) | b | - module_arm_b | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C5 (C2) | a | + module_arm_a | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | +861.0 |
| C5 | | **skid steel a / b** | | | | | **2694.1 / 1477.4** |
| C6 (C5) | a | C5's + module_arm_a withdrawn | kr210_r2700_2 | 2.30 | 1.20 | 2 pairs W14x61 | -861.0 |
| C6 (C5) | a | + module_arm_a | kr210_r2700_2 | 1.85 | 0.41 | 2 pairs W14x48 | +662.9 |
| C6 | | **skid steel a / b** | | | | | **2496.0 / 1477.4** |

Time terms of the four-arm rivet station:

<!-- terms -->
| Term | Value | Basis |
|---|---|---|
| rivet arm's move from its wait to the approach: mean (used) / most of 204 planned | 1.00 / 1.64 s | J's plans |
| rivet approach / retreat (means) | 0.31 / 0.25 s | J's plans |
| rivet set | 3.0 s | J's process time (ours; 310) |
| move between a rivet arm's two holes | 1.80 s | ours: a KR 20 rail arm's planned 1.79 s set move |
| tack = hold of the module arm (K4) | 4.31 s | the mean move + approach + rivet |
| finish after the tack (K4) | 5.60 s | retreat + hole-to-hole + approach + rivet + retreat |

Sensitivity, s a module over the mix, against the loaded-move factor, and with the slowest tack move:

<!-- sensitivity -->
| Id | f_load 1.00 | f_load 1.15 | f_load 1.30 | f_load 1.50 | used, with the most tack move (1.64 s) |
|---|---|---|---|---|---|
| C1 | 16.78 | 17.13 | 17.48 | 17.95 | 17.14 |
| C2 | 16.78 | 17.13 | 17.48 | 17.95 | 17.14 |
| C3 | 16.78 | 17.13 | 17.48 | 17.95 | 17.14 |
| C4 | 16.78 | 17.13 | 17.48 | 17.95 | 17.72 |
| C5 | 15.98 | 16.36 | 16.74 | 17.27 | 17.11 |
| C6 | 15.98 | 16.36 | 16.74 | 17.27 | 17.11 |

## Readings and assumptions

- **"Four rivet arms at most"** applies to every candidate. J (eight) is a reference row.
  319's line K (four KR 20s, tack then finish, `docs/rover-cell-line-k/make_line_k.py` on
  `org/319-fasten-the-modules-with`) is read for its arm places, waits and stows. It has no plan
  yet, so its seconds here are derived, not 319's.
- **Mass basis**: 321's rows, with run 325's skids and no generator, per the program and both
  reviews. The Context's 900 kg pedestals are 321's derived 730 kg. J is 19,995 kg here, not 321's
  23,588 or the scorecard's 10,556.
- **Ours, and what moves the answer**: the loaded-move factors (GP88 1.25; two-module KR 210
  1.30); the two-module gripper's 90 kg; the move between a rivet arm's holes (1.80 s); the extra
  move for a second take (+18 %); the guns' 8 kg; the link half-widths for stowage. Using J's
  mean tack move rather than its slowest moves C1-C6 by about 0.36 s (the sensitivity table).
- **Conservative choices**: a module arm never starts its set earlier than J planned it, except
  C5/C6's single arm, which starts at J's earlier set. Runners and walkway keep 325's sizes after
  arms leave the skid.
- **Not done**: no layout or plan (out of scope); no checker runs. Reach, clearance and stowage
  rows are what the next line run checks.

## Sources (published figures added by this study)

| Figure | Source |
|---|---|
| Yaskawa MOTOMAN-GP88: 88 kg, 2,236 mm, 630 kg, S/L/U 170/140/160 °/s, B-axis moment 408 N m; GP110 660 kg; YRC1000 controller 85 kg max | [Yaskawa GP series catalogue, medium and large models](https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf) |
| KUKA KR IONTEC: KR 70 R2100 70 kg, 2,101 mm, 536 kg; KR 50 R2500 50 kg, 2,501 mm, 559 kg (lighter, but reach or payload short) | [KUKA KR IONTEC flyer](https://portalimages.blob.core.windows.net/products/pdfs/unqx2by5_KUKA_Flyer_KR_IONTEC_EN.pdf) |
| FANUC M-710iC/70: 70 kg, 2,050 mm, 560 kg (reach short) | [FANUC America, M-710iC/70](https://www.fanucamerica.com/products/robot/m-710ic-70) |
| KR C5 micro 9.8 kg (the cabinet's mass was not found) | [KUKA KR C5 micro catalogue page](https://pdf.directindustry.com/pdf/kuka-ag/kuka-kr-c5-micro/17587-931729.html) |

All other published figures are 321's (`rows.csv`, its URL column) and 325's (README).
