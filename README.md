# solar-bay-assembly

A simulated robot cell that is to take in bolts, rails, torque tubes and solar modules and
put out an assembled bay of nine modules, as simple as it can be and transportable on a
flat rack by truck. The owner steers it by ranked measures: cycle time and expected
failures per bay first, then part count and placement error, then mass in transit and the
error of the infed parts that the cell tolerates. `score_layout` prints them for every
layout, and [`docs/scorecard.md`](docs/scorecard.md) defines each one.

## Results

<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->

### A stand-in cell: one KUKA arm picking modules in physics

![v04  2026-11-20  Whole pallets in tolerance: the gate; cycle 23.90 s per module (measured), 1 arm](docs/evolution/v04.gif)

| Version | Cycle time | Failures per bay | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|
| v04 | 23.90 s per module (measured) | none | 1 | none | 1.95 mm (measured) | none | none |

[A stand-in cell: one KUKA arm picking modules in physics: progress and versions](docs/directions/stand-in-cell.md)

### One 40 ft base: the cell on the real parts

![v25  2026-11-29  One 40 ft flat rack, three KR 20 pin arms on one shared beam, three modules to each pin arm in turns, each move the quickest of 8 paths, the module arm within 0.90 of its motors, the bay out once it is clear, the next tube in over it from an infeed unit, ten rails at once in a magazine on the gripper, filled while the tube comes in and while the bay before is finished, the pallet 0.23 m along its port zone, swages lent between pin arms early in their order, the schedule checked every 0.01 s: three bays planned; cycle 375.27 s per bay (planned), 4 arms](docs/evolution/v25.gif)

| Version | Cycle time | One bay | Failures per bay | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|
| v25 | 375.27 s per bay (planned) | 401.85 s | 0.373 | 4 | 39 | none | 4144.2 kg | all 3 pass |

[One 40 ft base: the cell on the real parts: progress and versions](docs/directions/one-40ft-flat-rack.md)

### Two 20 ft flat racks side by side

Only candidates exist; the newest, v14, is a candidate weighed against v13, not chosen.

![v14  2026-11-27  Two 20 ft flat racks, pin arms balanced, work ordered, faster retreats: three bays planned; cycle 717.37 s per bay (planned), 4 arms](docs/evolution/v14.gif)

| Version | Cycle time | One bay | Failures per bay | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|
| v14 | 717.37 s per bay (planned) | 751.62 s | 0.382 | 4 | 25 | none | 3727.0 kg | all 3 pass |

[Two 20 ft flat racks side by side: progress and versions](docs/directions/two-20ft-flat-racks.md)

### The rover cell: two 20 ft platforms and a rover in the lane

Only candidates exist; the newest, v26, is a candidate weighed against no version, not chosen.

