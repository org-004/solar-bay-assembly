# The scorecard of a layout

The owner steers the cell by ranked measures and does not weight them: there is no
combined score. The scorecard of a layout lists each measure with its rank, which way is
better and how it is known, then the gates the layout must pass. The definitions live in
the opening comment of `layout/scorecard.h`; this document says them in words, and the
program prints the figures.

## Running it

- `bazel run --config=opt //layout:score_layout -- <name>` prints the scorecard of one layout:
  the measures, the gates, the breakdowns of the part count, the driven axes and the mass
  in transit, and the operations by kind. It prints from the committed `rover_cell/scores/<name>.json`
  when that file's three sha256 (layout, plan, rates) match the files as they are, which
  takes well under a second; otherwise it computes the scorecard afresh, running
  `CheckLayout` and `VerifyPlan` (about 16 s), and says so on standard error.
- `-- <name> --json` prints the same scorecard as JSON; `-- <name> --write` writes it to
  `rover_cell/scores/<name>.json`.
- `-- <name> --refresh` (and `-- --all --refresh`) writes a card whose three sha256 match
  again with the blocks that need neither the checker nor the verifier made afresh: the mix,
  the process seconds and the motor torque gate (a few seconds a layout). A stale card is
  refused (exit 2): write it with `--write`. A committed card without the torque gate is
  printed with the gate computed afresh and a note on standard error (task 199).
- `-- --all` prints one row per layout that has a committed scorecard (`rover_cell/scores/*.json`),
  one column per measure, and the gates as one column; `-- --all --write` first writes the
  scorecard of every layout that has a committed plan.
- The exit code is 0 when every gate passes, 1 when one fails, and 2 for a layout without
  a committed plan, an unknown layout or a usage error.
- **An existing card is main's (task 509, the owner's rule C8).** A branch that moves cards (a planner,
  checker, verifier, torque, motor, mass-row, bound, physics-record or rates edit) does not write them again:
  `.github/workflows/scores.yml` computes each kept card again with `--write` on `main` when it is started by
  hand (`gh workflow run Scores`), and commits it only when its bytes changed, with a stamp (`rover_cell/scores_stamps.json`) naming the
  commit it was computed at. Kept: the cards `//layout:scorecard_test` compared on every push before 509 (the
  lines and the reference v17_legs pair); frozen: the weekly layouts', held by `scorecard_weekly_test`.
  `python3 tools/publish/scores.py status` says which card is stale and why. A new layout's first card is
  still written on its branch (`--write`, or `tools/evolution/add.sh`); `score_layout_test` fails a committed
  plan without a card. Never run `--all --write` or `--all --refresh` on a branch.

A layout needs its file `rover_cell/layouts/<name>.json` and its committed plan `rover_cell/plans/<name>.json`.
Every figure that the checker or the planner computes is taken from their code
(`CheckLayout`, `VerifyPlan`, `TransportMassParts` of `layout/layout_rows.h`) and never
computed a second time. A figure that is not known is printed as `none`.

How a figure is known, in the word of the `known` column:

- **measured**: a run in physics produced it.
- **planned**: the figure of a committed motion plan.
- **counted**: counted from the layout file or the plan by a rule written in
  `layout/scorecard.h` and in this document.
- **modelled**: a model over counted operations, such as the expected failures.
- **none**: not known. The basis column says why.

The figures of the versions older than layouts (`rover_cell/versions.json`, `figures`) use
two words more, because their documents report figures of those kinds: **assumed** (a
figure chosen or designed, marked `ours` or an owner's choice in its document) and
**derived** (computed from other figures by the formula its document gives).

## The measures

Ranks are the owner's: P0 first. Within a rank the measures are not ordered.

| Rank | Measure | Better | Known | Unit |
|---|---|---|---|---|
| P0 | `cycle_s` | lower | planned | s |
| P0 | `failures_per_bay` | lower | modelled | 1 |
| P0 | `physics_share` | higher | counted or measured | 1 |
| P1 | `part_count` | lower | counted | 1 |
| P1 | `arms` | lower | counted | 1 |
| P1 | `driven_axes` | lower | counted | 1 |
| P1 | `placement_mm` | lower | none | mm |
| beside (a gate since 2026-12-09) | `mass_in_transit_kg` | gate | counted | kg |
| P2 | `input_tolerance` | higher | none | mm |
| P2 | `plan_s` | lower | none | s |

**`cycle_s`** (P0, lower, planned). The time a bay takes when the cell builds bays one
after another: the committed plan holds three bays planned back to back
(`layout/layout_bays.h`), and `cycle_s` is (end of bay 2's `bay_out` − start of bay 0's
`tube_in`) / 3. It is kinematic, on assumed speeds and process times
(`docs/flat-rack-cell.md`), so it is a planned figure and not a measured one. Two figures
stand beside it and are not ranked measures: `one_bay_s`, bay 0 alone from the start of
its `tube_in` to the end of its `bay_out` (the plan's `bay_planned_s`, and what `cycle_s`
was before the plans held three bays), and `interval_s`, from the end of bay 1's `bay_out`
to the end of bay 2's. `score_layout` prints both beside `cycle_s`, and `--all` and
`--json` carry them. A plan of one bay has `cycle_s` equal to `one_bay_s` and no
`interval_s`. [`docs/three-bays.md`](three-bays.md) gives the rules of the three bays, the
layouts' figures and where the time between bays goes.

### The mix of 8 and 9 module bays

The program's measure since 2026-12-04 (the owner, `directives/objectives.md`, Program 1,
P0) is **seconds a module over a mix of bays**: three bays back to back of 8 modules and
three of 9, all the seconds over all 51 modules. One layout builds both: a layout `<name>`
of 9 modules (`bay_modules` 9, the default) and its twin `<name>_m8` of 8, made by
`rover_cell/bay_count/make_m8.py` with no station moved (task 196). When `<name>_m8` and
its plan are committed, the scorecard of `<name>` carries a `mix` block
(`layout/scorecard_mix.cc`, `ComputeMix`), which `score_layout` prints after the figures
and `--json` and `--write` hold:

| Measure | Rank | Definition |
|---|---|---|
| `s_per_module` | P0 | (`cycle_s` at 8 + `cycle_s` at 9) / 17: three bays of each, so 3 × (c8 + c9) seconds over 3 × 17 modules. `cycle_s` at 9 is this card's; at 8 the twin's committed three-bay plan's, as its own scorecard computes it. |
| `s_per_module_m9` | beside | `cycle_s` at 9 / 9. |
| `s_per_module_m8` | beside | `cycle_s` at 8 / 8. |
| `s_per_module_worse` | beside | The larger of the two; the basis names the type. |
| `s_per_module_bound` | beside | (bound at 8 + bound at 9) / 17, each `bound_s` of `rover_cell/bound`'s `bound::Compute` on `rover_cell/bound/<layout>.json`; none when either file is missing. |

The block also records the twin's layout and plan sha256 and the two bound files' sha256,
and the two `cycle_s` and bounds it used; a committed card whose block no longer matches is
printed with the mix made afresh (and a note to `--write`). It is not the mean of the two
types' seconds a module, which would weigh a module of an 8-module bay more than one of a 9.
A layout that cannot build one of the two types has no `mix` block and no figure. The scored
mix is two plans of three bays each.

### The changeover between bay types (run 206)

`plan_layout <name> --bays 9,9,9,8,8,8,9` plans one run of bays whose counts differ bay to
bay on the one cell: a bay of 9 is `<name>`'s, a bay of 8 its twin `<name>_m8`'s (the same
cell, `rover_cell/bay_count/`), each with its own tube, rails, modules, steps and checker
report; the bays are joined on one clock as any plan's (`layout/layout_bays.h`, `PlanBays`,
`BayRun`). The plan names its twin and records each bay's count (`bay_modules`, `twin`,
`twin_sha256`); `VerifyMixedPlan` verifies each bay against its own layout. Takes go on
along the pallets; when fewer modules are left than a bay takes, a full set of pallets is
there for it (the exchange is not planned). The committed run is
`rover_cell/plans/mixed/<name>_mix.json` (a directory of its own: the plans beside it are
one layout's each).

When it is committed, the `mix` block also holds its sha256 (`plan_mix_sha256`) and three
measures, beside:

| Measure | Definition |
|---|---|
| `changeover_s_9to8` | The interval of the first bay of 8 after a bay of 9, less the steady interval of 8. |
| `changeover_s_8to9` | The same into 9. |
| `s_per_module_six` | The run's first six bays (three of 9, then three of 8): bay 0's `tube_in` start to bay 5's `bay_out` end, over 51 modules. |

A bay's **interval** runs from the start of its `tube_in` to the start of the next bay's (the
last bay's to when the next tube would start, `NextTubeStart`). The **steady interval** of a
count is the mean interval of the run's bays of that count that follow a bay of the same
count. The changeover is what the cell spends, or saves when negative, on the bay that
changes type; a later bay of the new type is steady by definition. The scored
`s_per_module` stays the two-plan formula.

### Process seconds, assumed and backed

Program 1's P1 (the owner, 2026-12-04) asks how much of the planned figure rests on a
process time with no source but our own estimate. Every card carries a `process` block
(`layout/scorecard_process.cc`, `ComputeProcessSeconds`), and the `mix` block carries the
twin's as `process_m8`, so the card of a chosen 9-module layout states both types.
`score_layout` prints them after the mix. They are computed from the layout and the
committed plan, without the checker; a committed card whose block no longer matches is
printed with it made afresh (and a note to `--write`).

- **A process second** is a second of a plan segment of kind `work` of one of the bay's
  steps, or of the bay's `clamp` event (the rover's `align_s`). Its kind comes from the
  step's text (`take rail` rail_take, `set rail` rail_set, `bolt rail` strap_bolt,
  `take module` module_take, `set module` module_set, `locate`, `pin`, `swage`,
  `take a pin magazine` pins_take, `tool change` tool_change, and `clamp`).
- **Its class** comes from the `basis` of the layout's work row of that kind and arm (the
  rover's `align_s` figure for the clamp). The words are fixed: `ours` is **assumed**, our
  own estimate; `measured` (a measurement) and `vendor_fed` (a vendor's cycle that includes
  feeding and engaging the part) are **backed**. The layout's load refuses any other word
  in a work row and names the row. Rows of one kind and arm whose words differ count as
  assumed; a tool change, which has no row, is assumed.
