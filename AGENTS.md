# Working in this repository

For every agent that builds or edits here, on any machine. What to deliver, and where,
is the task's to say. When you brief a subagent that will build or edit here, tell it to
read this file first.

## Build and test

Always `--config=opt`: unoptimized tests take 5 to 70 times longer, and plain `-c opt`
fails inside MuJoCo. Add `--config=agent` whenever another agent may be building on the
machine: it keeps Bazel to three cores and leaves the gate out. Without the limit, three
suites at once ran a machine out of memory.

- While iterating, only your piece's tests:
  `bazel test --config=opt --config=agent //:cell_test //arm:ik_test`
- Once, when the piece is done, everything but the gate:
  `bazel test --config=opt --config=agent //...`
- Once, alone on the machine, before code lands on `main`, the gate as well
  (`docs/gate.md`): `bazel test --config=opt //...`
- A change to documents alone needs no build and no test.
- At 4.4 GB of memory the full test needs `--jobs=3 --local_resources=cpu=3` or fewer;
  `plan_replay_test` (four shards, the slowest about 100 s, run 060) and
  `layout_check_test` (four shards, the slowest about 20 s, run 062) are among
  the slow ones.
- **Before landing, `tools/check.sh`** (ADR 0027), after `git fetch origin`. It checks
  the change against `origin/main` (committed, staged, unstaged and untracked files):
  it runs the tests the change can affect by Bazel's own graph (`bazel query rdeps`),
  then `tools/architecture/ci.sh`: `tools/architecture/measure.sh --check` (the
  dependency rules, the figures of `docs/architecture/baseline.txt`, the paths the
  documents name), `clang-tidy` over the changed `.cc` files and those that include a
  changed header, the pages check and `tools/architecture/deps_test.py`. It prints what
  it chose and why, and its last line is `check.sh: ok`. A change to documents alone
  runs no test and no `clang-tidy` (about 15 s). `tools/check.sh --all` runs everything
  (the gate and `clang-tidy` over every unit, about 18 minutes for the latter); options
  after `--` go to `bazel test` (`tools/check.sh -- --config=agent` beside other
  agents). In a shallow clone or without `origin/main` it fails and says to use `--all`.
- A refactoring also shows that it changed nothing: `tools/architecture/behavior.sh
  capture <dir>` before and after (about 3 minutes with `--no-tests`), then
  `tools/architecture/behavior.sh compare <before> <after>` prints `same`.
- Warnings that are not yet errors are counted: `tools/architecture/warnings.sh
  --check` (about 2 minutes) fails when a flag of `--config=strict` finds more places.

Where the time goes (three cores, 2026-11-23): eight tests take 370 of the suite's 417
seconds. `check_cycle_batch_test` 76 s, `planned_carry_test` 74, `motion_planner_test`
58, `trial_runner_test` 45, `camera_cycle_test` 41, `check_cycle_test` 37,
`pick_place_test` 23, `collision_test` 17. The other 21 take under 10 s each. Keep the
eight out of the loop unless your change is theirs to check. A fresh checkout builds and
passes everything but the gate in about 10 minutes (about 6 before OMPL was added); the
gate adds about 4 on four cores.

## Caches, locks and worktrees

- Before the first build, give every checkout on the machine one disk cache, unless
  `~/.bazelrc` already names one:
  `echo "build --disk_cache=$HOME/.cache/bazel-disk" >> ~/.bazelrc`.
  A new clone or worktree then takes MuJoCo and the rest from it (build and all tests in
  about 2.5 minutes in place of 10), and a test none of whose inputs changed is not run
  again anywhere.
- One Bazel command at a time per checkout: wait for the lock, never start a second.
  `bazel run` releases the lock before the program starts. A git worktree
  (`git worktree add ../sba-wt-<piece>`) has a lock of its own.
- Suites side by side gain little: three at once finish about a quarter sooner than one
  after another. The saving is in each agent running few tests, not in more agents
  testing.
- Before removing a worktree, `bazel clean --expunge` in it; otherwise its output base
  and server stay behind.
- A failing test's output is printed in the terminal. Do not read under `bazel-testlogs`
  or `bazel-out`: they resolve outside the checkout, and a session that asks permission
  for that stalls.

## Dividing the work

- Each program has a directory of its own, a Bazel package with its own `BUILD.bazel`
  and `README.md` (ADR 0026): `rover_cell/` (the rover cell), `layout_gen/` (the layout
  generator), `field_placement/` (tube placement in the field). A program's new code and
  its tests (`*_test.cc` beside the code) go there, never into another program's
  directory. A program uses `interfaces/` and the groups of `src/` its group of
  `tools/architecture/deps.json` allows; nothing in `src/` or `tests/` uses a program's
  directory.
- `interfaces/` holds what the programs agree on, first of all the rover's envelope
  (`interfaces/rover_envelope.json`). It changes only through the owner, with its effect
  on each program (`interfaces/README.md`); it uses nothing of a program or of `src/`.
