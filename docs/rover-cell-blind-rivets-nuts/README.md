# Rover cell: rivets and nuts set without their own looks, or why not (task 499)

Task 498 found the rivet look from below (L3, 3.98 looks a module on line Q docked) furthest
from its miss target of all the cell's looks, and the nut look (L4, 1.12) next. This task asks
whether the rivet and nut arms can set from the poses the other looks already give, without
raising any fault kind, and adds a correlated retry to the count.

**Answer.** The rivet arm cannot: without L3 the count's rivet faults go from 0 to 28 in 153
modules (183 per 1,000), and `tack_hole_moved` rises from 2 to 7. The module maker's hole-row
spacing (`module_hole_rows`, ±2 mm published, ±1 mm a row) takes 65 % of the tip's variance
and is the largest term of 19 of the 28; the module's own set-down in physics (wind on the
held module) is the other 9. The nut arm: no fault kind rises at seed 1 (153 modules), but
its stack has no room (99 % of sockets within 1.000 mm of the 1.00 mm chamfer; the tightest
check 0.065 mm), and over 1,530 modules (`--reuse 10`) 4 sockets miss their nut (2.6 per 1,000 modules, 0.23 % of 1,710 nuts, every one by `nut_blind_bolt`) where with the look none can. So both looks stay; the lit design for the
rivet look is below (R5).

## How to run it

    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5 --threads 6 --skip-look rivet
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5 --threads 6 --skip-look nut
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5 --threads 6 --skip-look both
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5 --threads 6 --look-retry-repeat 0.25

About 11 minutes each at 6 threads on 8 cores (the `--reuse 10` count 36). `--skip-look` reads the stacks' own rows from
`rover_cell/faults/blind.csv` (each with its basis) and prints the stacks after the sensing
section. Neither option given, the count's text is byte-identical to `main` before this task
(diffed on the run below). `bazel test //physics:fault_blind_test` checks both options.

## The stacks without the look (R1)

The model (`physics/fault_blind.h`). With L3 the rivet arm sees the passage and only the
look's residual is left. Without it the arm sets at the hole where the module arm meant to put
the module: the module look (L2) saw the rails and the cell knows the module arm's aim, so L2's
own camera error does not enter, but everything between that aim and the passage does. Every
row's spread is 3 σ (normal) or a half-width (uniform); σ on each axis:

| Rivet term (tip, against `rivet_tip` 1.40 mm) | basis | across | along |
|---|---|---|---|
| `module_hole_rows` (±2, half a row) | published (Jinko drawing) | - | 0.577 |
| `module_hole_span` (±1 a hole, half at the passage) | ours | 0.289 | - |
| `rivet_blind_thermal` (KR 210 2.70 m + KR 10 1.10 m, 5 K) | derived | 0.147 | 0.147 |
| `rivet_crosstalk` | derived (349) | 0.123 | 0.123 |
| `module_hole_edge` | ours | - | 0.067 |
| `kr210_compliance` | derived | 0.055 | 0.055 |
| `rivet_in_nose` | ours | 0.050 | 0.050 |
| `kr210_approach` | ours | 0.040 | 0.040 |
| `rivet_blind_registration` (module arm to rivet arm) | ours | 0.033 | 0.033 |
| `kr210_repeatability`, `rivet_repeatability`, `rivet_compliance`, `rivet_float_return`, `kr210_crosstalk`, `rivet_blind_delta` | published / derived / ours | ≤ 0.020 | ≤ 0.020 |
| **the table's rows, RSS** | | **0.359** | **0.619** |
| from the count: physics' set-down along (up to −0.912 mm), its yaw at the hole, half the hole's offset from its slot across, a finish hole's move to the tip's entry | physics | | |

99 % of tips fall within 1.536 mm on the table's rows alone (Rayleigh on the mean variance):
**margin −0.136 mm against 1.40; tightest term `module_hole_rows`, 65 % of the variance.** The
count agrees: the least room is −0.680 mm (tip 2.080 mm, bay 8 hole 15). Dropped with the look:
`rivet_hand_eye`, `rivet_arm_error`, `rivet_trueness`, `rivet_fit`, `rivet_slot_edges`,
`rivet_thermal` (the look's rows), and `kr210_trueness`, `kr210_fit` (L2's: the aim is known).
The unknown terms were taken optimistic (registration 0.10 mm, 5 K between re-references): the
answer does not rest on them, since `module_hole_rows` alone (σ 0.577 mm along) and physics'
set-down cause every one of the 28 rivet faults.

