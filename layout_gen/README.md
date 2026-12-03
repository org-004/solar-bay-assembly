# layout_gen/

The layout generator's own directory: a Bazel package of its own
(`layout_gen/BUILD.bazel`, ADR 0026). The generator's new code goes here, with its
tests beside it as `*_test.cc`, so that its engineers land without touching the files
of the other programs.

## What belongs here

- The generator's libraries, programs and tests: what proposes layouts, rows and
  their parameters, and their `BUILD.bazel` targets.
- Not: the layouts' form, reader and checker, which stay in `src/` (group `layout`)
  and are used from here. Not: a figure the other programs also use; that goes to
  `interfaces/`, through the owner.

## What it may use

`//interfaces` and the groups of `src/` that `tools/architecture/deps.json` allows the
group `layout_gen`: `base`, `planning`, `hardware`, `layout`. Never `rover_cell/` or
`field_placement/`, and nothing of `src/` uses this directory.
`tools/architecture/ci.sh` fails on a wrong include or Bazel dep; Bazel's visibility
refuses a dep on this package from any other.

## What is here

| File | What |
|---|---|
| `layout_gen/row_offsets.h` | The offsets of a layout's rows, a pitch with a seeded jitter, drawn through `src/portable_random.h`. |
| `layout_gen/row_offsets_test.cc` | Its test. |
| `layout_gen/constructive/` | The constructive generator (run 103): a checked witness cell copied, the set's figures written in, pruned and checked once; its `README.md` gives the commands and what it adapts. |
| `layout_gen/rover/` | The `constraint-set/1` generator (run 137): a rover template copied, the set's figures and the moves shown on the pinned checker written in, no checker call; its `README.md` gives the command, the moves probed and their evidence. |
| `layout_gen/bench/` | The benchmarks of constraint sets (`constraint-set/0` on the two-rack form and `constraint-set/1` on the lane-and-rover form, run 133; 30 public sets each, held-out sets drawn at scoring) and the harness that scores a generator on them; its `README.md` says how to run it. |

`bazel test --config=opt --config=agent //layout_gen/...`