- Two agents never own the same file. The top `BUILD.bazel` is shared by everything in
  `src/` and `tests/`, which stay one package (ADR 0026): it has a `# BEGIN x` /
  `# END x` section per piece, and each agent edits only its own.
- `src/pick_place.*` is the bottleneck. Everything that changes the cycle is one piece
  for one agent; pieces that feed it (a model change, a `Cell` accessor, a library, a
  table) run beside it.
- Before dividing the work, settle top-level feasibility in one place: reach, layout,
  whether a pose clears the planning margin. Rework on 2026-11-19 came from skipping
  this.

## Rules

- **Sensor data only.** Control code reads depth images with the calibrated camera,
  joint angles, the conveyor's encoder, and what the script did itself. `True...`
  accessors and body poses out of the simulation are for the scene generator, the
  scorer (`src/score.h`) and tests.
- **What "correct" means is the owner's.** Do not loosen a tolerance or a test's bound,
  change the cell's layout or drop a planned item to make something pass. Leave it
  failing and say what you found.
- **The same on every platform.** Development machines and CI are 64-bit ARM (ADR 0022);
  a result must still not depend on the machine or on a library's version.
  A bound that rests on particular random scenes takes its draws from
  `core/portable_random.h`, one draw per statement. Do not bound a wall-clock time in a
  test; bound a count.
- **A number comes from a run.** A figure in the README, a report or a commit message
  is reproduced with `run_cell` or a `print_*` program at that commit, not copied from
  another agent's summary. A change that moves a number in the README or a document
  updates it there; the README's results come from `tools/evolution/pages.py`.
- **Layouts and versions.** A change to the chosen layout or its plan adds a new layout
  file and a version with `tools/evolution/add.sh`; a registered version does not change
  (`//layout:versions_test`). A change that should move a measure quotes
  `bazel run --config=opt //layout:score_layout -- <name>` before and after in its report; the
  measures are defined in `docs/scorecard.md`.
- **Commits.** `Area: what changed`, then bullets in plain, complete sentences. No
  attribution line.
- **Decisions and the backlog.** A change that departs from an accepted record under
  `docs/adr/` comes with a new record that supersedes it, in the same commit. A change
  that settles an item of `docs/architecture/backlog.md` sets the item to `done` and
  updates `docs/architecture/baseline.txt` in the same commit.

## Frames and units

Metres, radians, simulated seconds. World origin on the floor under the arm's base, +Z
up, +X toward the pallet, conveyor on -X. Front module's glass at (1.95, 0, 0.75), lean
10 degrees. Tube along Y at x = -2.0, rails' top at 0.8 m, step 1.12 m, 10 slots. Pallet
camera at (0, 0, 4.0), its post at (0, -3.8). Check camera on the floor at
(0.1307, 1.4943), looking up. The arm swings round +Y; joint 1 is at 180 degrees when
placing, 5 degrees from its limit.

## Map

Each header opens with a long comment that explains the piece (240 of the 1,173 lines of
`src/pick_place.h`). Read that before the body.