- **The critical path** of bay 0 (run 198's rule) is walked back from the start of bay 1's
  `tube_in` (the start of bay 0's `bay_out` in a plan of one bay) to the start of bay 0's
  `tube_in`. At each point it takes a busy activity (an arm's move, approach, work or
  retreat; a rover event: tube_in, clamp, transfer, bay_out) that ends at that point,
  preferring the resource of the link before, then the one that resource's wait ending
  there names. A wait is never on the path; the activity whose end released it is. Where
  nothing ends and the wait is "for X to pass", the path goes on in X's activity running at
  that point, and only its part before the point counts (`pass_links`; 6 on v8 at either
  size). The links join with no gap, so the path's seconds (`span_s`) are bay 0's span to
  the next tube in.
- **The figures:** `all_s` (every process second of bay 0) and `critical_s` (those on the
  path), each split into `_assumed_s` and `_backed_s`, and `kinds`: one entry a kind with
  its basis word, class, `all_s` and `critical_s`.
- **Bay 0 is the figure.** Bays 1 and 2 of a back-to-back plan have their clamp under the
  bay before's bay out, off their path: on v8 they have 207.87 and 208.03 s critical
  against bay 0's 213.07.

The P1 KPI `assumed_s` (`kpi/rover_cell.py`) is `critical_assumed_s` of each type of the
chosen version.

**`failures_per_bay`** (P0, lower, modelled). The sum, over the kinds of operation, of the
count of operations of that kind in one bay of the plan (bay 0's steps) times the rate of that kind in
`rover_cell/scores/rates.json`. The rates are described below. The program also prints the share of
the figure that rests on rates whose basis is `ours`.

**`physics_share`** (P0, higher, counted or measured). The share of one bay, `one_bay_s`,
that a committed run in physics carried out; a plan of three bays does not dilute it. A committed run is the file `rover_cell/physics/<layout>.json`,
written by `//physics:run_physics`; it holds, for each step the run covered, what the run measured
(see `physics/physics_record.h`). A step counts as carried out in physics when two things hold:
its least clearance in physics, between the moving arm with its tool and part and everything
else, is at least the layout's `clearance_m` (0.015 m for the flat rack layouts; a pair in a
working zone counts with its relief, `clearance_m - work_clearance_m`, added), and the
module the run carried ends within the gate on its rails: at most 3 mm from its place in the
rails' plane and at most 0.15 degrees of yaw, measured from the rails as they lie. The
figure is the planned seconds the steps that count cover, the union of their spans (two arms'
steps at once count once; run 154), divided by `one_bay_s`. It is
`measured` when a record is used. A layout without a record has 0, `counted`, as before. A
record that does not agree with the committed plan (another plan sha256, a step the plan
does not have or with other times, a stored flag the rule does not give) counts nothing: the
figure is 0 and the basis says what does not agree. The scorecard file then holds the
sha256 of the record (`physics_sha256`), so that a changed record makes the committed card
stale.

A record may also hold rail sets beside its takes (since run 074): the module arm's set of a
rail, carried at the gripper and set on the tube in physics. A rail set's step counts by the
rail gate of `docs/flat-rack-physics.md` ("The rail gate": the same clearance, every motor below
its limit, and the rail within its play on the tube), and its planned seconds are summed with
the takes'; the basis names the rails that count after the modules.

A record holds one take or several (since run 071). Each take is one module's take and the
set after it, with its own module, `module_take` index, steps and set-down, and each step is
judged against its own take's set-down; the figure sums the counting steps of every take.
`run_physics <layout> --take K` writes a record of one take, in the format of the records
written before run 071 (their text and sha256 are unchanged); `--take` given more than once,
or `--bay 0` for every module take of bay 0, runs each take on its own from the plan's state
at its start and writes one record with a `takes` list. One bay is counted once: the
denominator is one bay, so a record that holds the same module twice, or steps of two bays
of the plan (bays 1 and 2 repeat bay 0's modules), does not agree with the plan and counts
nothing. The basis names the counting steps and the modules they belong to. A step that
fails the rule stays in the record, uncounted.

Every arm and every stage (since run 204). `run_physics <layout> --bay 0` runs the steps of
every arm in every stage of bay 0, each in a model of its stage (the tube, the bay built so
far and the rover at that stage's place; the transfers between stages are not run): the
module takes and sets and the rails' takes and sets as before (a rail's take now runs with its
set), and in `arm_steps` every other step of an arm (the pin arms' magazine takes, locates,
pins and swages, the bolt arm's strap bolts, every arm's way back to its wait pose), each arm
on its own servos and the vendor's masses, inertias and torque limits (`models/arm.xml`,
`kr20_r1810_2.xml`, `kr10_r1100_2.xml`). Such a record's steps hold `torque_ratio`, and a step
then also needs every motor below its limit to count, and `spans`, the seconds of the step
that may count: its moves, approaches and retreats; its waits while the arm holds a part (a
take-ahead set holds its module in a wait the plan gives the set before its start); its
work where physics carries out what it does (a module, rail or pin magazine gripped, or a part
set and let go). A fastening's dwell (locate, pin, swage, strap bolt: the arm stands at its
work pose while a process whose force is not modelled runs) never counts, nor does a wait with
nothing held. A counted step covers its spans; a step without them (records before run 204)
its whole start to end. The basis then names how many steps of each arm count.

**`part_count`** (P1, lower, counted). The pieces of equipment of the cell, by the rule
below.

**`arms`** (P1, lower, counted). The arms of the layout.

**`driven_axes`** (P1, lower, counted). Counted from the layout: each arm's joints (six for
every arm of `arm/arm_catalog.h`), each arm's track (one), each tool (one, because every
tool of these layouts drives something), each grip of the holder (one) and the holder's end
unit's angle pin (one).

**`placement_mm`** (P1, lower, none). The placement error of a module. Nothing is sensed
in the flat rack cell, so no error is measured that the cell could know. Run 019's run in
physics sets one module down 0.20 mm and 0.005 degrees from its place
([`flat-rack-physics.md`](flat-rack-physics.md)), but that is the true pose in simulation
without sensing, and by "What would make it measured" below this measure needs the
modules held and sensed; it stays `none`. The stand-in cell has a figure
(`docs/gate.md`), but it is another cell's and is not entered here.

**`mass_in_transit_kg`** (beside, gate, counted). The mass the owner's definition counts, from
the parts of the transport row. The rule is below. Since task 329 a layout with rows in
`rover_cell/mass/rows.csv` is counted whole instead: see "The whole cell's mass in transit"
below. Since 2026-12-09 (the owner; task 409) the mass in transit is a gate on each platform,
not a measure to lower: the figure is printed beside the gates and ranks nothing.

**`input_tolerance`** (P2, higher, none). The largest error of the infed parts that the
cell still places in tolerance. Nothing is sensed in the cell, so no error of the infed
parts is measured or corrected.

**`plan_s`** (P2, lower, none). The time that `plan_layout` took to plan the bay. The
committed plan does not hold that time, so it is not known.

## The gates

A layout passes when all four hold (five with `margins.work_clearance_m`).

**Rules apart from the cards (task 453).** The limits of `check_rows_failed`, `mass_in_transit_kg`,
`transit_load_a_kg`, `transit_load_b_kg` and `s_per_module` are rules: `layout/gate_rules.json`, compiled into
the scorer (`layout/gate_rules.h`) and read by every Python reader (`tools/evolution/gates.py`). A card holds
such a gate's figure, unit and what it is of, never its limit, sense or verdict: those are made where the card
is read. A change of one of these rules is `layout/gate_rules.json` and `//layout:gate_rules_test`, and no card
under `rover_cell/scores/` is rewritten. A card written before task 453 still holds them; it reads with today's
rule. The clearance gates' limits are the layout's own margins and the torque gate's the arms' measured limits
(the worst segment is chosen against them): those stay in the card.

