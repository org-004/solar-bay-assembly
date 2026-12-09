# How the rover fleet rides on trucks, with room to drive on and be tied down by people (task 429)

The public README carries 10 rovers on 2 trucks, two abreast on a 53 ft flatbed, with 0.8 mm to spare
across the deck. This desk study finds a load that a rover can drive onto with at least 50 mm (C16)
to its neighbour, with real room to the deck's edge, and that a person can tie down from the deck or
the ground: which truck and trailer, how many rovers on each, how they get on and off without a
crane, how each is tied down and by whom. It also says what a smaller rover would buy. Nothing on
`main` changes; a later task lands the result.

Each figure is **pub** (published: a regulator, standard or maker, keyed to the sources at the end),
**der** (derived by `loading.py` from published or in-tree figures) or **ours** (assumed here, with
the reason). The tables between the markers are the script's output, and `--check` confirms they
still match:

```
python3 -I docs/rover-fleet-loading/loading.py           # prints every table (< 1 s, stdlib only)
python3 -I docs/rover-fleet-loading/loading.py --check   # and checks this README holds them; exit 0
```

The rover is the envelope's at 324373f: body 5.20 x 1.29 x 0.85 m (masts down), track 1.10 m,
wheelbase 4.60 m, Trelleborg 180/90-16 AF302 wheels (728 mm, 192 mm wide in service). That makes it
**5.328 m long over the wheels and 1.292 m wide over the tyres**, and it weighs **2,445.1 kg** (5,391 lb)
empty.

## Answer

- **Two abreast does not work at any body width that people can tie down.** Today's two-abreast load
  leaves 6.8 mm between two rovers. A rover narrow enough to leave 50 mm still leaves no room for a
  person to reach the inner sides (R3). So every way that works carries the rovers **in single file**,
  and the number of rovers on a truck is set by deck length: **2 on any deck from 40 to 53 ft, 1 on
  the platforms' 26-30 ft rollback.**
- **Recommended: W2, a 40 ft full-tilt gooseneck (Horizon FFH 25.9K) behind a one-ton pickup (Ford
  F-450 DRW), 2 rovers a rig: 5 rigs for 10 rovers. A working system is 7 vehicles: these 5 plus the
  platforms' 2 rollbacks.** The deck tilts to the ground, so each rover drives on under its own power
  with no ramp to carry and no crest to scrape. It stands 512 mm from the next rover and 649 mm from
  each deck side. The four chains are hooked and tightened by a person standing on the ground beside
  the 38 in deck. Two people load a rig in about 33 minutes (ours).
- **Its three tightest margins:** (1) the reach to the lashing eyes, 0.649 m in from the deck side
  against the 0.70 m we allow (51 mm; our own rule); (2) the pickup's payload against the gooseneck pin
  and the crew, 1,138 lb; (3) the rover's climb, 18.0° against a tilt of up to 15°, which leaves 2.97°
  (no maker publishes the tilt angle; we assume 15° at most).
- **W3 is the alternative** if the owner wants one kind of short truck throughout: the platforms' LCG
  rollback takes 1 rover, so the fleet needs **10 rollbacks (12 vehicles with the platforms)**. W4 (the
  53 ft Landoll tilt deck) also takes 2 and needs 5 trucks, but they are 53 ft semis. W1 (a 53 ft
  flatbed and a yard ramp) needs 5 trucks plus the ramp, and the ramp's crest is 0.35° steeper than
  the rover's breakover unless the level control lifts the body. **Three in file on a 53 ft flatbed
  fails**: the gaps are 43 mm when planned, and the worst stop leaves less than nothing.
- **A smaller rover saves no truck on the recommended way.** Re-derived at today's 2,445 kg, the
  narrowest track that still passes tipping is 0.765 m. Two such rovers abreast leave 377 mm between
  them, which meets C16, but a person needs 600 mm to stand there and tie the inner sides. The track
  that leaves 600 mm (0.653 m) fails tipping at 0.93. A wheelbase 143 mm shorter would fit 3 on a
  53 ft flatbed (4 trucks instead of 5). That gain is only on the semi with the ramp, not on W2.
