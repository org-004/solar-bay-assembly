# interfaces/

What the three programs of this repository agree on: the rover cell (`rover_cell/`),
the layout generator (`layout_gen/`) and tube placement in the field
(`field_placement/`). One home for each shared figure, so that no program keeps its own
copy (P7 of `docs/architecture/principles.md`). ADR 0026 records why it exists.

## The rule: a change by a task that states its effect (C15)

The owner's constraint C15 (2026-12-02) replaced "a change only through the owner"
while the owner is away. A value here is set or changed by a task, under four
conditions:

- the task says what each program that reads it gains and loses:
  - **rover cell:** which of its pieces, layouts and tests read the field, and what they do now;
  - **layout generator:** which layouts or generated rows move, or that none do;
  - **tube placement in the field:** which placements, times or margins move, or that none do;
- the change is recorded below, under "Changes", with its date, run and reason;
- each field says its basis: decided (by the owner), derived (with the run), or ours;
  a field the form leaves open stays `null` with its reason;
- a change that would make another program's landed work fail names the repair
  and queues it, or is not made.

The owner is told; nothing waits for them. The change lands in one commit whose
message says the same. A figure is set by changing its `value` from `null` to a
number in the unit beside it; the document's `status` is `"set"` once the
programs' figures are set, and until then the reader refuses every value
(below), so that no program computes with a guess.

## Who may use it

Every program's directory, through `//interfaces` (its targets are visible to every
package). Nothing here may use a program's directory, nor `src/`: the shared contract
depends on no program's code. `tools/architecture/deps.json` holds this as the group
`interfaces` (no `may_include`), and `tools/architecture/ci.sh` fails on a wrong include
or Bazel dep.

## What it holds

| File | What |
|---|---|
| `interfaces/rover_envelope.json` | The rover's envelope: width, length, height, ground clearance, mass, payload, speeds, tube axis height range, rotation range, end height difference, axial travel, grip, alignment error, and (run 105) inner clear width, track, the field's acceleration, the cell floor's speed and acceleration. Each field has a unit, a value and its basis; `status` is `"set"` (run 105). The chosen form is in `form`, the last change in `set`. |
| `interfaces/rover_envelope.h` | Its reader, `cell::interfaces::RoverEnvelope`: hands out a figure only when the document's status is `"set"` and the value is a number, and throws `NotSet` otherwise. |
| `interfaces/rover_envelope_test.cc` | The committed envelope is set, has every field with its unit, a value for each but the three left open, figures that hold together, and the reader refuses what is not set. |

What it will hold, as the programs come to agree on it: the parts as all programs see
them (the tube, the module, the rails, their tolerances), the form of a row of the
field that the layout generator writes and the field placement reads, and the
interfaces between the rover and the cell. Each arrives by a task, as above.

## Build and test

`bazel test --config=opt --config=agent //interfaces/...`. Units are SI throughout:
metres, kilograms, seconds, radians, newtons.

## Changes

### 2026-12-03, run 105 (`105-the-rover-s-envelope-set`): the envelope set, form (b')

**What.** `status` "not set" to "set". The form is a straddle portal whose frame is at
least 11.2 m long between crossbeams that stand beyond the bay's ends (run 105's form
(b')): 3.50 m wide, 11.60 m long, 2.90 m high, 2.45 m free under the crossbeams, track
3.15 m, inner clear width 2.97 m, 2,500 kg, payload 450 kg, the tube's axis 1.40-2.10 m.
Five fields added (`inner_clear_width`, `track`, `accel_travel`, `speed_cell`,
`accel_cell`), each with the program that reads it. Left `null`, with the reason in
the field: `speed_working`, `grip_force`, `alignment_error`. Every figure and its basis is
in `interfaces/rover_envelope.json`; the comparison and the sketch in
`docs/rover-envelope.md`.

**Why.** The rover is shared and no program could compute with it. Run 105 compared
three forms against the rover cell as landed (`layouts/rover_cell_first.json`, run 093):
none fits its 1.5 m lane. The portal with crossbeams over the bay (run 100's
recommendation) blocks the module arm over modules 3 and 7; a side-transfer rover of track
2.0 m keeps the cell's lane narrower (2.6 m) but its wheels push the pin arms out of
reach and it costs the field 1.15 s a bay and most of its tip margin. Form (b') leaves
nothing over the bay; with the lane at 3.8 m and the arms placed as
`docs/rover-envelope.md` says, every reach, clearance and approach row of
`check_layout` passes on a variant of `rover_cell_first`.

**Rover cell.** Gains: the figures it needs to draw a layout (width, track, inner clear
width, the axis range that holds its 1.85 m, the floor's 3.0 m/s and 2.0 m/s²; 093 used
0.5 m/s and 0.5 m/s², provisional); nothing over the bay while it is built; no body under
the tube, so the pin arms' reach is no longer limited by a body's height. Loses:
`layouts/rover_cell_first.json` no longer describes the shared rover (its figures are run
088's, marked provisional, and nothing reads the envelope from it, so it still passes).
The repair, queued for rover-cell: a layout for the portal, with the lane 1.5 to 3.8 m;
the pin arms and the strap-bolt arm on the lane floor inside the portal, the pin arms 1.20 m
from the tube's axis (was 1.35 m), their pin nests inside too; the module arm, its pallet
and rail rack 0.40 m further out; the arms stowed below the cradles while the portal
moves; and the layout form extended so that an arm may stand on the lane floor (today
every arm stands on a platform). `rover_cell/tube_reach_test.cc` now checks the committed
envelope's answer (1.85 m is held) instead of its refusal.

**Layout generator.** No layout or generated row moves: no file of `layout_gen/` reads
the envelope. Its future rover-cell layouts take their rover from here.

**Tube placement in the field.** Gains: the figures it designs its attachments within,
and the portal run 100 recommended and run 104 simulated (track 3.15 m, 2.60 s floor,
+36 to +37° tip margin on a 15 % cross slope), with `speed_travel` 1.0 m/s and
`accel_travel` 1.0 m/s² for `field_placement/row_travel.h`. Loses: the frame is 11.6 m long
instead of about 5 m (more room to turn at a row's end, more mass); run 104's model has a
4.5 m wheelbase, conservative in pitch for this frame, and its tests do not read the
envelope, so none fails. The cradles are C-arms from one side (+X) only.

