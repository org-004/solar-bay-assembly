# The tracker's motion in wind and the rail's strap (task 522)

**The landed M12 strap holds.** Published tracker studies were brought to the basis of 508's
governing moment W6. W6 is the first row's mean C_M 0.11 applied at the 3 s gust's pressure: 712 N m
a rail. On that basis they put the stowed first row's peak moment at **1.66 x W6 (chosen)**. That
is 1,179 N m against the strap's 1,465 N m floor hold (μ 0.20, torque −10 %): **B3 margin 1.24**.
The table's highest credible figure is **1.80** (1,280 N m), where the margin is **1.15**. The
factor of 2 in `hold.py`'s B3 sits 1.11 x above the highest credible figure, so B3's 1.03 is
conservative. No change to the strap is needed, and R3 is not triggered.

This holds while the tracker does not gallop. A flat-stowed tracker above its critical speed has
no finite factor. Its maker's stow policy, damping and stiffness must keep that speed above the
41.0 m/s design gust, and the strap does not carry that case (R4).

`python3 -I docs/rover-cell-strap-dynamics/factor.py` prints every figure below. It reads the
strap, the hold and W6 from `docs/rover-cell-strap-hold/hold.py`. It exits 1 if B3 is under 1.0 at
the chosen factor. Nothing in `hold.py`, the design, the layouts or the count changes here.

## Why the published factors are not put on W6 as printed

Every tracker figure found is referenced to the **10-min mean** wind's pressure at the tube's
height. Chen 2026's β_z = (mean + G σ)/mean is one, and so are both of Zaracho's peak C_M. W6 already
applies its mean coefficient at the **3 s gust's** pressure: AS/NZS 1170.2 gives 45 x 0.91 =
41.0 m/s at z ≤ 3 m. A mean-referenced peak therefore goes onto W6's basis divided by G², where
G = V_3s / V_10min at the tube:

- G = (1 + 3.7 I_u) / 1.05. The 3.7 is AS/NZS 1170.2's g_v (Flay: max gust = mean + 3.7σ), and
  1.05 is Durst's hourly-to-10-min ratio.
- At AS/NZS TC2's I_u 0.20, G is 1.657 (G² 2.75). In Zaracho's tunnel, I_u 0.28 at 2 m gives G 1.939
  (G² 3.76).
- The least G at or below 10 m in open terrain is Durst's 1.43 (G² 2.04).

Putting Chen's 2.41 straight onto W6 counts the gust twice. It would give 1,716 N m and a margin of
0.85. Intent's worry rested on that double count ("1.85–2.41 runs past 2.06"), and it does not stand.

## R1: published dynamic figures for single-axis trackers in or near stow

Factor = peak moment a rail / W6 (712 N m). The "own" column uses the source's own turbulence, "code"
uses AS/NZS TC2's (I_u 0.20), and "floor" uses Durst's G 1.43. "Read" marks a figure read from a
plot, with its reading error.

