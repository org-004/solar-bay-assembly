# What lets the laden rover keep 2.0 m/s over the potholes of real aisles (task 370)

Task 365's model (run 352's rover model at task 362's masses, on 365's design profile: ISO 8608 class D at its upper
limit, 6 x 100 m, plus one 100 mm x 0.6 m pothole under one track at every speed to 2.0 m/s, both bays, laden)
run on four kinds of means: (a) the tyre at soil inflation everywhere, (b) rebound-soft damping, (c) a softer spring,
(d) their combinations; then a sensed slow-down (R2). 365's profile and limits are unchanged. Nothing in
`interfaces/`, the placement scene or the site model changes. Every figure is **pub** (sources below), **der**
(derived here or by the run named) or **ours** (assumed here).

```
git fetch origin org/365-aisle-roughness org/352-find-whether-the-laden   # 365's script from git at 7e751fd, 352's at bae361f
python3 -I docs/rover-field-speed/pothole370.py           # prints every table below (~35 min on 8 cores, 4,032 runs)
python3 -I docs/rover-field-speed/pothole370.py --check   # and exits 0 only if this file holds them all
```

`POTHOLE370_CACHE=/tmp/p.pkl` keeps the runs in a pickle (saved every 200 runs) and re-runs only what it lacks;
`POTHOLE370_WORKERS` sets the processes (8 ran inside the 9.9 GB machine). Needs apt's python3-numpy and python3-scipy.

## Answer

