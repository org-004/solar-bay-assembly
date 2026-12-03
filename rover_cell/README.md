# rover_cell/

The rover cell's own directory: a Bazel package of its own (`rover_cell/BUILD.bazel`,
ADR 0026). The rover cell's new code goes here, with its tests beside it as
`*_test.cc`, so that its engineers land without touching the files of the other
programs.

## What belongs here

- The rover cell's new libraries, programs and tests, and their `BUILD.bazel` targets.
- Its documents and small programs under subdirectories, each a subpackage when it has
  a `BUILD.bazel` of its own.
- Not: the existing code of `src/` (layouts, checker, planner, scorecard, physics).
  It carries over to the rover cell but stays in `src/` and `tests/`, one package at the
  top, until `src/` is split (ADR 0026, ADR 0018). Not: a figure the other programs also
  use; that goes to `interfaces/`, through the owner.

## What it may use

`//interfaces` and the groups of `src/` that `tools/architecture/deps.json` allows the
group `rover_cell`: `base`, `planning`, `hardware`, `layout`, `arm`, `physics`. Never
`layout_gen/` or `field_placement/`, and nothing of `src/` uses this directory.
`tools/architecture/ci.sh` fails on a wrong include or Bazel dep; Bazel's visibility
refuses a dep on this package from any other.

## What is here

| File | What |
|---|---|
| `rover_cell/tube_reach.h` | Whether the rover holds a tube at a height, from the shared envelope; refuses while the envelope is not set. |
| `rover_cell/tube_reach_test.cc` | Its test. |
| `rover_cell/bound/` | A lower bound on the cycle time that no layout beats, its program and test (`rover_cell/bound/bound.md`); a subpackage, `//rover_cell/bound`. |

`bazel test --config=opt --config=agent //rover_cell/...`
