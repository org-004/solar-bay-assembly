# layout_gen/rover/

The first generator for `constraint-set/1` (run 137), the lane-and-rover form's benchmark
(`layout_gen/bench/README.md`, "constraint-set/1"). It reads a set and writes a layout; it
calls no model and no checker, and reads only the set's figures (never its id, an anchor's
name or a held-out seed).

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/rover-public
python3 layout_gen/bench/score.py /tmp/rover-public/results.csv
```

## What it does

1. Copies a template from `templates/`: `rover_cell_v2_ma2` (5 arms, 472.7 s) when the set
   allows it, else `rover_cell_v2` (4 arms, 478.1 s); both as committed at `6ecfbaa`, with the
   gripper's cups made to reach their working point (the harness's R8, as `witness_gen.py`).
2. Names the moves the set needs from that template (`moves.needed`), in order: the lane,
   misalignment, end frames, clearance, joint margin, models, arms, tube height, the five
   ports' sides, then the opt-in fields the set does not allow.
3. Applies them only if every one is shown on the pinned checker for that template
   (`generate.SHOWN`, `SHOWN_ON`); otherwise it writes no layout, exits 1 and prints the
   moves it lacks, so the harness spends no check on a layout known not to pass.

`generate_test.py` (`bazel test --config=opt //layout_gen/rover:rover_generate_test`) holds
it without the checker: the 11 answered sets conform field by field and do not depend on the
set's id; each shown move conforms on `rv_000` changed in that figure alone; the open sets get
no layout.

## Moves (checker `b9927f6`, run 137)

Each move probed alone on `rover_cell_v2` with `probe.py` (below) on `rv_000` changed in
that one figure. "Screen": every row checked on the layout without `one_posture_per_module`
(34 to 75 s). "Full": every row on the layout as the generator writes it for a set that allows
`one_posture_per_module` and `order` (v2 as it stands plus the move), 300 to 460 s. Rows:
1,001 for v2, 1,015 for v2_ma2.

| Move | Sets blocked (133) | Result | Evidence |
|---|---|---|---|
FULL_TABLE

`probe.py` builds the layout the generator would write for a set changed field by field
(`--set-field margins.joint_margin_deg=8`), with named moves allowed (`--force`), variants by
`--patch`, and checks it with the harness's clean build of the pinned checker:

```
python3 layout_gen/rover/probe.py --set layout_gen/bench/sets_1/rv_000.json \
    --set-field margins.joint_margin_deg=10 --force joint_margin_more
```

## What the checker does not hold here (refused by hand)

- Stowed things on one platform are not checked against each other in transit. `pins_port`
  puts conveyors on platform a's deck: `generate_test.py` holds the stowed pin arms' beams
  50 mm or more clear of the nests (70 mm as built).
- Turning a port frame alone: every port move here moves the unit, its stock or pallet,
  its zone and the arm's stop with it.
