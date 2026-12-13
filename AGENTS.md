# Working in this repository

For every agent that builds or edits here. The task says what to deliver; this file says how
to work. Tell a subagent you brief to read it first.

The org's active development here is paused. The repository is maintained by hand: a testbed
for code-quality gates, held to a high standard, and the source of the landing page's films.
`main` still moves by itself, because the Publish workflow commits after every push. Faults and
Scores run only by hand (`gh workflow run Scores`, then `gh workflow run Faults`), so a fault
record or score card can be stale; the tests name a stale one and do not fail on it.

## Build and test

- `bazel test //...` builds and tests everything. While iterating, test the package you
  change: `bazel test //layout/...`.
- Before landing: `tools/check.sh`, ending in `check.sh: ok`. A failed step prints how to fix
  it. `tools/check.sh --failed` reruns only the failed steps while you iterate; it does not
  replace the full run.
- `tools/check.sh` runs the tests of size `small` and `medium`. Add `--slow` for the `large`
  and `enormous` ones when your change is about one of them or can move a plan, a score or a
  physics record. CI runs every test on `main` after landing.
- A new test is `small`. One that takes over a minute is `large`.
- Derived files are the publish job's (`tools/publish/README.md` lists them). Never regenerate
  or commit one on a branch.

## Where things go

The tree is the map. Each directory is a Bazel package with its tests beside the code
(`foo_test.cc` next to `foo.cc`). A package's `visibility` names who may use it. A visibility
error marks a design boundary: widen it only when the new dependency is the right one.

- `rover_cell/` and `field_placement/` belong to one program each. A program's
  new code goes in its own directory.
- `interfaces/` holds what the programs share. It changes only through the owner.
- A layout is data: `rover_cell/layouts/<name>.json`, with its plan, scorecard and version
  beside it under `rover_cell/`.
- A gate's limit is a rule in `layout/gate_rules.json`, not a field of a score card.

## Rules that are not checks

- **What "correct" means is the owner's.** Do not loosen a tolerance, a bound or a test, or
  drop planned work, to make something pass. Leave it failing and say what you found.
- **A figure comes from a run** at that commit, never from another agent's summary.
- **A new layout is a new file,** registered as a candidate with `tools/evolution/add.sh` and
  named by its layout: `main` gives it its `vNN`. A registered version never changes.
  Promoting one (`tools/evolution/promote.sh`) is a separate change after the candidate has
  landed and been read.
- **The public page's look is the owner's.** Its figures follow `main`. Its films, pictures,
  layout and styling (`docs/landing/`, `tools/landing/`) change only on the owner's word,
  recorded with the change. Never record, swap or restyle them in a task or a job.
- **Structure over prose.** A constraint becomes a test or a check first. Failing that, it
  becomes structure: a package, visibility or an API. A line in this file is the last
  resort. Do not write documents that restate the code.
- **Commits:** `Area: what changed`, then bullets in plain, complete sentences. No
  attribution line.

Units are metres, radians and simulated seconds. Frames are defined in `layout/layout.h`.
