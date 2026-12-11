# kpi/

The programs' KPIs as code (run 148). The owner reads each program's KPIs on the dashboard as
graphs over time, and a KPI is never typed in by hand: `org` (`org-004/org`, its `kpi.py`, task
147) runs the commands listed here at each commit of `main` that touches a KPI's paths, and
stores what they print. Anyone can check out a commit, run the same command and get the same
numbers.

| File | What |
|---|---|
| `kpis.json` | The manifest: every KPI, its series, its command and the paths that move it. |
| `rover_cell.py` | rover-cell: `s_per_module`, the P1 `assumed_s` and the P1 `torque_ratio`, the P0 `faults_per_1000` and the P1 `assumed_spreads`, each one number (series `mix`). |
| `rover_cell_test.py`, `testdata/` | `//kpi:rover_cell_test`: `rover_cell.py` on the current tree and on fixtures, every line against the interface and the manifest. |
| `field_placement.py` | field-placement (task 200): `placed_s` simulated at TREE by `placement_sweep --mix`, and `placed_ok` from the committed sweep record, each one number (series `mix`). |
| `field_placement_test.py` | `//kpi:field_placement_test`: `field_placement.py` on the current tree (both bays placed, about 30 s) and on the fixtures `testdata/fp_record` and `testdata/none`. |
| `site.py` | site (task 333): `modules_per_day`, one number (series `reference`), simulated at TREE by TREE's own site model (`site/site_run.py --figure`). |
| `site_test.py` | `//kpi:site_test`: `site.py` on the current tree (about 40 s) and on a tree without a site model. |

## The KPIs

| Program | id | Unit | Better | What |
|---|---|---|---|---|
| rover-cell | `s_per_module` | s | lower | Seconds a module of the chosen version: all the seconds over all the modules of the test set, three bays back to back of each bay size the design must build (today 8 and 9 modules: (`cycle_s` at 8 + `cycle_s` at 9) / 17). Replaced `cycle_s` at task 197; its per-size series and its dashed bound were dropped on 2026-12-07 (the bound stays in the scorecard, mix measure `s_per_module_bound`). |
| rover-cell | `assumed_s` | s | lower | P1 (task 205): seconds of bay 0's critical path that rest on a process time with no source but our estimate (`process.critical_assumed_s`; `layout/scorecard.md`, "Process seconds"), a module as `s_per_module` counts it: their sum over the sizes over the sum of the modules. Read from the files, no build. Seconds a bay per size before 2026-12-07. |
| rover-cell | `torque_ratio` | % | lower | P1 (task 199): the scorecard gate `motor_torque_ratio`, the worst demand of torque over a joint motor's limit by inverse dynamics over every gated arm, joint and segment of the committed plans, the worst over the sizes (`layout/scorecard.md`, "The motor torque gate"). A chosen version holds at most its limit. Read from the files. |
| rover-cell | `faults_per_1000` | faults | lower | P0 since 2026-12-09 (task 410): the committed fault count of the chosen version's layout, `rover_cell/faults/<layout>.json` (`physics/fault_count.h`; `layout/scorecard.md`, "Faults per 1,000 modules"): both bay types run in physics with the world disturbed, faults over the modules run times 1,000, the modules and the line-stopping faults in the note ("fewer than 3 in N" when there are none). Nothing when the record was counted on another layout file, with zero, scaled or fixed spreads. Read from the files; the count itself is not run. |
| rover-cell | `assumed_spreads` | rows | lower | P1 (task 410): the same record's drawn disturbance rows whose basis is ours; the note lists what physics leaves out. |
| field-placement | `placed_s` | s | lower | Seconds per bay placed, from the rover stopped in the aisle (the entry driven in the scene since task 215) to its release of the bay, the mean over one bay of each size the controller must place (today 8 and 9 modules), one controller on the baseline draw at 300 kN/m; the note gives it without the entry. A size that fails leaves no value. Simulated at the commit by `bazel run //field_placement:placement_sweep -- --mix` (build about 15 s from the shared cache, the placements about 130 s). A commit before task 200 is measured with `--baseline` and `--baseline --bay 8`. |
| field-placement | `placed_ok` | % | higher | The share of all the sampled draws of every size placed within every gate and every limit, read from `field_placement/records/mix_sweep.txt` (`placement_sweep --mix --sweep 100`; `//field_placement:mix_sweep_weekly_test` holds it equal to a fresh run). |
| site | `modules_per_day` | modules | higher | Modules placed a day by one working system (the cell and a fleet of 10 rovers) building the whole reference site (`site/reference_site.json`, 194,480 modules, 120.6 MWdc), averaged over the build: the modules the system's rovers set over the site's working days (every bay since task 525, each row built out from its drive, a placement the rover fails finished by a person and counted; from task 339 to 525 each row's first bay, set by a row-end crew, was not counted), the cell's moves, waits for rovers and parts and faults included. The reference case: fleet 10, the envelope's field speed, the site's working uptime and hours a day, the cell moved by the best rule (the zone width, plain or with its moves timed to the daily stop, that builds the site soonest). Simulated at the commit by its own `site/site_run.py --figure` (standard library, about 30 s); a commit before task 333 has no value. Details, record and assumptions: `site/README.md`. |

- **One number a KPI** (the owner, 2026-12-07). Building and placing every bay size is a
  requirement of the design, not a figure: a KPI is computed over the whole test set, and a
  design that lacks a size has no value. The sizes are `TEST_SET` in `rover_cell.py` and
  `SIZES` in `field_placement.py`.
- **The chosen version** is the newest version of direction `rover-cell` with status `chosen` in
  `rover_cell/versions.json` (as `ChosenLayout` reads it). Its `layout` and `scores` are its bay
  of 9 modules; its `m8` (task 197) names the 8-module twin's layout, plan and scores. A version
  without `m8` (every one before task 197) has no value. A commit with none (before v27, e.g.
  `4109cd5`, where v26 is a candidate) prints nothing.

## Running a command by hand

From the root of a checkout of the newest `main`, with TREE a checkout of the commit to measure:

```
git worktree add --detach /tmp/tree 5c2f372
python3 kpi/rover_cell.py /tmp/tree                 # every rover-cell KPI
python3 kpi/rover_cell.py --kpi s_per_module /tmp/tree   # as kpis.json runs it
python3 kpi/rover_cell_test.py               # or bazel test //kpi:rover_cell_test
```

## The interface (`org` builds against exactly this)

- `kpi/kpis.json` at the repository's root: `{"kpis": [ ... ]}`, each entry with `program`,
  `id` (unique within its program), `name`, `unit` (`%` for a share: the command prints a fraction from 0 to 1 and the dashboard shows it as a percentage), `better` (`lower` or `higher`), `tier`
  (`P0`, `P1` or `P2`), `description` (what the number means and which way is better, for a reader
  outside the code: plain words, no file, identifier, formula, task or run; the details go in
  this README; `//kpi:rover_cell_test` checks it, and that `name` is short), `series` (a list of `{"id", "name"}`, optionally `"dashed": true`), `command` (an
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