| id | source | case (row, stow, wind, turbulence) | covers | published figure | own | code | floor |
|---|---|---|---|---|---|---|---|
| T1 | Chen et al. 2026, Appl. Sci. 16:4843, Eq. 5, Fig. 20 | 8 rows, R1 corner zone Q1 (first-row ends); tilts −60..60 enveloped; 1:30 rigid model + FE time history, ζ 3 %, f 1.2–2.2 Hz; ASCE cat. C; 10-min mean ω0 0.3 kPa | buffeting incl. resonance; no galloping (rigid loads) | β_z Q1 2.07–2.41, Q3 1.98–2.23, Q2 1.85–1.92 (Fig. 20, read ±0.02) | – (tunnel I_u at h not stated) | 0.88 | 1.18 |
| T2 | Chen et al. 2026, Fig. 7a (mean), Fig. 8a (RMS), read here | first row R1, −10..+5° (W6's own case), sectional strip, normal wind | buffeting, rigid (no motion) | local mean 0.11 (±0.005), RMS ≤ 0.060 (±0.003); peak, g 3.5: 0.320 on mean q | – | 1.06 | 1.61 (g 4.0, RMS 0.063) |
| T3 | Zaracho 2025, PhD thesis, James Cook Univ., Fig. 4.2a | isolated row (first-row exposure), 1:20 rigid, 0°, θ 0–180°, whole 14.4 m model; AS/NZS TC2 flow, I_u 0.28 at h 2 m; average of five 10-min peaks | buffeting, rigid | peak C_M 0.30–0.37 at θ 0–30°, **0.50 at θ 140°** (read ±0.02) | 1.21 | **1.66** | 2.22 (not credible, below) |
| T4 | Zaracho 2025, Fig. 4.3b, aeroelastic model I-c (l/b 8) | isolated row, 0°, θ 0–180°, below its U_cr, same flow | buffeting with the model's own motion | peak C_M 0.40 at θ 180°, 0.15–0.30 elsewhere (read ±0.02); mean ≈ 0 | 0.97 | 1.32 | 1.78 |
| T5 | Pfahl 2018 Table 1/7 (Peterka & Derickson 1992) x §1.3 (Vásquez-Arango 2015) | heliostat in stow, not a tracker | buffeting incl. resonance, general | peak c_MHy 0.20–0.22 on mean q (G 1.6) x ≈ 2 "on conventional structures" | 1.56 | 1.46 | 1.96 |
| T6 | Rohr, Bourke & Banks 2015, 14th ICWE (CPP, for NEXTracker) | isolated / edge trackers stowed flat; CFD + section model; ζ 3–15 % | torsional galloping | most unsheltered trackers stowed flat can gallop below 40 m/s (a 3 s gust at panel height); weakly sensitive to 3–15 % damping; avoided by stow policy, damping and stiffness | no finite factor | | |
| T7 | Enshaei, Chowdhury, Sauder & Banks 2023, ICWE16 (CPP) | first row, 0°, dozens of multi-row aeroelastic trackers, ζ < 30 % | low-tilt instability (cyclical torsional divergence) | explosive at U_cr: 30 → 60° peak to peak; U_cr = K √(GJ/S) / (L √ρ), taken as a gust | no finite factor | | |
| T8 | Souza et al. 2025, ISES SWC2025-0299 (Brametal HexaTracker, CPP tests) | 6-row aeroelastic, stow angle and damping varied | instability | lowest U_cr at 0°, still > 50 m/s; higher tilts > 70 m/s (tunnel limit) | maker's U_cr above 41.0 m/s | | |
| T9 | Martínez-García et al. 2021, Eng. Struct. 243:112682 (via Zaracho, Chen) | 1P tracker, aeroelastic stability diagram | instability | critical tilts near 20–30° and −20..−15°; DAF methods do not capture it | not read (paywalled) | | |
| T10 | Taylor & Browne 2020, JWEIA 197:104056 (via Zaracho §2) | multi-row array, pressure integration + buffeting | buffeting; self-excited forces | mean C_M 0.05 at 0° (hold.py W3); "self-excited forces … peak moments far exceeding" DAF methods | not read (paywalled) | | |

## R2: the chosen factor and B3

| figure | factor | moment (N m) | B3 margin (hold 1,465 floor) | holds? |
|---|---|---|---|---|
| hold.py's B3 today | 2.00 | 1,424 | 1.03 | yes |
| **chosen**: largest tracker-specific buffeting figure at the code's turbulence (T3, θ 140°) | **1.66** | 1,179 | **1.24** | **yes** |
| **highest credible**: T3 at its upper reading 0.52 and I_u 0.19 | **1.80** | 1,280 | **1.15** | **yes** |
| T2 upper (g 4.0, RMS 0.063, Durst floor) | 1.61 | 1,146 | 1.28 | yes |
| T1 upper (β_z 2.41, Durst floor) | 1.18 | 840 | 1.75 | yes |
| bound, not credible: T3 at Durst's 10 m gust factor | 2.22 | 1,581 | 0.93 | no |
| bound, not credible: Chen's 2.41 on W6 as printed (counts the gust twice) | 2.41 | 1,716 | 0.85 | no |

Reasoning behind the chosen factor:

- **The case.** W6 is the first row at −10..+5°, the governing stow. T2 covers that very case from
  sectional taps, about a rail's width: 1.06 at the code's turbulence. T3 and T4 are 0° tilt in an
  isolated row, which is the first row's exposure, from all wind directions. They are larger
  because the oblique and reversed winds (θ 140–180°) raise the peak.
- **Why T3 is chosen.** It is the largest figure at our site's turbulence, and the owner wants
  "bulletproof".
- **The tracker's motion.** It adds nothing at 0° below the critical speed: T4's aeroelastic peaks
  are at or below T3's rigid peaks. Chen's β_z, which includes resonance at 3 % damping, sits below
  his own rigid local peak/mean (2.41 against 2.9).
- **The upper end.** The highest credible figure takes each tracker row at its plot's upper reading
  and the least gust factor consistent with its flow.
- **The 10 m floor is not credible for T3 and T4.** Their peaks were measured in 28 % turbulence.
  Pairing them with a gust factor for about 17 % turbulence gives a gustier flow's peaks to a
  smoother wind.
- **What lowers the figures.** Zaracho's moment is integrated over a 14.4 m model, which lowers its
  peak below a single rail's. T2, the local strip, is the cross-check, and it gives the lower figure.

## R3: not triggered

At the chosen and highest credible factors B3 holds, at 1.24 and 1.15. The options 508 and 510
derived are not needed. If a later finding ever exceeded 2.06, the cheapest step is the torque. 84 →
90 N m, the QST50-90's top, adds 7 % hold (factor 2.20). It costs no second and no kilogram, but it
leaves the tool no margin at its top. Beyond that come 508's options at the existing hole.

## R4: galloping is the tracker's job, not the strap's

- **The makers.** Rohr 2015 (CPP, supported by NEXTracker) recommends that isolated and edge trackers
  not stow flat in high wind. Its fix is stow policy, damping and stiffness. Enshaei 2023 (CPP)
  gives U_cr from the tube's torsional rigidity and span. Array Technologies (PV Tech technical
  briefing, DuraTrack HZ v3) says flat stow invites galloping, which its passive mechanical release
  prevents row by row. Nextracker's US 12,665,540 B2 puts dampers on the end piers, raising the first
  mode from 0.73 to 1.25–1.42 Hz. Brametal publishes U_cr > 50 m/s at 0° (T8).
