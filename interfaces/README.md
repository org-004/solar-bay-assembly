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
| `interfaces/rover_envelope.json` | The rover's envelope: width, length, height, ground clearance, mass, payload, speeds, tube axis height range, rotation range, end height difference, axial travel, grip, alignment error; (run 105) inner clear width, track, the field's acceleration, the cell floor's speed and acceleration; (run 145) wheelbase, steering lock, turning radius, the cradles' side-shift range, the masts' positions along the bay, the pile-free span. Each field has a unit, a value and its basis; `status` is `"set"`. The form, since run 145 the rover beneath the modules (run 140's machine), is in `form`, the last change in `set`, the record it replaced in `replaces`. |
| `interfaces/rover_envelope_105_portal.json` | Run 105's straddle portal, form (b'), as run 105 set it, `status` `"superseded"` (run 145; `superseded` says by what and why). Kept, figures unchanged and readable, for the work landed on the portal: the portal cells (`rover_cell/layouts/rover_cell_v2*.json`, `rover_cell_v3.json`) read their figures here (`layout/layout_rover.h`, `RoverEnvelopePath`), and field placement's model of runs 104-127 is the portal's. Nothing new is built on it; it goes when no landed work reads it. |
| `interfaces/rover_envelope.h` | Its reader, `cell::interfaces::RoverEnvelope`: hands out a figure only when the document's status is `"set"` (or `"superseded"`, a replaced record) and the value is a number, and throws `NotSet` otherwise. |
| `interfaces/rover_envelope_test.cc` | The committed envelope is set, has every field with its unit, a value for each but the three left open, each of run 145's fields with run 140's figure, figures that hold together; the portal's record is superseded and still hands out its figures; and the reader refuses what is not set. |

What it will hold, as the programs come to agree on it: the parts as all programs see
them (the tube, the module, the rails, their tolerances), the form of a row of the
field that the layout generator writes and the field placement reads, and the
interfaces between the rover and the cell. Each arrives by a task, as above.

## Build and test

`bazel test --config=opt --config=agent //interfaces/...`. Units are SI throughout:
metres, kilograms, seconds, radians, newtons.

## Changes

### 2026-12-03, run 145 (`145-the-rover-beneath-the`): the rover beneath the modules replaces the portal