| Gate | Figure | Limit |
|---|---|---|
| `check_rows_failed` | rows of `check_layout` that do not pass | at most 0 |
| `least_clearance_m` | the least distance over the plan's schedule, from `VerifyPlan`; with `work_clearance_m`, of the pairs outside working zones, its pair, step and instant in the basis | at least the layout's `margins.clearance_m` |
| `least_work_clearance_m` | only with `work_clearance_m` (C16, run 149): the least distance of the pairs inside working zones (a tool and its held part at a still workpiece and the parts directly beside it, on the approach leg, at work and on the retreat leg; `layout/layout_parts.h`, `Margins`), its pair, step and instant in the basis | at least the layout's `margins.work_clearance_m` |
| `mass_in_transit_kg` | the measure of the same name, for a layout without rows in `rover_cell/mass/rows.csv` | at most 10,700 kg, the same gate as each platform's below (`layout/gate_rules.json`; 13,608 kg, 30,000 lb, until task 422) |
| `transit_load_a_kg`, `transit_load_b_kg` | instead of `mass_in_transit_kg` for a layout counted whole (task 329): each platform's rows, its skid and all it carries | each at most 10,700 kg (the owner, 2026-12-09: each platform on its own 20 ft tandem low-deck rollback, whose drive tandem binds, run 413; `layout/gate_rules.json`). Either platform over it fails the card, as a torque gate does |
| `s_per_module` | a layout counted whole with the mix: seconds a module over three bays of 8 and three of 9 | less than 18.0 s (the owner, 2026-12-08) |
| `motor_torque_ratio` | task 199: the worst demand of torque over a motor's limit, by inverse dynamics over every gated arm (every arm since task 220), joint (1 to 6 and the track) and segment of the committed plan's bays; the basis names the arm with the least margin to its limit, its joint, step, bay and segment, any arm not gated, and the limits' measure | at most the arm's model's limit (task 220; since task 227 on KUKA's motors): KR 210 0.88, KR 20 0.90, KR 10 0.93 |

### The motor torque gate (task 199)

The owner's P1 of 2026-12-04: every joint of every arm within its motor's torque over the bays
of the plan, or the version is not chosen. `layout/scorecard_torque.h` runs every segment of
the plan with a path (moves, approaches, work, retreats; not waits) of each arm through
`ArmDynamics::AlongSegment` (`layout/layout_torque.h`): `mj_inverse` along the segment as the
plan times it, at its own `speed_scale`, the tool on the flange and the held part rigid. The
card's `torque` block holds each arm's worst ratio with its joint, step, bay and segment;
`score_layout` prints it under the gates.

- **Gated arms.** An arm whose catalogue model carries motor torque limits, each axis's limit
  its actuator's `forcerange`, the vendor's URDF `effort` (kroshu/kuka_robot_descriptions at
  `d2fa437`): the KR 210 R2700-2 (`models/arm.xml`) and, since task 220, the KR 20 R1810-2 of
  the pin arms and the KR 10 R1100-2 of the bolt arm (`models/kr20_r1810_2.xml`,
  `kr10_r1100_2.xml`, servos since run 204; the xacro's line of each limit is in the model's
  comment). An arm of any other model is listed as not gated, by name. A gated arm whose model
  cannot be built is an error. A held pin magazine (no body in the model) is 0.5 kg at the
  tool's working site.
- **The limits: physics-safe (task 220).** Physics reads above inverse dynamics: the servos
  lag their targets and push back. Each model's limit is 1.0 less the largest excess of
  physics over inverse dynamics on any of its arms and joints, run unclipped, on v39 and its
  twin, bay 0, every arm and stage, rounded down to 0.01 (`TorqueLimitOf`; the measurement in
  `docs/rover-cell-r1/run220/`): KR 210 **0.92** (+0.0781, module_arm j1, step 59: physics
  0.9746, inverse dynamics 0.8965), KR 20 **0.87** (+0.1281, pin_arm_b j2), KR 10 **0.86**
  (+0.1388, bolt_arm j1). The KR 20 and KR 10 clip in the committed records (204), so their
  excess was measured on a scratch run with their force limits four times the vendor's.
  An arm passes when its worst demand is at most its own model's limit; the gate's figure and
  limit are those of the arm with the least margin. One limit for all three would hold the
  KR 210s to the KR 10's excess, which physics does not show on them.
- **Both types.** The 9-module card's mix block carries `torque_m8`, the twin's gate from its
  own card. `tools/evolution/bay_types.py` (`promote.sh`, task 452) refuses a chosen version when either card fails a gate or has no
  `motor_torque_ratio` gate. `//layout:torque_gate_test` makes a plan fail (module_arm_a's
  moves at speed scale 1) and shows it refused, and one move of a pin arm and of the bolt arm,
  alone, pass as planned and fail at speed scale 2.5.
- **Figures (task 220, 2026-12-05).** Every registered version fails the gate on its pin or
  bolt arms. v39 `rover_cell_v11` 1.4499 against 0.87 (pin_arm_b j2, step 294, a retreat; its
  KR 210s pass: module_arm_a 0.9000 and module_arm 0.8965 against 0.92; pin_arm_a 1.4416, the
  bolt arm 1.1948 j3 against 0.86), its twin the same 1.4499 (step 277). Before task 220 (KR 210s
  only, limit 1.0): v39 0.9000, twin 0.8999; v1 to v4 failed (1.42 to 1.51), v5 to v10 passed
  (0.83 to 0.96).
- **The correction (task 223, 2026-12-05).** v40 `rover_cell_v12` is v39 with the KR 20 pin
  arms' and the KR 10 bolt arm's moves and legs timed from their own torque
  (`move_torque_limit` 0.86 and 0.85, one hundredth under the gate): it passes at 0.8597, the
  least margin pin_arm_a j2 against 0.87 (pin_arm_b 0.8594; the bolt arm 0.8414 against 0.86;
  module_arm_a 0.9000 against 0.92); its twin at 0.8598. The mix rose 50.46 -> 52.05 s a module: v39's
  figure was not achievable within the motors, and v40 is its correction.
- **KUKA's motors (task 227, 2026-12-06).** The models' armature and torque limits are KUKA's
  own (reflected inertia and gear torque from KR C4 controller backups, tasks 229 and 231; the
  lower of effort and gear torque), servo gains scaled with each joint's inertia. Measured again
  as task 228 did (`docs/rover-cell-v41/`): KR 210 **0.88** (+0.1184, module_arm_a j4), KR 20
  **0.90** (+0.0912, pin_arm_b j2), KR 10 **0.93** (+0.0655, bolt_arm j1). v40 fails on the new
  motors (its KR 210 moves ask up to 1.30 by inverse dynamics); v40 re-timed one hundredth under
  each limit is the correction (mix 52.05 -> 51.41 s a module), and v41 `rover_cell_v13` (with
  runs 216, 218 and 221's levers) passes at 0.8900, pin_arm_b j2 against 0.90, twin 0.8900.

## The rule of the part count

The part count is one for each physical instance of equipment. The kinds, as the program
prints them:

- `arm`: each arm.
- `track`: each arm's track.
- `tool`: each tool of each arm.
- `tool_stand`: each tool's stand, for a tool that waits off the flange (`wait_size` not
  zero).
