# rover_cell/

Program 1: the rover cell. Its measure is the cycle time per bay; `progress.md` holds its
versions and `cycle.svg` charts them.

- `layouts/`: the cell's layouts as data. A new chosen layout is a new file, registered with
  `tools/evolution/add.sh`.
- `plans/`, `scores/`: each registered layout's committed plan and scorecard.
- `versions.json`: the registered versions. It is the source of `progress.md` and the
  README's results.
- `bound/`: a lower bound on the cycle time that no layout beats.
- `tube_reach.*`: whether the rover holds a tube at a height, from `interfaces/`.

`bazel test //rover_cell/...`
