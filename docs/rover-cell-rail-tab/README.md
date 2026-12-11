# The rail's tab: 10 mm, decided by the faults and by what holds a rail round the tube (task 489)

Task 428 held each rail level at its place while its strap is tightened and found that with tube
holes drilled to EN 1090-2 class 1 (±2 mm; no tracker maker publishes its hole tolerance) the
12 mm tab still leaves `rail_roll` faults, while a 10 mm tab (10 x 2 x 6) leaves none. What a
narrower tab gives up is the stop in roll should the strap's clamp slip. This task derives the
strap's slip moment and the moments a rail sees (R1), what the tab does when the strap slips (R2),
counts the chosen line with each width at both hole classes (R3), and makes 10 mm the rail's tab
and the count's default (R4).

## Decision

**The rail's tab is 10 mm** (`bay/bay_hardware.h` `kTabWidth`; the count's default; `--tab 12`
kept as the variant). It rests on:

| margin | 10 mm | 12 mm | limit |
|---|---|---|---|
| `rail_roll` faults, class 1 holes (153 modules) | **0** | 19 (124.2 / 1,000) | 0 |
| `rail_roll` faults, class 2 holes | **0** | 0 | 0 |
| tab across, least room, class 1 / class 2 | **0.256** / 0.861 mm of 1.928 | 0.060 / 0.058 of 0.928 | > 0 |
| rails' relative roll, largest, class 1 / class 2 | **0.066°** / 0.019° | 1.152° / 0.182° | 0.5° (427) |
| strap's slip margin, assembly (all loads at once) | 2.3 floor / 3.2 design | same | 1.5 |
| strap's slip margin, service at the site's design wind | **0.33 floor / 0.46 design** | same | 1.5 |
| the tab's stop if the strap slips | 202 N m at 1.78° (centred) | 202 N m at 0.86° | — |