- **The body may return to 1.40 m.** Two abreast was the only reason for 1.29 m, and single file costs
  no truck at 1.40 m on W2, W3 or W4. It also widens the reach margin on W2 from 51 to 105 mm. The
  costs: Program 3's lane grows by 0.11 m (it does not bind: the entry needs a 3.33 m aisle), and
  Program 1's lane in the cell must be checked for +0.11 m. The gain: room for the kingpin bearing
  and a 300 mm slewing ring, the steering part that has 0 mm spare at 1.29 m.

## R1: the rules a load must meet

<!-- table:rules -->
| rule | figure | basis |
|---|---|---|
| tiedowns, a 5.20 m (17.1 ft) article not blocked forward | at least 3 | pub 49 CFR 393.110(b) |
| tiedowns adopted, one near each corner, four directions | 4 | pub 49 CFR 393.130(c) (binding only at >= 10,000 lb; adopted, ours) |
| aggregate WLL needed / given by 4 x 3/8 in grade 70 (direct ties count half) | 2695 / 13200 lb | pub 393.106(d), 393.108 |
| chain tension at 0.435 g forward / 0.25 g side (two chains, 0.66 of the pull in line) | 1774 / 1020 lb of 6600 | pub 393.102(a)(2); geometry ours |
| least clearance to the rover beside or ahead | 50 mm | C16, directives/objectives.md |
| driving and stopping error | +-100 mm | pub-in-tree run 166 |
| planned gap (C16 after the worst stop) and planned room to a deck side | 150 mm | ours |
| clear width a person stands in (deck strip, between rovers) | 600 mm | pub ISO 14122-2:2016 5.8 (occasional use) |
| hook point a person reaches: up / in from where they stand | 1.60 / 0.70 m | ours (no free anthropometric table found) |
| rover's lashing eyes: 4 on the body sides inboard of each wheel, 0.35 m above the deck, WLL >= 6600 lb | none on today's body | ours; envelope has no tie-down field |
| steepest deck the rover drives up unladen: by force / by grip | 18.0 / 22.8 deg | der (envelope drive_force_start; mu 0.5 ours) |
| breakover at a crest: stock / level control up 0.10 m | 9.94 / 14.86 deg | der 2 atan(2h / wheelbase) |
<!-- /table:rules -->

- **Which US rule applies.** 49 CFR 393.130 (heavy vehicles, equipment and machinery) binds only at
  4,536 kg (10,000 lb) or more. At 2,445 kg the rover falls under the general rules, 393.100-393.114,
  although 393.130(a) allows the heavier rule to be used. Under 393.110(b), a 17.1 ft article not
  blocked forward needs **at least 3 tiedowns**. Under 393.106(d), their aggregate working load limit
  (WLL) must be **at least half the weight**, with a tie running directly from the deck to the article
  counted at half its WLL. We adopt the machinery practice of 393.130(c): **four tiedowns, one near
  each corner, restraining all four directions** (ours, because the rover rolls). Four 3/8 in grade
  70 chains give 13,200 lb against 2,695 lb needed. At the 393.102(a)(2) working-load accelerations
  (0.435 g forward, 0.25 g sideways), the tension is 1,774 lb against a WLL of 6,600 lb. Masts go
  fully down, the cradles are pinned and the parking brake is set (393.130(b)'s accessory rule, ours
  here). The suspension is locked so the struts cannot settle and slacken the chains (ours).
- **Room a person needs (no source found for tie-down work, so these are ours unless marked).** A
  person stands on the ground beside the deck, or on the deck's side strip. The strip must be at
  least 600 mm clear: ISO 14122-2:2016 clause 5.8 gives that width for a walkway in occasional use
  (pub). The person must reach each eye no higher than 1.60 m above where they stand and no more than
  0.70 m in from there (ours, about a 5th-percentile arm; ISO 15534-2 gives access-opening rules,
  but we found no free table of values). A ratchet binder is tightened at the deck's rail, where the
  person stands. **Nobody stands between two rovers**: every eye is on the rover's outer side.
