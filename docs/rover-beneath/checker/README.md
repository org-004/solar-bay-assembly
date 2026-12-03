# Run 140: checker evidence (check_layout at 9978bf4, outside Bazel, LAYOUT_DIR=/tmp copy)

- base: `rover_cell_first` as landed (rover 1.20 x 4.80 x 0.70 m, cradles at hold_3/hold_7).
- rover140_w140: the same layout with the rover 1.40 m wide and 5.20 m long (this run's body; height 0.70 unchanged). Only `rover,lane` fails.
- lane: as rover140_w140 with the lane set to 1.59 m (lo 1.565, hi 1.615) without moving platform b's items: the lane row still fails (-0.030 m; needs lo >= 1.655 m), and the ports now stand 0.045 m off the platform outline (an artefact of not re-laying the platform); the rover-error and gap rows fail only because they re-run those 2 port rows.
