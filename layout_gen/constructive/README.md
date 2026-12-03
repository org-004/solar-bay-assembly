# layout_gen/constructive/

The constructive generator (run 103): Program 2's first generator. It copies a
checked witness cell, writes the constraint set's own figures into it, adapts it
to what the set changes, prunes with the checker's cheap kinds and runs one full
check on what it returns. Deterministic; no model calls; 0 dollars.

```
python3 layout_gen/constructive/generate.py --set SET.json --out DIR
python3 layout_gen/bench/harness.py run \
    --generator 'python3 layout_gen/constructive/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/bench-run
```

| File | What |
|---|---|
| `construct.py` | Candidates without the checker: templates in order, figures written, options taken out, the cell adapted (gap, tube height, tube on rack b), model substitutions, port moves; the proven infeasibility rules. |
| `moves.py` | Run 113: port moves (a flow's stock, unit, port and the arm's reach moved to the side the set asks) and the cell adaptations they need. |
| `generate.py` | The generator: candidates that conform (`conform.py`, tool reach) are checked with `--checks load,allowed,transport,hold,ways,port`, then `reach,clearance,time,approach`, then once in full with the set's mass limit and bay-time cap; the first that passes is written. `--no-check` writes the first conforming candidate (tests). |
| `templates/`, `templates.json` | The templates: the six anchors' witnesses from `layouts/` at 65436a8, run 101's five `lg_witness_*` (branch `layout-gen/tight-tier`, 851c8bc) and run 106's two `lg_witness_kr210_only*` (branch `layout-gen/kr210-only`, 1c01ecb), each with its gripper's cups box 21 mm thick so that it ends at the working point (R8). |
| `generate_test.py` | R6: without the checker, the layout for each anchor and loose set conforms; R2: the verdicts. |
| `moves_test.py` | Run 113: each template conforms to what it claims; each move faces its flow where asked and leaves the rest; cs_016 and cs_029 conform. |
| `ways.py` | Run 122: tubes in at -Y with bays out at +Y, the stages run the other way (below); why one end for both has no held construction (`SHARED_END`). |
| `ways_test.py` | Run 122: the restaged cell on rack a and rack b (places, stands, jaws in their own zones), no candidate for one end, the generator's layout conforms. |
| `moves_test.py` (run 132) | The rail lane (a bridge over the pin lane, inside rack a), the KR 210s of one beam folded into one arm, pins across the gap; cs_014 and cs_023 conform. |

## Order of templates