| Nut term (socket, against `nut_socket` 1.00 mm) | basis | vertical | along |
|---|---|---|---|
| `nut_blind_bolt` (M8 in its 9.0 mm hole, ISO 273 medium) | derived | 0.289 | 0.289 |
| `nut_blind_thermal` (KR 20 1.81 m + KR 10 1.10 m, 5 K) | derived | 0.112 | 0.112 |
| `rail_arm_error` | ours | - | 0.100 |
| `rail_hand_eye` (L1's view of the tube's top: the rail sits on it) | derived | 0.068 | - |
| `rail_crosstalk` | derived | - | 0.065 |
| `nut_blind_web_hole`, `nut_blind_registration` | ours | 0.033 | 0.033 |
| `rail_trueness`, `rail_in_gripper`, `rail_repeatability`, `rail_fit`, `rail_thermal`, `rail_compliance`, `nut_repeatability` | derived / ours / published | ≤ 0.033 | ≤ 0.017 |
| **the table's rows, RSS** | | **0.323** | **0.336** |
| from the count: physics' rail against its hold, along | physics | | |

The nut arm sets where the rail arm holds the rail (it holds it while the strap is tightened):
along the tube the rail arm's own rows (not its look's), vertically the rail look's view of
the tube's top. 99 % within 1.000 mm: **margin 0.000 mm; tightest term `nut_blind_bolt`, 77 %
of the variance.** The count's least room: 0.065 mm (socket 0.935 mm, bay 10 nut 4).

## The count with and without each look (R2)

