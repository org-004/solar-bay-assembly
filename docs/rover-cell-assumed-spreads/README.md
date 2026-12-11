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
| `s2_sensitivity.json.gz`, `s2_pallet_cases.txt` | R5 |

## The tables

<!-- tables:begin -->
<!-- tables:end -->

## Reading

- **R1.** Of 54 rows counted at half and twice, two change the count: `wind_gust` at twice (every
  gust doubled, so up to 24 m/s against the table's cut at 12 m/s; joints closed, pins across, modules
  touching, motor clips, collisions, and the pallets' stacks fall; already 19 in 153 at 1.25x) and
  `cup_friction_wet` at twice (drawn 0.15-0.35: one wet-bay slip; none at 1.5x). Nothing changes at half. `module_lean` and `pallet_tilt`, which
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