- **The least-mass means is the tyre at soil inflation (150 kN/m, 367's setting) on every ground, with the strut's
  spring softened from 2.0 to 1.0 Hz at ζ 0.2: 0.0 kg added.** It holds 2.0 m/s on the design profile for both
  bays with 365's rigid wheel (tube 96.7 MPa, least wheel load 0.76 kN, travel 89.9 of 100 mm), and with the tyre's
  enveloping. The softer spring fits the 0.75 l accumulator (0.563 l of gas at static load and half the stroke).
  No slow-down is needed, so the mean over 1 km is 2.0 m/s and the fleet of 10 holds on this profile.
- **The soil tyre alone (design point unchanged) holds only with enveloping** (wheel min +2.98 kN); with 365's rigid
  wheel a wheel lifts (-2.82 kN) and it holds 1.0 m/s. Enveloping is 365's first-order model, not a measurement,
  so this report does not rest the answer on it.
- **Rebound-soft damping alone does little:** at 1:2 and 1:3 (rebound : compression, mean coefficient kept) the
  least wheel load on 300-1,000 kN/m tyres rises from -8.46 to -7.18 / -6.46 kN (rigid). It holds 0.75 m/s.
  **A softer spring alone on the rated-inflation tyres (300-1,000) holds with enveloping (1.0-1.5 Hz, ζ 0.2) but not
  with a rigid wheel** (1.0 Hz, ζ 0.2: -0.72 kN, 1.75 m/s holds).
- **Rated-inflation tyres can keep 2.0 m/s too, with a rigid wheel, only with all of (b)+(c):** 1.0 Hz, ζ 0.2,
  1:3, 102 mm of travel, so a 300 mm stroke: 12.4 kg (ours).
- **The softer spring's risk is roll.** At 1.0 Hz on the soil tyre the roll stiffness is 1.70 x gravity's overturning
  (5.95 at today's design point); on the field's 5 % cross slope the body leans 4.1 deg and uses 34 mm of strut
  until the level control re-centres it. Counted on top of the dynamic travel (no levelling between), the
  least-mass means that still holds is **(a)+(b)+(c) at 1.25 Hz, ζ 0.2, rebound 1:3: 0.4 kg, travel 97.1 of 100 mm**.
  Whether 352's level control re-centres each corner (it has a stroke sensor on each, but one valve block) decides
  which of the two the program takes.
- **A sensed slow-down cannot reach a 2.0 m/s mean:** the top speed is 2.0 (`speed_travel`), so each slow-down
  lowers the mean. With the suspension as is (worst tyre 300-1,000, rigid wheel) the 100 mm pothole holds at
  0.75 m/s; over 20-200 potholes a km the mean is 1.64-0.75 m/s (1.85-1.25 with enveloping). The Livox Mid-360
  (265 g) sees the 3.5 m needed with 9 mm of height error.
- **R4: the travel fields for a one-track pothole at the chosen means are 90 mm (rigid wheel) and 87 mm
  (enveloping) against the 100 mm half-stroke**, set by class D ground at 2.0 m/s rather than the pothole (84 mm).
  The envelope's 32 / 25 mm describe 352's two-track 50 mm step only.

## Sources (pub)

| source | what is taken |
|---|---|
| US Army TM 5-626, *Unsurfaced Road Maintenance Management*, 1995 (wbdg.org/FFC/ARMYCOE/COETM/tm_5_626.pdf), Table B-1, ch. 2-4 | pothole severity: 50-100 mm deep is M at 0.3-0.6 m across and H at 0.6-1 m; > 100 mm is H from 0.3 m. Potholes are counted per sample unit (100 ft, 2,500 ft² recommended, 140-325 m²); worked example "14 potholes of medium severity and 8 potholes of low severity" in a unit. Windshield inspections four times a year, detailed ones annually; low-severity potholes: "grade only", medium: grade and add material |
| Uganda Ministry of Works and Transport, *2.8 Unpaved Roads Roughness Estimation* (ric.works.go.ug, read as a search extract; the server did not answer) | potholes per 50 m in either wheelpath: occasional 1-3, moderate 3-5, frequent > 5; "shallow potholes (e.g. 6-30 mm/3 m with frequency 5-10 per 50 m)" |
| Livox Mid-360 specifications (livoxtech.com/mid-360/specs) | 40 m at 10 % reflectivity, range precision ≤ 2 cm (1σ at 10 m), angular < 0.15° (1σ), 200,000 points/s, 10 Hz, 360° x -7 to 52°, 265 g, 6.5 W |
| Gillespie, *Fundamentals of Vehicle Dynamics*, 1992, p. 157 (as quoted on eng-tips.com thread 471668); Milliken (same thread); OptimumG (same) | typical dampers ~3:1 rebound : jounce; 2:1; 2.3:1. No figure specific to off-road vehicles was found. Rebound-soft is taken as their inverse: 1:2 and 1:3 |
| Golden Plains Shire (Victoria), *Unsealed Road Grading Maintenance Charter*, 2022 (search extract) | pothole intervention when > 100 mm deep and > 400 mm across; response 6 weeks (link roads) to 3-6 months |
| Boulder County, road grading (bouldercounty.gov, search extract) | high-traffic gravel roads graded every 7-10 days as conditions permit |
| Lancashire County Council, pothole required level for work (search extract) | sealed roads: ≥ 100 mm within 2 working days; 40-100 mm assessed in 2 and repaired in 10 working days on the busiest classes |
| Caterpillar, "Ensure haul roads are an asset" (cat.com blog) | haul roads kept free of potholes, ruts and spillage; no interval or depth |

## Method

- **Model:** 365's `rough365.py` from git at 7e751fd, which takes 352's `speed352.py` from git at bae361f. Its
  `respond()` (every limit) runs unchanged; for (b) its two linear systems (heave and pitch from the mean of the
  tracks, roll from their difference) are integrated in one loop. Each corner's damper uses c_reb when the strut
  extends and c_comp when it compresses (their mean = the point's c, ours), and the difference from the linear c
  is applied to both systems as a force lagged one 1 ms step. At 1:1 the loop matches 365's integration exactly;
  halving the step moves the figures by under 0.1 kN (`checks`).
- **Limits (365's, unchanged):** tube 174 MPa, grip 5.0 kN down / 4.4 up, lockbolt 810 N, lift-off (wheel ≥ 0),
  tyre peak 2 x 1,500 kg, tip (a side's two wheels ≥ 0), stroke ±100 mm (±150 when a 300 mm stroke is counted). An
  added check: the tyre's largest deflection ≤ 0.75 of its 169 mm section (rim, ours). It never binds (81 mm
  at most). The travel fields (32 / 25 mm) are not used as limits (R4 re-derives them).
- **"Holds at 2.0":** every limit on class D upper (6 seeds at 2.0 m/s) and the pothole at every speed 0.25-2.0.
  **"Speed that holds"** is the highest speed up to which the pothole holds at every 0.25 step, with class D checked
  at 2.0 m/s only (365 found it holds there). Candidates hold or fail on the worst of their tyre set and both bays.
- **Mass (ours unless marked):** (a) 0 kg, the tyre and rim unchanged. (b) 0.4 kg: a check valve and a second
  orifice in each corner's valve block. (c) 0 kg while the gas at static load plus half the stroke stays inside
  the 0.75 l HYDAC SBO210-0.75 (pub, 352). A 300 mm stroke adds 12 kg (cylinder 6 → 9 kg a corner).
- **R2 (der):** potholes evenly spaced (the worst case for slowing: no two share one slow-down). Each one costs
  braking from 2.0 to the speed that holds, 5.7 m at it (pothole 0.6 + wheelbase 4.6 + 0.5 margin, ours), and
  accelerating back. The accelerations are the envelope's 1.0 m/s² both ways, or 367's 0.3 m/s² starts on soft
  ground. Sight needed = 0.5 s latency (ours) x 2.0 m/s + braking + 0.5 m.


## R5 (SHOULD): published maintenance practice

- TM 5-626 counts and rates potholes but sets no depth limit. Low-severity potholes (≤ 50 mm, or ≤ 100 mm when
  under 0.3 m across) are fixed by grading. It calls for windshield inspections four times a year (pub).
- A council charter (Golden Plains) intervenes at > 100 mm deep and > 400 mm across, within 6 weeks to 6 months.
  Boulder County grades busy gravel roads every 7-10 days. Caterpillar asks for haul roads free of potholes with
  no figure (pub).
- **No source found states keeping potholes on unpaved roads to 30-40 mm.** The nearest is a 40 mm investigatory
  level on a UK council's sealed roads (Lancashire, pub). Graded aisles at ≤ 30-40 mm would be the site's own
  standard, not practice, and the published intervention levels leave potholes of up to 100 mm in service.

## Limits of this answer

- Once a wheel lifts the linear model no longer holds (365). The chosen means does not lift a wheel (0.76 kN least
  load, 11 % of static), so its figures are inside the model.
- The gas spring is taken as linear (352, 365). At 1.0 Hz its 0.44 l of static gas makes it about 45 % stiffer
  (secant) than linear at 90 mm compression and 25 % softer at 90 mm extension (n = 1.4, der). That raises the force
  pushing a wheel into a pothole, which helps lift-off, and adds to the peak loads on compression.
- The soil-inflation tyre on hard ground: 367 set it for soft ground. Its rated load at that pressure, and its heat
  and wear at 2 m/s on hard ground, were not found published (the makers' sheets give rated inflation only).
- The tyre's enveloping stays 365's first-order model. The rigid-wheel result does not need it.
- One measured laden wheel crossing a pothole, and one measured class of real aisle, are still the largest unknowns (365).

## Tables (printed by `pothole370.py`)

`verdict`: each candidate and point over its tyre set and both bays. `r1`: every row (candidate, bay, point, tyre,
wheel model). `r2`: the mean over 1 km. `r3`: the choice. `tight`: its three tightest margins. `r4`: its travel
fields. `checks`: the added solver against 365's.

<!-- table:verdict -->
| cand. | candidate | point | tyres kN/m | wheel | 2.0 m/s holds (both bays, every tyre) | speed that holds m/s | mass added kg | tube MPa / wheel min kN / travel mm | binding |
|---|---|---|---|---|---|---|---|---|---|
| 0 | suspension as is (365) | design (2 Hz, 0.3) | 300, 600, 1000 | rigid | no | 0.75 | 0.0 | 177 / -8.46 / 75 | grip, tube, lift-off, tip |
| 0 | suspension as is (365) | design (2 Hz, 0.3) | 300, 600, 1000 | enveloping | no | 1.25 | 0.0 | 166 / -2.66 / 62 | lift-off |
| 0 | suspension as is (365) | least (2.5 Hz, 0.4) | 300, 600, 1000 | rigid | no | 0.5 | 0.0 | 232 / -12.61 / 61 | grip, tube, bolts, lift-off, tip |
| 0 | suspension as is (365) | least (2.5 Hz, 0.4) | 300, 600, 1000 | enveloping | no | 1 | 0.0 | 213 / -5.45 / 51 | grip, tube, lift-off |
| a | tyre at soil inflation everywhere | design (2 Hz, 0.3) | 150 | rigid | no | 1 | 0.0 | 135 / -2.82 / 47 | lift-off |
| a | tyre at soil inflation everywhere | design (2 Hz, 0.3) | 150 | enveloping | **yes** | 2 | 0.0 | 105 / 2.98 / 35 | - |
| a | tyre at soil inflation everywhere | least (2.5 Hz, 0.4) | 150 | rigid | no | 0.75 | 0.0 | 152 / -4.64 / 35 | lift-off |
| a | tyre at soil inflation everywhere | least (2.5 Hz, 0.4) | 150 | enveloping | **yes** | 2 | 0.0 | 115 / 2.04 / 25 | - |
| b0.50 | rebound-soft damping, rebound/compression 1:2 | design (2 Hz, 0.3) | 300, 600, 1000 | rigid | no | 0.75 | 0.4 | 166 / -7.18 / 80 | grip, lift-off, tip |
| b0.50 | rebound-soft damping, rebound/compression 1:2 | design (2 Hz, 0.3) | 300, 600, 1000 | enveloping | no | 1.5 | 0.4 | 171 / -1.69 / 66 | grip, lift-off |
| b0.50 | rebound-soft damping, rebound/compression 1:2 | least (2.5 Hz, 0.4) | 300, 600, 1000 | rigid | no | 0.5 | 0.4 | 218 / -11.13 / 67 | grip, tube, bolts, lift-off, tip |
| b0.50 | rebound-soft damping, rebound/compression 1:2 | least (2.5 Hz, 0.4) | 300, 600, 1000 | enveloping | no | 1 | 0.4 | 213 / -4.27 / 55 | grip, tube, lift-off |
| b0.33 | rebound-soft damping, rebound/compression 1:3 | design (2 Hz, 0.3) | 300, 600, 1000 | rigid | no | 0.75 | 0.4 | 170 / -6.46 / 83 | grip, lift-off |
| b0.33 | rebound-soft damping, rebound/compression 1:3 | design (2 Hz, 0.3) | 300, 600, 1000 | enveloping | no | 1.5 | 0.4 | 176 / -1.16 / 68 | grip, tube, lift-off |
| b0.33 | rebound-soft damping, rebound/compression 1:3 | least (2.5 Hz, 0.4) | 300, 600, 1000 | rigid | no | 0.5 | 0.4 | 210 / -10.28 / 71 | grip, tube, bolts, lift-off, tip |
| b0.33 | rebound-soft damping, rebound/compression 1:3 | least (2.5 Hz, 0.4) | 300, 600, 1000 | enveloping | no | 1 | 0.4 | 215 / -3.59 / 58 | grip, tube, lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1 Hz, 0.2 | 300, 600, 1000 | rigid | no | 1.75 | 0.0 | 104 / -0.72 / 97 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.0 | 85 / 2.33 / 85 | - |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1.5 | 0.0 | 115 / -1.93 / 93 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1 Hz, 0.3 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.0 | 93 / 1.51 / 80 | - |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.25 Hz, 0.2 | 300, 600, 1000 | rigid | no | 1.25 | 0.0 | 122 / -2.50 / 95 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.25 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.0 | 99 / 1.17 / 81 | - |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.25 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1.25 | 0.0 | 130 / -3.67 / 89 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.25 Hz, 0.3 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.0 | 109 / 0.39 / 76 | - |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.5 Hz, 0.2 | 300, 600, 1000 | rigid | no | 1 | 0.0 | 136 / -3.80 / 88 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.5 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.0 | 115 / 0.44 / 74 | - |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.5 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1 | 0.0 | 142 / -5.18 / 84 | lift-off |
| c | softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short) | 1.5 Hz, 0.3 | 300, 600, 1000 | enveloping | no | 1.75 | 0.0 | 127 / -0.54 / 71 | lift-off |
| ab0.50 | (a)+(b): soil tyre, rebound/compression 1:2 | design (2 Hz, 0.3) | 150 | rigid | no | 1.25 | 0.4 | 136 / -2.23 / 53 | lift-off |
| ab0.50 | (a)+(b): soil tyre, rebound/compression 1:2 | design (2 Hz, 0.3) | 150 | enveloping | **yes** | 2 | 0.4 | 106 / 3.07 / 35 | - |
| ab0.50 | (a)+(b): soil tyre, rebound/compression 1:2 | least (2.5 Hz, 0.4) | 150 | rigid | no | 1 | 0.4 | 155 / -4.07 / 40 | lift-off |
| ab0.50 | (a)+(b): soil tyre, rebound/compression 1:2 | least (2.5 Hz, 0.4) | 150 | enveloping | **yes** | 2 | 0.4 | 116 / 2.09 / 26 | - |
| ab0.33 | (a)+(b): soil tyre, rebound/compression 1:3 | design (2 Hz, 0.3) | 150 | rigid | no | 1.25 | 0.4 | 138 / -1.89 / 56 | lift-off |
| ab0.33 | (a)+(b): soil tyre, rebound/compression 1:3 | design (2 Hz, 0.3) | 150 | enveloping | **yes** | 2 | 0.4 | 106 / 3.11 / 36 | - |
| ab0.33 | (a)+(b): soil tyre, rebound/compression 1:3 | least (2.5 Hz, 0.4) | 150 | rigid | no | 1 | 0.4 | 157 / -3.73 / 43 | lift-off |
| ab0.33 | (a)+(b): soil tyre, rebound/compression 1:3 | least (2.5 Hz, 0.4) | 150 | enveloping | **yes** | 2 | 0.4 | 117 / 2.10 / 27 | - |
| ac | (a)+(c): soil tyre, softer spring | 1 Hz, 0.2 | 150 | rigid | **yes** | 2 | 0.0 | 97 / 0.76 / 90 | - |
| ac | (a)+(c): soil tyre, softer spring | 1 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.0 | 71 / 4.40 / 87 | - |
| ac | (a)+(c): soil tyre, softer spring | 1 Hz, 0.3 | 150 | rigid | **yes** | 2 | 0.0 | 102 / 0.00 / 78 | - |
| ac | (a)+(c): soil tyre, softer spring | 1 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.0 | 76 / 4.60 / 70 | - |
| ac | (a)+(c): soil tyre, softer spring | 1.25 Hz, 0.2 | 150 | rigid | no | 1.75 | 0.0 | 110 / -0.06 / 75 | lift-off |
| ac | (a)+(c): soil tyre, softer spring | 1.25 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.0 | 80 / 4.34 / 58 | - |
| ac | (a)+(c): soil tyre, softer spring | 1.25 Hz, 0.3 | 150 | rigid | no | 1.5 | 0.0 | 114 / -0.84 / 68 | lift-off |
| ac | (a)+(c): soil tyre, softer spring | 1.25 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.0 | 84 / 4.12 / 50 | - |
| ac | (a)+(c): soil tyre, softer spring | 1.5 Hz, 0.2 | 150 | rigid | no | 1.5 | 0.0 | 121 / -1.26 / 71 | lift-off |
| ac | (a)+(c): soil tyre, softer spring | 1.5 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.0 | 89 / 3.47 / 50 | - |
| ac | (a)+(c): soil tyre, softer spring | 1.5 Hz, 0.3 | 150 | rigid | no | 1.5 | 0.0 | 123 / -1.87 / 63 | lift-off |
| ac | (a)+(c): soil tyre, softer spring | 1.5 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.0 | 91 / 3.42 / 45 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1 Hz, 0.2 | 300, 600, 1000 | rigid | **yes** | 2 | 12.4 | 108 / 0.42 / 102 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 93 / 3.06 / 88 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1.75 | 0.4 | 121 / -0.27 / 100 | lift-off |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1 Hz, 0.3 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 104 / 2.60 / 86 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.25 Hz, 0.2 | 300, 600, 1000 | rigid | no | 1.5 | 12.4 | 125 / -1.13 / 101 | lift-off |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.25 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 110 / 2.09 / 86 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.25 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1.5 | 0.4 | 137 / -1.79 / 97 | lift-off |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.25 Hz, 0.3 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 121 / 1.68 / 83 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.5 Hz, 0.2 | 300, 600, 1000 | rigid | no | 1.25 | 0.4 | 141 / -2.34 / 93 | lift-off |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.5 Hz, 0.2 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 129 / 1.48 / 78 | - |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.5 Hz, 0.3 | 300, 600, 1000 | rigid | no | 1 | 0.4 | 151 / -3.20 / 91 | lift-off |
| bc0.33 | (b)+(c): rebound/compression 1:3, softer spring | 1.5 Hz, 0.3 | 300, 600, 1000 | enveloping | **yes** | 2 | 0.4 | 139 / 0.89 / 76 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1 Hz, 0.2 | 150 | rigid | **yes** | 2 | 0.4 | 97 / 1.60 / 92 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.4 | 74 / 4.38 / 87 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1 Hz, 0.3 | 150 | rigid | **yes** | 2 | 0.4 | 103 / 1.13 / 87 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.4 | 80 / 4.68 / 74 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.25 Hz, 0.2 | 150 | rigid | **yes** | 2 | 0.4 | 109 / 0.75 / 82 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.25 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.4 | 82 / 4.42 / 56 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.25 Hz, 0.3 | 150 | rigid | **yes** | 2 | 0.4 | 113 / 0.24 / 78 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.25 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.4 | 87 / 4.37 / 54 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.5 Hz, 0.2 | 150 | rigid | no | 1.75 | 0.4 | 120 / -0.38 / 78 | lift-off |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.5 Hz, 0.2 | 150 | enveloping | **yes** | 2 | 0.4 | 90 / 3.60 / 54 | - |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.5 Hz, 0.3 | 150 | rigid | no | 1.75 | 0.4 | 122 / -0.73 / 72 | lift-off |
| abc0.33 | (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring | 1.5 Hz, 0.3 | 150 | enveloping | **yes** | 2 | 0.4 | 94 / 3.65 / 50 | - |
<!-- /table:verdict -->

<!-- table:r1 -->
| cand. | bay | point | tyre kN/m, wheel | holds at 2.0 | speed that holds m/s | mass added kg | tube MPa (174) | wheel min kN (>= 0) | grip kN (5.0) | tip: side min kN (>= 0) | bolt N (810) | travel mm / stroke | tyre defl. mm (127) | binding limit(s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 9 | design (2 Hz, 0.3) | 300 rigid | no | 0.75 | 0.0 | 146.2 | -5.10 | 4.62 | 1.8 | 378 | 59 / 200 | 49 | lift-off |
| 0 | 8 | design (2 Hz, 0.3) | 300 rigid | no | 0.75 | 0.0 | 159.0 | -5.35 | 4.79 | 1.6 | 413 | 59 / 200 | 49 | lift-off |
| 0 | 9 | design (2 Hz, 0.3) | 600 rigid | no | 0.75 | 0.0 | 157.9 | -7.15 | 5.21 | -0.3 | 459 | 71 / 200 | 32 | grip, lift-off, tip |
| 0 | 8 | design (2 Hz, 0.3) | 600 rigid | no | 0.75 | 0.0 | 176.3 | -7.32 | 5.41 | -0.4 | 563 | 70 / 200 | 32 | grip, tube, lift-off, tip |
| 0 | 9 | design (2 Hz, 0.3) | 1000 rigid | no | 0.75 | 0.0 | 159.4 | -8.38 | 5.50 | -1.5 | 515 | 75 / 200 | 22 | grip, lift-off, tip |
| 0 | 8 | design (2 Hz, 0.3) | 1000 rigid | no | 0.75 | 0.0 | 177.3 | -8.46 | 5.69 | -1.5 | 622 | 73 / 200 | 22 | grip, tube, lift-off, tip |
| 0 | 9 | design (2 Hz, 0.3) | 300 enveloping | **yes** | 2 | 0.0 | 131.7 | 1.50 | 4.02 | 8.4 | 281 | 46 / 200 | 44 | - |
| 0 | 8 | design (2 Hz, 0.3) | 300 enveloping | **yes** | 2 | 0.0 | 135.5 | 1.26 | 4.06 | 8.2 | 290 | 45 / 200 | 45 | - |
| 0 | 9 | design (2 Hz, 0.3) | 600 enveloping | no | 1.75 | 0.0 | 150.3 | -0.66 | 4.54 | 6.1 | 327 | 57 / 200 | 25 | lift-off |
| 0 | 8 | design (2 Hz, 0.3) | 600 enveloping | no | 1.75 | 0.0 | 158.7 | -0.95 | 4.60 | 5.9 | 356 | 55 / 200 | 26 | lift-off |
| 0 | 9 | design (2 Hz, 0.3) | 1000 enveloping | no | 1.25 | 0.0 | 154.9 | -2.43 | 4.79 | 4.4 | 360 | 62 / 200 | 16 | lift-off |
| 0 | 8 | design (2 Hz, 0.3) | 1000 enveloping | no | 1.25 | 0.0 | 166.3 | -2.66 | 4.87 | 4.2 | 385 | 61 / 200 | 16 | lift-off |
| 0 | 9 | least (2.5 Hz, 0.4) | 300 rigid | no | 0.75 | 0.0 | 180.2 | -7.70 | 5.50 | -0.8 | 487 | 46 / 200 | 60 | grip, tube, lift-off, tip |
| 0 | 8 | least (2.5 Hz, 0.4) | 300 rigid | no | 0.75 | 0.0 | 197.0 | -7.78 | 5.68 | -0.9 | 527 | 46 / 200 | 60 | grip, tube, lift-off, tip |
| 0 | 9 | least (2.5 Hz, 0.4) | 600 rigid | no | 0.5 | 0.0 | 210.4 | -10.65 | 6.43 | -3.5 | 584 | 57 / 200 | 37 | grip, tube, lift-off, tip |
| 0 | 8 | least (2.5 Hz, 0.4) | 600 rigid | no | 0.5 | 0.0 | 232.1 | -10.65 | 6.63 | -3.7 | 694 | 56 / 200 | 37 | grip, tube, lift-off, tip |
| 0 | 9 | least (2.5 Hz, 0.4) | 1000 rigid | no | 0.5 | 0.0 | 211.1 | -12.61 | 6.88 | -5.3 | 662 | 61 / 200 | 26 | grip, tube, lift-off, tip |
| 0 | 8 | least (2.5 Hz, 0.4) | 1000 rigid | no | 0.5 | 0.0 | 232.0 | -12.54 | 7.02 | -5.5 | 820 | 61 / 200 | 26 | grip, tube, bolts, lift-off, tip |
| 0 | 9 | least (2.5 Hz, 0.4) | 300 enveloping | no | 1.75 | 0.0 | 156.2 | -0.08 | 4.60 | 6.9 | 354 | 38 / 200 | 52 | lift-off |
| 0 | 8 | least (2.5 Hz, 0.4) | 300 enveloping | no | 1.75 | 0.0 | 160.1 | -0.17 | 4.64 | 6.8 | 362 | 37 / 200 | 52 | lift-off |
| 0 | 9 | least (2.5 Hz, 0.4) | 600 enveloping | no | 1.25 | 0.0 | 189.6 | -2.91 | 5.39 | 4.1 | 448 | 47 / 200 | 31 | grip, tube, lift-off |
| 0 | 8 | least (2.5 Hz, 0.4) | 600 enveloping | no | 1.25 | 0.0 | 199.4 | -3.05 | 5.47 | 3.9 | 479 | 46 / 200 | 31 | grip, tube, lift-off |
| 0 | 9 | least (2.5 Hz, 0.4) | 1000 enveloping | no | 1 | 0.0 | 199.7 | -5.30 | 5.77 | 1.7 | 477 | 51 / 200 | 21 | grip, tube, lift-off |
| 0 | 8 | least (2.5 Hz, 0.4) | 1000 enveloping | no | 1 | 0.0 | 213.4 | -5.45 | 5.85 | 1.5 | 521 | 51 / 200 | 21 | grip, tube, lift-off |
| a | 9 | design (2 Hz, 0.3) | 150 rigid | no | 1 | 0.0 | 134.4 | -2.80 | 3.90 | 4.1 | 317 | 47 / 200 | 83 | lift-off |
| a | 8 | design (2 Hz, 0.3) | 150 rigid | no | 1 | 0.0 | 135.5 | -2.82 | 4.05 | 3.9 | 333 | 47 / 200 | 84 | lift-off |
| a | 9 | design (2 Hz, 0.3) | 150 enveloping | **yes** | 2 | 0.0 | 102.5 | 2.98 | 3.33 | 8.8 | 209 | 35 / 200 | 77 | - |
| a | 8 | design (2 Hz, 0.3) | 150 enveloping | **yes** | 2 | 0.0 | 104.6 | 3.01 | 3.36 | 8.9 | 211 | 33 / 200 | 76 | - |
| a | 9 | least (2.5 Hz, 0.4) | 150 rigid | no | 1 | 0.0 | 143.2 | -4.35 | 4.40 | 2.6 | 357 | 35 / 200 | 95 | lift-off |
| a | 8 | least (2.5 Hz, 0.4) | 150 rigid | no | 0.75 | 0.0 | 152.1 | -4.64 | 4.54 | 2.3 | 392 | 34 / 200 | 96 | lift-off |
| a | 9 | least (2.5 Hz, 0.4) | 150 enveloping | **yes** | 2 | 0.0 | 113.5 | 2.25 | 3.60 | 8.6 | 236 | 25 / 200 | 83 | - |
| a | 8 | least (2.5 Hz, 0.4) | 150 enveloping | **yes** | 2 | 0.0 | 115.1 | 2.04 | 3.62 | 8.5 | 242 | 25 / 200 | 84 | - |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 300 rigid | no | 1 | 0.4 | 149.9 | -4.16 | 4.64 | 2.8 | 401 | 65 / 200 | 51 | lift-off |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 300 rigid | no | 1 | 0.4 | 159.6 | -4.45 | 4.80 | 2.5 | 447 | 65 / 200 | 51 | lift-off |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 600 rigid | no | 0.75 | 0.4 | 161.1 | -5.99 | 5.18 | 0.8 | 485 | 76 / 200 | 32 | grip, lift-off |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 600 rigid | no | 0.75 | 0.4 | 166.1 | -6.20 | 5.35 | 0.7 | 605 | 75 / 200 | 32 | grip, lift-off |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 1000 rigid | no | 0.75 | 0.4 | 163.8 | -7.04 | 5.49 | -0.1 | 550 | 80 / 200 | 23 | grip, lift-off, tip |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 1000 rigid | no | 0.75 | 0.4 | 165.4 | -7.18 | 5.64 | -0.2 | 671 | 79 / 200 | 23 | grip, lift-off, tip |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 300 enveloping | **yes** | 2 | 0.4 | 135.9 | 1.82 | 4.06 | 8.2 | 298 | 49 / 200 | 45 | - |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 300 enveloping | **yes** | 2 | 0.4 | 140.8 | 1.58 | 4.13 | 8.1 | 311 | 48 / 200 | 46 | - |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 600 enveloping | **yes** | 2 | 0.4 | 158.4 | 0.16 | 4.65 | 7.0 | 352 | 61 / 200 | 26 | - |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 600 enveloping | no | 1.75 | 0.4 | 165.7 | -0.16 | 4.72 | 6.7 | 379 | 59 / 200 | 26 | lift-off |
| b0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 1000 enveloping | no | 1.5 | 0.4 | 163.9 | -1.44 | 4.93 | 5.4 | 398 | 66 / 200 | 17 | lift-off |
| b0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 1000 enveloping | no | 1.5 | 0.4 | 171.4 | -1.69 | 5.02 | 5.2 | 419 | 65 / 200 | 17 | grip, lift-off |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 300 rigid | no | 0.75 | 0.4 | 182.5 | -6.71 | 5.50 | 0.2 | 503 | 52 / 200 | 62 | grip, tube, lift-off |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 300 rigid | no | 0.75 | 0.4 | 194.2 | -6.83 | 5.66 | 0.1 | 544 | 51 / 200 | 62 | grip, tube, lift-off |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 600 rigid | no | 0.5 | 0.4 | 198.8 | -9.32 | 6.31 | -2.2 | 603 | 62 / 200 | 38 | grip, tube, lift-off, tip |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 600 rigid | no | 0.5 | 0.4 | 218.3 | -9.39 | 6.49 | -2.5 | 732 | 62 / 200 | 38 | grip, tube, lift-off, tip |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 1000 rigid | no | 0.5 | 0.4 | 195.0 | -11.08 | 6.76 | -3.8 | 689 | 67 / 200 | 26 | grip, tube, lift-off, tip |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 1000 rigid | no | 0.5 | 0.4 | 213.2 | -11.13 | 6.89 | -4.0 | 871 | 67 / 200 | 26 | grip, tube, bolts, lift-off, tip |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 300 enveloping | **yes** | 2 | 0.4 | 160.8 | 0.30 | 4.66 | 7.1 | 371 | 39 / 200 | 53 | - |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 300 enveloping | **yes** | 2 | 0.4 | 164.8 | 0.22 | 4.71 | 7.0 | 380 | 38 / 200 | 53 | - |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 600 enveloping | no | 1.25 | 0.4 | 195.7 | -1.91 | 5.49 | 5.1 | 474 | 49 / 200 | 32 | grip, tube, lift-off |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 600 enveloping | no | 1.25 | 0.4 | 203.5 | -2.09 | 5.57 | 4.8 | 502 | 48 / 200 | 32 | grip, tube, lift-off |
| b0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 1000 enveloping | no | 1 | 0.4 | 201.9 | -4.07 | 5.88 | 2.9 | 512 | 55 / 200 | 22 | grip, tube, lift-off |
| b0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 1000 enveloping | no | 1 | 0.4 | 212.5 | -4.27 | 5.95 | 2.7 | 538 | 55 / 200 | 22 | grip, tube, lift-off |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 300 rigid | no | 1 | 0.4 | 151.4 | -3.64 | 4.63 | 3.3 | 410 | 68 / 200 | 52 | lift-off |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 300 rigid | no | 1 | 0.4 | 160.2 | -3.94 | 4.79 | 3.0 | 462 | 68 / 200 | 52 | lift-off |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 600 rigid | no | 0.75 | 0.4 | 165.3 | -5.34 | 5.14 | 1.5 | 496 | 79 / 200 | 32 | grip, lift-off |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 600 rigid | no | 0.75 | 0.4 | 168.0 | -5.58 | 5.29 | 1.3 | 623 | 78 / 200 | 32 | grip, lift-off |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 1000 rigid | no | 0.75 | 0.4 | 169.7 | -6.28 | 5.46 | 0.6 | 566 | 83 / 200 | 23 | grip, lift-off |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 1000 rigid | no | 0.75 | 0.4 | 169.4 | -6.46 | 5.59 | 0.5 | 693 | 82 / 200 | 23 | grip, lift-off |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 138.0 | 1.91 | 4.08 | 8.0 | 306 | 50 / 200 | 46 | - |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 143.5 | 1.67 | 4.17 | 8.0 | 321 | 50 / 200 | 46 | - |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 163.1 | 0.61 | 4.71 | 7.4 | 369 | 62 / 200 | 27 | - |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 170.3 | 0.29 | 4.80 | 7.2 | 393 | 61 / 200 | 27 | - |
| b0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 1000 enveloping | no | 1.5 | 0.4 | 169.9 | -0.89 | 5.01 | 5.9 | 418 | 68 / 200 | 18 | grip, lift-off |
| b0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 1000 enveloping | no | 1.5 | 0.4 | 176.4 | -1.16 | 5.10 | 5.7 | 439 | 67 / 200 | 18 | grip, tube, lift-off |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 300 rigid | no | 0.75 | 0.4 | 183.1 | -6.14 | 5.47 | 0.8 | 510 | 55 / 200 | 63 | grip, tube, lift-off |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 300 rigid | no | 0.75 | 0.4 | 193.7 | -6.28 | 5.63 | 0.6 | 557 | 54 / 200 | 63 | grip, tube, lift-off |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 600 rigid | no | 0.5 | 0.4 | 191.9 | -8.56 | 6.24 | -1.5 | 612 | 66 / 200 | 39 | grip, tube, lift-off, tip |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 600 rigid | no | 0.5 | 0.4 | 210.3 | -8.67 | 6.40 | -1.7 | 747 | 65 / 200 | 39 | grip, tube, lift-off, tip |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 1000 rigid | no | 0.5 | 0.4 | 191.6 | -10.19 | 6.68 | -2.9 | 702 | 71 / 200 | 27 | grip, tube, lift-off, tip |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 1000 rigid | no | 0.5 | 0.4 | 203.6 | -10.28 | 6.80 | -3.2 | 892 | 70 / 200 | 27 | grip, tube, bolts, lift-off, tip |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 163.2 | 0.43 | 4.70 | 7.0 | 380 | 40 / 200 | 54 | - |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 167.5 | 0.37 | 4.75 | 6.9 | 391 | 39 / 200 | 54 | - |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 600 enveloping | no | 1.5 | 0.4 | 200.0 | -1.33 | 5.56 | 5.6 | 488 | 51 / 200 | 33 | grip, tube, lift-off |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 600 enveloping | no | 1.5 | 0.4 | 207.5 | -1.52 | 5.64 | 5.4 | 515 | 50 / 200 | 33 | grip, tube, lift-off |
| b0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 1000 enveloping | no | 1 | 0.4 | 205.8 | -3.36 | 5.96 | 3.6 | 532 | 58 / 200 | 22 | grip, tube, lift-off |
| b0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 1000 enveloping | no | 1 | 0.4 | 215.1 | -3.59 | 6.03 | 3.4 | 556 | 57 / 200 | 22 | grip, tube, lift-off |
| c | 9 | 1 Hz, 0.2 | 300 rigid | **yes** | 2 | 0.0 | 100.0 | 0.33 | 2.94 | 7.3 | 227 | 91 / 200 | 44 | - |
| c | 8 | 1 Hz, 0.2 | 300 rigid | **yes** | 2 | 0.0 | 103.3 | 0.13 | 3.01 | 7.0 | 221 | 91 / 200 | 44 | - |
| c | 9 | 1 Hz, 0.2 | 600 rigid | no | 1.75 | 0.0 | 101.2 | -0.27 | 2.98 | 6.7 | 262 | 97 / 200 | 29 | lift-off |
| c | 8 | 1 Hz, 0.2 | 600 rigid | no | 1.75 | 0.0 | 104.3 | -0.43 | 3.06 | 6.4 | 295 | 97 / 200 | 29 | lift-off |
| c | 9 | 1 Hz, 0.2 | 1000 rigid | no | 1.75 | 0.0 | 99.1 | -0.57 | 3.01 | 6.4 | 260 | 97 / 200 | 19 | lift-off |
| c | 8 | 1 Hz, 0.2 | 1000 rigid | no | 1.75 | 0.0 | 102.4 | -0.72 | 3.08 | 6.1 | 275 | 97 / 200 | 19 | lift-off |
| c | 9 | 1 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 75.6 | 4.27 | 2.63 | 10.2 | 140 | 85 / 200 | 31 | - |
| c | 8 | 1 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 77.2 | 4.04 | 2.65 | 10.3 | 142 | 80 / 200 | 31 | - |
| c | 9 | 1 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 77.6 | 3.19 | 2.73 | 10.1 | 157 | 83 / 200 | 16 | - |
| c | 8 | 1 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 80.1 | 2.99 | 2.76 | 9.9 | 160 | 80 / 200 | 16 | - |
| c | 9 | 1 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 83.4 | 2.52 | 2.78 | 9.4 | 168 | 84 / 200 | 10 | - |
| c | 8 | 1 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 85.1 | 2.33 | 2.80 | 9.2 | 173 | 83 / 200 | 10 | - |
| c | 9 | 1 Hz, 0.3 | 300 rigid | no | 1.75 | 0.0 | 108.3 | -0.60 | 3.13 | 6.3 | 266 | 86 / 200 | 46 | lift-off |
| c | 8 | 1 Hz, 0.3 | 300 rigid | no | 1.75 | 0.0 | 111.3 | -0.84 | 3.23 | 6.1 | 259 | 86 / 200 | 46 | lift-off |
| c | 9 | 1 Hz, 0.3 | 600 rigid | no | 1.5 | 0.0 | 111.6 | -1.31 | 3.36 | 5.6 | 312 | 93 / 200 | 30 | lift-off |
| c | 8 | 1 Hz, 0.3 | 600 rigid | no | 1.5 | 0.0 | 114.5 | -1.52 | 3.46 | 5.4 | 360 | 92 / 200 | 30 | lift-off |
| c | 9 | 1 Hz, 0.3 | 1000 rigid | no | 1.5 | 0.0 | 109.0 | -1.73 | 3.44 | 5.2 | 312 | 93 / 200 | 20 | lift-off |
| c | 8 | 1 Hz, 0.3 | 1000 rigid | no | 1.5 | 0.0 | 112.1 | -1.93 | 3.54 | 5.0 | 355 | 93 / 200 | 20 | lift-off |
| c | 9 | 1 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 83.4 | 3.88 | 2.79 | 10.8 | 159 | 70 / 200 | 32 | - |
| c | 8 | 1 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 85.8 | 3.60 | 2.83 | 10.6 | 165 | 70 / 200 | 32 | - |
| c | 9 | 1 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 86.6 | 2.56 | 2.93 | 9.5 | 174 | 77 / 200 | 17 | - |
| c | 8 | 1 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 91.6 | 2.30 | 2.97 | 9.3 | 188 | 77 / 200 | 18 | - |
| c | 9 | 1 Hz, 0.3 | 1000 enveloping | **yes** | 2 | 0.0 | 87.6 | 1.75 | 3.00 | 8.7 | 188 | 80 / 200 | 11 | - |
| c | 8 | 1 Hz, 0.3 | 1000 enveloping | **yes** | 2 | 0.0 | 93.2 | 1.51 | 3.06 | 8.5 | 198 | 80 / 200 | 11 | - |
| c | 9 | 1.25 Hz, 0.2 | 300 rigid | no | 1.5 | 0.0 | 115.7 | -0.85 | 3.31 | 6.1 | 251 | 86 / 200 | 43 | lift-off |
| c | 8 | 1.25 Hz, 0.2 | 300 rigid | no | 1.5 | 0.0 | 119.0 | -1.20 | 3.37 | 5.7 | 265 | 85 / 200 | 44 | lift-off |
| c | 9 | 1.25 Hz, 0.2 | 600 rigid | no | 1.5 | 0.0 | 118.6 | -1.72 | 3.35 | 5.1 | 292 | 93 / 200 | 29 | lift-off |
| c | 8 | 1.25 Hz, 0.2 | 600 rigid | no | 1.5 | 0.0 | 121.7 | -2.05 | 3.47 | 4.8 | 340 | 93 / 200 | 29 | lift-off |
| c | 9 | 1.25 Hz, 0.2 | 1000 rigid | no | 1.25 | 0.0 | 116.5 | -2.19 | 3.39 | 4.6 | 289 | 95 / 200 | 19 | lift-off |
| c | 8 | 1.25 Hz, 0.2 | 1000 rigid | no | 1.25 | 0.0 | 119.7 | -2.50 | 3.51 | 4.3 | 326 | 95 / 200 | 19 | lift-off |
| c | 9 | 1.25 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 86.8 | 3.86 | 2.93 | 10.1 | 165 | 67 / 200 | 32 | - |
| c | 8 | 1.25 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 89.5 | 3.51 | 2.97 | 10.1 | 171 | 67 / 200 | 33 | - |
| c | 9 | 1.25 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 90.7 | 2.43 | 3.09 | 9.3 | 185 | 77 / 200 | 17 | - |
| c | 8 | 1.25 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 94.7 | 2.06 | 3.14 | 9.0 | 185 | 76 / 200 | 17 | - |
| c | 9 | 1.25 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 97.4 | 1.53 | 3.14 | 8.3 | 208 | 81 / 200 | 11 | - |
| c | 8 | 1.25 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 98.8 | 1.17 | 3.20 | 8.0 | 209 | 81 / 200 | 11 | - |
| c | 9 | 1.25 Hz, 0.3 | 300 rigid | no | 1.5 | 0.0 | 121.6 | -1.83 | 3.47 | 5.1 | 293 | 79 / 200 | 46 | lift-off |
| c | 8 | 1.25 Hz, 0.3 | 300 rigid | no | 1.25 | 0.0 | 124.4 | -2.14 | 3.60 | 4.8 | 297 | 78 / 200 | 46 | lift-off |
| c | 9 | 1.25 Hz, 0.3 | 600 rigid | no | 1.25 | 0.0 | 126.9 | -2.82 | 3.78 | 4.1 | 347 | 87 / 200 | 30 | lift-off |
| c | 8 | 1.25 Hz, 0.3 | 600 rigid | no | 1.25 | 0.0 | 129.8 | -3.10 | 3.91 | 3.8 | 411 | 87 / 200 | 30 | lift-off |
| c | 9 | 1.25 Hz, 0.3 | 1000 rigid | no | 1.25 | 0.0 | 124.3 | -3.42 | 3.90 | 3.5 | 346 | 89 / 200 | 21 | lift-off |
| c | 8 | 1.25 Hz, 0.3 | 1000 rigid | no | 1.25 | 0.0 | 127.4 | -3.67 | 4.04 | 3.3 | 420 | 88 / 200 | 21 | lift-off |
| c | 9 | 1.25 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 94.9 | 3.40 | 3.09 | 10.3 | 186 | 63 / 200 | 35 | - |
| c | 8 | 1.25 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 98.0 | 3.06 | 3.13 | 10.1 | 195 | 63 / 200 | 35 | - |
| c | 9 | 1.25 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 100.7 | 1.76 | 3.30 | 8.6 | 205 | 72 / 200 | 19 | - |
| c | 8 | 1.25 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 106.8 | 1.42 | 3.35 | 8.4 | 224 | 71 / 200 | 19 | - |
| c | 9 | 1.25 Hz, 0.3 | 1000 enveloping | **yes** | 2 | 0.0 | 101.3 | 0.70 | 3.40 | 7.6 | 221 | 76 / 200 | 12 | - |
| c | 8 | 1.25 Hz, 0.3 | 1000 enveloping | **yes** | 2 | 0.0 | 109.4 | 0.39 | 3.47 | 7.3 | 236 | 75 / 200 | 12 | - |
| c | 9 | 1.5 Hz, 0.2 | 300 rigid | no | 1.25 | 0.0 | 129.7 | -2.15 | 3.64 | 4.6 | 290 | 81 / 200 | 43 | lift-off |
| c | 8 | 1.5 Hz, 0.2 | 300 rigid | no | 1.25 | 0.0 | 132.2 | -2.38 | 3.68 | 4.5 | 307 | 79 / 200 | 44 | lift-off |
| c | 9 | 1.5 Hz, 0.2 | 600 rigid | no | 1.25 | 0.0 | 134.2 | -3.08 | 3.80 | 3.8 | 324 | 87 / 200 | 29 | lift-off |
| c | 8 | 1.5 Hz, 0.2 | 600 rigid | no | 1.25 | 0.0 | 136.3 | -3.25 | 3.95 | 3.7 | 398 | 85 / 200 | 29 | lift-off |
| c | 9 | 1.5 Hz, 0.2 | 1000 rigid | no | 1 | 0.0 | 132.0 | -3.65 | 3.87 | 3.3 | 332 | 88 / 200 | 20 | lift-off |
| c | 8 | 1.5 Hz, 0.2 | 1000 rigid | no | 1 | 0.0 | 134.3 | -3.80 | 4.03 | 3.0 | 393 | 87 / 200 | 20 | lift-off |
| c | 9 | 1.5 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 100.3 | 3.18 | 3.28 | 8.0 | 197 | 63 / 200 | 36 | - |
| c | 8 | 1.5 Hz, 0.2 | 300 enveloping | **yes** | 2 | 0.0 | 103.3 | 2.91 | 3.32 | 8.2 | 205 | 61 / 200 | 36 | - |
| c | 9 | 1.5 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 107.1 | 1.70 | 3.52 | 8.3 | 226 | 70 / 200 | 19 | - |
| c | 8 | 1.5 Hz, 0.2 | 600 enveloping | **yes** | 2 | 0.0 | 112.1 | 1.47 | 3.58 | 8.5 | 227 | 68 / 200 | 19 | - |
| c | 9 | 1.5 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 110.9 | 0.66 | 3.59 | 7.5 | 246 | 74 / 200 | 12 | - |
| c | 8 | 1.5 Hz, 0.2 | 1000 enveloping | **yes** | 2 | 0.0 | 115.4 | 0.44 | 3.68 | 7.4 | 248 | 73 / 200 | 12 | - |
| c | 9 | 1.5 Hz, 0.3 | 300 rigid | no | 1.25 | 0.0 | 132.6 | -3.09 | 3.85 | 3.7 | 315 | 74 / 200 | 46 | lift-off |
| c | 8 | 1.5 Hz, 0.3 | 300 rigid | no | 1 | 0.0 | 134.7 | -3.31 | 4.00 | 3.6 | 339 | 72 / 200 | 47 | lift-off |
| c | 9 | 1.5 Hz, 0.3 | 600 rigid | no | 1 | 0.0 | 139.3 | -4.27 | 4.23 | 2.6 | 381 | 81 / 200 | 30 | lift-off |
| c | 8 | 1.5 Hz, 0.3 | 600 rigid | no | 1 | 0.0 | 141.7 | -4.45 | 4.39 | 2.5 | 466 | 80 / 200 | 30 | lift-off |
| c | 9 | 1.5 Hz, 0.3 | 1000 rigid | no | 1 | 0.0 | 136.7 | -5.03 | 4.41 | 1.9 | 391 | 84 / 200 | 21 | lift-off |
| c | 8 | 1.5 Hz, 0.3 | 1000 rigid | no | 1 | 0.0 | 139.4 | -5.18 | 4.57 | 1.7 | 491 | 83 / 200 | 21 | lift-off |
| c | 9 | 1.5 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 107.3 | 2.72 | 3.41 | 8.8 | 217 | 59 / 200 | 38 | - |
| c | 8 | 1.5 Hz, 0.3 | 300 enveloping | **yes** | 2 | 0.0 | 110.7 | 2.46 | 3.45 | 8.8 | 226 | 57 / 200 | 38 | - |
| c | 9 | 1.5 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 116.5 | 0.97 | 3.70 | 7.8 | 244 | 67 / 200 | 21 | - |
| c | 8 | 1.5 Hz, 0.3 | 600 enveloping | **yes** | 2 | 0.0 | 123.6 | 0.71 | 3.76 | 7.7 | 265 | 65 / 200 | 21 | - |
| c | 9 | 1.5 Hz, 0.3 | 1000 enveloping | no | 1.75 | 0.0 | 118.1 | -0.29 | 3.85 | 6.6 | 262 | 71 / 200 | 13 | lift-off |
| c | 8 | 1.5 Hz, 0.3 | 1000 enveloping | no | 1.75 | 0.0 | 127.4 | -0.54 | 3.93 | 6.4 | 282 | 70 / 200 | 14 | lift-off |
| ab0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 150 rigid | no | 1.25 | 0.4 | 134.4 | -2.17 | 3.94 | 4.7 | 323 | 53 / 200 | 86 | lift-off |
| ab0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 150 rigid | no | 1.25 | 0.4 | 136.3 | -2.23 | 4.09 | 4.5 | 347 | 52 / 200 | 85 | lift-off |
| ab0.50 | 9 | design (2 Hz, 0.3), reb/comp 1:2 | 150 enveloping | **yes** | 2 | 0.4 | 103.2 | 3.07 | 3.32 | 8.5 | 213 | 35 / 200 | 78 | - |
| ab0.50 | 8 | design (2 Hz, 0.3), reb/comp 1:2 | 150 enveloping | **yes** | 2 | 0.4 | 105.8 | 3.08 | 3.36 | 8.6 | 216 | 35 / 200 | 77 | - |
| ab0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 150 rigid | no | 1 | 0.4 | 146.6 | -3.76 | 4.42 | 3.2 | 370 | 40 / 200 | 97 | lift-off |
| ab0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 150 rigid | no | 1 | 0.4 | 155.4 | -4.07 | 4.57 | 2.9 | 402 | 39 / 200 | 98 | lift-off |
| ab0.50 | 9 | least (2.5 Hz, 0.4), reb/comp 1:2 | 150 enveloping | **yes** | 2 | 0.4 | 114.1 | 2.33 | 3.59 | 8.5 | 239 | 26 / 200 | 84 | - |
| ab0.50 | 8 | least (2.5 Hz, 0.4), reb/comp 1:2 | 150 enveloping | **yes** | 2 | 0.4 | 116.2 | 2.09 | 3.62 | 8.4 | 246 | 26 / 200 | 84 | - |
| ab0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 150 rigid | no | 1.25 | 0.4 | 134.4 | -1.81 | 3.95 | 5.1 | 330 | 56 / 200 | 87 | lift-off |
| ab0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 150 rigid | no | 1.25 | 0.4 | 137.9 | -1.89 | 4.10 | 4.9 | 360 | 56 / 200 | 86 | lift-off |
| ab0.33 | 9 | design (2 Hz, 0.3), reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 103.6 | 3.11 | 3.31 | 8.3 | 215 | 36 / 200 | 78 | - |
| ab0.33 | 8 | design (2 Hz, 0.3), reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 106.4 | 3.11 | 3.36 | 8.4 | 218 | 36 / 200 | 77 | - |
| ab0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 150 rigid | no | 1 | 0.4 | 147.7 | -3.40 | 4.42 | 3.5 | 376 | 43 / 200 | 97 | lift-off |
| ab0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 150 rigid | no | 1 | 0.4 | 156.5 | -3.73 | 4.57 | 3.2 | 406 | 42 / 200 | 98 | lift-off |
| ab0.33 | 9 | least (2.5 Hz, 0.4), reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 114.3 | 2.35 | 3.59 | 8.4 | 241 | 27 / 200 | 84 | - |
| ab0.33 | 8 | least (2.5 Hz, 0.4), reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 116.7 | 2.10 | 3.62 | 8.4 | 248 | 27 / 200 | 84 | - |
| ac | 9 | 1 Hz, 0.2 | 150 rigid | **yes** | 2 | 0.0 | 93.2 | 1.03 | 2.87 | 7.9 | 193 | 90 / 200 | 81 | - |
| ac | 8 | 1 Hz, 0.2 | 150 rigid | **yes** | 2 | 0.0 | 96.7 | 0.76 | 2.93 | 7.7 | 203 | 86 / 200 | 81 | - |
| ac | 9 | 1 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 70.4 | 4.68 | 2.52 | 10.1 | 125 | 87 / 200 | 62 | - |
| ac | 8 | 1 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 71.2 | 4.40 | 2.53 | 10.0 | 127 | 83 / 200 | 61 | - |
| ac | 9 | 1 Hz, 0.3 | 150 rigid | **yes** | 2 | 0.0 | 99.3 | 0.28 | 2.98 | 7.2 | 218 | 78 / 200 | 84 | - |
| ac | 8 | 1 Hz, 0.3 | 150 rigid | **yes** | 2 | 0.0 | 102.4 | 0.00 | 3.03 | 7.0 | 223 | 76 / 200 | 85 | - |
| ac | 9 | 1 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 74.5 | 4.86 | 2.60 | 10.6 | 137 | 70 / 200 | 59 | - |
| ac | 8 | 1 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 75.8 | 4.60 | 2.62 | 10.6 | 139 | 68 / 200 | 60 | - |
| ac | 9 | 1.25 Hz, 0.2 | 150 rigid | **yes** | 2 | 0.0 | 106.4 | 0.16 | 3.19 | 7.1 | 228 | 75 / 200 | 79 | - |
| ac | 8 | 1.25 Hz, 0.2 | 150 rigid | no | 1.75 | 0.0 | 110.0 | -0.06 | 3.24 | 6.9 | 239 | 74 / 200 | 79 | lift-off |
| ac | 9 | 1.25 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 77.8 | 4.55 | 2.72 | 9.9 | 147 | 58 / 200 | 63 | - |
| ac | 8 | 1.25 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 79.9 | 4.34 | 2.75 | 9.9 | 146 | 55 / 200 | 63 | - |
| ac | 9 | 1.25 Hz, 0.3 | 150 rigid | no | 1.75 | 0.0 | 110.7 | -0.60 | 3.25 | 6.3 | 243 | 68 / 200 | 82 | lift-off |
| ac | 8 | 1.25 Hz, 0.3 | 150 rigid | no | 1.5 | 0.0 | 113.7 | -0.84 | 3.30 | 6.1 | 257 | 67 / 200 | 83 | lift-off |
| ac | 9 | 1.25 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 81.9 | 4.33 | 2.79 | 10.4 | 154 | 50 / 200 | 63 | - |
| ac | 8 | 1.25 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 83.7 | 4.12 | 2.83 | 10.4 | 158 | 49 / 200 | 64 | - |
| ac | 9 | 1.5 Hz, 0.2 | 150 rigid | no | 1.5 | 0.0 | 118.0 | -0.93 | 3.46 | 5.7 | 258 | 71 / 200 | 77 | lift-off |
| ac | 8 | 1.5 Hz, 0.2 | 150 rigid | no | 1.5 | 0.0 | 121.4 | -1.26 | 3.52 | 5.4 | 274 | 70 / 200 | 78 | lift-off |
| ac | 9 | 1.5 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 87.1 | 3.75 | 2.96 | 9.3 | 161 | 50 / 200 | 67 | - |
| ac | 8 | 1.5 Hz, 0.2 | 150 enveloping | **yes** | 2 | 0.0 | 88.5 | 3.47 | 2.97 | 8.8 | 167 | 49 / 200 | 66 | - |
| ac | 9 | 1.5 Hz, 0.3 | 150 rigid | no | 1.5 | 0.0 | 120.4 | -1.57 | 3.49 | 5.2 | 270 | 63 / 200 | 80 | lift-off |
| ac | 8 | 1.5 Hz, 0.3 | 150 rigid | no | 1.5 | 0.0 | 123.0 | -1.87 | 3.56 | 5.0 | 286 | 62 / 200 | 82 | lift-off |
| ac | 9 | 1.5 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 89.6 | 3.67 | 3.00 | 9.7 | 172 | 45 / 200 | 68 | - |
| ac | 8 | 1.5 Hz, 0.3 | 150 enveloping | **yes** | 2 | 0.0 | 91.3 | 3.42 | 3.02 | 9.4 | 177 | 44 / 200 | 68 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 300 rigid | **yes** | 2 | 0.4 | 102.3 | 1.35 | 2.96 | 8.3 | 227 | 98 / 200 | 44 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 300 rigid | **yes** | 2 | 0.4 | 105.2 | 1.08 | 3.02 | 8.1 | 260 | 97 / 200 | 44 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 600 rigid | **yes** | 2 | 12.4 | 105.0 | 0.84 | 3.10 | 7.8 | 271 | 102 / 300 | 29 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 600 rigid | **yes** | 2 | 12.4 | 107.9 | 0.58 | 3.15 | 7.5 | 353 | 102 / 300 | 29 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 1000 rigid | **yes** | 2 | 12.4 | 102.1 | 0.67 | 3.12 | 7.1 | 276 | 102 / 300 | 20 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 1000 rigid | **yes** | 2 | 12.4 | 105.0 | 0.42 | 3.18 | 6.9 | 318 | 102 / 300 | 20 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 81.9 | 4.66 | 2.72 | 10.3 | 159 | 88 / 200 | 31 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 84.1 | 4.42 | 2.76 | 10.4 | 165 | 83 / 200 | 31 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 87.0 | 3.85 | 2.88 | 10.0 | 177 | 87 / 200 | 17 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 89.8 | 3.58 | 2.92 | 9.9 | 183 | 84 / 200 | 17 | - |
| bc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 90.1 | 3.32 | 2.93 | 10.0 | 188 | 88 / 200 | 10 | - |
| bc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 92.7 | 3.06 | 2.98 | 9.9 | 195 | 87 / 200 | 11 | - |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 300 rigid | **yes** | 2 | 0.4 | 111.6 | 0.81 | 3.24 | 7.7 | 263 | 95 / 200 | 46 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 300 rigid | **yes** | 2 | 0.4 | 114.4 | 0.52 | 3.31 | 7.5 | 312 | 94 / 200 | 46 | - |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 600 rigid | **yes** | 2 | 0.4 | 118.1 | 0.25 | 3.45 | 7.2 | 323 | 100 / 200 | 30 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 600 rigid | no | 1.75 | 0.4 | 121.4 | -0.04 | 3.51 | 7.0 | 426 | 100 / 200 | 30 | lift-off |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 1000 rigid | **yes** | 2 | 0.4 | 115.1 | 0.01 | 3.56 | 6.9 | 328 | 100 / 200 | 21 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 1000 rigid | no | 1.75 | 0.4 | 118.3 | -0.27 | 3.62 | 6.7 | 411 | 99 / 200 | 21 | lift-off |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 90.6 | 4.47 | 2.91 | 10.8 | 184 | 76 / 200 | 33 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 93.1 | 4.16 | 2.95 | 10.8 | 192 | 76 / 200 | 34 | - |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 97.6 | 3.50 | 3.13 | 10.4 | 205 | 83 / 200 | 19 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 100.5 | 3.19 | 3.17 | 10.2 | 211 | 83 / 200 | 19 | - |
| bc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 101.3 | 2.89 | 3.23 | 9.8 | 224 | 86 / 200 | 12 | - |
| bc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 103.6 | 2.60 | 3.28 | 9.6 | 232 | 86 / 200 | 12 | - |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 300 rigid | **yes** | 2 | 0.4 | 117.2 | 0.21 | 3.29 | 7.1 | 255 | 92 / 200 | 43 | - |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 300 rigid | no | 1.75 | 0.4 | 120.2 | -0.15 | 3.36 | 6.8 | 298 | 93 / 200 | 44 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 600 rigid | no | 1.75 | 0.4 | 121.9 | -0.50 | 3.46 | 6.3 | 314 | 100 / 200 | 28 | lift-off |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 600 rigid | no | 1.75 | 12.4 | 125.3 | -0.84 | 3.54 | 6.0 | 403 | 100 / 300 | 29 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 1000 rigid | no | 1.5 | 12.4 | 119.2 | -0.80 | 3.51 | 6.0 | 319 | 101 / 300 | 20 | lift-off |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 1000 rigid | no | 1.5 | 12.4 | 122.6 | -1.13 | 3.60 | 5.7 | 379 | 101 / 300 | 20 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 93.0 | 4.32 | 3.00 | 10.0 | 186 | 73 / 200 | 33 | - |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 96.8 | 3.94 | 3.06 | 10.0 | 196 | 73 / 200 | 33 | - |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 101.7 | 3.16 | 3.24 | 9.8 | 211 | 82 / 200 | 18 | - |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 106.0 | 2.80 | 3.30 | 9.5 | 223 | 82 / 200 | 18 | - |
| bc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 106.0 | 2.44 | 3.32 | 9.0 | 228 | 86 / 200 | 11 | - |
| bc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 109.9 | 2.09 | 3.39 | 8.7 | 241 | 86 / 200 | 12 | - |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 300 rigid | no | 1.75 | 0.4 | 124.4 | -0.36 | 3.57 | 6.5 | 287 | 89 / 200 | 46 | lift-off |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 300 rigid | no | 1.75 | 0.4 | 127.2 | -0.69 | 3.67 | 6.3 | 353 | 88 / 200 | 46 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 600 rigid | no | 1.5 | 0.4 | 133.7 | -1.12 | 3.83 | 5.7 | 364 | 96 / 200 | 30 | lift-off |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 600 rigid | no | 1.5 | 0.4 | 137.5 | -1.42 | 3.92 | 5.5 | 479 | 95 / 200 | 30 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 1000 rigid | no | 1.5 | 0.4 | 131.3 | -1.50 | 3.99 | 5.4 | 386 | 97 / 200 | 21 | lift-off |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 1000 rigid | no | 1.5 | 0.4 | 135.0 | -1.79 | 4.08 | 5.2 | 484 | 96 / 200 | 21 | lift-off |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 102.2 | 4.06 | 3.19 | 10.3 | 213 | 70 / 200 | 36 | - |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 105.8 | 3.71 | 3.25 | 10.1 | 223 | 69 / 200 | 37 | - |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 112.8 | 2.80 | 3.49 | 9.7 | 243 | 79 / 200 | 20 | - |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 117.0 | 2.46 | 3.56 | 9.4 | 253 | 78 / 200 | 21 | - |
| bc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 117.2 | 2.00 | 3.63 | 8.9 | 268 | 83 / 200 | 13 | - |
| bc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 120.7 | 1.68 | 3.70 | 8.6 | 280 | 82 / 200 | 13 | - |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 300 rigid | no | 1.5 | 0.4 | 131.7 | -0.95 | 3.64 | 5.9 | 297 | 86 / 200 | 43 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 300 rigid | no | 1.5 | 0.4 | 133.6 | -1.20 | 3.75 | 5.8 | 344 | 84 / 200 | 44 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 600 rigid | no | 1.25 | 0.4 | 138.5 | -1.70 | 3.88 | 5.2 | 354 | 92 / 200 | 29 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 600 rigid | no | 1.25 | 0.4 | 141.0 | -1.94 | 3.99 | 5.0 | 461 | 92 / 200 | 29 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 1000 rigid | no | 1.25 | 0.4 | 136.1 | -2.15 | 3.97 | 4.8 | 383 | 93 / 200 | 20 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 1000 rigid | no | 1.25 | 0.4 | 138.7 | -2.34 | 4.08 | 4.5 | 450 | 93 / 200 | 20 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 106.6 | 3.50 | 3.34 | 7.9 | 220 | 66 / 200 | 37 | - |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 110.5 | 3.31 | 3.39 | 8.2 | 230 | 64 / 200 | 37 | - |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 119.1 | 2.59 | 3.66 | 8.4 | 257 | 73 / 200 | 20 | - |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 124.2 | 2.33 | 3.73 | 8.3 | 268 | 73 / 200 | 20 | - |
| bc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 124.1 | 1.72 | 3.77 | 8.4 | 281 | 78 / 200 | 13 | - |
| bc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 129.2 | 1.48 | 3.86 | 8.4 | 294 | 78 / 200 | 13 | - |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 300 rigid | no | 1.5 | 0.4 | 135.9 | -1.49 | 3.93 | 5.4 | 330 | 82 / 200 | 47 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 300 rigid | no | 1.25 | 0.4 | 137.8 | -1.76 | 4.04 | 5.2 | 395 | 80 / 200 | 47 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 600 rigid | no | 1.25 | 0.4 | 147.6 | -2.42 | 4.25 | 4.5 | 396 | 89 / 200 | 30 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 600 rigid | no | 1.25 | 0.4 | 151.0 | -2.67 | 4.36 | 4.3 | 532 | 89 / 200 | 30 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 1000 rigid | no | 1.25 | 0.4 | 146.0 | -2.97 | 4.46 | 4.0 | 448 | 91 / 200 | 22 | lift-off |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 1000 rigid | no | 1 | 0.4 | 149.6 | -3.20 | 4.57 | 3.7 | 557 | 90 / 200 | 22 | lift-off |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 115.0 | 3.49 | 3.51 | 8.7 | 247 | 63 / 200 | 40 | - |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 300 enveloping | **yes** | 2 | 0.4 | 118.8 | 3.27 | 3.56 | 8.8 | 256 | 62 / 200 | 40 | - |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 129.7 | 2.17 | 3.90 | 8.8 | 286 | 72 / 200 | 23 | - |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 600 enveloping | **yes** | 2 | 0.4 | 134.6 | 1.88 | 3.97 | 8.8 | 297 | 71 / 200 | 23 | - |
| bc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 134.5 | 1.16 | 4.08 | 8.1 | 318 | 76 / 200 | 15 | - |
| bc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 1000 enveloping | **yes** | 2 | 0.4 | 138.9 | 0.89 | 4.16 | 7.9 | 331 | 76 / 200 | 15 | - |
| abc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 93.7 | 1.90 | 2.86 | 8.8 | 195 | 92 / 200 | 81 | - |
| abc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 97.1 | 1.60 | 2.93 | 8.6 | 206 | 91 / 200 | 81 | - |
| abc0.33 | 9 | 1 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 73.1 | 4.66 | 2.54 | 10.1 | 133 | 87 / 200 | 62 | - |
| abc0.33 | 8 | 1 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 74.4 | 4.38 | 2.55 | 10.1 | 136 | 85 / 200 | 61 | - |
| abc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 99.9 | 1.44 | 3.08 | 8.4 | 221 | 87 / 200 | 83 | - |
| abc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 102.8 | 1.13 | 3.15 | 8.1 | 245 | 87 / 200 | 84 | - |
| abc0.33 | 9 | 1 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 78.1 | 4.97 | 2.65 | 10.6 | 147 | 74 / 200 | 61 | - |
| abc0.33 | 8 | 1 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 79.9 | 4.68 | 2.68 | 10.6 | 152 | 72 / 200 | 62 | - |
| abc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 106.4 | 1.05 | 3.17 | 8.0 | 226 | 82 / 200 | 78 | - |
| abc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 109.0 | 0.75 | 3.22 | 7.8 | 238 | 82 / 200 | 79 | - |
| abc0.33 | 9 | 1.25 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 79.7 | 4.72 | 2.71 | 9.8 | 148 | 56 / 200 | 64 | - |
| abc0.33 | 8 | 1.25 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 82.2 | 4.42 | 2.75 | 9.8 | 154 | 56 / 200 | 64 | - |
| abc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 110.8 | 0.56 | 3.31 | 7.5 | 249 | 78 / 200 | 81 | - |
| abc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 150 rigid | **yes** | 2 | 0.4 | 113.1 | 0.24 | 3.41 | 7.3 | 275 | 78 / 200 | 83 | - |
| abc0.33 | 9 | 1.25 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 84.7 | 4.65 | 2.82 | 10.3 | 163 | 54 / 200 | 65 | - |
| abc0.33 | 8 | 1.25 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 87.2 | 4.37 | 2.86 | 10.3 | 169 | 54 / 200 | 66 | - |
| abc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 150 rigid | no | 1.75 | 0.4 | 117.3 | -0.05 | 3.43 | 6.6 | 256 | 78 / 200 | 76 | lift-off |
| abc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 150 rigid | no | 1.75 | 0.4 | 120.3 | -0.38 | 3.49 | 6.4 | 272 | 78 / 200 | 78 | lift-off |
| abc0.33 | 9 | 1.5 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 87.8 | 3.90 | 2.93 | 9.0 | 166 | 54 / 200 | 67 | - |
| abc0.33 | 8 | 1.5 Hz, 0.2, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 90.0 | 3.60 | 2.95 | 8.4 | 173 | 53 / 200 | 66 | - |
| abc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 150 rigid | no | 1.75 | 0.4 | 120.1 | -0.43 | 3.55 | 6.3 | 276 | 72 / 200 | 80 | lift-off |
| abc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 150 rigid | no | 1.75 | 0.4 | 122.3 | -0.73 | 3.65 | 6.2 | 305 | 72 / 200 | 81 | lift-off |
| abc0.33 | 9 | 1.5 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 91.7 | 3.92 | 3.00 | 9.4 | 179 | 50 / 200 | 69 | - |
| abc0.33 | 8 | 1.5 Hz, 0.3, reb/comp 1:3 | 150 enveloping | **yes** | 2 | 0.4 | 94.2 | 3.65 | 3.04 | 9.0 | 186 | 49 / 200 | 70 | - |
<!-- /table:r1 -->

<!-- table:r2 -->
| slows to | speed that holds m/s | accel / brake | 20/km | 60/km | 100/km | 150/km | 200/km |
|---|---|---|---|---|---|---|---|
| suspension as is (worst tyre, rigid) | 0.75 | envelope accel_travel 1.0 m/s^2 both ways | 1.64 | 1.20 | 0.95 | 0.78 | 0.75 |
| suspension as is (worst tyre, rigid) | 0.75 | start <= 0.3 m/s^2 (367, soft ground), brake 1.0 | 1.59 | 1.13 | 0.89 | 0.77 | 0.75 |
| suspension as is (worst tyre, enveloping) | 1.25 | envelope accel_travel 1.0 m/s^2 both ways | 1.85 | 1.61 | 1.43 | 1.27 | 1.25 |
| suspension as is (worst tyre, enveloping) | 1.25 | start <= 0.3 m/s^2 (367, soft ground), brake 1.0 | 1.83 | 1.56 | 1.37 | 1.26 | 1.25 |
| R1's best: (a)+(c): soil tyre, softer spring, 1 Hz, 0.2, rigid wheel | 2 | envelope accel_travel 1.0 m/s^2 both ways | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| R1's best: (a)+(c): soil tyre, softer spring, 1 Hz, 0.2, rigid wheel | 2 | start <= 0.3 m/s^2 (367, soft ground), brake 1.0 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
<!-- /table:r2 -->

<!-- table:r2notes -->
- pothole densities: Uganda MoWT 20-60 / 60-100 / > 100 a km (occasional / moderate / frequent, either wheelpath, pub); TM 5-626's worked sample unit gives 149 a km on the rover's tracks (der)
- sensor: Livox Mid-360 (pub: range 40 m at 10 % reflectivity, precision <= 2 cm 1 sigma, angular < 0.15 deg, 10 Hz, 360 x 59 deg, 265 g, 6.5 W); + 0.5 kg mount (ours)
- sight needed to slow from 2.0 to 0.25 m/s at 1.0 m/s^2: 3.47 m (der: 0.5 s latency at 2.0 + braking + 0.5 m); at it from 0.70 m the ground is seen at 11.4 deg; height error from range 4.0 mm and from angle 9 mm (1 sigma, der): it resolves the 30-40 mm depth that 2.0 m/s holds on 300-1,000 kN/m tyres (365) at 3 sigma
- mean speed cannot reach 2.0 m/s by slowing alone: top speed is 2.0 (envelope speed_travel), so any pothole that needs a slow-down lowers the mean below it
<!-- /table:r2notes -->

<!-- table:r3 -->
- R3: (a)+(c): soil tyre, softer spring, 1 Hz, 0.2, rigid wheel: 2.0 m/s holds on 365's design profile for both bays and tyres 150 kN/m; mass added 0.0 kg; tube 96.7 MPa, wheel min 0.76 kN, travel 89.9 mm
- the same with a rigid wheel: holds
- least-mass means that holds with a rigid wheel: (a)+(c): soil tyre, softer spring, 1 Hz, 0.2, 0.0 kg
- 1 Hz, tyre 150 kN/m: spring 25.2 kN/m a corner; gas 0.563 l at static load + half stroke (inside the 0.75 l HYDAC SBO210-0.75); roll stiffness 26.1 kN m/rad, 1.70 x gravity's overturning; lean on a 5 % cross slope 4.09 deg, 34 mm of strut travel until levelled
- 2 Hz, tyre 300 kN/m: spring 101.0 kN/m a corner; gas 0.235 l at static load + half stroke (inside the 0.75 l HYDAC SBO210-0.75); roll stiffness 91.4 kN m/rad, 5.95 x gravity's overturning; lean on a 5 % cross slope 0.58 deg, 4 mm of strut travel until levelled
- sensitivity, the lean on a 5 % cross slope added to the travel (no level control between): least mass that still holds with a rigid wheel: (a)+(b)+(c): soil tyre, rebound/compression 1:3, softer spring, 1.25 Hz, 0.2, 0.4 kg; travel 97.1 of 100 mm, wheel min 0.75 kN, tube 109.0 MPa
<!-- /table:r3 -->

<!-- table:tight -->
| three tightest margins: (a)+(c): soil tyre, softer spring, 1 Hz, 0.2, rigid wheel | margin of its limit |
|---|---|
| travel 89.9 of 100 mm half-stroke | +10 % |
| wheel min 0.76 kN (static 6.94, lift-off at 0) | +11 % |
| tyre deflection 81 of 127 mm (rim, ours) | +36 % |
<!-- /table:tight -->

<!-- table:r4 -->
| wheel | tyre kN/m | bay | pothole 100 mm one track, to 2.0 m/s: extension mm | compression mm | class D upper at 2.0: extension mm | compression mm | travel field mm / half-stroke |
|---|---|---|---|---|---|---|---|
| rigid | 150 | 9 | 84.2 | 73.8 | 87.9 | 89.9 | 89.9 / 100 |
| rigid | 150 | 8 | 82.6 | 70.4 | 85.5 | 85.8 | 85.8 / 100 |
| enveloping | 150 | 9 | 60.9 | 58.8 | 84.4 | 86.9 | 86.9 / 100 |
| enveloping | 150 | 8 | 59.4 | 56.1 | 81.1 | 82.7 | 82.7 / 100 |
<!-- /table:r4 -->

<!-- table:checks -->
- coupled loop at ratio 1 vs 365's newmark on the 100 mm pothole at 2.0 m/s: largest difference in any coordinate 0.0e+00 (365's respond: tube 146.0 MPa, wheel min -5.10 kN)
- asymmetric 1:3, dt 1.0 -> 0.5 ms: tube 151.4 -> 151.5 MPa, wheel min -3.64 -> -3.72 kN, travel 67.9 -> 67.9 mm
<!-- /table:checks -->
