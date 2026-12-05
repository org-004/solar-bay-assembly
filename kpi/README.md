# kpi/

The programs' KPIs as code (run 148). The owner reads each program's KPIs on the dashboard as
graphs over time, and a KPI is never typed in by hand: `org` (`org-004/org`, its `kpi.py`, task
147) runs the commands listed here at each commit of `main` that touches a KPI's paths, and
stores what they print. Anyone can check out a commit, run the same command and get the same
numbers.

| File | What |
|---|---|
| `kpis.json` | The manifest: every KPI, its series, its command and the paths that move it. |
| `rover_cell.py` | rover-cell: `s_per_module` (series `mix`, `m8`, `m9`, `bound`) and `failures_per_bay` (`mix`, `m8`, `m9`). |
| `layout_gen.py` | layout-gen: benchmark `/0`'s `public_valid`, `public_par2_s`, `held_out_valid`. |
| `rover_cell_test.py`, `testdata/` | `//kpi:rover_cell_test`: `rover_cell.py` on the current tree and on fixtures, every line against the interface and the manifest. |

## The KPIs

| Program | id | Unit | Better | What |
|---|---|---|---|---|
| rover-cell | `s_per_module` | s | lower | Seconds a module of the chosen version over the owner's mix (2026-12-04): three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (`cycle_s` at 8 + `cycle_s` at 9) / 17 (`mix`); each type's `cycle_s` / modules (`m8`, `m9`); and the lower bound for the mix, (bound at 8 + bound at 9) / 17 (`bound`, dashed), each computed by `rover_cell/bound`'s `cycle_bound` from `rover_cell/bound/<layout>.json`. Replaced `cycle_s` (series `chosen`, `bound`) at task 197. |
| rover-cell | `failures_per_bay` | 1 | lower | Each type's `failures_per_bay` from its scores file (`m8`, `m9`) and their mean over the mix (`mix`); modelled, ranks layouts, predicts nothing. Series `chosen` (the 9-module layout's) before task 197. |
| layout-gen | `public_valid` | of 30 | higher | Public sets of `/0` the constructive generator answers validly (18 at `f6aac53`). |
| layout-gen | `public_par2_s` | s | lower | PAR-2 wall seconds over the public sets (an invalid set counts 2,400 s). |
| layout-gen | `held_out_valid` | of 10 | higher | Held-out sets valid; the seed is the first 8 hex digits of the commit's hash as an integer. |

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
- **layout-gen** runs TREE's own `layout_gen/bench/harness.py` with TREE's
  `layout_gen/rover/generate.py` on the 30 public sets of constraint-set/1 and 10 held-out sets
  (constraint-set/0 was retired on 2026-12-03), then TREE's
  `score.py`; the checker is the one each set pins, built from a clean checkout (needs TREE to
  be a git checkout holding that commit). One run on /0 took 3,782 s at `f6aac53` on 4 cores
  (`timeout_s` 14,400); it is kept under
  `$KPI_CACHE` (default `~/.cache/kpi/layout_gen/<commit>-public/`), so the three layout-gen
  KPIs, which `org` runs one after another in one job, share it. The valid counts repeat for a
  commit; PAR-2 is wall time and moves between runs and machines.
  `--sets anchors` is a quick trial (6 sets, no held-out sets; its notes say it is not the KPI).

## Running a command by hand

From the root of a checkout of the newest `main`, with TREE a checkout of the commit to measure:

```
git worktree add --detach /tmp/tree 5c2f372
python3 kpi/rover_cell.py /tmp/tree                 # every rover-cell KPI
python3 kpi/rover_cell.py --kpi s_per_module /tmp/tree   # as kpis.json runs it
python3 kpi/layout_gen.py --sets anchors .          # a trial; without --sets, the full run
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
