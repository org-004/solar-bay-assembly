# What makes placing a bay on its piles fail on a real site, and how far off each thing can be (task 415)

A desk study for the field-placement fault count (task 414). For each thing a real site leaves uncertain
when a rover carries a finished 10.6 m bay (410 kg, 25.3 m² of glass) down an aisle and sets it on driven
piles, it records what goes wrong, in which phase, how much the thing varies and on what basis, and whether
today's scene (`field_placement/`, `placement_sweep`) could show it. No rate is guessed: where no source
exists, the row says "not found". Sources were read on 2026-12-09. **Basis**: *published* (linked),
*derived* (computed by `derive.py` from published, library or stated inputs), *ours* (an estimate with
its reason).

## Headline

- **What today's scene varies:** the rover's stop (±0.10 m, ±1°, pitch ±1.1°), pile place and top
  (±50 / ±15 / ±20 mm), the neck's roll and rivet holes, the placed end's fixity, sensor noise
  (σ 0.05 mm / 0.05°), and by flag the tyre, grade, cross slope, crests and the pile-top height
  (`SampleDraw` in `placement_run.cc`). **Nothing in it is wind, a rut, sun on a sensor, a joint
  clearance that differs from bay to bay, a pile outside its maker's tolerance, or a stop mid-placement.**
- **Three causes look largest; the scene shows none of them:**
  1. **Wind on the carried bay while its end is aligned, inserted and set down.** At a 12 m/s gust (at
     10 m), the flat bay takes 326-1,085 N of vertical load (0.08-0.27 of its weight). That is 163-543 N
     on each cradle. The scene's tightest Z force is 2,996 N against a 3,000 N limit, so only 4 N are left.
     The same gust moves the end of each 3.02 m overhang by 0.76-2.54 mm, while the bare joint captures
     ±0.5 mm. It also applies a roll moment of 194-646 N·m. At the site, gusts of 8-12 m/s, below
     any stop rule proposed so far, blow in **25.5 % of hours**.
  2. **Ruts from the rovers' own traffic on wet ground.** Every bay of an aisle is a pass in and a
     pass out: about 34 passes at an aisle's mouth. Published multi-pass rutting grows as n^(1/a),
     with a = 1.83-2.51, which makes the ruts 4.1-6.8 times the first pass. The 0.20 m body grounds
     on the crown from a first-pass rut of only 29-49 mm. A 50 mm rut under one track rolls the
     stopped rover 2.6°. The scene draws no roll at all.
  3. **Direct sun on the joint's sensors.** The snapshot camera is tested to 1,500-3,000 lux, and its
     maker calls direct sun (32,000-100,000+ lux) "not feasible" unshaded. The profilers' maker calls
     its imager "highly sensitive to ambient light" and publishes no limit. In the scene the sensors
     never fail.
- **Next:** the joint's clearance and ovality bay to bay (A500's bore gives −0.53 to +2.53 mm against
  the 1 mm design, and EN 10219-2's 2 % out-of-round closes a 1 mm clearance by itself), then wind on
  a placed bay that the makers would have stowed. After those come piles that are plumb-out or
  remediated after refusal, and stops mid-placement.
- **Not found anywhere:** an installation wind limit from any tracker maker (Nextracker, Array,
  GameChange, Trina, Arctech, PVH: only "rotate to construction stow" rules); any robotic installer's or
  carrier's wind, slope or ground limit (Terabase, Charge, Maximo, Built, Leapting); an as-built pile
  survey with a share out of tolerance beyond one case (2.5 %); RTK fix availability on solar sites;
  any fault rate for a field machine's drive, battery or safety stops.

## Run it

    python3 -I docs/field-placement-fault-causes/derive.py      # every derived figure (standard library)
    python3 -I docs/field-placement-fault-causes/rows.py --check docs/field-placement-fault-causes/README.md

`rows.py` holds R1's rows. It writes `causes.csv` (R4) and checks that the table below matches them and
that every row's source is a link or "ours".

