# Wind on the carried bay: force, roll and gusts near the ground (task 437)

A desk study. It replaces 415's own wind guesses (row W1 of `docs/field-placement-fault-causes/`, branch
`org/415-find-what-makes-placing-a`, eb5730b: normal-force coefficient Cn 0.3-1.0, centre of pressure at the
quarter chord, gust taken down to 1.8 m by the log law, quasi-static) with published coefficients, a named
gust model and a dynamic check. `wind.py` (standard library) holds every figure:

    python3 -I docs/field-placement-wind-loads/wind.py --check   # prints R1-R4's tables, exits 0 when the headline figures below still hold

The bay: 10,616 x 2,382 mm, 410 kg, glass up, flat, its plane 1.8 m above ground (1.5-2.5 m), gripped at
`hold_3`/`hold_7` (3.02 m overhangs) over the rover's body (5.20 x 1.40 x 0.70 m, 0.20 m clearance). Ratios
that place it against the published cases: height over chord h/c **0.76** (0.63-1.05); length over chord
**4.46**; isolated (no rows up- or downwind); blockage under it (body and masts over the open section below the
bay) **φ ≈ 0.23** with wind across, **0.30** with wind along; tube, rails and frames reach about 0.2 m below the glass.

Sign: Cn positive pushes the bay down onto the cradles, negative lifts it. Every Cn here multiplies the
**peak** (gust) dynamic pressure at the bay's height, as 415's did, so they compare one to one.

## Headline

| Figure | 415 | This study |
|---|---|---|
| Cn, flat, wind across (down / up) | 0.3-1.0, either sign (ours) | **+0.20…+0.65 / −0.50…−0.85** (EN 1991-1-4, ASCE 7, quasi-steady check) |
| Cn, ±5° tilt, wind across | (none) | **+0.40…+0.85 / −0.70…−0.95** |
| Cn, wind along the bay | (none) | overall ±0.35…0.65; **windward overhang 0.61-0.92, leeward overhang 0.26-0.51** |
| Centre of pressure off the tube's axis (wind across) | 0.25 c (quarter chord, ours) | **0.10-0.25 c; roll moment up to 0.35 c x normal force with the tube and rails below** |
| Gust at 1.8 m / gust at 10 m | 0.705 (log law applied to the gust) | **0.781** (EN 1991-1-4 peak of the log-law mean: dynamic pressure x 1.23) |
| Turbulence at 1.8 m | (none) | Iu 0.244, Iw 0.12; Kaimal spectrum, Lu 10-31 m; coherence over 10.6 m 0.15 even at 0.05 Hz |
| Dynamic factor | 1 (quasi-static) | **≤ 1.06** (buffeting, EN Annex B); galloping and vortex shedding below onset |
| Gust (10 m) at which the bare joint's ±0.5 mm is lost | 5.3-9.7 m/s | **5.3-7.1 m/s flat, wind across; 5.0-6.0 tilted 5°; 5.1-6.4 wind along, joint end upwind; 6.8-9.8 joint end downwind** |
| Gust at which the tightest cradle margin (Z6, 4 N) is lost | (not given) | **1.0-2.2 m/s**: any breeze (static headroom 989 N: 15.3-35.3 m/s) |

## R1 Force and moment coefficients

### Sources and how far each is from our case