![v26  2026-12-03  The rover cell's first planned layout: rover_cell_first at the cell-floor speed, each pin arm in one posture a module, pin arm B 10 mm higher: three bays planned; cycle 651.09 s per bay (planned), 4 arms](docs/evolution/v26.gif)

| Version | Cycle time | One bay | Failures per bay | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|
| v26 | 651.09 s per bay (planned) | 666.31 s | 0.382 | 4 | 23 | none | 3547.0 kg | all 3 pass |

[The rover cell: two 20 ft platforms and a rover in the lane: progress and versions](docs/directions/rover-cell.md)

<!-- END results -->

## The technology

**Perception.** The stand-in cell finds a module from a depth image. A depth camera 4 m up
casts one ray per pixel, with an optional noise model; the finder turns the image into 3D
points, fits the plane of the front glass and then the module's outline
(`src/plane_fit.h`, `src/rectangle_fit.h`, `src/module_finder.h`). Over 100 pictures of
pallets set down up to 30 mm and 3 degrees off, the found pose was never more than 0.8 mm
or 0.03 degrees from the true one. A second camera on the floor, the check camera, looks
up at the held module and corrects the set-down for any error frozen in at the grip.
Pictures and the figures are in [`docs/stand-in-cell.md`](docs/stand-in-cell.md).

![The pallet camera's depth image and the glass points](docs/img/pallet_depth.png)

![The pick, close up](docs/pick.gif)

**Motion planning.** Planning is RRT-Connect with path shortening, written here
(`src/rrt.h`, `src/motion_planner.h`), over a collision test that counts the carried module
as part of the arm, and a timing step that follows a path of waypoints without stopping at
each (`src/path_timing.h`). OMPL's RRT-Connect is behind a switch (`--planner ompl`); the
hand-written search is the default. The comparison, by a rule fixed before the numbers
existed, reads "Verdict: hand-written better"
([`docs/ompl-comparison.md`](docs/ompl-comparison.md)).

![Planned carry against the hand-chosen one](docs/img/carry.png)

**The layout checker.** A layout of the cell is data (`layouts/<name>.json`), and
`check_layout` checks it for transport, hold, reach, clearance, load, ways in and out, time,
what is allowed, ports and approaches. The chosen layout stands on a 40 ft flat rack
([`docs/flat-rack-cell.md`](docs/flat-rack-cell.md)); the next section shows it at work. What
travels is the stowed cell: the transport envelope and the weight limit bind the equipment,
not the bay it builds. Five earlier layouts built the bay inside a container with open sides
(run 011). They are history, kept as a record with their pictures in
[`docs/layout.md`](docs/layout.md), and that the bay fits inside a container was never a
requirement.

**The planner and scheduler of the bays.** `plan_layout` plans every move of every arm for
three bays of a layout back to back, free of collision, and schedules the four arms on one
clock. A verifier checks the schedule, and the plan is committed (`plans/`), replayed and
checked by a test, and played back in the viewer. The scorecard's cycle time is the
average bay of the three, and one bay is beside it
([`docs/three-bays.md`](docs/three-bays.md)). With run 011's order of work
(`flat_rack_3_pin_arms`) one bay takes 644.28 s planned and 416.32 s by the time model,
and three bays average 622.31 s
([`docs/flat-rack-cell.md`](docs/flat-rack-cell.md)). With run 019's order of work,
`flat_rack_3_pin_arms_ordered` (v10, three UR10e pin arms), one bay takes 560.45 s and three
average 554.55 s ([`docs/flat-rack-order.md`](docs/flat-rack-order.md)). With three KR 20
pin arms on one shared beam, `flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat` (v16, all
KUKA) takes 574.73 s for one bay and three average 572.56 s;
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_paths` (v17, run 043), v16 with the
modules set in turns of the pin arms (run 041) and each move the quickest of 8 searched paths
(run 042), takes 529.20 s and three average 527.64 s;
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths` (v18, run 046), v17
with three modules to each pin arm, set in turns (run 044), takes 499.54 s and three average
498.55 s, but its module arm cannot follow it: inverse dynamics asks up to 1.249 of joint 1's
torque limit.
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque` (v19, run 048) is
v18 with `torque_limit_scale` 0.90 (runs 045 and 047): every module arm move that needs more than
0.90 of a motor's limit is played slower until it holds (26 of 117, 14.30 s of motion over three
bays), so one bay takes 502.55 s and three average 502.13 s.
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out` (v20, run
052) is v19 with `bay_out_when_clear` (run 050): a bay goes out once its release is done and no
arm comes near it on its way, so pin arm C's last tool change no longer holds it back; one bay
takes 496.59 s and three average 496.16 s.
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed` (v21,
run 054) is v20 with an infeed unit of its own (run 053): the next tube comes in 0.45 m above its
place over the bay going out, so the two ways overlap 38.41 s at each boundary between bays; one
bay still takes 496.59 s, but three average 470.68 s, 25.48 s a bay less than v20, at the price of
one part (38 against 37). The unit's carriage is an assumption, not a model:
[`docs/infeed-unit.md`](docs/infeed-unit.md) says what it is taken to be.
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag`
(v22, runs 056 and 057) is v21 with a magazine of ten rails on the module arm's gripper (12 kg,
`basis: ours`): the arm takes a bay's ten rails at one take and sets them with no trip back to the
rail rack, so one bay takes 442.03 s and three average 418.31 s, 52.37 s a bay less than v21, at
the price of one part (39 against 38). Its indexing drive and how the rack fills it are not
modelled: [`docs/rail-magazine.md`](docs/rail-magazine.md) says what it is taken to be.
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill`
(v23, runs 059, 061 and 063) is v22 with two changes to the schedule and none to the parts: the
module arm fills bay 0's magazine while the first tube comes in (`first_bay_early`, run 059), and
fills bay b+1's as soon as it has set bay b's last module, while bay b's pin arms still pin and
swage and bay b goes out (`next_bay_fill`, run 061). One bay takes 417.06 s and three average
397.86 s, 20.45 s a bay less than v22, at no extra part (39). `flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near`
(v24, runs 066 and 068) is v23 with the pallet moved 0.23 m along its port zone and no part added:
one bay takes 408.03 s and three average 387.23 s, 10.63 s a bay less than v23 (bay ends 408.03 /
786.59 / 1161.68 s). Most of that is the planner's draw, not the pallet: the cell runs one committed
plan, and this one, from seed 1, is the quickest of three seeds of the layout that all verify (seeds
2 and 3 give 395.89 s and 396.11 s, a mean over seeds 1-3 of 393.08 s, against v23's 396.33 s over
the same seeds; the table is on the
[direction page](docs/directions/one-40ft-flat-rack.md)). The chosen layout,
`flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near_borrowed_early`
(v25, runs 073, 075 and 077), is v24 with swages lent between pin arms early in their order
(`swage_after_pins`, `borrowed_after`) and its schedule checked every 0.01 s instead of 0.05 s
(`sample_s` 0.01), no part added: one bay takes 401.85 s and three average **375.27 s**, 11.96 s a
bay less than v24 (bay ends 401.85 / 766.07 / 1125.82 s, interval 359.75 s). The committed figure is
the quickest of the seeds that verify: seeds 1, 2 and 3 give 375.27, 378.68 and 376.29 s, a **mean of
376.75 s** (v24 393.08 s over the same seeds). Checked at 0.01 s the plan holds 0.015 m between
samples too: replayed at a 0.001 s reference its least clearance is 0.015953 m, where v24's plan,
checked at 0.05 s, dips to 0.011391 m (run 076). The recording, of one bay, is v25's, above.

![The whole bay as planned with run 011's order, 16 times real time](docs/bay_planned.gif)

**Physics.** The simulator is MuJoCo 4.0.0. The stand-in cell runs in physics with its
cameras, and a gate runs eight whole pallets (240 modules) in it and fails if one is not
placed within 3 mm and 0.15 degrees ([`docs/gate.md`](docs/gate.md)). The flat rack cell is
kinematic but for the module arm's nine cycles of a bay: in the chosen layout the module arm
takes each of bay 0's nine modules from the pallet, turns it flat and sets it on its rails in
physics, each take run on its own from the plan's state at its start, on its servos and with
its real payload and the rail magazine's 12 kg, along the committed plan's own timing, each
within 0.32 mm of its place and never nearer anything than 17.92 mm, every motor below its limit
(joint 1 at worst 0.978) ([`docs/flat-rack-physics.md`](docs/flat-rack-physics.md),
`//:run_physics -- --bay 0`). Since run 074 the same command also carries bay 0's ten rails at
the gripper and sets each on the tube in physics, with contacts against the tube; in v25's plan,
checked every 0.01 s, all ten pass the rail gate (each within 0.07 mm and 0.05 degrees of its
place, every motor below its limit). On v24's plan rail 9 missed it by its clearance, 14.645 mm
against 15 mm, a dip between the 0.05 s samples; in v25's it clears by 49.985 mm. Those 255.39 s
are why `physics_share` is 0.636 (v25's record, nine takes and sets and ten rail sets, over one
bay of 401.85 s; v24 0.616); the pin arms, the magazine's fill and the tube are not
run in physics; the failures are still modelled. One part of it has a physics test, the locating nose that pulls a
module's holes into line before pinning (`tests/locate_physics_test.cc`,
[`docs/bay-hardware.md`](docs/bay-hardware.md)).

