# The rover cell re-based on the rover beneath the modules (run 163)

Branch `org/163-the-rover-cell-re-based-on` only; nothing here is for `main` as it stands.
`rover_cell/layouts/rover_cell_r1.json` is v4 (`rover_cell_v4.json`) re-based on
`interfaces/rover_envelope.json` (run 145): lane 1.75 m, the pin arms, bolt arm and pin lane
moved from the portal's lane floor onto the platforms' decks, the rover in the body form.

| Step | Command | Gives |
|---|---|---|
| R1 lane | `python3 -I docs/rover-cell-r1/lane.py` | 1.750 m nominal (1.725 at the narrowest set-down) |
| R5 layout | `python3 -I docs/rover-cell-r1/make_r1.py` | writes `rover_cell_r1.json` from v4 |
| R5 check | `bazel run --config=agent //layout:check_layout -- rover_cell_r1 > docs/rover-cell-r1/check_r1.csv` | 1,016 rows, 0 failed (about 5 min) |
| R2/R7 table | `python3 -I docs/rover-cell-r1/r2_table.py docs/rover-cell-r1/check_r1.csv` | reach per arm and kind, worst joint margin, clearances |
| R3 drive-out | `bazel run --config=agent //layout:drive_out_r1 -- rover_cell_r1 > docs/rover-cell-r1/drive_out_r1.csv` | least distance from the laden rover to each station, wait and stow poses, +-0.10 m across |
| R4 bound | `python3 -I docs/rover-cell-r1/bound_r1.py > docs/rover-cell-r1/bound_r1.out` | writes `rover_cell/bound/rover_cell_r1*_{one,two}.json`, runs `cycle_bound` on each and `--levers` |
| R7 picture | `python3 -I docs/rover-cell-r1/end_view.py` | end view at hold_3 |

`layout/drive_out_r1.cc` (and its target in `layout/BUILD.bazel`) is a probe for this run, in
`layout/` only because the layout libraries are visible there.
