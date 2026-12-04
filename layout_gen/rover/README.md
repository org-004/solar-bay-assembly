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
   arm count, then the opt-in fields the set does not allow.
3. Applies them only if every one is shown on the pinned checker for that template
   (`generate.SHOWN`, `SHOWN_ON`); otherwise it writes no layout, exits 1 and prints the
   moves it lacks, so the harness spends no check on a layout known not to pass. Since run
   156, when no template serves and a port faces -X or +X, it builds v2 for the set with
   those ports swapped and mirrors the cell in x = 0 (`build_mirrored`, `arms.mirror_x`:
   three arms, the strap bolts by the pin arms); its missing moves read `mirror_x of ...`.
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

Still open after run 156 (R5), one line a set: what it lacks and whether that is not built,
not found or refuted (evidence: "Moves (run 156)" above). Three-arm cells as built take 509 to
619 s, over every cap of 480 or 450 s (`rv_025`: every row passes at 518.5 s, refused by its
450 s cap); no cell of any arm count here is under 450 s (v2_ma2's five arms 472.7 s, rails +X
466.9 s, modules +X 472.5 s, `rv_011` 461.7 s).

| Set | Cap | Lacks | Status |
|---|---|---|---|
| `rv_014` | - | modules +X at the 4.0 m lane with the rails at +X (the rack's place); pins -Y with bays -Y | not built; pins -Y with bays -Y refuted on the lane floor (137), over the deck not built |
| `rv_016` | - | rails -Y with modules -Y (both at one end); UR10e pin arms with pins -X (deck nests 1.84 m off, reach 1.30 m) | not built; not built |
| `rv_017` | - | pin and bolt arms that are KR 210s (the set allows nothing else) | not found (KR 210 pin arms, 4 variants) |
| `rv_018` | - | modules +Y and rails +Y together | not built |
| `rv_020` | - | modules -X with rails +X and pins +X: the mirror puts the rails at v2's -X | not built |
| `rv_021` | 480 | pins +X (the mirror) with modules +X (then v2's -X) | not built; the mirrored cell's 510 to 545 s is over 480: not found |
| `rv_022` | 450 | three arms under 450 s; UR10e pin arms with pins +X | not found (bay time binds, 509 to 619 s); not built |
| `rv_023` | 480 | three arms under 480 s; modules and rails both at -X | not found (bay time); not built |
| `rv_024` | - | pin arms of a KR 210 or KR 10 (no KR 20, no UR10e allowed) | KR 10 refuted (load 8.5 kg, rated 5.0); KR 210 not found |
| `rv_025` | 450 | three arms under 450 s | not found: built and every row passes, 518.5 s over its cap |
| `rv_026` | 480 | KR 210 or KR 10 pin arms; three arms under 480 s | refuted / not found (as `rv_024`); not found (bay time) |
| `rv_028` | 450 | the 4.2 m lane with the tube at 1.75 m or higher; modules -X at 4.2 m; three arms under 450 s | not built (run 150 shows 4.2 m only with the tube at 1.6 m); not built; not found (bay time) |
| `rv_029` | 450 | modules +X at the 4.0 m lane; three arms under 450 s | not built; not found (bay time) |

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
