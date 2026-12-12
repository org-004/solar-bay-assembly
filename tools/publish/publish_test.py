#!/usr/bin/env python3
"""publish_test (task 450): tools/publish/README.md's inventory names every file and block publish.py's
GENERATORS write, in the same order; publish.py finds the marked blocks of a file written partly by hand and
keeps its hand-written lines when it restores them. Reads no other file of the tree."""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import publish  # noqa: E402

failures = []


def check(ok, what):
    if not ok:
        failures.append(what)


def expand(token):
    m = re.search(r"\{([^{}]*)\}", token)
    if not m:
        return [token]
    return [
        x
        for part in m.group(1).split(",")
        for x in expand(token[: m.start()] + part + token[m.end() :])
    ]


readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
table = readme.split("## The job's generators")[1].split("## Derived files a branch keeps")[0]
rows = [
    line
    for line in table.splitlines()
    if line.startswith("| ") and not line.startswith("| generator")
]
check(
    [r.split("|")[1].strip() for r in rows] == [g.name for g in publish.GENERATORS],
    "the README's generators are GENERATORS, in order",
)
for g, row in zip(publish.GENERATORS, rows):
    named = {
        x for tok in re.findall(r"`([^`]+)`", row.split("|")[2]) for x in expand(tok.split(" (")[0])
    }
    for path in g.files + g.blocks:
        check(path in named, "the README's row %s names %s" % (g.name, path))
    check("CI_" not in row, "the README's row %s has its time on the CI runner" % g.name)

text = (
    "hand line 1\n<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->\nA 1\n<!-- END results -->\n"
    "hand line 2\n<!-- site_figures.py --write: begin run (from docs/site-figures/; do not edit) -->\nB 2\n"
    "<!-- site_figures.py --write: end run -->\n<!-- site_cost output -->\n```\nC 3\n```\n<!-- end -->\nhand line 3\n"
)
b = publish.blocks_of(text)
check(sorted(b.values()) == ["A 1\n", "B 2\n", "```\nC 3\n```\n"], "three blocks found: %r" % b)
check(
    list(publish.blocks_of(text, "pages").values()) == ["A 1\n"],
    "pages owns the results block only",
)
check(
    list(publish.blocks_of(text, "site-figures").values()) == ["B 2\n"],
    "site-figures owns its block only",
)
key = "<!-- site_figures.py --write: begin run (from docs/site-figures/; do not edit) -->"
check(
    publish.splice(text, key, "B 9\n") == text.replace("B 2", "B 9"),
    "splice replaces that block's body only",
)
check(
    publish.owned_blocks("site/README.md") == ["site-cell-window", "site-regions", "site-figures"],
    "site/README.md's owners",
)

# Task 462: an entry of a JSON file whose other entries are the branches' (docs/landing/films.json's films.site).
doc = b'{"films": {"cell": {"seconds": 9.0}, "site": {"seconds": 24.0}}}'
check(publish.entry_of(doc, ("films", "site")) == '{"seconds": 24.0}', "entry_of finds films.site")
check(
    publish.entry_of(doc, ("films", "module")) is None
    and publish.entry_of(None, ("films",)) is None,
    "entry_of: None when there is none",
)
new = publish.with_entry(doc, ("films", "site"), '{"seconds": 30.0}')
check(
    publish.entry_of(new.encode(), ("films", "cell")) == '{"seconds": 9.0}'
    and publish.entry_of(new.encode(), ("films", "site")) == '{"seconds": 30.0}',
    "with_entry replaces that entry only",
)

# Task 453: what a generator reads. Every generator declares its reads and an input to probe; the four the job
# ran on every push are stamped in tools/publish/stamps.json; the audit's matching of paths.
import inputs  # noqa: E402

for g in publish.GENERATORS:
    check(g.reads and g.probe, "%s declares its reads and a probe" % g.name)
    check(
        (g.stale is None) == (g.name in ("versions", "pages", "improvement", "new-part")),
        "%s: stamped in %s or by its own stamp" % (g.name, inputs.STAMPS),
    )
    if g.stale is None:
        check(
            (inputs.STAMPS, ("stamps", g.name)) in g.entries, "%s owns its stamp's entry" % g.name
        )
check(
    inputs.covered("rover_cell/scores/a.json", set(), ["rover_cell/scores/*.json"]),
    "a pattern covers a file",
)
check(
    not inputs.covered(
        "rover_cell/plans/a.json", {"rover_cell/scores/a.json"}, ["rover_cell/scores/*.json"]
    ),
    "an undeclared file is not covered",
)
check(
    inputs.covered("site/", {"site/site_run.py"}, []),
    "a listed directory holding an input is covered",
)
check(
    inputs.covered("site/*.py", {"site/site_run.py"}, []),
    "a git pathspec naming an input is covered",
)
check(
    inputs.git_paths(["git", "-C", "t", "show", "abc:rover_cell/versions.json"])
    == ["rover_cell/versions.json"],
    "git show REV:PATH names PATH",
)
check(
    inputs.git_paths(["git", "log", "--format=%H", "--", "a", "b"]) == ["a", "b"],
    "git log -- PATHS",
)
check(
    inputs.unisolated(["-I", "x.py", "--write"]) == ["x.py", "--write"],
    "the audit runs a -I command without -I",
)

if failures:
    print("\n".join("FAIL: " + f for f in failures))
    sys.exit(1)
print("publish_test: ok")
