# Rover cell: how straight real torque tubes are, and what a bowed one does to the module joint (task 420)

Task 411 found that a torque tube bowed to the ASTM A500 limit (22.1 mm over 10.616 m) puts
neighbouring rails up to 9.5 mm apart across the tube, against 4.4 mm of play in the module's
joint. This page finds the straightness real tracker tubes are made to (R1), recomputes the
offset and what the joint actually sees (R2), ranks the design answers (R3) and reads what
tracker manuals tell installers (R4).

    python3 -I docs/rover-cell-tube-bow/bow.py           # every R2 table, ~2 s
    python3 -I docs/rover-cell-tube-bow/bow.py --check   # exit 0: this page's tables match and its claims hold

Basis words as in `library/parts.md`: **published** (read in a public source, linked),
**derived** (computed here from other rows), **ours** (assumed here).

## Findings

1. **No tracker maker or tube mill publishes the straightness its tracker tubes are made or bought
   to.** Every public figure for the tube kinds trackers use is about **L/500**: ASTM A500 (the HSS
   the reference tube is sold as) 22.1 mm over 10.616 m, EN 10219-2 21.2 mm, a Chinese tracker-tube
   supplier 0.2 % and 2 mm/m (21.2 mm). Only mechanical tubing (ASTM A513, cited by one supplier for
   round tracker tubes) is tighter: 0.030 in per 3 ft, 8.8 mm. One tube mill states it makes solar
   tubes "according to the specifications made by our clients": the figure is set per contract and
   not public. **Realistic bow for design: up to 22.1 mm** (the limit tubes are bought to); how far
   under it real tubes sit is not published.
2. **411's figure is right for one case only: a module placed square to the cell's own axis.**
   The rails' offset across the tube between a module's two rails is 8.22 mm at A500 for a parabolic
   bow (411's 9.5 is the slope at the tube's very end; the first rail is 160 mm in). Against the
   joint, a module placed square to the cell needs 4.11 mm a pin against 2.20 (1.70 once the module's
   own hole tolerances are taken): **it fails from a 9.1 mm bow**, and from 11.8 mm by 411's 4.4 mm
   criterion.
3. **A module placed at the yaw of its two rails takes the A500 bow with room to spare.** A rigid
   module can match any two rail positions by yawing; what is left is the rails' yaw relative to
   the module. With rails square to the tube where they sit (case A), a module needs 0.00 mm across
   and 0.19 mm along a pin at 22.1 mm (the joint is used up only at 315 mm). With rails square to the
   cell's axis (case B), 0.79 / 1.22 mm (used up at 48 mm; at 30 mm if only parts.md's least margin
   of 1.41 along is left). The module must then be set at up to **0.41° from the cell's axis**,
   2.7 times the cell's 0.15° placement gate: **the fault is a placement-yaw fault, not a play fault.**
4. **The worst shape is a kink** (the whole bow in a 1 m arc, which EN 10219's 3 mm in any 1 m
   allows): rails' offset 18.3 mm, and even yaw-fitted the joint uses 1.28 / 2.00 mm of its 1.70 /
   2.65 (case A). A kinked tube is more likely handling damage than mill bow; it is the case to
   reject.
5. **Cheapest answer (R3): sense each module's two rails and set the module's yaw and offset to
   them**, and hold each rail square to the tube where it sits. No new part; it removes the blind
   fault for every smooth bow under about 300 mm and every kink under 29 mm.

## R1: the straightness tracker tubes are made or bought to

