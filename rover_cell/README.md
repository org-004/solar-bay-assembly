# rover_cell/

Program 1: the rover cell. Its measure is the cycle time per bay; `progress.md` holds its
versions and `cycle.svg` charts them.

- `layouts/`: the cell's layouts as data. A new layout is a new file, registered as a candidate with
  `tools/evolution/add.sh` and made chosen, after it lands, by `tools/evolution/promote.sh` (task 452).
- `plans/`, `scores/`: each registered layout's committed plan and scorecard.
- `versions/`: one file a registered version (`<layout>.json`, and its uncaptioned recording until it
  lands). `versions.json`: all of them, numbered, written on `main` by the publish job; the source of
  `progress.md` and the README's results.
- `bound/`: a lower bound on the cycle time that no layout beats.
- `tube_reach.*`: whether the rover holds a tube at a height, from `interfaces/`.

`bazel test //rover_cell/...`

## Close-ups of earlier lines

The cell's current recording is in the root README and `progress.md`. These two show stations
that later lines kept.

![Rails](../docs/rover-cell-line-i/rails.gif)

Rails at one stop of line I (v50, no hold-downs; line K, v52, kept this rail station): the rail arms take rails 4 and 5 from their own lanes of the magazine during the index, set them on the tube and grip them while the nut arms below bolt the straps, then let go; the committed plan from 42.0 to 64.6 s played at real time, not physics. Not drawn: the strap closing (open while held, closed once the rail is set) and the bolt turning.

![Module](../docs/rover-cell-line-k/module.gif)

One module at stop 3 of line K (v52, four KR 20 rivet arms, `docs/rover-cell-line-k/`), seen low from beside platform b: module_arm_b takes module 2 from its pallet, swings it in, sets it on its two rails and holds it while the two rivet arms below set the tack rivets on its outer rail, then lets go; each arm then sets its second rivet on the rail the two places share. The committed plan from 46.0 to 65.2 s played at real time, not physics. Not drawn: the rivets themselves.
