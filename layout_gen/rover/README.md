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

## Score (run 167, checker `b9927f6` clean build, 4 cores)

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/rover-public                                    # public 30
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets none --held-out-seed 167167 --out /tmp/rover-ho                   # held-out
python3 layout_gen/bench/score.py /tmp/rover-public/results.csv
python3 layout_gen/bench/score.py /tmp/rover-ho/results.csv
```

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 21 (0.700 [0.533, 0.867]) | 763.1 s [395.1, 1,155.9] | 0 | 472.7 s [472.7, 488.7] |
| held-out, seed 167167 | 5 of 10 (0.500 [0.200, 0.800]) | 1,276.1 s [556.1, 1,967.5] | 0 | 478.1 s [472.7, 525.2] |

New against run 164: `rv_025` (cap 450 s), the three-arm mirrored cell with the 2+2 hole split
in two stages, **378.0 s**, 973/973 (generator 30.7 s, one checker call). Every set run 164
answered still passes. Check walls on this machine are about twice run 164's (loose sets 210
to 325 s, against 156 to 164 s); PAR-2 counts the generator's wall only. Seed 167167: the
three loose sets and `rh_005` and `rh_006` (mirrored cells, no cap: 525.2 s and 514.6 s) pass;
`rh_003` and `rh_004` ask pins +X on the module arm's side (not found), `rh_007` and `rh_009`
allow only KR 210s (not found, 156), and `rh_008` (cap 480) asks modules, rails and pins all
at -X (the mirror then needs pins +X: not found).

<details><summary>public 30 (set, tier, valid, failing rows, bay time s, check wall s, generator wall s)</summary>

| Set | Tier | Valid | Failing rows | Bay time s | Check wall s | Generator wall s |
|---|---|---|---|---|---|---|
{'f0888204d17ad9be9668cff557708e96e3e1f6db'} {'clean'}
| `rv_000` | anchor | 1 | 0 | 478.1 | 307.4 | 0.0 |
| `rv_001` | anchor | 1 | 0 | 472.7 | 317.0 | 0.0 |
| `rv_002` | loose | 1 | 0 | 472.7 | 323.7 | 0.0 |
| `rv_003` | loose | 1 | 0 | 472.7 | 321.6 | 0.0 |
| `rv_004` | loose | 1 | 0 | 478.1 | 285.1 | 0.0 |
| `rv_005` | loose | 1 | 0 | 472.7 | 210.0 | 0.0 |
| `rv_006` | loose | 1 | 0 | 472.7 | 324.6 | 0.0 |
| `rv_007` | loose | 1 | 0 | 478.1 | 309.9 | 0.0 |
| `rv_008` | loose | 1 | 0 | 472.7 | 324.6 | 0.0 |
| `rv_009` | loose | 1 | 0 | 472.7 | 324.9 | 0.0 |
| `rv_010` | loose | 1 | 0 | 472.7 | 324.4 | 0.0 |
| `rv_011` | nominal | 1 | 0 | 461.7 | 33.8 | 34.1 |
| `rv_012` | nominal | 1 | 0 | 527.9 | 286.4 | 285.6 |
| `rv_013` | nominal | 1 | 0 | 608.1 | 466.2 | 465.3 |
| `rv_014` | nominal | 1 | 0 | 602.6 | 29.6 | 29.9 |
| `rv_015` | nominal | 1 | 0 | 462.3 | 31.8 | 32.0 |
| `rv_016` | nominal | 1 | 0 | 488.7 | 33.6 | 34.4 |
| `rv_017` | nominal | 0 | - | - | - | 0.0 |
| `rv_018` | nominal | 1 | 0 | 490.5 | 306.5 | 306.9 |
| `rv_019` | nominal | 1 | 0 | 490.8 | 39.8 | 39.9 |
| `rv_020` | nominal | 0 | - | - | - | 0.0 |
| `rv_021` | tight | 0 | - | - | - | 0.1 |
| `rv_022` | tight | 0 | - | - | - | 0.0 |
| `rv_023` | tight | 0 | - | - | - | 0.0 |
| `rv_024` | tight | 0 | - | - | - | 0.0 |
| `rv_025` | tight | 1 | 0 | 378.0 | 30.6 | 30.7 |
| `rv_026` | tight | 0 | - | - | - | 0.0 |
| `rv_027` | tight | 1 | 0 | 544.5 | 33.4 | 33.3 |
| `rv_028` | tight | 0 | - | - | - | 0.0 |
| `rv_029` | tight | 0 | - | - | - | 401.2 |

</details>

<details><summary>held-out, seed 167167 (labelled <code>held-out</code>)</summary>

| Set | Tier | Valid | Failing rows | Bay time s | Check wall s | Generator wall s |
|---|---|---|---|---|---|---|
| `rh_000` | loose | 1 | 0 | 472.7 | 324.3 | 0.1 |
| `rh_001` | loose | 1 | 0 | 478.1 | 309.0 | 0.1 |
| `rh_002` | loose | 1 | 0 | 472.7 | 328.3 | 0.0 |
| `rh_003` | nominal | 0 | - | - | - | 0.0 |
| `rh_004` | nominal | 0 | - | - | - | 0.0 |
| `rh_005` | nominal | 1 | 0 | 525.2 | 479.0 | 474.6 |
| `rh_006` | nominal | 1 | 0 | 514.6 | 287.5 | 286.3 |
| `rh_007` | tight | 0 | - | - | - | 0.0 |
| `rh_008` | tight | 0 | - | - | - | 0.0 |
| `rh_009` | tight | 0 | - | - | - | 0.0 |

</details>

## Score (run 164, checker `b9927f6` clean build, 4 cores)

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/rover-public                                    # public 30
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets none --held-out-seed 164164 --out /tmp/rover-ho                   # held-out
python3 layout_gen/bench/score.py /tmp/rover-public/results.csv
python3 layout_gen/bench/score.py /tmp/rover-ho/results.csv
```

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 20 (0.667 [0.500, 0.833]) | 821.5 s [427.2, 1,221.9] | 0 | 475.4 s [472.7, 490.5] |
| held-out, seed 164164 | 4 of 10 (0.400 [0.100, 0.700]) | 1,456.1 s [736.1, 2,160.0] | 0 | 472.7 s [472.7, 523.7] |

