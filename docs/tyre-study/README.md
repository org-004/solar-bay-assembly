# Stock tyres against the mud, and what each costs the rover and the cell (task 497)

The owner asked on 2026-12-10 for standard tyres to be weighed against the mud after the trial of the 12-16.5
skid-steer tyre (branch `hauler-rover`, `b13cbafd`). This study takes eleven tyres that are catalogue items today (and
one of them again at a higher pressure) and runs each through the repository's own models: the mud chain of task 470
and the site model on `main`, the ride and drive of tasks 379 and 362 as the trial ran them, the chosen line's checker,
the trailers, and, for the best, the placement sweep. Nothing is adopted: `interfaces/` and `main` are unchanged; every
envelope here is a scratch copy.

    python3 -I docs/tyre-study/tyres.py           # prints every table below from tyres.json and the recorded runs
    python3 -I docs/tyre-study/tyres.py --check   # exit 0 only if this file holds every table printed

The stages that make the recorded runs (each writes its JSON beside the script; commands in `tyres.py`'s docstring):
`rover` (R3, ~70 min on 3 cores), `mud MAIN DATA` (R2, ~25 min: 23 site-model runs), `cell CHECKER` (R4, 22 s a
checker call), `transport MAIN` (R5, seconds). The sweeps' printed outputs are in `sweeps/`, each headed by its command.
Figures are at `main` `d2c0b8b2` (site model 829.5 a day; chosen line `rover_cell_line_q_dock`, v62); `cell_v61.json`
holds the same checks on v61 (`rover_cell_line_q_saxm`): identical.

## Answer

- **Best tyre that changes nothing in the cell: the Trelleborg 340/55-16 AW305 (13.0/55-16, 140A8 / 128A8 driving) at
  1.2 bar on an 11.00 x 16 wheel: 973.6 modules a day against today's 829.5 (+144.1, +17.4 %).** The chosen line
  passes its checker with its 777 x 342 mm wheel; the placement sweep keeps every bay within every limit (200 of 200,
  at the scene's 300 kN/m and at the tyre's own 307 kN/m; release medians within 0.07 s of `main`'s record); it
  holds 2.0 m/s on the design ground and the pothole with the strut's half-stroke 5 mm longer (+1.2 kg, as the trial);
  the motor fits; the rover counts 2,562.9 kg, 37.1 kg inside the gate (its tyre's mass is a distributor's listing of
  BKT's tyre of the same size, its rim fitted: a few kilograms either way). 1.442 m over the tyres: the cell's lane
  needs 1.697 of its 1.816 m, the trailers keep 5 rigs.
- **Best overall, with the repair it needs: the Trelleborg 260/70-16 AW305 (10.5/65-16) at 1.2 bar on a W8 x 16
  wheel: 1,065.5 a day (+236.0, +28.5 %).** It passes the rover's gates (2,529.1 kg; the strut as it is, 93.9 of 100
  mm), the chosen line's checker (776 x 265 mm) and the trailers. It wins because the rover can run it soft: its
  derived stiffness at 1.2 bar is 140 kN/m (0.28 of its section deflected). The placement model is not ready for so
  soft a tyre: with the scene's tyre at 140 kN/m (below the model's 150-300 kN/m tables) 57 of 100 bays of 9 stay
  within every limit (73 counted), the 8 100 of 100 but 2.2 s slower; at 1.6 bar (170 kN/m, 1,019.6 a day) 82 of 100.
  The control, today's tyre at its own 215 kN/m, keeps 200 of 200 within (release 6.96 / 6.07 s, +0.30 / +0.53 s on `main`'s record, which runs the scene's tyre at 300): the faults are the softness, not the body. The repair is the placement controller's, one task: P6's seat and the shapers' tables down to 140 kN/m,
  proved by this sweep at 100 of 100. The cell, the gate and the trailers need nothing.
- **The others.** The T404 400/60-15.5 gives the most, 1,108.9 (+279.4), but counts 2,645.0 kg (45 kg over the gate),
  its 875 mm wheel brings the rivet arms to 19.8 mm of C16's 50 (move about 30 mm) and it is as soft (176 kN/m): three
  repairs for 43 a day more than the 260/70-16. **The trial's 12-16.5 wins 73.4 a day (+8.8 %), not a quarter:** at the
  lowest pressure Titan lists (30 psi) it carries twice the rover's corner and stays stiff (0.10 of its section), and
  the chain's pressure term (task 470's, ANAMOB eq. 7b) takes back most of what its width gives; 470's 300 mm tyre had
  no pressure. The cell passes every wheel up to 841 mm tall (at 180 mm wide) and 345 mm wide (at 728 mm tall).
- **Draw 62 (R6) is the body's box, not the cradles' range:** with the trial's longer and higher body the rover senses
  softer modes after the first release (roll 2.045 Hz, pitch 3.220), the controller takes the model's 270 kN/m
  table, and the 9's shapers so tuned meet draw 62's errors at the seat (1,879 N in P6.1). The cradles' higher range
  alone gives `main`'s 838 N; the length alone (283 kN/m table) 772 N; the height alone (261 kN/m) 777 N; length and
  height together 1,879 N again. The same happens on other bodies: the 260/70-16's (270 kN/m table) leaves one bay of 9
  in 100 at 1,821 N, its body at today's height (279 kN/m) one bay of 8. It is a sensitivity of the shaper tables to
  the sensed modes, not a reach limit, and a field-placement task.

