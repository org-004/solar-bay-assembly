# 0026 Each program has a top-level directory that is a package of its own, beside a shared interfaces/; src/ stays one package

Status: accepted
Date: 2026-12-03
Decided by: the owner (2026-12-02: one repository, a directory per program, a shared
`interfaces/`), carried out by spec 090

**Context.** Three research programs now work in this one repository side by side: the
rover cell, the layout generator and tube placement in the field. ADR 0018 keeps every
target in one `BUILD.bazel` and every rule in `tools/architecture/deps.json`, so that
any two changes of two programs meet in the same files, and `AGENTS.md` divided the
work by sections of that one file. ADR 0018's reasons were about moving what exists:
463 include lines, 44 labels in documents and CI, and the stand-in cell's frozen files.
None of them holds for code that does not exist yet. The owner decided on 2026-12-02:
one repository (so that shared figures have one home), a directory per program, and a
shared `interfaces/` that changes only through the owner.

**Decision.** This record amends ADR 0018; the rest of 0018 holds.
- `rover_cell/`, `layout_gen/` and `field_placement/` are top-level directories, one per
  program, and `interfaces/` holds what the programs agree on, first of all
  `interfaces/rover_envelope.json`. Each has a `README.md` saying what belongs there and
  a `BUILD.bazel` of its own: each is a Bazel package, labels `//rover_cell:x` and so on.
  A program's new code goes into its directory, with its tests beside it as `*_test.cc`.
- Who may use what is data in `tools/architecture/deps.json`: a group per directory and
  the list `packages`. A program's directory may use `interfaces/` and the groups of
  `src/` its group allows, never another program's directory; `interfaces/` uses
  nothing of a program and nothing of `src/`; `src/` and `tests/` use nothing of a
  program's directory. `tools/architecture/deps.py` reads the new build files and
  holds the direction for includes (rule b) and now for Bazel deps as well (rule j);
  `tools/architecture/deps_test.py`, step 4 of `tools/architecture/ci.sh`, shows that
  a wrong include or dep is refused.
- Bazel's `visibility` holds the same direction by itself: the top package is visible
  to the programs' packages only, a program's package only to itself, `//interfaces`
  to every package.
- `src/` and `tests/` stay one package in the top `BUILD.bazel`, flat, with every label
  and include path as it was (ADR 0018 for what exists, ADR 0020 for the stand-in's
  files). The code there carries over to the rover cell and is used by the others.
- A change under `interfaces/` goes through the owner (`interfaces/README.md`).
- The compiler's flags of `.bazelrc` for the repository's own files (ADR 0014) cover
  the new directories as they cover `src/` and `tests/`.

**Alternatives.**
- A repository per program. Lost: the owner chose one, so that shared figures have one
  home and a change of `interfaces/` is one commit.
- Splitting `src/` into packages now. Lost: it moves every label and include line of
  what exists, outside the reach of one task's test net (P2), and still meets the
  stand-in cell's frozen files (ADR 0020).
- Program directories as groups of the one top package. Lost: every program would
  still edit the top `BUILD.bazel`, which is what this record removes.

**Consequences.** Engineers of different programs land without touching each other's
files: a program's build file, code, tests and `README.md` are its own. A new rule in
`deps.json` and the figures of `docs/architecture/baseline.txt` are still shared files.
The repository now has two conventions, the flat `src/` and the packages; a program's
code that the others come to need moves to `interfaces/` through the owner, or, for
code of `src/`, stays there until `src/` is split. `deps.py` reads every build file
under the directories of `packages`, so a new program is one group and one entry there.

**Check.** `tools/architecture/ci.sh` prints `ci.sh: ok` (step 1 runs `deps.py`, step 4
the refusals). `bazel test --config=opt //...` runs a test under each of `//rover_cell`,
`//layout_gen`, `//field_placement` and `//interfaces`. `git ls-files '*BUILD.bazel'`
prints `BUILD.bazel`, the two files under `bazel/`, and one in each of the four
directories.

**Migration.** None: the directories are new and nothing of `src/` or `tests/` moves.