- `holder_stand`: the holder's stands, one per grip.
- `holder_grip`: the holder's grips, one saddle per grip.
- `holder_end_unit`: the holder's end unit, one.
- `item`: each item of the layout (feeders, lanes, carts), whether it travels or not.
- `pin_magazine`: each pin magazine that a stock inside the cell holds (a stock whose part
  is a magazine counts its `holds` of them, the number on its nest when the nest is full).
- `rail_magazine`: each tool with a `rail_magazine` (run 056, `src/layout_rail_magazine.h`),
  one; a row only on the cards of layouts that have one.

Not counted: the parts of the bay (tube, rails, modules, pins, bolts), and what they
arrive in (the pallets and the rail rack, which are stocks outside). The bay's parts are
what the cell makes its output from and not equipment of the cell. A pallet or a rack is
the container of a part that arrives and is not part of the cell. A pin magazine is counted
because the spec names magazines among the equipment of the cell, while the pins in it are
not. This choice could go the other way: the layout says a pin arm's tool takes one
magazine for each bay, which makes a magazine also what pins arrive in. The mass in
transit takes the other side of the same question (below): the 3 kg that the layout gives
its stocks of magazines are left out as infed parts. Counted the other way, the part
count of `flat_rack_3_pin_arms` would be 33 and its mass in transit 3,429.3 kg.

The breakdown for `flat_rack_3_pin_arms`, as `score_layout` prints it (39 in all):

| Kind | Count |
|---|---|
| arm | 4 |
| track | 4 |
| tool | 7 |
| tool_stand | 6 |
| holder_stand | 4 |
| holder_grip | 4 |
| holder_end_unit | 1 |
| item | 3 |
| pin_magazine | 6 |

The driven axes of the same layout (40 in all): `arm_joint` 24, `track` 4, `tool` 7,
`holder_grip` 4, `holder_angle_pin` 1.

## The whole cell's mass in transit (task 329; a gate since task 409)

The total mass in transit of the layout, everything counted (skids, arms, pedestals, tools,
feeders and supply units, controllers, cabling, sensors, power), each mass with its basis. From
2026-12-08 it was the owner's P0 measure; **since 2026-12-09 it is a gate**: each platform with
all it carries at most 10,700 kg, each on its own 20 ft truck (run 413), and seconds a module
stay a gate (< 18.0 s). Inside the gates kilograms may be spent for robustness: no rule chooses
the lighter of two passing layouts. The masses are data: `rover_cell/mass/rows.csv`, one row
an item (`rover_cell/mass/README.md`); the code is `layout/cell_mass.{h,cc}`. For a layout
with rows (an 8-module twin `<name>_m8` takes `<name>`'s):

| Name | Rank | What |
|---|---|---|
| `mass_in_transit_kg` | beside | the sum of the layout's rows; better `gate`: a figure under the platforms' gates, not a measure to lower |
| `transit_load_a_kg`, `transit_load_b_kg` | beside | each platform's rows: its skid and everything on it; gated at 10,700 kg each |
| `assumed_kg` | P1 | kilograms whose basis is not `published`: `derived` + `ours` |
| `assumed_kg_derived`, `assumed_kg_ours` | beside | the two parts of `assumed_kg` |
| `robotics_in_transit_kg` | beside | the figure counted before (the rule below) |

The gate `mass_in_transit_kg` gives way to `transit_load_a_kg` and `transit_load_b_kg`, and
a card with the mix gets the gate `s_per_module` < 18.0 s. The card's `cell_mass` lists the
rows (platform, category, item, qty, unit kg, kg, basis). The rows are applied with the mix
(no checker), so `score_layout <name> --refresh` writes a card again after a row changes.
A layout without rows keeps the robotics-only figure and gate below.

## What counts toward the mass in transit (robotics only)

The owner's definition: the mass in transit is "the robotics assembly in transit (not
including infed parts or the flat bed container itself)". The limit is 10,700 kg a platform
since 2026-12-09 (run 413: each platform on its own tandem low-deck rollback, whose drive
tandem binds; task 422 moved the checker and this gate to it). It was 30,000 lb (13,608 kg)
per container before.

The measure is the parts of `check_layout`'s transport mass row (`TransportMassParts`),
less the infed parts. The table names every component of that row, then the things that are
already outside it.

| Component | Counts | Why |
|---|---|---|
| `arms` | yes | An arm by its catalogue mass (`arm/arm_catalog.h`). It is robotics and it travels. |
| `tracks` | yes | An arm's track, beam and carriage. It is robotics and it travels. |
| `tools` | yes | Each tool an arm has. It is robotics and it travels. |
| `holder` | yes | The holder travels inside and holds the tube. It is part of the robotics assembly. |
| `items inside` | yes | An item that travels inside, such as the pin lane. It is part of the assembly. |
| `stocks inside` | no | A stock inside holds infed parts: the pin magazines with their pins, fed in for each bay. The owner's definition leaves infed parts out. The part count counts the magazines all the same (see its rule): a choice that could go the other way, worth 3 kg here. |
| Items that do not travel (the transfer cart, the pin feeder) | no, outside the row | They are not on the flat rack in transit, so the row does not add them. |
| Pallets | no, outside the row | They are infed parts' containers and always outside the cell: for a layout on the flat rack the loader refuses a pallet that is not `outside`. |
| The rail rack | no, outside the row | It is a stock outside (`outside: true`) that holds infed parts. |
| The flat rack itself | no, outside the row | The owner's definition names the flat bed container. The transport row's limit is what the flat rack leaves for the cell. |
| The bay's parts (tube, rails, modules, pins, bolts) | no, outside the row | They are infed parts, not robotics. |

