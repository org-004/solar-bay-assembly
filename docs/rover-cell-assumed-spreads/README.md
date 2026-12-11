# Which of the count's assumed spreads bring faults back on the held line (task 521)

The held line (`rover_cell_line_q_shaded_dock_seat_rails_hover_held`: v65 with every module held by
its arm until all four rivets are set, task 500, `docs/rover-cell-tack-choice/`) counts **0 faults in
153 modules** at a look miss of 0. 36 of the 78 rows of `rover_cell/faults/disturbances.csv` have basis
`ours`. This study asks which of them, and at what multiple of its spread, brings faults back, and so
which bench measurements would change the figure.

**Answer.** No `ours` spread brings a fault back below 3x. Only two things do, and neither is a
spread of ours: **how often a look misses** (no published rate; 1 fault in 153 already at 0.1 % a
try, 10 / 1,000 at 0.156 %) and **wet cup friction** (Schmalz's published 0.2-0.3, never measured on
the SAXM 100: the first slip comes at 0.150, below a worst need of 0.153). The derived wind gust brings
faults back once its gusts are scaled 1.25x (up to 15 m/s), past the 12 m/s where the table cuts them
and where task 500 counted 0 with every gust fixed: a matter of the cell's stop speed, not a bench. The single
`ours` row that faults at all is the nut arm's own error, at 5x (0 at 3x). **Bench money is best spent
on the looks' miss rate first, then on the SAXM 100's friction on wet glass**; no other `ours` row's
measurement would move the figure on this line.

## How it was counted

- Tree: `main` at `6a750087` (task 500's `7a276acf` and its publish commit, which changes no input of
  the count). `main` has since chosen v67 (`rover_cell_line_q_strap`, task 510: outer tack, not held);
  510 also made the rail's tab 2.5 mm thick, so the rail tab's play across falls 1.928 -> 1.887 mm. The
  nearest rail row (`rail_arm_error` at 5x) still has 0.402 mm of room there, more than the 0.041 lost.
- Every count: `count_faults rover_cell_line_q_shaded_dock_seat_rails_hover_held --slots 7.1x13.5
  --modules 153 --threads 6` with every `look_miss_*` row scaled to 0 (`--scale look_miss_rail=0`, and
  so on for module, rivet, nut, pallet, rover_stop): the count's own table at a look miss of 0, so that
  each sensitivity rerun is read at 0 too. `--look-miss 0,0.001,0.01,0.05 --look-target 10
  --look-retry-repeat 0.25` gives R3's look part from the same count. Byte-identical at any threads.
- R1: `--sensitivity --out` (seed 1, 97 min on 6 threads; 5 rows rerun in physics, each 26 min,
  the tube rows rails-only). R5: `--sensitivity-rows wind_gust,cup_friction_wet` at seed 2.
- R2, R3's friction and the multiples between half and twice: **a study patch, not landed**
  (`count_cases.patch`, to `physics/fault_count.cc`): `SBA_CASES="row*K;row=V|..."` reruns the count's
  faults after the base count with each case's rows scaled (`*`) or fixed (`=`), in physics again when
  a row enters it (the tube rows rails-only, as `--sensitivity` does), and writes each case's faults by
  kind, the grip's worst friction need and **every check's least room** (`margins`) to
  `SBA_CASES_OUT`. A `P:` case reruns only the opened pallets' stacks (task 487), the only place
  `module_lean` and `pallet_tilt` enter (`Draws::Real`). With no `SBA_CASES` the program is unchanged.
  Each case is exactly what `--scale ROW=K` (or `--fix ROW=V`) gives, without a new count of the
  physics a case does not touch: 93 cases in 22 min instead of ~90 counts.
- "The margin a row takes at 1x" is the check whose least room over the count moves most between the
  row at 0x and at 1x (the others as drawn), from the case texts.
- `--fix cup_friction_wet=V` adds V to the capture's centre 0.25: the friction is 0.25 + V in every
  bay judged wet (as drawn, `glass_wet` 0.1214 a bay) or, with `glass_wet=1`, in every bay.
