# Rover cell: how far tracker tube holes stray from their spacing, and what that does to the rails and modules (task 424)

Each rail locates by its tab (12 x 2) in a Ø14 hole on top of the torque tube, ten holes a
section at a pitch of 1,144; each module spans two neighbouring rails. Task 420 left a lead:
one factory's pre-shipment inspection found 20 % of tracker components with holes at incorrect
spacing. This page finds what is published about where tracker tube holes are (R1), what a
realistic hole error does to the rail and the module joint (R2), the answers ranked (R3), and
other hole defects with a published frequency (R4).

    python3 -I docs/rover-cell-tube-holes/holes.py           # every R2 table, ~2 s
    python3 -I docs/rover-cell-tube-holes/holes.py --check   # exit 0: this page's tables match and its claims hold

Basis words as in `library/parts.md`: **published** (read in a public source, linked),
**derived** (computed here from other rows), **ours** (assumed here).

## Findings

1. **No tracker maker, tube mill or inspection firm publishes how far tracker tube holes may
   stray, or how far they do.** The pv-tech item (Intertek CEA, 2026-02-23) gives no distance and
   no part beyond "tracker components"; CEA rates "hole pitch deviation" as an extremely serious
   finding without a figure. The closest published proxy is **EN 1090-2's hole tolerances: ±2 mm
   a hole (class 1), ±1 mm (class 2); spacing of hole groups ±5 / ±2 mm.** Nextracker's tube
   plant drills the rail holes with a **gang drill** (all holes at once from fixed spindles), so
   pitch error does not accumulate the way a fed punch line's would; a tube laser publishes
   ±0.05 mm/m (0.51 mm over the bay of 9's holes).
2. **Along the tube, a realistic hole error does not reach the joint.** A rail that follows its
   hole and a module centred on its two rails leave each pin half the neighbours' spacing error:
   2.50 mm at EN 1090-2 class 1's ±5 spacing, against ±3.65 (1.15 spare; 0.15 against the net
   ±2.65). The joint is used up at **3.65 mm a hole** (2.65 net), and the error does not grow along
   the tube for a fitted module (0.03 mm a pin from a laser's accumulation; 0.20 from a tube 30 K
   warmer than when drilled). Only a module placed blind from one end hole sees the accumulated
   error: used up at 3.65 mm over the 9 pitches (a 30 K warmer tube gives 3.61).
3. **Round the tube, it does.** A hole off the tube's top line by an arc c turns its rail round
   the tube by c / 62 rad, and the rail's top, where the pins are, moves across by **2 c**. With the
   rail following its hole, the joint's ±2.20 across is used up at **1.10 mm a hole** (0.85 net)
   and the tracker maker's rule that a module's two rails be level within 1° at **0.54 mm**. Class
   1's ±2 is over both; class 2's ±1 is within the pins (0.10 spare) but over the 1° rule.
   Counted with each hole normal and its tolerance at 3 σ (ours): **21.6 faults a 1,000 modules for
   class 2 tubes (all on the 1° level rule) and 249 for class 1 (19 of them also at the pins).**
4. **A rail held level and at its place, inside the tab's play, takes almost all of it.** The tab
   has ±0.93 across (0.86°) and ±2.61 along; a rail station that holds each rail level and at its
   nominal place (what the NX manual asks installers to do: "level the module rail") moves the
   rail only by what the hole's error exceeds that play by. Then the limits are **2.03 mm a hole
   across, 1.47 for the 1° rule, 6.26 along**: class 2 tubes give 0.00 faults a 1,000 modules,
   class 1 tubes 6.0 (all on the 1° rule), a class 1 lot as bad as pv-tech's 45.
5. **Recommended (R3): hold each rail level and at its nominal place within the tab's play, and
   fit each module to its two rails as sensed** (no part; the rail arm already holds the rail
   while the strap is tightened). If class 1 tubes are expected, narrow the tab, which is ours,
   from 12 to 10 mm: its play becomes ±1.93 across (±3.90 along) and class 1 tubes give 0.01 a
   1,000 (a pv-tech-like class 1 lot 1.1). Use the rail look to flag holes beyond the limits as a
   check on the supplier, not as a tube reject: rejecting would refuse 24 % of class 1 tubes.

