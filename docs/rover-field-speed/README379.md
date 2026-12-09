# Does a real 16 in implement tyre keep the laden rover at 2 m/s? (task 379)

`pothole379.py` (`python3 -I docs/rover-field-speed/pothole379.py [--check]` from the repository's root; numpy;
~12 min on 7 workers; `POTHOLE379_CACHE=<file>` keeps the runs) runs run 370's ride model (`pothole370.py`, taken
from git at `658d05e` and run unchanged, with run 365's design profile and run 352's rover) at the
**Trelleborg 180/90-16 AF302** (pub: Trelleborg Agricultural Technical Manual pp. 180-181, via run 377: 175 mm new,
192 mm max in service, OD 728 mm, driving rating 720 kg at 2.0 bar / 765 kg at 2.2 bar at 10 km/h, <= 12.0 kg,
4.00E x 16 rim). Stiffness 205 / 215 / 235 kN/m (der, run 377: 146-215 at 2.2 bar; 215 the design, 235 the stiff
check), against run 370's 150 and 300 rows. `--check` exits 0 only if this file holds every table printed and the
"370" model reproduces run 370's printed 150 kN/m rows.

## Answer

- **R1.** With run 370's model unchanged (6.50-10 wheel) the stiffer tyre overruns the 100 mm half-stroke:
  101.1-103.4 mm at 205-235 kN/m (run 377's interpolation: 101). With the AF302's own wheel (rigid radius 0.364
  m, the drive re-sized for its rolling radius: unsprung 74.4 kg, rover 2,445.1 kg) the larger wheel bridges the
  pothole's edges: **99.4-99.5 mm at 205, 100.0-100.2 at 215, 101.3-101.4 at 235**, both bays; no wheel lifts
  (least 0.91 kN), peak tyre load 1,143-1,173 kg against the 1,288 kg bound, tube <= 123.1 of 174 MPa.
- **R2.** The strut as it is overruns by 0.2 mm (215) and 1.4 mm (235). The lightest change that holds is a
  **retuned damping: zeta 0.2 -> 0.25** (the same orifice block's two orifices opened less, 1 : 3 kept; 0 kg):
  2.0 m/s holds, both bays, travel **98.2 of 100 mm at 215 kN/m and 99.4 at 235** with the 5 % cross slope's lean.
  A longer stroke would also do (+2 mm, +0.48 kg); a softer spring leans more and needs more stroke (1.15 Hz: +8 mm).
  Tightest margins: travel 0.6 mm at 235 (1.8 mm at 215), peak tyre 5.4 % (1,218 of 1,288 kg), least wheel load
  0.68 kN (9.8 % of static). zeta 0.3 keeps 2.2 mm of travel at 235 but its peak tyre load is 1,260 kg (2.2 %).
  The fallback (300 mm stroke, +12.4 kg) is not needed.

## Method and assumptions

- Rigid wheel, both bays, class D upper (6 x 100 m at 2.0 m/s) and the 100 mm x 0.6 m one-track pothole at every
  speed to 2.0 (365, 370). Travel counted with the lean on the 5 % cross slope (370's `lean_mm`).
- Tyre damping between run 128's points, 0.14 at 150 and 0.10 at 300 kN/m, linear (der).
- AF302 model: rigid-wheel radius 0.364 m (OD / 2, pub); section height 160.8 mm (der); rim contact at 0.75 of it
  (ours, as 370); wheel 25 kg (ours, unchanged: tyre <= 12.0 pub + rim 10.0 pub, Sparex 4.5 x 16 6-hole, the nearest
  listed + 3.0 ours); gear 32.08 kg a wheel and rover 2,445.08 kg from `docs/rover-drive/envelope379.py` (360's drive
  re-converged at rolling radius 0.349 m); tyre peak bound 1,288 kg (ISO 7867-2 Table 1's 0 km/h bound, 230 % of
  the A8 rating, by analogy; run 377) in place of 352's 2 x 1,500 kg.
- The stroke's mass: run 370's 12 kg a rover for +50 mm of half-stroke (ours), by length.
- Damping retune costs nothing: the corner's orifice block already has two orifices and a check valve (374).

## Tables (printed by `pothole379.py`)

<!-- table:r1 -->
| model | tyre kN/m | bay | holds 2.0 (half-stroke 100 mm) | speed that holds m/s | least wheel load kN (>= 0) | peak tyre force kN (kg) / bound | tube MPa (174) | travel mm: dynamic + lean = of 100 | tyre defl. mm / rim (0.75 section) | binding |
|---|---|---|---|---|---|---|---|---|---|---|
| 370 | 150 | 9 | **yes** | 2 | 1.05 | 11.73 (1,196 kg) / 3,000 kg | 106.4 | 82.0 + 14.9 = **96.9** | 78 / 127 | - |
| 370 | 150 | 8 | **yes** | 2 | 0.75 | 11.89 (1,212 kg) / 3,000 kg | 109.0 | 82.2 + 14.9 = **97.1** | 79 / 127 | - |
| 370 | 205 | 9 | no | 1.5 | 0.67 | 12.12 (1,236 kg) / 3,000 kg | 111.5 | 86.7 + 14.4 = **101.1** | 59 / 127 | stroke |
| 370 | 205 | 8 | no | 1.5 | 0.31 | 12.28 (1,252 kg) / 3,000 kg | 114.3 | 86.9 + 14.4 = **101.3** | 60 / 127 | stroke |
| 370 | 215 | 9 | no | 1.5 | 0.61 | 12.17 (1,241 kg) / 3,000 kg | 112.2 | 87.4 + 14.3 = **101.7** | 57 / 127 | stroke |
| 370 | 215 | 8 | no | 1.5 | 0.25 | 12.33 (1,257 kg) / 3,000 kg | 115.0 | 87.8 + 14.3 = **102.1** | 57 / 127 | stroke |
| 370 | 235 | 9 | no | 1.5 | 0.50 | 12.31 (1,255 kg) / 3,000 kg | 113.6 | 88.8 + 14.2 = **103.0** | 52 / 127 | stroke |
| 370 | 235 | 8 | no | 1.5 | 0.14 | 12.47 (1,271 kg) / 3,000 kg | 116.5 | 89.2 + 14.2 = **103.4** | 53 / 127 | stroke |
| 370 | 300 | 9 | no | 1.25 | 0.21 | 12.96 (1,321 kg) / 3,000 kg | 117.2 | 92.4 + 13.9 = **106.4** | 43 / 127 | stroke |
| 370 | 300 | 8 | no | 1.5 | -0.15 | 13.11 (1,336 kg) / 3,000 kg | 120.2 | 92.9 + 13.9 = **106.8** | 44 / 127 | lift-off, stroke |
| AF302 | 150 | 9 | **yes** | 2 | 1.74 | 10.91 (1,113 kg) / 1,288 kg | 109.9 | 80.4 + 14.9 = **95.4** | 73 / 121 | - |
| AF302 | 150 | 8 | **yes** | 2 | 1.43 | 11.07 (1,128 kg) / 1,288 kg | 116.4 | 80.2 + 14.9 = **95.1** | 74 / 121 | - |
| AF302 | 205 | 9 | **yes** | 2 | 1.40 | 11.21 (1,143 kg) / 1,288 kg | 114.8 | 85.0 + 14.4 = **99.4** | 55 / 121 | - |
| AF302 | 205 | 8 | **yes** | 2 | 1.05 | 11.37 (1,159 kg) / 1,288 kg | 121.3 | 85.1 + 14.4 = **99.5** | 55 / 121 | - |
| AF302 | 215 | 9 | no | 1.75 | 1.35 | 11.25 (1,147 kg) / 1,288 kg | 115.4 | 85.7 + 14.3 = **100.0** | 52 / 121 | stroke |
| AF302 | 215 | 8 | no | 1.75 | 1.00 | 11.41 (1,164 kg) / 1,288 kg | 122.0 | 85.8 + 14.3 = **100.2** | 53 / 121 | stroke |
| AF302 | 235 | 9 | no | 1.5 | 1.25 | 11.34 (1,156 kg) / 1,288 kg | 116.5 | 87.1 + 14.2 = **101.3** | 48 / 121 | stroke |
| AF302 | 235 | 8 | no | 1.75 | 0.91 | 11.51 (1,173 kg) / 1,288 kg | 123.1 | 87.2 + 14.2 = **101.4** | 49 / 121 | stroke |
| AF302 | 300 | 9 | no | 1.5 | 1.01 | 11.69 (1,191 kg) / 1,288 kg | 118.7 | 90.4 + 13.9 = **104.3** | 39 / 121 | stroke |
| AF302 | 300 | 8 | no | 1.5 | 0.66 | 11.85 (1,208 kg) / 1,288 kg | 125.5 | 90.4 + 13.9 = **104.4** | 40 / 121 | stroke |
<!-- /table:r1 -->

<!-- table:r2 -->
| AF302, both bays | tyre kN/m | holds at 100 mm half-stroke | holds with the half-stroke at the travel | speed that holds m/s (100 mm) | least wheel load kN | peak tyre kg (1,288) | tube MPa (174) | travel mm: dynamic + lean | half-stroke added, mass a rover | gas l at static + half stroke / accumulator | binding at 100 mm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.25 Hz, 0.2, 1:3 | 215 | no | **yes** | 1.75 | 1.00 | 1,164 | 122.0 | 85.8 + 14.3 = 100.2 | +1 mm, +0.24 kg | 0.407 / 0.75 | stroke |
| 1.25 Hz, 0.2, 1:3 | 235 | no | **yes** | 1.5 | 0.91 | 1,173 | 123.1 | 87.2 + 14.2 = 101.4 | +2 mm, +0.48 kg | 0.408 / 0.75 | stroke |
| 1.25 Hz, 0.25, 1:3 | 215 | **yes** | **yes** | 2 | 0.78 | 1,201 | 129.3 | 83.9 + 14.3 = 98.2 | 0 | 0.405 / 0.75 | - |
| 1.25 Hz, 0.25, 1:3 | 235 | **yes** | **yes** | 2 | 0.68 | 1,218 | 130.7 | 85.2 + 14.2 = 99.4 | 0 | 0.405 / 0.75 | - |
| 1.25 Hz, 0.3, 1:3 | 215 | **yes** | **yes** | 2 | 0.56 | 1,238 | 136.0 | 82.3 + 14.3 = 96.6 | 0 | 0.405 / 0.75 | - |
| 1.25 Hz, 0.3, 1:3 | 235 | **yes** | **yes** | 2 | 0.47 | 1,260 | 137.7 | 83.6 + 14.2 = 97.8 | 0 | 0.405 / 0.75 | - |
| 1.15 Hz, 0.2, 1:3 | 215 | no | **yes** | 1.25 | 1.50 | 1,182 | 115.5 | 88.3 + 18.7 = 107.0 | +7 mm, +1.68 kg | 0.465 / 0.75 | stroke |
| 1.15 Hz, 0.2, 1:3 | 235 | no | **yes** | 1.25 | 1.42 | 1,187 | 116.3 | 89.2 + 18.5 = 107.7 | +8 mm, +1.92 kg | 0.466 / 0.75 | stroke |
| 1.15 Hz, 0.25, 1:3 | 215 | no | **yes** | 1.25 | 1.25 | 1,216 | 122.9 | 86.6 + 18.7 = 105.2 | +6 mm, +1.44 kg | 0.464 / 0.75 | stroke |
| 1.15 Hz, 0.25, 1:3 | 235 | no | **yes** | 1.25 | 1.17 | 1,228 | 124.0 | 87.6 + 18.5 = 106.1 | +7 mm, +1.68 kg | 0.465 / 0.75 | stroke |
| 1.1 Hz, 0.2, 1:3 | 215 | no | **yes** | 1 | 1.72 | 1,192 | 112.3 | 89.9 + 21.8 = 111.6 | +12 mm, +2.88 kg | 0.502 / 0.75 | stroke |
| 1.1 Hz, 0.2, 1:3 | 235 | no | **yes** | 1 | 1.65 | 1,196 | 113.0 | 90.8 + 21.6 = 112.3 | +13 mm, +3.12 kg | 0.503 / 0.75 | stroke |
| 1 Hz, 0.2, 1:3 | 215 | no | **yes** | 0 | 2.07 | 1,211 | 106.0 | 93.2 + 31.6 = 124.8 | +25 mm, +6.00 kg | 0.594 / 0.75 | stroke |
| 1 Hz, 0.2, 1:3 | 235 | no | **yes** | 0 | 2.01 | 1,214 | 106.5 | 93.8 + 31.3 = 125.1 | +26 mm, +6.24 kg | 0.596 / 0.75 | stroke |
<!-- /table:r2 -->

<!-- table:choice -->
- R2: 1.25 Hz, zeta 0.25, rebound : compression 1:3, half-stroke 100 mm (+0 mm, stroke 200 mm), +0.00 kg a rover for the stroke
- at 215 kN/m (design, 2.2 bar): travel 98.2 of 100 mm, least wheel load 0.78 kN, peak tyre 1,201 of 1,288 kg, tube 129.3 of 174 MPa
- at 235 kN/m (check): travel 99.4 of 100 mm, least wheel load 0.68 kN, peak tyre 1,218 of 1,288 kg, tube 130.7 of 174 MPa
- gas at static load + half stroke 0.405 of the 0.75 l HYDAC SBO210-0.75 (pub, 352)
<!-- /table:choice -->

<!-- table:tight -->
| tyre kN/m | three tightest margins at R2's choice, both bays | margin of its limit |
|---|---|---|
| 215 | travel 98.2 of 100 mm half-stroke | +1.8 % |
| 215 | peak tyre 1,201 of 1,288 kg | +6.8 % |
| 215 | least wheel load 0.78 kN (static 7.00) | +11.1 % |
| 235 | travel 99.4 of 100 mm half-stroke | +0.6 % |
| 235 | peak tyre 1,218 of 1,288 kg | +5.4 % |
| 235 | least wheel load 0.68 kN (static 7.00) | +9.8 % |
<!-- /table:tight -->

<!-- table:checks -->
- bay 9: 370 printed wheel min / tube / travel 1.05 / 106.4 / 82; here 1.05 / 106.4 / 82
- bay 8: 370 printed wheel min / tube / travel 0.75 / 109.0 / 82; here 0.75 / 109.0 / 82
- 370's printed figures reproduced: yes
<!-- /table:checks -->