New against run 156: `rv_014` (602.6 s), `rv_016` (488.7 s) and `rv_018` (490.5 s), each
built from shown moves, full-checked by the generator and again by the harness. `rv_029` is
built and passes every row at 614.1 s, over its 450 s cap: not written (the generator's check
is its 203 s of wall). Seed 164164: the three loose sets (472.7 s) and `rh_005` (523.7 s) pass;
`rh_003` (modules +X at 4.0 m with UR10e pin arms) is built and fails the generator's check
(19 rows: pin_arm_a clearance 3, rover 8, gap 8: the UR10e pin arms with the tube at 1.6 m, a
combination not shown); `rh_004` and `rh_006` allow only KR 210s (pin arms not found, 156);
`rh_007` and `rh_008` ask modules and rails -X at the 4.2 m lane with the tube at 1.75 m or
higher (the mirror's modules +X there: not built); `rh_009` modules -X at 4.0 m with the tube
at 1.75 m or higher (not built).

Per set (harness `results.csv`; generator wall includes its own full check):

<details><summary>public 30</summary>

| Set | Tier | Valid | Failing rows | Bay time s | Check wall s | Generator wall s |
|---|---|---|---|---|---|---|
| `rv_000` | anchor | 1 | 0 | 478.1 | 304.2 | 0.0 |
| `rv_001` | anchor | 1 | 0 | 472.7 | 258.4 | 0.0 |
| `rv_002` | loose | 1 | 0 | 472.7 | 163.8 | 0.0 |
| `rv_003` | loose | 1 | 0 | 472.7 | 163.6 | 0.0 |
| `rv_004` | loose | 1 | 0 | 478.1 | 155.7 | 0.0 |
| `rv_005` | loose | 1 | 0 | 472.7 | 163.5 | 0.0 |
| `rv_006` | loose | 1 | 0 | 472.7 | 163.8 | 0.0 |
| `rv_007` | loose | 1 | 0 | 478.1 | 156.2 | 0.0 |
| `rv_008` | loose | 1 | 0 | 472.7 | 163.9 | 0.0 |
| `rv_009` | loose | 1 | 0 | 472.7 | 164.1 | 0.0 |
| `rv_010` | loose | 1 | 0 | 472.7 | 164.5 | 0.0 |
| `rv_011` | nominal | 1 | 0 | 461.7 | 18.2 | 18.3 |
| `rv_012` | nominal | 1 | 0 | 527.9 | 144.7 | 144.6 |
| `rv_013` | nominal | 1 | 0 | 608.1 | 235.5 | 235.7 |
| `rv_014` | nominal | 1 | 0 | 602.6 | 15.8 | 16.0 |
| `rv_015` | nominal | 1 | 0 | 462.3 | 17.2 | 17.3 |
| `rv_016` | nominal | 1 | 0 | 488.7 | 18.6 | 18.7 |
| `rv_017` | nominal | 0 | - | - | - | 0.0 |
| `rv_018` | nominal | 1 | 0 | 490.5 | 155.3 | 155.2 |
| `rv_019` | nominal | 1 | 0 | 490.8 | 20.5 | 20.5 |
| `rv_020` | nominal | 0 | - | - | - | 0.0 |
| `rv_021` | tight | 0 | - | - | - | 0.0 |
| `rv_022` | tight | 0 | - | - | - | 0.0 |
| `rv_023` | tight | 0 | - | - | - | 0.0 |
| `rv_024` | tight | 0 | - | - | - | 0.0 |
| `rv_025` | tight | 0 | - | - | - | 20.1 |
| `rv_026` | tight | 0 | - | - | - | 0.0 |
| `rv_027` | tight | 1 | 0 | 544.5 | 17.1 | 17.3 |
| `rv_028` | tight | 0 | - | - | - | 0.0 |
| `rv_029` | tight | 0 | - | - | - | 203.1 |

</details>

<details><summary>held-out, seed 164164 (labelled <code>held-out</code>)</summary>

| Set | Tier | Valid | Failing rows | Bay time s | Check wall s | Generator wall s |
|---|---|---|---|---|---|---|
| `rh_000` | loose | 1 | 0 | 472.7 | 181.4 | 0.0 |
| `rh_001` | loose | 1 | 0 | 472.7 | 182.1 | 0.0 |
| `rh_002` | loose | 1 | 0 | 472.7 | 164.5 | 0.0 |
| `rh_003` | nominal | 0 | - | - | - | 258.8 |
| `rh_004` | nominal | 0 | - | - | - | 0.0 |
| `rh_005` | nominal | 1 | 0 | 523.7 | 160.6 | 160.6 |
| `rh_006` | nominal | 0 | - | - | - | 0.0 |
| `rh_007` | tight | 0 | - | - | - | 0.0 |
| `rh_008` | tight | 0 | - | - | - | 0.0 |
| `rh_009` | tight | 0 | - | - | - | 0.0 |

</details>

## Score (run 156, checker `b9927f6` clean build, 4 cores)

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/rover-public                                    # public 30
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets none --held-out-seed 156156 --out /tmp/rover-ho                   # held-out
python3 layout_gen/bench/score.py /tmp/rover-public/results.csv
```

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 17 (0.567 [0.400, 0.733]) | 1,063.3 s [656.8, 1,471.9] | 0 | 472.7 s [472.7, 478.1] |
| held-out, seed 156156 | 3 of 10 (0.300 [0.000, 0.600]) | 1,680.0 s [960.0, 2,400.0] | 0 | 472.7 s |

New against run 150: `rv_012` (527.9 s), `rv_013` (608.1 s) and `rv_027` (544.5 s). Each is built from shown moves and full-checked by the
generator (one checker call) and again by the harness. `rv_025` (three arms, cap 450 s) is
built and passes every row at 518.5 s: the generator writes no layout over the set's cap.
Seed 156156's three loose sets pass (472.7 s); its seven nominal and tight sets each lack a
move not built or not found: KR 210s only, so KR 210 pin and bolt arms (`rh_005`, `rh_006`:
not found), rails and pins on one X side (`rh_004` +X, `rh_007` -X), pins -Y with bays -Y
(`rh_008`), modules +X with pins +X at the 4.2 m lane (`rh_009`), several (`rh_003`). The harness's clean build of `b9927f6` had built
`//layout:check_layout` since the rewrite of 2026-12-03, a label that commit lacks: it now
takes `//:check_layout` and `versions/versions.json` where the checkout has them (run 156).

## Score (run 150, checker `b9927f6` clean build, 4 cores)

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets public --out /tmp/rover-public                                    # public 30
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/rover/generate.py --set {set} --out {out}' \
    --sets none --held-out-seed 150150 --out /tmp/rover-ho                   # held-out
python3 layout_gen/bench/score.py /tmp/rover-public/results.csv
```

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 14 (0.467 [0.300, 0.633]) | 1,281.9 s [881.7, 1,682.4] | 0 | 472.7 s [472.7, 478.1] |
| held-out, seed 150150 | 3 of 10 (0.300 [0.000, 0.600]) | 1,680.0 s [960.0, 2,400.0] | 0 | 472.7 s |

New against run 137: `rv_011` (461.7 s), `rv_015` (462.3 s) and `rv_019` (490.8 s), nominal
sets answered by shown moves together, each full-checked by the generator (17 to 21 s: they
drop `one_posture_per_module`) and again by the harness. The held-out rows are labelled
`held-out` (`harness.py` since run 150). Seed 150150's seven nominal and tight sets each lack
a move not built (modules -X in three, alone in `rh_004`, `rh_006`, `rh_008`).

## Score (run 137, generator `eb8e7a6`, checker `b9927f6` clean build, 4 cores)

| Sets | Valid | PAR-2 wall | Dollars | Median bay time |
|---|---|---|---|---|
| public 30 | 11 (0.367 [0.200, 0.533]) | 1,520.0 s [1,120.0, 1,920.0] | 0 | 472.7 s [472.7, 478.1] |
| held-out, seed 137137 (`--sets none --held-out-seed 137137`) | 3 of 10 | 1,680.0 s [960.0, 2,400.0] | 0 | 472.7 s |

The 2 anchors and 9 loose public sets and the 3 loose held-out sets pass every row (1,001 on
v2, 1,015 on v2_ma2; check 220 to 336 s each); the generator takes 0.1 s or less and writes no
layout for the 19 nominal and tight public sets and the 7 held-out ones: each still lacks a
move not shown (the lane above 3.8 m in 16 of the 19 public ones). Until 2026-12-03
`score.py` labelled the held-out run "public" (the harness then knew only `/0`'s `ho_` ids).

## What it does

1. Copies a template from `templates/`: `rover_cell_v2_ma2` (5 arms, 472.7 s) when the set
   allows it, else `rover_cell_v2` (4 arms, 478.1 s); both as committed at `6ecfbaa`, with the
   gripper's cups made to reach their working point (the harness's R8, as `witness_gen.py`).
2. Names the moves the set needs from that template (`moves.needed`), in order: the lane,
   misalignment, end frames, clearance, joint margin, the bolt arm's model, tube height, the
   five ports' sides (pins +Y over the deck before bays +Y), run 156's pin arms' model and
   arm count, then the opt-in fields the set does not allow. Since run 164 a port beside
   another on the same side gets its own move (`sides.py`, registered in `moves.MOVES`):
   rails at the pallet's end on the deck, modules +X at 4.0 m, rails +X beside modules +X,
   pins -Y over the deck; UR10e pin arms with pins -X use deck nests at the lane edge.
3. Applies them only if every one is shown on the pinned checker for that template
   (`generate.SHOWN`, `SHOWN_ON`); otherwise it writes no layout, exits 1 and prints the
   moves it lacks, so the harness spends no check on a layout known not to pass. Since run
   156, when no template serves and a port faces -X or +X, it builds v2 for the set with
   those ports swapped and mirrors the cell in x = 0 (`build_mirrored`, `arms.mirror_x`:
   three arms, the strap bolts by the pin arms); its missing moves read `mirror_x of ...`.
   Since run 167, when such a set caps the bay time, the mirrored cell's pin arms split
   each module's holes 2+2 (`split.py`, `split_holes`), in two stages (`split_two_stages`);
   when the full check of two stages fails, the generator builds and checks the split in
   three stages (two checker calls).
4. Since run 150, when the set needs any move beyond restating its figures
   (`generate.RESTATE`), it applies them all together and checks the layout once with every
   row (`probe.check`: `check_layout` of the set's checker commit, the harness's clean build),
   and writes it only when every row passes; the sidecar counts the call (`checker_calls` 1,
   $0). Moves shown alone are not shown together: the combination is judged each time.
   `--no-check` writes no such layout instead. Since run 156 a layout whose bay time is over
   the set's `bay_time_cap_s` is not written either (the harness would not count it).

`generate_test.py` (`bazel test --config=opt //layout_gen/rover:rover_generate_test`) and
`arms_test.py` (`:rover_arms_test`, run 156's moves and the stowed things no row holds) hold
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
| lane 4.0 / 4.2 m (`lane_wider`, run 137) | 16 | **not found** by 137; both shown by run 150 (below) | 4.0 m: best 1,000/1,001, the rover row at 100 mm across and along: module 8's set approach, module flange to tube 13.8 mm (limit 15); its stop at 1.60 / 1.75 / 1.80 m: -0.4 / -1.4 / 11.8 mm. 4.2 m: 994/1,001, rail sets not reached at the lane's 4,250 mm and with the rover 100 mm away (38 to 76 sub-rows), with the arm's base +0.02 m and +0.10 m and rail 9's stop at 2.2 m; higher binds the stowed arm under 2.896 m (22 mm spare in v2). The arm cannot stay where it is: its base then overhangs the deck in transit (81 / 181 mm) |
| clearance 20 / 25 mm (`clearance_more`) | 16 | **shown** | full 1,001/1,001 at 20 mm (478.6 s) and 25 mm (478.9 s). The pin tool's nose 7 x 7 x 125 mm (run 097's 26 mm witness; v2's 16 mm nose came 19.8 mm from a flange with the rover 100 mm across, and at 25 mm its body 21 mm from a rail's web), the pin lane 0.2 m nearer the axis (link 3 within 25 mm of it with the rover 100 mm toward the pin arms), the pin arms 10 mm nearer the axis (carriage to leg 24.999 mm), the bolt arm's wait shoulder at -172 deg |
| pin magazines not at +Y (`pins_port`) | 16 | **shown at -X**; +X, -Y not tried | full 1,001/1,001, 477.5 s: two conveyors on platform a's deck from a feeder beyond its -X side to nests at x -2.6 m, y +/-2.3 m; the pin arms' beams stow 1.2 m toward -X (not 2.009) so that they clear the nests by 70 mm in transit (checked by hand: the checker gap). Nests behind the portal's legs (y +/-2.95) failed: link 3 to leg -234 mm. +X: the module arm's beam holds platform b's lane edge |
| bays out at +Y (`bays_port`) | 14 | **shown with pins not at +Y**; refuted with pins at +Y | full 1,001/1,001 with pins at -X, 472.4 s: bay_out_path back along the lane, the tubes' and bays' ports sharing one 2.6 m zone. With v2's pin feeder at +Y the feeder's zone overlaps the bay's (zones are judged in plan; the portal's legs sweep the lane floor at x +/-1.75 m, so the feed cannot move aside) |
| module pallet not at -Y (`modules_port`) | 12 | **shown at +Y with the rail rack elsewhere**; +X, -X not tried | full 1,001/1,001 with rails at +X, 462.4 s: v2's pallet mirrored, turned, the take stop at +2.37 m. +X: a pallet beside platform b's side puts its far modules 3 m or more from the KR 210's base; -X: no module arm on platform a in v2 |
| no KR 10 (`no_kr10`) | 10 | **shown as a UR10e** where the set allows one; a KR 20 not found at v2's height (shown 0.5 m lower by run 150, below) | full 1,001/1,001, 478.1 s, v2's bolt arm made a UR10e. A KR 20 there: link 3 to a C-arm -294 mm in the rover's sweep; with three other wait poses or base heights it met a C-arm, a leg or pin arm b (-104, -273, -46 mm) |
| misalign 50 mm (`misalign_more`) | 9 | **shown** | full 1,001/1,001, 478.1 s: the rail rack and the module pallet 25 mm farther beyond platform b's ends (the gap rows' "port stowed clear of zone rails" bound at 18.8 mm) |
| lane 4.0 m (`lane_wider 4.0`, run 150) | 16 | **shown** | full 1,001/1,001, 478.2 s. 137's bind was not module 8's alone: every module's set approach bound alike (held module frame, short side b, to the module arm's own link 2 at the approach pose; 13.8 mm with the rover 100 mm across and 100 mm toward -Y, 20.7 mm toward +Y, 25.0 mm along 0), so module order and module 8's stop could not move it. Lever: every module_set stop 20 mm toward -Y (17.3 / 17.8 mm at the two corners); the module_set approach 0.10 m and rail 9's stop 2.18 m so that 20/25 mm clearances combine (at 25 mm: 17.5 mm with 0.15 m; rail 9 at 2.15 m not reached, at 2.20 m 24.3 mm to a leg); the pallet 70 mm nearer platform b (module 34/35 takes at a 10 deg margin, misalign 50 mm). Tightest rover row 15.19 mm (limit 15), as in v2 |
| lane 4.2 m (`lane_wider 4.2`, run 150) | (1 public) | **shown with the tube at 1.6 m** | full 1,001/1,001, 478.3 s on `rv_000` at 4.2 m (tube free). The bind is the module arm's reach (137: 76 rows with the rover 100 mm away). Lever: the tube and every arm but the module arm 0.25 m lower (tube 1.6 m), rail_set legs 0.10 m (approach 0.2 / retreat 0.15: each not reached), module_set legs 0.08 m (0.10: 0.14 mm short at 95 mm), module_set stops as v2. Not built for a set whose tube range excludes 1.6 m (`rv_028`, 1.75 to 2.05) |
| tube axis 1.45 to 1.75 m (`tube_height`, run 150) | 4 | **shown** | full 1,001/1,001, 478.1 s at 1.75 m: the tube, every arm (on beams 0.1 m shorter) and a lane-floor pin lane 0.1 m lower |
| rails at -Y (`rails_port -Y`, run 150) | 6 | **shown with modules not at -Y** | full 1,001/1,001, 480.9 s with modules at +Y: v2's rail rack, port and rail_take stop mirrored in y = 0. With modules at -Y not built (v2's pallet stands there) |
| tubes in at -Y (`tubes_port -Y`, run 150) | 7 | **shown** | full 1,001/1,001, 473.0 s (bays -Y, zones shared): the feeder beyond -Y, the tube's neck end 0.25 m beyond the platforms, path 11.4 m to stage 1. With bays at +Y the bays' zone is its own (`rv_019` below) |
| pins at -Y (`pins_port -Y`, run 150) | 5 | **shown with bays not at -Y** | full 1,001/1,001, 473.0 s with bays +Y: the lane-floor feeder and the pin lane's long box mirrored (nests stay). With bays at -Y refused (the bays' 2.6 m zone covers the feeder, as 137's bays +Y with pins +Y) |
| no KR 10 and no UR10e: a KR 20 bolt arm (`no_kr10 kr20`, run 150) | 1 | **shown** | full 1,001/1,001, 478.1 s: v2's bolt arm a KR 20, its base 0.50 m lower (z 0.35, beam 0.30 m), same place, track, tool, poses: at 0.85 m its link 3 met the C-arms in every sweep (-294 mm). Stowed on platform b 0.807 m from the module arm's beam (main's `stowed_apart` row, not in the pinned checker) |
| v2_ma2 restated (template) | - | **shown** | full 1,015/1,015 at misalign 0 and clearance 10 mm together, 472.7 s |

`probe.py` builds the layout the generator would write for a set changed field by field
(`--set-field margins.joint_margin_deg=8`), with named moves allowed (`--force`), variants by
`--patch`, and checks it with the harness's clean build of the pinned checker:

```
python3 layout_gen/rover/probe.py --set layout_gen/bench/sets_1/rv_000.json \
    --set-field margins.joint_margin_deg=10 --force joint_margin_more
```

### Combinations (run 150, every one a full check)

Answered from v2 by shown moves together (each checked by the generator at scoring time):
`rv_011` (lane 4.0, clearance 25, 8 deg, UR10e, tube 1.75, bays +Y, rails +X, pins -X; 461.8 s),
`rv_015` (lane 4.0, misalign 50, 10 deg, KR 20 bolt arm, bays +Y, rails +X, pins -X; 462.3 s),
`rv_019` (lane 4.0, clearance 25, 10 deg, tubes -Y, bays +Y, modules +Y, rails -Y, pins -Y;
490.8 s). Two combination binds were fixed in the moves themselves: pins -X with a wider lane
(the nests and the stowed pin arms now move out with platform a: link 2 overhung it by 59 mm)
and the pallet at a wider lane (above). Pins -X on v2_ma2 fails (pin arms' link 2 into
module arm a's beam, -50 mm): v2_ma2 keeps restatements only.

The sets still open are listed after run 164's moves ("Still open after run 164 (R4)").

## Moves (run 156, checker `b9927f6`)

Each probed alone on `rv_000` changed in that one figure (`probe.py --set-field`), a full
check of the layout `generate.py` writes (every row; rows 984 to 1,002 by the arms and
tools). Screens covered the rover's place and the four corners 100 mm across and along, by
the tube's `axis_x` and `plain_end_y` moved 0.1 m (they reproduce the `rover` rows' figures,
-42.5 and -21.4 mm, of the full check they stand for); then one full check each. Code:
`arms.py` (arms and the mirror) and `moves.py` (`pins_plus_y_deck`, `modules_plus_x`).

| Move | Public sets asking it (by their ports, arms, models) | Result | Evidence |
|---|---|---|---|
| three arms (`fewer_arms`, max_arms 3) | 9 (`rv_013`, 014, 022 to 026, 028, 029) | **shown**: one KR 20 pin arm does all 36 holes; bay time binds every capped set. Of the nine it answers `rv_013` (no cap, 608.1 s); `rv_025` passes every row as the mirrored three-arm cell at 518.5 s, over its 450 s cap; the other seven lack moves listed under "Still open" and five of them have caps (480: `rv_023`, 026; 450: 022, 028, 029) | full 984/984, **618.6 s** (v2 478.1). pin_arm_b removed, its holes, magazine (pins_take 1) and track given to pin_arm_a on one beam from -2.6 to 2.6 m. Pin arm busy 403.7 s of the bay; caps 480 / 450 s bind (a checker figure, the time model: the module phase sums one arm's 36 x (3 + 2 + 3 s) of process). Also three arms: the mirrored cell below (pin arms drive the bolts, a tool change of 8 s), 510 to 524 s alone, 509 to 545 s in combinations: still over 480 |
| no KR 20, UR10e pin arms (`no_kr20`) | 5 (`rv_016`, 017, 022, 024, 026) | **shown where a UR10e is allowed** (`rv_016`, `rv_022`); answers none of the five: `rv_016` also lacks rails -Y with modules -Y, `rv_022` three arms under 450 s; 017, 024, 026 allow no UR10e | full 1,001/1,001, **476.5 s**: both pin arms UR10e's (12.5 kg; pin tool and magazine 8.5 kg), 0.42 m nearer the axis and 0.30 m higher, the pin lane 0.36 m inside them and 0.30 m higher, pin_arm_b stowed at 2.3 m. In v2's place far holes 1 and 3 were 0.19 to 0.25 m short; +0.25 m up 0.08 m; 0.25 in and 0.25 up reached every hole but failed the rover row (across +100, along -100 mm: locate 2/1 not reached), so 0.42 / 0.30 (screened at 0.32 and 0.52 in). Not with pins -X (nests on the deck out of a UR10e's 1.30 m) |
| no KR 20, KR 10 pin arms | (`rv_024`, `rv_026`: KR 210 and KR 10 only) | **refuted** by a checker figure | load row: pin tool 8.0 + magazine 0.5 = 8.5 kg against the KR 10's rated 5.0 kg |
| no KR 20, KR 210 pin arms | (`rv_017`, 024, 026) | **not found**, geometry binds in each of 4 variants | v2's place (x -1.11, z 0.65): near holes 25 mm short (inside its least reach), far holes link 2 into the module's laminate (-379 mm), transport -0.20 m; on the lane floor (z 0.15) at x -1.11 / -1.40: its base into the portal's side member (-45 / -334 mm at every hole); on platform a's deck (x -2.9, z 0.87): holes 16 to 38 mm short, link 3 into the portal's crossbeams at wait (-7 / -13 mm). The KR 210's base does not fit between the tube and the portal's legs, and from the deck the holes are beyond it |
| pins +Y with bays +Y (`pins_port +Y deck`) | 2 (`rv_012`, `rv_013`; refuted by 137 on the lane floor) | **shown over the deck** | full 1,001/1,001, **472.2 s** on `rv_000` with bays +Y: v2's lane-floor pin lane (whose feeder stood in the bays' 2.6 m zone) gives way to two conveyors on platform a's deck from a feeder beyond its +Y end (zone x -2.67 +/- 0.25), nest 1 at pins -X's place, nest 0 0.13 m farther out on a conveyor past it; pin arms stow as with pins -X |
| the cell mirrored in x = 0 (`mirror_x`): pins +X | 6 (`rv_017`, 020, 021, 022, 026, 027) | **shown, three arms** | full 1,002/1,002, **524.3 s**: v2 built for the set with -X and +X swapped (pins -X), then every place, side and pose mirrored; the module arm on platform a. The bay and the rover are not mirrored: the strap bolts' heads still face +X, which no arm on -X reaches (KR 10 0.06 to 0.17 m short in 4 places, KR 20 0.05 m, UR10e 0.23 m), so the bolt arm goes and the two pin arms, now on +X, drive the bolts of the rails in their halves (a nutrunner as second tool, 8 s a change). Tool-change poses bound four times (links into the bay, the C-arms, the +Y leg with the rover 100 mm away); as built pin_arm_a waits at -2.2 m, pin_arm_b 0.10 m nearer the axis, tools 1.0 / 1.2 m along the track; rail 0's stop -2.25 m; deck nests 0.10 m (nest 0 along Y) and 0.08 m (nest 1 toward the axis) in, the lift off them 0.10 m |
| mirror: rails -X | 3 (`rv_012`, 023, 025) | **shown, three arms** | full 1,002/1,002, **510.2 s** (rails +X mirrored) |
| modules +X (`modules_port +X`) | 3 (`rv_014`, 021, 029) | **shown at the 3.8 m lane** | full 1,001/1,001, **472.5 s**: the pallet beside platform b's +X side, the stack along X (yaw -90, glass toward the cell), 40 mm off the platform, its deck at 1.0 m (v2 0.752), the module arm 0.1 m out (run 150's 4.0 m stops), rail_set approach 0.15 m. At v2's places modules 28 to 35 were 14 to 169 mm short; 0.1 m nearer with the arm out, 2 and 20 mm (34, 35); at 10 mm off the platform the gap rows (3.825 m) bound at 0 mm. Not built at 4.0 m and wider, nor with the rails at +X (the rack's place) |
| mirror: modules -X | 5 (`rv_020`, 023, 024, 026, 028; held-out `rh_004`, 006, 008 of seed 150150) | **shown at the 3.8 m lane, three arms** | full 1,002/1,002, **517.2 s** (modules +X mirrored) |

