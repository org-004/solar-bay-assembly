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

## Score (run 137, generator `eb8e7a6`, checker `b9927f6` clean build, 4 cores)

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 11 (0.367 [0.200, 0.533]) | 1,520.0 s [1,120.0, 1,920.0] | 0 | 472.7 s [472.7, 478.1] |
| held-out, seed 137137 (`--sets none --held-out-seed 137137`) | 3 of 10 | 1,680.0 s [960.0, 2,400.0] | 0 | 472.7 s |

The 2 anchors and 9 loose public sets and the 3 loose held-out sets pass every row (1,001 on
v2, 1,015 on v2_ma2; check 220 to 336 s each); the generator takes 0.1 s or less and writes no
layout for the 19 nominal and tight public sets and the 7 held-out ones: each still lacks a
move not shown (the lane above 3.8 m in 16 of the 19 public ones). `score.py` labels the
held-out run "public": `harness.py` counts only `ho_` ids as held-out, not `/1`'s `rh_`.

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
`one_posture_per_module` and `order` (v2 as it stands plus the move), 175 to 460 s. Rows:
1,001 for v2, 1,015 for v2_ma2.

| Move | Sets blocked (133) | Result | Evidence |
|---|---|---|---|
| joint margin 8 / 10 deg (`joint_margin_more`) | 17 | **shown** | full 1,001/1,001 at 8 deg (478.7 s) and 10 deg (478.6 s). Each wait pose 1 deg inside the margin (v2's pin and bolt arms' joint 3 stood 6 deg from its limit: 3 rows at 8 deg), the bolt arm's shoulder back as far as its elbow opens (at 10 deg its link 5 came 10.4 mm from the C-arms), the pin lane and nests 0.2 m nearer the axis (the 150 mm lift off a nest held joint 3 at the margin) |
| rail rack not at +Y (`rails_port`) | 17 | **shown at +X**; -Y, -X not tried | full 1,001/1,001, 466.9 s (-11.2 s): the rack beside platform b's +X side at the middle of the module arm's track, its zone 50 mm off the platform (at 0 mm the gap rows at 3,825 mm bound, 3 rows). -Y: v2's module pallet holds platform b's -Y end; -X: no arm of v2 stands on platform a |
| lane 4.0 / 4.2 m (`lane_wider`) | 16 | **not found** | 4.0 m: best 1,000/1,001, the rover row at 100 mm across and along: module 8's set approach, module flange to tube 13.8 mm (limit 15); its stop at 1.60 / 1.75 / 1.80 m: -0.4 / -1.4 / 11.8 mm. 4.2 m: 994/1,001, rail sets not reached at the lane's 4,250 mm and with the rover 100 mm away (38 to 76 sub-rows), with the arm's base +0.02 m and +0.10 m and rail 9's stop at 2.2 m; higher binds the stowed arm under 2.896 m (22 mm spare in v2). The arm cannot stay where it is: its base then overhangs the deck in transit (81 / 181 mm) |
| clearance 20 / 25 mm (`clearance_more`) | 16 | **shown** | full 1,001/1,001 at 20 mm (478.6 s) and 25 mm (478.9 s). The pin tool's nose 7 x 7 x 125 mm (run 097's 26 mm witness; v2's 16 mm nose came 19.8 mm from a flange with the rover 100 mm across, and at 25 mm its body 21 mm from a rail's web), the pin lane 0.2 m nearer the axis (link 3 within 25 mm of it with the rover 100 mm toward the pin arms), the pin arms 10 mm nearer the axis (carriage to leg 24.999 mm), the bolt arm's wait shoulder at -172 deg |
| pin magazines not at +Y (`pins_port`) | 16 | **shown at -X**; +X, -Y not tried | full 1,001/1,001, 477.5 s: two conveyors on platform a's deck from a feeder beyond its -X side to nests at x -2.6 m, y +/-2.3 m; the pin arms' beams stow 1.2 m toward -X (not 2.009) so that they clear the nests by 70 mm in transit (checked by hand: the checker gap). Nests behind the portal's legs (y +/-2.95) failed: link 3 to leg -234 mm. +X: the module arm's beam holds platform b's lane edge |
| bays out at +Y (`bays_port`) | 14 | **shown with pins not at +Y**; refuted with pins at +Y | full 1,001/1,001 with pins at -X, 472.4 s: bay_out_path back along the lane, the tubes' and bays' ports sharing one 2.6 m zone. With v2's pin feeder at +Y the feeder's zone overlaps the bay's (zones are judged in plan; the portal's legs sweep the lane floor at x +/-1.75 m, so the feed cannot move aside) |
| module pallet not at -Y (`modules_port`) | 12 | **shown at +Y with the rail rack elsewhere**; +X, -X not tried | full 1,001/1,001 with rails at +X, 462.4 s: v2's pallet mirrored, turned, the take stop at +2.37 m. +X: a pallet beside platform b's side puts its far modules 3 m or more from the KR 210's base; -X: no module arm on platform a in v2 |
| no KR 10 (`no_kr10`) | 10 | **shown as a UR10e** where the set allows one; a KR 20 not found | full 1,001/1,001, 478.1 s, v2's bolt arm made a UR10e. A KR 20 there: link 3 to a C-arm -294 mm in the rover's sweep; with three other wait poses or base heights it met a C-arm, a leg or pin arm b (-104, -273, -46 mm) |
| misalign 50 mm (`misalign_more`) | 9 | **shown** | full 1,001/1,001, 478.1 s: the rail rack and the module pallet 25 mm farther beyond platform b's ends (the gap rows' "port stowed clear of zone rails" bound at 18.8 mm) |
| v2_ma2 restated (template) | - | **shown** | full 1,015/1,015 at misalign 0 and clearance 10 mm together, 472.7 s |

`probe.py` builds the layout the generator would write for a set changed field by field
(`--set-field margins.joint_margin_deg=8`), with named moves allowed (`--force`), variants by
`--patch`, and checks it with the harness's clean build of the pinned checker:

```
python3 layout_gen/rover/probe.py --set layout_gen/bench/sets_1/rv_000.json \
    --set-field margins.joint_margin_deg=10 --force joint_margin_more
```

No nominal or tight public set is answered by the shown moves together. The nearest, two
moves each: `rv_015` (lane 4.0 m; no KR 10 and no UR10e), `rv_016` (no KR 20; rails at -Y),
`rv_011` (lane 4.0 m; tube axis 1.45 to 1.75 m).

## What the checker does not hold here (refused by hand)

- Stowed things on one platform are not checked against each other in transit. `pins_port`
  puts conveyors on platform a's deck: `generate_test.py` holds the stowed pin arms' beams
  50 mm or more clear of the nests (70 mm as built).
- Turning a port frame alone: every port move here moves the unit, its stock or pallet,
  its zone and the arm's stop with it.