| Piece | Files |
|---|---|
| The cell: load, reset, randomize, cameras, grip | `src/cell.h`, `models/cell.xml` |
| The cycle, step by step | `src/pick_place.h` |
| Checks on a run: contacts, torques | `src/cycle_check.h`, `src/score.h` |
| Whole pallets and the gate | `src/trial_runner.h`, `tests/gate_test.cc`, `docs/gate.md` |
| Pallet camera to module pose | `src/depth_camera.h`, `src/module_finder.h`, `src/rectangle_fit.h`, `src/plane_fit.h` |
| Check camera to grip offset | `src/held_module_finder.h`, `src/check_placement.h`, `src/check_rig.h` |
| Planning | `src/motion_planner.h` (`PlanArmMove`, `PlanScene`), `src/collision.h`, `arm/rrt.h`, `arm/path_timing.h` |
| OMPL as the planner's second search | `src/ompl_search.h`, switched by `MotionPlanOptions::search` and `--planner ompl` on `run_cell` and `print_plan`; `bazel/ompl.BUILD.bazel`; `docs/ompl-comparison.md` |
| Following | `arm/arm_follower.h`, `core/joint_move.h`, `core/profile.h`, `arm/ik.h` |
| Tables | `run_cell`, `print_perception`, `print_plan`, `print_check`, each with `-- --pretty` |
| Viewer (needs a display) | `bazel run --config=opt //:view_cell -- --seed 3` |
| The bay's real hardware: round tube, rails, modules, fastening points (beside the cell, not in it) | `docs/bay-hardware.md`, `bay/bay_hardware.h`, `models/bay.xml`, `//:print_bay`, `bay/bay_hardware_test.cc` |
| The container the cell is built into: members, openings, envelopes | `docs/bay-hardware.md` ("The container"), `src/container.h`, `models/container.xml`, `tests/container_test.cc` |
| The flat rack the new cell stands on | `docs/bay-hardware.md` ("The container"), `bay/flat_rack.h`, `models/flat_rack.xml`, `bay/flat_rack_test.cc` |
| The bay's model is generated: change the header, then regenerate | `bay/bay_model.h`, `bazel run --config=opt //bay:gen_bay > models/bay.xml`, `bay/bay_model_test.cc` |
| Locating a module before pinning: the nose, its capture range, a physics test | `docs/bay-hardware.md` ("Locating a module before pinning"), `bay/bay_hardware.h`, `//:print_bay -- --capture`, `bay/locate_physics_test.cc` |
| The new cell's layouts, as data (designed, not yet running; beside the cell, not in it) | `docs/layout.md`, `rover_cell/layouts/*.json`, `layout/layout.h` (its parts in `layout/layout_parts.h`, read by `layout/layout.cc` and `layout/layout_read.cc`), `arm/arm_catalog.h` |
| The flat rack cell's design: the chosen layout, ports, approaches, planned bay, margins | `docs/flat-rack-cell.md`, `rover_cell/layouts/flat_rack_*.json` |
| The two 20 ft flat racks cell, as checked, and planned in stages (no complete plan yet): layouts, staging, margins, gap, what blocks the plan | `docs/two-flat-racks-cell.md`, `rover_cell/layouts/two_flat_racks_*.json` |
| Two racks and stages of a layout: the reader of the racks, the rack each thing stands on and the tube's stages; the checks at every stage and at the ends of the racks' tolerance (gap rows) | `layout/layout_racks.h`, `layout/layout_stages.h`, `layout/layout_stage_rows.h` (the ways rows with the units) |
| Checks on a layout: transport, hold, reach, clearance, load, ways, time, and allowed, port, approach (new kinds; run 011's five layouts fail port and approach), and gap (two racks only) | `layout/layout_check.h`, `bazel run --config=opt //layout:check_layout -- --list`, `-- <name>`, `-- <name> --checks <kinds,...>`, `layout/layout_check_test.cc` |
| Rows without poses: allowed, port, the flat rack's transport | `layout/layout_rows.h` |
| What moves and what is there at a step, pairs by design, the one distance function | `layout/layout_scene.h` |
| Planned motion of three bays back to back: every move planned, the arms scheduled on one clock, verified; `cycle_s` is their average bay, `one_bay_s` bay 0 alone (`docs/scorecard.md`); `--margins` prints each bay's critical chain | `layout/layout_plan.h`, `layout/layout_bays.h`, `layout/layout_plan_stages.h` (stages and transfers), `layout/layout_critical.h` (the chain that ends at each release), `bazel run --config=opt //layout:plan_layout -- <name> [--bays N] [--summary\|--margins\|--out PATH]`, `rover_cell/plans/*.json`, `layout/plan_replay_test.cc`, `layout/plan_replay_committed_test.cc`, `layout/layout_plan_test.cc`, `layout/layout_bays_test.cc` |
| Playback of a committed plan (needs a display) | `bazel run --config=opt //layout:viewer_layout -- <name> --play`, `tools/video/play_gif.sh` |
| One module's cycle of the chosen plan in physics: the module arm on its servos, the record that `physics_share` counts | `docs/flat-rack-physics.md`, `physics/physics_run.h`, `bazel run --config=opt //physics:run_physics`, `rover_cell/physics/*.json`, `physics/physics_record.h`, `viewer_layout -- <name> --physics`, `tools/video/physics_gif.sh` |
| A layout as a model, and its viewer (needs a display) | `layout/layout_model.h`, `bazel run --config=opt //layout:viewer_layout -- <name> --state finished`, `layout/layout_model_test.cc` |
| A picture of any model from the plain viewer | `src/viewer.cc`, `viewer/viewer_lib.h` (`ParseViewerArgs`), `tools/video/shot_viewer.sh` |
| The rover cell's new code (the code of `src/` carries over to it and stays there) | `rover_cell/README.md`, `rover_cell/BUILD.bazel`, `bazel test --config=opt //rover_cell/...` |
| The layout generator's new code | `layout_gen/README.md`, `layout_gen/BUILD.bazel`, `bazel test --config=opt //layout_gen/...` |
| Tube placement in the field, new code | `field_placement/README.md`, `field_placement/BUILD.bazel`, `bazel test --config=opt //field_placement/...` |
| What the programs agree on, changed only through the owner: the rover's envelope and its reader | `interfaces/README.md`, `interfaces/rover_envelope.json`, `interfaces/rover_envelope.h` |
| Who may use what: the groups and the package directories, as data | `tools/architecture/deps.json`, `python3 tools/architecture/deps.py`, `docs/adr/0026-a-directory-for-each-program-and-shared-interfaces.md` |
| Design principles, decision records, the backlog of refactorings, and the checks that hold them | `docs/architecture/README.md` (start here), `docs/architecture/principles.md`, `docs/adr/`, `docs/architecture/backlog.md`, `tools/architecture/` |
