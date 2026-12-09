# Moving the rover fleet between sites, and how many rovers a cell needs (task 328)

First figures for Program 3's two reported KPIs, **fleet mass** and **trucks to move the fleet**
(the owner, 2026-12-08), and the rover dimensions that would raise rovers per truck, with what each
costs placement. A paper study: no code on `main` and nothing in `interfaces/` changes.

Every figure is marked **pub** (published; sources at the end and in `SOURCES` of the script),
**der** (derived here, arithmetic in `fleet328.py`) or **ours** (assumed here). The rover's
dimensions are read from `interfaces/rover_envelope.json` at the tree. Reproduce:

```
python3 -I docs/rover-fleet-transport/fleet328.py           # prints every table below (<1 s)
python3 -I docs/rover-fleet-transport/fleet328.py --check   # and checks this README holds them
```

## Answer

- **Fleet of 10, everything counted: 21,246 kg today (2,125 kg a rover), 22,996 kg with what
  2 m/s needs (2,300 kg a rover).** About 290 kg a rover of it is the scene's mast tops, carriages
  and wheels beside run 140's 1,500 kg body, 231 kg the steering, reeved masts and 15 % drive of
  runs 162/179/327, 100 kg a battery (ours); the roll drive is open.
- **Trucks for 10, today's rover: 2** (F5, stacked two tiers in frames on a 53 ft flatbed,
  lifted in from the side by a 10,000 lb telehandler, 6 a load) **or 4** with no lifting machine
  at all (F3, single file on a 53 ft flatbed, each rover driving itself up a 36 ft mobile yard ramp,
  3 a load). A tilt deck or a 40 ft high-cube container takes only 2 (5 trucks).
- **The lever that pays is width: a body <= 1.29 m (today 1.40)** puts two abreast inside 102 in.
  It keeps the 1.10 m track (tyres 1.265 m over their walls), so tip is unchanged, and it narrows the
  lane the rover needs by 0.11 m. Drive-on then takes 6 a 53 ft flatbed (**2 trucks, no lifting
  machine**). With a rover of <= 1,911 kg as well, the whole fleet goes on **one** truck (two
  abreast, two tiers). Height (a third tier needs <= 0.714 m stowed) and length (the masts' 4.576 m
  spacing) are worse levers.
- **Fleet against distance (J, 136.17 s a bay): 10 rovers serve 597 m at 1.0 m/s, 1,192 m at
  2.0 m/s, 1,784 m at 3.0 m/s** of path from the cell (495 / 987 / 1,478 m at uptime 0.85). The
  manager's 0.5 km / 1 km is right at 0.85 uptime and about 20 % short at full uptime.
- **2 m/s needs a suspension (1.5 Hz, ζ 0.3: 54 kN/m a corner, 110 mm sag, ±100 mm travel) that
  locks for placing**, and more drive power only on grades above 8.5 %: today's 9.3 kW drive holds
  2 m/s up to 8.5 %; 15 % at 2 m/s takes 12.9 kW steady, 18.6 kW to start at 1 m/s². Adds about
  175 kg (ours).

## R1: US limits and carriers

<!-- table:limits -->
| limit / carrier | figure | basis | source |
|---|---|---|---|
| legal width | 2.591 m (102 in) | pub | FHWA |
| legal height (most states) | 4.115 m (13 ft 6 in; some 14 ft) | pub | FHWA |
| gross | 36,287 kg (80,000 lb); axles 20,000 / 34,000 lb | pub | FHWA |
| tractor tare | 8,000 kg | ours | library |
| flatbed 48 ft | 14.63 x 2.591 m; deck 1.524 m, 2.591 m to 13 ft 6 in; payload 21,772 kg | pub | CHR |
| flatbed 53 ft | 16.15 x 2.591 m; deck 1.524 m, 2.591 m to 13 ft 6 in; payload 20,865 kg | pub | CHR, OTRF |
| step deck 53 ft (lower deck) | 12.19 x 2.591 m; deck 1.067 m, 3.048 m to 13 ft 6 in; payload 19,504 kg | pub | OTR, STEP |
| tilt deck Landoll 440B-53 (lower deck) | 13.16 x 2.591 m; deck 0.940 m, 3.175 m to 13 ft 6 in; payload 19,392 kg | pub/der | LAND |
| 40 ft high-cube container | 12.03 x 2.340 m; inside 2.597 m (door); payload 21,437 kg | pub/der | HL, ZIM |
<!-- /table:limits -->

