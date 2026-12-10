# What holds a tacked module still until its finish rivets are set (task 443)

A desk study for the physics task that will make the tack a joint. It changes no physics, plan, layout
or fault row. `tack.py` (standard library) holds every figure:

    python3 -I docs/rover-cell-tack-hold/tack.py --check   # prints R1-R3, exits 0 while the headline figures hold

Tags: **published** (link with page/table), **derived** (arithmetic in `tack.py` on published or library
figures), **ours** (an estimate, with one sentence of reasoning). Coordinates: x along the rail (across the
tube), y along the tube; holes 2, 3 on the module's outer rail (y = 0), 0, 1 on the shared rail (y = 1,096),
0 and 2 at x = −395, 1 and 3 at +395 (line K's numbering, `docs/rover-cell-line-k/`).

## Headline

- **The tack's hold rests on a number nobody publishes: the clamp a set bulbing rivet retains.** With no
  clamp (the only defensible design value today) the tacked module is held by friction on its four clips,
  **64-95 N** (μ 0.20-0.30 on 317.8 N), a third to a half of the **194 N** physics gives it today (μ 0.61,
  an aluminium/mild-steel figure). Once it slips it moves until a rivet body bears: **±3.65 mm along the
  tube** (up to 7.1 mm one way if the tack was set off centre in the 13.5 mm slot), **±1.45 mm across**.
- **Lift is the weak side, not slip.** At the site's 12 m/s gust (437's coefficients, upper end) an untacked
  corner unloads at **0.89** of the gust's force for every pattern (cp 0.25 c across, outside the rivet
  span). Today's outer-rail tack keeps the module from tipping at **1.51** under the gust alone, but **not
  under the gust plus the finish rivet's capture push (0.80; it tips from a 9.5 m/s gust with the push in place)**; one tack tips under the gust alone (**0.89**).
  The **diagonal** tack cannot tip without pulling a tack out: **5.13** in the same case. Its untacked
  corners still unload and twist up (the module is twist-soft, 427).
- **The 20 kN pull never reaches the module:** the nose reacts it against the rivet head, inside the tool.
  What reaches the module is the arm's push, and only if the tip lands on the flange, plus the float's
  ≤ 25 N side force and ≤ 46 N upward force while the tip is captured.
- **Slip under the gust holds without any clamp** (2.27-2.81 for all patterns). The capture side force does
  not (0.46 with clamp 0): the module, not the float, moves, by at most the ≤ 1.4 mm the tip captures, and
  toward its hole. A retained clamp of **106 N** a tack (outer rail) or **14 N** (diagonal) holds every slip
  case at margin 1. **One tack never does**, at any clamp up to the sleeve's 7.12 kN: the module turns about it.
- **Answer to the intent:** the tack cannot be left out of physics. The outer-rail pattern is unsafe in a
  12 m/s gust at the moment a finish rivet is captured. The diagonal is the robust pattern on these numbers,
  but 319 rejected it on time. One tack is unsafe.

## R1 The tool's push on the stack while it sets from below