### Combinations (run 156)

Built by the generator from shown moves and full-checked when scored (below):
`rv_012` (mirror: lane 4.0, clearance 20, 10 deg, tubes -Y, pins +Y deck, bays +Y, rails -X;
screened 528 s), `rv_013` (lane 4.0, misalign 50, clearance 20, 8 deg, tubes -Y, pins +Y deck,
bays +Y, rails +X, three arms; screened 608 s), `rv_027` (mirror: lane 4.2, misalign 50,
clearance 20, 8 deg, modules +Y, rails -Y, pins +X; screened 545 s), `rv_025` (mirror,
three arms; about 509 s against its 450 s cap: not written).

## Moves (run 164, checker `b9927f6`)

The side moves the open sets lacked (`sides.py`, and `arms.py`'s `ur10e_deck_nests`). Each was
probed on `rv_000` changed in the named port figures alone (`probe.py`, here through a wrapper
that takes several `--force` moves), screened by `--checks reach,clearance,approach` at the
rover's place and the four corners 100 mm across and along (the tube's `axis_x` and
`plain_end_y` moved 0.1 m), then given one full check (every row) at `b9927f6`.

| Move | Sets asking it | Result | Evidence |
|---|---|---|---|
| rails at the module pallet's end (`rails_port +Y deck` / `-Y deck`) | `rv_016` (-Y), `rv_018` (+Y) | **shown** at both ends | full 1,001/1,001: **474.6 s** with modules +Y and rails +Y, **479.9 s** with modules and rails -Y. The pallet's zone covers platform b's whole width beyond its end and zones may not overlap in plan (only tubes and bays may share one), so the rack (v2's 0.6 x 0.4 m, pick at v2's height) stands on platform b's deck 1.0 m beyond the module arm's axis, its face 30 mm inside the end, and travels with it; the rails' zone (0.8 x 0.8 m) stands beside the pallet's dock beyond the same end, where a rail cart exchanges the rack's cassette of 40 rails. The lane in front of the end is the portal's (legs at x +/-1.575 to 1.75 m sweep it as the rover enters and leaves), so no rack stands there |
| modules +X at the 4.0 m lane (`modules_port +X 4.0`) | `rv_014`, `rv_029`, `rv_021` | **shown with the tube at 1.6 m** | full 1,001/1,001, **472.5 s** (lane 3.95 to 4.05 m). Run 156's pallet beside platform b, the module arm 0.2 m out from v2 (as at the 4.2 m lane), so the tube and every other arm 0.25 m lower and the 4.2 m lane's rail_set / module_set legs. The gap rows set platform b out and in by the whole tolerance (50 mm, not 25): pallet 40 mm off, the stowed cell -10 mm into its zone at 4,050 mm (3 rows); 65 mm off with the arm 25 mm farther out, rail 0 1 mm short (rover 100 mm toward platform a); 65 mm off, arm kept, deck 1.0 m: module 35's take not reached at 3,950 mm (3 rows); deck **1.15 m**: every row (1.30 m: the stack above its zone's 2.4 m). Not built with the tube above 1.6 m (`rv_023`, 1.75 to 2.05) |
| rails +X beside modules +X (`rails_port +X beside modules`) | `rv_014` | **shown** at 3.8 and 4.0 m | full 1,001/1,001, **469.2 s** at 3.8 m and **469.2 s** at 4.0 m with modules +X 4.0: rails +X's rack and zone moved along Y to 10 mm beyond the pallet's zone (+Y), the rail_take stop with them; at a 50 mm lane tolerance the zone stands 65 mm off the platform |
| pins -Y with bays -Y over the deck (`pins_port -Y deck`) | `rv_014`; held-out `rh_008` of 156156 | **shown** | full 1,001/1,001, **477.5 s**: run 156's pins +Y deck mirrored in y = 0 (feeder beyond platform a's -Y end, nest 1 the outer one, its conveyor past nest 0) |
| UR10e pin arms with pins -X (`no_kr20` on deck nests) | `rv_016` | **shown** | full 1,001/1,001, **478.7 s**: the UR10e's 0.35 m nearer the axis (not 0.42) and 0.30 m higher, the nests at platform a's inner edge (x -1.97 at 3.8 m, 1.21 m across from the arms; reached at every corner; the portal's legs pass 50 mm inside them with the rover 100 mm off), the conveyors along the platform's ends (y +/-2.96) and its inner edge, the beams stowed at x -2.31 between them. At pins -X's x -2.6 the nests are 1.84 m off (a UR10e reaches 1.30 m); nests 0.30 m higher: approach 1.3 mm short |
| pins on a KR 210's platform (nests beyond its beam) | `rv_020`, `rv_021`, `rv_022`, `rv_023`, `rv_028` | **not found** (screened in parts) | A KR 210's beam on a deck is 0.86 m wide (outer face 2.78 m from the axis at 3.8 m), so a pin nest beside it stands 2.90 m out or more. KR 20 pin arms at v2's x -1.11: nests at -2.90 reached at every corner (reach screen, 849/849 each), at -2.92 not (pins_take 0: 0.000 m short; pins_take 1 approach 0.12 mm), at -2.90 raised 0.30 m 15 mm short: 1.79 m across is the KR 20's limit. Where pins share a side with the bolts' +X (the mirrored cell) pin_arm_b stands 0.10 m nearer the axis (run 156's tool-change binds), 1.89 m from such a nest; a UR10e reaches 1.21 m. Geometry, not a checker figure |
| modules and rails on opposite X sides | `rv_020`, `rv_028` | **not found** (`rv_020`); **refuted by the arm count** (`rv_028`) | One KR 210 serves either side, not both (2.7 m reach, 6.9 m between the docks), so each side needs its own KR 210 and the pins then stand on a KR 210's platform (row above). `rv_020` (pins +X, bolts from +X, so the mirrored cell's pin arms): pin_arm_b 1.89 m from the nearest legal nest: not found. `rv_028` (pins -X, max 3 arms): two KR 210s, a pin arm on -X and an arm for the bolts on +X are four |