- **What the rover needs: four lashing eyes, which today's body does not have.** The envelope has no
  tie-down field. The wheels fill the corners (each stands 64 mm past the body's end), so we place
  the eyes on the body's sides, just inboard of each wheel, 0.35 m above the deck. Each is rated at
  least 6,600 lb WLL (ours). A chain runs about 0.65 m out to the deck's rail and 0.65 m fore or aft,
  so it does not cross into the gap to the next rover.
- **Clearances.** C16 gives 50 mm to the rover beside or ahead (directives/objectives.md). The
  driving and stopping error is ±0.10 m (run 166, library `rover.md`). So the **planned gap is 150 mm**
  between rovers and to each deck side and end (ours), which leaves C16 after the worst stop. "Least
  along" in R2 is the planned gap when the free length is shared evenly; "worst stop" subtracts the
  0.10 m error.

## R2: four ways to carry 10 of today's rovers

<!-- table:ways -->
| id | way | rovers a load | loads for 10 | on and off | least along mm (planned / worst stop) | to deck side mm | across mm | ramp crest margin | climb margin deg | gross margin lb | axle margin lb | min a truck (ours) | people (ours) | tie-down reach | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W1-3 | 53 ft flatbed, in file, up a 36 ft yard ramp | 3 | 4 (+1 flatbed for the ramp, or rent one at each end) | drives up a Copperloy 36 ft yard ramp, level control up | 43 / -57 | 649 | - | 4.58 deg on 10.29 (stock -0.35) | 7.7 | 29828 | 8580 | 49 | 3 | from the deck strip (0.649 m of 0.60) | FAILED: along -57 mm |
| W1-2 | 53 ft flatbed, in file, up a 36 ft yard ramp | 2 | 5 (+1 flatbed for the ramp, or rent one at each end) | as W1-3 | 1833 / 1733 | 649 | - | 4.58 deg on 10.29 (stock -0.35) | 7.7 | 35219 | 8718 | 37 | 3 | from the deck strip (0.649 m of 0.60) | meets R1 |
| W2 | 40 ft full-tilt gooseneck behind an F-450 pickup | 2 | 5 | deck tilts to the ground; drives on; winch line as a safety | 512 / 412 | 649 | - | none (one plane, ground to deck) | 3.0 | 5669 | 1138 | 33 | 2 | from the ground (eye 1.32 m up, 0.65 m in) | meets R1 |
| W3 | 26-30 ft LCG rollback (the platforms' truck) | 1 | 10 | deck tilts and slides to the ground; drives on | 1298 / 1198 | 649 | - | none (deck tilted to the ground) | 7.0 | 21639 | 6695 | 20 | 2 | from the ground (eye 1.55 m up, 0.65 m in) | meets R1 |
| W4 | 53 ft Landoll 440B tilt deck, lower deck | 2 | 5 | deck tilts to 6.5 deg; drives on | 834 / 734 | 649 | - | none (deck tilted to the ground) | 11.5 | 31972 | 8567 | 35 | 2 | from the ground (eye 1.29 m up, 0.65 m in) | meets R1 |
| W0 | README today: two abreast, 53 ft flatbed | 6 | 2 (ramp as W1) | as W1 | 43 / -57 | 0 | 6.8 | as W1 | 7.7 | - | - | - | - | inner sides: no (7 mm between) | FAILED: along -57 mm, across 6.8 mm, tie-down |
<!-- /table:ways -->

The vehicles (sources at the end):

- **W1, 53 ft flatbed** (CHR, OTRF: 16.15 m long, 102 in wide, 60 in deck, 46,000 lb payload),
  loaded from a **Copperloy SYR25-84-36PL8 mobile yard ramp** (COPPERLOY: 36 ft long with an 8 ft
  level-off, 25,000 lb capacity, 76 in usable width, 7,130 lb, 38-65 in height range, tow bar as an
  option). Its 28 ft incline up to a 60 in deck is 10.29° (der). The rover's breakover is 9.94°, so
  **it scrapes the crest unless the level control lifts the body 0.10 m**, giving 14.86° and a 4.58°
  margin (run 352: the level control lifts the body for a yard ramp). The ramp has 319 mm to each
  curb. It does not fit beside two rovers (11 m long), so it either travels as a sixth load or is
  rented at both ends. Moving it on site needs a pickup or skid steer on its tow bar. People: rover
  operator, driver and ramp mover (ours). The deck is 60 in high, so the eyes are 1.87 m above the
  ground, and the person stands on the 649 mm side strip (the 600 mm rule is met with 49 mm to spare).
- **W2, Horizon FFH 25.9K full-tilt gooseneck, 40 ft deck** (HORIZON: 25,900 lb GVWR, 2 x 12k axles,
  38 in deck, 102 in wide, hydraulic full tilt). Its tare is not published; we take Big Tex's
  heaviest 25GN gooseneck, 8,950 lb (BIGTEX), plus 500 lb for the tilt gear (ours). It is pulled by a
  **2027 Ford F-450 DRW 4x4 Crew Cab, 6.7 L H.O., 4.30 axle** (FORD-SD27: GCWR 43,500 lb, gooseneck
  trailer up to 32,900 lb, GVWR 14,000 lb, payload 4,473 lb, pin 15 % of the loaded trailer). The deck
  tilts to the ground, and the rover drives up the single slope and later reverses down it under its
  own brakes. tan 15° = 0.27, below the deck grip of 0.5 (ours). A winch line on the rover is a safety
  (Kaufman lists a 9k winch as an option, KAUFMAN; Horizon lists none). A 35 ft tilt gooseneck
  (Kaufman FHT-10K-35D, 10.67 m) takes only one rover with the 150 mm gaps, so the 40 ft deck is the
  shortest that takes two. **The rig's GCWR rating needs a Class A CDL** (49 CFR 383.91), like a semi.
- **W3, the platforms' LCG rollback**: Miller LCG 30/40 series, 26-30 ft deck, 47.25 in deck, load
  angle as low as 11° (MILLER-LCG; run 413). One rover a truck: two need 11.11 m, and the longest
  deck is 9.14 m. Its axle margins are derived from run 413's published RB26 figures (tandem
  33,807 lb at 10,700 kg, 34,000 lb at 10,808 kg, mid-skid), linear in the load. Run 413 said the
  rovers would be winched up; with the envelope's drive force the rover climbs 18.0° unladen (der),
  so it drives up the 11° deck. Class B CDL.
- **W4, Landoll 440B-53 traveling-axle tilt deck** (LAND440: lower deck 518 in = 13.16 m, 37 in deck,
  6.5° tilt, tare 19,610 lb). It takes two, with 834 mm gaps. It is a 53 ft semi, the kind the owner
  ruled out for the platforms (2026-12-09).

The semis' gross and axle margins (W1, W4) come from a statics model. Its inputs are ours: a tractor
of 8,000 kg (run 321) with 60 % on its steer axle, a 4.8 m wheelbase, the fifth wheel 0.30 m ahead
of the tandem, the kingpin 0.91 m from the nose, the trailer tandem 3.05 m (flatbed) or 1.3 m
(Landoll) from the rear, and the tare's centre at mid-length. The flatbed's tare, 16,363 lb, is
what its published payload leaves under 80,000 lb (der). The limits are federal: 20,000 lb single,
34,000 lb tandem, 80,000 lb gross (23 CFR 658.17). With 2 rovers (10,781 lb) none of them comes
within 8,500 lb. The loading minutes are ours: 3 minutes to drive on, 4 chains at 2 minutes each,
1 minute to set masts, pins and brake, plus the tilt or ramp. They are not timed.

## R3: the smaller rover

<!-- table:tip -->
| case | figure |
|---|---|
| run 140's case re-run: 1,500 kg, track 1.10, tyre 100 kN/m | 1.62 (run 140 printed 1.62) |
| today: 2,445.1 kg, track 1.10, locked corner 210 kN/m | 2.40 (criterion 1.33) |
| today's mass at track 0.90 | 1.79 |
| narrowest track passing 1.33 at 210 kN/m (100 kN/m) | 0.765 m (0.930 m) |
| its width over the tyres | 0.957 m |
| two abreast on 102 in at that track, 150 mm to each deck side: left between | 377 mm |
| widest track with only C16 (50 mm) between two abreast | 0.928 m |
| widest track with a person (0.60 m) between two abreast | 0.653 m: tip 0.93, fails |
| longest over-wheels for 3 in file: 53 ft / 40 ft gooseneck / 13.16 m Landoll | 5.185 / 3.864 / 4.186 m (today 5.328) |
| longest over-wheels for 2 on a 30 ft rollback | 4.347 m |
| wheelbase for 3 on a 53 ft flatbed (728 mm wheel) | 4.457 m (today 4.60) |
| shortest body that keeps the grips at hold_3/hold_7 | 4.876 m (today 5.20) |
<!-- /table:tip -->

- **Tipping, re-derived.** We re-ran run 140's split-form case (`rover140.py` on
  `org/140-a-rover-beneath-the-modules`): 15 % cross slope, 2 m/s² outward and up on the bay, the bay
  side-shifted 0.245 m at a 1.8 m pile top, ratio ≥ 1.33. The code reproduces run 140's 1.62. At
  today's 2,445.1 kg on the locked AF302 corner (210 kN/m, the envelope's
  `suspension_locked_stiffness_min`), the ratio is **2.40** at track 1.10. The **narrowest track that
  passes is 0.765 m** (0.930 m on run 140's 100 kN/m tyre). The heavier rover restores more than the
  450 kg bay overturns. The rover's centre of mass is kept at run 140's 0.50 m (ours). The case is
  run 140's placing case, suspension locked. Driving sprung at 2 m/s on a narrower track is not
  checked here.
- **Two abreast across 102 in.** A 0.765 m track is 0.957 m over the tyres; two abreast with 150 mm
  to each deck side leave **377 mm between them**. That meets C16, but a person cannot stand there
  (600 mm) to hook and tighten the inner chains, and an inner eye 0.6-0.7 m inside a 377 mm slot is
  out of reach from the deck's ends. The track that leaves 600 mm is 0.653 m, and it **fails tipping
  at 0.93**. Inner ties to anchors on the deck's centre line, reached from the gap in file, would need
  anchors that none of the named trailers has; we do not count them. A body that narrow also leaves
  even less room for the steering bearing that already has 0 mm spare at 1.29 m (run 352).
- **Length.** The length on a deck is the wheelbase plus the tyre (5.328 m), not the 5.20 m body.
  Three in file on a 53 ft flatbed need **5.185 m over the wheels, a wheelbase of 4.457 m (-143 mm)**.
  That works with the masts and grips left at hold_3/hold_7, each wheel 72 mm inboard of its mast, so
  the bay is unchanged. The mast-to-wheel load path is not derived. It turns W1 into 4 trucks (3, 3,
  3, 1). Three on the gooseneck or the Landoll, or two on a rollback, would need 3.864, 4.186 or
  4.347 m. All are shorter than the 4.876 m body that keeps the grips at hold_3/hold_7 (masts' 4.576 m
  + a 0.30 m cradle), and a shorter grip spacing halves the carried bay's first mode (run 144).
- **Plainly: no smaller rover saves a truck with R1 met on W2, W3 or W4.** Only a 143 mm shorter
  wheelbase saves one, and only on the 53 ft flatbed with the yard ramp (5 → 4 trucks).

## R4: recommendation

**Carry the fleet in single file, 2 rovers on each of 5 Horizon 40 ft full-tilt goosenecks behind
F-450 pickups (W2): 5 rigs for 10 rovers, 7 vehicles for a working system with the platforms' 2
rollbacks.** Each rover drives on and off under its own power with nothing else on site, and two
people tie it down from the ground with four 3/8 in grade 70 chains to four lashing eyes that the
body must gain. Its margins:

<!-- table:rec -->
| margin | value |
|---|---|
| 1. tie-down reach in from the deck side, 0.649 m of 0.70 (ours) | 0.051 m |
| 2. F-450 payload (4,473 lb) against the 15 % pin and the crew | 1138 lb |
| 3. climb: 18.0 deg the rover climbs against a 15 deg tilt (ours; angle unpublished) | 2.970 deg |
| next: trailer GVWR 25,900 lb | 5669 lb |
| next: least gap along after the worst stop, above C16 | 0.362 m |
| next: tyre to deck side above the 150 mm planned | 0.499 m |
<!-- /table:rec -->

**Body width.** In single file the body width costs no truck on W2, W3 or W4:

<!-- table:wide -->
| way | to deck side mm at 1.29 / 1.40 | reach or strip at 1.40 |
|---|---|---|
| W1-2 | 649 / 595 | deck strip 0.595 m of 0.60: short by 5 mm |
| W2 | 649 / 595 | from the ground, 0.595 m in of 0.70: ok |
| W3 | 649 / 595 | from the ground, 0.595 m in of 0.70: ok |
| W4 | 649 / 595 | from the ground, 0.595 m in of 0.70: ok |
<!-- /table:wide -->

Returning to **1.40 m** (run 140's width) is recommended, for the owner to decide:

- **Program 3 (field placement) gains** room for the kingpin bearing and a 300 mm slewing ring. Today
  the bearing has 0 mm spare and the AF302 in service is 2 mm over. That is fewer steering faults
  for a "bulletproof" rover. It **loses** 0.11 m of lane (1.731 → 1.841 m, run 166's formula via run
  328), which does not bind against the 3.33 m aisle the entry needs.
- **Program 1 (the cell) loses** 0.11 m in the rover's lane between the platforms. That lane must be
  re-checked; it is not derived here.
- The README's "2 trucks" becomes **5**, whatever the width. On W1 only (not recommended), a 1.40 m
  body leaves a 595 mm deck strip, 5 mm short of the 600 mm walkway.

## R6: the move between sites

Load the fleet on the recommended way: 5 rigs x 33 min x 2 people = 5.5 person-hours; 2.75 h elapsed with one rover operator loading rig after rig; the same again to unload. The site model (`site/`) has no term for a move between sites: its `move_crew` (5 people)
and `moves` are the cell's moves within a site, and the fleet's loading is not counted anywhere. As
the model would read it, a move adds 5.5 person-hours to load and 5.5 to unload the rovers, done by
2 people (a rover operator and the rig's driver; ours) while 5 drivers with Class A licences wait
their turn. Two operators loading two rigs at once halve the elapsed 2.75 h. Today's README (2
flatbeds) has no loading figure to compare.

## Assumptions that are ours

The 150 mm planned gap (C16 + run 166's stop error). The reach rule (1.60 m up, 0.70 m in). The eyes
0.35 m above the deck at the body's sides. Four tiedowns rather than the legal three. A deck grip of
0.5. The gooseneck's tilt angle (up to 15°) and its tare (+500 lb on Big Tex's). The crew's 300 lb.
The tractor and trailer geometry of the semis. The loading minutes and people. The rover's centre of
mass at 0.50 m. None of these is swept except the tilt angle, through the climb margin (12° gives
6.0°).

## Sources

| key | what | link or document |
|---|---|---|
| CFR-393 | 49 CFR 393.102 (performance), 393.106(d) (aggregate WLL), 393.108 (chain WLL), 393.110 (number), 393.130 (machinery) | https://www.law.cornell.edu/cfr/text/49/393.102, .../393.106, .../393.108, .../393.110, .../393.130 |
| CFR-383 | 49 CFR 383.91: Class A for a GCWR ≥ 26,001 lb with a towed unit > 10,000 lb | https://www.law.cornell.edu/cfr/text/49/383.91 |
| CFR-658 | 23 CFR 658.15 (102 in), 658.17 (20,000 / 34,000 / 80,000 lb) | https://ops.fhwa.dot.gov/freight/sw/overview/ |
| ISO-14122 | ISO 14122-2:2016, Safety of machinery: permanent means of access, part 2, clause 5.8 (clear width 600 mm, occasional use), as quoted in BS EN ISO 14122 white paper | https://www.iso.org/standard/61281.html ; https://www.scribd.com/document/728426949/BS-EN-ISO-14122-White-Paper |
| ISO-15534 | ISO 15534-2:2000, access openings (no free values) | https://www.iso.org/standard/30263.html |
| C16 | directives/objectives.md (C16, Program 1 "Moved site to site") | org repository |
| CHR | C.H. Robinson flatbed equipment guide: 53 ft, 102 in, 60 in deck, 46,000-48,000 lb | https://www.chrobinson.com/en-us/resources/resource-center/guides/flatbed-equipment-guide/ |
| OTRF | flatbed trailer dimensions | https://otrucking.com/resources/guides/flatbed-trailer-dimensions/ |
| COPPERLOY | Copperloy mobile yard ramp specifications (SYR25-84-36PL8) | https://copperloy.com/wp-content/uploads/mobile-yard-ramp-specs-sheet.pdf |
| HORIZON | Horizon Trailers FFH2GN102-25.9K full-tilt gooseneck | https://horizontrailers.com/products/standard-features/FFH2GN102-25.9K |
| BIGTEX | Big Tex 22GN/25GN sheet: 25GN empty 5,850-8,950 lb, 20-40 ft, 34 in deck | https://bigtextrailers.com/wp-content/uploads/2025/02/22GN.25GN.pdf |
| KAUFMAN | Kaufman Deluxe 25000 GVWR flatbed tilt gooseneck (30 ft, 35 ft option, 9k winch option) | https://www.kaufmantrailers.com/deluxe-25000-gvwr-flatbed-tilt-gooseneck-trailer |
| FORD-SD27 | 2027 Ford Super Duty Pickup Towing Guide, p. 6 (F-350/450 DRW gooseneck table, 15 % pin), p. 7 (GVWR, payload) | https://www.ford.com/content/dam/brand_ford/en_us/brand/towing/pdf/2027-Ford-Super-Duty-Pickup-Towing-Guide.pdf |
| MILLER-LCG | Miller Industries LCG carrier 30/40 series (via run 413) | https://zips.com/document-finder/attachment/7963/25d9b3712917cde7fa04f889ad755898472df78e20c74067be65cae16c4b7655.pdf |
| RUN-413 | the platforms' trucks, `docs/transport/two-trucks/README.md` on `org/413-find-the-truck-that-carries` (c47189e) | https://github.com/org-004/solar-bay-assembly/blob/c47189e/docs/transport/two-trucks/README.md |
| LAND440 | Landoll 440/455 traveling-axle trailers | https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-Trailers-1025.pdf |
| RUN-140 | tipping case, `docs/rover-beneath/rover140.py` on `org/140-a-rover-beneath-the-modules` | https://github.com/org-004/solar-bay-assembly/blob/9700146/docs/rover-beneath/rover140.py |
| RUN-328 | fleet study, `docs/rover-fleet-transport/` on `org/328-find-how-to-move-a-fleet-of` (14cb9ff) | https://github.com/org-004/solar-bay-assembly/blob/14cb9ff/docs/rover-fleet-transport/README.md |
| ENV | the rover envelope at 324373f | `interfaces/rover_envelope.json` |
