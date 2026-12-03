# interfaces/

What the three programs of this repository agree on: the rover cell (`rover_cell/`),
the layout generator (`layout_gen/`) and tube placement in the field
(`field_placement/`). One home for each shared figure, so that no program keeps its own
copy (P7 of `docs/architecture/principles.md`). ADR 0026 records why it exists.

## The rule: a change only through the owner

A file here changes only through the owner. An engineer who needs a change, a new
field or a figure set, does not make it in their task: they write it down for the
owner, with its effect on each program, and the owner decides. The change then lands
in one commit, which says what it changes for each program:

- **rover cell:** which of its pieces and tests read the field, and what they do now;
- **layout generator:** which layouts or generated rows move, or that none do;
- **tube placement in the field:** which placements, times or margins move, or that
  none do.

A figure of the envelope is set by changing its `value` from `null` to a number in the
unit beside it; the document's `status` becomes `"set"` once the owner has set the
figures the programs read. Until then the reader refuses every value (below), so no
program computes with a guess.

## Who may use it

Every program's directory, through `//interfaces` (its targets are visible to every
package). Nothing here may use a program's directory, nor `src/`: the shared contract
depends on no program's code. `tools/architecture/deps.json` holds this as the group
`interfaces` (no `may_include`), and `tools/architecture/ci.sh` fails on a wrong include
or Bazel dep.

## What it holds

| File | What |
|---|---|
| `interfaces/rover_envelope.json` | The rover's envelope: width, length, height, ground clearance, mass, payload, speeds, tube axis height range, rotation range, end height difference, axial travel, grip, alignment error. Each field has a unit and a value, `null` until the owner sets it; `status` is `"not set"`. |
| `interfaces/rover_envelope.h` | Its reader, `cell::interfaces::RoverEnvelope`: hands out a figure only when the document's status is `"set"` and the value is a number, and throws `NotSet` otherwise. |
| `interfaces/rover_envelope_test.cc` | The committed envelope has every field with its unit and no value, and the reader refuses what is not set. |

What it will hold, as the programs come to agree on it: the parts as all programs see
them (the tube, the module, the rails, their tolerances), the form of a row of the
field that the layout generator writes and the field placement reads, and the
interfaces between the rover and the cell. Each arrives through the owner, as above.

## Build and test

`bazel test --config=opt --config=agent //interfaces/...`. Units are SI throughout:
metres, kilograms, seconds, radians, newtons.
