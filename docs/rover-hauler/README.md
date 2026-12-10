# The Hauler's running gear: stock skid-steer tyres under the rover (the owner, 2026-12-10)

`hauler.py` (`python3 -I docs/rover-hauler/hauler.py [--check]` from the repository's root; numpy and scipy;
~5 min on 6 cores, `HAULER_CACHE=<file>` keeps the ride's runs) puts the rover on the **12-16.5 NHS skid-steer
tyre** and its 9.75 x 16.5 eight-hole steel wheel, the owner's choice of 2026-12-10 ("real off-the-shelf wheels
and tires", "simple and good for construction sites"; no bumper; the telescoping masts and the clamp from below
kept). It runs task 379's ride (`docs/rover-field-speed/pothole379.py`, run 370's model unchanged) and task
379's drive sizing (`docs/rover-drive/envelope379.py`, task 362's) with this wheel, and prints the figures
`interfaces/rover_envelope.json` records. `--check` exits 0 only if this file holds every table printed and the
envelope every field.

## Answer

- **The tyre (pub).** Titan's 12-16.5 NHS 12-ply: 853 mm tall, 300 mm wide, 24.9 kg, rolling circumference
  100.48 in (catalogue row read 2026-12-10). Firestone's load and inflation Table S (skid-steer service, to
  5 mph / 10 km/h): **1,615 kg at 30 psi**, the table's lowest pressure, + 58 % stationary. The laden rover puts
  745 kg on a corner and 764 kg on the downhill wheel of a 15 % grade: 2.1 times inside the limit, at 7.2 km/h.
  Wheel: 9.75 x 16.5, eight holes on an 8 in circle, 17.3 kg (Sparex's listing; Titan's is listed at 40 lb).
- **Its stiffness (der): 285-350 kN/m at 30 psi**, design 325. No maker publishes it. Secant at Titan's rated
  point (1,896 kg, loaded radius 15.52 in: 576 kN/m at 80 psi) scaled by the table's own load ratio 30 / 80 psi
  (0.564), as run 377 scaled the AF302's; BKT's sheet figures give 285. The secant at the rated load is above
  the stiffness at the rover's lighter load, so 325 errs stiff, the side that binds the stroke.
- **2.0 m/s on the design profile holds with a 5 mm longer half-stroke.** The strut as it is (1.25 Hz, 0.25,
  100 mm) overruns by 1.8-3.1 mm: the corner's unsprung mass rises from 74.4 to 101.5 kg and the tyre is half
  again as stiff. With the valving kept and the **half-stroke 105 mm** (+1.2 kg a rover) both bays hold at 285,
  325 and 350 kN/m: travel 101.8-103.1 mm, least wheel load 0.95-1.15 kN, tube 146.5-148.9 of 174 MPa. More
  damping instead (0.35 at 100 mm) also holds, with 0.1 mm of travel and 4 % of tube stress left at 350: not
  taken.
- **The drive fits the same motor.** Rolling radius 0.349 -> 0.4062 m: wheel torque + 21.5 % (978 N m), gear
  63.8:1, drive + 27.7 kg; the battery takes a 17th string (+ 14.1 kg).
- **The rover counts 2,581.5 kg: 18.5 kg inside the 2,600 kg gate** (was 2,457.5): wheels + 81.0, drive + 27.7,
  battery + 14.1, stroke + 1.2.
- **Size.** 1.40 m over the tyres (the body stays 1.29), 5.453 m tyre to tyre, everything above the axles
  62.5 mm higher: clearance 0.2625 m, tube axis 0.9745-2.3245 m.

## What is not shown here

- The tyre's stiffness and damping at 30 psi are derived, not measured; its side and fore-aft stiffness are the
  placement model's ratios (0.5 and 0.85 of vertical, run 160).