## Building and running

The build tool is Bazel, run through Bazelisk, which fetches the version named in
`.bazelversion`. Dependencies are fetched on the first build, which compiles MuJoCo from
source and takes several minutes. Always `--config=opt` (`AGENTS.md` says why):

```
bazel test --config=opt //...
```

The programs, each run as `bazel run --config=opt //:<program> -- <arguments>`:

```
bazel run --config=opt //:score_layout -- flat_rack_3_pin_arms   # a layout's scorecard; -- --all for every layout
bazel run --config=opt //:check_layout -- --list                 # the checks of a layout (-- <name>)
bazel run --config=opt //:plan_layout -- flat_rack_3_pin_arms --summary
                                                                 # the planned bay, phase by phase
bazel run --config=opt //:viewer_layout -- flat_rack_3_pin_arms --play
                                                                 # the committed plan in a window; needs a display
bazel run --config=opt //:run_cell -- --pretty --nominal --modules 2
                                                                 # the stand-in cell: pick and place, print the scores
bazel run --config=opt //:view_cell -- --nominal                 # the same in a window; needs a display
bazel run --config=opt //:print_perception -- --pretty           # also print_profile, print_plane_fit, print_points,
                                                                 # print_cell, print_depth, print_plan, print_check, print_rrt,
                                                                 # print_pallet, print_bay
```

