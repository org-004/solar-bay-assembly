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
| `construct.py` | Candidates without the checker: templates in order, figures written, options taken out, model substitutions; the proven infeasibility rules. |
| `generate.py` | The generator: candidates that conform (`conform.py`, tool reach) are checked with `--checks load,allowed,transport,hold,ways,port`, then `reach,clearance,time,approach`, then once in full with the set's mass limit and bay-time cap; the first that passes is written. `--no-check` writes the first conforming candidate (tests). |
| `templates/`, `templates.json` | The templates: the six anchors' witnesses from `layouts/` at 65436a8 and run 101's five `lg_witness_*` (branch `layout-gen/tight-tier`, 851c8bc), each with its gripper's cups box 21 mm thick so that it ends at the working point (R8). |
| `generate_test.py` | R6: without the checker, the layout for each anchor and loose set conforms; R2: the verdicts. |

## Order of templates

Templates whose own margins cover the set's first, then the least excess margin
(mm of clearance plus degrees of joint margin above the set's), then the
template's bay time, then the name. A loose set is tried first with the 599.2 s
two-pin-arm cells; a set at 20 mm and 8 degrees with the 25 mm / 10 degree cell.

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

Not adapted, so these sets stay open with the field named: port sides, the tube
on rack b, staging off, a pin arm of another model.

## Score on the 30 public sets (run 103, generator 80a7745, checker 9748c3b, 4 cores)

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
