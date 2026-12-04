# layout_gen/bench/

The benchmark of constraint sets and its harness (Program 2's measure): wall
time and dollars from a set of constraints to a layout that `check_layout`
accepts, with each layout's bay time beside it. Two benchmarks: `constraint-set/0` on the
two-rack staging form (built in run 096 from run 086's proposal: schema R3,
benchmark R4, gaming table), fixed and scored as it is; `constraint-set/1` on the
lane-and-rover form Program 1 builds in (run 133; section "constraint-set/1" below).

## What is here

| File | What |
|---|---|
| `schema.json` | `constraint-set/0`: what a set fixes. Process times are fixed at `cs_000`'s witness values in every set; no `kuka_only` (the maker rule is gone, run 085). |
| `schema.py` | The validator: `python3 layout_gen/bench/schema.py SET.json ...` exits 1 on a set that does not match. |
| `sets/` | The 30 public sets `cs_000` to `cs_029`, written by `draw.py`; never edited by hand. |
| `draw.py` | Writes the sets: seed 20261203; six anchors read from their witnesses, then 8 loose, 8 nominal, 8 tight drawn from the grids in `TIERS`. `--held-out SEED --out DIR` draws the 10 held-out sets `ho_000` to `ho_009` (3 loose, 4 nominal, 3 tight). |
| `witnesses.json` | Each anchor's witness layout and its bay time at the pinned checker. |
| `conform.py` | The comparison of a layout with its set, field by field (its opening comment lists every field). |
| `harness.py` | `run`: scores a generator on sets; `survey`: which existing layouts answer the drawn sets (R7). |
| `score.py` | The score vector from the harness's CSV. |
| `witness_gen.py` | The witness generator: answers each anchor with its witness, nothing else (with the gripper's cups made to reach the working point, R8 of run 103). |
| `schema_1.json`, `sets_1/`, `draw_1.py`, `witnesses_1.json`, `conform_rover.py` | `constraint-set/1` (run 133): its schema (validated by `schema.py`, which reads each set against the schema it names), the 30 public sets `rv_000` to `rv_029` written by `draw_1.py`, the anchors' witnesses, and the rover form's comparison of a layout with its set. |
| `survey_1.py` | R4 of run 133: which rover layouts answer each drawn `/1` set, and the moves the rest need, ranked by the sets each blocks. |
| `stub_checker.py`, `bench_testing.py`, `*_test.py`, `py3_test.bzl` | Tests, run by `bazel test --config=opt //layout_gen/...` (rule `py3_test`: `python3` in the runfiles tree). |

## Running the harness and the score

From the repository's root, with Bazel on `PATH` (it builds `check_layout`):

```
python3 layout_gen/bench/harness.py run \
    --generator 'python3 layout_gen/bench/witness_gen.py --set {set} --out {out}' \
    --sets anchors --out /tmp/bench-run
python3 layout_gen/bench/score.py /tmp/bench-run/results.csv
```

- `--generator`: the generator's command. `{set}` becomes the set's file, `{out}` an empty
  directory. The generator writes `{out}/layout.json` (the layout) and the sidecar
  `{out}/generator.json`: `{"dollars": <model tokens at the org's price table plus metered
  cloud cost>, "checker_calls": <its own calls of the checker>}`. One-off precomputation is
  reported once, beside the total, not here. No sidecar makes the set invalid.
- `--sets`: `public` (default, all 30), `anchors` (`cs_000`-`cs_005`), `drawn`
  (`cs_006`-`cs_029`), `none` (with `--held-out-seed`: the held-out sets alone, run 113),
  or set files.
- `--held-out-seed N`: also draws the 10 held-out sets of seed N into `RUN_DIR/held_out_sets`
  and runs them. The seed is picked and published at scoring time; held-out sets are never
  committed.
- The run directory (`--out`) holds per set the generator's output and log, the renamed layout
  as checked and the checker's report; keep it outside the tree.
- The cap per set is 20 min wall (`--cap-s` changes it only for trials). One declared run per
  set: a rerun is reported, not substituted.
- `--checker-build tree` is the dead end's fallback: the repository's own build instead of a
  clean checkout of the pinned commit; `checker_build` then says `tree:<commit>`.

What the harness does per set: validate the set (a malformed one stops the run); run the
generator once under the cap; compare every field the set fixes with the layout
(`conform.py`; any difference is invalid, with the field named, and the layout is not
checked); refuse a layout in which a tool's last box does not hold the tool's working point
`(0, 0, length)` (`conform.tool_differences`, run 103: the checker does not require it, and
every committed two-rack layout has its gripper's cups 1 mm short); rename the layout `bench_<set id>` and write it alone into a fresh `layouts`
directory; check it with `check_layout <name> --report-out` built from a clean checkout of the
set's `checker.commit` (`git archive` into `~/.cache/layout_gen_bench/checker-<sha>`, built
once with `bazel build --config=opt --config=agent //:check_layout`, about 50 to 70 s cold);
refuse a report whose layout name or SHA-256 is not the renamed file's; judge the set's own
limits on the report (rack mass rows against `racks.mass_limit_kg`, bay time against
`checker.bay_time_cap_s`).

`python3 layout_gen/bench/harness.py survey --out DIR` lists, for each drawn set, the existing
two-rack layouts that conform to it and those of them that pass the checker (R7). A set with
none is of unknown feasibility, not infeasible.

## The CSV (`RUN_DIR/results.csv`, one row per set)

| Column | Meaning |
|---|---|
| `set` | Set id: `cs_` / `rv_` public, `ho_` / `rh_` held-out (`rh_` labelled held-out since run 150). |
| `group` | `public` or `held-out`; the score keeps them apart. |
| `tier` | `anchor`, `loose`, `nominal` or `tight`. |
| `generator_commit` | The generator's commit (`git rev-parse HEAD` of `--repo`, `+dirty` if tracked files differ), or `--generator-commit`. |
| `checker_commit` | The commit the set pins; `check_layout` is built from it. |
| `checker_build` | `clean` (a clean checkout of `checker_commit`), `tree:<sha>` (fallback) or `command:<program>` (tests). |
| `wall_s` | The generator's wall seconds, from start to exit (set read to layout written). |
| `cpu_s` | The generator's CPU seconds, user plus system, of it and the children it waited for. |
| `dollars` | Dollars as the generator reports them in its sidecar. |
| `checker_calls` | Checker calls as the generator reports them in its sidecar. |
| `valid` | 1 when the layout conforms, the check passes every row of the renamed layout, and the set's own limits hold; else 0. |
| `invalid_because` | Every reason, separated by ` \| `: timeout, sidecar, no layout, each field that differs, checker exit or failing rows, a limit of the set. |
| `failing_rows` | The number of the checker's rows that do not pass (empty when not checked). |
| `failing_row_names` | The first ten of them, as `check item`. |
| `bay_time_s` | The checker's `bay_time_s` (time model, `# bay time`); not a pass condition. |
| `witness_ratio` | `bay_time_s` over the witness's bay time, for a set that has a witness. |
| `check_wall_s` | Wall seconds of the harness's own `check_layout` call, timed around that process alone. |

## The score

`score.py` prints, for `public`, `held-out`, and the public anchors and drawn sets apart:
success rate; PAR-2 wall time (mean over sets, an invalid set counting twice the cap,
2,400 s); total dollars; median bay time of valid layouts. Each has a bootstrap 95 % interval
over sets (10,000 resamples, seeded). The figures are never folded into one number; the
held-out line is the headline.

## The reference machine

The caps were set on a 4-core container with 6,450 MiB of memory (no GPU), where a
two-rack check takes 11 to 27 s, or 83 to 134 s when arms use `one_posture_per_module`
(run 086); 20 min is then 9 to 100 checker calls. Report wall and CPU seconds from such a
machine; sets may run on separate machines of the same size.

## Feasibility of the drawn sets

A drawn set is known feasible only when some layout answers it. `harness.py survey` gives the
lower bound. At run 096 (checker 9748c3b) none of the seven two-rack layouts conforms
to any of the 24 drawn sets, so the known lower bound is 0 of 24 and all 24 are of unknown
feasibility. The nearest misses are the loose sets: `two_flat_racks_1_pin_arm` differs from
each in one or two fields (`base.misalign_m` 0 where it states 0.025, or `margins.clearance_m`
0.010 where it states 0.015). Facts known before drawing (library
`layout-gen`): a set without `kr210_r2700_2` is infeasible today (every set has it); a
clearance above 29.6 mm is infeasible (the grids stop at 25 mm).

## constraint-set/1: the lane-and-rover form (run 133)

The second benchmark, on the form Program 1 builds in since runs 093 and 115: base
`rover_lane`, two 20 ft platforms with a lane between them, and the shared straddle portal of
`interfaces/rover_envelope.json` carrying the tube. `/0` is unchanged and scored as before;
the same harness scores `/1` with `--bench 1`.

```
python3 layout_gen/bench/harness.py run --bench 1 \
    --generator 'python3 layout_gen/bench/witness_gen.py --set {set} --out {out}' \
    --sets anchors --out /tmp/bench1-anchors
python3 layout_gen/bench/score.py /tmp/bench1-anchors/results.csv
python3 layout_gen/bench/survey_1.py --run /tmp/bench1-anchors --out /tmp/survey1
```

`--sets public|anchors|drawn` then name `sets_1/` (`rv_000`-`rv_029`); `--held-out-seed N`
draws `rh_000`-`rh_009` with `draw_1.py`. The checker is pinned at `b9927f6` (main, run 133),
built from a clean checkout as for `/0`: both anchors pass every row there.

### What a set fixes, and why

| Field | `/1` | Why |
|---|---|---|
| `base` | `rover_lane`, platforms 6.058 x 2.438 x 0.370 m | the owner: two 20 ft platforms |
| `base.lane_m`, `lane_lo_m`, `lane_hi_m` | varies: 3.8 (3.775-3.825), 4.0 (3.95-4.05), 4.2 (4.15-4.25) | how the platforms are set down on site; 3.8 m is the portal's least lane (run 105) |
| `base.misalign_m`, `end_frames` | varies: 0 / 25 / 50 mm; taken off / dropped | as `/0` |
| `rover` | const: `portal`, grips 3 and 7, grip 0.3 m, roll lock at 3, and the 13 figures the layout writes at `rover_cell_v2`'s values | the envelope is the owner's (C13) and the checker reads it from its own commit; the cradles at `hold_3`/`hold_7` are the owner's; the rest (times, position errors, member shapes) describe the one shared rover, not a site |
| `margins` | varies: clearance 10-25 mm, joint margin 5-10 deg | as `/0` |
| `platforms` | const: 13,608 kg each in transit, stow 2.896 m | the owner; the checker's transport rows hold both |
| `arms` | varies: models (always `kr210_r2700_2`), `max_arms` 3-8 | the module arm must be a KR 210 (library `layout-gen`) |
| `tube.axis_z_m` | varies: free, 1.60-1.90, 1.45-1.75, 1.75-2.05 m | inside the envelope's 1.40-2.10 m |
| `ports` | varies: tubes in and bays out at +Y or -Y (the lane's ends); modules, rails, pin magazines on any side | the rover drives along Y |
| `times.process_s` | const: the rover cell's process times | as `/0`; the rover's moves are timed by the checker from the envelope's speeds and the layout's paths, so `/1` has no `tube_in_s`, `bay_out_s`, `transfer_s`, `clamp_s` |
| `options` | `staging` and `lane_floor` in every set; the six others of `/0` drawn | a 10.6 m bay on 6.058 m platforms is built in stages, and a KR 20 pin arm stands on the lane floor within 1.12 m of the axis (run 115) |
| `bay.*` | const: 9 modules, 10 rails, 36 pins, pallet of 36 on its long edge | the owner (`kModuleCount`) |
| `checker.bay_time_cap_s` | tight tier: none, 480 s (both witnesses meet it) or 450 s (neither does) | the checker has no time limit |

Tiers (seed 20261203; 2 anchors, 9 loose, 10 nominal, 9 tight; held-out 3/4/3): loose keeps the
witnesses' lane, ports and arms and draws misalign 0/25 mm, clearance 10/15 mm, 4-8 arms;
nominal and tight draw as `/0` does (tight: lanes 4.0/4.2 m, misalign 25/50 mm, clearance
20/25 mm, joint margin 8/10 deg, 3-4 arms, a tube window always). A drawn set equal to an
earlier one is drawn again (the loose grid has 40 points). Left out as known infeasible or
outside the owner's figures: a lane under 3.8 m (run 105), clearance above 29.6 mm (097), a set
without the KR 210, a tube axis outside 1.40-2.10 m (the envelope), another rover or rover
figures (owner), a platform mass limit other than 13,608 kg.

### Anchors

| Set | Witness | Rows | Bay time (time model) |
|---|---|---|---|
| `rv_000` | `rover_cell_v2` (4 arms) | 1,001, 0 fail | 478.1 s |
| `rv_001` | `rover_cell_v2_ma2` (5 arms, a second KR 210) | 1,015, 0 fail | 472.7 s |

`rover_cell_first` and `rover_cell_v1` are not anchors: their rover is the body form of run
088's proposal (lane 1.5 m), not the shared portal, and no `/1` set conforms to them. A full
check of a portal cell here took 307-320 s wall, about 610 CPU-s, 1.2 GB (4 cores).

### What the harness refuses on the rover form (R6, 086's gaming table reviewed)

- **Trusted figures** (086): margins, the lane band and the process times are compared as on
  `/0`; the holder's figures become the rover's, compared figure by figure, and a figure the
  set does not name (an envelope figure, a body-form rover's size) is refused.
- **New: the envelope from elsewhere.** The checker reads `$ROVER_ENVELOPE` before its own
  file; the harness removes it from the checker's environment, so the envelope is the pinned
  commit's.
- **New: short rover paths.** The checker times the rover from its paths, so a path that
  starts with the tube already in the cell (or leaves the bay in it) shortens the bay time and
  the ways rows. The harness requires the tube at `tube_in_path`'s first point (stage 1) wholly
  beyond the platforms' end on the `tubes_in` side, and the bay at `bay_out_path`'s last point
  (last stage) wholly beyond the `bays_out` end (misalignment included); this also ties the
  tubes and bays ports to where the rover goes, so turning those port frames alone is refused.
- **Tool working point** (R8): applies unchanged; the rover layouts' grippers are 1 mm short
  as committed, as on two racks (`witness_gen.py` repairs them).
- **Renaming**: unchanged (`bench_<set id>`).
- **Unheld tube beyond the cell** (122): does not arise; the rover's cradles hold the tube at
  every stage (the form has no per-stage grips) and the set fixes them.
- **Still open** (not closable in the harness without geometry it lacks): stowed things on one
  platform are not checked against each other in transit, now also lane-floor things moved by
  `transit_shift_m` (run 125 placed them by hand; task 131 adds a row); module, rail and pin
  ports remain port frames, as on `/0`.

### Survey of the drawn sets (R4, `survey_1.py` at b9927f6)

Answered as they stand: **2 of 28** (`rv_003`, `rv_005`, loose: both witnesses conform and
pass). The other 7 loose sets need only restated figures (misalign 0 and/or clearance 10 mm);
run 133 checked `rover_cell_v2` restated at misalign 0, at clearance 10 mm, and at both (full check at b9927f6, cups repaired): 1,001 of 1,001 rows pass each time, bay time 478.1 s, so all **9 loose sets are answerable** (2 as they stand, 7 by a generator that only writes the set's figures). Every nominal and tight set (19) is open, 7 to 13 moves from `rover_cell_v2` (restatements
included), each needing 6 to 11 that change the cell.

Moves, ranked by the open sets each blocks (from the nearest witness):

| Move | Sets | Known (runs 093-125 and two-rack evidence) |
|---|---|---|
| joint margin 8 or 10 deg | 17 | rover: none; v2's wait poses had to be moved inside the 5 deg margin (115). Two racks: 3 gap rows fail at 8 deg (097); shown at 8/10 deg with a pallet shift and a KR 210 pin arm (106, 132) |
| rail rack on another side (+X, -X, -Y) | 17 | v2's rack stands beyond platform b's +Y end; only one arm can take rails (one stock, 125). Two racks: rails ±Y and -X shown (113, 132) |
| wider lane (4.0 / 4.2 m) | 16 | only 3.8 m checked with the portal (115); the module arm (x 2.35, platform b) moves 0.1-0.2 m away from the tube, the lane-floor arms do not move |
| clearance 20 / 25 mm | 16 | v2's least distance with the portal at its position-error corners is about 15 mm and the pin carriages pass its legs at 25 mm (115). Two racks: 20-26 mm shown with a 9 x 9 mm nose and +30 mm offsets (097, 106) |
| pin magazines on another side | 16 | v2's pin lane, nests and feeder stand inside the portal on the lane floor, fed from +Y (115); none other tried |
| bays out at +Y | 14 | the lane is open at both ends; reverse the bay-out path and the stage order. Two racks: tubes -Y with bays +Y shown (122); tubes and bays at one end refuted for held layouts (122, transfer rows the rover form does not have) |
| module pallet on another side | 12 | v2: beyond platform b's -Y end; v2_ma2: beyond platform a's -Y end (125); a pallet 0.40 m out stands on the platform (115); moving it means turning it (world-frame retreat) |
| no `order` | 11 | v2 with end frames dropped, no `order` and no `one_posture_per_module` together: 1,001 of 1,001 rows pass, bay time 491.8 s (+13.7 s), and the check takes 34 s instead of 247-320 s (run 133 probe): a restatement |
| no `one_posture_per_module` | 11 | the same probe: a restatement |
| end frames dropped | 10 | the same probe: a restatement |
| no KR 10 (bolt arm) | 10 | two racks: KR 20 bolt arm refuted (envelope -97 mm); KR 210-only cell shown on a riser (106) |
| misalign 50 mm | 9 | rover: platform b moves in the gap rows, lane-floor things do not; not checked |
| three arms | 9 | two racks: one pin arm shown (749.5 s); rover: not tried (131's pin-arm levers are on a branch) |
| misalign 0 (restate) | 6 | v2 restated: 1,001 of 1,001 rows pass, singly and together (run 133 probe) |
| clearance 10 mm (restate) | 6 | v2 restated: 1,001 of 1,001 rows pass, singly and together (run 133 probe) |
| tubes in at -Y | 6 | as bays out at +Y |
| no KR 20 (pin arms) | 5 | KR 10 refuted (8.5 kg on 5), ur10e refuted (hole row 27-280 mm short) on two racks; a KR 210 pin arm is shown there (106, 132) but a KR 20's axis must stand within 1.12 m of the tube's to clear the legs (115) |
| tube axis 1.45-1.75 m | 4 | v2 at 1.85 m; the envelope allows 1.40; not tried |
| bay time cap 450 s | 4 | v2 478.1 s, v2_ma2 472.7 s by the time model; 131's levers and v3 are not on main at b9927f6 |
