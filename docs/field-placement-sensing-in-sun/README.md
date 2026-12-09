# Can the field rover's joint sensors see in direct sun? (task 439)

A desk study from makers' data: the light at which each field sensor is *shown* working (R1), the light
each look sees at the joint by sun angle and hour (R2), the cheapest fix shown to work for each look
that fails (R3), and rows for 426's fault count replacing 415's S1 and S2 (R4).
**Basis** of every figure: *published* (linked, with the page, section or footnote), *derived*
(computed in `sun.py` by the stated rule), *ours* (an estimate with its reason). A maker's ambient figure
counts only with its test condition; without one it is a *claim*; nothing at all is *none published*.

## Headline

| Look | Sensor (scene) | Shown working at | Bare joint by day | Verdict in direct sun | Fix adopted |
|---|---|---|---|---|---|
| P1 snapshot of the placed end | Zivid 2+ M60 | 1.5-3 klux | 3.4-20 klux in the bays' shade, 32-123 in sun | **does not** (nor in shade) | joint shroud + Mech-Eye PRO S |
| P3-P8 joint profiler | Gocator 2350 | none published | as above | **unknown** (maker: "highly sensitive to ambient light") | joint shroud |
| P3-P8 joint profiler (alt.) | Keyence LJ-X8400 | 10 klux (incandescent, white paper) | as above | **does not** (nor in shade above ~27° sun) | joint shroud |
| P3-P8 far saddle | Gocator 2380 | none published | carried bay's shade only | **unknown** | far-saddle shroud |

- **Sun is not a tail: on makers' published figures no field sensor is shown working at the joint on
  any daylight hour, shaded or not.** Even in the bays' shade the joint sees 3.4-20 klux (derived), above the
  Zivid's 3 klux at every hour of every reference day and above the LJ-X8400's 10 klux whenever the sun is above ~27°.
- **The joint is not reliably in the carried bay's shade.** It lies in the slot between the carried and the
  placed bays' module edges: whether a point of it is in direct sun turns on centimetres of where it sits
  (R2b): sun across the row reaches a point 5 cm beyond the carried edge at every elevation, sun along the
  row from the placed side reaches one 5 cm under it at 50-70°. Design case: direct sun, up to 123 klux on
  the tube's sun-facing face (derived).
