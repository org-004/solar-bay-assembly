# Which depth sensors can see the cell's holes in direct sun (task 421)

411 (row S1) judged direct sun on the cell's 3D cameras the largest site cause of faults: the camera
class assumed so far (Zivid 2+) is tested to 1,500-3,000 lux and direct sun is 32,000-100,000+ lux.
This desk study lists sun-capable candidates of each kind (R1), says which meet each look's accuracy
in sun and with what shading (R2), recommends a set with its noise row for the fault count (R3), and
collects what outdoor solar robots use (R4).
**Basis** of every figure: *published* (a maker's or author's figure, linked; a maker's ambient figure
counts only with its test condition stated, otherwise it is marked *claim*), *derived* (computed in
`sensing.py` by the stated rule), *ours* (an estimate with its reason).

## Headline

- **Noise is not what fails in sun; getting points at all is.** Wherever a candidate returns points,
  its error at the feature is ±0.11-0.13 mm (derived), a third or less of the tightest look's room.
  What decides is the ambient light at which the maker *shows* the sensor working, against the
  scene's light: 100 klux in direct sun (design), ~17 klux under a canopy (derived), ~3 klux in a hood
  (ours).
- **No published 3D sensor with a stated test condition is shown working at 100 klux at 0.3-1.5 m.**
  The best shown: Mech-Eye PRO S, point clouds at 80,000+ lux at 1 m (maker's field test, no noise
  given); Mech-Eye LSR L at 80-100 klux at 1 m (but rated 1.2-3.0 m). Photoneo's "100,000 lux"
  (ALS Gen3) and Orbbec's "100K lux" carry no test condition: claims.
