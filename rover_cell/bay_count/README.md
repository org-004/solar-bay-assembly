# One cell, bays of 8 and of 9 modules (task 196)

The owner's measure since 2026-12-04 is seconds per module over the mix: one layout builds bays
of 8 modules and bays of 9, with nothing in the cell changed by hand between them. A layout is
one bay type (`bay_modules`), so the 8-module half of a cell is a second file made from the
first by a command, and a test holds the two to one cell.

- `python3 -I rover_cell/bay_count/make_m8.py <name>` (from the repository's root) writes
  `rover_cell/layouts/<name>_m8.json` from a 9-module rover-beneath layout. It changes
  `bay_modules` and only what follows from the count: the stage that held module 8 and rail 9
  drops them, the pin arms' locate, pin and swage points lose holes 32-35, the per-rail and
  per-module stops lose their last, the order of module sets is v7's rule (run 142) over what is
  left, and the rover grips stretches 2 and 6 (hold k becomes k-1: the masts stay 4.576 m apart,
  runs 174/176/181). The stage offsets stay, so the tube's plain end and every remaining rail and
  module are where they were.
- v7's rule reads "first a module of the pin arm that has two of the stage's modules, then the
  other pin arm's, then the first arm's second". A stage of two modules has no such arm, so the
  command reads the rule by its reason: first the pin arm with more of the stage's locate, pin
  and swage steps. That gives v7's order in every stage at 9 modules. At 8 it sets module 6
  (pin_arm_a, 14 steps with the swages of holes 28-29) before module 7 (pin_arm_b, 10 steps).
- `//rover_cell:bay_count_m8_test` (`m8_test.py`) fails when a pair differs in anything else
  (stations, arms, tools, stocks, positions, margins, process times, speeds, legs, the rover's
  figures and paths), or when the variant is not the command's output.

## rover_cell_v8 and rover_cell_v8_m8 (three bays, C16)

| | 9 modules (`rover_cell_v8`) | 8 modules (`rover_cell_v8_m8`) |
|---|---:|---:|
| cycle_s, seed 1 (committed) | 480.63 | 446.32 |
| cycle_s, seed 2 | 480.64 | 445.52 |
| seconds per module, seed 1 | 53.40 | 55.79 |
| bound (`rover_cell/bound/`), binding | 215.36, stages | 196.70, stages |
| checker rows, failing | 1,024, 0 | 951, 0 |

Mix: (480.63 + 446.32) / 17 = 54.53 s a module. At 8 modules stage 3 drops from about 150 s
to 111 s a bay. Stages 1 and 2 keep their work (159-163 s and 143-149 s a bay in both files' plans),
and stage 1 is still the longest. In every stage the path is the module arm's rails, one strap bolt, `module_arm_a`'s
sets, then one pin arm's holes. With module 7 set first (the 9-module order, 7 then 6) the
variant planned 477.74 / 477.31 s, because pin_arm_a waited about 75 s in stage 3 for its only
module.

What the cell does by itself between the two types: in the model, nothing. The rover takes the
tube the feeder presents and grips it one hold nearer its plain end. The rail rack, the module
pallet and the pin magazines present one part at a time and do not count a bay. No arm changes
a tool. None of this has modelled seconds, and no plan runs an 8-module bay next to a 9-module
one.