## How

- **R1, the tyres.** Loads are the maker's row that holds 7.2 km/h: Trelleborg's "Driving wheel" row at 10 km/h,
  Titan's construction-service table at 5 mph, Titan's industrial R-4 table (25 mph). Diameter, width, static loaded
  radius and rolling circumference are the maker's. No maker in the set publishes a tyre's mass except Titan;
  Trelleborg's are distributors' listings (marked `reseller`, or `reseller-analog` when only another maker's tyre of
  the same size is listed). Rims: three listed masses, the rest fitted to them (`ours, fit`). The 12.4-16 R-4's
  loads are Titan's R-4 table; its dimensions are Titan's catalogue row of the same size and ply (Sure Grip Lug).
- **R2, pressure and mud.** The running pressure is the lowest the table lists that carries the downhill wheel on 15 %
  (732 kg at 2,867.8 kg laden, scaled by each rover's laden mass, as the trial). The mud is task 470's chain unchanged:
  the NRMM mobility index from the laden mass, the tyre's width and diameter, the clearance (raised by half the
  diameter's growth) and the drive's peak power; VCI50 by TM 3-240's table above MI 40; then 470's pressure term,
  VCI x (0.203 / deflection ratio)^0.5, with today's 0.203 as the reference (so today's row is `main`'s); the moisture
  limit, the threshold over Bomen's nine SLGA points, the share of hours lost; then **the site model itself**
  (`site_run.run_case` on `main`, `mud_days` at that share, the rover's length and width over its tyres).
- **R3, the rover.** As the trial: the drive re-converged at each rolling radius with the wheels' mass (task 362's
  sizing through `envelope379.drive_at`: torque, gear, motor, battery strings), then run 370's ride model through
  `pothole379.py` at the strut as it is (1.25 Hz, zeta 0.25, 1:3) with each wheel's radius, section, unsprung mass,
  peak load bound (Trelleborg 230 % of the A8 load at the running pressure, Titan's stationary allowance) and three
  stiffnesses. **Stiffness is derived for every tyre**: the secant at the maker's static loaded radius and its load,
  scaled to the running pressure by the table's own load ratio (task 377's and the trial's method); the range is the
  trial's spread about its design point (x 0.877 and x 1.077). Today's (205 / 215 / 235) and the 12-16.5's
  (285 / 325 / 350) are the tasks' own. The turf tyre has no published loaded radius: the median of the others'
  deflection ratios at their rated rows. The half-stroke is lengthened in whole 5 mm to hold at all three.
- **R4, the cell.** `check_layout <chosen line> --report-out` with `ENVELOPE_PATH` at a copy of `main`'s envelope
  whose `tyre_outside_diameter` and `tyre_section_width_max` are the tyre's: the only envelope figures the checker
  reads (`layout/layout_rover.cc`, `BodyWheelFigures`). Bisection to 5 mm for the largest diameter (at 180 mm wide)
  and width (at 728 mm tall) that pass. "To move" is C16's 50 mm less the least clearance.
- **R5, placement.** `placement_sweep --mix --sweep 100 --seed 1 --threads 3` with `ENVELOPE_PATH` at a copy of
  `main`'s envelope whose body box (length and width over the tyres, height and clearance raised) and cradles' range
  are the tyre's: what the placement model reads of a tyre. As the trial and `main`'s record, the scene's tyre is the
  model's 300 kN/m and its mass `mass`; each tyre is also run at its own derived stiffness (`--tyre-k`), and today's
  envelope at its 215 kN/m as the control. Trailers: `tools/video/transport.py --figures` with the envelope's size,
  height and mass set to the tyre's; lane: the chosen line's `rover_lane` against width + 2 x 0.1275 m.
- **R6.** `placement_sweep --mix --seed 1 --draw 62` (the 9's draw 62 of the sweep alone) on `main`'s envelope with
  the trial's figures put back one group at a time.
- **R8, the body kept at today's height** (axles raised in the body): the chain at clearance 0.20 m (table R7's
  last column) costs 0 to 6 a day. For the 260/70-16 the wheel top laden is 0.725 m at rest and 0.825 m at full
  compression, under the lowered cradles' 0.85 m: the body can stay where it is (its sweep: table R5).
- **R9** (a published load-deflection curve): none found; Trelleborg and Titan publish one loaded radius at the rated
  load, which is what the derivation uses. Dropped, as the task's order allows.

## What the context said and what was found

- The trial's "33 rows fail, -22.6 mm" are of **line K** (`rover_cell_line_k_seat`, which `verify_seat_test` checks):
  `check_layout rover_cell_line_k_seat` with the trial's envelope gives 33 failed rows, least -26.7 mm. On the chosen
  line Q (v61 and v62) the same wheel also fails 33 rows, but by **+41.8 mm against 50** (`rivet_arm_0b` link 2): the
  arm would move 8.2 mm, not 73.
- The trailers carry two rovers **in file** since task 429 (`W2`, 5 rigs), not side by side: no tyre here changes the
  rig count; width costs deck-side margin only.
- `main` moved during the run (task 491's land, 831.1 -> 829.5 a day; line Q docked, v62, chosen): every R2 and R4
  figure here is at `d2c0b8b2`; task 414's land after it (`23b5cd13`, the base of this branch) adds fault counting and
  leaves the site model, the layouts and `--mix` sweeps' text as they were (its record `mix_sweep.txt` unchanged); at `1141e437` today's row gave 831.1, `main`'s figure then.

## Tables (printed by `tyres.py`)

<!-- table:r1_sources -->
| sheet | what | link | basis |
|---|---|---|---|
| TRB | Trelleborg, Agricultural & Forestry Tires Technical Manual (US), 'Implement standard' and 'Gardening' load tables | https://prod.trelleborg-tires.com/-/media/wheels-us/brochure-us/trelleborg-technical-manual.pdf?rev=-1 | pub |
| TIT_LI | Titan International, Load and Inflation Tables (Tire Information): 'Diagonal (Bias) Ply Tires Used in Construction Equipment Service, Reference Speed: 5 mph' (p. 59) and 'Conventional Size R-4 Drive Wheel Tires Used on Industrial Tractors, MAX SPEED 25 MPH' (p. 47) | https://europe.titan-intl.com/-/media/Files/Load_inflation_tables.pdf | pub |
| TIT_SS | Titan International, product line SKID STEER (catalogue rows: size, rated load and pressure, rim, overall width and diameter, static loaded radius, rolling circumference, weight) | https://www.titan-intl.com/Tires/SKID-STEER | pub |
| TIT_SGL | Titan International, product line SURE GRIP LUG (catalogue row of the 12.4-16 4-ply) | https://www.titan-intl.com/Tires/SURE-GRIP-LUG | pub |
| BH_AF302_210 | Bohnenkamp SE (distributor), Tyre 210/95-16 AF302 (Trelleborg), 'Net weight (kg) 15,13' | https://onlineshop.bohnenkamp.de/en/tyre-trelleborg-af302-210-95-16-19011410 | reseller |
| BH_TM700_260 | Bohnenkamp SE, Trelleborg TM700 260/70 R 16 (radial, same size), 'Nettogewicht (kg) 19,20' | https://onlineshop.bohnenkamp.de/de/reifen-trelleborg-tm700-260-70-r-16-13626002 | reseller-analog |
| BH_AW702_340 | Bohnenkamp SE, BKT AW 702 13.0/55-16 (= 340/55-16), 'Nettogewicht (kg) 23,37' | https://onlineshop.bohnenkamp.de/de/reifen-bkt-aw-702-13-0-55-16-15711839 | reseller-analog |
| BH_AL320_100 | Bohnenkamp SE, Alliance 320 10.0/75-15.3, 'Net weight (kg) 20,58' | https://onlineshop.bohnenkamp.de/en/tyre-alliance-320-10-0-75-15-3-15211621 | reseller-analog |
| BH_AL320_125 | Bohnenkamp SE, Alliance 320 Value Plus 12.5/80-15.3 (the next size up: an upper bound), 'Net weight (kg) 23' | https://onlineshop.bohnenkamp.de/en/tyre-12.5-80-15.3-320-value-plus-1682 | reseller-analog |
| BH_AL327_400 | Bohnenkamp SE, Alliance FarmPRO 327 400/60-15.5, 'Net weight (kg) 37,36' | https://onlineshop.bohnenkamp.de/en/tyre-alliance-farmpro-327-400-60-15-5-15211653 | reseller-analog |
| BH_AL312_26 | Bohnenkamp SE, Alliance 312 26 x 12.00-12, 'Net weight (kg) 15,80' | https://onlineshop.bohnenkamp.de/en/tyre-alliance-312-26-x-12-00-12-15210105 | reseller-analog |
| BH_RIM_9153 | Bohnenkamp SE, Rim 9.00 x 15.3 (Jantsa), 'Net weight (kg) 14,20' | https://onlineshop.bohnenkamp.de/en/rim-jantsa-9-00-x-15-3-10002616 | reseller |
| T377 | task 377 via task 379 (docs/rover-field-speed/README379.md, pothole379.py MU_AF302): the AF302 12.0 kg and its 4.00E x 16 rim 10.0 kg, both 'pub' there; the envelope counts 25 kg a wheel | docs/rover-field-speed/pothole379.py | pub |
| SPX | the trial (docs/rover-hauler/README.md on branch hauler-rover): Sparex's listing of the 9.75 x 16.5 skid-loader rim, 17.3 kg | hauler-rover:docs/rover-hauler/README.md | reseller |
<!-- /table:r1_sources -->

<!-- table:r1_quotes -->
| tyre | the line read (PDF page) |
|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | 180/90-16 100A8 175 728 192 753 307 2162 4.00E TL ... 88A8 337 2194 Driving wheel ... 10 [km/h]: 320 400 455 510 565 620 670 720 765 785 (p. 100) |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | 210/95-16 120A8 218 802 231 833 347 2392 5.50F TL ... 108A8 373 2420 Driving wheel ... 10 [km/h]: 425 535 605 675 750 825 895 960 1020 1090 1165 1240 1315 1395 (p. 100) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 260/70-16 134A8 265 776 279 796 336 2303 W8 TL ... 122A8 348 2328 Driving wheel ... 10 [km/h]: 480 600 765 925 1080 1230 1380 1520 1605 1740 1820 1890 1960 1985 2005 2065 2115 (p. 100) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | 260/70-16 134A8 265 776 279 796 336 2303 W8 TL ... 122A8 348 2328 Driving wheel ... 10 [km/h]: 480 600 765 925 1080 1230 1380 1520 1605 1740 1820 1890 1960 1985 2005 2065 2115 (p. 100) |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 340/55-16 140A8 342 777 370 807 333 2331 11.00 TL ... 128A8 364 2340 Driving wheel ... 10 [km/h]: 580 725 925 1135 1240 1330 1405 1490 1580 1670 1755 1840 1915 2000 2085 2175 2285 2395 2520 (p. 101) |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | 260/70-15.3 126A8 274 760 279 778 332 2265 9.00 TL ... 114A8 354 2309 Driving wheel ... 10 [km/h]: 440 550 625 695 770 835 895 970 1045 1125 1200 1275 1335 1395 1425 1475 1530 1600 1640 (p. 98) |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | 300/80-15.3 132A8 296 870 319 902 372 2595 9.00 TL ... 120A8 407 2642 Driving wheel ... 10 [km/h]: 620 775 885 990 1095 1200 1310 1405 1485 1565 1635 1720 1835 1950 (p. 99) |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | 145A8 400 875 436 907 384 2568 AG13.00 Free Rolling ... 400/60-15.5 TL 132A8 396 2594 Driving wheel T404 ... 10 [km/h]: 755 945 1205 1445 1545 1655 1750 1865 1995 2125 2280 2440 2495 2580 2665 2795 2860 (p. 87) |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | 10-16.5NHS 120A8/10PR SkdSteer | ACE0C8ZR001 | 10-16.5NHS | Skid Steer | SS | 10 | 75 | 3080 | 8.25 | 10.20 | 30.24 | 14.18 | 91.28 | 46 ; table p. 59, 5 mph: 2760 (4) 3020 3260 3500 (6) 3720 3930 4140 (8) 4340 4530 4710 (10) at 30-75 psi (p. 59) |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | 12-16.5NHS 130A8/12PR SkdSteer | ACE1J7ZR001 | 12-16.5NHS | Skid Steer | SS | 12 | 80 | 4180 | 9.75 | 11.80 | 33.59 | 15.52 | 100.48 | 55 ; table p. 59, 5 mph: 3560 3900 4220 (6) 4520 4810 (8) 5080 5340 5600 (10) 5850 6090 6320 (12) at 30-80 psi (p. 59) |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | 12.4-16 4 SureGrip Lug TL | 4GL483GY | 12.4-16 | Sure Grip Lug | 4 | 20 | 25.0 | 2090 | W10L | 37.00 | 12.80 | 16.96 | 110.14 | 89 ; table p. 47 (R-4, industrial tractors, 25 mph): 12.4-16 SINGLE 2090 (4) at 20 psi; stationary +130 % (p. 47) |
| Trelleborg 26x12.00-12 T539 8PR | 26x12.00-12 8 T539 TL Farming 10.50I 9.50JA 652 320 2,7 1150 30 1936 ... 10 DrW 510 580 645 710 770 820 870 920 970 1015 1040 (0.8-2.7 bar) (p. 118) |
<!-- /table:r1_quotes -->

<!-- table:r1 -->
| tyre | kind | OD mm | width mm | tyre kg | wheel, kg | load kg (lowest to highest pressure) | load row holds to | tread | sheet |
|---|---|---|---|---|---|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | today: implement rib, 16 in | 728 | 175 | 12.0 (pub, 377) | 4.00E x 16, 10.0 (pub) | 320 at 0.5 to 785 at 2.3 bar | 10 km/h (driving wheel) | AF302 (implement, ribbed) | TRB p. 100 |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | wider on today's 16 in wheel | 802 | 218 | 15.1 (reseller) | 5.50F x 16, 11.5 (ours, fit) | 425 at 0.5 to 1,395 at 3.2 bar | 10 km/h (driving wheel) | AF302 (implement, ribbed) | TRB p. 100 |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | wider on a 16 in wheel (implement) | 776 | 265 | 19.2 (reseller-analog) | W8 x 16, 14.3 (ours, fit) | 480 at 0.5 to 2,115 at 5.8 bar | 10 km/h (driving wheel) | AW305 (implement, lugged) | TRB p. 100 |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | the same tyre at 1.6 bar (ours: a pressure whose derived stiffness lies inside the placement model's 150-300 kN/m tables) | 776 | 265 | 19.2 (reseller-analog) | W8 x 16, 14.3 (ours, fit) | 480 at 0.5 to 2,115 at 5.8 bar | 10 km/h (driving wheel) | AW305 (implement, lugged) | TRB p. 100 |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | flotation on a 16 in wheel | 777 | 342 | 23.4 (reseller-analog) | 11.00 x 16, 17.7 (ours, fit) | 580 at 0.5 to 2,520 at 4.6 bar | 10 km/h (driving wheel) | AW305 (implement, lugged) | TRB p. 101 |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | implement, 15.3 in | 760 | 274 | 20.6 (reseller-analog) | 9.00 x 15.3, 14.2 (reseller) | 440 at 0.5 to 1,640 at 4.1 bar | 10 km/h (driving wheel) | AW305 (implement, lugged) | TRB p. 98 |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | implement / flotation, 15.3 in, tall | 870 | 296 | 23.0 (reseller-analog) | 9.00 x 15.3, 14.2 (reseller) | 620 at 0.5 to 1,950 at 3.2 bar | 10 km/h (driving wheel) | AW305 (implement, lugged) | TRB p. 99 |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | flotation, 15.5 in | 875 | 400 | 37.4 (reseller-analog) | AG13.00 x 15.5, 19.6 (ours, fit) | 755 at 0.5 to 2,860 at 4.1 bar | 10 km/h (driving wheel) | T404 (flotation, lugged) | TRB p. 87 |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | skid-steer | 768 | 259 | 20.9 (pub) | 8.25 x 16.5, 14.9 (ours, fit) | 1,252 at 30 to 2,136 at 75 psi | 5 mph (8.0 km/h) | skid steer, 19/32 in | TIT_SS p. 59 |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | skid-steer (the trial's) | 853 | 300 | 24.9 (pub) | 9.75 x 16.5, 17.3 (reseller) | 1,615 at 30 to 2,867 at 80 psi | 5 mph (8.0 km/h) | skid steer, 17/32 in | TIT_SS p. 59 |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | compact-tractor industrial (R-4) | 940 | 325 | 40.4 (pub) | W10L x 16, 16.6 (ours, fit) | 948 at 20 to 948 at 20 psi | 25 mph | R-4 industrial lug (dimensions of Titan's Sure Grip Lug row, 30/32 in) | TIT_SGL p. 47 |
| Trelleborg 26x12.00-12 T539 8PR | turf / garden | 652 | 320 | 15.8 (reseller-analog) | 10.50I x 12, 14.2 (ours, fit) | 510 at 0.8 to 1,040 at 2.7 bar | 10 km/h (driving wheel) | T539 (turf / farming) | TRB p. 118 |
<!-- /table:r1 -->

<!-- table:r2 -->
| tyre | running pressure (load for the downhill wheel on 15 %) | stiffness kN/m soft / design / check (der) | laden deflection / section | MI | VCI50 psi: by MI -> with the pressure term | mud threshold (hours lost) | modules a day (site model) | against today |
|---|---|---|---|---|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | 2.2 bar: 765 kg for 732 | 205 / 215 / 235 | 0.203 (envelope) | 111.2 | 75.7 -> 75.7 | 0.293 (38.30 %) | 829.5 | +0.0 (+0.0 %) |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | 1.4 bar: 750 kg for 744 | 186 / 212 / 228 | 0.171 | 78.2 | 60.7 -> 66.1 | 0.303 (33.59 %) | 891.7 | +62.2 (+7.5 %) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 1.2 bar: 765 kg for 750 | 123 / 140 / 151 | 0.279 | 61.2 | 53.0 -> 45.2 | 0.334 (20.26 %) | 1065.5 | +236.0 (+28.5 %) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | 1.6 bar: 925 kg for 750 | 149 / 170 / 183 | 0.229 | 61.2 | 53.0 -> 49.9 | 0.325 (23.82 %) | 1019.6 | +190.1 (+22.9 %) |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 1.2 bar: 925 kg for 759 | 269 / 307 / 330 | 0.128 | 42.0 | 44.3 -> 55.8 | 0.317 (27.30 %) | 973.6 | +144.1 (+17.4 %) |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | 1.4 bar: 770 kg for 752 | 204 / 232 / 250 | 0.168 | 59.6 | 52.3 -> 57.4 | 0.314 (28.61 %) | 956.5 | +127.0 (+15.3 %) |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | 0.8 bar: 775 kg for 759 | 194 / 221 / 238 | 0.137 | 46.7 | 46.4 -> 56.5 | 0.315 (28.15 %) | 963.7 | +134.2 (+16.2 %) |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | 0.8 bar: 945 kg for 780 | 155 / 176 / 190 | 0.177 | 30.0 | 38.4 -> 41.1 | 0.343 (16.99 %) | 1108.9 | +279.4 (+33.7 %) |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | 30 psi (2.07 bar): 1,252 kg for 753 | 295 / 337 / 363 | 0.123 | 64.2 | 54.3 -> 69.8 | 0.299 (35.44 %) | 867.1 | +37.6 (+4.5 %) |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | 30 psi (2.07 bar): 1,615 kg for 764 | 285 / 325 / 350 | 0.104 | 47.0 | 46.6 -> 65.0 | 0.305 (32.74 %) | 902.9 | +73.4 (+8.8 %) |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | 20 psi (1.38 bar): 948 kg for 784 | 209 / 238 / 256 | 0.119 | 38.8 | 42.7 -> 55.8 | 0.317 (27.30 %) | 974.1 | +144.6 (+17.4 %) |
| Trelleborg 26x12.00-12 T539 8PR | 1.6 bar: 770 kg for 741 | 181 / 207 / 223 | 0.198 | 54.1 | 49.8 -> 50.4 | 0.325 (23.82 %) | 1019.9 | +190.4 (+23.0 %) |
<!-- /table:r2 -->

<!-- table:r3 -->
| tyre | wheel kg | unsprung a corner kg | holds 2.0 m/s (design ground + pothole) | strut travel worst mm -> half-stroke mm | least wheel load kN | peak tyre kg / bound | tube MPa (174) | drive: wheel torque, gear, motor | drive kg | battery kg | mass_counted kg (to 2,600) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | 25.0 | 74.4 | **yes** | 99.4 -> 100 (+0, +0.0 kg) | 0.68 | 1,218 / 1,288 | 130.7 | 805 N m, 54.8:1, fits | 193.5 | 237.4 (16p) | **2,457.5** (+142.5) |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | 29.6 | 83.0 | **yes** | 98.6 -> 100 (+0, +0.0 kg) | 1.06 | 1,250 / 1,391 | 136.8 | 904 N m, 60.5:1, fits | 209.4 | 251.5 (17p) | **2,506.0** (+94.0) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 36.5 | 88.7 | **yes** | 93.9 -> 100 (+0, +0.0 kg) | 1.35 | 1,191 / 1,316 | 127.2 | 877 N m, 58.2:1, fits | 205.0 | 251.5 (17p) | **2,529.1** (+70.9) |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | 36.5 | 88.7 | **yes** | 96.4 -> 100 (+0, +0.0 kg) | 1.12 | 1,228 / 1,592 | 131.9 | 877 N m, 58.2:1, fits | 205.0 | 251.5 (17p) | **2,529.1** (+70.9) |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 44.1 | 96.9 | **yes** | 103.9 -> 105 (+5, +1.2 kg) | 0.46 | 1,404 / 1,761 | 144.3 | 891 N m, 58.5:1, fits | 207.3 | 251.5 (17p) | **2,562.9** (+37.1) |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | 37.8 | 89.8 | **yes** | 100.9 -> 105 (+5, +1.2 kg) | 0.77 | 1,295 / 1,417 | 137.7 | 871 N m, 57.7:1, fits | 204.1 | 251.5 (17p) | **2,534.5** (+65.5) |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | 40.2 | 97.6 | **yes** | 99.1 -> 100 (+0, +0.0 kg) | 1.30 | 1,384 / 1,451 | 140.5 | 1007 N m, 66.1:1, fits | 225.7 | 251.5 (17p) | **2,564.6** (+35.4) |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | 60.0 | 117.7 | **yes** | 97.5 -> 100 (+0, +0.0 kg) | 1.55 | 1,403 / 1,716 | 136.6 | 1015 N m, 64.8:1, fits | 227.1 | 251.5 (17p) | **2,645.0** (-45.0) |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | 38.8 | 91.0 | **yes** | 104.2 -> 105 (+5, +1.2 kg) | 0.50 | 1,391 / 1,978 | 142.7 | 876 N m, 58.0:1, fits | 204.9 | 251.5 (17p) | **2,539.3** (+60.7) |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | 45.2 | 101.5 | **yes** | 103.1 -> 105 (+5, +1.2 kg) | 0.95 | 1,550 / 2,551 | 148.9 | 978 N m, 63.8:1, fits | 221.2 | 251.5 (17p) | **2,581.5** (+18.5) |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | 60.0 | 121.1 | **yes** | 98.6 -> 100 (+0, +0.0 kg) | 1.54 | 1,579 / 2,180 | 142.5 | 1100 N m, 69.9:1, fits | 240.6 | 253.5 (15p) | **2,660.6** (-60.6) |
| Trelleborg 26x12.00-12 T539 8PR | 33.0 | 79.0 | no (tyre peak) | 100.4 -> 105 (+5, +1.2 kg) | 0.27 | 1,267 / 1,230 | 120.8 | 720 N m, 48.4:1, fits | 179.9 | 251.5 (17p) | **2,491.2** (+108.8) |
<!-- /table:r3 -->

<!-- table:r4 -->
| tyre | wheel box OD x width mm | the chosen line's checker (rover_cell_line_q_dock) | where it fails (arm, station: least clearance, to move) |
|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | 728 x 180 | **passes** | - |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | 802 x 218 | **passes** | - |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 776 x 265 | **passes** | - |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | 776 x 265 | **passes** | - |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 777 x 342 | **passes** | - |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | 760 x 274 | **passes** | - |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | 870 x 296 | fails 33 of 955 | rivet_arm_0b link 2 (8 rows, stage 2, stage 3, stage 4, stage 5): least +24.8 mm, to move 25.2 mm; rivet_arm_1a link 2 (1 rows): least +24.8 mm, to move 25.2 mm; rivet_arm_0a link 3 (2 rows, stage 3, stage 5): least +28.5 mm, to move 21.5 mm; and 22 rows of the rover's place, gap and ways checks at the same least clearance |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | 875 x 400 | fails 33 of 955 | rivet_arm_0b link 2 (8 rows, stage 2, stage 3, stage 4, stage 5): least +19.8 mm, to move 30.2 mm; rivet_arm_1a link 2 (1 rows): least +19.8 mm, to move 30.2 mm; rivet_arm_0a link 2 (2 rows, stage 3, stage 5): least +20.6 mm, to move 29.4 mm; and 22 rows of the rover's place, gap and ways checks at the same least clearance |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | 768 x 259 | **passes** | - |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | 853 x 300 | fails 33 of 955 | rivet_arm_0b link 2 (8 rows, stage 2, stage 3, stage 4, stage 5): least +41.8 mm, to move 8.2 mm; rivet_arm_1a link 2 (1 rows): least +41.8 mm, to move 8.2 mm; rivet_arm_0a link 3 (2 rows, stage 3, stage 5): least +45.4 mm, to move 4.6 mm; and 22 rows of the rover's place, gap and ways checks at the same least clearance |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | 940 x 325 | fails 33 of 955 | rivet_arm_0b link 2 (2 rows, stage 3, stage 5): least -45.0 mm, to move 95.0 mm; rivet_arm_1a link 2 (3 rows, stage 3, stage 5): least -45.0 mm, to move 95.0 mm; rivet_arm_0a link 2 (6 rows, stage 2, stage 3, stage 4, stage 5): least -38.1 mm, to move 88.1 mm; and 22 rows of the rover's place, gap and ways checks at the same least clearance |
| Trelleborg 26x12.00-12 T539 8PR | 652 x 320 | **passes** | - |
| the trial's envelope (12-16.5, 853 x 300) | 853 x 300 | fails 33 of 955 | rivet_arm_0b link 2 (8 rows, stage 2, stage 3, stage 4, stage 5): least +41.8 mm, to move 8.2 mm; rivet_arm_1a link 2 (1 rows): least +41.8 mm, to move 8.2 mm; rivet_arm_0a link 3 (2 rows, stage 3, stage 5): least +45.4 mm, to move 4.6 mm; and 22 rows of the rover's place, gap and ways checks at the same least clearance |
<!-- /table:r4 -->

<!-- table:r4_limits -->
- largest diameter (at 180 mm wide) that passes unchanged: 841 mm (fails at 845 mm)
- largest width (at 728 mm diameter) that passes unchanged: 345 mm (fails at 348 mm)
<!-- /table:r4_limits -->

<!-- table:r5 -->
| tyre | bays within every limit, 9 / 8 | release s median 9 / 8 | entry s median 9 / 8 | limits left; the shapers' table | size over the tyres; the chosen line's lane | trailers (tools/video/transport.py) |
|---|---|---|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving (main's record) | 100 / 100 of 100 | 6.653 / 5.538 (p95 7.088 / 6.380) | 6.026 / 6.012 | -; site index 1.021 (the 300 kN/m table) | 1.290 x 5.200 m; lane needs 1.545 of 1.816 m | 5 rigs of 2 (W2); deck side 549 mm, gap along 312 mm (50), climb 15.0 of 17.85 deg |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 99 / 100 of 100 | 6.755 / 5.588 (p95 7.178 / 6.476) | 6.089 / 6.146 | 1 of 100: net axial joint force (N); site index 0.867 (270 kN/m) | 1.365 x 5.376 m; lane needs 1.620 of 1.816 m | 5 rigs of 2 (W2); deck side 513 mm, gap along 280 mm (50), climb 15.0 of 17.77 deg |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 100 / 100 of 100 | 6.661 / 5.522 (p95 7.093 / 6.380) | 6.026 / 6.012 | -; site index 1.007 (the 300 kN/m table) | 1.442 x 5.377 m; lane needs 1.697 of 1.816 m | 5 rigs of 2 (W2); deck side 474 mm, gap along 279 mm (50), climb 15.0 of 17.73 deg |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, the scene's tyre at 140 kN/m | 57 / 100 of 100 | 8.291 / 7.716 (p95 8.812 / 8.150) | 7.219 / 7.339 | 28 of 100: net axial joint force (N); site index 0.000 (robust over the 150-300 kN/m tables) | 1.365 x 5.376 m; lane needs 1.620 of 1.816 m | 5 rigs of 2 (W2); deck side 513 mm, gap along 280 mm (50), climb 15.0 of 17.77 deg |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar, the scene's tyre at 170 kN/m | 82 / 100 of 100 | 7.075 / 6.417 (p95 7.542 / 7.002) | 6.564 / 6.644 | 18 of 100: net axial joint force (N); site index 0.121 (169 kN/m) | 1.365 x 5.376 m; lane needs 1.620 of 1.816 m | 5 rigs of 2 (W2); deck side 513 mm, gap along 280 mm (50), climb 15.0 of 17.77 deg |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving, the scene's tyre at 307 kN/m | 100 / 100 of 100 | 6.718 / 5.556 (p95 7.154 / 6.449) | 6.069 / 6.118 | -; site index 0.913 (279 kN/m) | 1.442 x 5.377 m; lane needs 1.697 of 1.816 m | 5 rigs of 2 (W2); deck side 474 mm, gap along 279 mm (50), climb 15.0 of 17.73 deg |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, R8: body at today's height | 100 / 99 of 100 | 6.718 / 5.551 (p95 7.154 / 6.388) | 6.070 / 6.121 | 1 of 100: net axial joint force (N); site index 0.913 (279 kN/m) | 1.365 x 5.376 m; lane needs 1.620 of 1.816 m | 5 rigs of 2 (W2); deck side 513 mm, gap along 280 mm (50), climb 15.0 of 17.77 deg |
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving, control: the scene's tyre at today's 215 kN/m | 100 / 100 of 100 | 6.957 / 6.065 (p95 7.301 / 6.821) | 6.215 / 6.170 | -; site index 0.474 (217 kN/m) | 1.290 x 5.200 m; lane needs 1.545 of 1.816 m | 5 rigs of 2 (W2); deck side 549 mm, gap along 312 mm (50), climb 15.0 of 17.85 deg |
<!-- /table:r5 -->

<!-- table:r6 -->
| draw 62, --mix --seed 1 --draw 62 | first release: sensed roll / pitch Hz (unladen) | site index (the table the shapers take) | the 9's across shaper Hz | the 9's net axial joint force N (1,500) |
|---|---|---|---|---|
| main's envelope | 2.105 / 3.350 | 1.021 (the 300 kN/m table) | 1.524 | 838 in P7.1 |
| the trial's envelope | 2.045 / 3.220 | 0.867 (sensed: the model at 270 kN/m) | 1.412 | **1,879** in P6.1 |
| main + the trial's cradles' range | 2.105 / 3.350 | 1.021 (the 300 kN/m table) | 1.524 | 838 in P7.1 |
| main + the trial's body box (length, width, height, clearance) | 2.045 / 3.220 | 0.867 (sensed: the model at 270 kN/m) | 1.412 | **1,879** in P6.1 |
| main + length 5.453 m | 2.110 / 3.275 | 0.931 (sensed: the model at 283 kN/m) | 1.459 | 772 in P7.2 |
| main + width 1.40 m | 2.105 / 3.350 | 1.021 (the 300 kN/m table) | 1.524 | 838 in P7.1 |
| main + height and clearance +62.5 mm | 2.045 / 3.180 | 0.821 (sensed: the model at 261 kN/m) | 1.39 | 777 in P7.2 |
| main + length and height (no width) | 2.045 / 3.220 | 0.867 (sensed: the model at 270 kN/m) | 1.412 | **1,879** in P6.1 |
<!-- /table:r6 -->

<!-- table:r7 -->
| tyre | pressure | modules a day gained | rover margin kg (2,600) | what breaks | placement (R5) | R8: gained with the body at today's height |
|---|---|---|---|---|---|---|
| Trelleborg 180/90-16 AF302 (6.00-16) 100A8 / 88A8 driving | 2.2 bar | +0.0 (+0.0 %) | +142.5 | **nothing** | 100 + 100 of 200 within, release 6.65 / 5.54 s (scene's tyre 300); 100 + 100 of 200 within, release 6.96 / 6.07 s (scene's tyre 215 kN/m) | - |
| Trelleborg 210/95-16 AF302 (7.50-16) 120A8 / 108A8 driving | 1.4 bar | +62.2 (+7.5 %) | +94.0 | **nothing** | - | +62.2 |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving | 1.2 bar | +236.0 (+28.5 %) | +70.9 | placement at its own 140 kN/m: 157 of 200 bays within | 99 + 100 of 200 within, release 6.75 / 5.59 s (scene's tyre 300); 57 + 100 of 200 within, release 8.29 / 7.72 s (scene's tyre 140 kN/m) | +236.0 |
| Trelleborg 260/70-16 AW305 (10.5/65-16) 134A8 / 122A8 driving, run at 1.6 bar | 1.6 bar | +190.1 (+22.9 %) | +70.9 | placement at its own 170 kN/m: 182 of 200 bays within | 82 + 100 of 200 within, release 7.08 / 6.42 s (scene's tyre 170 kN/m) | +190.1 |
| Trelleborg 340/55-16 AW305 (13.0/55-16) 140A8 / 128A8 driving | 1.2 bar | +144.1 (+17.4 %) | +37.1 | strut +5 mm | 100 + 100 of 200 within, release 6.66 / 5.52 s (scene's tyre 300); 100 + 100 of 200 within, release 6.72 / 5.56 s (scene's tyre 307 kN/m) | +144.1 |
| Trelleborg 260/70-15.3 AW305 (10.0/75-15.3) 126A8 / 114A8 driving | 1.4 bar | +127.0 (+15.3 %) | +65.5 | strut +5 mm | - | +127.0 |
| Trelleborg 300/80-15.3 AW305 (11.5/80-15.3) 132A8 / 120A8 driving | 0.8 bar | +134.2 (+16.2 %) | +35.4 | cell checker: 33 rows | - | +134.2 |
| Trelleborg 400/60-15.5 T404 145A8 / 132A8 driving | 0.8 bar | +279.4 (+33.7 %) | -45.0 | over the 2,600 kg gate by 45.0 kg; cell checker: 33 rows | - | +275.1 |
| Titan 10-16.5 NHS 10-ply skid steer (120A8, ACE0C8ZR001) | 30 psi (2.07 bar) | +37.6 (+4.5 %) | +60.7 | strut +5 mm | - | +37.6 |
| Titan 12-16.5 NHS 12-ply skid steer (130A8, ACE1J7ZR001) | 30 psi (2.07 bar) | +73.4 (+8.8 %) | +18.5 | strut +5 mm; cell checker: 33 rows | - | +67.7 |
| Titan 12.4-16 4-ply, industrial tractor R-4 table (catalogue row of the same size and ply: Sure Grip Lug) | 20 psi (1.38 bar) | +144.6 (+17.4 %) | -60.6 | over the 2,600 kg gate by 60.6 kg; cell checker: 33 rows | - | +138.9 |
| Trelleborg 26x12.00-12 T539 8PR | 1.6 bar | +190.4 (+23.0 %) | +108.8 | ride: tyre peak | - | +190.4 |
<!-- /table:r7 -->
