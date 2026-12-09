# The drive power and the energy supply for 2 m/s (task 360)

A paper study on branch `org/360-drive-power`: nothing in `interfaces/`, the placement scene or the site
model changes. Every figure below is printed by `drive360.py` (stdlib, ~4 s, from the repository's root):

```
python3 -I docs/rover-drive/drive360.py           # prints every table
python3 -I docs/rover-drive/drive360.py --write   # rewrites the tables in this file
python3 -I docs/rover-drive/drive360.py --check   # exits 0 only if this file holds what the script prints
```

Basis: **pub** (published; Sources), **der** (derived here or by the run named), **ours** (assumed here).
It reads `interfaces/rover_envelope.json` (task 355) and uses runs 327 (drive), 328 (reach, trucks) and
352 (suspension, battery, 2,310.7 kg) as the library records them.

## Answer

<!-- table:summary -->
- today's 9,276 W drive holds 2.0 m/s laden up to 5 %; on 10 / 15 % it holds 1.65 / 1.30 m/s laden
- on the design grade mix the 9,276 W rover's round trip at the 2 m/s reach is 1,487.5 s against 1,361.7: 10 rovers no longer serve 1,192 m (reach 1,078 m; 11 rovers needed)
- R1's drive: 14.9 kW continuous, 21.5 kW peak, 167.2 kg
- energy at the 2 m/s reach: 2.14 kWh a bay cycle, 56.6 kWh a 10 h shift
- lightest supply adding no time: B. charge at the cell each visit: LTO, module 3 C: 237 kg (whole-shift LFP 707 kg)
- rover 2,418.3 kg (+107.6 on 2,310.7); 10 rovers 24,183 kg; 2 drive-on trucks
<!-- /table:summary -->

- **R1.** Today's 9,276 W drive (sized at 1.0 m/s) slows on 10 % and 15 % grades. On the design case's
  grades the slower rover does **not** keep 10 rovers serving the 2 m/s reach: its round trip is longer
  than ten bay intervals, so the fleet needs 11 (12 if every bay lay uphill) or serves a shorter reach.
  A drive rated at the steady 15 % laden climb at 2.0 m/s (continuous) and the 1 m/s² start there (peak)
  keeps 2.0 m/s everywhere; a 48 V disc motor at each wheel (Heinzmann PMS 120) carries it within its S1
  rating, with the wheel gear scaled to the higher start torque.
- **R2.** At the 2 m/s reach a rover drives most of its cycle; driving is nine tenths of its energy.
- **R3.** A battery for the whole shift is the heaviest way. Charging through floor contacts during each
  visit to the cell (the rover stands there for the bay's build anyway) adds no time and is the lightest
  that does, on high-rate LTO modules at their published 3 C; a swap adds its 144 s every few visits and
  so costs reach. The cell then needs two chargers of about 50 kW on site power.
- **R4.** The rover gains 107.6 kg on 352's 2,310.7 kg; 10 rovers still fit 2 drive-on trucks, whose
  payload binds only at 4,173 kg a rover.
- **R5.** At 1.5 m/s 10 rovers serve 894 m instead of 1,192 m, and the rover is only about 50 kg lighter:
  speed costs little mass once the energy is supplied at the cell.

## Inputs

<!-- table:inputs -->
| input | value | basis |
|---|---|---|
| rover today, everything counted (352) | 2,310.7 kg; laden 2,721.0 | der (328, 352) |
| of which drive (327) / battery (352) | 120 / 152 kg; motors for 2 m/s +25 | ours / pub / ours |
| rover without drive and battery, suspension in | 2,013.7 kg | der |
| bay of 9 | 410.3 kg | der (parts.md) |
| rolling resistance | 0.08 (Wong, medium-hard soil); 0.122 Brixius medium as a check | pub WONG, BRIX |
| motor + inverter + gear efficiency | 0.85 | ours (327) |
| today's drive | 9,276 W peak (electrical), 7,884 N start | der (327) at 1.0 m/s |
| acceleration, speed | 1.0 m/s^2, 2.0 m/s | der (099; 352) |
| fleet reach | 10 rovers, 136.17 s a bay, 147.4 s in the cell, place 12.37 + exit 6.276 s | pub / der (328) |
| design grade mix | half the path at 15 % (aisle, along the rows), half at 5 % (corridor, across); half the bays uphill | ours (field.md's limits) |
| shift | 10 h | ours (328, 352) |
<!-- /table:inputs -->

## R1: drive power by grade and load at 2.0 m/s, and the speed today's drive holds

Steady power = (grade + rolling resistance) x v / 0.85. "Speed held" = the speed at which 9,276 W
electrical balances the grade (capped at 2.0); "accel. left" = what the drive has at 2.0 m/s
(negative: it cannot hold 2.0). Today's rover: 2,310.7 kg (352), laden with the bay of 9.

<!-- table:r1 -->
| load | kg | grade | rolling + grade N (crr 0.08) | kW at 2.0 m/s steady | kW at 2.0 m/s, accelerating 1 m/s^2 | kW at 2.0 steady, crr 0.122 (Brixius medium) | speed held at 9,276 W, m/s | accel. left at 2.0 m/s, m/s^2 |
|---|---|---|---|---|---|---|---|---|
| laden | 2,721 | 0% | 2,135 | 5.0 | 11.4 | 7.7 | **2.00** (3.69 uncapped) | +0.66 |
| laden | 2,721 | 5% | 3,466 | 8.2 | 14.6 | 10.8 | **2.00** (2.27 uncapped) | +0.18 |
| laden | 2,721 | 10% | 4,781 | 11.2 | 17.7 | 13.9 | **1.65** | -0.31 |
| laden | 2,721 | 15% | 6,072 | 14.3 | 20.7 | 16.9 | **1.30** | -0.78 |
| empty | 2,311 | 0% | 1,813 | 4.3 | 9.7 | 6.5 | **2.00** (4.35 uncapped) | +0.92 |
| empty | 2,311 | 5% | 2,943 | 6.9 | 12.4 | 9.2 | **2.00** (2.68 uncapped) | +0.43 |
| empty | 2,311 | 10% | 4,060 | 9.6 | 15.0 | 11.8 | **1.94** | -0.05 |
| empty | 2,311 | 15% | 5,156 | 12.1 | 17.6 | 14.3 | **1.53** | -0.53 |
<!-- /table:r1 -->

Does a rover that slows on grades still serve the fleet's reach? Each leg is integrated in time (from
rest to rest, accelerating at most 1 m/s², the force limited by the drive's power and start force,
braking at 1 m/s², downhill held at 2.0 by the brakes). Design grade mix (ours, from field.md's
limits): half the path along a row's aisle at 15 %, half along a corridor across the rows at 5 %; half the
bays uphill of the cell (out laden climbs, back empty descends), half downhill. 10 rovers serve a reach
when the round trip (147.4 s in the cell + out + place 12.37 + exit 6.276 + back) is at most
10 x 136.17 s.

<!-- table:r1_reach -->
| drive | grades | round trip at 1,192 m, mean s | bay uphill s | 10 rovers allow s | 10 serve the 2 m/s reach | reach of 10 m | rovers for that reach (all bays uphill) |
|---|---|---|---|---|---|---|---|
| today's drive: 9,276 W, 7,884 N | design mix (5 % / 15 %) | 1,487.5 | 1,521.8 | 1,361.7 | **no** | 1,078 | 11 (12) |
| today's drive: 9,276 W, 7,884 N | all at 15 % (bound) | 1,613.8 | 1,683.1 | 1,361.7 | **no** | 984 | 12 (13) |
| today's drive: 9,276 W, 7,884 N | flat | 1,361.4 | 1,361.4 | 1,361.7 | **yes** | 1,192 | 10 (10) |
| R1's drive: 20.7 kW peak, 8,793 N | design mix (5 % / 15 %) | 1,361.5 | 1,361.5 | 1,361.7 | **yes** | 1,192 | 10 (10) |
| R1's drive: 20.7 kW peak, 8,793 N | all at 15 % (bound) | 1,361.5 | 1,361.5 | 1,361.7 | **yes** | 1,192 | 10 (10) |
| R1's drive: 20.7 kW peak, 8,793 N | flat | 1,361.5 | 1,361.5 | 1,361.7 | **yes** | 1,192 | 10 (10) |
<!-- /table:r1_reach -->

R1's drive (sized at R4's mass, so the heavier rover is covered):

<!-- table:drive -->
| R1's drive at R4's mass | value | basis |
|---|---|---|
| laden mass, 15 %, 2.0 m/s | 2,828.6 kg | der |
| continuous (climb 15 % laden at 2.0 m/s) | **14.9 kW** electrical; 6,312 N, 442 N m a wheel | der |
| peak (start up 15 % laden at 1 m/s^2 to 2.0 m/s) | **21.5 kW** electrical; 9,140 N, 640 N m a wheel | der |
| against today's | 9.3 kW, 7,884 N: x2.32 power, x1.16 force | der |
| motor a wheel: Heinzmann PMS 120, 48 V | S1 5.8 kW at 3000 rpm vs 3.32 kW needed; 10.6 N m cont. (S1 18.5), 15.3 N m peak (1.5x = 27.75); fits | pub PMS120 |
| gear ratio | 44.0:1 (68.2 wheel rpm at 2.0 m/s) | der |
| drive mass | 4 x (gear 25.5 + motor 12.3 + inverter 4.0) = **167.2 kg** (327: 120; 328/352 +25 for 2 m/s) | der / pub / ours |
| traction start / climb | 0.333 / 0.230 of wheel load (Brixius firm 0.674, medium 0.522 at 20 % slip) | der / pub BRIX (327) |
<!-- /table:drive -->

The motor runs well inside its S1 rating: the drive is sized by the wheel's start torque (gear) more
than by power. Soft soil (Brixius CI 0.3 MPa) remains unable to start 15 % laden (327; out of scope).

## R2: energy a bay cycle and a shift at the fleet's 2 m/s reach

At the reach a rover's round trip equals the fleet's ten intervals (1,361.7 s). Drive energy is the
integrated wheel work / 0.85, laden out and empty back, mean of a bay uphill and a bay downhill; braking
energy is not recovered (regeneration at half is shown as a sensitivity). Hotel loads as 328 and 352.

<!-- table:r2 -->
| energy at the battery | kWh | basis |
|---|---|---|
| drive out laden and back empty | 1.942 | der |
| entry and exit at the row (2 x 7.2 m) | 0.010 | der |
| hotel: sensors 71, controls 150, masts/steering 200, suspension valves 80 W | 0.190 | pub/ours |
| level control (352) | 0.001 | der (352) |
| **a bay cycle (1,361.7 s, 1,192 m out at 2 m/s, design grade mix)** | **2.142** | der |
| **a 10 h shift (26.44 cycles)** | **56.6** | der (shift ours) |
| braking on descents (wheels; not counted above) | 0.296 | der |
| of which back with regen at half, through 0.85 (ours; sensitivity) | -0.126 | ours |
<!-- /table:r2 -->

## R3: ways to supply it

Each way sized at the converged rover (R1's drive, its own mass). B charges through floor contacts
during the 147.4 s the rover stands in the cell (10 s for contacts and current ramp, ours), so it adds no
time; the battery takes what its C-rate allows, and the shortfall a cycle is carried over the shift (the
pack holds the shift's summed shortfall plus a cycle's reserve, 85 % usable). LFP solar-storage packs
charge at 0.2 C (W48), so cannot be the per-visit buffer. A swap needs the rover free of the cell and
still (the cell holds it to the rivet tolerance), so it adds the published 144 s each swap.

<!-- table:r3 -->
| way | added kg a rover | what | s added a cycle | cost order (1 least, ours) | basis |
|---|---|---|---|---|---|
| A. LFP battery for the whole shift, charged between shifts | **707** | 14 x 5.12 kWh = 71.7 kWh | 0 | 1 (packs only; a 0.2 C charger a rover) | pub ROLLS / W48 (0.2 C charge: 5 h between shifts) |
| B. charge at the cell each visit: LTO, module 3 C | **237** | 14 x 1.10 kWh = 15.5 kWh; takes 46 kW for 137 s (805 A: 2 x 600 A contact sets) | 0 | 3 (LTO at ~3x LFP a kWh; two ~50 kW chargers at the cell, as two rovers overlap there; contacts) | pub SCIB_MOD |
| B. charge at the cell each visit: LTO, cell 10 C | **92** | 5 x 1.10 kWh = 5.5 kWh; takes 55 kW for 137 s (958 A: 2 x 600 A contact sets) | 0 | 3 (LTO at ~3x LFP a kWh; two ~50 kW chargers at the cell, as two rovers overlap there; contacts) | pub SCIB (10 C, cell figure) |
| C. swap an LFP pack every 4 visits | **172** | 3 x 5.12 kWh = 15.4 kWh | 36 (reach of 10: 1,156 m) | 4 (a swap station, a pool of packs charging, a robot) | pub NIO (144 s) / ROLLS |
<!-- /table:r3 -->

**Lightest that adds no time: B on LTO modules at 3 C** (the module's published charge current). The
cell's 10 C claim (Toshiba's brochure, for cells) would make it about 90 kg, unconfirmed at module level.
Risks named: B's 2 x 600 A contacts are UL-listed at 60 V DC (designed to 150 V), and a 24-cell LTO string
charges at up to ~67 V; the contact count and voltage want a maker's check. C's three LFP packs give
1 C continuous (W48: 100 A), below R1's 21.5 kW peak for the few seconds of a start uphill.

## R4: the rover's and the fleet's mass, and trucks

<!-- table:r4 -->
| item | kg a rover | 10 rovers kg | F3 drive-on 53 ft flatbed (1.29 m body) |
|---|---|---|---|
| today (352: 152 kg battery at 328's duty, +25 motors) | 2,310.7 | 23,107 | 6 a load, 2 trucks |
| rover without drive and battery | 2,013.7 |  |  |
| + R1's drive | +167.2 |  |  |
| + R3: B. charge at the cell each visit: LTO, module 3 C | +237.4 |  |  |
| **at 2.0 m/s with R1's drive and R3's choice** | **2,418.3** (+107.6) | **24,183** | **6 a load (6 places, 20,865 kg payload), 2 trucks** |
| whole-shift LFP instead (A) | 2,887.9 | 28,879 | 6 a load, 2 trucks |
| mass at which 10 no longer fit 2 trucks | 4,173 |  | 5 a truck at 20,865 kg payload |
<!-- /table:r4 -->

## Margins closest to their limits

<!-- table:margins -->
| margin | value | limit | basis |
|---|---|---|---|
| B: LTO string's charge voltage (24 cells x 2.8 V) | 67.2 V | 60 V DC UL listing (designed to 150) | ours / pub ENDURO |
| B: shortfall over a shift + a cycle's reserve | 12.2 kWh | 13.1 kWh usable (14 modules at 85 %) | der |
| B: charge current | 805 A | 1,200 A (contact sets x 600) | der / pub ENDURO |
| C: LFP packs' continuous discharge at 1 C | 15.4 kW | R1's peak 21.5 kW, climb 14.9 kW | pub W48 / der |
| trucks: rover mass | 2,418.3 kg | 4,173 kg (5 a truck) | der (328) |
<!-- /table:margins -->

## R5: the same at 1.5 m/s (10 rovers at their reach)

<!-- table:r5 -->
| speed | reach of 10, flat m | drive kW cont. / peak | drive kg | kWh a cycle / shift | B: charge each visit, kg | A: whole shift LFP, kg | rover kg | 10 rovers kg | trucks |
|---|---|---|---|---|---|---|---|---|---|
| 2.0 m/s | 1,192 | 14.9 / 21.5 | 167.2 | 2.142 / 56.6 | 237 (LTO 14 x 1.10 kWh = 15.5 kWh) | 707 | **2,418.3** | 24,183 | 2 |
| 1.5 m/s | 894 | 10.9 / 15.8 | 165.4 | 1.630 / 43.1 | 189 (LTO 11 x 1.10 kWh = 12.1 kWh) | 556 | **2,368.2** | 23,682 | 2 |
<!-- /table:r5 -->

## Sources

- **WONG**: J. Y. Wong, Theory of Ground Vehicles (rolling-resistance table): 0.08 car-size pneumatic tyres on medium-hard soil, 0.015 on concrete, 0.30 on sand (the envelope's drive_rolling_resistance, run 327)
- **BRIX**: Brixius (1987, ASAE 87-1622): rolling 1/Bn + 0.04 for the 6.50-10 tyre (run 327: 0.078 firm, 0.122 medium)
- **PMS120**: https://www.e-kart.fr/images/stories/technique/perm/pms-120-l-specs.pdf (Heinzmann PMS 120 disc motor, 48 V: S1 5.8 kW / 18.5 N m at 3,000 rpm, 20.4 N m at 1,500; 1.5x rated torque for ~15 s; ~12.3 kg)
- **NEUGART**: run 327: Neugart NGV110 AGV wheel gear, ~16 kg at T2max 416 N m, scaled by torque (22 kg at 552 N m)
- **ROLLS**: https://www.solar-electric.com/lib/wind-sun/rolls-S48-100LFP_ESS_data_sheet.pdf (S48-100LFP: 51.2 V 100 Ah LFP, 5.12 kWh, 50.5 kg; run 352)
- **W48**: https://cdn.shopify.com/s/files/1/0672/0815/1353/files/W48100B-IP65_DATASHEET.pdf (51.2 V 100 Ah LFP, 46 kg; standard charge 20 A = 0.2 C; max continuous discharge 100 A)
- **SCIB_MOD**: https://www.scribd.com/document/579611273/Module-Brochure (Toshiba SCiB module 2p12s: 24 x 20 Ah LTO cells, 27.6 V 40 Ah = 1.10 kWh, 14 kg, max charge 120 A (3 C); a copy of the maker's brochure)
- **SCIB**: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/SCiB_5F00_Brochure_5F00_Toshiba.pdf (Toshiba SCiB: full recharge in < 10 min (10 C); up to 85 % usable SOC; 6,000 rapid cycles)
- **SCIB_HP**: https://news.toshiba.com/press-releases/press-release-details/2022/Toshiba-Launches-20Ah-HP-SCiBTM-Rechargeable-Lithium-ion-Battery-Cell-That-Delivers-Both-High-Energy-and-High-Power/default.aspx (20Ah-HP cell: 2.3 V, 1,900 W input for 10 s, 545 g)
- **ENDURO**: https://www.conductix.ch/en/enduro-charging-contact-series (Conductix-Wampfler Enduro+ AGV charging contacts: 100-600 A at 100 % duty, 60 V DC (UL 583; designed to 150 V DC), +-15 mm x/y misalignment)
- **NIO**: https://evkx.net/en/technology/charging/batteryswap/ (NIO Power Swap Station 4.0: automated swap in 144 s, maker's figure; the fastest published automated swap found)