Payload of the tilt deck = 80,000 lb − trailer 19,610 lb (pub) − tractor 8,000 kg (ours). The
container's road payload = 80,000 lb − tractor − container tare 3,900 (pub) − chassis 2,950 (ours),
below the box's own 26,580 kg. Legal height 13 ft 6 in (most states; no federal limit); a frame
stack's top is measured against it. Wider than 102 in needs a state oversize permit: not counted.

## R1: rovers a load, today's rover (5.20 x 1.40 x 0.85 m, 2,125 kg)

<!-- table:per_load -->
| id | form | carrier | places | rovers a load | binds | trucks for 10 | load min (ours) | without a crane | rover needs |
|---|---|---|---|---|---|---|---|---|---|
| F1 | single file, lifted on from the side | flatbed 48 ft | 2 | 2 | length/width | 5 | 24 (12/rover) | rough-terrain forklift >= 6,000 lb or telehandler, forks across the body | fork pockets across, 4 tie points |
| F2 | single file, lifted on from the side | flatbed 53 ft | 3 | 3 | length/width | 4 | 36 (12/rover) | as F1 | fork pockets across, 4 tie points |
| F3 | single file, drives itself up a 36 ft yard ramp | flatbed 53 ft | 3 | 3 | length/width | 4 | 33 (11/rover) | mobile yard ramp (pub 30-36 ft, 84 in wide), the rover's own drive | 4 tie points; breakover >= 9.5 deg |
| F4 | single file, drives itself onto a tilt deck | tilt deck Landoll 440B-53 (lower deck) | 2 | 2 | length/width | 5 | 22 (11/rover) | none: deck tilts to 6.5 deg, the rover drives on | 4 tie points |
| F5 | stacked in a frame, lifted in from the side | flatbed 53 ft | 6 | 6 | height | 2 | 90 (15/rover) | telehandler (JLG 1055 class) to ~2.6 m; frame set first | fork pockets, 4 tie points, masts down |
| F6 | stacked in a frame, lifted in from the side | step deck 53 ft (lower deck) | 6 | 6 | height | 2 | 96 (16/rover) | telehandler to ~3.1 m | fork pockets, 4 tie points, masts down |
| F7 | container, drives itself in over a yard ramp | 40 ft high-cube container | 2 | 2 | length/width | 5 | 30 (15/rover) | yard ramp to the box on its chassis, or a dock | 4 tie points; steer to 0.47 m a side in the door |
<!-- /table:per_load -->

How each form is loaded and unloaded without a crane (minutes are ours: drive or lift 3-7 min, then
four chains at about 2 min each):

- **F1/F2, lifted on from the side.** Forks across the body (load centre 0.70 m). A 10,000 lb at
  24 in telehandler keeps about 8,700 lb at 27.6 in (der) against the rover's 4,684 lb; a
  5,000 lb warehouse forklift is too small (4,354 lb). The rover needs **fork pockets across the
  body at its centre of gravity** (or lift points under the frame) and four rated tie points.
- **F3, drives itself up a yard ramp.** A 36 ft mobile yard ramp (pub: 30 ft incline + 6 ft
  level-off, 84 in wide) to a 60 in deck is 9.5°, 16.7 %. Unladen the rover needs 3.7 kN of its
  7.9 kN start force on it (der); **its breakover is 9.94° (clearance 0.20, wheelbase 4.60): 0.48°
  of margin** at the crest, the tightest figure here. Ramp and rover remote control only; the
  ramp is rented or travels on the first truck. 3 rovers in 16.15 m leave 0.25 m in all: chains go
  in the 0.15 m gaps and at the deck's ends.
- **F4, drives onto a tilt deck.** The Landoll 440B tilts its deck to 6.5° (pub), well inside the
  breakover. Nothing else needed, but its 13.16 m lower deck takes only 2.
- **F5/F6, stacked in a frame.** A bolted steel frame per column (posts in the gaps between rovers
  in file, a deck under each upper rover: 0.15 m deep, 350 kg a position, ours) set on the deck
  first; the upper rover is lifted in from the side (F5 to about 2.6 m above ground, F6 3.1 m).
  The rover needs fork pockets, four tie points, and **masts fully down (0.85 m)**. F6 fits three
  tiers on the step deck's lower deck with **48 mm to spare** under 13 ft 6 in.
- **F7, container.** Drives in over a yard ramp or from a dock; the 2.34 m door leaves 0.47 m a
  side; chocks and four lashings to the box's lashing rings. No second tier: lifting it in a box
  needs a crane.

