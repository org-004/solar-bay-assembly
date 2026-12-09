# What makes robotic module assembly fail on a real site, and how far off each thing can be (task 411)

A desk study for the fault count (task 410). For each thing a real site leaves uncertain, it records
what goes wrong, at which operation, how much the thing varies and on what basis, and whether today's physics
(`library/physics.md`) could show it. The study makes no rate guesses: where no source exists, the row
says so. Sources were read 2026-12-09. **Basis**: *published* (linked), *derived* (computed by
`derive.py` from published or stated inputs), *ours* (an estimate with its reason).

## Headline

- **Three causes look largest, and no simulation of ours covers any of them yet:**
  1. **Direct sun on the 3D cameras.** The structured-light camera class the error budget uses is
     tested to 1,500-3,000 lux. Direct sun is 32,000-100,000+ lux (11-67 times more), and the maker
     calls it "not feasible" without shading. Every look in sun is at risk.
  2. **Wind on modules standing on a part-emptied pallet.** At a 5° lean, one module tips at a
     5.2 m/s gust (at 10 m). A Beaufort 5 wind (8.0-10.7 m/s) tips a stack of 2-4. LONGi publishes
     the same order: Beaufort 5 overturns fewer than 10 modules leaning past 85°.
  3. **A torque tube bowed as made.** ASTM A500 allows **22.1 mm** of bow over 10.616 m. Sideways,
     that puts neighbouring rails up to **9.5 mm** apart across the tube at the tube's ends. The
     module between them takes at most 4.4 mm, even yawed to the limit of its play (±2.20 a side).
     At half the allowed bow, the end modules already fail (4.8 mm).
- Wind on a held module (0.46 of its weight at a 12 m/s gust) and wet glass (cup friction 0.5 →
  0.2-0.3, so a grip with a safety factor of 2 is left at 0.8-1.2) come next.
- **Not found anywhere:** published stop, mis-pick or availability figures for any robotic module
  installer or tracker line (Maximo, Sarcos, Terabase, Rosendin/ULC, Comau), rivet feed fault rates,
  and a vacuum-lifter maker's own wind rating. The only wind figure found is a glass-lifting
  distributor's 8 m/s.

## Run it

    python3 -I docs/rover-cell-fault-causes/derive.py                      # every derived figure below
    python3 -I docs/rover-cell-fault-causes/rows.py --check docs/rover-cell-fault-causes/README.md

`rows.py` holds R1's rows. It writes `causes.csv` (R4) and checks that every row's source is a
link or "ours" and that the table below matches it.

Fixed inputs (`derive.py`): module 2,382 x 1,134 mm (2.701 m²), 32.4 kg (`parts.md`); air 1.20
kg/m³; flat-plate normal-force coefficient Cn 1.2 broadside; wind at the arms' 2 m = 0.723 x wind
at 10 m (log law, z0 0.03, as `docs/site-weather/report.md`); tube 10.616 m, Ø124, rail pitch
1,144; steel 12e-6/K, aluminium 23.1e-6/K.

## R1: fault causes

Ids: W weather, G grip, P pallet, T tube, S sensing, F fastening, B base and rover, E power and
climate. The spread column ends with its basis. "Physics today": what `run_physics` would need
added to show the cause, or "no" when no added model would show it there.

