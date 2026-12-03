# 0025 clang-tidy is run on request, not before every landing or in CI, until it is incremental

Status: superseded by 0027
Date: 2026-12-02
Decided by: the owner ("can we remove the clang-tidy test and re-enable it when it's
more time-efficient?"; "Reintroducing it can be part of program 4's initial work.")

**Context.** ADR 0015 made `tools/architecture/tidy.sh` a step of
`tools/architecture/ci.sh`, run by every agent before it hands work over and by CI's
`architecture` job. It reads every unit of `src/` and `tests/` on every run, whatever
changed: 502 s at three jobs when 0015 was written, and about 18 minutes of a 40-minute
landing by 2026-11-28, on runs that average about 1.3 hours. When `main` moves under a
run, the engineer rebases and pays the whole step again; one such rebase cost a second
suite and `ci.sh`, about 35 minutes. The step's cost falls on every run of every
direction, and more directions are about to land in this repository side by side.

**Decision.** `tools/architecture/ci.sh` skips its second step and prints
`== 2: skipped`. `tools/architecture/ci.sh --tidy` (or `TIDY=1`) runs it as before. CI's
`architecture` job runs `ci.sh` without `--tidy` and no longer installs `clang-tidy`.
Nothing else of ADR 0015 changes: `.clang-tidy`, `tidy.sh`, the `T` lines of
`docs/architecture/baseline.txt` and the sanitizers' configurations stay, and
`measure.sh --check` still holds the `P9.held` guard on the enabled checks. This record
supersedes only the sentence of 0015's Consequences that the run is made before handing
work over; 0015 stays accepted.

**Alternatives.** Keep the step and shard it: lost for now, because it still reads every
unit on every landing. Run it in CI only: lost, because a finding would then arrive
after the engineer's run has ended, as a red `main` that needs a run of its own. Delete
the tool: lost, because the checks and the baseline are what the incremental form will
reuse.

**Consequences.** A landing no longer pays about 9 to 18 minutes for static analysis,
and a rebase costs that much less. While the step is off, a new defect of a check under
`WarningsAsErrors`, or a count above a `T` line, is not caught at landing: the `T` lines
may be stale when the step returns, and the first full run then says by how much. The
compiler's `-Werror=` flags (ADR 0014) and `warnings.sh --check` are unchanged.

**Check.** `tools/architecture/ci.sh` prints `== 2: skipped (clang-tidy is off by
default, ADR 0025; ci.sh --tidy runs it)` and needs neither Bazel nor `clang-tidy`;
`grep -c "clang-tidy-18" .github/workflows/ci.yml` prints 1 (the comment that says how
to bring it back).

**Migration.** Bringing the step back is initial work of the platform program (the
organization's Program 4): make it pay only for what a change touches (for example
per-file results kept in the build cache, or the units a diff reaches), run one full
`tidy.sh`, put the `T` lines right, then make `--tidy` the default again in `ci.sh` and
in CI with a record that supersedes this one.