Templates whose own margins cover the set's first, then the least excess margin
(mm of clearance plus degrees of joint margin above the set's), then the
template's bay time, then the name. A loose set is tried first with the 599.2 s
two-pin-arm cells; a set at 20 mm and 8 degrees with the 25 mm / 10 degree cell.
Templates marked `last` in `templates.json` (run 106's KR 210 cells, 733.4 s) come
after every other template that covers the set, whatever their margins (run 113).

## Outputs

- `layout.json` (named `lg_constructive_<set id>`) and `generator.json`:
  `dollars` 0, `checker_calls` (each `check_layout` process), `candidate`,
  `bay_time_s`, and the candidates `tried` before it.
- No layout: `verdict.json`, either `{"verdict": "infeasible", "rule", "why"}`
  for `no_kr210` (only the KR 210 carries the 68.4 kg of gripper and module) or
  `clearance_29_6` (above 29.6 mm the neighbouring module's frame is in the way at
  32 of 36 holes), or `{"verdict": "open", "candidate", "stage", "rows"}` with
  the failing rows of its best attempt (`kind`, `name`, `figure`, `limit`,
  `least_margin`); kind `conform` when no candidate keeps the set's figures.

## What it adapts, and what run 103 tried (full checks at 9748c3b, 1-pin-arm cell)

| Adaptation | Result |
|---|---|
| `end_frames` dropped | passes (963 rows): no row reads it |
| misalignment 50 mm | passes |
| clearance 20 / 25 mm at 8 deg, 20 mm at 10 deg, 20 mm at 5 deg | pass (25 mm / 10 deg and 25 mm cells, run 101) |
| bolt arm KR 10 -> ur10e | passes |
| bolt arm KR 10 -> KR 20 | 13 rows: rack a envelope -97 mm, link 3 into the gripper |
| pin arm KR 20 -> KR 10 | load 8.5 kg on 5 kg; holes 89 mm short |
| pin arm KR 20 -> ur10e (3 placements) | one hole row 27 to 280 mm short in each |
| gap band 0 to 100 mm | 10 rows: racks move 12.5 mm each way with `gap_m`, gap 0 approach 0.6 mm |
| tube on rack b (3 tries: mirror; mirror with the bolt arm kept on the tube's +X side; tube side moved, module side mirrored) | strap bolts 111 mm short (the strap's ear is at +X); then arm into arm, -80 and -156 mm |
| modules from +Y (pallet beyond rack b's +Y end, 3 tries) | 17 to 21 of 36 module takes 92 to 160 mm short |

Not adapted, so these sets stay open with the field named: staging off, a pin
arm of another model (other than by run 106's KR 210 cells, run 132), and the
port moves below that are not found.

## Port moves and cell adaptations (run 113, full checks at 9748c3b)

A port's side is its frame's yaw; a moved port carries its stock or unit and the
arm's reach (stops, world-frame retreats) with it. Turning a frame alone is
refused. In `construct.candidates`, after the set's figures are written:

1. `shift_gap`: each rack's contents move by half the change of the nominal gap
   (gap_m 0.05 in 11 of the 16 nominal and tight sets), so frames stay on the outline.
2. `set_tube_z`: the tube brought into the set's axis window with the holder,
   units, module and bolt arms (run 101's 25 mm change read backwards: the pin
   arm stays, its longer nose is what 25 mm needs).
3. `tube_to_rack_b` (tube.rack b): the cell mirrored in x = 0 (arm poses: joints
   1, 4, 6 negated), the bolt arm moved, not mirrored (the strap's ear is at
   +X), pins to the +X edge, the infeed's jaws closing from below and above and
   as wide as rack b may stand off, the outfeed's head drawn back by misalign_m.
   A 180-degree turn of the cell is not expressible: the bay's frame has the
   layout's axes (src/layout.h), so the tube cannot turn with it.
4. Model substitutions; the bolt arm may become run 106's KR 210 on its side at
   rack a's -X edge when the pins move to the far side.
5. `moves.moved`: the port moves, composed in flow order, at most 3 placements.

| Move | Sets | Result (1-pin-arm cell unless named) |
|---|---|---|
| pins +X (far side) | 8 | shown: the one pin arm on rack b between the gap and the module beam, module arm and pallet 0.25 m out, tracks shortened at +Y for a lane; 963 rows, 738.5 s. 9 placements before it: link 1 over the gap -27 mm, arm into arm -25/-67 mm, carriage into the module beam -20 mm. None for two pin arms. |
| bays +Y | 7 | with tubes -Y: shown by run 122 (`ways.py`). With tubes +Y: refuted for a held layout (run 122, below). |
| modules +Y | 5 | shown: pallet beyond rack b's +Y end, one stop a module 1.8 m back, retreat toward -Y; 749.0 s. Stop at the track's end: 6 takes 58-85 mm short (too close); 0.15 m further out cleared the beam (-54 mm). |
| rails -X | 5 | shown with the tube on rack b (cs_016's cell: the module arm stands on rack a); with it on rack a not reached from the -X side (0.735 m short), shown by run 132 along a lane (below). |
| tubes -Y | 5 | with bays +Y: shown by run 122. With bays -Y: refuted for a held layout when staged (run 122); without staging not found. |
| modules -X | 3 | not found with the tube on rack a: takes 0.53-0.59 m short. |
| pins -X | 3 | shown: lane and nest at rack a's -X edge, feeder outside it; 749.5 s. |
| modules -Y | 3 | shown: 754.1 s; on run 106's KR 210 cell with cs_017's figures 738.0 s. |
| rails -Y | 3 | shown: rail rack at x 1.5 m beyond -Y; 760.5 s (at x 1.2 m: -10 mm at misaligned -25 mm). |
| rails +Y | 2 | shown: 752.7 s. |
| pins -Y | 2 | shown: feeder at rack a's -X corner beyond -Y (the bays' zone takes the rest of that end); 749.5 s. |
| tube on rack b | 6 | shown in cs_016's layout (26 mm cell, tube -30 mm): 963 rows, 733.2 s. |

Sets answered by the moves: cs_016 (tube b, modules +Y, rails -X, 26 mm cell)
and cs_029 (modules +Y, pins +X, KR 210 side bolt arm).

## Tubes in and bays out (run 122, full checks at 9748c3b, 1-pin-arm cell)

The stages move the tube toward the bays' end, so that what is built never
lies beyond the other end. `ways.restage` runs the template's offsets in
reverse order when bays leave at +Y (the tube's place is the first stage's,
offsets 0, 2.288, 5.72 m), mirrors the stands to the -Y end so that no set
rail passes one (rails 6-9 and modules 6-8, then 4-5 and 4-5, then 0-3 and
0-3, every one at a place the template's arms work at), and pins each stage's
end stretch by its own unit: the infeed at -Y holds the plain end at stages 1
and 2, the outfeed at +Y the neck at stage 3 and draws the bay out. Jaws stand
beside the end stretch, tops at the axis, 40 mm toward the tube's end (on rack
b a pad below and one drawn open above); the zones begin misalign_m further
out on rack b; a pin feeder at the bays' end goes to its corner (`move_pins`).

| Combination | Result |
|---|---|
| -Y/+Y | shown: generator's layout for cs_001 with only those two ports changed, 963 rows, bay 750.2 s; on rack b (cs_001, tube b, modules and rails -X) 963 rows. |
| +Y/+Y, -Y/-Y staged | refuted for a held layout (`ways.SHARED_END`): toward the shared end, the first stage's angle-pin jaws are passed by that stage's rails at the next transfer, 3.5 mm against 15 (every other of 975 rows passes); a pin box reaches within radius + clearance of the axis and a closed strap is 64.5 mm out, so no placement helps. Toward the far end the checker passes the cell (974 rows) with up to 5.7 m of built tube unheld beyond the far end ("held_by" is words); refused. |
| -Y/-Y without staging | not found: the tube at one place, every rail at once: 199 rows fail, strap bolt 0 1.873 m short, module arm 0.742 m short. |

With a transfer that lifts the tube 0.12 m as the bay out does (a probe
checker, not 9748c3b), the +Y/+Y cell passes all 975 rows.

## A KR 210 pin arm, staging off, -X on rack a (run 132, full checks at 9748c3b)

| Move | Verdict | Evidence |
|---|---|---|
| KR 210 pin arm at the set's joint margin | shown | Run 106's KR 210 cell at 10 degrees: 9 rows fail as it stands (module_take 0 retreat, 8 gap rows), all 963 pass with the pallet 60 mm out (3.21 m, run 101's 10-degree figure, `construct.PALLET_OUT_M`); at 8 degrees 3 gap rows fail at 3.15 m, all pass at 3.21 m; bay 733.4 s. Mass: rack a 2,525 kg with two KR 210s, rack b 2,713 kg, under 4,000. |
| one KR 210 for pins and bolts | shown | Where the set does not list `shares_beam_with`, run 106's two KR 210s on one riser become one arm with both tools (`moves.unshare_beams`: tool change 8 s, tools waiting on its carriage at [0, -0.8, 0.8] in its base's frame): 956 rows, 766.1 s at 10 degrees. Tools at [0.25, -0.62, 0.15] 0.173 m short of reach; at [0.25, -0.62, 1.0] link 2 into the infeed's bed -144 mm. |
| pins +X with that arm | shown | `moves._pins_across`: the arm stays at rack a's -X edge and reaches a nest on rack b 0.30 m from the gap at y 2.90 (lane past the module beam's end, 2.80 m); base 1.3 m back: 956 rows. Nest 0.15 m from the gap: link 4 to stand 2's column 3.4 to 6.8 mm (back 1.0 to 1.8 m). |
| cs_014 (all three, rails -Y) | shown | `lg_witness_kr210_only+unshared+pallet+60mm+rails-Y_x1.5+pins+X_across`: 956 rows, bay 777.2 s, 3 checker calls, 19 s. |
| rails -X, tube on rack a | shown | `moves._rails_lane`: a feeder outside rack a's -X side, a lane inside its +Y end (y = end - 0.05 m, a bridge 0.70 m up on two legs over the pin lane) to a pick 0.275 m in from the gap, 0.9 m up; the module arm takes there with its stop 1.2 m back; the bolt arm waits at -Y. cs_023: 965 rows, bay 744.7 s (cap 750). At the -Y end the gripper met the outfeed's bed (-68 mm) and link 2 the built modules (-60 mm); stop 0.4 m back: 751.4 s, over the cap. None on run 106's cells (their riser runs the rack's length). |
| modules -X, tube on rack a | not found | Module arm on rack b: refuted by reach. The pallet's 36 modules stand 30 mm apart, so the last is at least 0.06 + 35 x 0.03 = 1.11 m beyond rack a's -X side, 3.56 m from the middle, and the module arm's base axis is at least 0.455 m the other side (its 0.86 m beam on rack b): 4.0 m. A KR 210 with this gripper takes at about 2.97 m (probe: base at 0.46 m, pallet 0.62 m out, module_take 0 0.044 m short, module_take 7 0.319 m short, 25 mm more a module). Run 113's three placements: 0.53 to 0.59 m short. A module arm on rack a with the tube was not tried: that is a new cell. No set opens on it alone: cs_018, cs_020 and cs_022 also ask one end for tubes and bays. |
| staging off | not found | The bay's rails span 10.296 m and a rack is 6.058 m long, so with the tube at one place (best centred) rails 0 and 9 are 2.12 m beyond the rack's ends, 2.78 m along Y from the module arm's base at its track's end (2.37 m). On the folded KR 210 cell (cs_026's margins, clearance 15 mm): module arm at x 1.0 m, rail_set 0 / 9 0.338 / 0.365 m short, module_set 0.110 / 0.142, strap bolts 0.139 / 0.182, holes 0.022 / 0.071; at x 0.461 m (its beam at the gap) rail_set 0.194 / 0.204 m short; the tube also 0.3 m toward -X: rail_set 0.264 / 0.308 m short. Three constructions each a row more than 50 mm short. |

Not marked infeasible (R6): no move is refuted for a whole set. A set's arm
count and rack mass refute none of them: three arms with two KR 210s weigh
2,525 kg on rack a and 2,713 kg on rack b (the transport row), under 4,000.
cs_026 needs staging off, so it stays open; cs_017, cs_019, cs_022, cs_024
and cs_028 also need one end for tubes and bays (refuted for held layouts at
9748c3b, run 122). The score after landing is in run 132's report.

## Score on the 30 public sets (run 122, generator 9b3d6d8, checker 9748c3b, 4 cores)

```
sets               n  success_rate                    par2_wall_s                     total_dollars                   median_bay_time_s
public            30  0.533 [0.367, 0.700]            1181.6 [791.9, 1567.6]          0.0000 [0.0000, 0.0000]         599.5 [599.2, 609.3]
public anchors     6  1.000 [1.000, 1.000]            120.0 [64.0, 174.5]             0.0000 [0.0000, 0.0000]         604.2 [599.2, 682.3]
public drawn      24  0.417 [0.208, 0.625]            1447.0 [975.0, 1836.7]          0.0000 [0.0000, 0.0000]         599.5 [599.2, 666.5]
```

The same 16 of 30 as run 113 (cs_000 230.8 s of wall, 85 s more, with a
probe check beside it). The one -Y/+Y set, cs_021, now gets a conforming
candidate and is open on its full-check rows: the bays' zone and the pallet's
at rack b's +Y end overlap 0.61 m, the modules' and rails' 0.74 m, rack a's
envelope -41.6 mm (pins -X far). The other 13 open sets keep run 113's fields;
those asking one end for tubes and bays (cs_015, cs_017, cs_018, cs_019,
cs_020, cs_022, cs_024, cs_025, cs_027, cs_028) are refused (SHARED_END).

## Score on the 30 public sets (run 113, generator a8dcd5c, checker 9748c3b, 4 cores)

```
sets               n  success_rate                    par2_wall_s                     total_dollars                   median_bay_time_s
public            30  0.533 [0.367, 0.700]            1179.0 [790.2, 1565.9]          0.0000 [0.0000, 0.0000]         599.5 [599.2, 609.3]
public anchors     6  1.000 [1.000, 1.000]            102.4 [58.9, 143.2]             0.0000 [0.0000, 0.0000]         604.2 [599.2, 682.3]
public drawn      24  0.417 [0.208, 0.625]            1448.1 [977.6, 1837.6]          0.0000 [0.0000, 0.0000]         599.5 [599.2, 666.5]
```

16 of 30 valid: run 103's 14 (same bay times) and cs_016 (733.2 s, 25 s of
generator wall) and cs_029 (737.2 s, 21 s). The 14 open sets and what no
candidate keeps: cs_014 pin arm model; cs_015 tube b with bays +Y; cs_017 tubes
-Y, and with run 106's KR 210 cells pins +X and shares_beam_with; cs_018 bays
+Y, modules -X; cs_019 pin arm model, bays +Y, modules +X; cs_020 tubes -Y,
modules -X; cs_021 tubes -Y, bays +Y; cs_022 pin arm model, tubes -Y, modules
-X, staging; cs_023 rails -X (tube on rack a); cs_024 pin arm model, bays +Y;
cs_025 bays +Y, rails +X (tube on rack b); cs_026 pin arm model, rails -X,
staging; cs_027 bays +Y, rails -X; cs_028 pin arm model, tubes -Y, staging.

## Score on the 30 public sets (run 103, generator 80a7745, checker 9748c3b, 4 cores; history)

```
sets               n  success_rate            par2_wall_s             total_dollars              median_bay_time_s
public            30  0.467 [0.300, 0.633]    1338.1 [951.9, 1722.2]  0.0000 [0.0000, 0.0000]    599.2 [599.2, 599.7]
public anchors     6  1.000 [1.000, 1.000]    102.8 [57.0, 144.1]     0.0000 [0.0000, 0.0000]    604.2 [599.2, 682.3]
public drawn      24  0.333 [0.167, 0.542]    1646.9 [1179.3, 2024.9] 0.0000 [0.0000, 0.0000]    599.2 [599.2, 599.7]
```

All 6 anchors and all 8 loose sets are valid (bay time 599.2 to 749.5 s, 3 checker
calls each, 22 to 151 s of generator wall). All 16 nominal and tight sets are open:
none keeps the witnesses' port sides, and 14 of them also need the tube on rack b or
an arm of a model the templates' cell cannot use.
