# 0027 Before landing, one command checks what the change can affect; clang-tidy is on again over the units a change reaches

Status: accepted
Date: 2026-12-03
Decided by: spec 091, carrying out the migration of ADR 0025 (the owner's of 2026-12-02)

**Context.** An engineer waited for the full suite (10 to 20 minutes) before landing,
and for `clang-tidy` over every unit (about 18 minutes) until ADR 0025 switched it off
"until it is incremental". Bazel already skips a test none of whose inputs changed when
its cache is warm, but a cold container builds what the suite needs first, and nothing
said which tests a change could reach or ran `clang-tidy` on the change alone. `src/`
and `tests/` are one Bazel package, yet its 129 targets are fine-grained: a change to
one `.cc` reaches 1 to 20 of the 65 tests, a header that 106 units include 47.

**Decision.**
- `tools/check.sh` is what an engineer runs before landing. Against `origin/main` (or
  `--base REV`) it takes every changed file (committed, staged, unstaged, untracked)
  and asks Bazel's graph which targets it reaches,
  `bazel query "rdeps(//..., <changed files>)"` (`tools/architecture/affected.py`): a
  file no rule lists reaches nothing; a changed `BUILD.bazel` reaches the rules whose
  call the diff touches (the whole package when the line is not one rule's call); a
  `.bzl` the packages that load it; `MODULE.bazel`, its lock, `.bazelrc` and
  `.bazelversion` everything. It builds those targets and runs their tests, then runs
  `tools/architecture/ci.sh --base REV`. It prints each file with what it reaches, the
  tests and the units, before it runs them. `--all` runs `bazel test //...` and
  `ci.sh --all`.
- `clang-tidy` is on by default again, as step 2 of `ci.sh`, over the units the change
  reaches: each changed `.cc`, and each `.cc` that includes a changed header, directly
  or not (the `#include` lines `deps.py` reads). A change to `.clang-tidy` reaches every
  unit. A changed file's places per check may not exceed what
  `docs/architecture/tidy_places.txt` records for it (written by the full pass,
  `tidy.sh --places`); a check under `WarningsAsErrors` fails as before. `ci.sh --all`
  (or `--tidy`) runs every unit against the `T` lines; `--no-tidy` or `TIDY=0` skips it.
- The scope of `clang-tidy` is `src/`, `tests/` and the package directories of
  `deps.json` (ADR 0026), so that a program's code is read as well.
- When the affected set cannot be computed (a shallow clone, no base revision, a failing
  `bazel query`) the command fails and says to use `--all`.

**Alternatives.** A list of which tests belong to which sources: it rots, Bazel's graph
is exact. Results kept per file in the build cache through a `clang-tidy` aspect: it
adds a module to `MODULE.bazel` while `bazel mod deps` is broken (ADR 0015). Leaving
`clang-tidy` off: the owner asked for it back in this form. Splitting `src/` into
packages first: not needed for the selection, whose unit is the target, not the
package.

**Consequences.** Measured on one 4-core container (spec 091's report): a change to a
document runs no test and no `clang-tidy`, about 15 s warm; one leaf `.cc` runs one test
and one unit; `src/mj_handles.h` runs 47 tests and 106 units, close to `--all`. A
finding of an analyzer check in an unchanged header that only a changed caller exposes
is not seen until a full pass; `--all` and CI on `main` catch it. Where a refactoring
moves places from one file to another, `tidy_places.txt` is updated in the same
commit, from `tidy.sh --prepare --places`; the `T` totals may still not grow.

**CI.** CI's file (`.github/workflows/ci.yml`) could not be changed by the run that wrote
this record (its token may not edit workflows); until it is, the `architecture` job,
whose runner has no `clang-tidy`, reports step 2 as skipped. The change: in that job,
check out with `fetch-depth: 0`, `sudo apt-get install -y clang-tidy-18`, and run
`tools/architecture/ci.sh --base "$BASE"`, with `BASE` the pull request's
`origin/${{ github.base_ref }}` or, on a push, `${{ github.event.before }}` (`--all`
when that is all zeros). The test jobs need no change: each part's disk cache already
reruns only the tests whose inputs changed, by the same graph.

**Check.** `tools/check.sh` with one document changed prints
`tests: 0 of 65 can be affected` and `clang-tidy: no unit to read`, and
`check.sh: ok`; `tools/architecture/ci.sh` prints `ci.sh: ok`; `grep "^T"
docs/architecture/baseline.txt` is the `T` lines of the last full `tidy.sh`.

**Migration.** None beyond CI's file above.
