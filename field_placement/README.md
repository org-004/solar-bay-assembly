# field_placement/

Tube placement in the field, its own directory: a Bazel package of its own
(`field_placement/BUILD.bazel`, ADR 0026). The program's new code goes here, with its
tests beside it as `*_test.cc`, so that its engineers land without touching the files
of the other programs.

## What belongs here

- The libraries, programs and tests that place tubes in the field with the rover: its
  stations along a row, its times, its margins, and their `BUILD.bazel` targets.
- Not: the parts and the arm's stack, which stay in `src/` and are used from here.
  Not: a figure the other programs also use, the rover's envelope first of all; that is
  in `interfaces/` and changes through the owner.

## What it may use

`//interfaces` and the groups of `src/` that `tools/architecture/deps.json` allows the
group `field_placement`: `base`, `planning`, `hardware`, `layout`, `arm`. Never
`rover_cell/` or `layout_gen/`, and nothing of `src/` uses this directory.
`tools/architecture/ci.sh` fails on a wrong include or Bazel dep; Bazel's visibility
refuses a dep on this package from any other.

## What is here

| File | What |
|---|---|
| `field_placement/row_travel.h` | The time to drive a row's stations, each leg a rest-to-rest trapezoid of `src/profile.h`. |
| `field_placement/row_travel_test.cc` | Its test. |

`bazel test --config=opt --config=agent //field_placement/...`