**Why the constraint (keep 12 mm) does not apply.** It asks to keep 12 mm if the strap's slip
margin is under 1.5 *and* the 10 mm tab lets a rail pass 0.5° of relative roll where the 12 mm
one does not. The first holds in service (below). The second does not at R1's loads: where the
strap slips (the site's design wind, S4-S6), the moment beyond the slip is 3.6 to 40 times what
either tab can carry (202 N m, set by the tube wall's bearing, the same at both widths), so the
rail turns past 0.5° with either tab. A 12 mm tab would hold a slipped rail at its stop only for
static moments between the slip and the slip plus the stop (459-661 N m at the floor: gusts of
23.7-28.4 m/s at the module), and even there it stops 72-88 % of rails beyond 0.5° (its stop is
0.31-1.40° from where the station leaves a rail). Reading: the tab is not a roll stop that keeps
427's rule at either width; the strap is the only hold, and it is short in service. That is a
finding about the strap (below, "What this leaves open"), not a reason to keep the faults the
12 mm tab gives at class 1.

## R1: the strap's slip moment and the moments on a rail

`python3 -I docs/rover-cell-rail-tab/tab.py` prints every figure below.

**Slip moment (derived).** The clamp is 265's (`bay/strap_clamp.h`): the M8's preload
F = T / (K d) = 17.6 / (0.20 x 0.008) = 11.0 kN (13 ft-lb [S7], K 0.20 zinc-plated, Shigley
table 8-15); low 9.9 kN at the torque's -10 %. The band wraps a quarter turn each side from the
ears to the pins (pins at the webs' lower edge, 44 mm above the axis, on the band's radius 63.25:
the legs leave the tube at its equator; wrap 90.0°). Tightening slides the band towards the ears,
so the tension falls from F at the ears to T_p = F e^(-μ π/2) at each pin (265's capstan). When
the rail turns, rail, saddle and band turn on the tube together; two derivations of the moment at
which they slip:

- (a) gross slip with the band's length held: the band then carries T1 = T2 e^(μπ) with the same
  integral of tension N_b = 2F (1 - e^(-μπ/2)) / μ, so it resists μ r N_b; the saddle takes
  T1 + T2 down and resists μ R (T1 + T2);
- (b) the pins' belt: the pins' tensions shift but keep their sum 2 T_p (the band near the ears not
  mobilised): r 2 T_p tanh(μπ/2) + μ R 2 T_p.

The slip moment is the lower, (b) in every case:

| μ (band and saddle on the galvanized tube) | source | F 11.0 kN | F 9.9 kN |
|---|---|---|---|
| 0.20 | EN 1090-2:2018 Table 18, class D (surfaces not treated) | 510 N m | **459 N m (the floor)** |
| 0.30 | RCSC 2020 §5.4 / AISC FAQ 6.7: hot-dip galvanized faying surfaces are Class A, 0.30 | **639 N m (design)** | 575 N m |
| 0.61 | 265's capstan figure (the physics scene's friction; not a published galvanized figure) | 719 N m | 647 N m |

**Loads** on an interior rail (half of each of its two modules; an end rail takes half), about the
tube's axis, and the margin = slip moment / load at the floor and at the design value:

| id | case | moment, N m | margin floor / design | source or derivation |
|---|---|---|---|---|
| A1 | capture's side push, 25 N on the flange at the rail top | 3.1 | 148 / 206 | 443, `tack_capture_side` (SCHUNK AGE-F float, ≤ 25 N) x 124 mm |
| A2 | capture's up push, 46 N at a hole | 18.2 | 25 / 35 | 443 R1, `tack_capture_up` (≤ 46 N at μ 0.30) x 395 mm |
| A3 | rivet arm's seating push, 150 N at a hole | 59.2 | 7.7 / 10.8 | `tack_push_seat` (50-150 N, ours) x 395 mm |
| A4 | the rivet's set (8-16 kN pull) | 0 | — | `tack_set_peak`: reacted inside the tool, nose on the head (US 7,313,851 B2) |
| A5 | a module resting on one end of its rail | 135.1 | 3.4 / 4.7 | `kLargestAssemblyMoment`'s form on the 790 rail: 32.4 x 9.81 x 0.425 |
| A6 | the count's gust on a placed module before its rivets, 12 m/s | 118.1 | 3.9 / 5.4 | `wind_gust` cap 12 m/s, q 86.4 Pa; `wind_cn_flat_up` 0.85 at `wind_cp_chord` d/4 (EN 1991-1-4 7.3(6)) |
| A1-3+A6 | all at once | 198.7 | **2.3 / 3.2** | sum |
| A7 | the mandrel's break, 0-5 N s over 0.5-2 ms up at a hole | peak 7,900 | 0.06 (peak) | `tack_break_impulse`, `tack_break_time` (443, ours); a kick: the rail with its module (16.3 kg m²) turns **0.013°** at most, under the 0.31° the station keeps to either tab's stop (a bare rail, 0.355 kg m², would turn 0.61°: no rail is kicked without its module's flange on it) |
| S1 | -2,400 Pa uniform, module off centre by its 2.20 mm play | 14.3 | 32 / 45 | 283's rating x 2.701 m² x 2.20 mm (`bay/sources.md`, Tolerances) |
| S2 | +5,400 Pa uniform, the same | 32.1 | 14 / 20 | as S1 |
| S3 | in-plane shear, 4 x 190 N at the module plane | 94.2 | 4.9 / 6.8 | 282's shear a fastener (upper bound); 287's T1 |
| S4 | the site's design wind on the flat module | 1,375.7 | **0.33 / 0.46** | AS/NZS 1170.2 region A V500 45 m/s x M_z,cat 0.91 (TC2, z ≤ 3 m) = 41.0 m/s, q 1,006 Pa; the count's cn 0.85 at d/4 |
| S5 | -2,400 Pa as one resultant at d/4 | 3,860.5 | 0.12 / 0.17 | EN 1991-1-4 7.3(6)'s eccentricity on the whole rating (a bound) |
| S6 | +5,400 Pa as one resultant at d/4 | 8,686.2 | 0.05 / 0.07 | as S5 |

In assembly the strap holds with 2.3 at the floor with every push and the gust at once; only the
mandrel's kick passes the slip moment, for at most 2 ms, and turns a rail and its module 0.013°.
In service a uniform load (the module's rating as 283's joint reads it) puts almost no moment on a
rail (S1-S3, margin ≥ 4.9), but wind on a flat module does: its centre of pressure is a quarter
chord off the tube (the same rule the count's gusts use), and at the site's design wind the strap
slips (0.33 at the floor, 0.46 at μ 0.30).

## R2: what the tab carries when the strap slips

The tab's stop is the smaller of its shear and the tube wall's bearing, in 287's form (tab 2.5
thick on the saddle plate, S350 f_y/√3; the 3.0 wall at 1.5 f_y of A500 grade B's 290 MPa):

| tab | play across | stop centred / from where the station leaves it | tab shear | wall bearing | stop force, moment |
|---|---|---|---|---|---|
| 12 mm | ±0.928 mm | 0.86° / 0.31-1.40° | 6,062 N | 3,262 N | 3,262 N, **202 N m** |
| 10 mm | ±1.928 mm | 1.78° / 0.31-3.25° | 5,052 N | 3,262 N | 3,262 N, **202 N m** |

The station keeps 0.34 mm of the play (`rail_hold_keep`) to the stop on each side, so after a slip
a rail reaches its stop no sooner than 0.31° at either width; 0.5° is 0.541 mm of room.

| case where the strap slips | moment beyond the slip (floor / design) | tab force needed | 12 mm | 10 mm |
|---|---|---|---|---|
| S4 site design wind | 917 / 737 N m | 14.8 / 11.9 kN | overrun | overrun |
| S5 -2,400 Pa at d/4 | 3,401 / 3,222 N m | 54.9 / 52.0 kN | overrun | overrun |
| S6 +5,400 Pa at d/4 | 8,227 / 8,047 N m | 132.7 / 129.8 kN | overrun | overrun |
| A7 mandrel kick | turns 0.013° | not reached | not reached | not reached |

- **What the 10 mm tab loses:** the angle of its stop (1.78° against 0.86° centred) and 17 % of
  the tab's own shear (5.05 against 6.06 kN), which does not bind: the wall's bearing (3.26 kN)
  sets the stop at both widths. In the one band where a stop would hold a slipped rail (static
  459-661 N m at the floor, 639-841 at design), the 12 mm tab keeps 12 % (class 2 holes) or 28 %
  (class 1) of rails within 0.5°, the 10 mm tab 0 % or 2 %.
- **Also lost:** with the 12 mm tab a rail anywhere in its play was inside its modules' pins'
  play (0.86° and 2.61 mm against 1.02° and 3.65); at 10 mm it is not (1.78°, 3.90). On a
  `rails_held` line the station holds each rail level at its place and the count checks the pins
  against each rail as held (pins across and the joint along: 0 faults at both classes), so this
  matters only to a line that lets rails go before their straps: task 260-263's unclamped rails
  were studied on the 12 mm tab, and their scenes keep it (`bay/locate_scene.h`,
  `kUnclampedTabWidth`). Such a line would need the 12 mm tab back.

## R3: the counts

Line Q docked (`rover_cell_line_q_dock`, v62, chosen), seed 1, 153 modules, on `main` at
e0af2a88 with the rail station level and `rail_hold_keep` 0.34; class 1 is
`--scale tube_hole_round=2 --scale tube_hole_along=2`:

    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5 [--scale tube_hole_round=2 --scale tube_hole_along=2] [--tab 12]

| holes | tab | faults | per 1,000 | `rail_roll` | other hole kinds | other faults | tab across (room) | relative roll, largest |
|---|---|---|---|---|---|---|---|---|
| class 1 (±2) | **10 mm** | 21 | 137.3 | **0** | 0 | 15 look_retried, 4 tack_corner_lift, 2 tack_hole_moved | 1.673 of 1.928 (0.256) | 0.066° |
| class 1 (±2) | 12 mm | 40 | 261.4 | **19** (124.2 / 1,000) | 0 | the same 21 | 0.868 of 0.928 (0.060) | 1.152° |
| class 2 (±1) | **10 mm** | 21 | 137.3 | **0** | 0 | the same 21 | 1.067 of 1.928 (0.861) | 0.019° |
| class 2 (±1) | 12 mm | 21 | 137.3 | **0** | 0 | the same 21 | 0.870 of 0.928 (0.058) | 0.182° |

The faults that are not of a hole kind are the same at every width: 15 look retries at the table's
1 % miss a try (431: read the headline at `--look-miss 0`) and 6 in the tacked stage (454). The
tab changes only the hole kinds. The line's committed record before this task was 15 (98.0 a
1,000): it was counted before 454 put the tacked stage into the count; the 6 tacked-stage faults
are 454's, not the tab's (the 12 mm tab counts the same 21 at class 2). The committed record (`rover_cell/faults/rover_cell_line_q_dock.json`)
is the class 2 count at the 10 mm default, written with `--write` on this tree. The four counts'
text is in `counts/` (`c1_t10.txt` = class 1, 10 mm, and so on; the 10 mm counts were run with
`--tab 10` before the default changed; class 1 again at the new default printed the same text).

Gates: no layout, plan or mass changed (the tab is 0.2 g lighter a rail, not in the mass model):
`score_layout -- rover_cell_line_q_dock` on this tree passes every gate: 16.482 s a module
over the mix (< 18.0), platforms 7,229.5 / 6,412.1 kg (≤ 10,700), least clearance 0.053 m, motor
torque 0.9112 ≤ 0.93, 0 check rows failed.

## R4: what changed

- `bay/bay_hardware.h`: `kTabWidth` 10 mm, the play ±1.928 across and ±3.899 along (so the rail
  gate a new `run_physics` record carries is wider; committed physics records keep theirs).
- `physics/rail_hold.h`, `physics/fault_count.h`: the count's tab defaults to `bay::kTabWidth`;
  `--tab 12` is the variant. `kpi/rover_cell.py`: the KPI's record is at 10 mm, or at 12 mm when
  counted before this task (no `--tab` in its command), so older lines' records still stand.
- `bay/sources.md` (rail, tolerances), `docs/rover-cell-rail-790/rail.py` (tab 10 x 2.5 x 6:
  287's T1 margin 3.99 → 3.32), `layout/scorecard.md`; the unclamped-rail scenes keep 12 mm.

## R5: the strap's clamp in physics (not done)

Not done within the task: it would replace the hold-where-let-go weld on `rails_held` lines with a
joint about the tube that holds up to the slip moment (459-639 N m) and then slides with μ, plus
the tab as a contact stop. It would not change the count today: every load the count applies to a
rail (A1-A7) is below 0.44 of the floor's slip moment but the mandrel's kick, which turns a rail
0.013°. It matters once the count has service wind, which it does not.

## What this leaves open

- **The strap does not hold a rail in service at the site's design wind** (margin 0.33-0.46 on
  wind on a flat module with the centre of pressure a quarter chord off the tube), and no tab of
  this size can (202 N m). The reference's rail (NX, [S7]) uses the same 13 ft-lb on its clamp;
  it may rely on a tilted stow, a different clamp or a test figure we do not have. What would
  settle it: a bench test of the strap's slip moment on a galvanized tube stub (the owner's
  spend), and the moment coefficient of a stowed module (a wind-tunnel figure). A task to size the
  clamp (a second bolt, M10, or a positive lock) is recommended.
- μ for a band on a galvanized tube is read from bolted-joint slip classes (EN 1090-2, RCSC), not
  measured.
- 287's tab is 2.5 thick on the saddle plate while the play in the code is computed for 2 mm
  (±0.888 across for a 2.5 thick 12 mm tab, ±1.888 at 10 mm); left as found.