- **What the strap need not carry.** Above U_cr the motion grows without a bound set by the rail
  (T6, T7), and the tracker fails as a structure: torque tube, drive, modules. **The strap need not
  carry torsional galloping.** The tracker it goes onto must have a maker's U_cr above the 41.0 m/s
  design gust in its stow (sources T6–T8).
- **A short bound all the same.** The bound is the module's inertia (32.4 kg, 15.3 kg m² a rail)
  at ±30° plus the aerodynamic moment at C_M 0.15 (hold.py's B1).

  | frequency | in quadrature | margin | summed | margin |
  |---|---|---|---|---|
  | 0.73 Hz | 986 N m | 1.49 | 1,140 N m | 1.29 |
  | 1.00 Hz | 1,021 N m | 1.43 | 1,288 N m | 1.14 |
  | 1.42 Hz | 1,162 N m | 1.26 | 1,610 N m | 0.91 |

  So the strap likely outlasts a galloping tracker. That is indicative, not a design case.

## R5: the test that would settle the factor for our rail

- **The wind tunnel test.** A multi-row aeroelastic test at 1:20–1:30 of the tracker the bays go onto,
  scaled for its tube's GJ and span (Enshaei 2023), in AS/NZS TC2 flow.
- **What to measure.** The first row at 0° and −10..+5°, θ 0–180°. Pressure taps or a moment balance
  on one rail-width strip, giving the local peak moment directly. Also measure U_cr at the chosen
  stow.
- **The bench test.** A cheaper complement to the tunnel. Torque a tube-rail-strap specimen at 1–2 Hz
  and ±1,465 N m to find the strap's slip under cyclic load. It can share the owner's μ-on-galvanizing
  rig.
- **Price.** No source found gives a price for either test. TrinaTracker's tests were run by CPP and
  RWDI (pv Europe), and quotes would come from such firms (not contacted).

## What was searched

Chen 2026 (full text), Zaracho 2025 thesis (full text), Rohr 2015 (full text), Enshaei 2023 (full
text), Souza 2025, Frontini et al. (INVENTO 2024 abstract), the Array Technologies briefing,
Nextracker's patent US 12,665,540, the TrinaTracker CPP/RWDI note, the Sandia PVPMC 2024 stow deck,
and searches for DAF values from CPP, RWDI and Nextracker. These were not readable: Taylor & Browne
2020, Browne et al. 2020 (JWEIA 205:104294), Taylor, Feero & Browne 2024 (JWEIA 244:105626) and
Martínez-García 2021 (paywalled), and Nextracker's "Designing for the Wind" (page down).