- **The tightest look is the rail's tab into its tube hole, across (±0.93 mm):** the camera may take
  **±0.340 mm** (derived from 398's rows at 25 % base share). The rivet look may take ±0.599, the nut
  ±0.700, the module-on-rails joint ±0.817 a look (at 292's ±3.65; at 398's ±1.40 it is 0: R6 stands).
- **Recommended set (R3):** a **shade canopy with side skirts over each station**, under which a
  **sun-rated structured-light camera (Mech-Eye PRO S)** takes the rail and module looks (±0.107 mm
  at 17 klux, ±0.117 at its 80 klux edge: 34 % of L1's room), a **2D IP67 camera with known geometry**
  takes the rivet and nut looks from below (±0.117), and a **passive stereo camera (ZED X Mini)** takes
  the coarse pallet and rover-stop looks bare (±0.51 / ±0.39 against ±10 / ±25). The canopy is needed
  for heat as well as light: every 3D candidate's operating range tops out at 40-45 °C (published).
  Sensors ≈ $52k for an example 10-arm cell, canopies $10-20k more (published prices where found, ours elsewhere).
- **Bare (no shade), only the 2D camera and passive stereo meet the accuracy by this model**, and
  their real risk in sun (hard shadows, glints on aluminium, bare glass) is a look-failure rate that
  no source quantifies. The bench test 411 proposed should measure PRO S and the 2D camera on a
  rail, a tube hole and a module frame at 17, 40, 80 and 100 klux.

## Run it

    python3 -I docs/rover-cell-sensing-in-sun/sensing.py     # every table below, < 1 s, stdlib only

## R1: candidates

Depth noise is 1σ as the maker states it, at the distance stated, in the maker's light (usually none;
the condition is given). "Ambient shown" is the light at which the maker shows the sensor working,
with the condition; *claim* = no condition given.

| Id | Sensor (kind) | Ambient shown (condition) | Depth noise at working distance | Field of view | IP | Temp °C | Source |
|---|---|---|---|---|---|---|---|
| A0 | Zivid 2+ M60 (structured light; assumed so far) | tested to 1,500-3,000 lux (lux meter across the FOV at the imaging distance); direct sun 32-100+ klux "not feasible", shade the scene | not published on the page; spatial resolution 0.24 mm at 0.6 m; trueness > 99.8 % | 58 x 47 cm at 0.6 m; 0.3-1.1 m | IP65 | 0-40 | [FAQ](https://support.zivid.com/en/latest/camera/support/faq.html), [M60](https://www.zivid.com/zivid-2-plus-m60) |
| A1 | Mech-Eye PRO S V4 (blue LED 459 nm structured light) | **80,000+ lux at 1 m, dark and light workpieces, "high-quality point clouds"** (maker's field test, no noise figure); brochure "> 20,000 lx" (no condition: claim) | 0.05 mm at 1.0 m (1σ of 100 Z values, ceramic plate; ambient not stated); VDI/VDE 0.1 mm at 1 m | 370 x 240 mm at 0.5 m, 800 x 450 at 1.0 m; 0.5-1.0 m; 1,920 x 1,200 | IP65 | 0-45 (≤ 10 K/h) | [test](https://community.mech-mind.com/t/topic/4908), [brochure](https://community.mech-mind.com/uploads/short-url/yiAnLkMYysZsS5oX2OQhwrmnpBr.pdf), [datasheet](https://howtorobot.com/sites/default/files/2023-03/Datasheet_PRO_S.pdf) |
| A2 | Photoneo PhoXi S Gen3 (laser structured light, ALS Gen3) | "direct sunlight, equivalent to 100,000 lux": *claim*, no condition or noise | temporal noise 0.03 mm at 442 mm (sweet spot; "standard conditions": homogeneous ambient, no strong light) | 364 x 317 mm at 442 mm; 384-520 mm; spacing 0.16 mm | IP65 | 0-40 (optimal 22-25) | [ALS](https://photoneo.com/ambient-light-suppression-gen3-pushing-the-boundaries-beyond-the-possible), [datasheets](https://docs.photoneo.com/docs/3d_sensors/1.17/hardware/devices/Datasheets/datasheets.html) |
| A3 | Photoneo PhoXi M Gen3 (as A2) | as A2: *claim* | 0.02 / 0.03 / 0.07 mm at 458 / 655 / 1,118 mm (standard conditions) | 623 x 467 mm at 655 mm; spacing 0.23 mm | IP65 | 0-40 | as A2 |
| A4 | Mech-Eye LSR L (laser 638 nm structured light) | **80-100 klux at 1 m usable** (light parts some loss); at 2 m full clouds below 40 klux; 120-130 klux within 2 m with a 75 % filter (maker's field test); brochure "> 30,000 lx" | Z repeatability 0.5 mm at 3 m; calibration 1 mm at 3 m | 1,200 x 1,000 mm at 1.2 m; 1.2-3.0 m | IP65 | -10-45 | [test](https://community.mech-mind.com/t/topic/4908), [datasheet](https://uploads.unchainedrobotics.de/media/file_upload/Datasheet_LSR_L_6d4157fb.pdf) |
| B1 | Keyence LJ-X8400 (blue laser line, scanned by the arm) | incandescent lamp ≤ 10,000 lux on the head's receiving surface, white paper | Z repeatability 5 µm (average of 4,096 profiles; single profile ≈ 0.32 mm, derived √4096 x) | X 180-240 mm at 320-440 mm; one line, the arm sweeps | IP67 | 0-45 | [specs](https://www.keyence.com/products/measure/laser-2d/lj-x8000/specs/) |
| B2 | Vision Components VCnano3D-Z (laser line) | "up to 100,000 lux": *claim* | not found | not found | — | — | [optics.org](https://optics.org/products/P000022345) |
| C1 | Stereolabs ZED X Mini, 4 mm (passive stereo, global shutter) | passive: more light, more signal; no rating needed (glare and bare glass are its limit) | not published; derived 0.21 mm at 0.35 m (σ_z = z² σ_d / (f B), f 1,144 px, B 50 mm, σ_d 0.1 px ours) | 80° x 52°; 0.15-12 m; 2 x 1,920 x 1,200 | IP67 | -20-55 | [store](https://www.stereolabs.com/en-at/store/products/zed-x-mini-stereo-camera) |
| C2 | Orbbec Gemini 335L (active + passive stereo) | "pitch black to full sunshine (up to 100K lux)": *claim* | ≤ 0.8 % at 2 m (335Lg, same 95 mm baseline) | 90° x 65° (ours, from the maker's class) | IP65 (with IP65 cables) | -10-50 | [Orbbec](https://www.orbbec.com/products/stereo-vision-camera/gemini-335l/), [store](https://store.orbbec.com/products/gemini-335l) |
| C3 | IDS Ensenso N45 / X36 FA (active stereo) | not found | not found | — | IP65/67 | not found | [IDS](https://en.ids-imaging.com/ensenso-x36-cp.html) |
| D1 | Basler blaze-101 (ToF, 940 nm) | **12.8 W/m² at 920-970 nm ≈ 60 klux sun**: noise x 7 near the limit, < x 2 up to 5 W/m², saturated beyond (90 % white target, 6 m, 250 µs) | temporal < 1.0 mm to 5.5 m, accuracy ±5 mm (no ambient, 90 % target, 22 °C) | 67° x 51°; 640 x 480; 0.3-1.5 m (short mode) | IP67 | 0-50 | [ambient](https://docs.baslerweb.com/ambient-light-robustness), [blaze-101](https://docs.baslerweb.com/blaze-101) |
| D2 | SICK Visionary-T Mini V3S105 (ToF) | ≤ 50 klx (data sheet; the accuracy table is "without ambient light") | repeatability ≈ 0.8 mm 1σ at 1 m (room temperature, no ambient, 25 fps); accuracy may drift ±10 mm over temperature | 70° x 60°, 0.14° a pixel; ≤ 16 m | IP65/67/69 | -10-50 | [data sheet](https://www.sick.com/media/pdf/3/83/983/dataSheet_V3S105-1AAAAAA_1112649_en.pdf) |
| D3 | ifm O3R222 (ToF) | not given (O3D: 8 klx rated) | ±5 mm repeatability at 0-1 m | — | IP54 | -10-40 | [ifm](https://ifm.com/us/en/product/O3R222) |
| E1 | IDS uEye FA GV-5280FA-M (2D, 5 MP IMX264) + 12 mm lens, distance from known geometry | passive: exposure handles sun; no rating needed (shadows and glints are its limit) | no depth: distance from the rail look or the drawing, ±2 mm (ours); 0.10 mm a pixel at 0.35 m (derived 3.45 µm x 350/12) | 246 x 206 mm at 0.35 m (derived) | IP65/67 | 0-55 | [Edmund](https://www.edmundoptics.com/p/ids-imaging-gv-5280fa-m-gl-23-gige-monochrome-camera/52059/) |

Not taken further: B2 and C3 (no figures), D3 (IP54, no ambient figure). No structured-light or
laser-line maker publishes depth noise *in* sun; Basler is the only maker that publishes how noise
grows with ambient light (x < 2 at 0.39 of its limit, x 7 at it).

## R2: which candidates meet each look, and with what shading

**What each look's camera may take.** The camera's two terms in 398's budgets (trueness at the
feature, fit of the feature's centre) are taken out; what is left of the tolerance after the
cross-talk and the base's 25 % share (398's verdict "25 % stands"), root-sum-squared against the
other terms, is the camera's room (398's recommended combination; a ± bound of ≈ 3σ, like 398's rows).

<!-- allow -->
| Look | Tolerance ±mm | Non-camera RSS | Cross-talk | Bases at 25 % | Camera may take ±mm | Scene in sun klux |
|---|---|---|---|---|---|---|
| L1 rail tab into the tube's hole, across (rail arm, from above) | 0.93 | 0.370 | 0.195 | 0.233 | 0.340 | 100 |
| L2 module on its rails, along (rail look + KR 210 look) | 3.65 | 1.111 | 0.222 | 1.825 | 0.817 | 100 |
| L3 rivet tip into its passage (rivet arm, from below) | 1.40 | 0.324 | 0.369 | 0.350 | 0.599 | 30 |
| L4 socket onto the strap's M8 nut (nut arm, from below) | 1.00 | 0.268 | 0.000 | 0.250 | 0.700 | 100 |
| L5 module on its pallet (module arm's pick) | 10.00 | 0.000 | 0.000 | 0.000 | 10.000 | 100 |
| L6 rover's stop (tube at the station) | 25.00 | 0.000 | 0.000 | 0.000 | 25.000 | 100 |

Bases: tolerances from `parts.md` (tab ±0.93 across, module on rails ±3.65 along with 292's slots)
and 381/344 (rivet capture ±1.40 with the tapered tip; socket ±1.00); rows from 398 (rail-arm rows for
L1, the joint's rows for L2 with two looks sharing the room, rivet and nut rows); L5 and L6 are ours
(the cups take ±10 mm and the set look corrects the rest; the stop must put the hole in the rail
look's view). L3's scene is the module's underside, shaded by the module and lit by sunlit ground:
30 klux (ours: albedo 0.3 x 100 klux); low sun can reach it directly. Sensitivity: at the float's
full travel (±4.00, the spec's figure) L3's camera may take ±2.611; at 398's joint of ±1.40, L2's
camera may take 0 (the joint does not close, 398's R6); L1 along (±2.61) ±1.723.

**The camera's term in a given light** (derived, `camera_term()`): trueness (0.10 mm for structured
light, 398's 0.2 % x 50 mm; ToF 5 mm, the makers' accuracy; stereo 0.2-0.5 ours) root-sum-squared with
the centre fit √(p² + σ_z²) / √(N/4), where p is the point spacing at the distance, σ_z the depth noise
scaled as z² (triangulation) or z (ToF) and multiplied in ambient light E by 1 + 6 (E/E_shown)² (fitted
to Basler's two published points; assumed for every active sensor: ours), and N = min(100, 40 mm / p)
edge points, halved above half the shown ambient (ours). Above the shown ambient a sensor returns
no look. A 2D look adds 10 mm off-centre x 2 mm distance error / z (ours). Claims count as no rating.

**First condition at which each candidate meets each look** (bare sun → under a station canopy,
17 klux → in a hood, 3 klux → at night), with its camera term ±mm:

<!-- matrix -->
| Candidate | L1 | L2 | L3 | L4 | L5 | L6 |
|---|---|---|---|---|---|---|
| A0 Zivid 2+ M60 (assumed so far) | hood 0.13 | hood 0.13 | hood 0.11 | hood 0.11 | hood 0.31 | hood 0.22 |
| A1 Mech-Eye PRO S (blue LED SL) | canopy 0.11 | canopy 0.11 | out of range | out of range | canopy 0.13 | canopy 0.12 |
| A2 Photoneo PhoXi S Gen3 (laser SL, ALS) | hood 0.11 | hood 0.11 | out of range | out of range | out of range | out of range |
| A3 Photoneo PhoXi M Gen3 (laser SL, ALS) | hood 0.11 | hood 0.11 | out of range | out of range | hood 0.12 | hood 0.12 |
| A4 Mech-Eye LSR L (laser SL) | out of range | out of range | out of range | out of range | out of range | out of range |
| B1 Keyence LJ-X8400 (laser line, scanned) | out of range | out of range | hood 0.13 | hood 0.13 | out of range | out of range |
| C1 Stereolabs ZED X Mini 4 mm (passive stereo) | bare 0.26 | bare 0.26 | bare 0.23 | bare 0.23 | bare 0.51 | bare 0.39 |
| C2 Orbbec Gemini 335L (active+passive stereo) | no | hood 0.61 | bare 0.59 | bare 0.59 | too coarse | bare 1.91 |
| D1 Basler blaze-101 (ToF 940 nm) | no | no | no | no | canopy 5.13 | canopy 5.07 |
| D2 SICK Visionary-T Mini (ToF) | no | no | out of range | out of range | canopy 5.19 | canopy 5.10 |
| E1 IDS uEye FA 5 MP + 12 mm lens (2D, known geometry) | bare 0.11 | bare 0.11 | bare 0.12 | bare 0.12 | bare 0.12 | bare 0.11 |

Single cases (`sensing.py`, the terms table): the Zivid in the canopy's light returns no look; PRO S
barely moves from 17 to 80 klux and returns none at 100.

<!-- terms -->
| Candidate | Look | z m | Light klux | Camera term ±mm |
|---|---|---|---|---|
| A0 | L1 | 0.50 | 3 | 0.134 |
| A0 | L1 | 0.50 | 17 | no points |
| A1 | L1 | 0.50 | 17 | 0.107 |
| A1 | L1 | 0.50 | 40 | 0.107 |
| A1 | L1 | 0.50 | 80 | 0.117 |
| A1 | L1 | 0.50 | 100 | no points |
| A1 | L2 | 0.50 | 17 | 0.107 |
| E1 | L3 | 0.35 | 30 | 0.117 |
| E1 | L4 | 0.35 | 100 | 0.117 |
| E1 | L1 | 0.50 | 100 | 0.111 |
| A1 | L5 | 1.00 | 17 | 0.127 |

Reading it:

- **No active 3D sensor meets any look bare in 100 klux on its published evidence.** PRO S is shown
  to 80 klux: it meets L1/L2 under a canopy (and bare on days and hours below 80 klux, unverified).
  Photoneo's ALS may well work in sun, but without a stated condition it is only a claim: hood.
  Zivid needs a hood (3 klux) everywhere, as 411 said. LSR L is shown in sun but starts at 1.2 m:
  it fits a pallet look only if the arm looks from 1.2-1.5 m (bare: ±0.41 mm at 1.2 m in 100 klux, derived).
- **ToF (D1, D2) cannot serve a hole look at any light**: 0.7-0.9 mm a pixel and ±5 mm accuracy
  against ±0.34-0.82. They serve the coarse looks (L5, L6) under a canopy; bare sun saturates them.
- **Laser line (B1)** is accurate but rated to 10 klux of lamp light and needs a sweep (seconds, ours)
  and a 0.32-0.44 m standoff: hood-only for the looks from below.
- **Passive stereo (C1) and the 2D camera (E1) meet every look bare by this model** because sun
  only adds signal. Their risk in sun is not noise but contrast: the arm's own hard shadow across the
  feature, glints on bright aluminium, and featureless glass (C1's fill taken as 30 %, ours). No
  source quantifies that rate; it is what a bench test must measure.
- **Working only at night** makes every candidate meet every look it is in range for (the
  "night" column is never needed: each meets in a hood already), at the cost of the day.
- **Temperature, not only light, asks for shade.** Every 3D candidate stops at 40-45 °C (Zivid,
  Photoneo 0-40; Mech-Mind 0-45; Keyence 0-45), the 2D camera and ToF at 50-55; the site's heat rule
  stops the crew at 35 °C (411, W4), and a housing in direct sun runs well above the air (ours).

## R3: recommended set, its noise row and its cost

**The set.** (1) A **shade canopy over each station**, with **side skirts on the east and west** so no
direct sun reaches a look zone at any sun height (ours: the design requirement that makes the shown
80 klux edge never reached), struck in a gust above the cell's own wind stop (411 W1/W2, ours).
(2) **Mech-Eye PRO S** on each rail arm and each module arm (L1, L2; also L5 at 1.0 m when the pallet
is under the canopy). (3) An **IP65/67 2D camera** (IDS uEye FA 5 MP class, 12 mm lens, a ring light)
on each rivet and nut arm (L3, L4): light on the KR 10 (≈ 0.3 kg, ours; PRO S's 1.6 kg would break the
KR 10's 9 kg curve with the float, `mechanisms-and-fastening.md`), with its distance from the rail
look. (4) A **ZED X Mini** for the pallet and the rover's stop (L5, L6), bare, IP67, -20-55 °C.
Zivid stays acceptable only inside a hood on every look; the set above needs no hood.

**Noise row for the fault count** (each look's camera term, normal, σ = term / 3 as 398's bounds are
≈ 3σ; spread from the canopy's 17 klux to the worst light within the sensor's shown rating):

<!-- row -->
| Look | Sensor | Light klux (canopy / worst within rating) | Camera term ±mm | sigma mm (normal, term/3) | Allowance ±mm | Used |
|---|---|---|---|---|---|---|
| L1 | A1 | 17 / 80 | 0.107 / 0.117 | 0.036 / 0.039 | 0.340 | 34 % |
| L2 | A1 | 17 / 80 | 0.107 / 0.117 | 0.036 / 0.039 | 0.817 | 14 % |
| L3 | E1 | 17 / 30 | 0.117 / 0.117 | 0.039 / 0.039 | 0.599 | 20 % |
| L4 | E1 | 17 / 100 | 0.117 / 0.117 | 0.039 / 0.039 | 0.700 | 17 % |
| L5 | C1 | 17 / 100 | 0.512 / 0.512 | 0.171 / 0.171 | 10.000 | 5 % |
| L6 | C1 | 17 / 100 | 0.392 / 0.392 | 0.131 / 0.131 | 25.000 | 2 % |

As one row for the fault count: **camera feature error, normal, mean 0, σ 0.036-0.039 mm on the fine
looks (L1-L4), 0.13-0.17 mm on the coarse ones; basis derived** (published noise and spacing,
398's trueness, our ambient scaling). Beside it, the term the fault count should carry separately:
**a look that returns too few points: 0 under the skirted canopy within the shown rating; 1 (a retry
or a stop) above 80 klux on PRO S; for the 2D and stereo looks a shadow/glint miss rate, not found
(ours: to be measured).** The camera is not the bound on any look: L1 leaves 66 % of its room.

**What it costs** (example cell: 2 rail arms, 2 module arms, 4 rivet arms, 2 nut arms; counts ours):

| Item | Each | Count | Total | Basis |
|---|---|---|---|---|
| Mech-Eye PRO S | $10,350 | 4 | $41,400 | published (reseller reference price) |
| 2D camera + lens + ring light | ≈ $1,500 | 6 | $9,000 | ours |
| ZED X Mini (4 mm) | €549 (+ €50 polariser, advised against glass glare) | 3 | ≈ $2,000 | published |
| Skirted canopy, one a station | ≈ $5,000-10,000 and 150-300 kg a platform | 2 | $10-20k | ours; stows flat for the 20 ft truck |
| **Sensors (bought)** | | | **≈ $52.4k** (+ canopies $10-20k) | |

Mass: a canopy's 150-300 kg a platform (ours) is inside line N's 5,500 / 2,408 kg against the
13,608 kg gate. Seconds: none added under the canopy; a hood on the arm would add its own moves.

## R4: what outdoor solar robots use

| Who | Sensing | Sun | Source |
|---|---|---|---|
| AES Maximo (was Atlas) | lidar and cameras for spatial awareness; computer vision and AI/neural networks identify tracker, modules, surroundings; ultrasonic for people | "We expect to have different lighting conditions and different weather" (AES); bet on vision coping; no method published | [AES](https://www.aes.com/maximo), [fact sheet](https://www.aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf), [Robot Report](https://www.therobotreport.com/aes-maximo-designed-to-save-time-and-money-for-solar-panel-installation/), [EnergySage](https://www.energysage.com/news/meet-solars-newest-sidekick-maximo-the-robot/) |
| Sarcos (O-AMPP, Mortenson field trial 2022, DOE $1.9 M) | computer vision and AI detect and place panels; suction cups; people fasten; sensors not named | not described | [Construction Dive](https://constructiondive.com/news/mortenson-pilots-sarcos-robots-solar-installation-project/646830), [Electrek](https://electrek.co/2023/04/13/autonomous-robot-that-installs-solar-panels/) |
| Terabase Terafab | modules pre-assembled on tubes in an on-site line with in-line inspection | the line is an "outdoor assembly and inspection center... hardened against the elements"; some coverage calls it climate-controlled: **the closest analogue to ours puts the assembly under cover** | [pv magazine](https://www.pv-magazine.com/2023/05/12/utility-scale-solar-installation-goes-automated/), [Solar Power World](https://www.solarpowerworldonline.com/2026/03/terabase-automated-solar-construction-platform-is-ready-for-its-full-market-debut/) |
| Built Robotics RPD 35 | RTK GPS and lidar fusion; vision for shape; stereo and depth cameras assessed early; inductive, ultrasonic and limit switches for the final approach "when visual systems were obscured by dust or low lighting" | sensor fusion chosen because site lighting varies | [ARENA lessons report](https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf) |
| Rosendin | not found | — | — |

None publishes a sub-millimetre look in direct sun. The pattern: lidar and 2D/stereo vision for
coarse placement outdoors, mechanical capture or contact sensors for the last millimetres, and the
one line that assembles to tight fits (Terafab) works under cover. That is the set above.

## Assumptions and readings

- **Ours**: 100 klux design sun; 30 klux under the module; 17 klux under a canopy (150 W/m² diffuse
  x 116 lm/W, the efficacy from [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1148.pdf));
  3 klux in a hood; the ambient-noise law (fitted to Basler, applied to all); half the edge points
  near a sensor's limit; stereo fill 30 % and σ_d 0.1 px; 2D distance error ±2 mm and 10 mm
  off-centre; trueness 0.2-0.5 mm for stereo; the look distances (398's 0.35/0.50 m; L5 1.0 m, L6
  0.8 m); L5/L6 tolerances; the example arm counts; the canopy's price and mass; the 2D camera's price.
- The rivet tolerance is the tapered tip's ±1.40 capture (381, 398), not the float's ±4 mm travel
  the spec names; ±4 is shown as a sensitivity (±2.611 for the camera).
- The module across the tube (±2.20) has no budget in 398; it is not a look of its own here (411:
  tube bow, not sensing, sets it).
- Out of scope, untouched: physics, code, the rover's navigation lidar.