| Source | Figure | Over 10.616 m | Basis | Link |
|---|---|---|---|---|
| ASTM A500 / CSA G40.20, structural HSS (the reference tube, 127.0 x 4.78, is sold as HSS round: parts.md) | straightness max 1/8 in x length in ft / 5 (L/480) | 22.1 mm | published (tube mill's table, Atlas Tube 2018) | [Atlas](https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf) |
| EN 10219-2:2019, cold-formed welded hollow sections, circular (Table 2) | 0.20 % of total length and 3 mm over any 1 m | 21.2 mm; any 1 m: 3 mm | published (standard's preview page; same in bauforumstahl's summary) | [iTeh preview](https://cdn.standards.iteh.ai/samples/38063/00395777c6624e75b463aaf5339be534/SIST-EN-10219-2-2019.pdf), [bauforumstahl](https://archiv.bauforumstahl.de/fileadmin/user_upload/bauforumstahl.de/wissen/arbeitshilfen/Arbeitshilfen-Stahlbau/2020-06-03_SA_10.11_Erzeugnistoleranzen_fuer_kaltgewalzte_geschweisste_Stahlhohlprofile.pdf) |
| Rainbow Steel (Tianjin), tracker torque square tube 80-150 mm (GB/T 6728, A500 Gr.B) | < 0.2 % of total length and < 2 mm per metre | 21.2 mm | published (supplier's page) | [Rainbow](https://www.tjrainbowsteel.com/solar-tracking-system.html) |
| Same supplier, round torque tubes 114 x 3.0 and 127 x 3.0 | cites ASTM A513M, GB/T 3091, GB/T 13793; no figure | - | published (no figure) | same |
| ASTM A513 (ERW mechanical tubing), round under 8 in OD | 0.030 in per 3 ft (0.76 mm per 1 m metric) | 8.8 mm read as cumulative (8.1 at 0.76 mm/m) | published (secondary: copy of the standard as quoted by a search; original not read) | [Scribd copy](https://www.scribd.com/document/463572350/A513A513M-19-1-01-pdf) |
| Tata Steel Nederland, solar (tracker) tubes | "excellent straightness ... according to the specifications made by our clients" | - | published (says the figure is the buyer's) | [Tata Steel NL](https://products.tatasteelnederland.com/product-ranges/tubes/solar) |
| Nextracker NX Horizon installation manuals (PDM-000176 Rev E; 2.4 Rev C) | no straightness for the tube; row alignment ("tube to tube deflection ... comparing angles at the center of tubes") to the project's Construction Set | - | published (absence) | links in `bay/sources.md` [S7] |
| Sun on one side of the tube (411 T2) | 2-5 K across the tube | adds 2.7-6.8 mm | ours (dT); derived | 411 |

Searched without a figure (2026-12-09): Nextracker, Array Technologies, GameChange, Arctech, PV
Hardware, Soltec/Jinko SF7 datasheets and manuals; Atlas Tube/Zekelman, Nucor, Atkore, voestalpine
Sadef (brochure is images only); field papers on tube bow (none found; Sandia's work is on twist).
ASTM A1085's straightness was not read. **Basis of the design figure: the A500 limit, published;
the real spread under it: not published.** 411's assumption (uniform from 0 to the limit) stays an
assumption.

Over the bay sizes (`bay/bay_hardware.h` SectionLength):

<!-- bow:r1 -->
| Source of the figure | Rule | Bow, bay of 8 (9.472 m) | bay of 9 (10.616 m) | bay of 10 (11.760 m) |
|---|---|---|---|---|
| ASTM A500 / CSA G40.20 (HSS) | 1/8 in x ft / 5 = L/480 | 19.7 | 22.1 | 24.5 |
| EN 10219-2:2019, circular | 0.20 % of L (and 3 mm in any 1 m) | 18.9 | 21.2 | 23.5 |
| ASTM A513 round < 8 in, read as cumulative | 0.030 in per 3 ft | 7.9 | 8.8 | 9.8 |
| Sun, 2 K across the tube (411 T2, ours) | a dT L^2 / 8 D | 2.2 | 2.7 | 3.3 |
| Sun, 5 K across the tube (411 T2, ours) | a dT L^2 / 8 D | 5.4 | 6.8 | 8.4 |
<!-- bow:r1:end -->

## R2: the rails' offset across the tube and what the joint sees

**Model** (`bow.py`, derived): the tube's centreline bows sideways (sweep) by `delta` with its chord
on the section's two ends; three shapes: **parabola** (uniform curvature, what a roll straightener
leaves), **half sine**, **kink** (all the bend in one 1 m arc between two straight legs, placed at
the worst of 33 spots). Rails at Y = 160 + 1,144 k, each centred on its hole (tab in hole); a module's
four pins at X ±200, Y ±548 from its centre, 24 mm off each rail's axis. Pin play (bay/sources.md,
Tolerances): ±2.20 across, ±3.65 along; **±1.70 / ±2.65 once the module's own hole tolerances are
taken**, the limits used below. Three ways the cell may set the parts:

- **blind**: rails square to the cell's straight axis, module placed square to it and centred
  (411's model);
- **B**: rails square to the cell's axis, module yawed and shifted to fit its two rails best;
- **A**: rails square to the tube where they sit (yaw = the tube's local direction), module fitted
  as in B.

A module's best yaw and shift minimise its worst pin's share of the play (minimax over its four
pins). "Rails' offset" is 411's quantity: the two rails' tabs' offset across the tube.

<!-- bow:r2 -->
| Bow (bay of 9) | Shape | Rails' offset across (411) | Blind: across a pin (1.70) | B: across / along a pin (1.70 / 2.65) | A: across / along a pin | Module's yaw to fit (gate 0.15°) |
|---|---|---|---|---|---|---|
| A500 22.1 mm | parabola | 8.22 | 4.11 | 0.79 / 1.22 | 0.00 / 0.19 | 0.412° |
| A500 22.1 mm | sine | 7.28 | 3.64 | 0.69 / 1.08 | 0.03 / 0.22 | 0.361° |
| A500 22.1 mm | kink | 18.32 | 9.16 | 1.77 / 2.75 | 1.28 / 2.00 | 0.812° |
| A513 8.8 mm | parabola | 3.29 | 1.64 | 0.31 / 0.49 | 0.00 / 0.07 | 0.165° |
| A513 8.8 mm | sine | 2.91 | 1.46 | 0.28 / 0.43 | 0.01 / 0.09 | 0.144° |
| A513 8.8 mm | kink | 7.33 | 3.66 | 0.70 / 1.09 | 0.51 / 0.80 | 0.325° |
| A500 + sun 5 K 28.9 mm | parabola | 10.75 | 5.38 | 1.03 / 1.61 | 0.00 / 0.26 | 0.538° |
| A500 + sun 5 K 28.9 mm | sine | 9.52 | 4.76 | 0.91 / 1.42 | 0.05 / 0.29 | 0.472° |
| A500 + sun 5 K 28.9 mm | kink | 23.96 | 11.98 | 2.32 / 3.62 | 1.68 / 2.62 | 1.062° |
<!-- bow:r2:end -->

**The bow at which each criterion is used up** (bay of 9; the demand is linear in the bow at these
angles, so the script scales from a 10 mm bow):

<!-- bow:limits -->
| Criterion (bay of 9) | parabola | sine | kink | A500 bow 22.1 against the parabola's |
|---|---|---|---|---|
| Rails' offset across = 4.4 (411's criterion) | 11.8 | 13.4 | 5.3 | over, -10.3 mm |
| Blind module: joint used up (1.70 across) | 9.1 | 10.3 | 4.1 | over, -13.0 mm |
| Module's yaw to fit = the gate's 0.15° | 8.1 | 9.2 | 4.1 | over, -14.1 mm |
| B: joint used up (1.70 across, 2.65 along) | 48.1 | 54.3 | 21.5 | within, +25.9 mm |
| B: joint used up with 1.41 along (parts.md's least margin) | 29.9 | 33.7 | 13.4 | within, +7.8 mm |
| A: joint used up (1.70 across, 2.65 along) | 314.6 | 265.8 | 29.3 | within, +292.5 mm |
| A: joint used up with 1.41 along | 167.4 | 141.4 | 17.0 | within, +145.3 mm |

Kink in case A: when the joint is used up (29.3 mm) the tube turns 1.37° between neighbouring rails; a smooth A500 bow turns it 0.10°.
<!-- bow:limits:end -->

By bay size at the A500 limit (parabola; the longer tube's larger bow is offset by its smaller
curvature, so the figures barely move):

<!-- bow:bays -->
| Bay | A500 bow | Rails' offset across (411) | Blind across a pin | B along a pin | A along a pin | Module's yaw |
|---|---|---|---|---|---|---|
| 8 | 19.7 | 8.06 | 4.03 | 1.20 | 0.22 | 0.404° |
| 9 | 22.1 | 8.22 | 4.11 | 1.22 | 0.19 | 0.412° |
| 10 | 24.5 | 8.35 | 4.17 | 1.24 | 0.18 | 0.418° |
<!-- bow:bays:end -->

Reading the tables:

- **411's 9.5 mm** is 4 x bow / L x pitch, the slope at the tube's very end; at the first rail
  (160 mm in) the rails' offset is 8.22 mm (parabola), 7.28 (sine). **It equals 4.4 mm at a bow of
  11.8 mm (parabola), 13.4 (sine), 5.3 (kink).** The A500 bow is over all three: 411's conclusion
  holds for a module placed blind.
- **Why fitting the yaw removes it:** a module is rigid and its two pin rows can be put on any two
  rail positions by yawing it (8.22 mm over the rows' 1,096 mm is 0.43°). What stays is the
  difference between the module's yaw and each rail's yaw, which moves the pins 200 mm off the
  centre line along the tube. In case A the rails turn with the tube, so the difference is half
  the tube's change of direction over one pitch (0.10° at A500): 0.19 mm along. In case B the
  rails stay square to the cell while the module turns 0.41°: 1.22 mm along (the minimax spends
  0.79 mm across to keep it there).
- **Placement yaw** (last column): the module must be set at up to 0.41° (smooth bow) or 0.81°
  (kink) from the cell's axis. The cell's placement gate is 0.15° of yaw and the joint's own yaw
  play 0.23° (bay/sources.md). A module station that places square to its own axis, and relies on
  the tapered nose to slide the module into its holes, cannot reach that yaw by sliding: the
  bow is a fault for it from 8.1 mm (parabola).
- **Sun** (5 K across the tube) adds 6.8 mm: 28.9 mm in all, still inside the joint in case A
  (0.26 mm along) and case B (1.61 mm along).
- **Camber** (the same bow upward or downward) moves the rails' tops, not their places: neighbouring
  rail tops differ in height by the same 8.22 mm and the module tilts with them (0.41°); the module's
  flange and each rail's top then differ by 0.05° (half of 0.10°): nothing for the pins. It does
  mean that the rails' tops are up to 22.1 mm off a straight line between the end rails: a module
  set down at a fixed height, or a rivet set from below at a fixed height, is off by that much
  unless the station senses or complies. Not computed further here (physics, 419).
- Not modelled: twist of the tube (the holes' roll, covered by the 0.8° holder rule), the rail's
  own yaw play in its hole (±0.83°, which case A's "square to the tube" assumes the rail station
  removes), and the rover's and the arm's own errors (398's budget). The bow's demand adds to those.

## R3: the design answers, ranked

The realistic bow (A500, 22.1 mm) exceeds R2's limit as 411 framed it (11.8 mm, parabola) and the
limit for a module placed blind (9.1 mm). The answers, cheapest first:

| # | Answer | Cost | Faults removed (bay of 9) | Side effects |
|---|---|---|---|---|
| 1 | **Sense each module's two rails (their slots or tabs) and place the module at their yaw and offset**; take the 0.15° placement gate relative to the rails, not the cell's axis | software in the module station; no part. Needs a view of both rails' slots before set-down: if the station's sensing does not have it, one 2D/3D sensor at the station (ours: order of US$5-15k, not quoted). Time: a yaw of at most 0.8° is within the arm's motion, ~0 s | every blind-placement fault from smooth bows up to 48 mm (case B) and kinks up to 21.5 mm | none on parts; the joint's along play then carries 1.22 mm of the bow (case B) |
| 2 | **With 1: hold each rail square to the tube where it sits** (rail station sets the rail's yaw from the line through the neighbouring holes, or lets the saddle set it and senses it) | software in the rail station; the holes are already its datum | the along demand drops from 1.22 to 0.19 mm at A500; smooth bows up to 315 mm, kinks up to 29 mm | keeps the joint's tight along margin (parts.md: least 1.41; bay/sources.md: 2.65 against the rail's own 2.61) for the other errors |
| 3 | Widen the play where it is ours: the rail's slot across the tube from 7.1 to ~12 mm, so a blind module takes 4.11 + 0.5 a pin | rail redesign and test; a 12 x 13.5 slot is nearly round, leaving the 13 mm rivet head ~0.5 mm of bearing each side, so the caged plate must carry the head: strength to recheck against the 1.62 margin of the 790 rail | the blind fault up to ~22 mm smooth bow; not a kink; does not fix the yaw, so the module sits up to 0.41° off its rails' square (inside the joint only because the across play grew) | the ±3.65 along is unchanged; more play across also spreads the modules' line across the tube |
| 4 | Buy straighter tube (A513-class 0.76-0.83 mm/m, 8.8 mm, or a contract figure such as L/2000, 5.3 mm) | price premium not published; tubes are standard parts bought by the tracker maker, so a tighter figure is a contract term with its tube mill (Atlas Tube / Zekelman for the reference HSS; Tata Steel NL and Rainbow Steel state they make tracker tubes) plus an arrival check per tube | at 8.8 mm a blind module needs 1.64 of 1.70 across (0.06 mm margin) and still 0.165° of yaw, over the 0.15° gate; at 5.3 mm both pass | depends on a supplier the cell does not control; the cell must still handle the tubes the field ships |
| 5 | A rail that takes up the offset (slides across the tube on its strap until the module's pins seat) | new rail mechanism: more parts, mass and a locking step | blind fault up to its stroke | adds a moving joint to a part designed to be rigid |

**Recommended: 1 with 2.** It costs no part, removes the fault for every smooth bow the standards
allow (and ~10 times more), and leaves the joint's play for the errors it was budgeted for. Add an
in-cell check, from the same sensing, that rejects a tube whose direction turns by more than
about 1.0° between neighbouring rails (the joint is used up at 1.37° in case A; a smooth A500 bow
turns 0.10°; the 1.0° leaves a quarter of the joint for the other errors: ours). It catches
damaged (kinked) tubes, not mill bow.

## R4: what trackers' installation manuals say about a bowed tube

- **Nextracker NX Horizon** (PDM-000176 Rev E, 2022; NX Horizon 2.4 manual Rev C; read 2026-12-09
  via the archive links in `bay/sources.md`): nothing on a bowed or bent torque tube: no shim,
  reject or rotate instruction. The row is aligned "in the north-to-south, east-to-west directions
  and vertically down the row ... within the tolerances defined in the Construction Set"; "Tube to
  tube deflection is measured by comparing angles at the center of tubes"; "If the tube is outside
  of the referenced tolerances, use the pier slots to adjust the height of the BHA". At the tube
  adapter: "Use a pry bar for the alignment hole positioning". Rails: "Insert the module rail
  alignment tab into the torque tube alignment hole ... Level the module rail and torque the
  through bolt" (published).
- **Other makers** (Array DuraTrack, Soltec SF7, generic tracker manuals found): nothing on tube
  straightness found.
- **What this says about frequency**: the manuals treat the row's line as a pier-and-bearing
  alignment, not a tube property, and installers hand-place each module, which follows its rails'
  yaw by eye (case A with a fitted module). A bow within A500 therefore never shows up as an
  installation step. That is weak evidence that it is not a field problem for people, and no
  evidence of how often tubes are bowed. A related figure (pv-tech, one factory's pre-shipment
  inspection): **20 % of tracker components had holes drilled at incorrect spacing**
  ([pv-tech](https://www.pv-tech.org/misaligned-from-the-start-how-quality-assurance-gaps-in-tracker-and-racking-systems-put-solar-projects-at-risk));
  hole places, not bow, may be the larger tube fault for 410's count.

## Assumptions

- The rails' places along the tube are the holes' places (tab in hole) and do not change with the
  bow (the arc is 0.04 mm longer than its chord over a pitch at A500).
- A513's per-3-ft rate is read as cumulative over the length. Read as a local limit only, it would
  allow a smooth bow of ~100 mm over 10.6 m; mills straighten whole lengths, so the cumulative reading
  is the one used.
- Case A assumes the rail station removes the rail's own ±0.83° yaw play in its hole by setting the
  yaw to the tube's direction; case B to the cell's.
- Sun bow uses 411's T2 (ours).
