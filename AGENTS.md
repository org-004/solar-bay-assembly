# Working in this repository

For every agent that builds or edits here. The task says what to deliver; this file says how
to work. Tell a subagent you brief to read it first.

The org's active development here is paused. The repository is maintained by hand: a testbed
for code-quality gates, held to a high standard, and the source of the landing page's films.
`main` still moves by itself, because the Publish workflow commits after every push. Faults and
Scores run only by hand (`gh workflow run Scores`, then `gh workflow run Faults`): until then a
stale fault record or score card is named by the tests and KPI notes, not failed.

## Build and test

- `bazel test //...` builds and tests everything; builds are optimized by default.
- While iterating, test the package you change: `bazel test //layout/...`.
- Beside other agents on one machine, add `--config=agent` (three cores, three jobs).
- In a slot, every `bazel build`/`test` gets the slot's memory budget (`tools/bazel`, run by
  Bazelisk; the limit less 2,048 MiB): nothing to add. CI and a machine with no limit are unchanged.
- One Bazel command at a time per checkout; a git worktree has a lock of its own.
- One heavy process at a time per container: `plan_layout`, `check_layout` and `run_physics`
  started by hand wait, with a line on stderr naming what they wait for, while another one or a
  `tools/bazel` build, test or run is going, and a build or test waits for them (`core/heavy_lock.h`;
  `query`, `info` and the like do not wait). `SBA_HEAVY_PARALLEL=1` skips it where two at once are
  known to fit.
- Two tiers of tests (task 451). `tools/check.sh` runs the fast tier: every test of size `small`
  or `medium`. `tools/check.sh --slow` adds the slow tier: the tests of size `large` or
  `enormous` (`bazel query 'attr(size, "large|enormous", tests(//...))'`), which replay, score
  or simulate committed plans and take minutes each, and the weekly replay after a verifier
  change. Run `--slow` when your change is about a slow test or can move a plan, a score or a
  physics record. `main` is checked fully after landing: CI's push run runs every test and,
  when red, names the failed tests and the commits since the last green run. A new test that
  takes over a minute in a slot is `size = "large"`.
- Before landing: `tools/check.sh` (`-- --config=agent` beside others). It runs the fast tier,
  clang-tidy over what you changed, the README links, the format (`python3 tools/format.py`
  rewrites what it names) and the generated pages, and ends with
  `check.sh: ok`. The steps that need no Bazel build run first: a stale record or page prints
  `check.sh: failed: <steps> (before Bazel; ...)` within about two minutes, while the tests
  still run. After a fix, `tools/check.sh --failed` (with the same `-- options`) reruns only
  the steps the last call failed, as the failure lines say; it does not end `check.sh: ok`,
  and a landing still needs a full `tools/check.sh` ending `check.sh: ok`.
- **Derived files are the publish job's** (task 450, `tools/publish/README.md`): the README's
  results, the progress pages and charts, the improvement and new-part pages, the site models'
  outputs, stamps and README blocks. Never regenerate or commit them on a branch: after a change
  lands, `.github/workflows/publish.yml` rewrites what moved and commits it as
  `Publish: <what> at <sha>`. A branch changes sources and adds its own new files (a version's
  card, GIF or records). `tools/check.sh` fails a branch that changes a derived file and prints
  the command that puts `origin/main`'s back: `python3 tools/publish/publish.py restore`.
  Each generator reruns only when what it declares it reads moved (task 453): a generator that
  starts reading a new file fails `check.sh` until `GENERATORS` (`tools/publish/publish.py`)
  declares it (`python3 tools/publish/publish.py audit` checks every one).
- **A gate's limit is a rule, not a card's** (task 453): the limits of `check_rows_failed`, the
  transit mass gates and `s_per_module` are `layout/gate_rules.json` with
  `//layout:gate_rules_test`; a change of one rewrites no card under `rover_cell/scores/`.
- Read a failing test's output in the terminal, not under Bazel's output directories.

## Where things go

The tree is the map. Each directory is a Bazel package with its tests beside the code
(`foo_test.cc` next to `foo.cc`), and each header opens with a comment that says what it is.
A package's `visibility` names who may use it. A visibility error marks a design boundary:
widen it only when the new dependency is the right one.

- `rover_cell/` and `field_placement/` belong to one program each. A program's
  new code goes in its own directory.
- `interfaces/` holds what the programs share. It changes only through the owner.
- A layout is data: `rover_cell/layouts/<name>.json`, with its plan, scorecard and version
  beside it under `rover_cell/`.

## Rules that are not checks

- **What "correct" means is the owner's.** Do not loosen a tolerance, a bound or a test, or
  drop planned work, to make something pass. Leave it failing and say what you found.
- **A figure comes from a run** at that commit, never from another agent's summary.
- **The same result on every machine.** Random draws come from `core/portable_random.h`.
  A test bounds counts, never wall-clock time.
- **A new layout is a new file, registered as a candidate** with `tools/evolution/add.sh`
  (task 452): it adds `rover_cell/versions/<layout>.json` and its recording, nothing another branch
  edits. A branch cannot know a version's number: name it by its layout; `vNN` is given on `main`
  by the publish job, in landing order. Making it chosen is `tools/evolution/promote.sh <layout>`,
  run by the manager or a small task after the candidate has landed and been read: it checks every
  gate of a chosen version and commits the status flip alone. A registered version never changes.
- **The public page's look is the owner's** (C18, the owner, 2026-12-10; task 495): its figures
  follow `main`; its films, posters, pictures, animations, layout and styling (`docs/landing/`'s
  films, `tools/landing/`'s template, `style.css`, `drawing.py`, fonts and icons) change only on
  the owner's word. Never record, swap or restyle them in a task or a job. An approved change is
  recorded with the owner's words (`OWNER_WORDS=... tools/video/landing_films.sh`, or
  `tools/landing/approved.py record`); `//tools/landing:approved_test` fails any other.
- **Structure over prose.** A constraint becomes a test or a check first. Failing that, it
  becomes structure: a package, visibility or an API. A line in this file is the last
  resort. Do not write documents that restate the code.
- **Commits:** `Area: what changed`, then bullets in plain, complete sentences. No
  attribution line.

Units are metres, radians and simulated seconds. Frames are defined in `layout/layout.h`.