### Combinations (run 164)

Built by the generator from shown moves, each given one full check here and again when scored:
`rv_014` (lane 4.0, three arms, KR 20 bolt arm, tubes -Y, modules +X 4.0, rails +X beside,
pins -Y deck: **984/984, 602.6 s**), `rv_016` (misalign 50, 8 deg, UR10e bolt and pin arms,
bays +Y, rails -Y deck, pins -X on the deck nests: **1,001/1,001, 488.7 s**), `rv_018`
(misalign 50, clearance 20, tubes -Y, bays +Y, modules +Y, rails +Y deck, pins -Y:
**1,001/1,001, 490.5 s**). `rv_029` (lane 4.0, clearance 25, 8 deg, three arms, modules +X 4.0,
rails -Y, pins -X): **984/984 at 614.1 s**, over its 450 s cap: not written.

## Moves (run 167, checker `b9927f6`)

Run 165's 2+2 hole split (branch `org/165-a-floor-on-a-three-arm`, `probes_165/v3s_opp8c`,
421.8 s by hand) as a move of the generator, `split.py`, applied to the three-arm mirrored
cell when the set caps the bay time. Each variant below is `rv_025` as the generator builds it,
screened by `--checks time --steps` (3 s) and given a full check (30 to 40 s: the layout drops
`one_posture_per_module`).

