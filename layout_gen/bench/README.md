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
| `set` | Set id: `cs_` public, `ho_` held-out. |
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
