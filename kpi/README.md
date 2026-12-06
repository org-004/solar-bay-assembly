# kpi/

The programs' KPIs as code (run 148). The owner reads each program's KPIs on the dashboard as
graphs over time, and a KPI is never typed in by hand: `org` (`org-004/org`, its `kpi.py`, task
147) runs the commands listed here at each commit of `main` that touches a KPI's paths, and
stores what they print. Anyone can check out a commit, run the same command and get the same
numbers.

| File | What |
|---|---|
| `kpis.json` | The manifest: every KPI, its series, its command and the paths that move it. |
| `rover_cell.py` | rover-cell: `s_per_module` (series `mix`, `m8`, `m9`, `bound`), `failures_per_bay` (`mix`, `m8`, `m9`), the P1 `assumed_s` (`m9`, `m8`) and the P1 `torque_ratio` (`m9`, `m8`). |
| `rover_cell_test.py`, `testdata/` | `//kpi:rover_cell_test`: `rover_cell.py` on the current tree and on fixtures, every line against the interface and the manifest. |
| `field_placement.py` | field-placement (task 200): `placed_s` (series `mix`, `m8`, `m9`) simulated at TREE by `placement_sweep --mix`, and `placed_ok` (`mix`, `m8`, `m9`) from the committed sweep record. |
| `field_placement_test.py` | `//kpi:field_placement_test`: `field_placement.py` on the current tree (both bays placed, about 30 s) and on the fixtures `testdata/fp_record` and `testdata/none`. |

## The KPIs

| Program | id | Unit | Better | What |
|---|---|---|---|---|
| rover-cell | `s_per_module` | s | lower | Seconds a module of the chosen version over the owner's mix (2026-12-04): three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (`cycle_s` at 8 + `cycle_s` at 9) / 17 (`mix`); each type's `cycle_s` / modules (`m8`, `m9`); and the lower bound for the mix, (bound at 8 + bound at 9) / 17 (`bound`, dashed), each computed by `rover_cell/bound`'s `cycle_bound` from `rover_cell/bound/<layout>.json`. Replaced `cycle_s` (series `chosen`, `bound`) at task 197. |
| rover-cell | `failures_per_bay` | 1 | lower | Each type's `failures_per_bay` from its scores file (`m8`, `m9`) and their mean over the mix (`mix`); modelled, ranks layouts, predicts nothing. Series `chosen` (the 9-module layout's) before task 197. |
| rover-cell | `assumed_s` | s | lower | P1 (task 205): seconds of bay 0's critical path that rest on a process time with no source but our estimate, each type's `process.critical_assumed_s` from its scores file (`m9`, `m8`; `layout/scorecard.md`, "Process seconds"). Read from the files, no build: under a second. 207.09 and 190.04 s on v35 (213.07 and 196.04 on v34). |
| rover-cell | `torque_ratio` | 1 | lower | P1 (task 199), beside `s_per_module`: each type's scorecard gate `motor_torque_ratio`, the worst demand of torque over a joint motor's limit by inverse dynamics over every gated arm, joint and segment of the committed plan (`m9`, `m8`; `layout/scorecard.md`, "The motor torque gate"). A chosen version holds at most 1.0. Read from the files: under a second. 0.9000 and 0.8999 on v39 (KR 210s only); 0.8597 and 0.8598 on v40, the correction (task 223): every arm gated, the least margin pin_arm_a j2 against 0.87. |
| field-placement | `placed_s` | s | lower | Seconds per bay placed, from the rover stopped in the aisle (the entry driven in the scene since task 215; replayed as 5.60 s before) to its release of the bay, for bays of 8 (`m8`) and 9 modules (`m9`) placed by one controller on the baseline draw at 300 kN/m, and their mean (`mix`); the notes give the seconds without the entry, the worse type and (s8 + s9) / 17. Simulated at the commit by `bazel run //field_placement:placement_sweep -- --mix` (build about 15 s from the shared cache, both placements about 30 s). A commit before task 200 is measured with `--baseline` and `--baseline --bay 8`. 12.156 s at task 200 (11.746 and 12.567) with the entry replayed; task 215 drives it. |
| field-placement | `placed_ok` | 1 | higher | Each type's share of 100 sampled draws placed within every gate and every limit (`m8`, `m9`) and their mean (`mix`), read from `field_placement/records/mix_sweep.txt` (`placement_sweep --mix --sweep 100`; `//field_placement:mix_sweep_weekly_test` holds it equal to a fresh run). |

- **The chosen version** is the newest version of direction `rover-cell` with status `chosen` in
  `rover_cell/versions.json` (as `ChosenLayout` reads it). Its `layout` and `scores` are its bay
  of 9 modules; its `m8` (task 197) names the 8-module twin's layout, plan and scores. A version
  without `m8` (every one before task 197) prints `m9` alone: no `mix` and no `bound`. A commit with none (before v27, e.g.
  `4109cd5`, where v26 is a candidate) prints nothing.
- **The bound**: the bound files hold the bound's inputs, not its value, so `rover_cell.py`
  builds `//rover_cell/bound:cycle_bound` in TREE with Bazel and reads its `bound_s` line
  (about 20 s with the shared build cache, 2 s warm; the note says it was computed). A file
  with a top-level `bound_s` would be read as it stands. The bound is the commit's own: at
  `5c2f372` v3's is 255.439 s, at `9978bf4` and later 267.242 s (run 138 chained each module's
  holes).

## Running a command by hand

From the root of a checkout of the newest `main`, with TREE a checkout of the commit to measure:

```
git worktree add --detach /tmp/tree 5c2f372
python3 kpi/rover_cell.py /tmp/tree                 # every rover-cell KPI
python3 kpi/rover_cell.py --kpi s_per_module /tmp/tree   # as kpis.json runs it
bazel test --config=opt --config=agent //kpi:rover_cell_test
```

## The interface (`org` builds against exactly this)

- `kpi/kpis.json` at the repository's root: `{"kpis": [ ... ]}`, each entry with `program`,
  `id` (unique within its program), `name`, `unit`, `better` (`lower` or `higher`), `tier`
  (`P0`, `P1` or `P2`), `description` (what is measured and how, for the owner, a few
  sentences), `series` (a list of `{"id", "name"}`, optionally `"dashed": true`), `command` (an
  argv list), `paths` (repository paths or fnmatch patterns; a commit that touches none of
  them leaves the KPI unchanged; a change to `kpi/kpis.json` makes every KPI due) and
  `timeout_s` (over 900 s makes a KPI long: `org` measures only the newest commit due).
- `org` checks out the commit to measure into a directory TREE and runs `command + [TREE]` with
  the working directory at a checkout of the newest `main` (so the newest scripts measure old
  commits too), in a container made from the engineers' template, with no network guaranteed
  and no secrets. It runs each KPI's command on its own, so a command serves one KPI
  (`--kpi ID` here) or shares work through a cache.
- The command prints one JSON object per line on stdout, `{"kpi": id, "series": id, "value":
  number}` and optionally `"note"` (under 120 characters). Nothing printed for a KPI means
  that TREE has no value for it. Exit 0, also when there is nothing to print; non-zero only
  when it failed. The same TREE gives the same lines: keep times and paths out of the notes.
  Progress and logs go to stderr.

## Adding a KPI

Write the command here (standard-library Python reading TREE, or a script that runs the
program's own tools on TREE), add its entry to `kpis.json` with the paths that move it, give
it a test in the suite that checks its lines against the manifest (as `rover_cell_test.py`),
and quote its output at a few commits in the run's report.
