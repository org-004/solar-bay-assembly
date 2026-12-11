# The rail's strap: task 510 lands an M12 strap at 84 N m (O1b); task 508's study below

Task 508 (below, first landed here) found that today's strap, one M8 at 17.6 N m, slips round the
tube at the governing service moment (712 N m a rail, a stowed tracker near flat in the first row):
margin 0.64. Task 510 makes the manager's choice O1b the design: **one M12 8.8 bolt at 84 N m on an
80 x 3.0 band, d14 strap pins with 3.0 mm doublers, the tab 2.5 mm thick**. It is in the bay's code,
in the rail station's tool and step, and in a new line, `rover_cell_line_q_strap` (v65, the shaded docked
line, with the strap), planned, scored, in physics and counted.

`python3 -I docs/rover-cell-strap-hold/hold.py` prints 508's figures and then O1b's: the hold at W6,
B1, B2 and B3 and every strength check 508 printed for O1, each against its limit. It exits 1 if
one is under.

## The strap that lands (hold.py, section "Task 510")

| check (preload +10 % + one side's uplift, 41.7 kN) | value | limit | margin |
|---|---|---|---|
| hold at W6, floor (mu 0.20, torque -10 %) | 1,465 N m of 712 | 1.5 | **2.06** |
| hold at B1 failed stow / B2 high-tilt stow / B3 dynamic x2, floor | 971 / 906 / 1,424 N m | 1.0 | 1.51 / 1.62 / **1.03** |
| band gross, 80 x 3.0 S350 | 41.7 kN | 84.0 kN | 2.01 |
| band net at the 13 mm hole (0.9 fu A / 1.25) | 41.7 kN | 60.8 kN | 1.46 |
| tube wall's ring compression under the band, 2.2 / 3.0 wall | 237 / 174 MPa | 290 MPa | 1.22 / 1.67 |
| pins, 508's form (14 kN x d/8 x 2) | 41.7 kN | 49.0 kN | 1.17 |
| pins, EN 1993-1-3 table 8.4 bearing: web 2.5 at e1 20 + doubler 3.0 at e1 3d | 41.7 kN | 49.3 kN | 1.18 |
| pin's single shear, d14 8.8 | 41.7 kN | 59.1 kN | 1.42 |
| M12 8.8 at preload +10 % against its proof load | 38.5 kN | 48.9 kN | 1.27 |
| the strap's ear under the reaction foot (3.7 kN on a 3 x 10 mm edge) | 123 MPa | 525 MPa (1.5 fy) | 4.26 |

- **Pins: d14 with 3.0 doublers, not 508's d12 with 2.5.** 508's form scales 287's 14 kN bearing
  by d/8. EN 1993-1-3 table 8.4 reduces bearing by e1/3d, and the web's e1 is 287's 20 mm.
  That form reproduces 287's 14,000 N for d8. For d12 with 2.5 doublers it gives 39.2 kN against
  41.7: 0.94, under. d14 with 3.0 doublers whose e1 is 3d gives 1.18.
- **Band at 3.0 mm** sits 0.25 mm further out than 508's 2.5 mm band: the hold is 1,465 N m, not 508's 1,461.
- **Kilograms:** +0.797 kg a rail (band 0.42, bolt 0.05, pins 0.16, doublers 0.17), more than
  508's 0.613 because of the bigger pins and doublers: rail 5.191 -> 5.988 kg in the line, +7.97 kg a bay of 9.

## The rail station's tool and how the torque is taken

- **How the model applies the tightening torque today: it does not.** A `strap_bolt` step is a
  work segment of `process_s` (6.0 s, the cell's, ours) in which the arm holds the tool still.
  Physics carries it as dwell (`physics_arm_text.cc`, "process dwell"). No torque about the bolt
  reaches the arm's joints in the plan or in physics; the KR 10's joints see only the tool's weight.
- **The tool:** an in-line fixtured Atlas Copco QST50-90CT-T50-L187-H13. The maker's page gives
  20-90 N m, 650 r/min, 5.8 kg, 464 mm long and a 1/2 in drive. Ours: an M12 socket and a reaction
  foot, 1.0 kg together. On the flange that is 6.8 kg against the KR 10 R1100-2's 10 kg payload.
  It is drawn as its 70 mm body (bracketed, as the QST34's was), its 23 mm spindle, and the socket,
  0.504 m long (QST34: 0.25).
- **Reaction:** 84 N m (92 at +10 %) is 3.3 times the KR 10's joint-6 torque in the model
  (28.0 N m). The socket's foot bears on the lower edge of the strap's +X ear, 25 mm aside the
  bolt (3.7 kN). The torque closes through the strap and the rail, which its rail arm holds, so
  the nut arm's joints carry none of it. The foot lies below the ears' underside, the bay's lowest
  point, so it cannot meet the bay. It is not drawn in the clearance model, because the planner
  turns a socket tool freely about the bolt's axis. The free radius round the bolt is 15 mm
  (`kStrapBoltFreeRadius`, was 12), for the M12 socket. The band is 15.8 mm above the axis at the
  ear's mouth.
- **Seconds:** a 15 mm rundown of M12 (pitch 1.75) at 650 r/min takes 0.79 s, against 0.72 s for the
  M8 at 1,000 r/min. Adding 0.2 s (ours) for the higher final step gives **6.3 s**, from 6.0. Its
  basis is ours: the 6 s is the cell's own figure, and the +0.27 s is derived from the published speed.

## The chosen line before and after (v65 `rover_cell_line_q_shaded_dock_seat_rails_hover` -> `rover_cell_line_q_strap`)

v62 line Q docked was chosen when the task began. Task 476 promoted v65, the shaded docked line,
while this task worked, so the strap goes onto v65 (`make_line_strap.py`'s base). On v62 the same
change gave a mix of 16.482 -> 16.506 s, platform b 6,412.1 -> 6,418.9 kg and 21 = 21 faults with
the same kinds. Those runs are not kept: v62 carries the withdrawn canopy and cannot be chosen again.

| figure | v65 | with the M12 strap | gate |
|---|---|---|---|
| s a module over the mix (card) | 14.188 | **14.246** | < 18.0 |
| cycle_s, bay of 9 / bay of 8 | 126.32 / 114.88 | 126.74 / 115.44 | |
| seed 2: bay of 9 / bay of 8 / mix | 125.69 / 114.98 / 14.157 | 126.03 / 115.48 / 14.206 | < 18.0 |
| mixed runs 999888 / 888999: steady 8, steady 9, changeover | 107.76, 123.75, 7.43 / 108.75, 125.57, -6.84 | 107.98, 124.12, 6.99 / 109.32, 125.81, -6.83 | exit 0 |
| platform a / b, kg | 5,679.2 / 4,861.8 | 5,679.2 / **4,868.6** | 10,700 |
| stowed top, platforms a / b, m (the module arms set it) | 2.874 / 2.874 | 2.874 / 2.874 | 2.896 envelope |
| least clearance / work clearance, m | 0.0530 / 0.0187 | 0.0530 / 0.0187 | 0.050 / 0.015 |
| nut arms' motor_torque_ratio (inverse dynamics, j2) | 0.9112 of 0.93 | 0.8877 of 0.93 | 0.93 |
| nut arms' peak torque in physics, of the motor's limit | 0.904 | 0.888 | 1.0 |
| the card's worst torque against its limit | 0.980 (nut arms) | 0.977 (module arms, 0.8596 of 0.88) | 1.0 |
| physics_share | 0.8565 | 0.8514 | |
| faults, seed 1, 153 modules | 21 = 137.3 / 1,000 | **21 = 137.3 / 1,000** | |

The heavier tool costs no torque: the longer tool's poses load the nut arm's j2 less.
The strap step is 0.3 s longer, and +0.42 s a bay of 9 and +0.55 s a bay of 8 reach the cycle:
**+0.057 s a module**.

**Faults by kind** (v65's record on main, counted at 3ab3fd2, before -> this line's):
look_retried 15 -> 15 (recovered); tack_corner_lift 3 -> **4**; tack_hole_moved 3 -> **2** (line stops).
- The total is unchanged. One fault changed kind: the same hole of the same module (bay 8, module 1,
  rivet hole 1/2, in the tacked stage under the count's gust). On v65 its hole moved 11.10 mm (>4.0);
  here its corner lifted 4.49 mm (>0.67) first.
- The other five tack faults are the same holes, with values within 0.3 mm.
- No fault is in a place v65 had none. The tacked stage's physics differs slightly: the rail is
  0.797 kg heavier and the tab 2.5 mm thick. Which check trips first at a hole that fails either
  way changes with that. It is not a new fault.
- The count has no kind for the bolt's torque or the strap's clamp: rails are held where let go
  (489 R5). What the strap changes in the count is the tab's 2.5 mm, which leaves less play:
  ±1.8875 / 3.649 mm, was 1.928 / 3.899. At class 2 holes, the count's default, the least room
  across is 0.812 mm (1.076 of 1.8875).

**Class 1 holes**, the count's variant `--scale tube_hole_round=2 --scale tube_hole_along=2`
(`count_rover_cell_line_q_strap_class1.txt`): the same 21 faults by kind, and **0** in each of rail_roll, rail_tab_unseated, pins_across and
joint_closed.
- The least room across is **0.206 mm** (1.6811 of 1.8875). 508 predicted 0.214, and 489 measured
  0.256 at 2.0 mm.
- The rail round its hole has 0.31° of room. The rails' relative roll is at most 0.103° of 0.5°.

So the thicker tab does not matter to the count at class 1.

## What changed in the code

- `bay/bay_hardware.h`: `kStrapBoltDiameter` 0.012, `kStrapBoltHole` 0.013, `kStrapBoltTorque` 84,
  `kStrapWidth` 0.080, `kStrapThickness` 0.0030, `kStrapBoltFreeRadius` 0.015, `kTabThickness`
  0.0025 and its plays. `bay/strap_clamp.h`: preload 35.0 kN.
- **The band as drawn is the layout's, as the 790 rail is** (`bay::RailShape`; a line's
  `rail.strap_width_m` and `rail.strap_thickness_m`). A layout that names no band draws the M8
  strap's 40 x 2.5, so every committed plan made with it still verifies. Drawn globally, the
  80 mm band put the pin arms of v1-v17 within 39.7-49.6 mm of the straps, under their 50 mm
  clearance. That failed `plan_replay_committed_test`, `plan_replay_mixed_test` and
  `plan_replay_staged_test`, and moved v62's first rail set in physics by 0.038° (`physics_run_test`).
  The tab's 2.5 mm, a correction of the drawing's figure and not a new design, applies to every
  layout. `models/bay.xml` is unchanged.
- `layout/scorecard_process.cc`: the card's critical path now goes through an arm that waits for
  another arm's step when a third arm waits for it to pass. The line's bay of 8 had a rail arm
  holding its rail for the strap; before this change the card stopped with an error.
- New layouts `rover_cell_line_q_strap{,_m8}` (`make_line_strap.py`; `--base` takes another line),
  plans, physics records, bounds, cards and the fault record. Mass rows: the QST50-90CT (5.8 kg,
  published) and the foot with its socket (1.0 kg, ours) on platform b. The foot's price row is in
  `docs/site-cost/prices.csv`.

## What is left open

- The reaction foot is drawn nowhere. A planner that fixes the tool's spin at the strap bolt would
  let the foot be checked for clearance.
- B3 (W6 with a dynamic magnification of 2) has a margin of only 1.03. Dynamic response stays
  outside every static figure here.

---

# The rail's strap in service: an M10 strap at 52 N m holds the rail at design wind (task 508)

Task 489 found that the strap clamping each rail to the round tube slips in service (margin 0.33
on 489's reading of design wind: cn 0.85 at d/4 on a flat module, 1,376 N m), and that the tab
in the tube's hole stops only 202 N m. This task puts published wind-tunnel and code moment
coefficients in place of the d/4 reading (R1), surveys how published round-tube trackers hold
their rails (R2), derives the hold of five options that use only the tube's existing hole (R3),
and chooses one (R4). It is a decision on paper. Nothing on `main` changes; a later task lands it.

`python3 -I docs/rover-cell-strap-hold/hold.py` prints every figure below (stdlib only).
Basis letters: **P** published (source named), **D** derived here, **E** ours.

## Decision

**Option O1: one strap per rail, as today, but with an M10 8.8 bolt at 52 N m (preload 26.0 kN,
23.4 kN at −10 %), a 60 × 3.0 band, Ø12 strap pins and a 2.5 mm doubler on each web at the pins.**

| figure | value | limit |
|---|---|---|
| hold, floor (μ 0.20, torque −10 %) / design (μ 0.30, nominal) | **1,085 / 1,510 N m** | — |
| margin at R1's governing case W6 (712 N m), floor / design | **1.52** / 2.12 | 1.5 |
| today's strap at W6, floor / design | 0.64 / 0.90 | 1.5 |
| seconds | strap step +0.71 s; +1.43 s a bay; **+0.18 s a module** (bay of 8), mix 16.48 → **16.66 s** | 18.0 s |
| product mass | **+0.354 kg a rail, +3.54 kg a bay of 9** (438.3 → 441.8 kg) | — |
| platform mass | platform b **+3.3 kg** (two nutrunners, 4.66 kg against the model's 3.0): 6,415 kg | 10,700 kg |
| tightenings at the rail station | unchanged: one a rail, same arm, same approach | — |

The station's nut arms change their tool from a QST34-20CT class nutrunner (4–20 N m) to a
QST42-70 class (14–70 N m, 450 r/min; angle head QST42-70CTV 4.66 kg) [P Atlas Copco]. Its
socket must take the reaction on the strap's ear: 52 N m is 1.85 times the KR 10's joint-6
torque in our model (28.0 N m, `models/kr10_r1100_2.xml`). Today's 17.6 N m is 0.63 of it.

**Fault kinds that could rise.** None of the count's kinds model the bolt's torque or the
strap's clamp: rails are held where they are let go, per 489 R5. So the count would not move. In
the real cell, three risks:
- *Motor at its limit* on the nut arm, if the reaction is not taken on the ear.
- *Rail roll at tightening.* The pins' tension imbalance from the bolt's play grows with the
  preload. 265 measured ≤ 0.12° at 11.0 kN; scaled linearly that is ≤ 0.28° at 26.0 kN [E],
  under 0.5°.
- *The tube wall under the band.* On the thinnest wall in use, 2.2 mm, this has margin 1.20.

## R1: the moment about the tube on one rail, from published coefficients

One interior rail carries half of each of its two modules: M = C_M · q · c² · w, with chord
c 2.382 m and width w 1.134 m. At the site's design gust (489's: AS/NZS 1170.2 region A V500
45 m/s × M_z,cat 0.91 = 41.0 m/s, q 1,006 Pa) this is **6,474 N m per unit C_M**. C_M is the
moment coefficient about the axis, normalised by q, chord² and width, as in each source below.
For AS/NZS 1170.2:2021 B.6's two zones (windward half Cp,w, leeward half Cp,l), C_M = ΔCp / 8 [D].

Mean coefficients are applied at the 3 s gust's pressure. This is the quasi-steady reading, the
one AS/NZS 1170.2 applies to its own coefficients. Peak coefficients referenced to the hourly
mean are brought to the gust by Peterka's gust factor squared (1.6²).

| id | case | C_M | N m | today floor / design | source or derivation |
|---|---|---|---|---|---|
| W1 | stow 0°, first row, wind θ 0°: B2 0.45 − A2 0.10 | 0.044 | 283 | 1.62 / 2.26 | P AS/NZS 1170.2:2021 App. B.6 "Solar panels", tables as reproduced in Zaracho 2025 (JCU PhD thesis) Table 2.2; D ΔCp/8; Ka = Kl = 1 |
| W2 | stow 0°, first row, θ 180°: A2 −0.55 − B2 −0.20 | 0.044 | 283 | 1.62 / 2.26 | P as W1, Table 2.3; D as W1 |
| W3 | stow 0°, mean C_M, Taylor & Browne 2020 | 0.050 | 324 | 1.42 / 1.97 | P JWEIA 197:104056, via Zaracho 2025 Table 4.1; quasi-steady |
| W4 | stow 0°, mean C_M, Zang et al. 2023 | 0.090 | 583 | 0.79 / 1.10 | P via Zaracho 2025 Table 4.1 (Cárdenas-Rondón et al. 2023: 0.085); quasi-steady |
| W5 | stow 0°, peak c_MHy 0.20–0.22 on mean q (heliostat in stow) | 0.086 | 556 | 0.83 / 1.15 | P Pfahl 2018 (TU/e PhD thesis) Table 1 (Peterka & Derickson 1992: 0.2) and Table 7 (0.18–0.22); D ÷ 1.6² |
| **W6** | **stow at −10° to +5°, first row, the largest section's mean C_M** | **0.110** | **712** | **0.64 / 0.90** | P Chen et al. 2026, Appl. Sci. 16:4843, Fig. 7a: the R1 mean is 0.0997 at its peak and the largest of 14 sections is about 0.11 (read from the figure, ±0.005); quasi-steady |
| W7 | operating at 20° up to the stow trigger, 16.7 m/s gust | 0.025 | 162 | 2.84 / 3.96 | P Zaracho 2025 Table 4.1 (the rigid model's 0.15 at 20°, the largest); P Sandia PVPMC 2024 slides: a sensor stow at a 37.3 mph gust; D × (16.7/41.0)² |
| W8 | operating at 30° up to the stow trigger: A1 −1.60 − B1 −0.80 | 0.017 | 108 | 4.26 / 5.93 | P AS/NZS B.6 (θ 180°, 30°); D as W7 |

**Governing case: W6, 712 N m**, a stowed tracker near flat in the first row, at the site's
design gust. The basis is the only published sectional figure found: one module's moment is a
section's, not a wing's average. It covers stow at 0° with the tracker's stow tolerance and its
twist (−10° to +5°), and it is the largest of the stow cases W1–W6. Two cross-checks:
- AS/NZS 1170.2's own coefficients for fixed panels give 283 N m flat.
- Three tracker wind-tunnel means at 0° give 324–583 N m.

Under 306 N m (459 / 1.5), today's strap would pass. Only W1–W3 are under it, so the strap as it
is does not pass, and the task goes on to R3.

**It replaces 489's d/4 reading.** That reading is C_M 0.2125, 1.93 times W6. A centre of
pressure a quarter chord off the axis is a plate's at small angle with its full normal force; the
measured trackers do not reach that together. 489's S5–S6 are kept as bounds, with three more:

| id | bound (not the governing case) | C_M | N m | O1 floor / design | source |
|---|---|---|---|---|---|
| B1 | failed stow: 20° at design wind | 0.150 | 971 | 1.12 / 1.56 | P Zaracho 2025 Table 4.1 (rigid 0.15) |
| B2 | stow at a high tilt (40–52°) at design wind | 0.140 | 906 | 1.20 / 1.67 | P Zaracho 2025 Table 4.1 at 40° (Taylor & Browne 0.14); Sandia PVPMC 2024 (52° stow) |
| B3 | W6 with a dynamic magnification of 2 | 0.220 | 1,424 | 0.76 / 1.06 | P Pfahl 2018 §1.3 (≈2 on conventional structures; Vásquez-Arango 2015); Chen 2026: peak/mean 1.85–2.41 |
| S4 | 489's S4: cn 0.85 at d/4 | 0.2125 | 1,376 | 0.79 / 1.10 | 489 |
| S5 | 489's S5: −2,400 Pa at d/4 | 0.596 | 3,861 | 0.28 / 0.39 | 489 |
| S6 | 489's S6: +5,400 Pa at d/4 | 1.342 | 8,686 | 0.12 / 0.17 | 489 |

Chowdhury, Sauder & Banks 2022 (CPP) found that a torque tube under the modules raises a
tracker wing's peak moment at 0° by about 40 % in the perimeter row and 30 % inside. W6 is a
tracker model and W1 a fixed panel's code table. This is one reason W1 is not taken as
governing.

## R2: how round-tube trackers hold their rails in published designs

| source | means against turning on the tube | published rating |
|---|---|---|
| Nextracker NX Horizon 2.4.1 Short Rail installation manual PDM-000176 Rev E, 2022 ([S7], `bay/sources.md`) | the rail's tab in the tube's factory-drilled alignment hole (one a rail, facing up); a strap closed under the tube by one bolt, 13 ft-lb (17.6 N m) | none |
| Nextracker sell sheet, First Solar Series 6 mounting, 2017 | rails "self-align and self-position on torque tubes"; one fastener per rail | none |
| Nextracker (Nextpower) US 2023/0246589 A1, "Rapid clamping systems for solar trackers" | two straps round the tube, an M6 bent T-bolt and trunnion; a strap connector as a **sliding bearing surface** between straps and tube; a saddle protuberance pressing on the tube | none |
| Nextracker (Nextpower) US 12,218,625 B2, "Clamp assembly for solar tracker" | a **key on the saddle in a notch in the tube**; a U-bolt sandwiches the tube; "desirably torqued" | none |
| Sun and Steel Solar US 11,569,780 B2 | purlins on the tube's sides, one cinching strap with one bolt, round-on-round friction. Its background: older round tubes had **factory-attached tabs**, at extra cost | none |
| R. B. Dally US 10,845,092 B2 | a half-round strap with two bolts; a **rough, jagged saddle that bites** the tube; a groove over the tube's **seam weld** as the mechanical stop. Notes that "most single axis trackers use a non-circular torque tube" and that round tubes get "discrete tabs or raised tracks" | none (allows "a limited amount of slip") |
| Supplier page (energy-xprt, torque tube for trackers) | tubes are round, square, pentagonal, octagonal or D-shaped: the flats carry the turn | — |
| 3M Friction Shims data sheet | diamond-coated shim, μ × 3–5; needs ≥ 50 MPa contact for full effect | μ typical only, "not for specification" |

**Reading.** No maker publishes a rail clamp's moment rating. Round-tube designs hold a rail by
one of three means:
- friction from a strap: NX, Sun and Steel;
- friction plus a positive feature on the tube: a tab in a hole (NX), a key in a notch (Nextracker
  '625), the seam weld (Dally), welded tabs (older designs);
- a tube with flats (most other trackers).

Our tube offers only its hole. The seam weld's place is not controlled on a bought tube.

## R3: options that use only the tube's existing hole

Hold "floor" means μ 0.20 (EN 1090-2 class D) at the torque's −10 %. "Design" means μ 0.30 (RCSC
class A, galvanized) at nominal torque. Both use 489's slip model, generalised to separate band
and saddle friction (it reproduces 459 / 639 N m). Seconds use the committed v62 plan (bay 1).
The nut arm has 0 / 5.4 / 5.7 / 6.2 / 0 s of room at the five stops of a bay, so a strap step
longer by d adds Σ max(0, d − room) a bay [D from the plan; E reading; a planner run settles it].

| id | option | hold floor / design, N m | margin at W6 | kg a rail (a bay) | station change | s a module (bay of 8) | basis |
|---|---|---|---|---|---|---|---|
| O0 | today: one M8 strap, 17.6 N m | 459 / 639 | 0.64 / 0.90 | 0 | — | 0 | 265, 489 |
| **O1** | **one M10 8.8 strap at 52 N m, band 60 × 3.0, Ø12 pins + doublers** | **1,085 / 1,510** | **1.52 / 2.12** | **+0.354 (3.54)** | same one tightening; QST42-70 class tool, reaction on the ear; +0.71 s a strap | **+0.18** | D preload T/(K d), K 0.20 [P Shigley]; P tool speed and mass (Atlas Copco); E band length 0.38 m, +0.1 s final step |
| O1b | one M12 8.8 strap at 84 N m, band 80 × 3.0 | 1,461 / 2,033 | 2.05 / 2.86 | +0.613 (6.13) | QST50-90 class tool (20–90 N m [P]; 6 kg E) | +0.16 | as O1 |
| O2 | two M8 straps a rail | 918 / 1,278 | 1.29 / 1.79 | +0.45 (4.5) | a second tightening a rail: +7.15 s | **+2.31: mix 18.79, over the 18.0 gate** | D 2 × O0; P strap set 0.45 kg (287) |
| O3 | toothed saddle that bites the zinc (Dally '092), M8 strap | 730 / 811 | 1.03 / 1.14 | ≈0 | none | 0 | μ_saddle 0.50 as a stand-in (EN 1090-2 class A, blasted). No published μ for a toothed saddle. It would need **μ_saddle 0.87** for 1.5 |
| O4 | tab locked by two wedges driven into the hole's gaps after the strap; 3.0 wall | 945 / 1,124 | 1.33 / 1.58 | +0.02 (0.2) | two wedge drives a rail (+4.3 s), a second tool | +1.08 (mix 17.56) | D friction + the wedge's bearing: 6 mm chord × wall × 1.5 f_y (287 T2's rule) × r; E times |
| O4 | the same on a 2.2 wall | 815 / 995 | 1.14 / 1.40 | as above | as above | as above | as above |

Preload is the strap's only strong lever. The hold is linear in it, while more friction is
partly lost to the band's capstan, since higher μ leaves less tension at the pins. A friction
strap needs a nominal **25.6 kN** for 1.5 at W6. O1 gives 26.0 kN.
- **O2** doubles the hold but not enough, and its second tightening breaks the cycle-time gate.
- **O3** rests on a friction figure nobody publishes.
- **O4**'s stop is the tube wall's bearing, the same limit as 489's tab, and it varies with the
  wall chosen per project (2.2–4 mm).

## R4: the choice and its checks

**O1** is the cheapest option that reaches 1.5 at the governing case: 1.52 at the floor, 2.12 at
design. It costs 0.18 s a module, 3.5 kg a bay and 3.3 kg on platform b. The strap's own checks
use 287's S1–S3 form, at preload +10 % plus one side's uplift, 3,242 N:

| check | load | capacity | margin |
|---|---|---|---|
| band gross section, 60 × 3.0 S350 | 31,842 N | 63,000 N | 1.98 |
| band net section at the Ø11 bolt hole (0.9 f_u A_net / 1.25) | 31,842 N | 44,453 N | 1.40 |
| tube's ring compression under the band, 2.2 wall (T / (w t)) | 241 MPa | 290 MPa | **1.20** |
| the same, 3.0 wall | 177 MPa | 290 MPa | 1.64 |
| each pin, Ø12 in 2.5 web + 2.5 doubler (287 S3's bearing scaled), μ → 0 bound | 31,842 N | 42,000 N | 1.32 |
| M10 8.8 preload / proof load 33.7 kN | 26.0 kN | 33.7 kN | 77 % of proof |

What O1 does not cover is printed against the bounds: failed stow at 20° gives 1.12, a high-tilt
stow 1.20, and a dynamic magnification of 2 gives 0.76. If the owner reads failed stow as
governing, **O1b (M12 at 84 N m) reaches 1.50 at B1** for 0.16 s a module and 6.1 kg a bay. This
needs a heavier tool (QST50-90 class) and the band's ring compression on a 2.2 wall checked
again.

## R6: the bench test that would settle O1's hold (the owner's to fund)

- **Specimen:** one 790 rail with O1's strap, on 1.0 m stubs of the galvanized tube, 124 × 2.2
  and 124 × 3.0, as delivered (not cleaned). Tightened by a QST42-70 class nutrunner to 52 N m
  −10 % (46.8 N m), reaction on the ear.
- **Fixture:** the stub clamped at both ends against turning (V-blocks and end plates). Moment applied to the rail by an actuator through a load cell at X = 0.395 m. Roll
  measured by an encoder or inclinometer on the rail; strain gauges on the band and on the
  tube's wall under it.
- **Pulls:** 10 on each wall, a new strap and a fresh stretch of tube each, monotonic to 0.5°
  of slip. Then 3 on each wall after 10,000 cycles of ±50 % of 712 N m (vibration and creep).
  Also 3 pulls of today's M8 strap, to measure μ in place of EN 1090-2's 0.20.
- **Pass:** the moment at 0.1° of slip, mean − 2 s.d., is ≥ **1,068 N m** (1.5 × 712) on both
  walls, before and after cycling; no yield of the tube wall under the band (gauge < f_y); band
  and pins without yield.

## R7: the tab's thickness

**2.5 mm.** 287 lances the tab from the 2.5 mm saddle plate (`docs/rover-cell-rail-790/README.md`,
"Tab ... 2.5 (Y) ... lanced from the saddle plate"). A lanced tab cannot be thinner than its plate
without coining, and 489's strength figures (tab shear, wall bearing, 202 N m) already use 2.5.
The code's `kTabThickness` 0.002 in `bay/bay_hardware.h` computes the play. Its comment still
puts the tab on a web (`kTabOffsetY`), not on the saddle plate: the landing task should set it to
0.0025. At 2.5 mm, 489's figures change as follows:

| figure (10 mm tab) | at 2.0 (code) | at 2.5 (drawing) |
|---|---|---|
| play across | ±1.928 mm | ±1.887 mm |
| play along | ±3.899 mm | ±3.649 mm (the joint's budget is ±3.65; holes along 2.50 at worst: still inside) |
| centred stop | 1.78° | 1.74° |
| least room across, class 1 / class 2 (489's widest excursions 1.673 / 1.067 mm) | 0.255 / 0.861 mm | **0.214** / 0.820 mm, still > 0: no `rail_roll` fault expected (not recounted) |
| 12 mm tab's play across | ±0.928 | ±0.887 |
| the tab's stop | 202 N m | 202 N m (unchanged: 489 used 2.5) |

## What this leaves open

- W6 is read from a figure (±0.005 in C_M, ±30 N m). It is one wind tunnel's first row, at a
  1:30 scale and a 2.187 m chord. Our module chord is 2.382 m. The section-to-module step
  assumes a module's moment equals its section's.
- μ on galvanizing is read from bolted-joint classes (0.20 / 0.30), not measured. R6 measures it.
- AS/NZS 1170.2 B.6's local pressure factor K_l was taken as 1.0: the clause itself (paywalled)
  was not read, only the thesis's reproduction of its tables.
- O1's seconds come from the plan's room, not from a new plan. The rundown uses the tool's
  published speed and our 15 mm of free thread.
- Dynamic response (torsional galloping, buffeting) is outside every static figure here. B3
  bounds it. AS/NZS 1170.2 itself defers trackers' dynamics to specialist advice.

## Sources

- AS/NZS 1170.2:2021, App. B.6, Solar panels (net pressure coefficients); tables as reproduced in
  D. Zaracho, *Wind loading and response of solar tracker arrays*, PhD thesis, James Cook
  University, 2025 (researchonline.jcu.edu.au/89345), Tables 2.2, 2.3, 4.1.
- T. Chen et al., "Experimental Study on Wind-Induced Vibration of Single-Axis Solar Tracker",
  *Appl. Sci.* 16 (2026) 4843, doi:10.3390/app16104843, Figs. 7, 8, 18–20.
- A. Pfahl, *Wind loads on heliostats and photovoltaic trackers*, PhD thesis, TU Eindhoven, 2018
  (pure.tue.nl), Tables 1 and 7, §1.3.
- Z. J. Taylor, M. T. L. Browne, *JWEIA* 197 (2020) 104056 (through Zaracho Table 4.1).
- T. Chowdhury, H. Sauder, D. Banks, "Effect of solar panel support structure on the wind loading
  of horizontal single-axis trackers", CPP, 2022 (cppwind.com).
- Sandia / PVPMC 2024, "Energy impact of different solar tracker wind stow strategies" (slides).
- Patents: US 2023/0246589 A1, US 12,218,625 B2 (Nextracker); US 11,569,780 B2 (Sun and Steel
  Solar); US 10,845,092 B2 (Dally). Nextracker manual PDM-000176 Rev E [S7] and its 2017 sell sheet.
- Atlas Copco QST product pages: QST42-70CUTV (14–70 N m, 450 r/min), QST42-70CTV-P13 (4.66 kg),
  QST50-90 (20–90 N m); 3M Friction Shims technical data sheet.
- Task 489 `docs/rover-cell-rail-tab/`, 287 `docs/rover-cell-rail-790/`, 265 `bay/strap_clamp.h`.
