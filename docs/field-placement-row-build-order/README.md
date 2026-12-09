# How a tracker row is built out from its drive, and how the rover sets every bay (task 416)

A desk study. Nothing in the code, envelope, site model or bay changes. Every length, margin and share
below is printed line by line by one command (stdlib only, < 1 s, exits 1 if a reproduction of a library figure fails):

```
python3 -I docs/field-placement-row-build-order/row_build.py
```

**Answer.** The makers whose manuals we read all build a row **out from its drive**: the drive goes on its
pier first, then the first tube on each side of it, then the tubes outward toward both row ends. Built
that way with our bays, the rover sets **every bay of a row: 10 of 10 (100 %), against 9 of 10 today**.
No bay is left to people. The drive itself is set by people before the rovers come, as the piles are, but
it is not a bay. This needs no change to the piles' kind or to the tracker's standard parts. It does
change three of our own things: which end of the bay carries the swaged neck, the joint the controller
senses, and the row order in the site model. At the reference site the 149 modules a day now set by the
row-end crew move into the figure: 1,332 → about 1,481 rover-set modules a day (+11.2 %). This is read from
the site model's own outputs, not re-run.

One finding is stronger than "possible". A row whose drive stands mid-row **cannot** be built from one
end with sleeve or swaged joints. The bay just short of the drive would have to slide back into the
placed bay and forward into the drive's adapter at the same time, and no single sliding move does both.
The site model's "built from the south end" therefore does not fit a real row.

## R1: how rows are built, from the makers' documents

Pages are the documents' own. For a Scribd copy it is the page label in the archived text layer.
"Silent" means the document says nothing on that point.