The stand-in cell's options and the other programs are in
[`docs/stand-in-cell.md`](docs/stand-in-cell.md).

## Layout

| Path | What it holds |
|---|---|
| `MODULE.bazel` | External dependencies |
| `BUILD.bazel` | Build targets of `src/` and `tests/` |
| `bazel/` | Build rules written for this repository |
| `models/` | The cells as MuJoCo model files: arm, tool, pallet, conveyor, camera, the bay's parts, the container and the flat rack |
| `src/` | Programs and libraries |
| `tests/` | Tests |
| `rover_cell/`, `layout_gen/`, `field_placement/` | One directory per research program, each a Bazel package of its own with its `README.md`: the rover cell, the layout generator, tube placement in the field |
| `interfaces/` | What the programs agree on, changed only through the owner: the rover's envelope (`interfaces/README.md`) |
| `layouts/` | The layouts of the new cell, as data, one file each |
| `plans/` | The committed motion plan of a layout's bay, one file each |
| `scores/` | The committed scorecard of each layout with a plan, and `rates.json`, the rates of failure by kind of operation |
| `versions/` | `versions.json`, the registry of versions of the cell |
| `tools/` | Scripts that make the plots and recordings, under `tools/architecture/` the scripts that measure the design principles, capture behavior and run the checks, and under `tools/evolution/` the scripts that add a version and write the pages |
| `docs/` | The scorecard, the stand-in cell, the designs, the gate's description, pictures and recordings; the pages of the research directions (`docs/directions/`); the design principles and the backlog (`docs/architecture/`), the decision records (`docs/adr/`) |

The world frame has its origin on the floor under the arm's base, +Z up, +X
toward the pallet and the conveyor on the -X side. Lengths are metres, angles
radians.

## Where the rest went

The stand-in cell's task, its programs and options, and its status with every figure as it
was at commit 940a01b are in [`docs/stand-in-cell.md`](docs/stand-in-cell.md). That
includes the bay's real parts and the container, the new cell on the flat rack and the
closed container, the cycle, the gate, the check camera and the comparison of the planner
with OMPL.
