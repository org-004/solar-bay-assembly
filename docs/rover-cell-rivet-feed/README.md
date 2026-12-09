# A lighter way to set line K's rivets (task 350)

Line K sets four ¼ in stainless bulbing blind rivets a module (Huck Auto-Bulb ABP-4U8, Gesipa
G-Bulb A2 6.4) from below, one rivet arm under each module place on each platform. Today each arm
carries a Gesipa GAV HF gun fed from its own 270 kg supply unit, and the four units need a
compressor, receiver and filters: **1,495.0 kg in transit** on K's rows (main, 3f3c73e; 1,463 kg
without the four 8 kg guns). This study looks at every way found to set that rivet from a robot arm,
fed or not, and what it costs in kilograms and seconds. Nothing in `rows.csv`, layouts or plans is
changed: the next line run adopts the result.

`python3 -I docs/rover-cell-rivet-feed/rivet_feed.py` prints every table below; `--check` fails unless
each of its lines is in this README; `--extract` rewrites `kr10_rivet_segments.json` (the rivet arms'
segments of run 332's KR 10 plans, branch `org/332-find-a-lighter-rivet-arm` 7770a96) from git.

## Result

**Recommended for the next line run: two Huck BV4500-118 battery tools on each rivet arm, loading
loose rivets from a small bowl presenter beside the arm while the arm waits (`BAT2`): 161.2 kg in
transit for four arms, 1,333.8 kg less than K's rivet system, and no compressed air in the cell.**
The two rivets an arm sets a stop (tack, then finish) are both loaded in its idle time (at least
10.48 s before every tack against 4.92 s needed), so the bound on seconds is the wrist turn from one
tool to the other against the tack-to-finish move: +0.00 s a module on KR 10 arms (15.97 s, gate
18.0), +0.02 s on K's KR 20s. Huck names the BV4500-118 with nose 99-3305 for the ¼ in Auto-Bulb
(steel and 400 stainless) in its own Auto-Bulb brochure, which is the rivet the joint uses. The head
is 7.5 kg (ours: tools published, noses and mount ours), lighter than today's 8 kg; on the KR 10 it
sits inside the 8 kg curve (R5), not the flat 5 kg rating.

The branch is **not** a dead end: four options save ≥ 300 kg at ≤ +1.0 s a module.

- One tool an arm (`BAT1`, 4.0 kg head, inside the KR 10's flat 5 kg rating) saves 1,350.6 kg but
  needs a second pick between tack and finish, on the stop's chain: bound **+1.14 s a module on
  KR 10** (+1.22 on KR 20), over the task's +1.0 s bar (17.11 s, still under the gate).
- The Honsel RIVDOM eBZ 2 FERO twin (`BAT2-H`, 5.5 kg head, inside the 6 kg curve) is 8 kg lighter
  in transit and gives 2 kg of arm margin back, but Honsel publishes only the class (stainless A2
  to 6.4 mm, "FERO-BULB or comparable"), not the ABP-4U8 or G-Bulb: take it if a bench set of the
  ABP-4U8 passes.
- One presenter a platform shared by its two arms (`BAT2-S`) saves 61.2 kg more (1,395.0); the
  arms' reach to a presenter between them (0.57 m from each base) and its clearance are not checked.
- Hydraulic Huck 2480 tools on two 918-5 powerrigs (`HYD`) save 690.6 kg but pick between sets
  (+1.14 s); Titgemeyer's fed SAN system (`SAN`) saves 392.6 kg but its blown feed needs ~3.1 m³/min
  of air (GA 18 VSD+, 480 kg).

## Families checked

| family | what was found | in the table |
|---|---|---|
| Gesipa GAV (fed) | GAV 8000 stainless ≤ 5 mm (out); GAV NEO no mass or material published (out); GAV HF is K | `K`, `K-air` |
| Titgemeyer SAN (fed, robot head) | SAN2RH 5.6 kg, 20 kN, 6.4 mm stainless "structural rivets: Magna-Bulb etc." (class); SAN2VB 105 kg a gun; ~201 NL a rivet | `SAN` |
| Huck hydraulic (loose) | Auto-Bulb brochure: 2480 (2.2 lb) and 2581 (5.5 lb) with nose 99-3305 for ¼ in; 918-5 powerrig 601 lb dry / 724 lb operational, three tool circuits | `HYD` |
| Huck/Makita battery (loose) | BV4500-118: 2.5 kg with 5 Ah battery, 20 kN, 30 mm stroke, 1,500-2,500 ¼ in rivets a charge; named for ¼ in Auto-Bulb | `BAT1`, `BAT2`, `BAT2-S` |
| Honsel battery (loose) | RIVDOM eBZ 2 FERO: 2.0 kg with battery, 20 kN, 30 mm, stainless A2 to 6.4 mm (class) | `BAT2-H` |
| Gesipa battery (loose) | PowerBird Pro (15 kN) excludes G-Bulb 6.4 and stainless PolyGrip 6.4 (out); PowerBird Pro Gold (20 kN) sets G-Bulb 6.4 any material by a distributor's page, no mass published (not tabled) | — |
| Others | Bosch GRG 18V-16 C (16 kN, 6.4 mm, stainless range not found); Huck BV13 (56 kN, ½ in class; heavier); no electric servo setter for robots with a published ¼ in stainless range found; no feeder serving two fed heads found | — |

How a loose rivet reaches the nose (ours): the presenter holds one rivet upright, mandrel up; the arm
turns the nose down and pushes it over the mandrel, whose jaws hold it; it turns the nose up and sets
from below. Spent mandrels go to the tool's pintail bottle (Huck) and are dumped in idle time (ours).
One 5 Ah charge covers ≥ 1,500 rivets, ≥ 6.6 h at one rivet a module an arm; a spare battery a tool
is counted, swapped by hand once a shift (ours).

## The time bound (R2)

From the committed timelines: K's plans on main (`rover_cell/plans/rover_cell_line_k{,_m8}.json`, KR 20)
and run 332's KR 10 plans. Each rivet arm sets a **tack** after waiting at its pose (idle), then moves
straight to its **finish**; the finish of place 0 gates place 1's finish on the shared rail and place
1's finish ends the stop, so anything added between tack and finish is on the chain. Rules (all
upper bounds): a pick in the idle before a tack costs only what it exceeds the idle (it never does);
a pick between tack and finish adds `2 x 1.0 s (move to and from the presenter) + 1.0 s (pick) − the
shortest planned tack-to-finish move` to every stop with a finish set; a twin head adds the A6 turn
(1.5 x 180°/speed + 0.3 s, the checker's move law) beyond that move. Stops come from the plans: 5 a
bay at 9 and at 8. s a module = (3 x bay at 9 + 3 x bay at 8 additions) / 51. Pick moves are ours.
Set time is K's 3.0 s for every option: no maker publishes a battery tool's cycle; each +0.1 s on
the set adds at most +0.12 s a module (tack and finish both on the chain).

## R4: the GAV HF's suction duty

Not settled. Gesipa's brochure (04/2023, p. 17) gives 340 NL/min for "Restdornabsaugung" a unit and
30 NL a rivet, with no switch-off; the GAV operating instructions found (GAV 8000) and gesipa.com's
GAV pages say nothing of when suction runs. If it ran only while setting (3.0 s a rivet, duty 0.193),
four units need 0.72 m³/min and the smallest GA VSD+ FF in Atlas Copco's catalogue is the GA 7 VSD+
FF at 268 kg: **−3 kg** on K's 271 (the GA 7 VSD+ P without dryer is 188 kg, −83). The compressor is
not the lever.

## What would settle it

- A bench set of the ABP-4U8 with a BV4500-118 and nose 99-3305, held nose-up: its cycle (the
  bound allows +0.85 s a rivet over 3.0 s before +1.0 s a module), and the push-on pick from a nest.
- KUKA.Load for the twin head (7.5 kg, centre ~0.13 m out on the axis, ours) on the KR 10; or the
  Honsel twin (5.5 kg) if Honsel confirms the ABP-4U8 or G-Bulb 6.4.
- The presenter's place on the skid in the next line run's layout (reach and clearance, stowing).

## Tables (printed by `rivet_feed.py`)

### K's rivet rows (rows.csv, main)

| item | qty | kg each | kg |
|---|---|---|---|
| air compressor Atlas Copco GA 11 VSD+ FF (integrated refrigerant dryer), 400 V (b, power) | 1 | 271.0 | 271.0 |
| air receiver 200 l vertical 11 bar (ABAC V200 Vitroflex 4101000952) (b, power) | 1 | 54.0 | 54.0 |
| compressed air filters, regulator and drops to four supply units (b, power) | 1 | 10.0 | 10.0 |
| rivet gun GAV HF + mount (rivet_arm_0a/1a) (a, tools) | 2 | 8.0 | 16.0 |
| rivet gun GAV HF + mount (rivet_arm_0b/1b) (b, tools) | 2 | 8.0 | 16.0 |
| Gesipa GAV HF supply unit (rivet_feed_0a/1a) (a, feeders) | 2 | 270.0 | 540.0 |
| rivet feed and hydraulic hose package (rivet_arm_0a/1a) (a, cabling) | 2 | 12.0 | 24.0 |
| Gesipa GAV HF supply unit (rivet_feed_0b/1b) (b, feeders) | 2 | 270.0 | 540.0 |
| rivet feed and hydraulic hose package (rivet_arm_0b/1b) (b, cabling) | 2 | 12.0 | 24.0 |
| **K's rivet system** | | | **1,495.0** |

### Presenter (one)

| item | kg | basis |
|---|---|---|
| RNA SRC-B 200-2 bowl drive unit | 11.0 | published, rna |
| RNA bowl 330 mm for the SRC-B 200 | 2.6 | published, rna |
| linear feeder and rail to the nest | 5.0 | ours |
| feeder controller | 2.0 | ours |
| escapement and pick nest (rivet upright, mandrel up) | 2.0 | ours |
| bracket to the skid | 8.0 | ours |
| **one presenter** | **30.6** | |

### Options, ranked by kg saved on K (four guns)

| rank | option | kg in transit | kg saved on K | tool kg on arm | set s | feed | +s a module, KR 20 / KR 10 (bound) | KR 10 s a module | meets bar |
|---|---|---|---|---|---|---|---|---|---|
| 1 | BAT2 with one presenter a platform shared by its two arms (`BAT2-S`) | 100.0 | 1,395.0 | 7.5 | 3.0 (ours, as K) | as BAT2; presenter between the two arms of a platform (reach not checked) | +0.02 / +0.00 | 15.97 | yes |
| 2 | Huck BV4500-118 battery tool, one an arm, loose rivet picked (`BAT1`) | 144.4 | 1,350.6 | 4.0 | 3.0 (ours, as K) | robot pushes the nose onto a rivet in a presenter | +1.22 / +1.14 | 17.11 | no |
| 3 | Two Honsel RIVDOM eBZ 2 FERO on each arm, loose rivets picked in idle time (`BAT2-H`) | 153.2 | 1,341.8 | 5.5 | 3.0 (ours, as K) | both noses loaded at a presenter while the arm waits | +0.02 / +0.00 | 15.97 | yes |
| 4 | Two Huck BV4500-118 on each arm, loose rivets picked in idle time (`BAT2`) | 161.2 | 1,333.8 | 7.5 | 3.0 (ours, as K) | both noses loaded at a presenter while the arm waits | +0.02 / +0.00 | 15.97 | yes |
| 5 | Huck 2480 hydraulic tool, loose rivet picked, 918-5 powerrig a platform (`HYD`) | 804.4 | 690.6 | 2.5 | 3.0 (ours, as K) | robot pushes the nose onto a rivet in a presenter | +1.22 / +1.14 | 17.11 | no |
| 6 | Titgemeyer SAN, fed: SAN2RH head, SAN2VB feeder each gun, with air (`SAN`) | 1,102.4 | 392.6 | 6.6 | not published: 3.0 (ours, as K) | blown from a vibration unit (SAN2VB) through a hose | +0.00 / +0.00 | 15.97 | yes |
| 7 | K with suction only while setting (R4, not published) (`K-air`) | 1,492.0 | 3.0 | 8.0 | as K | as K | +0.00 / +0.00 | 15.97 | no |
| 8 | K today: 4 Gesipa GAV HF, fed, with air (`K`) | 1,495.0 | 0.0 | 8.0 | 3.0 start to start (ours; 2 s theoretical, gav) | blown through the hose package from its supply unit | +0.00 / +0.00 | 15.97 | no |

### Items a option (qty x kg; arm = on the rivet arm, platform = on the deck)

| option | item | qty | kg each | where | basis | source |
|---|---|---|---|---|---|---|
| `K-air` | Gesipa GAV HF supply unit | 4 | 270.0 | platform | published | https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf |
| `K-air` | rivet gun GAV HF + mount | 4 | 8.0 | arm | ours | rover_cell/mass/rows.csv (main) |
| `K-air` | feed and hydraulic hose package | 4 | 12.0 | platform | ours | rover_cell/mass/rows.csv (main) |
| `K-air` | air compressor GA 7 VSD+ FF (0.72 of 1.30 m3/min) | 1 | 268.0 | platform | published | https://atlascopco.com/content/dam/atlas-copco/local-countries/japan/documents/ct-brochures/GA%205-110_%E7%B5%A6%E6%B2%B9%E5%BC%8F%E3%82%B3%E3%83%B3%E3%83%97%E3%83%AC%E3%83%83%E3%82%B5%E7%B7%8F%E5%90%88%E3%82%AB%E3%82%BF%E3%83%AD%E3%82%B0_2024.pdf |
| `K-air` | air receiver 200 l (K's row) | 1 | 54.0 | platform | published | rover_cell/mass/rows.csv (main) |
| `K-air` | filters, regulator, drops (K's row) | 1 | 10.0 | platform | ours | rover_cell/mass/rows.csv (main) |
| `SAN` | SAN2RH riveting head | 4 | 5.6 | arm | published | https://san.titgemeyer.com/fileadmin/titgemeyer/downloads/automation/kataloge/en/10204EN1121_1_The_SAN_system.pdf |
| `SAN` | head bracket | 4 | 1.0 | arm | ours | — |
| `SAN` | SAN2VB vibration unit (rivet supply) | 4 | 105.0 | platform | published | https://san.titgemeyer.com/fileadmin/titgemeyer/downloads/automation/kataloge/en/10204EN1121_1_The_SAN_system.pdf |
| `SAN` | SAN2RC charging unit | 4 | 7.5 | platform | published | https://san.titgemeyer.com/fileadmin/titgemeyer/downloads/automation/kataloge/en/10204EN1121_1_The_SAN_system.pdf |
| `SAN` | SANRHP pneumatic-hydraulic amplifier | 4 | 7.5 | platform | published | https://san.titgemeyer.com/fileadmin/titgemeyer/downloads/automation/kataloge/en/10204EN1121_1_The_SAN_system.pdf |
| `SAN` | SANK2 control unit (no mass published) | 4 | 1.0 | platform | ours | — |
| `SAN` | feed and hydraulic hose package | 4 | 12.0 | platform | ours | — |
| `SAN` | air compressor GA 18 VSD+ FF (3.10 of 3.75 m3/min) | 1 | 480.0 | platform | published | https://atlascopco.com/content/dam/atlas-copco/local-countries/japan/documents/ct-brochures/GA%205-110_%E7%B5%A6%E6%B2%B9%E5%BC%8F%E3%82%B3%E3%83%B3%E3%83%97%E3%83%AC%E3%83%83%E3%82%B5%E7%B7%8F%E5%90%88%E3%82%AB%E3%82%BF%E3%83%AD%E3%82%B0_2024.pdf |
| `SAN` | air receiver 200 l (K's row) | 1 | 54.0 | platform | published | rover_cell/mass/rows.csv (main) |
| `SAN` | filters, regulator, drops (K's row) | 1 | 10.0 | platform | ours | rover_cell/mass/rows.csv (main) |
| `HYD` | Huck 2480 hydraulic tool, 2.2 lb | 4 | 1.0 | arm | published | https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf |
| `HYD` | nose assembly 99-3305 (no mass published) | 4 | 0.5 | arm | ours | — |
| `HYD` | tool mount and compliance | 4 | 1.0 | arm | ours | — |
| `HYD` | Huck 918-5 powerrig, 3 tool circuits, 724 lb operational | 2 | 328.0 | platform | published | https://manualshive.com/en/manual/arconic/918-series/2964816?page=5 |
| `HYD` | hydraulic hose pair 3.6 m | 4 | 4.0 | platform | ours | https://www.hfsindustrial.com/pub/media/resources/images/image/2/0/20230505_hfs_europe_tooling_catalog.pdf |
| `HYD` | rivet presenter (below) | 4 | 30.6 | platform | ours | https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf |
| `BAT1` | Huck BV4500-118 with 5 Ah battery | 4 | 2.5 | arm | published | https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf |
| `BAT1` | nose assembly 99-3305 (no mass published) | 4 | 0.5 | arm | ours | — |
| `BAT1` | tool mount and compliance | 4 | 1.0 | arm | ours | — |
| `BAT1` | spare 18 V 5 Ah battery, one a tool | 4 | 0.7 | platform | ours | — |
| `BAT1` | charger, one a platform | 2 | 0.6 | platform | ours | https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf |
| `BAT1` | trigger interface to the robot controller | 4 | 0.5 | platform | ours | — |
| `BAT1` | rivet presenter (below) | 4 | 30.6 | platform | ours | https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf |
| `BAT2` | Huck BV4500-118 with 5 Ah battery | 8 | 2.5 | arm | published | https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf |
| `BAT2` | nose assembly 99-3305 (no mass published) | 8 | 0.5 | arm | ours | — |
| `BAT2` | twin-tool mount and compliance | 4 | 1.5 | arm | ours | — |
| `BAT2` | spare 18 V 5 Ah battery, one a tool | 8 | 0.7 | platform | ours | — |
| `BAT2` | charger, one a platform | 2 | 0.6 | platform | ours | https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf |
| `BAT2` | trigger interface to the robot controller | 4 | 0.5 | platform | ours | — |
| `BAT2` | rivet presenter (below) | 4 | 30.6 | platform | ours | https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf |
| `BAT2-H` | Honsel RIVDOM eBZ 2 FERO with battery, 20 kN | 8 | 2.0 | arm | published | https://www.honsel.de/en/products/processing/battery-riveters/rivdom-ebz-2-fero/ |
| `BAT2-H` | nosepiece (in the 2.0 kg) | 8 | 0.0 | arm | published | https://www.honsel.de/en/products/processing/battery-riveters/rivdom-ebz-2-fero/ |
| `BAT2-H` | twin-tool mount and compliance | 4 | 1.5 | arm | ours | — |
| `BAT2-H` | spare 18 V 5 Ah battery, one a tool | 8 | 0.7 | platform | ours | — |
| `BAT2-H` | charger, one a platform | 2 | 0.6 | platform | ours | https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf |
| `BAT2-H` | trigger interface to the robot controller | 4 | 0.5 | platform | ours | — |
| `BAT2-H` | rivet presenter (below) | 4 | 30.6 | platform | ours | https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf |
| `BAT2-S` | Huck BV4500-118 with 5 Ah battery | 8 | 2.5 | arm | published | https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf |
| `BAT2-S` | nose assembly 99-3305 (no mass published) | 8 | 0.5 | arm | ours | — |
| `BAT2-S` | twin-tool mount and compliance | 4 | 1.5 | arm | ours | — |
| `BAT2-S` | spare 18 V 5 Ah battery, one a tool | 8 | 0.7 | platform | ours | — |
| `BAT2-S` | charger, one a platform | 2 | 0.6 | platform | ours | https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf |
| `BAT2-S` | trigger interface to the robot controller | 4 | 0.5 | platform | ours | — |
| `BAT2-S` | rivet presenter (below), one a platform | 2 | 30.6 | platform | ours | https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf |

### Time bound inputs (from the committed timelines)

| plan | stops with a finish set, a bay (9 / 8) | least idle before a tack (9 / 8) | least tack-to-finish move (9 / 8) |
|---|---|---|---|
| K, KR 20 (main) | 5 / 5 | 13.16 / 10.80 s | 0.93 / 0.93 s |
| K with KR 10 (332) | 5 / 5 | 12.58 / 10.48 s | 1.05 / 1.05 s |

| input (ours) | value |
|---|---|
| move between the arm's pose and its presenter, each way | 1.0 s |
| pick: approach, push onto the mandrel, retreat | 1.0 s |
| twin head's tool swap: A6 180 deg, 1.5 x 180/speed + 0.3 s | KR 10 0.92 s, KR 20 0.96 s |
| set, every option | 3.0 s |

| pick scheme | idle needed before a tack | added a stop (finish) | 
|---|---|---|
| BAT1 (KR 10) | 3.00 s | 1.95 s |
| BAT2 (KR 10) | 4.92 s | 0.00 s |

### Air for four GAV HF by suction duty (R4)

| suction duty | air m3/min | smallest GA VSD+ FF | kg | change on K's 271 kg |
|---|---|---|---|---|
| 1.000 | 1.82 | GA 11 VSD+ FF (1.95) | 271.0 | +0.0 kg |
| 0.193 | 0.72 | GA 7 VSD+ FF (1.30) | 268.0 | -3.0 kg |

### Margins of the recommendation (`BAT2`)

| margin | value | limit |
|---|---|---|
| twin head on a KR 10 (R5): mass, and its centre on the flange axis | 7.5 kg at Lz 0.130 m (ours) | 8 kg curve: 8.0 kg, 0.155 m on the axis (332's reading) |
| seconds a module, KR 10 | 15.97 s | gate 18.0 s (2.03 s spare) |
| set time each rivet may grow before +1.0 s a module (tack and finish on the chain, 0.588 stops a module) | +0.85 s | 3.0 s assumed |
| each +0.1 s on the set, upper bound | +0.12 s a module | — |
| idle before a tack against two picks, KR 10 | 10.48 s | 4.92 s needed |
| kg saved against the 300 kg bar | 1,333.8 kg | 300 kg |