| # | Source (link) | Where | Test condition | h/c, gap, layout, blockage vs ours (0.76, isolated, φ 0.23-0.30) | Used for |
|---|---|---|---|---|---|
| S1 | EN 1991-1-4:2005, [copy](https://structuraldynamics.ulb.be/DOS/en.1991.1.4.2005.pdf) | Table 7.6 (monopitch canopies), §7.3(6) and Fig. 7.16 (centre of force at d/4 from the windward edge), Fig. 7.23 (cf,0 of rectangular sections), Table 7.10 (friction) | canopy roofs in boundary-layer flow (from Gumley's tests); cf on the peak velocity pressure qp; φ = 0 empty, φ = 1 blocked at the downwind eaves | isolated like ours; covers our tilts 0° and 5°; blockage enters through φ, but ours is centred, not at the downwind eaves (linear interpolation is ours) | Cn up/down at 0° and 5°, centre of pressure, edge drag, friction |
| S2 | ASCE 7-16 / 7-22, [standard](https://ascelibrary.org/doi/book/10.1061/9780784415788) | Fig. 27.3-4 (open buildings, monoslope free roofs, θ 0° and 7.5°, CNW/CNL, clear and obstructed flow), Fig. 27.3-7 (wind parallel to the ridge, zones 0-h, h-2h, > 2h), G = 0.85 | free roofs, 3-s gust q at h, valid for 0.25 ≤ h/L ≤ 1.0; "obstructed" = more than 50 % blocked below | wind across: h/L 0.76, inside; wind along: h/L 0.17, **outside** (used as the only zone data found); ours is between clear and obstructed | Cn at 0° and 5° (interpolated to 7.5°), centre of pressure from the two halves, Cn along with its zones |
| S3 | Zaracho, *Wind loading and aeroelastic response of flat plates: application to solar trackers*, PhD thesis, James Cook University, 2025, [pdf](https://researchonline.jcu.edu.au/89345/7/JCU_89345_Zaracho_2025_thesis.pdf) | p. 14 (PDF 43-44): ESDU 70015 C_FN ≈ 2πα and centre of pressure at b/4 for α < 10°, Fig. 2.2; Chen and Fang 1996 St 0.16. p. 78-81, Figs. 4.1-4.3: at α = 0° the mean moment ≈ 0, peaks largest with wind normal (θ 0°/180°), smallest at 90°. p. 88, **Table 4.1**: mean CM at 0° = 0.05 (Taylor and Browne 2020), 0.09 (Cárdenas-Rondón 2023), 0.085 (Zang 2023), 0.01 (rigid and aeroelastic models) | 1/20 tracker models, torque tube at 2 m full scale, chord b 4 m, l/b 4-8, single row and three rows, open terrain to AS/NZS 1170.2, Lu 56 m | h/b 0.5 vs ours 0.76; isolated row like ours; no body below | centre of pressure (mean moment small at 0°), direction dependence, R3 |
| S4 | Chowdhury, Sauder, Banks, *Effect of solar panel support structure on the wind loading of HSATs*, CPP 2022, [pdf](https://cppwind.com/wp-content/uploads/2022/03/Effect-of-Solar-Panel-Support-Structure-on-the-Wind-Loading-of-Horizontal-Single-Axis-Trackers-Chowdhury-Sauder-Banks-2022.pdf) | p. 6-7, **Fig. 9**: at 0° tilt the torque tube raises the peak wing moment by **40 %** (perimeter row, wind normal), the dual rail by 85 %; Fig. 13: post normal force less affected | 1:40 tracker array, chord 2.4 m (ours 2.382), mid-chord height 0.55 c, GCR 0.35, first windward row | chord equal to ours; h/c 0.55 vs 0.76; an array, but its first row is the nearest to an isolated bay; our tube and rails sit below like theirs | x 1.4 on the roll moment at the upper end |
| S5 | Quasi-steady check (**ours**, from S3's ESDU slope, Prandtl's finite-span factor AR/(AR+2), S7's σw = 0.5 σu) | `wind.py` R1 | peak Cn = dCn/dα · 3.5 · Iw / (1 + 7 Iu) | the bay as a thin plate in the gusts' vertical component | 0.68 (finite span) to 0.99 (2-D) wind across; 0.10 wind along: brackets S1-S2's uplift |
| — | SEAOC PV2-2017; ASCE 7-22 §29.4.5 (ground-mounted fixed-tilt, Figs. 29.4-10/-11, per S3 p. 49-50); AS/NZS 1170.2:2021 App. B.6 | — | PV2 is for arrays on low-slope **roofs**; §29.4.5 and B.6 are for arrays of rows | not read (paywalled); arrays, not a single bay; PV2 does not apply | not used |

Figures from S1 and S2 were taken as the tables are widely reproduced; the copies linked were not readable
from this machine, so the 0° and 5° rows are as quoted in `wind.py` (EN 30° row and the d/4 default checked
against two secondary reproductions). A reader with the standards should confirm them before 426 relies on them.

### What each source gives at our conditions (`wind.py` R1)

| Quantity | EN 1991-1-4 (φ 0.23 across / 0.30 along) | ASCE 7 (G 0.85) | Wind tunnel (S3, S4) | Quasi-steady (ours) |
|---|---|---|---|---|
| Cn 0°, across | +0.2 / −0.5 (φ 0) to −0.68 | +0.64 (clear, A), −0.51 (clear, B), −0.72 (obstructed) | mean ≈ 0 at 0°; peaks largest with wind normal | ±0.68 (2-D: 0.99) |
| Cn 5°, across | +0.4 / −0.7 (φ 0) to −0.86 | −0.24…−0.57 clear, −0.95 obstructed (between 0° and 7.5°) | lowest galloping onset at 5-20° | — |
| Cn along | one envelope for all directions | overall 0.37 (clear) - 0.64 (obstructed); windward 3.02 m 0.61-0.92, leeward 0.26-0.51; centre 4.15-4.54 m from the windward end: windward cradle takes 0.67-0.75 | smallest at θ = 90° | 0.10 |
| Centre of pressure, across | d/4 from the windward edge = 0.25 c off the axis | +0.21 c (B clear), +0.15 c (A clear), +0.07 c / −0.10 c (obstructed) | mean CM 0.01-0.09 at 0° (Table 4.1); +40 % peak moment with a tube below (S4) | 0.25 c (ESDU) |
| Edge drag | cf,0 0.9 (d/b ≥ 5) on 10.6 x 0.2 m; friction 0.01-0.02 on both faces | — | — | 415: 2.0 (ours) |

### Adopted ranges (replace 415's Cn 0.3-1.0 and quarter-chord centre)

| Row | Posture | Adopted | Basis |
|---|---|---|---|
| Cn down | 0°, wind across | +0.20 … +0.65 | EN Table 7.6 (+0.2); ASCE Fig. 27.3-4 clear A (+0.64) |
| Cn up | 0°, wind across | −0.50 … −0.85 | EN Table 7.6 (−0.5 at φ 0, −0.68 at ours); ASCE clear B −0.51, obstructed −0.72; ours: upper end raised to 0.85 between the finite-span (0.68) and 2-D (0.99) quasi-steady check |
| Cn down | ±5°, wind across | +0.40 … +0.85 | EN Table 7.6 (+0.4); **ours** above it: 0°'s +0.65 x EN's 5°/0° uplift ratio 1.27 |
| Cn up | ±5°, wind across | −0.70 … −0.95 | EN Table 7.6 (−0.7 at φ 0, −0.86 at ours); ASCE obstructed interpolated −0.95 |
| Cn overall | 0°, wind along | ±0.35 … ±0.65 | ASCE Fig. 27.3-7 (0.37 clear, 0.64 obstructed; h/L out of range) |
| Cn on the overhang | 0°, wind along | windward 0.61 … 0.92; leeward 0.26 … 0.51 | ASCE Fig. 27.3-7 zones x G |
| Cn | 0°, wind at 45° | envelope of across and along | **ours** (no code value; S3: response at oblique θ within ±40° of normal resembles normal wind) |
| Centre of pressure | wind across | 0.10 … 0.25 c off the tube's axis, either side (roll moment up to 0.35 c x normal force) | EN §7.3(6) d/4; ASCE halves 0.07-0.21 c; ESDU b/4; S3 Table 4.1; S4 Fig. 9 (x 1.4) |
| Drag, wind across | — | q x (0.9 x 2.12 m² + 0.01-0.02 x 50.6 m²) = q x 2.42-2.92 m² | EN Fig. 7.23, Table 7.10; edge depth 0.2 m ours (415) |
| Drag, wind along | — | q x (0.9 x 0.48 m² + 0.01-0.02 x 50.6 m²) = q x 0.94-1.44 m² | same |
| Size factor (net / overhang) | all | 0.81-0.88 / 0.87-0.92 | EN 1991-1-4 (6.2), (B.3) with L 10-31 m (R2) |

## R2 The gust at 1.5-2.5 m

Model: **EN 1991-1-4 §4.3-4.5** (log-law mean, z0 0.03 as 356 and 415; Iv(z) = 1/ln(z/z0); peak dynamic pressure
qp = (1 + 7 Iv) qm, eq. (4.8), a peak factor of 3.5 on a 10-min mean, comparable to a 1-3 s gust) with
**Annex B** for the spectrum (eq. B.2, the Kaimal form S_L = 6.8 fL/(1 + 10.2 fL)^5/3, L(z) = 300 (z/200)^(0.67+0.05 ln z0),
held at zmin 2 m) and **IEC 61400-1 ed. 3, Annex B** ([TurbSim guide, NREL/TP-500-46198, §B, Table/eqs. for the IEC Kaimal model](https://www.nrel.gov/docs/fy09osti/46198.pdf))
for the near-ground length scales and coherence: Lu = 8.1 Λ1, Λ1 = 0.7 z (so 8.5-14.2 m at 1.5-2.5 m),
σv = 0.8 σu, σw = 0.5 σu, Coh(r, f) = exp(−12 √((f r/U)² + (0.12 r/Lc)²)), Lc = 8.1 Λ1. Kaimal et al. 1972
([QJRMS 98:563](https://doi.org/10.1002/qj.49709841707)) is the surface-layer origin of both forms. Taking IEC's
scaling below 30 m and EN's below its zmin is ours.

| z | Iu | peak/mean | gust(z)/gust(10 m) | 415 used | EN with zmin 2 m | L EN / IEC |
|---|---|---|---|---|---|---|
| 1.5 m | 0.256 | 1.670 | 0.757 | 0.673 | 0.795 | 30.7 / 8.5 m |
| 1.8 m | 0.244 | 1.646 | **0.781** | 0.705 | 0.795 | 30.7 / 10.2 m |
| 2.5 m | 0.226 | 1.607 | 0.824 | 0.761 | 0.824 | 34.3 / 14.2 m |

- 415 took the 10 m gust down by the mean's log law; near the ground the gust falls less than the mean because
  turbulence rises (Iu 0.172 at 10 m, 0.244 at 1.8 m). The peak pressure on the bay is **1.23 x** 415's.
- The site record (356; hour's 3-s gust at 10 m, ERA5 or METAR) translates to 1.8 m as: 8 / 10 / 12 / 15 m/s →
  peak 6.25 / 7.81 / 9.38 / 11.72 m/s, mean 3.80 / 4.75 / 5.70 / 7.12 m/s, σw 0.46-0.87 m/s.
- Coherence along the bay (12 m/s gust): 0.39 over 5.3 m and 0.15 over 10.6 m at 0.05 Hz, about 0 above 0.5 Hz.
  For a load following u, the net force's spread is 0.61 of a coherent one and the difference between the two
  halves (the bay's twist in pitch, loading one overhang more) is 0.38 of it: one overhang can see its full local
  peak while the other does not, so the end displacement below uses the overhang's own size factor (0.87-0.92),
  not the whole bay's (0.81-0.88).
- The normal force on a flat plate follows the vertical gusts w (σw = 0.5 σu, Lw ≈ 0.66 Λ1 = 0.8 m at 1.8 m): smaller
  eddies than the bay, which is why the quasi-steady 2-D estimate (0.99) overstates and the codes' 0.5-0.85 hold.

## R3 Dynamic response

| Effect | Published onset | Ours | Matters? |
|---|---|---|---|
| Torsional galloping / flutter (rotation about the tube) | S3: U_red = Ū_h/(f0 b) at onset **3.1-6.7** at 5-20° (Tables 3.2, 4.2: models I-b, I-c, ζ 0.15-0.28, p. 71 and 92); lowest at 5-20°, higher at 0° but "not exempt" (p. 92-93); within θ 0° ± 40° (p. 95, Fig. 4.11); stability criterion **U_red ≤ 4** (p. 127) | mode 1.27 Hz (across sway/roll, lib), b 2.382 m, ζ 0.031: U_red **1.26 / 1.57 / 1.88 / 2.35** at 8 / 10 / 12 / 15 m/s gusts; 3.1 reached at a 19.8 m/s gust, 4 at 25.5 m/s; the rover rolls over at 17.5-20.3 (lib) | **No** inside the working range; our damping is lower than S3's models, which lowers onset (not quantified by S3); flat 0° is the safer tilt |
| Vortex shedding | Chen and Fang 1996 via S3 p. 14: St = f b/U = 0.16 on the chord (5-90°; Re-sensitive below 5°); Strobel and Banks 2014 via S3 p. 143: shedding excites rows behind, "does not cause significant excitation on the first row" | 1.27 Hz needs Ū_h 18.9 m/s (a 39.8 m/s gust); bounce 3.94 Hz far higher | **No** |
| Buffeting | EN 1991-1-4 (6.3), Annex B: cd with the resonant part R² | 1.27 Hz ζ 0.031: cd 0.96-1.06; bounce 3.94 Hz: 0.94-1.01; bay bending 6.40 Hz ζ 0.012: 0.95-1.02 (8-15 m/s gusts, both length scales) | **Small: x 1.06 at most**, applied to R4 |

The dominant effect is quasi-static: the gust's peak pressure at 1.8 m and its coefficient. The 1.27 Hz mode
is low enough to follow the gusts (fL = 2-7), and the turbulence there carries little energy.

## R4 415's arithmetic with these ranges

Same beam as 415 (tube EI 4.18e5 N·m², 3.02 m overhang, grips rigid, uniform load on the overhang); peak q
at 1.8 m from R2, size factor and dynamic factor from R2-R3, coefficients from R1. Cradle force is the wind's
share on one cradle (wind along: the windward cradle takes 0.67-0.75). Output of `wind.py`:

```
== R4: 415's wind arithmetic with R1-R3's ranges (gust = 3-s gust at 10 m) ==
peak q at 1.8 m = 0.5 rho (gust x 0.781)^2; size factor net 0.81-0.88, overhang 0.87-0.92; dynamic x 1.059
  posture                 | gust | cradle + down N | cradle - up N  | end of overhang mm | roll N m
  0 deg, wind across      |    8 |    51 -   180   |   127 -   235  |  0.64 -  1.15      |   61 -  391
  0 deg, wind across      |   10 |    79 -   281   |   199 -   367  |  1.00 -  1.80      |   95 -  612
  0 deg, wind across      |   12 |   114 -   404   |   286 -   528  |  1.43 -  2.59      |  136 -  881
  +/-5 deg, wind across   |    8 |   102 -   235   |   178 -   262  |  0.89 -  1.29      |   85 -  438
  +/-5 deg, wind across   |   10 |   159 -   367   |   278 -   410  |  1.40 -  2.01      |  132 -  684
  +/-5 deg, wind across   |   12 |   229 -   528   |   400 -   590  |  2.01 -  2.90      |  191 -  984
  0 deg, wind along       |    8 |   119 -   269   |   119 -   269  |  0.78 -  1.25      |    0 -    0
  0 deg, wind along       |   10 |   186 -   421   |   186 -   421  |  1.22 -  1.95      |    0 -    0
  0 deg, wind along       |   12 |   268 -   606   |   268 -   606  |  1.75 -  2.81      |    0 -    0
  0 deg, wind at 45 deg   |    8 |   119 -   269   |   127 -   269  |  0.78 -  1.25      |   61 -  391
  0 deg, wind at 45 deg   |   10 |   186 -   421   |   199 -   421  |  1.22 -  1.95      |   95 -  612
  0 deg, wind at 45 deg   |   12 |   268 -   606   |   286 -   606  |  1.75 -  2.81      |  136 -  881
  415 (Cn 0.3-1.0, q at 0.705 x gust, no size factor), 8/10/12 m/s: cradle 72-241 / 113-377 / 163-543 N; end 0.34-1.13 / 0.53-1.76 / 0.76-2.54 mm

  gust (10 m) at which a limit is lost     | 0 deg across | +/-5 deg across | 0 deg along, end upwind | 0 deg along, end downwind | 415
  end moves +/-0.5 mm (bare joint)              |  7.1 -  5.3  |  6.0 -  5.0     |  6.4 -  5.1             |  9.8 -  6.8               | 9.7 - 5.3
  tightest cradle margin 4 N (Z6 2,996/3,000) |  2.2 -  1.2  |  1.6 -  1.0     |  1.5 -  1.0             | (same)                    | not given
  static headroom 989 N a cradle            | 35.3 - 18.8  | 25.0 - 16.4     | 23.0 - 15.3             | (same)                    | 29.6 - 16.2

  drag (q x area x coefficient), 12 m/s gust, per mast at the hand-over's 206/640/2,167 kN/m:
    wind across:  135- 163 N (415, wind across: 182 N), mast moves up to 0.40/0.13/0.04 mm
    wind along:   52-  80 N (415, wind across: 182 N), mast moves up to 0.20/0.06/0.02 mm

  posture ranking at a 12 m/s gust (largest end motion at the joint end, largest cradle down-force):
    height: loads scale 1.5 m x0.94 (EN with zmin: x1.00), 1.8 m x1.00 (EN with zmin: x1.00), 2.5 m x1.11 (EN with zmin: x1.07)
    flat 0 deg, wind along the bay, joint end downwind  : joint-end cradle down  132- 202 N, joint end 0.75-1.56 mm, capture lost at 9.8-6.8 m/s
    flat 0 deg, wind across                             : joint-end cradle down  114- 404 N, joint end 1.43-2.59 mm, capture lost at 7.1-5.3 m/s
    flat 0 deg, wind along the bay, joint end upwind    : joint-end cradle down  268- 606 N, joint end 1.75-2.81 mm, capture lost at 6.4-5.1 m/s
    tilted 5 deg, wind across                           : joint-end cradle down  229- 528 N, joint end 2.01-2.90 mm, capture lost at 6.0-5.0 m/s
    + mast and roll: the 1.27 Hz across mode stays below galloping onset to the roll-over gust in every posture (R3)
```

**Posture that takes the least wind: flat (0°), held low, with the wind along the bay and the joint end
downwind** — joint-end cradle 132-202 N and joint end 0.75-1.56 mm at a 12 m/s gust, capture lost at
6.8-9.8 m/s, no roll moment. Flat across the wind is next (404 N, 2.59 mm, 5.3-7.1 m/s); along with the joint end
upwind (606 N, 2.81 mm, 5.1-6.4 m/s) and 5° tilt (528 N, 2.90 mm, 5.0-6.0 m/s, the lowest galloping onsets) are worst.
Height buys little: 1.5 m takes 0.94 of 1.8 m's pressure (EN, holding Iv below 2 m: 1.00), 2.5 m 1.11. The
rover's heading is set by the row, and rows are built out from the drive both ways (program, 416), so with wind
along a row the joint end is downwind on one side of the drive and upwind on the other: the rover can work the
downwind side first. Tilt is the only free choice: keep the bay at 0°, not ±5°.

What changes from 415: the uplift coefficient's spread narrows (0.50-0.85 against 0.3-1.0), but the gust at
1.8 m is 11 % stronger, so the cradle forces stay close to 415's (114-404 N down, 286-528 N up at 12 m/s against
163-543 N) and **the bare joint's capture is lost from 5.3 m/s, as 415 said, but no later than 7.1 m/s flat
across the wind (415: 9.7)**. The tightest cradle margin (4 N) goes at any wind above 1-2 m/s; the 989 N static
headroom at 15.3-35.3 m/s. 8-12 m/s gusts (25.5 % of site hours) all exceed the joint's capture in every posture
except the best one's best case.

## R5 Rows for the fault count

`wind_rows.csv` holds R1-R2's adopted values in 415's `causes.csv` columns (id, cause, fails, phase, what, unit,
distribution, spread, basis, source, sim), ids W1a-W1g, for 426.

## Limits

- Coefficients are code envelopes and one wind-tunnel family, not a test of our bay over our rover. No source
  has a single plate above a vehicle; φ for a centred body and the along-wind zones (h/L 0.17) are extrapolations.
- The 1.27 Hz mode is the rover's sway-roll, not a pure rotation about the tube as in S3's models; using S3's
  reduced speed for it is ours.
- The beam arithmetic is 415's (grips rigid, overhang only). The masts' sway under drag is printed (≤ 0.40 mm at
  the softest 206 kN/m) but not added to the end's motion.