`check_layout` adds all six components of the row, so its transport row for
`flat_rack_3_pin_arms` is 3,429.3 kg against its limit of 17,900 kg. That includes 3 kg of
pin magazines (three stocks of 1 kg each) which the scorecard leaves out, so the scorecard
says 3,426.3 kg. The two limits differ because they answer different questions: 17,900 kg
is what the flat rack leaves for the cell, and 10,700 kg is the owner's gate for a platform
on its truck (13,608 kg, the container's, when this was written).

## Faults per 1,000 modules (task 410)

The program's measure since 2026-12-09 (the owner): faults per 1,000 modules built, lower
is better, toward zero. It is not a scorecard measure: the scorecard is computed in
seconds, and the count runs the bays in physics for many minutes. It is counted by
`bazel run --config=opt //physics:count_faults -- [<name>] --threads 6 --sensitivity --write`
(`physics/fault_count.h`), which writes `rover_cell/faults/<name>.json`; the KPI
`faults_per_1000` (`kpi/rover_cell.py`) reads that record for the chosen version and
only when it was counted on the version's layout file. Count it again whenever the chosen
layout, its plan or the tables change.

- **What runs.** The layout and its `_m8` twin, bay after bay in turn, until at least 150
  modules: each bay's module and rail runs in physics in a world drawn for it, and the other
  arms' steps once a type. **Same seed, same bytes**, with any thread count.
- **The world.** `rover_cell/faults/disturbances.csv`: one row a disturbance with its spread,
  distribution (`uniform` within the bound, `normal` with the bound as 3 sigma) and basis
  (published, derived, ours). The looks (3D cameras on every arm, run 398) take out every
  place and tilt they see; those rows are `corrected` and listed, not drawn. What is left is
  the looks' residual rows and the parts' own rows (hole rows, outline, tube holes, slots).
- **The faults.** `rover_cell/faults/fault_kinds.csv`: each kind, what in physics shows it,
  and what it means: `recovered` (the plan as written carries on and the bay is right),
  `line_stops` or `spoilt` (the bay is wrong and nothing notices). The kinds physics does
  not model yet are listed there as `left_out` with what it would take; they are not
  estimated. A fault is never a rate.
- **The figure.** Faults over modules run, times 1,000; with none, "fewer than 3 in N" (the
  95 % bound of a count of zero). The line-stopping share is printed beside it, each fault
  with the draw that made it, the causes ranked, and with `--sensitivity` each drawn row at
  half and twice its spread.
- **Wind, the grip and the tube (task 419).** `wind_gust` (the site's gusts under its 12 m/s
  limit) pushes every take's modules in physics, held and released (`physics/physics_run.h`,
  `wind_*`); the suction grip is a limit, not only a weld: every tick a module is held in free
  air, the weld's force on it (averaged over `grip_window`, judged every 4th tick) is held by the
  cups, the gripper's own when its tool has `cups` (task 484: line Q with SAXM cups, 16 Schmalz
  SAXM 100 at 412 N) or else those of `captures.csv` (16 Schmalz SAB 100 a frame at -0.6 bar), as
  a rigid plate on Coulomb cups with twist (task 471, `physics/grip_limit.h`), and `grip_slip` is
  counted when the friction it needs reaches the glass's
  (0.5 dry; 0.2-0.3 in a bay drawn wet, `glass_wet`) or a cup is pulled off; `tube_bow` (ASTM
  A500) turns the tube between a module's centre and its rails at each joint. `--fix ROW=V`
  draws a row as V for a case (such a record is never the KPI's); `--sensitivity-rows A,B`
  limits the sensitivity to those rows. The record's `grips` lists every take's friction needed.
- **The tacked stage (task 454).** From the moment a module's arm lets it go until its last
  rivet is set, each module is run again in a model of its own (`physics/physics_tack.h`,
  `physics/fault_tack.cc`), timed by bay 0's plan: its tack rivets as joints (a body in its
  slot with task 443's room, `tack_room_along`/`_across`, and a bulb whose contact is the
  rivet's pull; a retained clamp `tack_clamp`, 0 unless fixed), its clips on its rails at the
  sourced friction (`mu_al_ss`, `mu_ss_galv`: the lower), each finish rivet's capture (the
  float's side force and the tip's push up, from the tip's entry to the break), each break's
  kick into the rail against its strap's preload, the neighbours coming down beside it, and
  the take's gust. Three kinds: `tack_corner_lift` (a finish hole's clip off its rail by more
  than the finish rivet's grip takes, `tack_lift_gap`, rigid plus the twist the rigid body's
  support asks of a corner, `module_twist`), `tack_hole_moved` (out of the tip's capture, the
  joint's passage or the float's travel) and `tack_pulled` (a set rivet past `tack_pull_out`).
  Rows `enters` `tack:<what>` are values about their capture's (a sensitivity reruns only the
  stage). The record's `tack` lists every module's stage; `--zero` prints it by module.
- **Tube holes and the rail station's hold (task 428).** `tube_hole_round` and
  `tube_hole_along` (each hole on its own, EN 1090-2 class 2's +/-1 mm at 3 sigma: the proxy
  of task 424; class 1 with `--scale tube_hole_round=2 --scale tube_hole_along=2`) and
  `tube_roll_held` enter each rail's set in physics through the station's hold
  (`physics/rail_hold.h`): `--rail-hold level` (the default) holds the rail level and at its place
  inside its tab's play less `rail_hold_keep` and turns it round the tube only by what its hole
  lies beyond; `--rail-hold follow` sets the tab at the hole's centre (the station before 428).
  On a `rails_held` line the rail is held by its strap where the gripper lets it go. New kinds:
  `pins_across` (a module fitted across to its two rails' tops, within task 438's 1.95 mm) and `rail_roll` (its two
  rails more than 0.5 deg apart round the tube, task 427's rule). The rail's tab is 10 mm since
  task 489 (`docs/rover-cell-rail-tab/`); `--tab 12` is the earlier tab, kept as a variant. A
  record with `rail_hold` other than level, or a tab other than 10 mm, is never the KPI's, but for
  a record counted at 12 mm before 489 (no `--tab` in its command), which stands for its line.
- **Sensing (task 431).** Every look is rows of the table at the C1 canopy's 15.5 klux (task
  421's cameras: Mech-Eye PRO S for the rail and module looks, a 2D 5 MP camera for the rivet
  and nut looks from below, ZED X Mini stereo for the pallet and rover-stop looks): its
  camera's trueness and fit (the rail, module, rivet and nut looks' rows), `pallet_look` and
  `rover_stop_look` against their room (`coarse_look_off`), and `look_miss_<kind>`, a try's
  miss rate (unmeasured; 1 % the planning value). A missed try is retried `look_retries`
  times, `look_retry_s` each; saved, it is `look_retried` (recovered), else `look_missed`
  (line_stops) and the modules the look serves stop (`physics/fault_count.h`, "The looks").
  The text gives the count again at `--look-miss` (default 0, 0.1, 1 and 5 % a try; no physics
  again), the seconds the retries add a module over the mix as scored, and each kind's rate at
  which its sensing faults reach `--look-target` per 1,000 modules (default 1).
