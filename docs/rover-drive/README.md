# The rover's drive for a 15 % grade, laden (task 327)

- `drive327.py` (stdlib, `python3 -I docs/rover-drive/drive327.py` from the repository's root; output in
  `drive327_output.txt`): sizes the drive `interfaces/rover_envelope.json` records (`drive_*`) from
  the envelope's own `accel_travel` and `speed_travel` and checks the committed values against it.
  Traction by Brixius (1987) at three cone indices; rolling resistance 0.08 (Wong).
- The sensors (`sensors` in the envelope) are summed there too; their data is the makers'.
- Entry in `interfaces/README.md`, "Changes", 2026-12-09.
- `drive360.py` (task 360, branch `org/360-drive-power`; `python3 -I docs/rover-drive/drive360.py --check`):
  the drive power and energy supply for 2 m/s: power by grade and load, the speed the 9,276 W drive holds,
  the fleet's reach on the design case's grades, energy a bay cycle and shift, three ways to supply it,
  the rover's and fleet's mass and trucks, and the same at 1.5 m/s. Tables and answer in `drive360.md`.