## R1: what is published about hole position on tracker torque tubes

| Source | What it says | Figure | Basis | Link |
|---|---|---|---|---|
| pv-tech, "Misaligned from the start" (Joerg Althaus, Intertek CEA, 2026-02-23) | "At one factory, a pre-shipment inspection revealed that 20% of tracker components had holes drilled with incorrect spacing. If those parts had made it to site, nothing would have lined up, and fixing it would have meant days of rework." | 20 % of components; **no distance, no part named, factory not named** | published | [pv-tech](https://www.pv-tech.org/misaligned-from-the-start-how-quality-assurance-gaps-in-tracker-and-racking-systems-put-solar-projects-at-risk) |
| pv magazine, "Tracking for success" (Althaus and Du, CEA, 2024-08-24) | "even slight imprecisions in critical dimensions such as hole pitch can lead to systematic failure" during installation | none | published | [pv magazine](https://www.pv-magazine-australia.com/2024/08/24/tracking-for-success-with-solar-projects/) |
| CEA racking QA webinar (pv magazine, 2024; the PDF is now 404, read via a search summary) | "Hole Pitch Deviation" listed as a typical production finding, seriousness "extremely high"; a post batch rejected because its hole pitch was offset | none | published (secondary) | [webinar page](https://pv-magazine.com/webinars/racking-and-trackers-quality-issues-in-the-factory-and-design-considerations-for-utility-scale-solar-installations/) |
| Solar Power World, Nextracker's tube plant (2022-10) | "A gang drill makes holes in the torque tube to attach panel rails and other tracker components"; tubes "inspected for field use" | process, no figure | published | [SPW](https://www.solarpowerworldonline.com/2022/10/a-look-inside-the-solar-industrys-newest-us-factory/) |
| EN 1090-2 (prEN 1090-2:2017 draft, Table B.8; the 2008 text has the same values per a reproduced copy) | functional tolerances: position of a hole in a group ±2 (class 1) / ±1 (class 2); position of a hole group ±2 / ±1; spacing between hole groups, general case, ±5 / ±2; hole to a cut end −0 / +3 (+2) | **±1 to ±2 a hole; ±2 to ±5 a spacing** | published (structural steel, not tracker-specific: the proxy) | [prEN 1090-2:2017](https://www.kiip-sofia.com/wp-content/uploads/2017/03/43_e_stf_pren1090-2.pdf) |
| Hong Kong Code of Practice for Structural Use of Steel 2011, §15 | deviation of a hole or group of holes from its intended position relative to each other ≤ 2 mm | ±2 | published (secondary: search summary) | [BD HK](https://www.bd.gov.hk/doc/en/resources/codes-and-references/code-and-design-manuals/suos2011/SUOS2011_section_15.pdf) |
| Tube laser cutter (Jinan Style ST-FC6020T3, 12 m) | positioning accuracy ±0.05 mm/m; repeatability ±0.03 mm/m | 0.51 mm over the bay of 9's holes if it accumulates | published (maker's page, secondary) | [Style CNC](https://co.stylecnc.com/fiber-laser-cutting-machine/industrial-tube-laser-cutter.html) |
| Rainbow Steel (Tianjin), tracker torque tube | length L + 2 mm; no hole tolerance | length only | published | [Rainbow](https://www.tjrainbowsteel.com/solar-tracking-system.html) |
| GameChange Solar white paper | rigid pre-punched designs force "field drilling, cutting ... or realignment"; their torque tube has no alignment holes | none | published | [GameChange](https://www.gamechangesolar.com/_files/ugd/9011e5_2c9cbf1a083b4df2a3cd53a75d29132d.pdf) |
| Nextracker NX Horizon manuals (bay/sources.md [S7]; read by 420) | "Insert the module rail alignment tab into the torque tube alignment hole ... Level the module rail and torque the through bolt"; a module's two rails level within 1°; at the tube adapter "Use a pry bar for the alignment hole positioning" | 1° | published | `bay/sources.md` [S7] |
| Steel, thermal expansion | 11.7 µm/m K: a tube 30 K warmer than when drilled, holes 0.40 mm a pitch apart further, 3.61 over the bay of 9 | 0.40 / 3.61 | derived | - |

Searched without a figure (2026-12-09): Nextracker, Array, GameChange, Arctech, Antai (a page on
"standardized tolerances" with no number) and Chinese tracker-tube suppliers; GB 50205-2020's hole
table (not reachable; its values were not read and are not used); Peddinghaus, Ficep and Voortman
drill and punch lines (no accuracy figure published); installer forums (nothing on tube holes).

**Reading of the pv-tech item (ours):** "incorrect spacing" was found at a pre-shipment
inspection, so it means outside the drawing's tolerance, whatever that was; how far is not
said. The tables below use it in one way only: a lot in which 20 % of tubes (10 holes each) have
a hole beyond the tolerance has 2.2 % of holes beyond it, i.e. the tolerance is 2.29 σ instead of
3 σ. A gross misdrill (a wrong pattern) is not modelled as a spread: the rail look sees it.

**Realistic hole error for design (ours, from the proxy):** ±1 mm a hole (class 2) for a gang
drill in control, ±2 mm a hole and ±5 mm a spacing (class 1) as the loose case, in any direction
on the tube's surface; per hole, not accumulated, for a gang drill.

<!-- holes:r1 -->
| Bay | First to last hole | Laser tube cutter, ±0.05 mm/m, accumulated | per pitch | Tube 30 K warmer than when drilled, accumulated | per pitch |
|---|---|---|---|---|---|
| 8 | 9.152 m | 0.46 | 0.06 | 3.21 | 0.40 |
| 9 | 10.296 m | 0.51 | 0.06 | 3.61 | 0.40 |
| 10 | 11.440 m | 0.57 | 0.06 | 4.02 | 0.40 |
<!-- holes:r1:end -->

## R2: what a hole error does

**Model** (`holes.py`, derived; geometry from `bay/bay_hardware.h`): rails at Y = 160 + 1,144 k,
each with its tab in its hole on top of the tube (radius 62); the rail's saddle is concentric with
the tube and its top 124 above the axis. A hole has two errors: **e along** the tube and **c round**
it (the arc, across the tube at the top). A module rests on two neighbouring rails; each pin has
±3.65 along and ±2.20 across (±2.65 and ±1.70 net of the module's own hole tolerance, as in 420);
the tracker maker asks a module's two rails to be level within 1°.

- **The rail:** along, it moves with its hole by e; round, it turns by c / 62 rad (0.92° a mm) and
  its top moves across by 2 c. **Its yaw does not change**: a round hole and a concentric saddle
  give it no turn about the vertical; the yaw stays the tab's ±0.83° play. (If the rail station
  sets a rail's yaw from the line through its neighbours' holes, as 420's case A, a class 1 hole
  scatter of ±2 across turns it by 4 / 2,288 rad = 0.10°.)
- **P1, the rail follows its hole** (the task's premise); **P2, the rail is held level and at its
  nominal place**, inside the tab's play, so it moves only by what the error exceeds the play by.
- **The module:** *fitted*, centred on its two rails as sensed (each pin takes half the two rails'
  difference); *blind*, at its nominal place (each pin takes its rail's whole error). A module's
  two pins on one rail move together, so a hole error needs **no module yaw**.
- Worst pair: two neighbouring holes off by the same amount in opposite ways.

Along the tube, per hole:

<!-- holes:r2along -->
| Hole off along, each of two neighbours (opposite ways) | Read as | Spacing off | P1 rail moves | P1 pin, fitted | P1 pin, blind | P2 rail moves | P2 pin, fitted | P1 fitted against ±3.65 (net 2.65) |
|---|---|---|---|---|---|---|---|---|
| 0.50 | half of class 2 | 1.00 | 0.50 | 0.50 | 0.50 | 0.00 | 0.00 | within (3.15 spare) |
| 1.00 | EN 1090-2 class 2 hole | 2.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | within (2.65 spare) |
| 2.00 | EN 1090-2 class 1 hole; class 2 spacing ±2 split | 4.00 | 2.00 | 2.00 | 2.00 | 0.00 | 0.00 | within (1.65 spare) |
| 2.50 | EN 1090-2 class 1 spacing ±5 split | 5.00 | 2.50 | 2.50 | 2.50 | 0.00 | 0.00 | within (1.15 spare) |
| 3.65 | the joint's raw play | 7.30 | 3.65 | 3.65 | 3.65 | 1.04 | 1.04 | within raw, over net by 1.00 |
| 5.00 | a gross misdrill | 10.00 | 5.00 | 5.00 | 5.00 | 2.39 | 2.39 | **over by 1.35** |
<!-- holes:r2along:end -->

Round the tube, per hole:

<!-- holes:r2across -->
| Hole off round the tube (arc), each of two neighbours (opposite ways) | Read as | P1 rail roll | P1 rail top across | P1 pin, fitted or blind | P1 rails' level difference (≤ 1°) | P2 rail roll | P2 pin | P2 level difference | P1 pin against ±2.20 (net 1.70) | P2 pin against ±2.20 (net 1.70) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 |  | 0.23° | 0.50 | 0.50 | 0.46° | 0.00° | 0.00 | 0.00° | within (1.70 spare) | within (2.20 spare) |
| 0.50 |  | 0.46° | 1.00 | 1.00 | 0.92° | 0.00° | 0.00 | 0.00° | within (1.20 spare) | within (2.20 spare) |
| 0.93 | the tab's play across | 0.86° | 1.86 | 1.86 | 1.72° | 0.00° | 0.00 | 0.00° | within raw, over net by 0.16 | within (2.20 spare) |
| 1.00 | EN 1090-2 class 2 hole | 0.92° | 2.00 | 2.00 | 1.85° | 0.06° | 0.14 | 0.13° | within raw, over net by 0.30 | within (2.06 spare) |
| 1.50 |  | 1.39° | 3.00 | 3.00 | 2.77° | 0.53° | 1.14 | 1.05° | **over by 0.80** | within (1.06 spare) |
| 2.00 | EN 1090-2 class 1 hole | 1.85° | 4.00 | 4.00 | 3.70° | 0.99° | 2.14 | 1.98° | **over by 1.80** | within raw, over net by 0.44 |
<!-- holes:r2across:end -->

Accumulated along the tube (every pitch off the same way; for the bay of 9):

<!-- holes:accum -->
| Accumulated error, same sign each pitch | Per pitch | Over a bay of 9 (9 pitches) | Pin, module fitted (P1) | Pin, blind from the first hole (P1) | Pin, blind from the middle hole (P1) | Pin, blind, P2 from the first hole |
|---|---|---|---|---|---|---|
| Laser tube cutter, ±0.05 mm/m (published) | 0.057 | 0.51 | 0.03 | 0.51 | 0.26 | 0.00 |
| Tube 30 K warmer than when drilled (derived) | 0.402 | 3.61 | 0.20 | 3.61 | 1.81 | 1.00 |
| 0.25 mm a pitch (ours) | 0.250 | 2.25 | 0.12 | 2.25 | 1.12 | 0.00 |
| 1.0 mm a pitch (ours) | 1.000 | 9.00 | 0.50 | 9.00 | 4.50 | 6.39 |
<!-- holes:accum:end -->

**The hole error at which each criterion is used up**, against the realistic error:

<!-- holes:limits -->
| Criterion | Hole error that uses it up (raw joint) | (net joint) | EN 1090-2 class 2 (±1 a hole) against raw | class 1 (±2 a hole) against raw |
|---|---|---|---|---|
| Along, per hole, P1, module fitted or blind | 3.65 | 2.65 | within, +2.65 | within, +1.65 |
| Along, per hole, P2 (tab's ±2.61 first) | 6.26 | 5.26 | within, +5.26 | within, +4.26 |
| Along, accumulated over a bay of 9, P1 fitted (per pitch x 9) | 65.70 | 47.70 | - | - |
| Along, accumulated over a bay of 9, P1 blind from the first hole | 3.65 | 2.65 | - | - |
| Across, per hole, P1 (pin = 2 c) | 1.10 | 0.85 | within, +0.10 | over, -0.90 |
| Across, per hole, P1, rails level within 1° | 0.54 | 0.54 | over, -0.46 | over, -1.46 |
| Across, per hole, P2 (tab's ±0.93 first) | 2.03 | 1.78 | within, +1.03 | within, +0.03 |
| Across, per hole, P2, rails level within 1° | 1.47 | 1.47 | within, +0.47 | over, -0.53 |
| Across, per hole, P2 with the rail look's ±0.34 kept in the tab | 1.69 | 1.44 | within, +0.69 | over, -0.31 |
| Across, per hole, P2 with ±0.34 kept, level within 1° | 1.13 | 1.13 | within, +0.13 | over, -0.87 |
<!-- holes:limits:end -->

**Faults a 1,000 modules** (fitted modules; each hole's e and c independent and normal, σ from the
tolerance at 3 σ, or at 2.29 σ for a lot like pv-tech's; ours). "Level" is the maker's 1° rule
between a module's two rails: a module riveted to rails 1° apart is twisted by 7 mm across its
400 mm hole span, which this page counts as a fault; whether physics shows it as one is 410's
question. "Any" counts a module once.

<!-- holes:rates -->
| Holes made to (σ each way, ours) | σ | P1: along / across / level / any, a 1,000 modules | P2: along / across / level / any | P2 with a 10 mm tab: along / across / level / any | Tubes rejected if any hole is off round beyond P2's level limit (1.47) |
|---|---|---|---|---|---|
| EN 1090-2 class 2 held (±1 = 3 σ) | 0.333 | 0.0 / 0.0 / 21.6 / 21.6 | 0.00 / 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 / 0.00 | 0.01 % |
| EN 1090-2 class 1 held (±2 = 3 σ) | 0.667 | 0.0 / 19.3 / 249.1 / 249.1 | 0.00 / 0.02 / 6.03 / 6.03 | 0.00 / 0.00 / 0.01 / 0.01 | 24.21 % |
| Class 2 lot like pv-tech's (20 % of tubes with a hole beyond ±1) | 0.437 | 0.0 / 0.4 / 80.7 / 80.7 | 0.00 / 0.00 / 0.01 / 0.01 | 0.00 / 0.00 / 0.00 / 0.00 | 0.76 % |
| Class 1 lot like pv-tech's (20 % of tubes with a hole beyond ±2) | 0.874 | 0.0 / 75.9 / 384.4 / 384.4 | 0.00 / 1.46 / 45.12 / 45.12 | 0.00 / 0.01 / 1.14 / 1.14 | 62.00 % |
<!-- holes:rates:end -->

Reading the tables:

- **Along never binds**: even class 1's ±5 spacing leaves a fitted pin 1.15 mm of the raw 3.65;
  the joint is used up at 3.65 mm a hole, 7.30 mm of spacing, which no published tolerance
  reaches. The accumulated error matters only to a module placed blind from one end (3.65 mm over
  9 pitches; the thermal 3.61 at 30 K is the nearest).
- **Round the tube is the fault**, because the rail turns on the tube and its top is twice the
  tube's radius from the axis: a 1 mm arc at the hole is 2 mm at the pins. P1 fails the pins from
  1.10 mm a hole and the level rule from 0.54.
- **P2 moves the limits by the tab's play**: 2.03 mm (pins) and 1.47 mm (level) a hole. With the
  rail look's ±0.34 left inside the tab (398's share), 1.69 and 1.13: class 2 tubes still pass.
- **Bay size** does not change the per-hole figures (a module sees two neighbouring holes); the
  accumulated ones scale with the pitches (8, 9, 10: R1 table).

## R3: the answers, ranked

Round-the-tube hole errors at realistic tolerances exceed what a rail that follows its hole
leaves the joint (1.10 mm a hole; 0.54 for the level rule). The answers, cheapest first:

| # | Answer | Cost | Faults removed a 1,000 modules (class 2 / class 1 tubes) | Side effects |
|---|---|---|---|---|
| 1 | **Hold each rail level and at its nominal place while its strap is tightened, inside the tab's play (P2)**; sense the rail's roll and place in the rail look already planned (398's L1) | software in the rail station; no part, ~0 s (the rail arm already holds each rail) | 21.6 → 0.00 / 249 → 6.0 | spends the tab's play on the tube: the rail look keeps its ±0.34 only for holes within 0.59 round (class 2 passes at 1.69 / 1.13) |
| 2 | **Fit each module to its two rails as sensed** (420's answer) | software in the module station; no part | the accumulated error for a blind module (up to 3.61 at 30 K; 1.00 under P2) | none |
| 3 | **Narrow the rail's tab from 12 to 10 mm** (the tab is ours): play ±1.93 across (1.79°), ±3.90 along | a change to the rail's blank at the rail maker; no added part or mass | with 1: class 1 6.0 → 0.01; a pv-tech-like class 1 lot 45 → 1.1 | the tab no longer sets the rail's roll within 0.86°: the rail station must (it does under 1); more slip along before the tab bears in the field (3.90 vs 2.61), to check against the strap's hold (265) |
| 4 | **Buy tubes to class 2 hole positions** (±1 a hole, ±2 a spacing) on the tracker maker's drawing, and check lots with the cell's own look | a contract term; price not published | with 1: class 1's 6.0 → 0.00 | depends on a supplier the cell does not control |
| 5 | Reject tubes at receipt (a 10-pin gauge bar, or the cell's own look) | gauge: a fixture and a lift per tube (ours: order of US$5-10k and ~1 min a tube, not quoted); the look: software | the rejected tubes' faults | **rejects 24 % of class 1 tubes** (0.01 % of class 2) at P2's 1.47 limit: a lot gate, not a tube gate |
| 6 | Widen the rail's pin slot across (7.1 mm) | rail redesign; the 13 mm rivet head then bears on less (420's R3, item 3) | across only, not the level rule | not recommended |

**Recommended: 1 with 2**, adding 3 if class 1 tubes are expected; with 1 the class 2 tube costs
nothing, and the rail look's measured hole positions give the supplier check of 4 for free. A tube
is worth refusing only for a gross misdrill (a hole beyond 6.26 along or 2.03 round, or missing),
which the rail look sees before the rail goes on.

## R4: other hole defects with a published frequency

| Defect | Published frequency | Size against the tab (12 x 2 in Ø14: 1.0 mm a side across, 0.93 round) | Blocks a tab? | Source |
|---|---|---|---|---|
| Hot-dip galvanizing problems | "more than 50% of components that had been hot-dip galvanised showed surface issues" (one project audit) | not sized | not from that figure | [pv-tech](https://www.pv-tech.org/misaligned-from-the-start-how-quality-assurance-gaps-in-tracker-and-racking-systems-put-solar-projects-at-risk) (published) |
| Zinc in holes | a photo of a threaded hole "clogged with excess zinc"; no frequency | a normal coating is 0.045-0.09 mm a side (the AGA's 0.09-0.18 mm on a diameter) | a normal coating: no (0.1 of 1.0 mm); a drip or run: yes, if over ~1 mm | pv-tech (published); [AGA](https://galvanizeit.org/knowledgebase/article/sizing-clearance-holes-for-hdg-fasteners) (published) |
| Zinc ground off at holes | "coating flaked off near a bolt hole"; "overzealous grinding" stripped zinc; no frequency | - | no (corrosion, not fit) | pv-tech (published) |
| Burrs in drilled or punched holes | none found | not published for tubes; ours: of the order of 0.1-0.3 mm on a 3 mm wall | no, under 1.0 mm a side | ours |
| Ovality at the hole | none found | - | not known | - |
| Braces not tightened (fixed-tilt, India) | "around 10% of the tables" | - | not a hole defect | [pv magazine India](http://www.pv-magazine-india.com/2020/05/06/problems-observed-in-solar-module-mounting-structures-in-india/) (published) |

The rail look that finds the hole (398's L1) also sees a plugged one; a zinc run is cleared by a
drift, which is the manual's own remedy for holes ("Use a pry bar for the alignment hole
positioning").

## Assumptions

- The rail's saddle is concentric with the tube, so a hole's round error turns the rail; the
  saddle's 0.5 mm of play (bay/sources.md) is left out (it adds to the tab's play).
- A hole's errors along and round are independent, normal and alike in size; its tolerance is
  3 σ (2.29 σ for the pv-tech lot). The holder takes any error common to all ten holes (a
  turned tube), so only hole-to-hole scatter counts.
- EN 1090-2's "spacing of hole groups" is read with each rail hole as a group of one; its values
  are from the 2017 draft (the 2008 text, read via a copy, agrees).
- The 1° level rule is the tracker maker's installation rule, counted here as a fault; the
  module's own twist under it is not modelled.
- Modules are fitted to their rails in the fault rows; blind modules differ only in the
  accumulated case.