| Maker, product, document | Where the drive sits | What goes on first | Tube order and direction | First tube to the drive (part, fit, fasteners, male end) | Tube or modules across the drive | Spans beside the drive / at row ends |
|---|---|---|---|---|---|---|
| **Nextracker NX Horizon 2.4.1**, Installation Manual PDM-000176 Rev B, Mar 2019 ([archived copy](http://web.archive.org/web/20260210025351/https://www.scribd.com/document/499460807/A-23-1-PDM-000176-NEXTracker-NX-Horizon-2-4-1-Short-Rail-Installation-Manual-Rev-B)); Rev C has the same wording ([archived](http://web.archive.org/web/20260329165945/https://www.scribd.com/document/759091630/NEXTracker-NX-Horizon-2-4-Installation-Manual-Rev-C)) | On the motor pier (Task A, Fig. A-1, p. 11). The 99 kg slew drive assembly sits on the slew drive mount, motor pointing east (B.2, p. 13) | Piers (A, p. 11), then the slew drive (B, pp. 12-14), the motor (C, p. 15) and the bearing housings (D, pp. 17-19), then the torque tubes (E, p. 20) | "Starting at the slew drive …" (E.1, p. 20). "Moving from the slew drive outward, slide the swaged end of the torque tube into the non-swaged end of the adjacent torque tube" (E.2, p. 21). Tubes weigh 67-105 kg (p. 21) | The **torque tube adapter (TTA)** is part of the slew drive assembly. The tube's **swaged (male) end goes into the TTA** (female). 8 blind rivets per TTA joint, 16 a row (p. 20); 6 rivets per tube-to-tube joint (Fig. E-3, p. 22). Every tube's swaged end points inboard | **No tube crosses the drive**: one tube on each side goes into the TTA (p. 20). **No module crosses it**: "the first module rails on either side of the slew drive assembly" are a different type (H.1, p. 38) | Silent (the "Construction Set"). Bearing positions are set from the slew drive and the row end to ±6.3 mm (F.1, p. 27). The row-end tube ends at a damper mount (Table 1-2, p. 8) |
| **Nextracker NX Horizon 2.4.1.18**, tracker details, sheets M-101 and M-102, Green and Gold Energy (Hay), 2021-07-09, NSW Planning Portal PPSWES-167 ([pdf](https://apps.planningportal.nsw.gov.au/prweb/PRRestService/DocMgmt/v1/PublicDocuments/DATA-WORKATTACH-FILE%20PEC-DPE-EP-WORK%20PPSWES-167!20230529T061854.465%20GMT)) | 76-module tracker "7-8-8-8-7-**M**-7-8-8-8-7": drive at the centre (p. 1). 38-module tracker "-**M**-7-8-8-8-7": drive at one row end (p. 2) | Silent (drawing) | Silent | "Torque tube adaptor" drawn at the drive. SPC (controller) and its panel mounted on the TTA's south side (p. 1) | No modules across the drive: a 1.813 m gap at the drive (p. 1; our reading of the dimension) | Piers at 8.875, 18.066, 27.257, 36.449 and 44.512 m from the motor. That gives **8.875 m beside the drive** (a 7-module bay), 9.191 m interior and **8.063 m at the row end** (a 7-module bay); module pitch 1.128 m (pp. 1-2) |
| **Trina Agile 1P**, Assembly Manual AM rev 1, 2021-07-23 ([archived](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf)) | On the motor (central) post, at the tracker's centre ("measured from the center (slewing drive) till the end", p. 24). Double-row: motor on one row, a transmission bar to the other (p. 5) | Posts (pp. 15-18), then the slewing drive supports and drive on the motor post (5.1, pp. 19-20). Bearing supports are aligned to the installed drive (5.2, pp. 20-21) | "The assembly of the tubes begins with those located on both sides of the Slewing Drive" (5.3.2, p. 22). "… continue from the central tubes … towards the ends of the tracker" (5.3.4, p. 23). Tubes are lowered from above by forklift (p. 23) | Tube **bolted** to the drive with Ø16 mm 10.9 screws and Loctite (p. 22). Tube to tube: a **butt joint in a joining clamp**, at most 2 mm between tube ends (p. 24). There is no male or female end | Tubes stop at the drive on each side (p. 22). Purlins (and so modules) start at a set distance from the drive's axis and run outward on either side (p. 29) | Silent ("construction drawings"). Central post: ±10 mm height, ±1° N-S (pp. 16-17) |
| **Arctech SkyLine**, Installation Manual v1.0, project copy 2021 (Gera PV Nova Cruz), manual pp. 31-60 ([archived](http://web.archive.org/web/20261122002350/https://www.scribd.com/document/536100177/2021021906-BR-Gera-PV-Nova-Cruz-2-587MW-Skyline-Installation-Manual-20210702-V1-compressed-1-31-60)) | At the centre ("center (slew driver)", §3.4.2, p. 31) | Silent in pp. 31-60 (the drive is installed before the tubes: the first tubes go onto it) | "Torque tubes should **always be installed starting from the center (slew driver) working outward**. Starting with the slew driver torque tube on each side of the slew drive" (§3.4.2, p. 31). Modules too: "from center slew drive working outward" (p. 44) | A **750 mm stub** ("slew driver torque tube" D133 x 5.75, 13.06 kg) is bolted to each side of the drive, 14 M16 x 25 bolts a node (pp. 31-32). Tubes (D133 x 3.0 x 11,100 / 9,400) join the stubs and each other in **clamshell connectors**: upper and bottom halves, butt joint, no male or female end (pp. 32-33) | Stubs on each side, so no tube crosses the drive (p. 31) | Silent |
| **PVH AxoneDuo**, Installation Manual AXD-PVH-AS-MAN-0001_A9, rev 9, 2023-03-08 ([archived](http://web.archive.org/web/20261122002355/https://www.scribd.com/document/671463280/AXD-PVH-AS-MAN-0001-03-A9-Installation-Manual-EN-ES-6)) | Motor support on the wings of the **central post** (§2.1.4, p. 14). Two rows | Posts, then the drive assembly (slew drive, motor and its tube) set as one pre-assembled piece (Step 3, pp. 37-38) | "The installation of the torque tube is carried out **starting from the tube already installed on the SlewDrive**" (Step 4, p. 39). Tubes are lifted onto open post heads from above (pp. 39-41) | Tube **riveted through the slew drive's crown**, 6 rivets, at most 0.5° between the two sides of the crown (§3.1, p. 19). A **splice sleeve** sits loose on each new tube "at the part … closest to the motor" (p. 39), so the new tube's inboard end is the sleeve over the placed tube | **One tube passes through the drive** (p. 19) | Silent (Ref. [1]); posts ±40 / ±20 mm (§4.1) |
| **Huading HDYJ230006**, 1x10 flat single-axis sample installation manual ([pdf](https://downloads.kingdomsolar.co.uk/downloads/SOL132-Solar-Tracker-System-SPEC.pdf)) | Driving column "centered and symmetrical" (§3, p. 5) | Driving column (§3, p. 5), ordinary columns set from it (§4, p. 6), reducer (§5, p. 7) | Main-axis tubes after the reducer (§6, pp. 8-9) | Tubes **bolted to the reducer**, 16 M16 x 35 (BOM, p. 3); square 140 x 140 x 2.5 tubes in hoops (p. 3) | Tubes stop at the reducer: two 4 m tubes beside it (p. 3) | Silent |
| **GameChange Genius** | Installation manual **not found readable** (a [2026-04-16 copy](https://www.scribd.com/document/1063293142/GameChange-Solar-Install-Manual-Genius-Tracker-TF-2026-04-16) is behind Scribd and not archived) | Silent | Silent | [White paper, Aug 2025](https://www.gamechangesolar.com/_files/ugd/9011e5_2c9cbf1a083b4df2a3cd53a75d29132d.pdf): tube segments join by "a swaged end or splice plates" (p. 9); the Genius uses an adjustable friction squeeze splice on unpunched tubes (pp. 10-11) | Silent | 9.198 / **7.979 at the drive** / **6.90 at the ends** (library `field.md`, run 171; not re-read here) |

Not in the table, for want of a page: Soltec SF7's quick guide ([Scribd](https://www.scribd.com/document/408252150/Quick-Guide-Installation)) was not readable and is not archived, so on Soltec this study is silent. Its full manual comes only with a supply contract.

**What the sources agree on.** The drive goes on first, on its own pier, and it is the most tightly
set post: Trina's central post is held to ±1° and ±10 mm, against ±3° and ±20 mm for the others. Every
manual that states an order builds outward from the drive (Nextracker, Trina, Arctech, PVH). The joint
at the drive is a standard part of the drive: Nextracker's TTA takes the tube's **swaged (male) end**;
Arctech uses bolted stubs, Trina and Huading bolted flanges, and PVH runs one tube through the crown.
Modules never cross the drive; Nextracker leaves a 1.813 m gap there. Where a maker gives spans, the bay
beside the drive and the bay at each end are short ones (Nextracker 8.875 m and 8.063 m, both 7-module
bays). **Nobody states the spans in a manual**: they are in each project's drawings.

## R2: each placement in a row built out from the drive, with our bays

**The row.** The drive sits at the row's centre on its motor pier. Bays grow outward on both sides: the
reference row's 10 bays are 5 a side. Our matched pile plan stays: one pile per bay, 0.5 m before the
bay's outboard end. The joint follows Nextracker, since ours is already its swaged joint (`field.md`):
**each bay's neck leads, pointing at the drive**, and goes into the placed bay's plain end, or into the
TTA for the first bay. The TTA mouth is taken at a = 0.84 m from the drive's centre (range checked
0.40-0.91, ours). That reproduces the drawing's 1.813 m module gap, 2 × (a + 0.065).

**The rover's zone.** The library's entry band [-2.600, +3.749] m about the rover's final centre, plus
the 0.40 m drive home, plus 0.225 m to each pile centre, reproduces the envelope's 7.20 m. It also
reproduces `field.md`'s three entry statements; all are checked in the script's sections 1-2. For the
heading "away" the script uses the exact mirror, which is conservative.

| # | Placement | Entry: pile-free (≥ 7.20 m) and the least margin to a pile | The drive against the rover and the bay (C16 50 mm, stop error 0.134 m) | Today's insertion | What the bay must differ in |
|---|---|---|---|---|---|
| 1 | **First bay onto the drive, north side** (9) | Motor pier to own pile 10.856 m (10.416-10.926 over a). Enters heading either way; least margin +0.434 m (own pile, heading toward) | Carried modules to the drive body 1.025 m at a = 0.84 (0.585 at a = 0.40), margin +0.401 at worst. Rover body to the drive ≥ 1.309 m. Nothing of the drive stands past the TTA mouth | **Mirrored**: the same axial slide, but the carried neck goes into a socket. The socket is a rigid TTA set to the row's design slope, so it has no gravity rise (a placed end has 1.12-2.24°) | Neck at the inboard (south) end |
| 2 | **First bay onto the drive, south side** | As 1, mirrored | As 1 | As 1 | Neck at the north end: today's bay as built |
| 1-2 (8) | The same with an 8 | 9.712 m (9.272-9.782). Enters **heading away** from the joint (margin +0.839); heading toward is blocked by its own pile (−0.710) unless the grips are mirrored | Same as the 9 | As 1 | As 1-2 |
| 3 | **Bays extending north and south** | Pile pitch 10.516 m (9) / 9.372 m (8), margin +3.316 / +2.172 over 7.20. 9: both headings (least +0.434); 8: heading away (+0.839) | — | **Mirrored**: the new neck goes into the placed plain end. The pair, its clearance c and its capture are today's; the controller senses the bore instead of the neck | Neck inboard: two hands of bay, one for each side |
| 4 | **Bay beside the drive** | Same as 1-2: in our row, the bay beside the drive is the first bay onto it. Its span (motor pier to its pile) is 10.856 m (9) or 9.712 m (8), against Nextracker's 8.875 m | — | — | An **8 beside the drive** keeps that span below our 10.516 m pitch, as Nextracker shortens its bay there (recommended; the maker must agree) |
| 5 | **Last bay at each row end** | Same as an interior bay: its own pile 0.5 m inside the row end, span = its pitch. Nothing stands beyond it, so the row end costs the entry nothing | — | Mirrored, as 3 | Its outboard plain end is the row end (Nextracker's end damper mount, p. 8) |

**Today's model against these cases.** The rover can do every one of them geometrically. The scene and
controller cannot yet: they insert only a carried plain end over a placed neck, and they have no drive.
That gap, not a physical limit, is what R3 has to close.

## R3: the ways, each checked with the rover's numbers and C16

**For the drive-out build** (cases 1-5), the only thing the rover cannot do today is the neck-leading
joint, against a placed bay or against the TTA:

| Way | Piles | Tracker parts | Bay | Controller and scene | Rover | Verdict |
|---|---|---|---|---|---|---|
| **A. Nextracker's convention: neck leads, standard female TTA** | Matched plan unchanged; the motor pier at the drive | **None changed** (a TTA in our 124 x 3.0 size is assumed sold) | Two hands: neck south for bays north of the drive, neck north for bays south. The 8 enters heading away (or mirror its grips: 2/6 counted from the leading end, margins +0.434 / +0.090) | The bore is sensed instead of the neck (`field.md`'s error budget already names "bore centre, axis, rivet-hole roll"). The joint geometry's roles are swapped. A rigid placed end at the drive | Nothing | **Adopt**: it changes no standard part |
| B. Keep the plain end leading; a male-spigot adapter on the drive | As A | **A non-standard drive adapter** (male spigots both sides) | Still two hands: growing both ways flips the leading end on one side | The interior insertion is unchanged; the drive is a new placed end | Nothing | Works, but changes a tracker part; drop it unless A's sensing fails |

**The owner's two ways** (2026-12-09) matter only for a row built from one end, where the first bay has
nothing to join. Both were checked:

- **The row's last pile placed further out.** With our bay's own pile at 10.116 m, the rover needs the
  end pile at most 2.483 m from the bay's end (heading toward the row end), so an end span of at least
  7.633 m.
  - Nextracker's 8.063 m already fits (end pile at 2.053 m, margin 0.43 m).
  - GameChange's 6.90 m does not: its end pile moves out 0.733 m.
  - The cost to the structure: a tube cantilevered past its last pile, and an end span above
    GameChange's in the row-end wind zone where makers shorten spans and add dampers.
  - Who must agree: the tracker maker (its row-end and wind design, UL 3703 listing), the project's
    structural engineer of record (the stamped drawings) and the pile designer.

  The pile plan alone does not give the first bay a joint. It still needs way (c) below.
- **The rover's profile and movement changed.** The pile-free length each candidate needs, against the
  published 6.90-8.063 m:

  | Candidate | Needs | Against 6.90 / 8.063 | Cost |
  |---|---|---|---|
  | Today's form | 7.200 | −0.300 / +0.863 | — |
  | Masts at hold_4/6 (2.288 m apart), body 2.912 m | 4.912 | +1.988 / +3.151 | Carried 9's overhang 4.164 m: grip stress 96.0 MPa (x1.90) and first mode 3.37 Hz (from 6.40), so every settle on that mode about doubles (ours). Mass not estimated |
  | Crab entry, wheels steered 90° | 6.050 | +0.850 / +2.013 | Sideways 1.075 m at the tip-limited 0.578 m/s²: 2.73 s + 2 x 1.0 s of steering = 4.73 s, against the 5.60 s entry. Steering ±90° instead of ±35°: new units (today 72-91 kg); the wheels stand 0.27 m outside the 1.29 m body when turned. Mass not estimated |
  | Crab at today's 35° lock | 7.585 | −0.685 / +0.478 | Worse than the S-curve |
  | Bay lifted over the pile tops, body still on the line | 7.200 | as today | It does not help: the body, not the bay, needs the gap |
  | Side reach from the aisle (body never on the line) | 0 | — | Side-shift 1.075 m instead of ±0.245. Static tip 5.69 against 1.33 (dynamic not checked). The bay is no longer centred over the rover, which reverses the owner's decision of 2026-12-02/03 |

  **Weighed:** the pile way costs the rover nothing and costs us one pile placed differently. The rover
  ways cost mass, seconds or an owner's decision. On a drive-out row neither is needed.

**The rest of the list, for a one-end row:**

- (a) **A pile plan of ours at the ends and beside the drive.** Already met by the matched plan: section
  6 of the script, and cases 1-5 above. Why the published short end spans need not bind the entry: our
  bays are 10.6 m and the piles under them are ours. What they do bind is the structure. Our interior
  pitch (10.516 m) is already above the published 9.19 m (1.332x the moment, `field.md`), and the row
  ends see the highest wind. The shortest end span the rover allows is 7.389 m: an 8 with mirrored grips,
  heading away, its own pile 2.483 m inside the end. That is 0.674 m below Nextracker's 8.063 m and
  0.489 m above GameChange's 6.90 m.
- (b) **A first bay set on its supports with no insertion.** A new move: sense the two saddles, set the
  bay down, let the next bay's slide absorb the along-row error (≥ 400 mm stroke). It gives the first bay
  to the rover in a one-end row with a drive at the row end (Nextracker's 38-module tracker) only. It
  cannot get past a mid-row drive.
- (c) **An entry along the row's line.** The body passes every point up to 7.908 m, so an end pile on the
  line within 8.13 m blocks it (site README, task 339). Not needed: the aisle entry fits.
- (d) **An end support off the line, or driven after the bay is set.** Off the line: two posts at least
  1.55 m apart under a beam above the 0.85 m body. That is a non-standard part, plus a pile, at every row
  end. Driving the pile after the bay is set fails, because a pile rig's mast cannot work under a set
  bay's modules (ours).
- (e) **A change to the rover's entry.** The crab entry above. Not needed.

## R4: the share of bays the rover sets

| | Bays a row | Reference site (2,288 rows, `row_bays` 9/8 alternating) | Rover-set modules a day (the figure) |
|---|---|---|---|
| Today (one-end build, the first bay by a crew) | 9 of 10 (90 %) | 20,592 of 22,880 bays. The crew's 2,288 first bays are each a 9: 10.59 % of the 194,480 modules by count (the README prints 10.1 %, as a rate) | 1,332.2 |
| Built out from the drive (way A) | **10 of 10 (100 %)** | **22,880 of 22,880** | **≈ 1,481 (+149, +11.2 %)** |

**Left to people: none.** No bay of the row is left: the drive's two first bays insert into the TTA, and
the last bays are interior bays. People still set the slew drive before the rovers arrive. Nextracker's
drive assembly weighs 99 kg; it is tracker hardware, like the piles, not a bay, and the site model counts
neither. Separately, `field.md`'s bound for dipped ground (≤ 0.4-1.0 % of bays, run 312) is unchanged:
that is a placement fault, not the row order.

**The gain, by the site model's own sensitivity** (not re-run). The cell binds: "placing halved" gives
+0.0 % (`--levers`), and the crew's own 300 s or 1,200 s moves the figure only +0.1 / −0.3 %. So the
crew's 149 modules a day become the rovers', and the figure goes from 1,332 to the site's whole 1,481. The
days to build the site stay at 131.3. The row-end crew of 3 a shift goes, so the site needs 7 people a
shift instead of 10. Modules a paid person-hour go from 13.5 to 19.2 for the site, and from 17.3 to 19.2
for the system's own work.

## R6: what to adopt, and what each program changes, in order

**Adopt:**
- Build each row **out from its drive**: the drive at the row's centre on its motor pier, set first by
  people with the piles.
- Use **Nextracker's joint convention**: the neck leads, pointing at the drive, and the drive keeps its
  standard female TTA.
- Keep the matched pile plan everywhere: one pile per bay, 0.5 m before its outboard end, the last pile
  0.5 m inside the row end.
- Put an **8 beside the drive** on each side; the drive span is then 9.712 m.
- Ask the tracker maker to agree two spans: the drive span, and our end span of 9.372-10.516 m against
  its 8.063 m.

1. **Field model and controller (Program 3), first, because the fault count is its measure.**
   - The joint with its roles swapped: the carried neck into a placed bore, and the bore sensed in place
     of the neck.
   - The drive as a placed end: a rigid TTA at the design slope with no gravity rise; its roll and
     along-row position set by the drive pier.
   - The 8 entering heading away from the joint, or its grips mirrored.

   **New cases for the placement fault count:**
   - (i) a bay onto the TTA, north and south, 9 and 8;
   - (ii) the neck-leading insertion into a placed plain end, 9 and 8, at today's spreads;
   - (iii) the TTA's roll error, which PVH holds to 0.5° across the crown; our rivet-hole capture is ±0.40°;
   - (iv) the TTA's along-row and height position, from the central post's ±50 mm and ±10 mm (Trina);
   - (v) C16 to the drive's body, motor and controller at the hand-over (least +0.401 m here, so a check,
     not a likely fault);
   - (vi) the last bay at a row end, where no next pile stands beyond it.
2. **The bay's ends in the cell (Program 1).** Two hands of every bay type: the tube is loaded with its
   swaged end at either end, and the modules keep one orientation. The other route is one hand with the
   rover turning the bay, which flips the modules east for west and changes the string wiring; not
   recommended. The envelope's `bays` gain a hand (or the leading end's name).
3. **The site model (Program 5).**
   - Row order: from the drive outward, both sides. With one rover to an aisle, that means one side then
     the other, or alternating sides.
   - Every bay by the rovers: drop the row-end crew and `row_end_set_s`.
   - Note the drive set ahead of the rovers; it is not modelled, like the piles.
   - Rewrite "Who sets a bay" and "Left to people".
   - Check that the cell's hand sequence costs it no time.

## R5: rows that share one drive line (linked rows)

Array's DuraTrack HZ v3 links up to 32 rows to one motor through an articulating driveline, with a
rotating gear drive in each row ([AES spec sheet](https://www.aes.com/sites/default/files/2021-10/Appendix%202-2.%20Array%20Technologies%20DuraTrack%C2%AE%20HZ%20v3%20Tracking%20System%20Specification%20Sheet.pdf), p. 3).
Trina's Agile 1P joins two rows' slewing drives with a transmission bar (Agile manual, pp. 5, 29). PVH's
AxoneDuo is likewise two rows (p. 14). Each row still has its own gear at a fixed point, with tubes going
out from it, so the drive-out build and every case of R2 stand. What differs is the aisle: a driveline or
transmission bar crosses every aisle at the drive's position. Installed before the bays, it cuts each
aisle in two, and rovers must reach each half-row from its own corridor end. Installed after the bays,
the aisle stays whole. Either way the rover never crosses a driveline laden, so the site model's route
must stop at the drive line.

## Assumptions and limits

- The TTA's mouth is 0.40-0.91 m from the drive's centre, with 0.84 m as the design value. It is ours,
  from the 1.813 m gap. The drive body is ±0.15 m along the row (ours), and no drive part stands past the
  TTA mouth.
- A Nextracker TTA in our 124 x 3.0 tube size is assumed to exist; none was found.
- "Heading away" uses the mirrored band, including the 0.40 m drive home. That is conservative and
  matches `field.md` at the design pile offset.
- Neither spans nor tube direction come from a GameChange or Soltec manual: none was readable.
- Structural checks of our drive span and end span (wind, torsion, galloping) are not done here. They are
  the tracker maker's.