| id | cause | what goes wrong | operation | quantity that varies | spread | source | physics today |
|---|---|---|---|---|---|---|---|
| W1 | Wind on a module held by suction | gust load adds to the arm's torque and the grip's load; the 2.70 m2 sail moves the module off its set-down gate (3 mm, 0.15 deg) | module take, carry, set | gust at 10 m (force at 2 m, Cn 1.2) | 8-15 m/s gust: 65-229 N = 0.20-0.72 of the module's weight, 0.10-0.34 of module + gripper; site hours over 12 m/s gust 7.3-7.7 % (derived (force); published (site record; lifter limit 8 m/s)) | [link](https://www.ggrgroup.com/news/ggrs-guide-to-using-cranes-and-vacuum-lifters-in-windy-weather/) [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) | with added: a wind force (xfrc_applied) on the carried body; slip needs a suction model (today a weld) |
| W2 | Wind on modules left standing on the pallet | the outer modules of a part-emptied pallet tip over or fall against the arm | module take (pallet) | gust; lean from vertical; modules left | one module at 5 deg lean tips at a 5.2 m/s gust (2 deg: 3.3); Beaufort 5 (8.0-10.7 m/s) tips a stack of 2-4; maker: Beaufort 5 overturns < 10 modules at > 85 deg (published (maker); derived (tip speed)) | [link](https://canalsolar.com.br/en/problems-in-transporting-large-photovoltaic-modules/) [link](https://aikosolar.com/wp-content/uploads/2025/07/Unpacking-Manual-202507.pdf) | with added: the pallet's modules as free bodies with contacts and a wind force (today a pallet_hold weld) |
| W3 | Wind on a released module before its rivets | the module lifts or slides off its located place between release and the first rivet | module set to first rivet | gust; net normal-force coefficient of a flat module near the ground | lift-off at 17.7 (Cn 1.2) to 35.4 m/s (Cn 0.3) gust at 10 m; sliding earlier, not quantified (ours (Cn); derived (speed)) | ours | yes, with added wind force on the free module (its contacts and friction 0.61 exist) |
| W4 | Rain, thunder, heat | the cell stops: module makers forbid handling wet modules and unpacking in rain; lightning; crew heat rule | all | rain > 1 mm/h; thunder; > 35 C | 0.41 + 0.15 + 0.28 h a day lost at the reference site (each alone) (published) | [link](https://cdn.shopify.com/s/files/1/0079/6003/5417/files/Trina-Solar-Panel-Installation-Manual-IEC-UL-July-2017-EN.pdf) [link](https://github.com/org-004/solar-bay-assembly/blob/main/docs/site-weather/report.md) | no (a stop rule, not physics) |
| W5 | Dew on the glass at the morning start | suction on a wet face loses shear grip (see G1) | module take | nights with dew | 15-95 % of nights (US grasslands); > 75 % (Almeria, semi-arid coast); dust makes dew form above the dew point (published) | [link](https://www.seas.ucla.edu/~pilon/Publications/SOLMAT2021-effect%20of%20droplets%20on%20solar%20cells.pdf) | with added: a suction model whose shear limit is mu x vacuum force |
| G1 | Wet or dusty glass under the cups | the module slips in the cups on the vertical pick from its edge (shear) or on fast moves | module take, carry | friction coefficient cup-glass | dry glass 0.5; wet 0.2-0.3; a grip sized at S 2 for 0.5 is left at S 0.8-1.2 when wet (published) | [link](https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup) | with added: a suction model (shear limit mu x vacuum force) |
| G2 | Dust or grit under a cup's lip | a leak: vacuum falls, the cup lets go or the pick is refused | module take | leak rate / vacuum level | not quantified anywhere found; dirty surfaces named a top vacuum-gripper problem (published (qualitative)) | [link](https://blog.robotiq.com/bid/53128/Vacuum-cups-robot-gripper-Top-5-problems) | no (needs a vacuum flow model) |
| G3 | Swivelling a held module (edge pick to face down) | the grip's safety factor drops when the module turns through vertical | module take to carry | safety factor required | S >= 1.5 smooth dense parts; >= 2 rough/oiled; >= 2.5 when swivelling (published) | [link](https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup) | with added: a suction model |
| P1 | Pallet as the forklift sets it | the pallet sits off its nest; the arm's first pick misses or the pallet sits outside the arm's reach or tilted | pallet delivery, module take | pallet place and yaw on the pad | ours: +/-50 mm, +/-3 deg; unloading pads inclined < 5 deg (maker) (ours (place); published (tilt rule)) | ours | with added: pallet pose spread in the plan; a pallet model (today a weld) |
| P2 | Modules inside the box | each module stands at a different place and lean; the stack leans as it empties | module take | place along the long edge; lean | box 44 mm longer than the module (+/-22 mm); 35 mm free across 31 modules: lean up to 1.8 deg (derived from a maker's box table) | [link](https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf) | with added: module pose spread at the take (the pallet is a weld today) |
| P3 | Packaging that varies | straps, corner protectors, carton or the interconnecting straps of stacked pallets left on: the pick is blocked or the module is dragged | pallet opening, first take | packing method | five standard packing methods at one maker; pallets shipped stacked two high with interconnecting straps; internal straps cut with the modules leaning on a support (published) | [link](https://www.jinkosolar.com/uploads/STORAGE%20AND%20UNPACKING%20INSTRUCTION%20Of%20PV%20Module-1.pdf) [link](https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf) | no |
| P4 | Ground under the pallet wet, soft or inclined | the pallet settles or leans while it empties | module take | pallet tilt | maker: do not unpack from a wet, soft or inclined area (no figure) (published (qualitative)) | [link](https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf) | with added: a pallet model on a tilted pad |
| P5 | Module damaged in the pallet | cracked glass or bent frame: the module must be seen and set aside | module take | share of modules damaged at delivery | not found for delivery; forklift backrests named the leading cause of damage; field breakage 1-2 % (after install, not handling) (published (qualitative; field rates)) | [link](https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf) [link](https://solarbuildermag.com/featured/solar-module-glass-is-spontaneously-breaking-in-the-field/) | no |
| P6 | Module hole rows and frame | the module's two hole rows do not match its rails | module set | hole rows across the width | 1,096 +/- 2 mm (in 398's budget); frame straightness has an acceptance check (IPC-8701) whose limits were not read (published) | [link](https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf) [link](https://www.en-standard.eu/publicdoc/ipc_previews/IPC-8701.pdf) | with added: hole-row spread in the bay model (bay tests) |
| T1 | Torque tube bowed as made | neighbouring rails sit offset across the tube; the module between them cannot take its rivets (play across the tube +/-2.20 a side, 4.4 mm between rails with the module yawed) | rail set, module set | bow over 10.616 m | 0-22.1 mm (ASTM A500 limit, 1/8 in x ft / 5); offset of neighbouring rails up to 9.5 mm at the tube's ends (4.8 at 11 mm bow, 2.4 at 5.5 mm) (published (limit); derived (offset)) | [link](https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf) | with added: a bowed tube in the bay model (hole sites moved) through the rail gate and locate test |
| T2 | Sun on one side of the tube | a temperature difference across the tube bows it toward the shade; adds to T1 | rail set, module set | temperature difference across the tube | 2-5 K (ours): bow 2.7-6.8 mm, neighbouring rails offset 1.2-2.9 mm at the ends (ours (dT); derived (bow)) | ours | with added: as T1 |
| T3 | Tube's growth with temperature | hole pitch differs from the calibrated pitch; each rail locates in its own hole so it does not accumulate | rail set | tube temperature above calibration | +20 to +40 K: 2.5-5.1 mm over 10.616 m, 0.27-0.55 mm a pitch (ours (dT); derived) | ours | with added: tube length scaled |
| T4 | Modules' growth with temperature | hole rows grow +0.51 to +1.14 mm (Al) against the tube's +0.27 to +0.62 a pitch | module set | module temperature | +20 to +45 K (derived (398 scales the pitch to the frames)) | [link](https://github.com/org-004/solar-bay-assembly/blob/org/398-find-how-much-of-each-tool/docs/rover-cell-error-budget/README.md) | yes, as a hole-row spread |
| S1 | Structured-light 3D camera in direct sun | the look returns noise or no points; the rail, module or rivet is placed blind or the step stops | every look | ambient light at the scene | tested to 1,500-3,000 lux; direct sun 32,000-100,000+ lux (11-67 x): not feasible unshaded (published) | [link](https://support.zivid.com/en/latest/camera/support/faq.html) [link](https://support.zivid.com/academy/camera/capturing-high-quality-point-clouds/dealing-with-strong-ambient-light.html) | no (no sensing in physics) |
| S2 | Stereo depth camera in sun and glare | works in strong light but glare and textureless glass give wavy or missing depth | every look | glare; texture | range degrades past ~4 m outdoors (users); maker: use sunlight, avoid glare (published (maker deck; user reports)) | [link](https://forums.intel.com/cipcp26785/attachments/cipcp26785/feeditem_no_topic/6363/1/BKM-For-Tuning-D435-and-D415-Cameras-Webinar_Rev3.pdf) | no |
| S3 | Lidar in rain and dust | fewer points and lower intensity; dust clouds are seen as obstacles | rover index, safety field | rain rate; airborne dust | point count and intensity fall through light rain 10-20 mm/h to intense 30-40 mm/h (published) | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC10051412/) | no |
| S4 | Dust or water on a camera window | a smeared or blocked look | every look | window soiling | not found (ours) | ours | no |
| F1 | Rivet misfeed or jam in the feed | no rivet in the nose, or two; the set is skipped or the head jams | rivet set | feed faults per rivet | rate not published; makers detect a jam by the mandrel-collection window timing out (published (failure mode only)) | [link](https://patents.justia.com/patent/6240613) | no (fastenings not in physics) |
| F2 | Spent mandrel not broken or not cleared | the next rivet cannot load; or a set looks done and is not | rivet set | mandrel break / disposal | rate not published; verified by the break signal or force-stroke energy (published (failure mode only)) | [link](https://patents.google.com/patent/EP0738551) [link](https://patents.google.com/patent/US7024746) | no |
| F3 | Rivet tip misses its passage | the tip lands on the frame; a retry or a damaged flange | rivet set | tip position at the slot | +/-1.40 capture; 398's budget: sum 0.841, RSS 0.342, cross-talk 0.369 mm (derived (398)) | [link](https://github.com/org-004/solar-bay-assembly/blob/org/398-find-how-much-of-each-tool/docs/rover-cell-error-budget/README.md) | with added: sensing and the rivet head (the tip is not in physics) |
| B1 | Bed settling or softening after rain | a station's base tilts during the day; its calibration drifts | all arms | pad stiffness; settlement over a day | pad design 100 MN/m3 (sources 30-430); settlement over a day not found; wetter aggregate deforms more (ours (drift); published (pad range, in skid study 386)) | ours | with added: base pose offsets on the fixed bases |
| B2 | Rover's stop at a station | the tube stops off its expected place | rover index | stop place | a 1,350 kg AMR docks to a marker within +/-2-3 mm, +/-0.25 deg (controlled conditions) (published (analogue)) | [link](https://mobile-industrial-robots.com/ko/products/robots/mir1350/specifications) | with added: the rover's index (not run in physics today) |
| E1 | Power dip on the site supply | drives stop (mains failure), the line stops; held parts rely on vacuum hold | all | sags below 70 % a year | about 18 a year (EPRI DPQ, distribution customers); about 12 a year (PG&E); KR C4 mains tolerance -10/+10 % (published) | [link](https://PGE.com/assets/pge/docs/contact-us/report-an-issue/Short_Duration_Voltage_Sags.pdf) [link](https://wtp.hoechsmann.com/de/lexikon/pdf/kuk_kr_c4_en_2013.pdf) | no |
| E2 | Cold morning | an arm below its operating temperature must warm up before running | all | ambient temperature | KUKA sheets list operation from +5 or +10 C to +55 C (the KR 210 R2700-2's own sheet not read) (published (sibling arms)) | [link](https://www.csir.co.za/sites/default/files/Documents/Annexure_A%5B1%5D.pdf) | no |

## R2: what operators, builders and makers publish

| Area | Who | What they publish | Link | Date |
|---|---|---|---|---|
| Robotic module installer | AES Maximo | An on-site weather station and "a variety of outdoor environments and weather"; no threshold. Vision "self-corrects". 100 MW at Bellefield with 4 robots; 20 MW a month. **Stops, mis-picks, breakage, uptime: not found** | [fact sheet](https://www.aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf), [interview](https://roboticsandautomationnews.com/2026/08/10/interview-with-maximos-nick-hegeman-180000-robotic-installations-of-solar-panels-and-counting/104039/) | 2025-05; 2026-08-10 |
| Robotic module installer | Sarcos O-AMPP (DOE) | Vacuum pick from a delivery vehicle; places "approximately", a worker aligns and clamps. **Wind and stop figures: not found** | [Robot Report](https://www.therobotreport.com/sarcos-completes-solar-panel-installation-demonstration/) | 2023-04 |
| Tracker assembly line | Terabase Terafab | "Hardened against the elements and nature's creatures"; theoretical 2-min cycle; 40 MW installed with V1. **Uptime: not found** | [pv magazine USA](https://pv-magazine-usa.com/2026/04/02/terabase-energy-invests-in-automation-and-engineering-to-streamline-solar-construction/) | 2026-04-02 |
| Robotic module installer | Rosendin / ULC | Two carrier robots keep the setter fed. **No fault data** | [ENR](https://www.enr.com/articles/60249-rosendin-electric-deploys-custom-robots-to-install-solar-panels) | not shown |
| Module maker | LONGi | Beaufort 5 wind overturns modules when fewer than 10 remain leaning past 85°. Anti-tip support needs ≥ 660 kg at 75°. Vertical packs: anti-tip support and counterweight | [article](https://canalsolar.com.br/en/problems-in-transporting-large-photovoltaic-modules/) | 2021-12-29, upd. 2025-06-11 |
| Module maker | LONGi | Do not unpack from a wet, soft or inclined area. Forklift backrests are the leading cause of damage. Pallets ship stacked with interconnecting straps. Box table (place and lean in R1 P2) | [guide v16](https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf) | not shown |
| Module maker | Aiko | Unpacking in rain forbidden (the carton gives way). In high wind do not move modules. Unloading pad tilt < 5°; a flat ground | [manual](https://aikosolar.com/wp-content/uploads/2025/07/Unpacking-Manual-202507.pdf) | 2025-07 |
| Module maker | Jinko | Five standard packing methods. Modules lean onto a support before the last strap is cut. At least two people | [instruction](https://www.jinkosolar.com/uploads/STORAGE%20AND%20UNPACKING%20INSTRUCTION%20Of%20PV%20Module-1.pdf) | 2024 (per search excerpt; PDF unreadable here) |
| Module maker | Trina | No handling when wet or in "high wind"; no number | [manual](https://cdn.shopify.com/s/files/1/0079/6003/5417/files/Trina-Solar-Panel-Installation-Manual-IEC-UL-July-2017-EN.pdf) | 2017-07 |
| Module maker | DMEGC | Do not hoist above wind level 6 (10.8-13.8 m/s) or in heavy rain. Search excerpt only: the file returned 404 on 2026-12-09 | [file](https://www.dmegcsolar.com/upload/img/2024-11/67319aac9f721.pdf) | 2024-11 |
| Vacuum lifter | GGR (distributor) | **8 m/s** (18 mph) the maximum for vacuum lifters, also on a compact crane; no lifting in rain | [GGR](https://www.ggrgroup.com/news/ggrs-guide-to-using-cranes-and-vacuum-lifters-in-windy-weather/) | 2022-02-18 |
| Vacuum lifter | Hird (distributor) | 18 mph | [pocket guide](https://online.flippingbook.com/view/443652253/202/) | not shown |
| Vacuum lifter | Wood's Powr-Grip, Vacuworx, Schmalz | Qualitative only ("if the wind is blowing too hard, lifting may not be an option"). **No wind rating found from a lifter maker** | [WPG](https://www.wpg.com/wind-affects-vacuum-cup-performance), [Vacuworx](https://vacuworx.com/news/new-vacuworx-solar-panel-lifter/) | not shown |
| Vacuum lifter standard | EN 13155:2020+A1:2025 | Vacuum lifters in clause 5.2.2; text paywalled, **not read** | [iTeh](https://standards.iteh.ai/catalog/standards/cen/13c89718-3008-4bb4-ad52-6127d9e1794a/pren-13155-rev) | 2025 |
| Suction design | Schmalz | μ: dry glass 0.5, wet 0.2-0.3, oiled 0.1-0.3. S ≥ 1.5 smooth, ≥ 2 rough/oiled, ≥ 2.5 swivelling | [Schmalz](https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup) | not shown |
| Automated blind riveting | patents (Textron/Avdel, Emhart, others) | Failure modes and their detection: jam (mandrel-collection timeout), mandrel break signal, force-stroke energy, feed and disposal malfunctions. **Rates: not found** | [US 6,240,613](https://patents.justia.com/patent/6240613), [EP0738551](https://patents.google.com/patent/EP0738551), [US7024746](https://patents.google.com/patent/US7024746), [US4754643](https://patents.google.com/patent/US4754643) | 1988-2006 |
| Outdoor depth sensing | Zivid | Tested to 1,500-3,000 lux; direct sun 32,000-100,000+ lux "not feasible", shade the scene | [FAQ](https://support.zivid.com/en/latest/camera/support/faq.html) | current |
| Outdoor depth sensing | Photoneo | ALS Gen3 claims scanning in direct sun (100,000 lux); a claim, no test conditions | [Photoneo](https://photoneo.com/ambient-light-suppression-gen3-pushing-the-boundaries-beyond-the-possible) | not shown |
| Outdoor depth sensing | Basler blaze-101 (ToF) | Usable images at 12.8 W/m² ambient (~60 klux sun as the photometric equivalent) | [Basler](https://docs.baslerweb.com/ambient-light-robustness) | current |
| Outdoor depth sensing | Intel RealSense D4xx | Works in strong light; avoid glare; users report noise past ~4 m outdoors and wavy depth on textureless areas | [tuning deck](https://forums.intel.com/cipcp26785/attachments/cipcp26785/feeditem_no_topic/6363/1/BKM-For-Tuning-D435-and-D415-Cameras-Webinar_Rev3.pdf) | not shown |
| Outdoor lidar | road study (Korea) | Point count and intensity fall from light rain (10-20 mm/h) to intense rain (30-40 mm/h) and fog | [PMC10051412](https://pmc.ncbi.nlm.nih.gov/articles/PMC10051412/) | 2023 |
| Robot cell downtime | Formic, citing a survey of 400 factories | 80 % of failures are not the robot; almost half of those are positioning (a crash into the robot or a sensor) | [Formic](https://formic.co/resources/articles/when-automation-fails-is-the-robot-to-blame) | 2022-03-23 |
| Module breakage | VDE, Solar Builder, CEA | Field breakage 1-2 % commonly; 2-5 % spontaneous at 100-300 MW sites; cracks start near clamps. Handling breakage at delivery: **not found** | [Solar Builder](https://solarbuildermag.com/featured/solar-module-glass-is-spontaneously-breaking-in-the-field/) | not shown |
| Power quality | EPRI DPQ, PG&E | About 18 sags below 70 % a year (DPQ); a typical customer about 12 a year | [PG&E](https://PGE.com/assets/pge/docs/contact-us/report-an-issue/Short_Duration_Voltage_Sags.pdf) | not shown |
| Dew | Solar Energy Materials & Solar Cells 222 | Dew on 15-95 % of nights (US grasslands), > 75 % (Almería); hygroscopic dust brings it on above the dew point | [paper](https://www.seas.ucla.edu/~pilon/Publications/SOLMAT2021-effect%20of%20droplets%20on%20solar%20cells.pdf) | 2021 |
| Tube straightness | Atlas Tube (ASTM A500) | Straightness 1/8 in x length in ft / 5 (HSS) | [Atlas](https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf) | 2018-02 |

Also searched with nothing found: wind incidents with unpacked modules (regulators' databases
show roof falls only); settlement of a gravel pad over a day; module frame flatness limits (the
IPC-8701 values are behind its paywall); suction cup temperature limits on hot glass.

## R3: the ten causes most likely to dominate a fault count for this cell

The rank combines how often the cause is present on a working day with how far it reaches past
its limit. It is a judgement, not a rate, because no source gives rates.

| # | Cause (R1 ids) | Number | Design change that would remove it |
|---|---|---|---|
| 1 | Direct sun on the 3D cameras (S1, S2) | 1,500-3,000 lux tested against 32,000-100,000+ in sun: 11-67 times over, for every look in daylight | Shade every look zone (a hood or skirt over the rail, module and rivet looks) or choose a sensor rated in sun (Photoneo ALS Gen3's claim, to be tested). Lean on the mechanical capture (tapered nose, float) so that a look only has to be coarse |
| 2 | Wind on modules left standing on the pallet (W2, P2) | one module at a 5° lean tips at a 5.2 m/s gust (2°: 3.3); Beaufort 5 tips 2-4; the box lets them lean up to 1.8° | A pallet nest with a powered backstop or clamp that holds the remaining stack upright (the makers' anti-tip support, made part of the station), or a wind screen at each pallet |
| 3 | Torque tube bow, as made and from sun (T1, T2) | A500: up to 22.1 mm; neighbouring rails up to 9.5 mm apart across the tube against 4.4 mm of play; sun adds 1.2-2.9 mm at 2-5 K | Buy tubes to a straightness of L/2000 (5.3 mm, rails ≤ 2.3 mm apart) and measure each on arrival; or make the module-to-rail play across the tube take ±5 mm (slots elongated across the tube) |
| 4 | Wind on a held module (W1) | 0.46 of its weight at a 12 m/s gust (0.72 at 15); 0.22 of the carried 68.4 kg at 12 m/s, against the arms' 0.88-0.93 torque gates; equals its weight at 17.7 m/s | A carrying limit set from physics with the gust applied (instead of 12 m/s by analogy), and the module carried edge-on to the wind where the path allows |
| 5 | Wet glass on the suction pick (G1, W5, G3) | μ 0.5 → 0.2-0.3: a grip sized at S 2 is left at S 0.8-1.2 on the edge pick; dew 15-95 % of nights | Size the cups for μ 0.2 at S 2.5 (swivelling), or put a ledge under the module's lower frame edge on the pick so that shear does not rest on friction |
| 6 | Rivet feed and set faults (F1, F2) | 4 rivets a module, 36 a bay of 9; no published rate | Force-stroke monitoring on each set (the patents' method), a drill-out-and-reset path inside the cycle, and a coupon trial that counts feed faults (the bench test 310 already proposed) |
| 7 | Pallet pose and packaging (P1, P2, P3) | ours ±50 mm, ±3°; ±22 mm along and 1.8° of lean in the box; five packing methods | A pallet nest with lead-in guides for the forks, one look over the whole pallet before the first take, one packing method written into the purchase order, and packaging removed outside the cell |
| 8 | Wind on a released module before its rivets (W3) | lifts at 17.7-35.4 m/s gust (Cn 1.2-0.3); sliding earlier | Keep the locating nose engaged or a holding cup on until the first two rivets are set |
| 9 | Dust under the cups and on the camera windows (G2, S4) | not quantified; dust and thunder take 0.15 h a day at the reference site | Vacuum-level check before every lift; an air knife over the glass at the pick; purged camera windows |
| 10 | Bed settling or softening after rain (B1) | pad 100 MN/m³ design (sources 30-430); the drift over a day was not found | Re-check each base on reference targets at each start and after rain; drain the pad |

Next after the ten: power dips (E1, about 12-18 a year on a utility feed; a stop, not a fault on
a part, if the vacuum holds through it), cold mornings (E2), the rover's stop (B2, ±2-3 mm by
analogy, within the looks' reach) and the tube's growth alone (T3, 0.27-0.55 mm a pitch).

## R4: machine-readable rows

`causes.csv`: one row per R1 row, with columns `id, cause, what_goes_wrong, operation, quantity,
spread, distribution, basis, source, physics_today`. Task 410's disturbance table had not landed
on 2026-12-09 (no branch), so this is the CSV that R4 names.

## R5: availability yardsticks

- Robot arms: FANUC MTBF 40,000-100,000 h ([Formic](https://formic.co/resources/articles/when-automation-fails-is-the-robot-to-blame), 2022); KUKA claims 400,000 h for the KR QUANTEC PA arm ([KUKA](https://kuka.com/en-gb/company/press/news/2021/10/kr-quantec-pa), 2021-10). Ten arms at 2,000 h a year and 100,000 h each give 0.2 arm failures a year (derived). The arm itself is not the fault count.
- Cells: 80 % of cell failures are not the robot ([Formic](https://formic.co/resources/articles/when-automation-fails-is-the-robot-to-blame), from a 400-factory survey). Mature automotive cells target > 95 % OEE (vendor material, not a standard).
- Robotic solar installers and tracker lines: **no availability or mean time between stops found** for Maximo, Terabase, Sarcos, Rosendin/ULC, Comau or Built.

## Assumptions (ours)

- Wind force is broadside with Cn 1.2 (the worst case for a flat plate) unless a row says otherwise.
  A held module turns its face to the wind as the arm moves, so the broadside case occurs on each carry.
- The pallet's modules stand on their long edge (`parts.md`) and lean up to 5° once the box is open.
  LONGi's > 85° and the box's 1.8° bracket it.
- The tube's bow is uniform from 0 to the A500 limit in a random direction. Real tubes are probably
  straighter. A purchase specification or an arrival check would replace this assumption.
- Rates are not estimated anywhere (out of scope). Each spread here is an input to 410's count, not a count.