- **P1, `assumed_spreads`.** The drawn rows whose basis is ours, and what is left out.

## The rates

A rate is the probability that one operation of the kind fails so that the bay stops or
needs a person. `rover_cell/scores/rates.json` holds one rate for each of 13 kinds of operation, with
its basis, either `source` (a document we opened, named in its `source` field) or `ours`
(our own order-of-magnitude judgment). All 13 are `ours` today.

| Kind | What | Rate | Basis | Reasoning |
|---|---|---|---|---|
| `tube_in` | The transfer cart brings a bare tube in and lowers it into the holder's saddles. | 0.001 | ours | A cart move with a seating step into saddles is a simple fixed-path operation, but a mis-seat needs a person, so about one in a thousand. |
| `clamp` | The holder closes on the tube. | 0.0005 | ours | A pneumatic or electric clamp on a known tube is very repeatable, with sensor or jam faults rarer than a gripper pick. |
| `grip` | An arm's gripper takes a part from a rack, pallet or nest. | 0.001 | ours | A known part at a known place with a purpose-built gripper should rarely fail, and about one in a thousand is a judgment; Brightpick reports over 99.7 percent pick success for mixed unknown warehouse items, which is a harder task and not defined as stopping the line, so it was not used. |
| `set_down` | An arm sets a held part in its place and lets go. | 0.001 | ours | Placing a rail or a 32 kg module onto the tube or rails needs a tolerance fit and a release, so it is judged as hard as a grip. |
| `bolt_run` | A nutrunner runs one strap bolt to torque. | 0.003 | ours | Fastening NOK from cross-threading, a wrong seat or a torque fault is judged at a few in a thousand; a research-lab screw pick-and-fasten with a general tool failed 3 of 27 times in the Team O2AS World Robot Summit 2018 paper, which is a far less controlled task and was not used. |
| `locate` | The tapered nose pulls a module's hole into line by contact. | 0.003 | ours | Contact alignment depends on module and hole tolerance and can jam, so it is judged a few in a thousand. |
| `pin_set` | One lock pin is inserted into a hole. | 0.003 | ours | Peg-in-hole insertion with a tapered lead-in into a hole the locate step has just lined up works most of the time, and a stuck or missed pin is judged at a few in a thousand. |
| `swage` | One pin is swaged or collared. | 0.002 | ours | A swage tool on a seated pin is a well-controlled process, and tool or collar faults are judged at about two in a thousand. |
| `tool_change` | An automatic tool change on a robot flange. | 0.001 | ours | Vendor tool changers are rated for hundreds of thousands of cycles, but misalignment or air and signal faults still happen, so about one in a thousand. |
| `unclamp` | The holder releases the finished bay. | 0.0005 | ours | The same device as clamp, with a small added risk of sticking on the finished bay. |
| `bay_out` | The cart lifts the bay and takes it out. | 0.001 | ours | Same kind of cart operation as tube_in, with a heavier load. |
| `arm_move` | One planned, collision-free move of an arm between poses, as a protective stop or fault risk. | 0.0001 | ours | Maker MTBF claims of 40,000 to 100,000 hours (The Robot Report, 2019) cover hardware failure only and would give about 1e-7 per move at a few hundred moves per hour, so we set 1e-4, which is about 1.7 percent per bay at 170 moves, to allow for protective stops and faults that a person must clear. |
| `hand_over` | A part passed directly from one arm to another. | 0.005 | ours | Arm-to-arm transfer needs two arms to agree on a part at the same time, so it is judged riskier than a grip, and it is unused today. |

**The rule that maps a plan's steps to kinds.** Every step of a plan maps to one or more
kinds by its `what`, its first word or one of the phrases below. A step that maps to none
is an error, and so is a kind that `rates.json` does not hold.

| Step | Kinds |
|---|---|
| `tube in` | `tube_in` |
| `clamp` | `clamp` |
| `take ...` | `grip`, `arm_move` |
| `set ...` | `set_down`, `arm_move` |
| `bolt ...` | `bolt_run`, `arm_move` |
| `locate ...` | `locate`, `arm_move` |
| `pin ...` | `pin_set`, `arm_move` |
| `swage ...` | `swage`, `arm_move` |
| `tool change` | `tool_change`, `arm_move` |
| `back to wait` | `arm_move` |
| `release` | `unclamp` |
| `bay out` | `bay_out` |
| `move the tube to stage ...` | `unclamp`, `tube_in`, `clamp` |

A staged layout's transfer (`docs/two-flat-racks-cell.md`) counts as the holder letting the
tube go, the infeed and outfeed units moving and seating it as a cart does at `tube_in`, and
the holder gripping it again. No kind was added to `rover_cell/scores/rates.json`, so the other scores
are unchanged.

A kind that no step maps to (`hand_over` today) is counted 0.

`failures_per_bay` compares layouts under the same rates. It predicts nothing: the rates
are our judgment and not measurements, and it says how a layout would rank if they held,
not how often a real cell would stop.

## What would make it measured

Three measures are modelled or not known because the flat rack cell is kinematic. Each
would need the cell to do the following in physics first.

| Measure | What the cell would have to do before the figure is measured |
|---|---|
| `failures_per_bay` | Run the flat rack cell's committed plan in MuJoCo with the parts held and sensed. |
| `failures_per_bay` | Do that over many randomized bays (tube, rails, modules and pins each set down with their own error). |
| `failures_per_bay` | Count the stops and the bays that need a person, by kind of operation. |
| `failures_per_bay` | Replace each rate of `rover_cell/scores/rates.json` by the count of stops over the count of operations of its kind. |
| `placement_mm` | Hold and sense the modules, as the stand-in cell does with its two cameras. |
| `placement_mm` | Place each module with that sensing, and measure its error against its slot at the gate. |
| `input_tolerance` | Feed the parts (tubes, rails, modules, pins) with a randomized error, larger in each series. |
| `input_tolerance` | Find the largest error of the infed parts that is still placed in tolerance. |

## Versions and pages

