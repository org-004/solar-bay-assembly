# The rover's drive for a 15 % grade, laden (task 327)

- `drive327.py` (stdlib, `python3 -I docs/rover-drive/drive327.py` from the repository's root; output in
  `drive327_output.txt`): sizes the drive `interfaces/rover_envelope.json` records (`drive_*`) from
  the envelope's own `accel_travel` and `speed_travel` and checks the committed values against it.
  Traction by Brixius (1987) at three cone indices; rolling resistance 0.08 (Wong).
- The sensors (`sensors` in the envelope) are summed there too; their data is the makers'.
- Entry in `interfaces/README.md`, "Changes", 2026-12-09.

# The drive at 2 m/s and the battery charged at the cell (task 362)

- `envelope362.py` (`python3 -I docs/rover-drive/envelope362.py [--quick] [--check]` from the repository's
  root; numpy and scipy; ~5 min on 4 cores, `--quick` ~30 s; output in `envelope362_output.txt`): takes run
  360's `drive360.py` (branch `org/360-drive-power`, 7e5233b) and run 352's `speed352.py` (branch
  `org/352-find-whether-the-laden`, bae361f) from git, each with the envelope it read, and prints the
  `drive_*` and `battery_*` fields `interfaces/rover_envelope.json` records, the battery's string against
  the floor contacts' 60 V listing, 327's start on 15 % and 352's suspension re-run at the heavier rover;
  `--check` exits 0 only if the envelope holds those fields.
- `drive327.py` sizes at 327's 2,440 kg and 1.0 m/s, so it now reports the drive fields as differing.
- Entry in `interfaces/README.md`, "Changes", 2026-12-09 (task 362).

# The soft-tyre suspension, the design soils and the published charge voltage (task 374)

- `envelope374.py` (`python3 -I docs/rover-drive/envelope374.py [--check]` from the repository's root; numpy and
  scipy; ~3 s; output in `envelope374_output.txt`): reads run 370's tables from git (`README370.md` at `658d05e`,
  branch `org/370-rover-pothole-speed`; no ride is re-simulated), re-computes 370's cross-slope lean with run 352's
  geometry (`speed352.py` at `bae361f`), re-reads the least point from 370's grid, and prints the `suspension_*`,
  `tyre_*`, `soil_*` and `accel_start_soft_ground` fields `interfaces/rover_envelope.json` records, the battery
  at 2.7 V a cell, the masses before and after, and what re-sizing the drive for +0.4 kg would move. `--check`
  exits 0 only if the envelope holds those fields and task 362's `drive_*` and `battery_*` (via `envelope362.py`,
  whose `V_CELL_MAX` this task set to SCiB's published 2.7 V; `envelope362_output.txt` re-made).
- Entry in `interfaces/README.md`, "Changes", 2026-12-09 (task 374).

# A real 16 in tyre and the drive for its radius (task 379)

- `envelope379.py` (`python3 -I docs/rover-drive/envelope379.py [--check]` from the repository's root; numpy and
  scipy; ~2 s; output in `envelope379_output.txt`): reads task 379's ride tables
  (`docs/rover-field-speed/README379.md`, printed and checked by `pothole379.py`, which runs run 370's model from git
  with the Trelleborg 180/90-16 AF302), runs `envelope362.py` with run 360's rolling radius set to the AF302's 0.349 m
  and the drive and battery re-converged, and prints the `tyre_*`, `suspension_*`, `drive_*` and `battery_*` fields,
  the masses before and after and the 728 mm wheel against the body (steering, length, height, trucks). `--check`
  exits 0 only if the envelope holds every field it prints. `envelope374.py --check` now reports the changed fields
  as differing.
- Entry in `interfaces/README.md`, "Changes", 2026-12-09 (task 379).

# The drive and battery of task 486, kept for the rover without J and F (task 523)

- `envelope486.py` (task 486; no section above): the drive and battery re-sized for task 441's sun structures J
  and F, the PRO S and the lashing eyes, 2,946.3 kg laden. Its `--check` held at `cdf40043`; since task 523 it
  reports the four withdrawn fields, `mass_counted` and `tyre_deflection_ratio` as differing.
- `envelope523.py` (`python3 -I docs/rover-drive/envelope523.py [--check]` from the repository's root; numpy and
  scipy): the owner withdrew J and F on 2026-12-11; the drive and battery stay as 486 sized them. It prints
  `mass_counted` 2,476.3 kg (gate 2,600, margin 123.7), the kept 9,520 N's start up 15 % on the 2,888.7 kg laden
  rover (1.064 m/s^2 against `accel_travel` 1.0) and the kept 21s17p battery's shift need (10.46 of 13.96 kWh
  usable, margin 3.50). `--check` exits 0 only if the envelope holds 486's fields less J's and F's, with these, and
  the margins hold. Output in `envelope523_output.txt`.
- Entry in `interfaces/README.md`, "Changes", 2026-12-11 (task 523).