Tie-down (pub, 49 CFR 393.110/106): a 17.1 ft article needs at least 3 tiedowns and an aggregate
working load limit of at least half its weight (1,062 kg); four chains at four rated points (ours).

## R2: thresholds that raise rovers a load, and what each costs placement

<!-- table:thresholds -->
| lever | threshold | basis | gain | cost or risk to placement and stability |
|---|---|---|---|---|
| width two abreast | <= 1.290 m (today 1.40) | der | F2/F3 3->6, F4 2->4, F5 6->12 places | track 1.10 + tyre 0.165 = 1.265 m fits (12 mm a side): tip 1.62 kept; lane 1.841 -> 1.731 m (gain); body volume -8 %, no fender room, side-shift +-0.245 and masts inside 1.29 m: open |
| narrower track instead | >= 0.90 m for tip 1.33 | der (tip ~ track) | none (1.10 already fits 1.29) | run 140: 0.90 fails tip; not needed |
| stowed height, 3rd tier on a flatbed | <= 0.714 m (today 0.85) | der | F5 6->9 places | cradles 0.14 m below today's lowest (0.85); placing needs >= 0.906; a 5-stage mast (option A 0.80-2.52) or demountable cradles; k at height of a 5-stage: open |
| stowed height, 4th tier on a step deck | <= 0.599 m | der | F6 6->8 places | below the 0.70 m body: body and masts redesigned; not proposed |
| mass, 9 a load (3 tiers) | <= 2,085 kg a rover (today 2,125) | der | F5 at 0.71 m: 9 | drive, steering and the 15 % drive already counted; -40 kg |
| mass, 10 on one truck (two abreast x 2 tiers) | <= 1,911 kg a rover | der | the whole fleet on one 53 ft flatbed | -214 kg today, -389 kg with 2 m/s; open |
| length, 3 on a 48 ft flatbed | <= 4.78 m (today 5.20) | der | F1 2->3 | the masts' 4.576 m spacing at hold_3/hold_7 (owner) + mast depth: not reachable; hold_4/hold_6 halves the bay's first mode (run 144) |
| length, 3 on the tilt deck | <= 4.29 m | der | F4 2->3 | as above: not reachable |
| breakover for a 60 in deck ramp | >= 9.5 deg (today 9.94) | der | F3 holds | margin 0.48 deg: clearance 0.20->0.25 m gives 12.4 deg, CoG +0.05 m (tip: open, small) |
<!-- /table:thresholds -->

- Tip (run 140, criterion 1.33 split): 1.62 at track 1.10; 0.90 fails. Tip scales nearly with the
  track (1.62 x 0.90/1.10 = 1.33), so the track stays 1.10; the 1.29 m body fits it with the tyres
  flush. What the 1.40 m body holds beside the wheels (steering units, the cradles' side-shift
  modules, battery) has not been laid out: **open**. A narrower body is a gain for the lane
  (1.841 → 1.731 m at ±0.10 m, ±1.0°, the lane formula of run 166) and changes nothing in the
  entry, the masts or the laden bay's height. Stacked two abreast needs the frame's posts only in
  the gaps along (0.15 m), not between the rovers abreast (0.010 m).