- Rows **not** studied by a multiple, and why (R2 table): the 8 rows a look takes out (platforms,
  rover stop, pallet place, module lie) are never drawn (`Draws::Of` returns 0 for `corrected`); the
  wind's direction is already the whole circle; temperature, dust and base tilt are left out of the
  count; `tack_clamp` has no spread and `tack_push_seat` is left out; the six look-miss rows are R3.

`python3 -I docs/rover-cell-assumed-spreads/tables.py` reprints every table below from `counts/`
(`--check`: exit 0 when this file holds them).

| file in `counts/` | what |
|---|---|
| `s1_base.txt` | the seed-1 count's text (margins, looks sweep and target) |
| `s1_cases.txt` | R2's 70 outcome/physics cases and R3's 22 friction cases |
| `s1_pallet_cases.txt` | the pallets' stacks: `module_lean`, `pallet_tilt` at 0-5x, wind at half and twice |
| `s1_refine_cases.txt` | the wind at 1.25x and 1.5x (bays and pallets), wet friction at 1.5x and 3x |
| `s1_sensitivity.json.gz`, `.txt` | R1's `--sensitivity` record and text |
| `s2_sensitivity.json.gz`, `.txt`, `s2_pallet_cases.txt` | R5 (seed 2; its base count includes the pallets) |

## The tables

<!-- tables:begin -->
### R1: `--sensitivity`, seed 1, look miss 0

Seed 1: nominal 0 in 153 (seed 1; none)

| row | basis | enters | at half | at twice | at 0 |
|---|---|---|---|---|---|
| wind_gust | derived | physics:wind_gust | 0 (none) | 149 (collision 8, joint_closed 52, modules_touching 28, motor_clip 9, pins_across 52) | 0 (none) |
| cup_friction_wet | published | outcome:cup_friction | 0 (none) | 1 (grip_slip 1) | 0 (none) |

52 rows counted at half and twice change nothing (5 of them rerun in physics).