| Figure | Value | Basis | Source |
|---|---|---|---|
| Push before the pull (seat nose and rivet head) | 50-150 N | ours | No maker publishes a seating push for a robot-held tool. The body (≤ 0.260 in = 6.60) slides freely in its 0.261-0.272 in hole ([Howmet Auto-Bulb brochure 2023](https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf), p. 4, ABP-4U8 table), so seating needs little force; a robot program presses lightly to be sure of contact. |
| Float's permitted axial force (not binding) | 3,000 N | published | [SCHUNK AGE-F-XY-063-1](https://schunk.com/us/en/p/000000000000324940) data as read in 349 (`library/mechanisms-and-fastening.md`, "XY float"); the product page loaded here shows ±4 mm and return force 12/25 N, not Fd |
| Where the seating push goes | into the rail via the rivet head and the captive 24 x 20 plate (292); into the module only if the tip misses its hole | ours | our own joint design (the owner: the rail and its fasteners are ours): stack rail / clip leg / flange / clip leg, `docs/rover-cell-rail-790/` R3 (287) |
| Side force on the flange while the 45° tip is captured | ≤ 25 N | published | [SCHUNK AGE-F-XY-063-1](https://schunk.com/us/en/p/000000000000324940): "Compensation XY: ± 4 mm", "Max. return force with integrated spring: 25 N" (technical data); tip 45° and capture ±1.4 mm derived in 381 from the drawing in [Howmet Auto-Bulb brochure 2023](https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf), p. 4 |
| Upward force on the flange while captured | ≤ 46 N | derived | 25 N x (cos 45 + μ sin 45)/(sin 45 − μ cos 45) with μ 0.30 (R2), `tack.py` R1 |
| Peak during the set (mandrel break) | ≤ 16 kN; tool cap 20 kN | published | ABP-4U8: none published (287). Nearest stainless/steel bulbing ¼ in: GESIPA G-Bulb 6.4, "mandrel breakload of max. 16 kN", mandrel Ø4.25 ([gesipa.com, art. 1433928, technical data](https://www.gesipa.com/products/g-bulb-blind-rivets/1433928-g-bulb-blind-rivets-steelsteel-dome-head-64-x-13/)). Huck BV4500-118 "Pulling Force: Adjustable up to 20 kN", stroke 30 mm, 2.5 kg ([Böllhoff/Huck data sheet, p. 1](https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf)) |
| Does the pull pass into the module? | **No**: the nose (anvil) bears on the head with the reaction to the mandrel's pull; the stack is squeezed between head and bulb; the net force on rail and module is the arm's push only | published | US 7,313,851 B2, detailed description of FIG. 1-2: "an equal and opposite reaction force that is imposed upon the anvil housing", measured by a load washer between the tool and the anvil ([patent](https://patents.google.com/patent/US7313851B2/en)); Huck Magna-Lok installation sequence ([brochure 2023, p. 3](https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Magna-Lok_Brochure.pdf)) |
| Impulse at mandrel break | ≤ 5.0 N s up into the joint being set (the tool recoils down) | ours | Upper bound: strain energy of the Ø4.25 mandrel (GESIPA, link above) over 40 mm (ours: bulb to jaws) at 16 kN with E 193 GPa (ours: austenitic stainless, low end), doubled for the tool frame (ours: frame as compliant as the mandrel), is 3.74 J; all of it into the tool (2.5 kg, Böllhoff p. 1) and float (0.78 kg, 349) gives J = √(2mU) = 5.0 N s. Real tools dissipate part of it in the drive. |
| Peak of that impulse | 5.0-19.8 kN over a 2-0.5 ms release (ours) | ours | The release time is not published; against the rail strap's 11.0 kN preload (ours: 265's M8 at 17.6 N m with K 0.20, `library/parts.md`) the margin is 0.56-2.22. It acts on the rail at the rivet being set, whose corner that rivet is clamping at that moment, so it is not a lift of an untacked corner. The physics task should apply it to the rail as an impulse. |

## R2 What a set rivet leaves in the joint

| Figure | Value | Basis | Source |
|---|---|---|---|
| Retained clamp of a set ABP-4U8 (or G-Bulb 6.4) across the 7.2 mm stack | **not published**; 0 (design) up to 7.12 kN (cannot exceed the sleeve's tension) | ours | [Howmet Auto-Bulb brochure 2023](https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf) p. 2 promises "permanent clamp" with no figure; p. 5 gives tensile ≥ 1,600 lbf (7.12 kN) for 8 (¼ in). GESIPA 1433928 speaks of "clamping load" with no figure (link above). [DIBt ETA-13/0255](https://www.dibt.de/pdf_storage/2022/ETA-13!0255(8.06.02-495!16)e.pdf) (Bulb-Tite, G-Bulb) assesses tension and shear only, Annexes 3-36. Huck's Magna-Lok claims "high retained clamp" with no figure (brochure p. 3). Four searches for a measured blind-rivet preload found none. |
| μ anodised Al on stainless (flange in its clip) | 0.22-0.30 | published | SIS Handbook Aluminium ed. 3 (2003), friction table: anodised 0.30, hard anodised 0.22 against steel, [as reproduced here](https://aluminumsurface.blogspot.com/2011/02/coefficient-of-friction-between.html) (secondary; the steel is not named) |
| μ stainless on galvanised steel (clip's lower leg on the rail) | 0.20-0.30 | published | EN 1090-2:2008 Table 18 class D 0.20 ([Hempel, Table 1](https://www.hempel.com/knowledge-center/technical-articles/coating-of-faying-surfaces); Kulak there: hot-dip galvanising "not satisfactory for slip-resistant joints"); hot-dip galvanised 0.30, AASHTO LRFD 8th ed. C6.13.2.8 ([STRUCTURE](https://www.structuremag.org/article/structural-connections-for-hot-dip-galvanizing/)); stainless as-rolled (1D) 0.20-0.32, [SIROCO D6.2](https://www.uni-due.de/imperia/md/content/iml/siroco-d_6.2.pdf) Table 1 and Table 4 |
| μ physics uses today | 0.61 | published | aluminium on mild steel, clean and dry ([Engineering ToolBox](https://www.engineeringtoolbox.com/friction-coefficients-d_778.html), table); not our pair |
| Tack's slip path | the cheaper of (a) flange, clip and rivet over the rail top and plate or (b) the flange inside its clip. Both have the normal sum 2P + R (P clamp, R the corner's weight share); capacity = min μ x (2P + R) | derived | stack and clip, 287 R3; `tack.py` `contacts` |

Slip load of the module, pure translation (`tack.py` R2). Friction is the same along and across; what differs is the room:

| Tacks | Clamp | Slip load, μ low / high | Physics today |
|---|---|---|---|
| 1 or 2 | 0 | **64 / 95 N** | 194 N |
| 1 | 1 kN | 464 / 695 N | 194 N |
| 2 | 1 kN | 864 / 1,295 N | 194 N |

Room before the rivet body (≤ 6.60, [Howmet Auto-Bulb brochure 2023](https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf) p. 4) bears, each side of centre:

| Hole | Along the tube | Across | Source |
|---|---|---|---|
| Rail slot 7.1 x 13.5 | 3.45 | 0.25 | ours (our rail, 292, `library/parts.md`) |
| Frame slot 10 x 7 | 0.20 | 1.70 | published: CS/Jinko manuals' tracker slots, `library/parts.md` [S22][S23] |
| Clip lower leg 7.0 x 10 | 0.20 | 1.70 | ours (our clip, 287 R3) |
| Clip upper leg 7.0 x 9.0 | 0.20 | 1.20 | ours (our clip, 287 R3) |
| **Slip before bearing** | **±3.65** (up to 7.1 one way, a tack set off centre) | **±1.45** | derived: rail slot + the tighter flange-side slot |

## R3 Margins for three tack patterns (`tack.py`)

Each margin is the factor on the disturbance (gust, push or side force) at which the hold is lost, with the
module's weight fixed; on gust *speed* take its square root. The module is 32.4 kg on its four clips at the
790 mm span and 1,096 mm rows. **Gust:** the 3-s gust of 12 m/s at 10 m (the site's limit, 411), peak q at
1.8 m = ½ · 1.20 · (12 · 0.781)² · 1.059 (437 R2, R3) = 55.8 Pa. 437's upper uplift coefficients: 0.85 (0°,
across), 0.95 (5°, across), 0.92 (along, end module); centre of pressure 0.25 c across (437 R1). Along, d/4 on
the module is ours. Edge drag 0.9 on a 30 mm frame plus 0.02 surface friction on both faces (437 R1, EN
1991-1-4 Fig. 7.23 and Table 7.10); tilt in the plane 1.11° (platform_tilt row 0.25° + a rail's round
0.86°, `library/parts.md`). **Corner unloads:** an untacked corner's share of the reactions reaches zero
(reactions bilinear, ours). The module is twist-soft (427: 15-136 N lift a corner 13.79 mm), so a gap opens
there. **Module tips:** no reaction set the four supports can carry (twist mode included, a tack holding up
to its 1.0 kN pull-out, ETA-13/0255 via 282) keeps the untacked corners down. **Slip:** the upper-bound
theorem over translations and rotations, normals reduced by the uplift, μ at its low end.

```
== R3: margins (factor on the disturbance at which the hold is lost), gust 12 m/s at 10 m, q 55.8 Pa at 1.8 m ==
  check                                                 |  outer rail (K, 2+3) |       diagonal (0+3) |         one tack (3) 
  lift: gust (corner unloads)                           |                 0.89 |                 0.89 |                 0.89 
  lift: gust (module tips)                              |                 1.51 |                 6.45 |                 0.89 
  lift: capture push (corner unloads)                   |                 1.71 |                 1.71 |                 1.71 
  lift: capture push (module tips)                      |                 1.71 |                24.96 |                 1.71 
  lift: push on a miss (150 N) (corner unloads)         |                 0.53 |                 0.53 |                 0.53 
  lift: push on a miss (150 N) (module tips)            |                 1.06 |                 7.73 |                 1.06 
  lift: gust + capture push (corner unloads)            |                 0.58 |                 0.58 |                 0.58 
  lift: gust + capture push (module tips)               |                 0.80 |                 5.13 |                 0.70 
  slip: gust across, clamp 0 kN                         |                 2.81 |                 2.81 |                 2.81 
  slip: gust along, clamp 0 kN                          |                 2.27 |                 2.27 |                 2.27 
  slip: capture side force, clamp 0 kN                  |                 0.46 |                 0.80 |                 0.46 
  slip: gust across, clamp 1 kN                         |                36.78 |                60.23 |                 2.81 
  slip: gust along, clamp 1 kN                          |                52.98 |                52.98 |                 3.70 
  slip: capture side force, clamp 1 kN                  |                 5.54 |                15.05 |                 0.49 
  tightest:
    outer rail (K, 2+3)    slip: capture side force, clamp 0 kN = 0.46
    diagonal (0+3)         lift: push on a miss (150 N) (corner unloads) = 0.53
    one tack (3)           slip: capture side force, clamp 0 kN = 0.46
  clamp a tack must retain for slip margin 1.0 in every slip case (mu low), searched to 7.12 kN:
    outer rail (K, 2+3)       106 N
    diagonal (0+3)             14 N
    one tack (3)           not reached: the module turns about its one tack
  gap at the unloaded corner at full disturbance, twist-soft module (427: 1.1-9.9 N/mm), mm:
    lift: gust                                |      1.0-9.5 |      1.0-9.5 |      1.0-9.5 
    lift: capture push                        |            0 |            0 |            0 
    lift: push on a miss (150 N)              |     7.1-64.9 |     7.1-64.9 |     7.1-64.9 
    lift: gust + capture push                 |     5.7-52.2 |     5.7-52.2 |     5.7-52.2 
  3-s gust at 10 m at which the module tips while a finish rivet is captured (push held at full):
    outer rail (K, 2+3)      9.5 m/s
    diagonal (0+3)          29.9 m/s
    one tack (3)             9.5 m/s
  break kick (rail, not the module): peak 5.0-19.8 kN against the strap's 11.0 kN preload: 0.56-2.22 (ours, upper-bound energy)
  a lift of the untacked corner by physics' 0.15 deg gate is 2.87 mm over the rows
```

Tightest margin of each pattern (clamp 0, the design value; then with the clamp a coupon test would need to show):

| Pattern | Tightest | Lift | Slip | Clamp needed for slip ≥ 1 |
|---|---|---|---|---|
| Outer rail (K, today) | capture side force, clamp 0: **0.46** (self-limited to ≤ 1.4 mm) | tips at **0.80** under gust + capture push | gust 2.27 | 106 N a tack |
| Diagonal (0 + 3) | push on a miss: corner unloads 0.53 (a miss is already a fault) | does not tip: **5.13** | gust 2.27 | 14 N a tack |
| One tack (3) | capture side force: **0.46** | tips at **0.89** under the gust alone | gust 2.27 | never: it turns about the tack |

Reading: the uplift's centre at 0.25 c across lies outside the rivet span (±395 of ±1,191), so the overhang
unloads the near corners. Today's pattern holds against tipping by its two tacks on one rail, but a finish rivet's
capture push (≤ 46 N) during a gust tips the untacked edge from a **9.5 m/s** gust (3-s, at 10 m) up, under the
site's 12 m/s limit (0.80 with gust and push scaled together). A lifted edge is a rivet not in its hole or a joint not closed. The diagonal
puts a tack on each rail, so a lifted corner can only twist the module (1.0-9.5 mm at the full gust, R3's gap
table, against physics' 2.87 mm gate), and it tips only from a 29.9 m/s gust. One tack fails both ways.

## R4 Rows

`tack_rows.csv`, in `rover_cell/faults/disturbances.csv`'s columns
(`id,what,per,unit,distribution,spread,enters,basis,source`). Unlike that file's zero-mean spreads, these rows
are values: `spread` gives the range as `lo..hi` (or one half-width for the rooms). Rows: tack_push_seat,
tack_capture_side, tack_capture_up, tack_set_peak, tack_break_impulse, tack_clamp, mu_al_ss, mu_ss_galv,
tack_room_along, tack_room_across, tack_slip_load. `enters` is left empty: the physics task decides.

## R5 A published set time (SHOULD)

Not found for a ¼ in stainless *bulbing* rivet with a battery tool. Huck's BV4500 data sheet gives no cycle
(link above). Honsel's eBZ 2 and GESIPA's AccuBird Pro give none. A search snippet of Stanley's DCF414 page
reads "38 rivets per minute" and "up to 300 6.4 mm stainless steel rivets per charge" (1.6 s a rivet, rivet
type not stated), but the page did not load from this machine, so it is unconfirmed. It would not contradict
the 3.0 s (ours), which includes approach and retreat.

## What this leaves for the physics task

- Model the tack as a joint with **clamp 0** and friction **0.20-0.30**, with bearing after the R2 rooms, not
  0.61 on bare contact. Add the capture forces (R1) at each finish hole and 437's gust on the released module.
- Count a fault when an untacked corner lifts during a finish rivet's insertion. On these numbers today's
  outer-rail tack does so when a gust of 9.5 m/s or more meets a capture.
- Settles it cheaply: a coupon set of ABP-4U8 over the real stack on a load washer (the retained clamp), and a
  timed set with the BV4500 (R5). Both are the owner's spend.

## Assumptions

- Module 32.4 kg rigid in plane; reactions bilinear (ours). Clips are the only contacts (the clip's lower leg
  props the frame 1.5 mm off the rail elsewhere, 287).
- The capture push acts at both finish holes at once (two arms); a miss is the arm's full push at one hole.
- 437's coefficients are for the whole carried bay at 1.8 m. Applied to one module of a partly built bay
  they are taken at their upper end, with size factor 1 (ours). At 2.5 m the loads are x 1.11 (437 R2).
- Where the ABP-4U8 publishes nothing (setting load, mandrel), GESIPA's G-Bulb 6.4 figures stand in as the
  nearest published bulbing ¼ in rivet.