Line Q docked (v62, chosen), seed 1, 153 modules, `--look-miss 0` (the headline's reading).
Seconds a module: the scored mix (plans unchanged; a skipped look's capture time is not taken
off, so they are an upper bound).

| Looks | All faults | per 1,000 | Line stops | Faults by kind | Looks a module | s a module (< 18.0) |
|---|---|---|---|---|---|---|
| all (main) | 6 | 39.2 | 6 | `tack_corner_lift` 4, `tack_hole_moved` 2 | 8.92 | 16.482 |
| no rivet look | 38 | 248.4 | 38 | `rivet_nose_miss` 28, `tack_hole_moved` 7, `tack_corner_lift` 3 | 4.94 | 16.482 |
| no nut look | 6 | 39.2 | 6 | `tack_corner_lift` 4, `tack_hole_moved` 2 | 7.80 | 16.482 |
| neither | 38 | 248.4 | 38 | `rivet_nose_miss` 28, `tack_hole_moved` 7, `tack_corner_lift` 3 | 3.82 | 16.482 |

- **Rivet: not taken up.** `rivet_nose_miss` rises 0 → 28 (largest term `module_hole_rows` 19,
  physics' set-down along 9) and `tack_hole_moved` 2 → 7 (all "the hole from the entry to the
  break": the tacked stage's capture force follows the way the tip was off, so a tip set off
  centre drives the finish hole further). `tack_corner_lift` falls 4 → 3 only because modules
  stop earlier.
- **Nut: not taken up.** At seed 1 no kind rises (0 `nut_socket_miss` in 171 nuts; least room
  0.065 mm), but the stack has no room and the same count over 1,530 modules (each bay's
  physics serving 10 bays of draws, exact for these rows, which enter no physics) gives 4
  `nut_socket_miss`, line stops, all with `nut_blind_bolt` the largest term: the kind rises
  from 0 to 2.6 per 1,000. Beside it, for the owner: at the published 2D analogs (1-10 % a try,
  498) the nut look's own retries are 11-112 recovered faults per 1,000 modules, more than the
  2.6 line stops its removal costs; the count's rule (no kind may rise) and the headline's
  reading (miss 0) both keep the look. The lever is the bolt's play: a 8.4 mm close hole (ISO
  273 fine, ±0.2) would leave the socket about 0.4 mm of room (the rail is the owner's, out of
  this task's scope).

## Correlated retries (R3)

`--look-retry-repeat P`: after a miss, the next try misses with chance P whatever the rate (the
cause stays: a glint at that sun angle). Basis, derived from ISARC 2025's rebar-tying robot
(Table 1: first try 8.5 %, second 18.8 % of those, third 33 %): the excess over an independent
try is (0.188 − 0.085) / (1 − 0.085) = 0.11 and (0.33 − 0.085) / 0.915 = 0.27, so 0.11-0.27;
0.25 is near the top. Default 0: the headline does not change. Line Q docked, seed 1, 153 modules:

| Miss rate a try | repeat | Retried | Missed | Line stops | All per 1,000 | s a module |
|---|---|---|---|---|---|---|
| 0 | 0 / 0.25 | 0 / 0 | 0 / 0 | 6 / 6 | 39.2 / 39.2 | 16.482 / 16.482 |
| 0.1 % | 0 / 0.25 | 1 / 1 | 0 / 0 | 6 / 6 | 45.8 / 45.8 | 16.489 / 16.489 |
| 1 % | 0 / 0.25 | 15 / 14 | 0 / 1 | 6 / 7 | 137.3 / 137.3 | 16.580 / 16.594 |
| 5 % | 0 / 0.25 | 60 / 51 | 0 / 6 | 6 / 12 | 431.4 / 411.8 | 16.881 / 16.940 |

A correlated cause turns recovered retries into line stops: at 5 % a try, 6 looks are lost on
all three tries against none with independent tries (rate³ would give 1.25e-4 a look). All
faults fall slightly at 5 % only because the stopped modules make no later looks.

## A lit rivet look (R5, on paper, not in a layout)

The rivet look stays, so the case for it is a lit 2D look, as 498 found best supported:

| Item | What | Figure | Source |
|---|---|---|---|
| Light | Smart Vision Lights ODRD130-850, OverDrive ring, 850 nm, 42 mm bore (lens through it) | 24 V; 96 W peak in strobe, 9.6 W average at most (10 % duty); pulse ≤ 125 ms; 5,000 strobes/s; 325 g; −20 to 50 °C; IP50 | SVL ODRD130 datasheet, rev. 2019-08-02 |
| Band-pass | MidOpt Bi850 on the lens (BN850 the broader choice) | 845-860 nm, 33 nm FWHM, ≥ 88 % peak (BN850 52 nm; BP850 160 nm) | photonics.com buyers' guide; Stemmer Imaging listings |
| Polariser | a linear polariser on the ring, crossed with one on the lens, against glint off galvanised steel | each one loses 50 % of the light | 498 (library sensing.md) |
| Mass | ring 0.325 kg, filter and polariser ~0.02 kg, bracket ~0.10 kg | ~0.45 kg on a KR 10 (10 kg payload) | datasheet; the rest ours |
| Power | a rivet arm's light | 9.6 W average, 96 W (4 A) peak; four rivet arms 38 W average | datasheet |
| Capture time | the strobe is fired by the camera's exposure (≤ 1 ms of a 125 ms pulse allowed) | +0 s to the look's existing capture (ours: no extra settle) | datasheet; ours |
| Stow | on the rivet arm's tool beside the camera, inside a 130 mm ring; stows with the arm | no new envelope beyond the tool's (to be checked with the checker before a layout) | ours |
| Ambient in band | shaded scene ~17 klux; sun at 850 nm ~1 W/m²/nm, ~31 W/m² in 33 nm in full sun, ~5 W/m² shaded; the strobe ~30 W optical over ~0.1 m² at 0.35 m, ~300 W/m² | strobe ~60x the shade in band | derived (ASTM G173 order of magnitude; LED efficiency ~35 % ours) |
| Miss figure it rests on | 2D fastener detection lit by LEDs: recall 0.98-1.00 (1-2 % a try) against 0.90 unlit daylight | still 29-57x L3's 0.035 % target | Amosov et al., Sensors 22(9):3417, Table 2; FasteNet, arXiv 2012.07968 |

IP50 is not an outdoor rating: the ring needs a sealed window or an IP67 ring of the same
optics (not found with a datasheet here). The lit look narrows the gap but does not close it
(498): the rate a try that L3 must show is for a bench test (the owner's spend).

## Assumptions

- The rivet arm without its look goes to a taught pose for each hole of each bay type, shifted
  by the module arm's correction; its error over that short move is `rivet_blind_delta`.
- Thermal drift between re-references is 5 K over the arms' whole reach (aluminium's 23.1e-6/K,
  as the existing camera-chain rows); no published drift figure for these arms was found.
- The passage across is the overlap of the frame's 7.0 mm hole and the rail's 7.1 mm slot,
  its centre halfway between them; along, the frame's hole (inside the 13.5 mm slot).
- The nut sits on an M8 bolt through a 9.0 mm hole in the rail's webs, anywhere in the play
  (a square, so a little conservative); the socket's axis is the bolt's, so the rail's across
  error does not enter.
- With the nut look skipped, the rail's terms are drawn as the count draws the rail (the same
  draws as its tab's check), so a rail far off its aim moves its nut too.
