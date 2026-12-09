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