| Move | Sets | Result | Evidence |
|---|---|---|---|
| the 2+2 hole split (`split_holes`) | `rv_025` | **shown** | full 994/994, **421.8 s** (cap 450, margin 28.2 s). pin_arm_a: holes 4m+0, 4m+1, every strap bolt, track -2.6..1.0; pin_arm_b: holes 4m+2, 4m+3, pin tool only, on the -X lane floor at x -1.11 (pin_arm_a's mirror + 10 mm), track -1.2..2.6, wait joint 3 at 164 deg; beams 0.5 m longer than their tracks. Two changes from run 165's layout: pin_arm_b takes its magazine at the pin lane's nest 1 (x 0.40, under the tube; 165 put the pick at x -0.41 where no lane or nest fed it; 994/994 either way), and it stows on platform a 0.10 m outside the module arm's beam (165's transit shift -2.009 m put its 0.5 m carriage 11 mm into that beam: main's `stowed_apart` row -0.011 m; now 0.100 m) |
| the split in two stages (`split_two_stages`, R4) | `rv_025` | **shown** | full 973/973, **378.0 s** (margin 72.0 s). Rails 0-4 / 5-9, modules 0-3 / 4-8, tube offsets 0 / -5.25 m; the module arm's rail_set and module_set stops left to the checker; both pin tracks -2.75..2.75 (beams 6.0 m); pin_arm_a waits at -2.45; rail_set legs 0.10 m; the bay's way out ends where three stages left it. Run 165's figure 365 s binds: 44 rows. Found and fixed one at a time: beams 21 mm past the platform; `bays_out` 0.372 m short; pin_arm_b's link 5 into pin_arm_a's waiting link 2 at module 4's hole 3 (-4.8 mm with a waiting at -2.2; at -2.6 its tools 13 mm from the rover's leg); rail 9's set approach not reached with the rover 100 mm across (0.0 mm at legs 0.15-0.20). The offset window is narrow: -5.23 fails (rail 9, across +100 and along +100), -5.27 fails (module 4's hole 3, along -100, -4.8 mm). The generator falls back to three stages when two fail |
| one combined pin and nutrunner tool (R4) | - | not built | 165's -29 s; two stages already give 72 s |
| the split in a four-arm set (R5) | `rv_000` (probe) | **shown, not in the generator** | full 973/973, **396.5 s** (437.5 s in three stages, time screen) against v2's four arms at 478.1 s: `build_mirrored` of `rv_000` given a 450 s cap (three arms: the split needs no bolt arm). Not applied to the loose sets: they are written today without a check (generator 0 s); the split would add a full check of about 400 s to each (a combination), so PAR-2 would rise. Median public bay time 472.7 s before; with the split on the 11 restated sets it would fall toward 396.5 s, shown only on `rv_000` |

### Capped sets with the split (R2)

| Set | Cap | Bay time | Margin or binding figure | Kind |
|---|---|---|---|---|
| `rv_025` | 450 | **378.0 s** (two stages; 421.8 s in three) | **+72.0 s** (+28.2 s), every row passes | shown |
| `rv_029` | 450 | 614.1 s (one pin arm, every row passes, 164) | Bay time over the cap in every three-arm cell: the 2+2 split needs a magazine for the +X arm that drives the bolts, and the pins come from -X, where the portal legs sweep the lane (x 1.575-1.75 m) and a KR 20 reaches 1.79 m, not the 3.1 m to platform a. Time-model screens of what remains: the module arm drives the bolts, 594.4 s; plus the 2+2 split of v2's two pin arms, 515.2 s; and in two stages, 482.1 s (arm collisions ignored, so these are lower bounds). For comparison, four arms give 486.2 s (448.0 s in two stages) | checker figure (bay time) and geometry: refuted for three arms |
| `rv_023` | 480 | - | Every port is at -X and the bolt heads face +X, so the +X bolt arm reaches no pins and one -X pin arm does all 36 holes: 602.6 to 618.6 s in four three-arm cells (156, 164). The module arm on platform a cannot drive the bolts (bolts from -X refuted, 156). Modules -X at 4.0 m with the tube at 1.75 m or higher is also not built | checker figure (bay time) and geometry: refuted for three arms |
| `rv_022` | 450 | - | Pins +X with rails +X (module arm on platform b) and UR10e pin arms. A nest beside the module arm's beam is 1.3 m or more from a UR10e, which reaches 1.21 m (164). The split's -X arm gets no pins from +X (the leg sweep), so both pin arms would stand on +X and pass each other | geometry: side move lacking (pins on the module arm's platform: not found; two pin arms on +X: not built) |
| `rv_021` | 480 | - | Pins +X with modules +X at 4.0 m. Four arms allowed, and v2's four-arm cell with modules +X 4.0 gives 472.5 s, so time is not the bind. The pins are: a nest beyond the module arm's beam is about 2.0 m from a +X KR 20 (it reaches 1.79 m), and the -X pin arms get no pins from +X | geometry: side move lacking (not found) |
| `rv_028` | 450 | - | Modules -X with rails +X need two KR 210s, plus a pin arm and a bolt arm: four arms against a limit of three | refuted (arm count, 164); the split changes no arm count |

### Still open after run 167 (R6)

One line a set: what it lacks, and whether that is not built, not found or refuted (evidence:
the move tables above; run 164's table is at `e04f590`).

| Set | Cap | Lacks | Status |
|---|---|---|---|
| `rv_017` | - | KR 210 pin and bolt arms (the set allows nothing else) | not found (156: KR 210 pin arms, 4 variants) |
| `rv_020` | - | modules -X with rails +X and pins +X: a KR 210 on each platform, pins beside one | not found (pin_arm_b 1.89 m from the nearest nest, KR 20 reaches 1.79 m) |
| `rv_021` | 480 | pins +X with modules +X: a magazine a +X pin arm reaches beside the module arm's beam | not found (about 2.0 m from a KR 20 that reaches 1.79 m; the -X arms get no pins from +X) |
| `rv_022` | 450 | pins +X with rails +X and UR10e pin arms: pins on the module arm's platform; for the split, two pin arms on +X passing each other | not found (UR10e 1.21 m against at least 1.3 m); not built |
| `rv_023` | 480 | three arms under 480 s with every port at -X; modules -X at 4.0 m with the tube at 1.75 m or higher | refuted (one pin arm does all the holes, 602.6 to 618.6 s; the +X bolt arm reaches no pins); not built |
| `rv_024` | - | pin arms of a KR 210 or KR 10 | KR 10 refuted (load 8.5 kg, rated 5.0); KR 210 not found (156) |
| `rv_026` | 480 | KR 210 or KR 10 pin arms (the split needs KR 20 ones) | refuted / not found (as `rv_024`) |
| `rv_028` | 450 | modules -X with rails +X: four arms at least, the set allows three | refuted (arm count) |
| `rv_029` | 450 | three arms under 450 s with pins -X and bolts from +X | refuted (bay time: one pin arm 614.1 s; time-model lower bounds 594.4, 515.2, 482.1 s; the split's +X arm reaches no pins) |

## What the checker does not hold here (refused by hand)

- Stowed things on one platform are not checked against each other in transit. `pins_port`
  puts conveyors on platform a's deck: `generate_test.py` holds the stowed pin arms' beams
  50 mm or more clear of the nests (70 mm as built).
- The KR 20 bolt arm stowed beside the module arm on platform b (run 150): main's
  `stowed_apart` row (run 131, not at `b9927f6`) measures 0.807 m (`rv_015`) to 0.850 m.
- Turning a port frame alone: every port move here moves the unit, its stock or pallet,
  its zone and the arm's stop with it.
- Run 156: `arms_test.py` holds, for each new move and every public set the generator
  builds, the stowed pin arms' beams and waiting tools 50 mm or more clear (in plan) of the
  pin conveyors and nests on a deck (70 mm as built; pins +Y deck's long conveyor 0.22 m).
  The mirrored cell's waiting tools travel on the pin arms' carriages (the transport rows
  hold them inside the envelope and above the deck).
- Run 164: `sides_test.py` holds the deck rail rack (rails at the pallet's end) 50 mm or more
  clear in plan of every arm's beam stowed on platform b (0.125 m from the bolt arm's, as
  built), and the UR10e deck nests' conveyors clear of the stowed pin arms' beams, in each
  move alone and in every public set the generator builds.
- Run 167: `split_test.py` holds pin_arm_b of the split, stowed on platform a, its beam and
  its 0.5 m carriage at least the set's clearance and 50 mm clear in plan of every other
  thing stowed there (the module arm's beam and carriage: 0.100 m as built), in two and three
  stages and in every public set the generator builds with the split. Main's `stowed_apart`
  row (links included) gives 0.100 m for both; run 165's layout gave -0.011 m.