`rover_cell/versions.json` is the registry of versions, oldest first, as every tool and test reads it. It holds
`about`, the `directions` (each with `id`, `title`, `description`, `limits`) and the `versions`. Since task 452
it is written on `main` by the publish job (`tools/evolution/registry.py write`) from `rover_cell/versions/`:
one file a version, `<layout>.json`, and `directions.json` (`about`, `directions`). A branch never edits
`versions.json` (`tools/check.sh` step `derived` fails it). A version has:

- `id`, `date`, `commit`, `title`, `direction`. A new version's file has no `id`: it is numbered on `main`
  in landing order (main's first-parent history), once, and keeps it (v26-v59 carry theirs in their files); its
  `commit` `this` becomes the hash of the commit that landed it;
- `status`: `chosen`, `superseded` or `candidate`;
- `changed` and `why`, in plain sentences;
- `recording`, the file under `docs/evolution/` (`vNN.gif`, captioned with its number by the publish job from
  the branch's uncaptioned `rover_cell/versions/<layout>.gif`), and `recording_source`, which holds the
  path of the source of the recording and the commit it was recorded at (`added_at`);
- `competed_with` for a candidate: the version it was weighed against (in its file a `vNN` or a layout name,
  written as that layout's number);
- `rehashed`, only where a version's files changed without changing the version: one entry
  per change with `date`, `commit`, `why` and the `layout_sha256_was` (and
  `plan_sha256_was`, where it records a plan) it replaced, written by `pages.py rehash`;
- either `layout`, `plan` (each with `path` and `sha256`) and `scores` (the path of
  `rover_cell/scores/<name>.json`), or `figures`, each with `name`, `value`, `unit`, `known` and
  `source`, for a version that has no layout file or plan of its own;
- `m8`, for a version of direction `rover-cell` that carries both types of bay (task 197):
  the 8-module twin's `layout` and `plan` (each with `path` and `sha256`) and `scores`. The
  version's own `layout`, `plan` and `scores` are its bay of 9 modules.

A chosen `rover-cell` version carries both types. `tools/evolution/promote.sh` (gate `bay types`)
refuses a rover-cell layout `<name>` when
`<name>_m8`'s layout, plan or scores file is missing, when either is not of its count (9, 8),
when either scorecard is not of its files as they are or fails a gate, when the two are not one
cell (`rover_cell/bay_count/m8_test.py`, task 196), or when `<name>`'s card does not state the
mix with that twin (`tools/evolution/bay_types.py`), and its flip gives the version its `m8`.
`//rover_cell:bay_count_m8_test` fails when the chosen rover-cell version has no `m8` or a
recorded `m8` file's sha256 changes.

Each direction has its own chosen layout (run 115): the layout of its newest version whose
status is `chosen`. `ChosenLayout` (`layout/layout.h`) takes the direction; a program or test
that names none gets `kDefaultDirection`'s, `one-40ft-flat-rack` (v25, the cell with a
physics record), so choosing a `rover-cell` version moves no physics test. The chosen layout is
the one place it is kept, read by `ChosenLayout` for `check_layout --list`,
`plan_replay_test`, `layout_check_test`, `layout_model_test` and `versions_test`, and by
`pages.py` for the pages. A layout file has no `chosen` field (the loader refuses one), so
choosing a later layout changes no layout file. Choosing is a step of its own (task 452), after the
candidate has landed and been read, by the manager or a small task:
`tools/evolution/promote.sh <layout>` checks every gate of a chosen version from the committed records
(`bay types` above; `platforms` each at most 10,700 kg; `seed 2`: `docs/<study>/seed2_<layout>{,_m8}.txt`,
`plan_layout --seed 2 --summary`, exit 0, mix under 18.0 s a module; `mixed runs`:
`docs/rover-cell-line-mixed/<layout>_{999888,888999}.txt` exit 0; `physics`: both types' clip-free records of
the current plans), refuses naming each failing gate, and otherwise commits the flip alone: the candidate's
file `chosen` (with its `m8`) and the direction's chosen version's file `superseded`. The publish job then
writes `versions.json` and the pages; the tests follow `versions.json`'s chosen version.

A registered version does not change. `//layout:versions_test` fails when the sha256 of a
recorded layout or plan changes, when a direction has more than one chosen version, and
when the chosen layout is not a layout that loads. A change to the chosen layout or its
plan is therefore a new layout file and a new version, added with

`tools/evolution/add.sh NAME "TITLE" "CHANGED" "WHY" [--commit HASH|this] [--competed-with vNN|LAYOUT]`

which writes `rover_cell/scores/<name>.json`, records the bay of the plan as `rover_cell/versions/<name>.gif`
and writes `rover_cell/versions/<name>.json`, a candidate with no number: new files only, none that another
branch's registration edits, so two branches registering at once merge without a conflict. Name the version
by its layout on the branch (prose, commit messages); its `vNN` appears on `main`
(`python3 tools/evolution/registry.py list` prints the numbers it would get).

The pages of the directions (`docs/directions/`), their charts and the README's results are
written from the registry and the scorecards by `python3 tools/evolution/pages.py write`, run by
the publish job after each push to `main` (task 450, `tools/publish/README.md`), not on a branch. Since task 509
the scores job computes the existing cards again on `main` (above); `//layout:scorecard_weekly_test` fails when a
frozen (weekly) layout's committed `rover_cell/scores/<name>.json` is not what `score_layout` computes now.

The directions:

- [`docs/directions/one-40ft-flat-rack.md`](directions/one-40ft-flat-rack.md)
- [`docs/directions/stand-in-cell.md`](directions/stand-in-cell.md)
- [`docs/directions/two-20ft-flat-racks.md`](directions/two-20ft-flat-racks.md)

### Changing the chosen layout

Until run 018, `chosen: true` was a field of the layout file, so choosing another layout
would have changed the file, and so the sha256, of a registered version. Run 018 moved
the flag to the registry (above). Taking the line out of the eight layout files changed
the bytes of the three registered ones, `flat_rack_1_pin_arm` (v07, which records no
plan), `flat_rack_2_pin_arms` (v08) and `flat_rack_3_pin_arms` (v09). The two plans were made again (planning repeats itself, so
they came out the same but for `layout_sha256`), the two scorecards written again (the same
but for the two hashes), and their new hashes recorded with
`python3 tools/evolution/pages.py rehash vNN --why "..."` (since task 452 it writes the version's file under
`rover_cell/versions/`), which keeps the old ones and
the reason under `rehashed`. `rehash` is for a change that leaves the version what it was.
A change of the cell is a new layout file and a new version.
