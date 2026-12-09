# The rover's drive for a 15 % grade, laden (task 327)

- `drive327.py` (stdlib, `python3 -I docs/rover-drive/drive327.py` from the repository's root; output in
  `drive327_output.txt`): sizes the drive `interfaces/rover_envelope.json` records (`drive_*`) from
  the envelope's own `accel_travel` and `speed_travel` and checks the committed values against it.
  Traction by Brixius (1987) at three cone indices; rolling resistance 0.08 (Wong).
- The sensors (`sensors` in the envelope) are summed there too; their data is the makers'.
- Entry in `interfaces/README.md`, "Changes", 2026-12-09.