- A third tier on a flatbed needs the stowed rover at 0.714 m: the cradles 0.14 m below their
  lowest (0.85 m, set by the 4-stage mast's 1.35 m stroke at 0 margin to 2.20 m). A 5-stage mast
  (run 169's option A, 0.80-2.52 m) or demountable cradles would do it; a 5-stage mast's lateral
  stiffness at the hand-over is not derived (runs 158/235 derived 4 stages): **open**. And mass
  then binds: 9 a load needs <= 2,085 kg a rover.
- Length does not move: 3 on a 48 ft flatbed needs 4.78 m and 3 on the tilt deck 4.29 m, against
  the masts' 4.576 m spacing at hold_3/hold_7 (the owner's grips); a shorter mast spacing halves the
  carried bay's first mode (run 144).
- Masts: every form carries them fully down; nothing above the 0.85 m rest height. Cradles and
  side-shift must be locked for the road (ours: transport pins).

## R3: fleet size against distance from the cell to the install point

A rover's round trip = its time in the cell + laden drive d + placing (`placed_s` 12.37 s with the
entry, pub) + leaving the row (the entry mirrored, 6.276 s, der, as the site model does) + unladen
drive d back. drive(d) = d/v + v/a with a = 1.0 m/s² (`accel_travel`); unladen at the laden
speed (the step on the tyres binds it, site model). The cell needs a rover every interval:
**N = ceil(round trip / interval)**. J: interval 136.17 s (`cycle_s`, three bays), time in the cell
147.40 s (one bay alone). The 18.0 s gate: 162.0 s a bay of 9, time in the cell scaled to 175.36 s
(ours). Each cell: rovers at uptime 1.0 / at 0.85 (the site model's uptime, ours).

<!-- table:fleet -->
| distance m | J 1 m/s | J 2 m/s | J 3 m/s | gate 1 m/s | gate 2 m/s | gate 3 m/s |
|---|---|---|---|---|---|---|
| 0 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| 100 | 3 / 4 | 2 / 3 | 2 / 3 | 3 / 3 | 2 / 3 | 2 / 2 |
| 200 | 5 / 5 | 3 / 4 | 3 / 3 | 4 / 5 | 3 / 3 | 3 / 3 |
| 300 | 6 / 7 | 4 / 5 | 3 / 4 | 5 / 6 | 4 / 4 | 3 / 3 |
| 500 | 9 / 11 | 5 / 6 | 4 / 5 | 8 / 9 | 5 / 6 | 4 / 4 |
| 750 | 13 / 15 | 7 / 8 | 5 / 6 | 11 / 13 | 6 / 7 | 5 / 6 |
| 1000 | 16 / 19 | 9 / 11 | 7 / 8 | 14 / 16 | 8 / 9 | 6 / 7 |
| 1500 | 24 / 28 | 13 / 15 | 9 / 11 | 20 / 24 | 11 / 13 | 8 / 9 |
| 2000 | 31 / 37 | 16 / 19 | 12 / 14 | 26 / 31 | 14 / 16 | 10 / 12 |
<!-- /table:fleet -->

<!-- table:reach -->
| interval | speed m/s | 10 rovers reach m | at uptime 0.85 m | round trip at 0 m s |
|---|---|---|---|---|
| J (136.17 s a bay) | 1 | 597 | 495 | 166.0 |
| J (136.17 s a bay) | 2 | 1,192 | 987 | 166.0 |
| J (136.17 s a bay) | 3 | 1,784 | 1,478 | 166.0 |
| gate (162.0 s a bay) | 1 | 712 | 590 | 194.0 |
| gate (162.0 s a bay) | 2 | 1,422 | 1,179 | 194.0 |
| gate (162.0 s a bay) | 3 | 2,130 | 1,765 | 194.0 |
<!-- /table:reach -->

- d is the path driven (rows, corridors, roads), not the straight line.
- The site model of run 333 (Bomen, its own traffic, faults and a 200 m laden-drive rule) agrees:
  at fleet 10, 1 m/s the cell waits for the fleet 1.1 % of the time with drives under 200 m, and
  never moving the cell (drives to ~1.5 km) is fleet-bound.
- The manager's estimate (0.5 km at 1 m/s, 1 km at 2 m/s): **holds at uptime 0.85** (495 / 987 m);
  at full uptime 10 rovers reach 597 / 1,192 m.

### What 2 m/s needs of the rover

<!-- table:notes -->
- rover today 5.20 x 1.40 x 0.85 m, track 1.10, wheelbase 4.60, clearance 0.20: breakover 9.94 deg; ramps: tilt deck 6.5 deg, 36 ft yard ramp to a 60 in deck 9.5 deg, to a 52 in rise 8.2 deg
- tie-down (49 CFR 393.110/106): a 17.1 ft article needs >= 3 tiedowns, aggregate WLL >= 1,062 kg; 4 chains at 4 rated points (ours)
- lifting from the side: load centre 0.70 m (27.6 in); a 10,000 lb at 24 in telehandler keeps ~8,709 lb (moment, der) against 4,684 lb; a 5,000 lb at 24 in forklift 4,354 lb: too small
- drive at 2 m/s (der from run 327, 2,440 kg laden): flat 4.5 kW, 15 % steady 12.9 kW, start up 15 % at 1 m/s^2 18.6 kW; today's 9.3 kW holds 2 m/s up to a 8.5 % grade; wheel torque unchanged (552 N m), 68 rpm
- suspension 1.5 Hz, zeta 0.3 (run 099's case; der): 54 kN/m and 3.45 kN s/m a corner laden, static sag 110 mm, travel >= +-100 mm for 100 mm steps; must lock for placing (the 1.27 Hz across mode on tyres would fall below ~1 Hz: settle time open)
- battery (ours): drive 2.06 kW at 1 m/s x 26.8% driving + hotel 421 W over a 10 h shift = 9.7 kWh; at 80 % usable 12.2 kWh, ~101 kg at 0.12 kWh/kg; energy a km does not change with speed
- fleet model: N = ceil((t_cell + 2 drive(d) + place 12.37 + exit 6.276) / interval); drive(d) = d/v + v/a, a = 1.0 m/s^2; t_cell J 147.4, at the gate 175.36 (ours: scaled with the cycle); unladen at the laden speed (site model)
<!-- /table:notes -->

- The 2 m/s speed rests on run 099's suspension case (1.5 Hz, ζ 0.3 gives >= 5 m/s at 50 mm
  steps and 2.0 at 100 mm, der for 099's 1,000 kg design rover, not re-derived at 2,300 kg); the
  50 mm step is ours and site roughness is unpublished.
- Placement cost: a sprung body would lower the modes run 160 found on tyres alone (1.27 Hz
  across, 3.05 along), so the suspension must lock (or be stiffened) before the entry; lock time
  and mass are ours (inside the 150 kg), settle after it is open.

## R4: fleet mass and trucks for the best two forms

<!-- table:mass -->
| kg | basis | item |
|---|---|---|
| 1,500.0 | ours | body, run 140 (the mass tip was derived at) |
| 60.0 | ours | mast tops (field-placement scene, placement_model.cc, as run 327 counts them) |
| 130.0 | ours | cradle carriages (scene, as run 327) |
| 100.0 | ours | wheels (scene, as run 327) |
| 91.0 | der | four steering units, run 162 (72-91) |
| 20.0 | der | masts reeved 2:1, run 179 (~10 a mast) |
| 120.0 | ours | 15 % grade drive, run 327 (makers' data scaled) |
| 3.6 | pub | placement sensors, run 327 |
| 100.0 | ours | battery ~12 kWh at ~0.12 kWh/kg (derived below; may already lie in the 1,500) |
| 0.0 | open | roll drive +-14.5 deg (roll_added_mass: not known) |
| **2,124.6** |  | **one rover today, everything counted** |
| +150.0 | ours | suspension 1.5 Hz, zeta 0.3, four corners with lock-out for placing (120-180) |
| +25.0 | ours | drive motors for 2 m/s up 15 % (12.8 kW steady, 18.6 kW peak; +~6 kg a wheel) |
| **2,299.6** |  | **one rover at 2 m/s** |
| **21,246** | der | **fleet of 10 today** |
| **22,996** | der | **fleet of 10 at 2 m/s** |
<!-- /table:mass -->

<!-- table:trucks -->
| rover | kg | F5 stacked 2 tiers, 53 ft flatbed | F3 drive-on ramp, 53 ft flatbed | F4 drive-on tilt deck |
|---|---|---|---|---|
| today | 2,125 | 6 a load, 2 trucks (height) | 3 a load, 4 trucks (length/width) | 2 a load, 5 trucks (length/width) |
| 2 m/s (R3 adds) | 2,300 | 6 a load, 2 trucks (height) | 3 a load, 4 trucks (length/width) | 2 a load, 5 trucks (length/width) |
| 2 m/s, width <= 1.29 | 2,300 | 8 a load, 2 trucks (mass) | 6 a load, 2 trucks (length/width) | 4 a load, 3 trucks (length/width) |
| 2 m/s, width <= 1.29, mass <= 1,911 | 1,911 | 10 a load, 1 truck (mass) | 6 a load, 2 trucks (length/width) | 4 a load, 3 trucks (length/width) |
<!-- /table:trucks -->

The best two forms are F5 (fewest trucks today, needs a telehandler and frames) and F3 (no lifting
machine, no frame: the rovers drive themselves on). With the body at 1.29 m, F3 matches F5's two
trucks without the telehandler.

## R5: site context, and what it means for the fleet of 10

<!-- table:site -->
| site | ha | side if square m | cell positions at 1 m/s | at 2 m/s | at 3 m/s |
|---|---|---|---|---|---|
| Bomen (library site.md, 120 MWdc) | 250 | 1,581 | 16 | 4 | 4 |
| US tracker 100 MWdc at 0.24 MWdc/acre (LBNL) | 169 | 1,299 | 9 | 4 | 1 |
| US tracker 300 MWdc (LBNL density) | 506 | 2,249 | 25 | 9 | 4 |
| Gemini NV, 690 MWac on 7,100 acres | 2,873 | 5,360 | 121 | 36 | 16 |
<!-- /table:site -->

- US utility tracker plants: 0.24 MWdc an acre in 2019 (pub, LBNL, 736 plants): 100 MWdc is about
  169 ha, 1.3 km square. The largest: Gemini (NV) 690 MWac on about 7,100 acres (pub, BLM).
- Bays: at 9 modules of 620 W (5.58 kWdc a bay; Bomen's mix 22,880 bays for 120.6 MWdc, library
  site.md) a site needs about 190 bays a MWdc: 19,000 for 100 MWdc, about 170,000 for Gemini
  (690 MWac x 1.3 DC/AC, ours).
- Cell positions (ours): a cell at the centre of a square block reaches its corners over a path
  of the block's side, so 10 rovers of reach r cover blocks r x r; table at J's interval and uptime
  0.85. At 1 m/s a 100 MWdc site needs 9 positions; **at 2 m/s 4**; at 3 m/s 1. The site model
  moves J's cell 11 times at Bomen (8 h a move, ours) under its 200 m rule; reach is what lets it
  move less.
- For the reference fleet of 10: at 1 m/s it holds only within about 0.5 km of path, so the cell
  must move every 25 ha or so; at 2 m/s it covers about 1 km and a 100 MWdc site from about 4 places.

## Sources

- **FHWA**: https://ops.fhwa.dot.gov/freight/sw/overview/ (23 CFR 658.15/658.17: 102 in width on the National Network; 80,000 lb gross, 20,000 single axle, 34,000 tandem; no federal height, states 13 ft 6 in to 14 ft)
- **CHR**: https://www.chrobinson.com/en-us/resources/resource-center/guides/flatbed-equipment-guide/ (flatbed 48-53 ft x 102 in, deck ~60 in, ~48,000 lb; step deck)
- **OTR**: https://otrucking.com/resources/guides/step-deck-dimensions/ (53 ft step deck: lower deck 40-42 ft at 34-42 in, upper 11-13 ft; ~10 ft legal freight height on the lower deck)
- **OTRF**: https://otrucking.com/resources/guides/flatbed-trailer-dimensions/ (flatbed payload ~46,000-48,000 lb, deck ~58-62 in)
- **STEP**: https://ryantrans.com/page/single-drop-dimensions (step deck 60 in top / 42 in bottom deck; 43,000 lb)
- **LAND**: https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-Trailers-1025.pdf (440B traveling-axle tilt deck, 6.5 deg load angle); https://zips.com/document-finder/attachment/3154/landoll-455b-ngl-traveling-axle-trailer.pdf (80,000 lb, 53 ft base weight 19,610 lb); lower deck 518 in and 37 in loaded deck height from library cell-mass-and-transport.md (run 325)
- **HL**: https://www.hapag-lloyd.com/en/services-information/cargo-fleet/container/40-standard-high-cube.html (40 ft HC inside 12,032 x 2,350 x 2,700 mm, door 2,340 x 2,597 mm)
- **ZIM**: https://www.zim.com/help/zim-shipping-containers/high-cube (40 ft HC tare 3,900 kg, payload 26,580 kg)
- **RAMP**: https://handiramp.com/yardramps/selecting-yard-ramp-dimensions (mobile yard ramps 30 or 36 ft, the 36 ft with a 6 ft level-off, 84 in wide, rise 48-52 in typical, 16,000-30,000 lb)
- **CFR393**: https://www.law.cornell.edu/cfr/text/49/393.110 (tiedowns: 2 for the first 10 ft, one more per 10 ft or part); https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-393/subpart-I/section-393.106 (aggregate WLL >= 1/2 the cargo weight)
- **JLG**: https://www.jlg.com/en/equipment/telehandlers/jlg/1055 (10,000 lb at a 24 in load centre, 55 ft lift height, 5,000 lb at full height)
- **LBNL**: https://emp.lbl.gov/sites/default/files/emp-files/land_requirements_for_utility-scale_pv.pdf (Bolinger & Bolinger 2022: 736 US plants; tracking 0.24 MWdc/acre in 2019, fixed 0.35)
- **GEM**: https://www.blm.gov/press-release/interior-approves-plan-largest-solar-project-us-history (Gemini, NV: 690 MWac on about 7,100 acres)