Fixed inputs (`derive.py`): bay 10.616 × 2.382 m, 410 kg; air 1.20 kg/m³; log-law wind at the bay's
1.8 m = 0.705 × the wind at 10 m (z0 0.03, as the site-weather study); normal-force coefficient of the
flat bay in gusty cross-flow Cn 0.3-1.0 (ours; the same range as 356), centre of pressure at the quarter
chord (0.596 m off the axis); across drag on a 0.20 m edge at Cd 2.0 (ours); tube EI 4.18·10⁵ N m²;
overhang 3.02 m past `hold_3`/`hold_7`; masts 206/640/2,167 kN/m at the hand-over, 25/85/340 at 2.0 m
(235); laden rover 2,855.4 kg, track 1.10 m, body clearance 0.20 m, wheel Ø 728 mm.

## R1: fault causes

Ids: W weather, G ground, P piles, T tube and bay, S sensing and positioning, O others. Phases are
travel, entry, alignment, insertion, set-down, release and exit. The spread column gives the figures,
and the basis column says where each comes from.

<!-- R1 -->
| id | cause | what goes wrong | phase | quantity that varies | spread | basis | source | could today's scene show it |
|---|---|---|---|---|---|---|---|---|
| W1 | Wind on the carried bay | gusts load the 25.3 m2 bay up or down and roll it: the cradles' Z force, the ends' sag and the masts' sway change while the end is aligned, inserted and set down; the hand-over (ends still within 2 mm) may never come | entry, alignment, insertion, set-down | 3-s gust at 10 m; normal-force coefficient of the flat bay (m/s) | site hours over 8/10/12/15 m/s: 33.2/17.6/7.7/1.8 %; at 12 m/s: 326-1,085 N vertical (0.08-0.27 of the bay's weight), 163-543 N a cradle, roll 194-646 N m, the overhang's end 0.76-2.54 mm (bare joint captures +/-0.5) | published (site record); derived (loads, derive.py); ours (Cn) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) | with added: a gust force and roll moment on the bay (none in the scene) |
| W2 | Wind on the laden rover | a side gust tips the laden rover or lifts its windward wheels in travel and entry | travel, entry | gust at 10 m; cross slope; acceleration (m/s) | tip ratio 1.33 holds to 26.6-32.9 m/s on the flat, 11.2-13.8 m/s on a 15 % cross slope at 2 m/s2 (356); windward wheels lift on the flat at 37.6-56.3 m/s | derived (356; derive.py); ours (Cn) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) | no (travel is not in the scene); with added: a side force in the driven entry |
| W3 | Wind on the placed bay before its row is stowed | the released bay sits flat and unlocked in roll on a row the makers would have stowed: a gust turns it on its saddles, lifts it or loads its one joint | release, exit, until the row is stowed | gust at 10 m (m/s) | roll 194-646 N m at a 12 m/s gust; lift-off of a free bay at 23.1-42.2 m/s (Cn 1.0-0.3); NX: rotate the row to lockout stow once modules are on; PVH: construction stow does not ensure integrity in strong wind until energised; Arctech: modules only after dampers and springs, then stow at 30 deg | published (makers' manuals); derived (loads) | [link](http://web.archive.org/web/20260210025351/https://www.scribd.com/document/499460807/A-23-1-PDM-000176-NEXTracker-NX-Horizon-2-4-1-Short-Rail-Installation-Manual-Rev-B) [link](http://web.archive.org/web/20261122002355/https://www.scribd.com/document/671463280/AXD-PVH-AS-MAN-0001-03-A9-Installation-Manual-EN-ES-6) [link](http://web.archive.org/web/20261122002350/https://www.scribd.com/document/536100177/2021021906-BR-Gera-PV-Nova-Cruz-2-587MW-Skyline-Installation-Manual-20210702-V1-compressed-1-31-60) | with added: wind on the placed bay after release (its support is a joint and a saddle) |
| W4 | Rain, thunder and heat | work stops, or the safety scanner stops the rover mid-placement in heavy rain; heat stops machines | all | rain rate; thunder; temperature (mm/h; C) | site hours: rain > 1 mm/h 2.0 %, thunder 0.4 %, > 35 C 1.2 %; scanner: reliable < 10 mm/h, occasional safe stop 10-30, off > 30; Leapting: heat downtime at 43-48 C | published | [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) [link](https://www.sick.com/dk/en/safe-productivity-faq-how-the-outdoorscan3-handles-rain-/w/outdoorScan3-handels-rain) [link](https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf) | no (a stop rule); a mid-placement stop: see O1 |
| G1 | Ruts from the rovers' own traffic on wet ground | every bay of an aisle is a pass in and out: ruts deepen until the body grounds on the crown, and a rut under one track rolls the rover at its stop | travel, entry, the stop's pose | first-pass rut; passes; multi-pass exponent a (mm) | 34 passes at an aisle's mouth (2 rows x 8.4 bays x in and out); ruts grow n^(1/a): 4.1-6.8x the first pass; the 0.20 m body grounds from a first-pass rut of 29-49 mm; one track in a 50 mm rut rolls the rover 2.6 deg | published (multi-pass law and a); derived; ours (first pass, one path) | [link](https://www.formec.org/images/proceedings/2012/S_10_5.pdf) | with added: a roll draw at the stop (none today) and a rutted profile in 365's travel model |
| G2 | Soft ground under the stopped rover | the rover sinks or rises as the bay's 4 kN moves to the piles; its pitch and roll drift during insertion | alignment, insertion, set-down | cone index; sinkage under load change (MPa; mm) | design CI 0.5-1.5 MPa (367; no work below 0.5); sinkage change while stopped not found | published (CI floor, in 367); ours (sinkage) | [link](https://github.com/org-004/solar-bay-assembly/blob/org/367-find-whether-the-laden/docs/rover-drive/soil367.md) | with added: a soil spring and creep under the tyres (the tyre flag 150-500 kN/m stands in for stiffness only) |
| G3 | Potholes, trenches, rocks in the aisle | a wheel drops: the bay is jolted, the strut bottoms, the rover stops short or off line | travel, entry | gap or pothole depth (mm) | 365's design: ISO 8608 class D + one 100 mm pothole; an open 0.30/0.45/0.60 m trench drops the 728 mm wheel 32/78/158 mm against 100 mm of strut; PVH: terrain free of rocks, undulation +/-200 mm | published (ISO class, PVH); derived (drop) | [link](https://github.com/org-004/solar-bay-assembly/blob/org/365-aisle-roughness/docs/rover-field-speed/README.md) [link](http://web.archive.org/web/20261122002355/https://www.scribd.com/document/671463280/AXD-PVH-AS-MAN-0001-03-A9-Installation-Manual-EN-ES-6) | no in the placement scene; yes in 365/370/379's travel model |
| G4 | Slope and undulation at the stop | the bay meets the placed neck pitched; a dip past the neck's rise puts its far end on the saddle first | alignment, insertion | grade, cross slope, bend at a pile (% ; deg) | along 15 % typical (to 23.5 %), across 5-15 %; bends 0.75-2 deg; 312: <= 0.35-19 % of joint piles past 2-0.3 deg | published (makers, survey; in 169/312) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/rover-undulation) | yes (--grade, --cross, --crest; not drawn per bay) |
| P1 | Pile place and top within the maker's tolerance | the seat is off where the rover expects it | alignment, set-down | along, across, top height (mm) | Trina: +/-50 along, +/-15 across, +/-20 top (drive post +/-10); Array: +/-12.7 top | published | [link](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf) [link](https://www.solaris-shop.com/content/DuraTrack%20DA%20Installation%20Guide.pdf) | yes (drawn: +/-50, +/-15, +/-20 mm) |
| P2 | Pile plumb | a leaning pile moves its top beyond the place tolerance | alignment, set-down | plumb N-S / E-W (deg) | Trina +/-3 / +/-1.5 deg: the top moves 63-77 mm along, 32-38 mm across at 1.21-1.47 m reveal (the scene draws +/-50, +/-15); Built RPS 25: plumb +/-1 deg | published; derived | [link](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf) [link](https://assets.builtrobotics.com/production/public/download/Technical-Specifications-Online.pdf) | with added: a plumb draw (or a wider across draw) |
| P3 | Piles outside tolerance as built | a seat beyond the attachments' range or the entry band | entry, alignment, set-down | share of piles outside tolerance (%) | one site: 6 of 244 piles adjusted (2.5 %) at about 1 in tolerance; 3-4 cm deviations cause install issues; EPCs inspect 5-10 % of piles (some 100 %) | published (one case; QC practice) | [link](https://www.trimble.com/en/resources/construction/customer-story/colorado-based-solar-installers-technology-shift-delivers-full-site-benefits) [link](https://www.sitemark.com/blog/pile-height-deviation-in-solar-construction-why-it-happens-and-why-it-matters/) [link](https://www.dnv.com/article/sinking-solar-230080/) | with added: a tail draw beyond the maker's tolerance |
| P4 | Pile top above the cradle's reach | the hold_7 cradle runs out of stroke and the bay cannot reach its seat | set-down | pile top over ground (m) | design case 1.21-1.47 m with 0 stroke margin at 1.47; +/-20 mm tolerance; 1.70-1.83 m on some sites | published (practice, in 171); lib (stroke) | [link](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf) | yes (--pile-top; +/-20 mm drawn) |
| P5 | Refusal piles cut, re-driven, moved or replaced | a remediated pile stands lower, of another section or moved along: inside the rover's pile-free 7.20 m entry band, or off its joint offset | entry, set-down | refusal share; remediated pile's place (%; mm) | up to 7 % (schedule case), 20-30 % needs geotesting, 29 % ground-screw break-even, 50 % stress case; cut-and-drill remediation; the remediated pile's place: not found | published (refusal shares); ours (place) | [link](https://www.terrasmart.com/about-terrasmart/company/neutralizing-foundation-risks-builds-solar-success/) | with added: a moved or lowered pile in the entry check |
| P6 | Pile twist | the bracket and saddle are yawed under the bay | set-down | twist (deg) | Trina +/-5 deg standard post, +/-1 drive post; Built RPS 25 +/-1 deg | published | [link](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf) [link](https://assets.builtrobotics.com/production/public/download/Technical-Specifications-Online.pdf) | with added: a saddle yaw draw |
| P7 | Bracket or bearing missing, loose or set at the wrong hole | no seat, or a seat a hole pitch off: the bay is set on nothing or high | set-down, release | share of seats wrong (%) | rate not found; NX sets bracket height by M12 pins in holes; QC samples 5-10 % of piles | published (practice only) | [link](http://web.archive.org/web/20260210025351/https://www.scribd.com/document/499460807/A-23-1-PDM-000176-NEXTracker-NX-Horizon-2-4-1-Short-Rail-Installation-Manual-Rev-B) [link](https://www.dnv.com/article/sinking-solar-230080/) | with added: a missing or stepped seat; P8's check must see it |
| T1 | Joint clearance per bay | the plain end's bore and the neck vary: too tight wedges at entry, too loose lets the joint tilt | insertion | diametral clearance (mm) | A500 bore 116.47-119.53 mm vs a 117 mm neck: -0.53 to +2.53 mm (design 1.0); swage tolerance not published | published (A500, in 301); derived | [link](https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf) | with added: clearance drawn per bay (a flag today) |
| T2 | Ovalised or dented tube end | an oval or dented plain end refuses the neck | insertion | out-of-roundness (mm) | EN 10219-2: 2 % = 2.48 mm on 124: least bore 116.76 mm < 117 mm neck (-0.24); handling dents not found | published; derived | [link](https://products.tatasteelnederland.com/product-ranges/tubes/structural-tubes) | with added: an oval bore in the joint model |
| T3 | Bow of the carried and placed bays | the end's axis and place differ from the line through the grips | alignment, insertion | bow over 10.616 m (mm) | A500 22.1 mm: end angle 0.48 deg (joint 0.57 at c 1 mm), end 18 mm off the grips' line; half: 0.24 deg, 9 mm | published (420); derived | [link](https://github.com/org-004/solar-bay-assembly/blob/org/420-find-how-straight-real/docs/rover-cell-tube-bow/README.md) | with added: a bowed bay (the profilers see the end relative to the neck) |
| T4 | Sun on one side of the bay | a temperature difference bows the placed bay toward the shade | alignment, insertion | temperature difference across the tube (K) | 2-5 K: end angle 0.06-0.15 deg | ours (dT); derived | ours | with added: as T3 |
| T5 | Neck roll and rivet holes | the holes do not line up with the latch pin | insertion, release | neck roll; hole place (deg; mm) | neck roll +/-5 deg; hole and pin place drawn (119) | ours (119) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/field_placement/placement_run.cc) | yes (drawn) |
| S1 | Sun on the snapshot camera | P1's structured-light snapshot returns noise or nothing in direct sun | alignment (P1) | ambient light at the joint (lux) | tested to 1,500-3,000 lux; direct sun 32,000-100,000+ (11-67x); maker: not feasible unshaded | published | [link](https://support.zivid.com/en/latest/camera/support/faq.html) | with added: frame loss and noise by ambient light (the scene's sensor never fails) |
| S2 | Sun on the laser profilers | P3-P8's profiles drop out or jump when sun reaches the joint or the far saddle | alignment to release | ambient light (lux) | maker: imager highly sensitive to ambient light, shield where it is high; no lux limit published | published (qualitative) | [link](https://ap.lmi3d.com/manuals/gopxl/gopxl-1.1/LMILaserLineProfiler/Content/SafetyMaint/EnvironmentAndLighting.htm) | with added: as S1 |
| S3 | Dust, rain and vibration on sensors and I/O | signal drop-outs, noise, failed connectors | all | drop-outs (per hour) | off-the-shelf I/O and sensors failed in dust, vibration, moisture (Built, Queensland); lidar points fall from 10-20 mm/h rain | published (qualitative) | [link](https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf) [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC10051412/) | with added: drop-outs; no rate exists |
| S4 | Positioning drop-outs | a lost or wrong RTK fix stops the rover short, off line or not at all | travel, entry | fix availability; wrong-fix error (% ; m) | machines grounded for days where the sky was blocked; multipath loses the fix or fixes wrong; no rate for solar sites found | published (cases) | [link](https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-enabling-infrastructure-development-harsh-environments) [link](https://rtkdata.com/rtk-multipath-fix-dropouts/) | yes within the stop draw (+/-0.10 m, +/-1 deg); with added: a stop outside it |
| O1 | People and machines in the aisle; safety stops | the scanner or an operator stops the rover mid-insertion or mid-set-down; the bay is left half in | all | stops per bay (per bay) | Leapting: crew interaction the primary safety constraint; a two-module buffer kept; rate not found | published (qualitative) | [link](https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf) [link](https://www.sick.com/dk/en/safe-productivity-faq-how-the-outdoorscan3-handles-rain-/w/outdoorScan3-handels-rain) | with added: a stop at a random time and the controller's recovery |
| O2 | Battery, drive and electronics faults; heat | the rover stops with a bay held or half placed | all | faults per hour (per hour) | Leapting: overheating downtime at 43-48 C; no fault rate published by any maker found | published (qualitative) | [link](https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf) [link](https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf) | no |
| O3 | The rover's stop | the bay arrives off its place and heading | entry | stop place, heading, pitch (m; deg) | +/-0.10 m, +/-1.0 deg, pitch +/-1.1 deg | ours (166, 215) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/field_placement/placement_run.cc) | yes (drawn) |
| O4 | Tyres and their ground | body modes and settle differ by site | alignment to release | tyre vertical stiffness (kN/m) | 150-500 kN/m (128); envelope tyre 215 | published (in 128, 379) | [link](https://github.com/org-004/solar-bay-assembly/blob/main/field_placement/placement_run.cc) | yes (--tyre-k; sensed by mode_sense) |
<!-- /R1 -->

## R2: what builders and operators publish

| Area | Who | What they publish | Link | Date |
|---|---|---|---|---|
| Tracker maker, installation in wind | Nextracker NX Horizon (PDM-000176 Rev B) | "Once modules have been securely installed, rotate the row to lockout stow" with a hand-held controller, within 5° of the maximum angle toward the Construction Set's direction. **No installation wind speed** | [manual (archive)](http://web.archive.org/web/20260210025351/https://www.scribd.com/document/499460807/A-23-1-PDM-000176-NEXTracker-NX-Horizon-2-4-1-Short-Rail-Installation-Manual-Rev-B) | 2019-03 |
| Tracker maker, installation in wind | PVH AxoneDuo (AXD-PVH-AS-MAN-0001 Rev 9) | Each tracker is set to construction stow once assembled; this "does not ensure 100% integrity of the trackers in strong wind events" until the plant is energised with the wind alarm. Terrain undulation ≤ ±200 mm. **No wind speed** | [manual (archive)](http://web.archive.org/web/20261122002355/https://www.scribd.com/document/671463280/AXD-PVH-AS-MAN-0001-03-A9-Installation-Manual-EN-ES-6) | 2023-03-08 |
| Tracker maker, installation in wind | Arctech SkyLine | Modules only after dampers and springs are installed; stow at 30° toward the prevailing wind after installation (portable battery on the motor). **No wind speed** | [manual (archive)](http://web.archive.org/web/20261122002350/https://www.scribd.com/document/536100177/2021021906-BR-Gera-PV-Nova-Cruz-2-587MW-Skyline-Installation-Manual-20210702-V1-compressed-1-31-60) | 2021-07-02 |
| Tracker maker, tolerances | Trina Agile 1P | Posts ±50 mm between, ±15 across, +/−20 mm top (drive ±10); plumb ±3° / ±1.5°; twist ±5°; slopes ≤ 20 % N-S, 10 % E-W; "breaking plates" stop tubes sliding through bearings "due to slopes or wind". **No wind speed** | [manual (archive)](http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf) | 2021-07-23 |
| Tracker maker, tolerances | Array DuraTrack DA | Pile height ±0.5 in, at the column top; "High wind events can exert extreme forces"; design 90 mph. **No installation wind speed** | [guide](https://www.solaris-shop.com/content/DuraTrack%20DA%20Installation%20Guide.pdf) | 2014-01 |
| Tracker maker | GameChange, FTC, Soltec | Design wind ratings only (105-150 mph); installation manuals behind logins. **Not found** | [NX datasheet (design wind)](https://info.nextracker.com/hubfs/2024%20Datasheets/nxt_NX_Horizon_Datasheet_090723.pdf) | 2023-09-07 |
| Robotic carrier of built tubes | Terabase Terafab V2 | "Rovers" carry tubes from the on-site line to "prepositioned tracker mounts"; > 20 MW a week; "factory-grade precision ... year-round". **Wind, slope, ground limits, uptime: not found** | [PV Tech](https://www.pv-tech.org/terabase-completes-testing-terafab-v2-technology-ready-commercial-sales/), [pv magazine USA](https://pv-magazine-usa.com/2026/04/02/terabase-energy-invests-in-automation-and-engineering-to-streamline-solar-construction/) | 2026-03; 2026-04-02 |
| Robotic bay installer | Charge Robotics | 40 ft bays of ~800 lb; all mechanical install but the first piles. **Limits and rates: not found** | [MIT News](https://news.mit.edu/2025/charge-robotics-makes-solar-projects-cheaper-faster-portable-factories-0312) | 2025-03-12 |
| Robotic module installer | Leapting MMR 2.0 (ARENA, Cloudbreak) | Wind changed operating arrangements; "documented and approved wind operating limits" still to be set (none given). Not tested in rain; flat ground only; heat downtime at 43-48 °C. 5,838 modules; ~4 % placed by hand; 1 damage event (0.034 %) | [ARENA report](https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf) | 2026-08-20 |
| Robotic module installer | AES Maximo, Sarcos | On-site weather station, no threshold; **stops and uptime: not found** (as 411) | [Maximo fact sheet](https://www.aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf) | 2025-05 |
| Robotic piling | Built Robotics RPD 35 / RPS 25 | RTK GPS and lidar fusion; pile twist ±1°, plumbness ±1° (RPS 25). Queensland: off-the-shelf I/O and sensors failed in dust, vibration, moisture; replaced with industrial-grade. **Position accuracy, wind or ground limits: not found** | [spec sheet](https://assets.builtrobotics.com/production/public/download/Technical-Specifications-Online.pdf), [ARENA lessons](https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf) | © 2026; 2025-07 |
| As-built piles, machine guidance | Trimble (NESCO, GAYK HRE5000 + Groundworks) | "Only had to adjust six out of 244 piles" (2.5 %); about 1 in tolerance each way; 95 % post accuracy | [customer story](https://www.trimble.com/en/resources/construction/customer-story/colorado-based-solar-installers-technology-shift-delivers-full-site-benefits) | 2023-10-16 |
| As-built piles, survey | Sitemark (drone QC) | Deviations of "as little as 3-4 cm" cause issues in structure installation; no share given | [blog](https://www.sitemark.com/blog/pile-height-deviation-in-solar-construction-why-it-happens-and-why-it-matters/) | not shown |
| As-built piles, QC | DNV | Some EPCs inspect 5-10 % of piles, others 100 %; sinking piles force trackers and modules off | [article](https://www.dnv.com/article/sinking-solar-230080/) | 2022-09-12 |
| Pile refusal | Terrasmart | Up to 7 % in a schedule case; 20-30 % needs geotesting; 29 % ground-screw break-even; 50 % stress case; cut-and-drill remediation $75 a pile | [article](https://www.terrasmart.com/about-terrasmart/company/neutralizing-foundation-risks-builds-solar-success/) | 2022-01-03 |
| Weather stand-down | site record (356), module makers, lifters | Site gust record (above); vacuum lifters 8 m/s; work platforms 12.5 m/s; DMEGC no hoisting above wind level 6 (10.8-13.8 m/s); a crane cannot lift a bay in 1.4 m/s by Liebherr's area rule | [site-weather report](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) (links there) | 2026-12-08 |
| Weather stand-down, lightning | Perry Weather (vendor) | 30-minute stand-down after each strike, reset by each new strike | [case study](https://perryweather.com/?p=11456) | not shown |
| Safety scanner | SICK outdoorScan3 | Reliable < 10 mm/h rain; 10-30 mm/h occasionally takes rain for an object and stops safely; > 30 mm/h safe OFF until the rain stops | [FAQ](https://www.sick.com/dk/en/safe-productivity-faq-how-the-outdoorscan3-handles-rain-/w/outdoorScan3-handels-rain) | not shown |
| 3D sensing in sun | Zivid; LMI Gocator | Zivid: tested to 1,500-3,000 lux, direct sun not feasible unshaded. LMI: imager highly sensitive to ambient light, shield it; no lux figure | [Zivid FAQ](https://support.zivid.com/en/latest/camera/support/faq.html), [LMI](https://ap.lmi3d.com/manuals/gopxl/gopxl-1.1/LMILaserLineProfiler/Content/SafetyMaint/EnvironmentAndLighting.htm) | current |
| Positioning | EUSPA (Follobanen); RTKdata | Machines without multi-constellation receivers were grounded for days where fences blocked the sky; multipath loses the fix or fixes wrong. **Fix availability on solar sites: not found** | [EUSPA](https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-enabling-infrastructure-development-harsh-environments), [RTKdata](https://rtkdata.com/rtk-multipath-fix-dropouts/) | not shown |
| Ground, multi-pass rutting | Wijekoon et al., FORMEC 2012 (Skogforsk field test) | Abebe's S_n = S_1·n^(1/a), a fitted 1.83-2.51 on soft soil (Abebe: 2-3) | [paper](https://www.formec.org/images/proceedings/2012/S_10_5.pdf) | 2012-10 |
| Tube | Tata Steel (EN 10219-2) | Out-of-roundness 2 % for D/T < 100; OD ±1 % (min ±0.5 mm) | [page](https://products.tatasteelnederland.com/product-ranges/tubes/structural-tubes) | current |

Also searched with nothing found: a tracker maker's or EPC's wind speed for setting tubes or modules; a published
rate of brackets missing or misplaced; any carrier's (Terabase rover, straddle carrier) published wind limit with a
long load; rut depth on solar sites after rain.

## R3: the ten causes most likely to dominate this rover's fault count

The rank combines two things: how often the cause is present while the rover works, and how far it
reaches past a limit the scene already counts. It is a judgement, not a rate, because no source gives
rates.

| # | Cause (R1) | Number | Design change that would remove it |
|---|---|---|---|
| 1 | Wind on the carried bay (W1) | 12 m/s gust: 163-543 N a cradle against 4 N left on the tightest Z (989 N static headroom, used up at 16.2-29.6 m/s); end of the overhang 0.76-2.54 mm against ±0.5 bare capture (reached at 5.3-9.7 m/s); roll 194-646 N·m; 8-12 m/s gusts 25.5 % of site hours | Feed the cradles' load cells' wind load forward and seat the far end on its saddle before the slide; give the joint its 3 mm lead-in (±3.5 mm, reached only at 14.1-25.7 m/s); set the stop rule from these figures, not from lifting practice |
| 2 | Ruts from own traffic (G1) | 34 passes at an aisle's mouth; ruts 4.1-6.8× the first pass; body grounds from a 29-49 mm first-pass rut; 50 mm under one track rolls the rover 2.6° | Vary each rover's track across the aisle (no single path); the level control (352) lifts the body; lower tyre pressure on wet days; draw roll at the stop |
| 3 | Sun on the joint's sensors (S1, S2) | 11-67× the camera's tested light; profilers unrated | A shroud over the joint and far saddle (the carried bay already shades from high sun; low sun reaches under), band-pass filters and pulsed lasers; test outdoors before buying |
| 4 | Joint clearance and ovality bay to bay (T1, T2) | A500 bore: clearance −0.53 to +2.53 mm against design 1.0; EN 10219-2 ovality alone −0.24 mm | Size the plain end (expand or calibrate it, as the swage does the neck) or a flared lead-in; buy to a stated bore; draw c per bay |
| 5 | Wind on the placed, unstowed bay (W3) | Roll 194-646 N·m at 12 m/s on a bay free in roll; lift-off 23.1-42.2 m/s; makers stow rows once modules are on | Lock the placed bay's roll at release (a clamp at its saddle or the drive's brake through riveted joints); place only rows whose drive can hold or stow them |
| 6 | Piles plumb-out and outside tolerance (P2, P3) | Trina plumb moves a 1.21-1.47 m top 63-77 mm along, 32-38 mm across, against draws of ±50 / ±15; one site adjusted 2.5 % of piles | Read the as-built pile survey before driving in (skip and report piles beyond the range); widen the scene's across draw; the attachments' ±100 mm range already covers most |
| 7 | Refused and remediated piles (P5) | 7 % (schedule case) to 20-30 % on hard sites; a moved pile can sit in the 7.20 m pile-free entry band | Take the as-built file into the entry plan; allow entry from the far side; for the row-builder, keep remediated piles on their nominal station |
| 8 | Stops mid-placement: people, scanner in rain, faults (O1, W4, O2) | Scanner stops occasionally at 10-30 mm/h and is off above 30; rain > 1 mm/h is 2.0 % of hours; no stop rate published | Make every phase stoppable and recoverable (retreat the slide, hold the bay) and count it; geofence the aisle |
| 9 | Trenches, potholes and soft ground (G3, G2) | A 0.45 m open trench drops the wheel 78 mm, a 0.60 m one 158 mm, against 100 mm of strut; CI below 0.5 MPa stops work | Plate or backfill crossings before rovers run; crawl over known crossings; the soil spring in the scene |
| 10 | Brackets missing or at the wrong hole (P7) | Rate not found; QC samples 5-10 % of piles | Sense the seat before release (P8) and keep the bay held when it is missing |

Bow (T3: 0.48° and 18 mm at A500's limit) ranks below these because the profilers measure the carried end
relative to the placed neck. Heat (T4: ≤ 0.15°) is small against the joint's 0.57°.

## R5: a yardstick for "close to zero"

| Machine | Figure | Link |
|---|---|---|
| Leapting MMR 2.0 (5,838 modules, Pilbara, 2026) | targets ≥ 90 % availability, ≤ 5 % rework; ~4 % of modules placed by hand (first on each tracker, rotated ones); damage 0.034 %; availability achieved **not reported** | [ARENA](https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf) |
| GPS-guided pile driving (one site) | 95 % post accuracy; 6 of 244 piles adjusted | [Trimble](https://www.trimble.com/en/resources/construction/customer-story/colorado-based-solar-installers-technology-shift-delivers-full-site-benefits) |
| Autonomous haul trucks | an example of 95 % truck availability that still lost hours to network outages (commentary, not a measured fleet figure) | [Skillings](https://www.skillings.net/?p=99745) |
| Terabase, Charge, Maximo, Built, Sarcos | **not found** | above |

Against these, the program's measure (faults per 1,000 bays, toward zero) asks for better than 1 in 1,000.
The only published field figure that counts robot-caused events is Leapting's damage rate, 0.34 per 1,000
modules. Its rate of work left to people, 40 per 1,000, is the one that compares with the owner's "one bay in
ten left to a crew is not acceptable".

## Readings and assumptions

- "Today's simulation" is the placement scene (`placement_sweep`, `SampleDraw`) plus the travel models of
  365/370/379, which are separate scripts. A cause counts as "yes" only where a draw or flag carries it.
- Wind figures are quasi-static: no gust spectrum or dynamic amplification. The 1.8 m height and Cn 0.3-1.0
  are ours. The end's motion counts the beam's bending only, with the grips rigid; mast and cradle compliance
  would add to it.
- The aisle's 34 passes assume one rover path, both rows of an NX-size tracker (76 modules, 8.4 bays) served
  from one aisle, and every pass over the aisle's mouth. The first-pass rut is ours.