Pallet stacks (task 487's physics; `--sensitivity` does not rerun them): nominal 0 (none)

| row | basis | at half | at twice |
|---|---|---|---|
| module_lean | ours | 0 (none) | 0 (none) |
| pallet_tilt | ours | 0 (none) | 0 (none) |
| wind_gust | derived | 0 (none) | 24 (pallet_fallen 12, pallet_moved 12) |

R1's active rows between half and twice (seed 1; the wind's faults include the pallets' stacks):

| row | multiple | faults in 153 | per 1,000 | by kind |
|---|---|---|---|---|
| cup_friction_wet | 0.5x | 0 | 0.0 | none |
| cup_friction_wet | 1.5x | 0 | 0.0 | none |
| cup_friction_wet | 2x | 1 | 6.5 | grip_slip 1 |
| cup_friction_wet | 3x | 8 | 52.3 | grip_slip 8 |
| wind_gust | 0.5x | 0 | 0.0 | none |
| wind_gust | 1.25x | 19 | 124.2 | joint_closed 6, modules_touching 4, pallet_fallen 2, pallet_moved 1, pins_across 6 |
| wind_gust | 1.5x | 40 | 261.4 | collision 2, joint_closed 12, modules_touching 7, motor_clip 3, pallet_fallen 2, pallet_moved 2, pins_across 12 |
| wind_gust | 2x | 173 | 1130.7 | collision 8, joint_closed 52, modules_touching 28, motor_clip 9, pallet_fallen 12, pallet_moved 12, pins_across 52 |

### R5: R1's active rows at seed 2

Seed 2: nominal 0 in 153 (seed 2; none)

| row | basis | enters | at half | at twice | at 0 |
|---|---|---|---|---|---|
| wind_gust | derived | physics:wind_gust | 0 (none) | 158 (collision 12, joint_closed 52, modules_touching 27, motor_clip 15, pins_across 52) | 0 (none) |

Counted again and changing nothing at this seed: cup_friction_wet.

Pallet stacks (task 487's physics; `--sensitivity` does not rerun them): nominal 0 (none)

| row | basis | at half | at twice |
|---|---|---|---|
| module_lean | ours | 0 (none) | 0 (none) |
| pallet_tilt | ours | 0 (none) | 0 (none) |
| wind_gust | derived | 0 (none) | 46 (pallet_fallen 24, pallet_moved 22) |

### R2: each `ours` row's smallest multiple (1.5, 2, 3, 5) with a fault in 153, seed 1

| row | spread | enters | first fault at | faults there | at 5x | margin it takes at 1x: least room 0x -> 1x (5x), of limit |
|---|---|---|---|---|---|---|
| module_lean | 1.0 deg normal | pallet stack:take_look | none up to 5x | - | 0 | pallet_plate: 3.6132 -> 3.5259 (5x 3.2348) of 6.5 |
| pallet_tilt | 0.5 deg uniform | pallet stack:take_look | none up to 5x | - | 0 | no check's least room moves |
| platform_tilt | 0.25 deg uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| platform_place | 50 mm uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| platform_settlement | 20 mm uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| rover_stop_along | 100 mm uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| rover_stop_across | 100 mm uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| rover_heading | 1.0 deg uniform | corrected:looks | taken out by its look, never drawn: enters no check | - | - | - |
| pallet_place | 50 mm uniform | corrected:take_look | taken out by its look, never drawn: enters no check | - | - | - |
| module_lie | 5 mm uniform | corrected:take_look | taken out by its look, never drawn: enters no check | - | - | - |
| module_outline | 2.0 mm uniform | outcome:outline | none up to 5x | - | 0 | modules' gap: 8.4734 -> 7.5062 (5x 0.8895) of 0 |
| module_hole_edge | 0.2 mm normal | outcome:hole_edge | none up to 5x | - | 0 | no check's least room moves |
| tube_roll_held | 0.22 mm uniform | physics:tube_hole_round | none up to 5x | - | 0 | rail tab across: 0.9776 -> 0.8520 (5x 0.1347) of 1.9282 |
| rail_slot | 0.10 mm normal | outcome:rail_slot | none up to 5x | - | 0 | joint: 1.6375 -> 1.6014 (5x 1.4571) of 3.65 |
| kr210_approach | 0.12 mm normal | outcome:set_xy | none up to 5x | - | 0 | gate offset: 2.0021 -> 1.9287 (5x 1.6268) of 3 |
| kr210_look_yaw | 0.01 deg normal | outcome:set_yaw | none up to 5x | - | 0 | pins across: 1.4867 -> 1.4504 (5x 1.3051) of 1.95 |
| rail_arm_error | 0.30 mm normal | outcome:rail_xy | none up to 5x | - | 0 | rail tab across: 0.9645 -> 0.8520 (5x 0.4023) of 1.9282 |
| rail_in_gripper | 0.05 mm normal | outcome:rail_xy | none up to 5x | - | 0 | rail tab across: 0.8735 -> 0.8520 (5x 0.7661) of 1.9282 |
| rivet_arm_error | 0.21 mm normal | outcome:rivet_xy | none up to 5x | - | 0 | rivet tip: 0.8584 -> 0.7387 (5x 0.1441) of 1.4 |
| rivet_in_nose | 0.15 mm normal | outcome:rivet_xy | none up to 5x | - | 0 | rivet tip: 0.7810 -> 0.7387 (5x 0.4245) of 1.4 |
| rivet_slot_edges | 0.10 mm normal | outcome:rivet_xy | none up to 5x | - | 0 | no check's least room moves |
| nut_arm_error | 0.21 mm normal | outcome:nut_xy | 5x | 5 (nut_socket_miss 5) | 5 | nut socket: 0.7894 -> 0.6676 (5x -0.0957) of 1 |
| look_miss_rail | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| look_miss_module | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| look_miss_rivet | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| look_miss_nut | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| look_miss_pallet | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| look_miss_rover_stop | 0.01 - bernoulli | outcome:look_miss | R3 (rate, not a spread) | - | - | - |
| wind_direction | 180 deg uniform | physics:wind_direction | a direction: the whole circle at 1x, no multiple | - | - | - |
| temperature | 0 - none | left_out | not in the count (left out / no spread) | - | - | - |
| dust_packaging | 0 - none | left_out | not in the count (left out / no spread) | - | - | - |
| base_changing_tilt | 0 - none | left_out | not in the count (left out / no spread) | - | - | - |
| tack_break_impulse | 2.5 N s uniform | tack:break | none up to 5x | - | 0 | no check's least room moves |
| tack_break_time | 0.75 ms uniform | tack:break | none up to 5x | - | 0 | no check's least room moves |
| tack_clamp | 0 N none | tack:clamp | not in the count (left out / no spread) | - | - | - |
| tack_push_seat | 50 N uniform | left_out | not in the count (left out / no spread) | - | - | - |

### R3: wet cup friction, fixed for every bay (`--fix cup_friction_wet`), seed 1

| wet cup friction (fixed) | grip_slip, wet bays as drawn | per 1,000 | every bay wet | per 1,000 |
|---|---|---|---|---|
| 0.200 | 0 | 0.0 | 0 | 0.0 |
| 0.180 | 0 | 0.0 | 0 | 0.0 |
| 0.170 | 0 | 0.0 | 0 | 0.0 |
| 0.160 | 0 | 0.0 | 0 | 0.0 |
| 0.155 | 0 | 0.0 | 0 | 0.0 |
| 0.150 | 3 | 19.6 | 9 | 58.8 |
| 0.145 | 3 | 19.6 | 10 | 65.4 |
| 0.140 | 9 | 58.8 | 44 | 287.6 |
| 0.130 | 16 | 104.6 | 72 | 470.6 |
| 0.120 | 20 | 130.7 | 88 | 575.2 |
| 0.100 | 27 | 176.5 | 116 | 758.2 |

Worst friction need over the count's takes 0.1530 (in bays drawn wet 0.1528); first slip at 0.150 (none at 0.155); the table draws wet friction 0.20-0.30.

### R3: look-miss rate (`--look-retry-repeat 0.25`), seed 1

| miss rate a try (every look) | faults | per 1,000 | line stops | recovered |
|---|---|---|---|---|
| 0.000 % | 0 | 0.0 | 0 | 0 |
| 0.100 % | 1 | 6.5 | 0 | 1 |
| 1.000 % | 15 | 98.0 | 1 | 14 |
| 5.000 % | 57 | 372.5 | 6 | 51 |

Rate a try at which sensing faults reach 10 per 1,000 (`--look-target 10 --look-retry-repeat 0.25`; the kind alone, others at 0):

| look | looks | rate a try | faults there | per 1,000 |
|---|---|---|---|---|
| rail | 171 | 1.3201 % | 2 | 13.07 |
| module | 153 | 5.1518 % | 2 | 13.07 |
| rivet | 612 | 0.1792 % | 2 | 13.07 |
| nut | 171 | 1.5344 % | 2 | 13.07 |
| pallet | 153 | 0.5526 % | 2 | 13.07 |
| rover_stop | 108 | 7.0206 % | 2 | 13.07 |
| all | 1368 | 0.1560 % | 2 | 13.07 |

### R4: what brings faults back below 3x its spread, ranked (smallest multiple first)

| rank | row or quantity | basis | faults come back at | figure there (per 1,000, look miss 0 otherwise) | what measures it |
|---|---|---|---|---|---|
| 1 | look-miss rate (six `look_miss_*` rows, 1 % a try in the table) | ours (no published rate, 498) | 0.1 % a try (0.1x the table's 1 %): 1 recovered retry; 10 / 1,000 at 0.156 % every look (rivet alone 0.179 %) | 6.5 at 0.1 %; 98.0 at the table's 1 % (15 in 153) | bench test: the six looks on galvanised and anodised parts in shade, tries in sequence (sensing.md: 0 misses in 27,273 tries shows 0.011 % at 95 %) |
| 2 | `wind_gust` | derived | 1.25x its spread (joint_closed 6, modules_touching 4, pallet_fallen 2, pallet_moved 1, pins_across 6) | 124.2 | not a bench: the cell's stop speed (the table cuts gusts at 12 m/s; 500 counted 0 with every gust fixed at 12) and a site survey of gusts at 10 m |
| 3 | wet cup friction (`cup_friction_wet`, 0.25 +/- 0.05) | published range (Schmalz 0.2-0.3), unmeasured for SAXM 100 | 0.150 (none at 0.155; worst need 0.1530): the centre less 2.0x its spread, 0.050 under Schmalz's low end | 19.6 at 0.150, 176.5 at 0.100 (wet bays as drawn); drawn at 2x its spread: 6.5 | bench test: an SAXM 100 cup on wet module glass, pull to slip (or a Schmalz datum for that cup on wet glass) |

At 3x or more (not ranked): `nut_arm_error` at 5x (5 in 153, 32.7 / 1,000; nut_socket_miss 5).

Known edges that bring no fault back below 3x (placed below the ranking):

- module twist stiffness (`module_twist`, derived 5.5 N/mm, drawn 1.1-9.9): at half 0, at twice 0, at 0 0: inert on the held line (no tacked stage); a bench lift test would not move the figure.
- the tack rows (6 in `--sensitivity`: mu_al_ss, mu_ss_galv, tack_capture_side, tack_break_impulse, tack_break_time, module_twist): 0 change the count at 0, half or twice (no tacked stage on the held line).
- clearance in the count's physics: 51.14 mm against 50 (bay 0 step 30 (back to wait), module_arm_b); room 1.1397-1.1397 mm over all 93 cases of R2 and R3 (no `ours` row moves it, `tube_roll_held` rerun in physics included).
  - with every gust scaled 1.25x: least clearance 51.14 mm (room 1.1397), 16 faults in the bays' runs (joint_closed 6, modules_touching 4, pins_across 6).
  - with every gust scaled 1.5x: least clearance -29.43 mm (room -79.4310), 36 faults in the bays' runs (collision 2, joint_closed 12, modules_touching 7, motor_clip 3, pins_across 12).
<!-- tables:end -->

## Reading

- **R1.** Of 54 rows counted at half and twice, two change the count: `wind_gust` at twice (every
  gust doubled, so up to 24 m/s against the table's cut at 12 m/s; joints closed, pins across, modules
  touching, motor clips, collisions, and the pallets' stacks fall; already 19 in 153 at 1.25x) and
  `cup_friction_wet` at twice (drawn 0.15-0.35: one wet-bay slip; none at 1.5x).
- **R5.** At seed 2 the base is 0 in 153 again; the wind at twice gives 158 in the bays' runs and 46
  in the pallets' stacks (seed 1: 149 and 24); the wet friction at twice gives 0 (seed 1: 1, a single
  draw near the edge). Nothing at half. Nothing changes at half. `module_lean` and `pallet_tilt`, which
  only the pallets' stacks read, stay at 0 up to 5x.
- **R2.** Every `ours` row that enters a check: none up to 5x except `nut_arm_error` (5 socket misses
  at 5x, 0 at 3x). The tightest at 5x after it is `rivet_arm_error` (rivet tip room 0.144 of 1.40 mm).
- **R3.** Wet friction: the first slip at 0.150 (none at 0.155), against a worst need of 0.153 over
  the count's takes; 0.050 under Schmalz's low end. With every bay wet, 9 at 0.150. Looks: 10 / 1,000
  (2 faults in 153, the count's next step above 6.5) at 0.156 % a try for every look at once; the rivet
  look alone at 0.179 % (it makes 4.0 looks a module).
- **R4.** The ranking is by how far from the table's value the quantity must move: the look-miss rate
  needs only a tenth of the table's 1 % to bring a fault back; the wind needs its gusts scaled 1.25x,
  beyond the cell's 12 m/s limit, a matter of the stop speed and the site, not a bench; the friction
  needs its spread doubled (or a true wet friction a quarter below Schmalz's low end). The twist stiffness, the tack rows and the physics clearance (51.14 mm against 50, the plan's
  own path at bay 0 step 30, the same in every case) bring nothing back on this line.