- **Fix (adopted): a closed shroud at the joint and one at the far saddle (≤ 3 klux inside, ours), and
  a Mech-Eye PRO S in place of the Zivid** so that P1 still sees if the shroud leaks up to 80 klux.
  Seconds per bay 13.631 → **13.631-14.931** (gate 15.0; the shroud closing in the drive home costs 0, a
  separate close 1.0 s, ours; PRO S's 0.3-0.6 s capture +0-0.30 s); rover **2,445.1 → 2,475.7 kg** (gate 2,600).
- **The bought-sensor figure behind the seconds needs a correction**: the 0.30 s Zivid snapshot does not
  see outdoors; the bought P1 that is shown in sun (PRO S) captures in 0.3-0.6 s, and the shroud is a new
  step. Mass: the envelope's `sensors` 3.6 kg → 4.2 kg plus 30 kg of shrouds.
- **The bench test that settles what makers do not publish** (owner's spend): LJ-X8400, Gocator 2350 (3R
  and 3B), PRO S and Zivid 2+ M60 on a galvanised tube end with a swaged neck outdoors at 3, 10, 30, 80
  and 100 klux (lux meter at the target), bare and in a mock shroud; record line or point fill, centre
  error and misses per 1,000 frames, and the light inside the shroud with the rover's entry gaps open.

## Run it

    python3 -I docs/field-placement-sensing-in-sun/sun.py --check   # R2's tables, the hours and R3's fixes; < 1 s, stdlib only

## R1: what each maker shows

| Sensor | Ambient shown (condition) | Options that raise it | Range, rate | Mass, power, price | Source |
|---|---|---|---|---|---|
| **Zivid 2+ M60** (P1) | **1,500-3,000 lux**: "the upper limit that we use when testing", lux meter across the FOV at the imaging distance, maximum taken; "Direct sunlight (32,000-100,000+ lux) is not feasible for most cases; physical shading of the scene is required" | none for the 2+; the FAQ names only the Zivid 3's stronger projector for some outdoor use | focus 600 mm, 300-1,100 mm; 0.30 s with HDR on galvanised steel (210, the scene) | 1,000 g, IP65, 0-40 °C (brochure p. 8); 45 W (reseller); price not found | [FAQ, "Can Zivid cameras be used outdoors or under direct sunlight?"](https://support.zivid.com/en/latest/camera/support/faq.html); [Zivid 2+ brochure p. 8](https://www.zivid.com/hubfs/User%20guides%20and%20datasheets/Z2+%20Brochure.pdf); [Stemmer listing](https://www.stemmer-imaging.com/en/zivid-2plus-m60) |
| **LMI Gocator 2350** (joint) | **none published**. Manual: "The imager used in this product is highly sensitive to ambient light"; "a lighting shield or similar device may need to be installed"; not near "places exposed to direct sunlight" (for heat). Brochure "immune to ... ambient light": a *claim* | laser class 2, 3R or 3B (higher power, more signal over sun; no lux figure for any); 660 nm red (reseller) | CD 300, MR 400, FOV 158-365 mm; 170-5,000 Hz | 1.3 kg, 13 W (+24-48 V), IP67, 0-50 °C; price not found | [Gocator 2300 datasheet, models and specs tables](https://www.qualitrol.com/assets/DATASHEET_Gocator_2300_US_WEB.pdf); [manual, "Environment and Lighting"](https://ap.lmi3d.com/manuals/gopxl/gopxl-1.1/LMILaserLineProfiler/Content/SafetyMaint/EnvironmentAndLighting.htm); [Basler listing](https://www.baslerweb.com/en-sg/shop/lmi-sensor-gocator-2350) |
| **LMI Gocator 2380** (far saddle, in the scene) | **none published** (same datasheet and manual) | 2, 3R | CD 350, MR 800, FOV 390-1,260 mm | 1.3 kg, 13 W | as above |
| **Keyence LJ-X8400** (joint, alt.) | **10,000 lux or less, incandescent lamp**, footnote *10: "When measuring white paper, illuminance on the sensor head receiving surface when light is applied to white paper" | none listed; 405 nm blue, class 2M, 10 mW | ref. 380 mm, Z ±60 (ext. +95/−220), X 180-240 mm; controller to 16 kHz | head 1.3 kg, IP67, 0-45 °C; controller 24 V, 1.3-3.3 A; price not found | [LJ-X8000 specs, LJ-X8400 column, *10](https://www.keyence.com/products/measure/laser-2d/lj-x8000/specs/) |
| Mech-Eye PRO S V4 (replacement) | **80,000+ lux at 1 m**, dark and light workpieces, "high-quality point clouds" (maker's field test; no noise or settings given); brochure "> 20,000 lx" (claim) | blue LED (459 nm) | 500-1,000 mm; typical capture 0.3-0.6 s | 1.6 kg, 24 V DC (watts not published), IP65, 0-45 °C; US$10,350 (reseller, 421) | [field test, "PRO S"](https://community.mech-mind.com/t/topic/4908); [PRO brochure p. 1](https://cdn.shopify.com/s/files/1/0630/8950/8583/files/Mech-Eye_PRO_Industrial_3D_Camera_1.pdf); [datasheet](https://howtorobot.com/sites/default/files/2023-03/Datasheet_PRO_S.pdf) |
| Vision Components VC nano 3D-Z (profiler) | "up to 100,000 lux": *claim*, no condition | 450 nm class 2, short exposure | 60 mm-3 m, ≤ 2 kHz | not published | [VC news](https://www.vision-components.com/en/news/vc-nano-3d-z-laser-profilers-ambient-light-suppression-technology/) |
| wenglor weCat3D MLSL (profiler) | 5,000 lux (no source named) | — | — | — | [MLSL121](https://wenglor.com/p/MLSL121) |
| Micro-Epsilon scanCONTROL 30x0 | 10,000 lx, fluorescent light | — | — | — | [30x0 data excerpt](https://micro-epsilon.com/fileadmin/download/excerpts/dax--scanCONTROL-30x0--en-us.pdf) |
| Mech-Eye LSR L (laser SL) | 80-100 klux at 1 m; 40 klux at 2 m; 120-130 klux within 2 m with a 75 % add-on filter (field test) | add-on filter | 1.2-3.0 m: **does not fit the joint** | — | [field test](https://community.mech-mind.com/t/topic/4908) |

No laser-line profiler maker found shows its sensor working above 10 klux with a stated condition. The
wenglor, Micro-Epsilon and Basler-listing figures were read from search results and not opened.

## R2: the light each look sees

**Light model** (clear sky; `daylight()`): direct normal illuminance 127.5·exp(−0.21·m) klux (*ours*, a
clear-sky form: 103 klux at the zenith, 39.5 at 10°), m the Kasten-Young air mass
([PVEducation, air mass](https://www.pveducation.org/pvcdrom/properties-of-sunlight/air-mass)); diffuse
horizontal 0.8 + 15.5·√sin e klux (*ours*); global at 90° 119.7 klux, beside the AM1.5 reference 109.9 klux
([Wikipedia, AM1.5](https://www.Wikipedia.org/wiki/AM1.5)). In the bays' shade a look sees half the sky's
diffuse and half the lit ground at albedo 0.20 (*ours*): **3.4 klux at 5°, 11.2 at 30°, 20.1 at 90°** (derived;
421 used ~17-30). In direct sun the round tube always has a face square to the sun's component across its
axis: light = shade + direct normal × √(1 − (cos e cos φ)²) (derived).

**Shade** (derived from the spec's geometry; `shaded()`): a ray from the target toward the sun is blocked if it
crosses a bay's module plane (2.382 m across, 10.616 m along). Ours: module plane 0.15 m over the tube's axis;
P1 at the hand-over pose looks at the placed neck 0.26 m beyond the carried edge (rover.md) with the carried
bay 0.18 m high (plane 0.33 m over the target); the profilers' joint 0.05 m under or beyond the carried edge
with ends aligned; the placed bay's modules end 0.36 m (P1) and 0.10 m (joint) beyond the carried edge.

**Glint**: a cylinder keeps the along-axis component of the sun's direction, so a look square to the tube sees
the sun mirrored when the sun's along-row angle is within the zinc's lobe (±10°, *ours*). New bare galvanised
steel reflects 0.61 of sunlight ([LBNL table via Darling, "metal roofing"](https://www.daviddarling.info/encyclopedia/R/AE_roofing_metal.html),
secondary; LBNL's clean sheet 0.38); no source splits specular from diffuse. A glint (sun luminance × 0.4-0.6)
saturates any of these sensors whatever its rating: a lost patch, not a noise.

**R2b: light at each look, klux, both bays' modules** (`*` direct sun, `g` glint possible; φ: along the row
with the sun over the carried bay C, across, along over the placed bay P). The spec's carried-bay-only case is in
`--check`: there P1's target is in direct sun at every elevation across and along over P (from 60° along over C), and the joint 5 cm under the edge from 10° to 70° along over P.

| Sun ° | P1 placed end: along C | across | along P | Joint 5 cm under edge: along C | across | along P | Joint 5 cm beyond: along C | across | along P |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 5.0 | 44.5*g | 5.0 | 5.0 | 5.0 | 5.0 | 5.0 | 44.5*g | 5.0 |
| 20 | 8.3 | 77.6*g | 8.3 | 8.3 | 8.3 | 8.3 | 8.3 | 77.6*g | 8.3 |
| 30 | 11.2 | 95.1*g | 11.2 | 11.2 | 11.2 | 11.2 | 11.2 | 95.1*g | 11.2 |
| 40 | 13.9 | 105.9*g | 13.9 | 13.9 | 13.9 | 13.9 | 13.9 | 105.9*g | 13.9 |
| 50 | 16.0 | 113.0*g | 16.0 | 16.0 | 16.0 | 90.3* | 16.0 | 113.0*g | 16.0 |
| 60 | 104.5* | 117.9*g | 104.5* | 17.8 | 17.8 | 104.5* | 17.8 | 117.9*g | 17.8 |
| 70 | 114.9* | 121.1*g | 114.9* | 19.1 | 19.1 | 114.9* | 19.1 | 121.1*g | 19.1 |
| 80 | 121.3* | 122.9*g | 121.3* | 19.9 | 19.9 | 19.9 | 121.3* | 122.9*g | 121.3* |
| 90 | 123.5*g | 123.5*g | 123.5*g | 20.1 | 20.1 | 20.1 | 123.5*g | 123.5*g | 123.5*g |

The far saddle (Gocator 2380) sits at the carried bay's far end with no bay beyond: the carried-bay-only case
applies (ours).

**R2c: hours of a reference day above each rating** (site of 415's weather record, 35.06° S, ERA5 point in
`docs/site-weather/report.md`; rows N-S, ours; solar time; worst of the joint facing N or S; both bays):

| Day | Look | Zivid 3 klux | PRO S 80 klux | LJ-X8400 10 klux | Gocator |
|---|---|---|---|---|---|
| 21 Dec | P1 | 15 of 15 h | 11 of 15 (07-17 h) | | |
| 21 Dec | joint (under / beyond edge) | | | 11 / 9 of 15 | unrated |
| 20 Mar | P1 | 11 of 11 | 9 of 11 (08-16 h) | | |
| 20 Mar | joint | | | 11 / 7 of 11 | unrated |
| 21 Jun | P1 | 9 of 9 | 0 of 9 | | |
| 21 Jun | joint | | | 3 / 3 of 9 (11-13 h) | unrated |

## R3: fixes

| Fix | Time a look (vs 0.30 s snapshot) | Mass | Power | Price | Fits at the joint | Shown? |
|---|---|---|---|---|---|---|
| **F1** closed shrouds at the joint and the far saddle, opaque coated fabric on a light frame, brush seals round the tubes, an aisle-side flap open in the entry and closed in the last 0.40 m drive home | 0 s if closed in the drive home; 1.0 s if a separate close (ours) | ~15 kg each, 30 kg (ours) | an actuator each, ~0 average (ours) | $1-3k each (ours) | must clear C16 in the entry: open aisle side (ours, unverified) | the sensors are shown at the shroud's light; the shroud's ≤ 3 klux is ours (421's hood) |
| **F2** Mech-Eye PRO S in place of the Zivid for P1 | capture 0.3-0.6 s: +0-0.30 s a bay (P1 is in the settle, 388; ours) | 1.6 vs 1.0 kg: +0.6 kg | not published (24 V DC) vs the Zivid's 45 W | US$10,350 | 0.5-1.0 m standoff vs 0.3-1.1: fits if P1 looks from ≥ 0.5 m (ours) | 80 klux at 1 m (field test) |
| F3 a sun-rated profiler | — | — | — | — | — | none shown with a condition above 10 klux (VC 100 klux is a claim): **not available** |
| F4 Mech-Eye LSR L | — | — | — | — | 1.2-3.0 m: no | — |
| F5 work only with sun below ~5° or at night | 0 s | 0 | 0 | the day's hours | yes | no sun: shown for all; not adopted (the fleet's output) |
| F6 PRO S bare, no shroud for P1 | +0-0.30 s | +0.6 kg | | $10,350 | yes | fails 9-11 h of a summer or equinox day (R2c) |

**Adopted: F1 + F2.** F1 alone serves the LJ-X8400 (10 klux) and leaves the Zivid at its 3 klux tested edge;
F2 makes P1 hold to 80 klux if the shroud leaks. The Gocators stay **unknown** until the bench test; if they
fail at 3 klux, the LJ-X8400 replaces the joint's 2350 (same 1.3 kg head plus a controller).

| | Seconds per bay (gate 15.0) | Rover kg (gate 2,600) | Envelope `sensors` |
|---|---|---|---|
| Today | 13.631 | 2,445.1 | 3.6 kg, 71 W (2 × 13 W Gocator + 45 W Zivid) |
| F1 | 13.631-14.631 | 2,475.1 | + shroud actuators |
| F2 | 13.631-13.931 | 2,445.7 | 4.2 kg; PRO S watts not published |
| **F1 + F2** | **13.631-14.931** (margin 0.069 at the bracket's top) | **2,475.7** (margin 124.3) | 4.2 kg + 30 kg shrouds |

## R4: rows for 426

`causes.csv` here is 415's file with S1 and S2 replaced by five rows in its columns: **S1** (P1 miss vs light),
**S1n** (P1 noise vs light), **S2** (profilers' miss vs light), **S2n** (profilers' noise vs light), **SG** (glint; 415's S3 and S4 keep their ids).

| Id | Distribution | Spread | Basis |
|---|---|---|---|
| S1 | step: miss above the shown light (ours: no maker publishes a curve) | Zivid 3 klux, PRO S 80; bare light 3.4-20 shade, 32-123 sun (sun.py); in the shroud ≤ 3 (ours): 0 | published ratings, derived light, ours step |
| S1n | normal, σ = 80 µm × (1 + 6 (E/E_shown)²) | ×1-×7 | **ours**: Basler's ToF growth law (421) applied to structured light |
| S2 | step at the shown light; Gocator taken as the LJ-X8400's 10 klux until benched (ours) | bare: above 10 klux 3-11 h of a day | published (LJ-X8400), LMI qualitative, ours |
| S2n | normal, σ = 0.05 mm / 0.05° × (1 + 6 (E/E_shown)²) | ×1-×7; 3 klux on LJ-X8400 ×1.54 | **ours** (as S1n) |
| SG | glint when the sun's along-row angle is within ±10° of the view's and the face is lit | 0.61 reflectance; 0 in a shroud | published (secondary), derived, ours |

## Assumptions and readings

- Ours: the clear-sky forms, albedo 0.20, the half sky and half ground seen in shade; the module plane 0.15 m over the
  axis; the target positions and module gaps; rows N-S; the shroud's ≤ 3 klux, mass, price and close time; the glint lobe.
- The scene's far-saddle profiler (Gocator 2380, `placement_run.h`) is not among the spec's three sensors; it is
  added because the envelope's 2 profilers are the 2350 and the 2380 (2 × 1.3 kg + 1.0 = 3.6 kg; 2 × 13 + 45 = 71 W).
- The spec's "carried bay shades the joint from high sun" holds only for a point under the carried modules; the
  placed bay's end (P1's target) lies 0.26 m beyond them at the hand-over, so both cases are given.
- The LJ-X8400's 10 klux is read as the light on the target (white paper) seen at the head; the table's light is on
  the tube's brightest face, which is the same quantity to the accuracy of this study.
- Out of scope, untouched: the scene, controller, fault count and envelope.