- The frame is counted as before (`frame_added_mass` less its wheels): the Hauler's backbone and pods are a
  drawing (`studies/rover-look` on the organization's desk), not a structure.
- The pile-free span is taken longer by the tyres' reach past the old body's ends; run 140's sweep is not redone.
- The cell's lane and layouts, the site's figure (mud, trailers) and the pictures are their programs' tasks.

## Placement on this envelope (the mix sweep, not landed as the record)

`placement_sweep --mix --sweep 100 --seed 1` (the program's measure) run on this branch's envelope on
2026-12-10; its output is `docs/rover-hauler/mix_sweep_hauler.txt`. `field_placement/records/` still holds
`main`'s record: this branch does not replace it, so `mix_sweep_weekly_test` would fail here.

| bay | within every limit | median s | p95 s | on `main` (41bf7437) |
|---|---|---|---|---|
| 9 modules | **99 of 100** | 6.751 | 7.178 | 100 of 100, 6.653, 7.088 |
| 8 modules | 100 of 100 | 5.621 | 6.476 | 100 of 100, 5.5385, 6.3795 |

- **One draw of the 9-module bay leaves a limit:** draw 62's net axial joint force reaches **1,879 N in P6 step 1
  against 1,500 N** (on `main` the worst is 1,173 N, draw 35, in P7). Not explained here.
- The rest moves little: P3's settle 0.925 -> 0.953 s, the rover's unladen roll 2.11 -> 2.04 Hz, the entry's C16
  least clearances unchanged (67.1 mm to the piles, 57.6 mm to the placed bay), with the entry 12.877 s median
  and 14.170 s at most (under 15).
- What the sweep saw of the Hauler: the body's box (5.453 x 1.40 m, 62.5 mm higher) and the cradles' range. It
  did not see the rover's counted mass (the model takes `mass`, 1,500 kg) and ran on the model's 300 kN/m tyre
  table, beside the Hauler's 285-350.

## What the rest of the repository says (fast tier, `bazel test --test_size_filters=small,medium //...`)

82 of 88 pass. The six that fail read the envelope and are their programs' repairs, not made here:

- `//layout:verify_seat_test`, `//layout:verify_move_rounding_test`: **the chosen cell (line Q) no longer passes
  its checker: 33 rows fail.** The rivet arms' wait poses and first waypoints at stages 3 and 5 meet the larger
  wheel (`rivet_arm_0a` link 4 to the rover's wheel: -22.6 mm; least clearance -26.7 mm against 50 mm).
- `//layout:layout_stage_rows_test` (`RoverWheels.OutlineIsTheEnvelopesWheels`), `//layout:view_rover_test`,
  `//rover_cell:tube_reach_test`: literals of the old wheel (0.728 m, 5.328 m) and the old highest axis (2.27 m).
- `//docs/transport:transport_test`: its committed record is of the old rover (2,457.5 kg, 5.20 x 1.29 m); at the
  tree the two-a-trailer way still shows its gaps inside their limits.

The slow tier (scorecards, replays, physics records) was not run.

## Tables (printed by `hauler.py`)

<!-- table:tyre -->
| the tyre and wheel | before (task 379) | the Hauler | basis |
|---|---|---|---|
| tyre | Trelleborg 180/90-16 AF302, 2.2 bar | **12-16.5 NHS skid-steer, 12 ply (Titan 130A8), 30 psi (2.07 bar)** | pub (Titan; Firestone Table S) |
| outside diameter, overall width | 728 mm, 175 mm (192 in service) | **853 mm, 300 mm** | pub (Titan) |
| rolling radius | 0.349 m | **0.4062 m** (rolling circumference 100.48 in) | pub (Titan) |
| load limit at the design pressure, <= 10 km/h | 765 kg (driving, 2.2 bar) | **1,615 kg** at 30 psi, the table's lowest pressure; laden corner 745 kg (2.17 x) | pub (Firestone Table S) |
| vertical stiffness (soft / design / check) | 205 / 215 / 235 kN/m | 285 / **325** / 350 kN/m (secant at the rated point 576 at 80 psi; x 0.564: Titan 325, BKT 285) | der (no maker publishes it) |
| static deflection laden, of section height | 32.6 mm of 160.8 mm = 0.203 | 22.5 mm of 217.0 mm = **0.104** | der |
| peak tyre load bound | 1,288 kg | 2,552 kg (the table's stationary + 58 % at 30 psi) | pub |
| wheel and tyre mass | 25 kg (ours) | **45.2 kg**: tyre 24.9 + rim 17.3 + 3.0 | pub / pub / ours |
<!-- /table:tyre -->

<!-- table:ride -->
| strut, both bays | tyre kN/m | holds 2.0 at 100 mm half-stroke | holds 2.0 at 105 mm | speed that holds m/s (100 mm) | least wheel load kN (>= 0) | peak tyre kg (2,552) | tube MPa (174) | travel mm: dynamic + lean | tyre defl. mm / rim (0.75 section) | binding at 100 mm |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.25 Hz, 0.25, 1:3 | 285 | no | **yes** | 1.75 | 1.15 | 1,467 | 146.5 | 87.9 + 14.0 = 101.8 | 50 / 163 | stroke |
| 1.25 Hz, 0.25, 1:3 | 325 | no | **yes** | 1.75 | 1.02 | 1,521 | 148.2 | 88.9 + 13.8 = 102.7 | 46 / 163 | stroke |
| 1.25 Hz, 0.25, 1:3 | 350 | no | **yes** | 1.5 | 0.95 | 1,550 | 148.9 | 89.4 + 13.8 = 103.1 | 43 / 163 | stroke |
| 1.25 Hz, 0.3, 1:3 | 285 | no | **yes** | 1.75 | 0.96 | 1,487 | 155.1 | 86.2 + 14.0 = 100.2 | 51 / 163 | stroke |
| 1.25 Hz, 0.3, 1:3 | 325 | no | **yes** | 1.75 | 0.83 | 1,544 | 157.4 | 87.2 + 13.8 = 101.0 | 47 / 163 | stroke |
| 1.25 Hz, 0.3, 1:3 | 350 | no | **yes** | 1.75 | 0.75 | 1,574 | 158.4 | 87.7 + 13.8 = 101.5 | 44 / 163 | stroke |
| 1.25 Hz, 0.35, 1:3 | 285 | **yes** | **yes** | 2 | 0.77 | 1,511 | 163.0 | 84.6 + 14.0 = 98.6 | 52 / 163 | - |
| 1.25 Hz, 0.35, 1:3 | 325 | **yes** | **yes** | 2 | 0.63 | 1,568 | 165.8 | 85.6 + 13.8 = 99.5 | 47 / 163 | - |
| 1.25 Hz, 0.35, 1:3 | 350 | **yes** | **yes** | 2 | 0.56 | 1,602 | 167.1 | 86.1 + 13.8 = 99.9 | 45 / 163 | - |
| 1.4 Hz, 0.3, 1:3 | 285 | **yes** | **yes** | 2 | 0.36 | 1,448 | 166.2 | 81.8 + 10.1 = 91.9 | 50 / 163 | - |
| 1.4 Hz, 0.3, 1:3 | 325 | **yes** | **yes** | 2 | 0.21 | 1,504 | 169.1 | 82.8 + 10.0 = 92.8 | 45 / 163 | - |
| 1.4 Hz, 0.3, 1:3 | 350 | **yes** | **yes** | 2 | 0.13 | 1,536 | 170.5 | 83.3 + 10.0 = 93.3 | 43 / 163 | - |
<!-- /table:ride -->

<!-- table:choice -->
- the strut's valving kept (1.25 Hz, zeta 0.25, rebound : compression 1:3); half-stroke 105 mm (+5 mm, stroke 210 mm), +1.20 kg a rover for the stroke
- at 285 kN/m (soft): travel 101.8 of 105 mm, least wheel load 1.15 kN, peak tyre 1,467 of 2,552 kg, tube 146.5 of 174 MPa
- at 325 kN/m (design, 30 psi): travel 102.7 of 105 mm, least wheel load 1.02 kN, peak tyre 1,521 of 2,552 kg, tube 148.2 of 174 MPa
- at 350 kN/m (check): travel 103.1 of 105 mm, least wheel load 0.95 kN, peak tyre 1,550 of 2,552 kg, tube 148.9 of 174 MPa
- gas at static load + half stroke 0.412 of the 0.75 l HYDAC SBO210-0.75 (pub, 352)
- the least point of the search inside 105 mm at every stiffness: 1.4 Hz, 0.3, 93.3 mm
<!-- /table:choice -->

<!-- table:drive -->
| the drive | before (379, r 0.349 m) | the Hauler (r 0.4062 m, re-converged) | change |
|---|---|---|---|
| start up 15 % at 1 m/s^2 | 9,226.7 N | 9,633.6 N | +406.9 N |
| wheel torque peak | 805.0 N m | 978.3 N m | +21.5 % |
| gear ratio at 48 V | 54.8:1 | 63.8:1 |  |
| motor torque cont. / peak (S1 18.5, 1.5x 27.75) | 10.7 / 15.5 N m | 11.1 / 16.1 N m | fits |
| power peak / continuous | 21,710 / 14,991 W | 22,667 / 15,652 W | +957 / +661 W |
| wheel gear / drive mass | 32.08 / 193.5 kg | 38.99 / 221.2 kg | +27.6 kg |
| battery: mass, cells in parallel | 237.4 kg, 16 | 251.5 kg, 17 | +14.1 kg |
| unsprung a corner (wheel + gear + motor + slider) | 74.4 kg | 101.5 kg | +27.2 kg |
<!-- /table:drive -->

<!-- table:masses -->
| rover | before | the Hauler | change |
|---|---|---|---|
| everything counted (mass_counted), gate 2,600 kg | 2,457.5 kg | **2,581.5 kg** (margin +18.5 kg) | +124.0 kg |
| of it: wheels and tyres | 100.0 kg | 181.0 kg | +81.0 kg |
| of it: drive | 193.5 kg | 221.2 kg | +27.7 kg |
| of it: battery | 237.4 kg | 251.5 kg | +14.1 kg |
| of it: suspension | 109.5 kg | 110.7 kg | +1.2 kg |
| laden with the bay of 9 (410.3 kg) | 2,867.8 kg | 2,991.8 kg |  |
| downhill wheel on 15 %, of the tyre's limit | 732 of 765 kg | 764 of 1,615 kg | der (377's 725 kg scaled by the laden mass) |
<!-- /table:masses -->

<!-- table:size -->
| the rover's size | before | the Hauler | note |
|---|---|---|---|
| width | 1.29 m (the body over its wheels) | **1.40 m** over the tyres (track 1.10 + 0.300); the body stays 1.29 m | run 140's 1.40 m again |
| length | 5.20 m (the body) | **5.453 m** tyre to tyre (wheelbase 4.60 + 0.853); no bumper | the owner, 2026-12-10 |
| axle, body, masts and cradles raised | - | **+62.5 mm** ((853 - 728) / 2) | der |
| ground clearance | 0.200 m | 0.2625 m |  |
| height at rest (cradles lowered) | 0.850 m | 0.9125 m |  |
| tube axis, lowest to highest | 0.912 to 2.262 m | 0.9745 to 2.3245 m (the masts' stroke 1.35 m kept) | placing at the design's pile tops 1.21-1.47 m needs the cradle from 1.016 m (run 140's 0.906 at 1.1 m, + 0.11) |
| pile-free span the entry needs | 7.20 m | 7.453 m (one pile a bay gives 10.616) | ours: longer by the tyres, not re-swept |
| wheel top laden at rest / at full compression | 0.695 / 0.795 m | 0.831 / 0.936 m | against the lowered cradles' 0.9125 m |
<!-- /table:size -->