**What.** `interfaces/rover_envelope.json` holds the owner's rover beneath the modules as run
140 sized it, `status` "set": a body 5.20 x 1.40 m, 0.85 m high at rest (body 0.70 m, cradles
lowered), ground clearance 0.20 m, 1,500 kg, payload 450 kg, track 1.10 m; two masts at
`hold_3`/`hold_7` whose cradles clamp the tube from below (≥ 4.4 kN each) and hold its axis
0.912-2.262 m above the ground, roll ±10°, the ends ±0.556 m apart in height; 0.40 m along the
axis by driving; speeds unchanged (run 099). Eight fields added for what the portal had no field
for: `wheelbase` 4.60, `steering_lock` 0.6109 rad (35°), `turning_radius` 3.29,
`cradle_side_shift_min`/`_max` ±0.245, `mast_y_min`/`_max` ±2.288 (from the bay's centre), and
`pile_free_span` 7.20 m. Left `null`: `speed_working`, `alignment_error`, and
`inner_clear_width` (no portal). `grip_force` is now set. Run 105's portal is kept, unchanged,
as `interfaces/rover_envelope_105_portal.json`, `status` "superseded"; the reader hands out a
superseded record's figures. Every figure and its basis (decided, derived with the run, ours)
is in the JSON; the sketch and the comparison with the portal in `docs/rover-envelope.md`.

**Why.** The owner replaced run 105's straddle portal as the shared rover's form
(`directives/objectives.md`, "Beneath the modules and between the piles" and "The machine and
its way in and out"). Run 140 sized the machine; run 144 found that no variant of it enters
every bay of a uniformly piled row (at most (S − L − 0.85)/S of bays) and that only a shorter
body (`hold_4`/`hold_6`) enters more, at half the carried bay's first mode and a re-laid cell,
so 140's machine is the envelope and the 7.20 m pile-free span a stated requirement on the
field's pile plan (one pile per bay, 0.5 m before each joint, as the field placement model has
it: 10.616 m, +3.42 m). Keeping the portal as the envelope would leave both programs computing
on a form the owner replaced; replacing it outright would fail the portal cells (C13).

**Rover cell.** Gains: a rover that stands under the bay, nothing beside or over it, so the
lane needs only ≥ 1.68 m (width 1.40 + 2 x (0.10 + 0.0125 + 0.015) = 1.655 m) instead of
≥ 3.8 m; the pins stay reachable from below (run 140, R6: 36/36 lockbolts and 10/10 strap bolts,
the nearest pin 0.398 m from a cradle's end, a cradle up to 0.91 m long blocks none; the body
top 1.19 m under the rails at axis 1.85 m), and the axis range 0.912-2.262 m still holds the
cell's 1.85 m; the masts' positions, the cradles' side-shift and the grip force as fields.
Loses: the portal cells `rover_cell_v2`, `rover_cell_v2_ma2`, `rover_cell_v2_ma2_follow`,
`rover_cell_v2_ma2_pin3`, `rover_cell_v3` and `rover_cell_v4` (run 130) are on the superseded form: they read the portal's
figures from `interfaces/rover_envelope_105_portal.json` (`layout/layout_rover.cc`,
`RoverEnvelopePath`; `BUILD.bazel`, `LAYOUT_FILES` and the check reports) and check exactly as
before (run 145 printed every layout's check and `cycle_s` before and after: identical).
`rover_cell_first` and `rover_cell_v1` carry run 088's provisional body in the layout and read no
envelope: unchanged (with run 140's rover `rover_cell_first` would pass 999 of 1,000 rows, the
lane failing). Run 130's `rover_cell_v4` landed on the portal and work queued on it (141, 142) still checks
against the portal's record. `rover_cell/tube_reach_test.cc` checks the new range (1.85 m held; 0.91 and
2.27 m not). The repair, queued for rover-cell: re-lay the cell around the rover beneath the
modules (lane 1.5 to ≥ 1.68 m, the pin arms working from below either side of the body, the
layout form's rover read from this envelope), then drop the portal record.

**Layout generator.** No bench row or generated layout moves: no file of `layout_gen/` reads
the envelope; constraint-set/1's rover is the portal of the checker's commit, whose figures
`check_layout` now reads from the portal's record, unchanged; so does run 137's generator
(`layout_gen/rover/`, its templates the portal cells `rover_cell_v2`/`v2_ma2`), whose results
rest on the same checker. Its texts (`bench/schema_1.json`, `bench/harness.py`,
`bench/draw_1.py`, `bench/README.md`, `rover/templates/`) still name
`interfaces/rover_envelope.json` for that portal; the repair, queued for layout-gen after 137:
name the portal's record there, and a constraint set on the new rover once the cell is re-laid.

**Tube placement in the field.** Gains: the machine it is to be rebuilt on (task 146): track
1.10 m, wheelbase 4.60 m, steering and turning radius for the parallel-park entry, the masts at
`hold_3`/`hold_7` with the cradles' side-shift for across, yaw and the stopping error, the
0.40 m drive home for the insertion, and `pile_free_span` 7.20 m as a requirement on the row's
pile plan. Loses: the portal model of runs 104-127 (`field_placement/placement_model.h`: track
3.15 m, 2,500 kg, wheels 11.2 m apart, straddling the pile line) is superseded; its numbers
(3.535 s at zero errors, 4.359 s fastened, the 2.60 s floor) stay as history, measured on a
form that is no longer the rover. Its code reads no envelope file; it builds and its tests pass
unchanged, its comments now naming the portal's record.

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
three forms against the rover cell as landed (`rover_cell/layouts/rover_cell_first.json`, run 093):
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
`rover_cell/layouts/rover_cell_first.json` no longer describes the shared rover (its figures are run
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

