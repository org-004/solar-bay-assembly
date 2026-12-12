#!/usr/bin/env python3
"""The files derived from the whole tree, written after a change lands by the publish job (task 450).

    python3 tools/publish/publish.py run [--force]   # the job (.github/workflows/publish.yml): rerun every stale
                                                     # generator in this checkout, then their checks; prints
                                                     # "publish: changed: <names>" (or "nothing")
    python3 tools/publish/publish.py check [--all]   # tools/check.sh's step "derived" on a branch
    python3 tools/publish/publish.py restore         # put origin/main's derived files and blocks back
    python3 tools/publish/publish.py list            # every path (and block) the job owns
    python3 tools/publish/publish.py audit [NAME ...] # task 453: run each generator under the audit hook, hold
                                                     # what it read to what it declares, edit its probe

GENERATORS is the inventory in code; tools/publish/README.md is the same inventory with what each reads and
its times (publish_test holds the two to each other). Task 453: each generator reruns only when the
fingerprint of what it declares it reads moved (tools/publish/inputs.py; the site models by their own stamps,
the rest by tools/publish/stamps.json), and the audit catches a read it does not declare. A generator's outputs are whole files or marked blocks
of a file whose other lines are written by hand (README.md's results, site/README.md's figure blocks, the cost
study's output and summary blocks).

check: 1. fails when the branch changes a derived output: a whole file, or a block, that is neither what the
merge base with origin/main nor what origin/main holds (a file or block origin/main does not have is the
branch's own, task 450's R7), and prints the one command that restores them; 2. for each generator whose
inputs the branch changed (the models: their fingerprints against the stamps origin/main's job wrote; the
pages, under a second each: always), proves that it still runs, in a temporary worktree of HEAD with the
uncommitted changes (in the git directory, not in a memory-backed /tmp). Its outputs there are thrown away.
--all proves every generator. Standard library only.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputs  # noqa: E402  (task 453: what each generator reads, its fingerprint, the audit)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAIN = "origin/main"
RESTORE = "python3 tools/publish/publish.py restore"

# Marked blocks of the files written partly by hand: (opening line, body, closing line).
BLOCK_RE = re.compile(
    r"(<!-- (?:BEGIN results|site_figures\.py --write: begin|site_cell_window\.py --write: begin|"
    r"site_regions\.py --write: begin|site_cost\.py --write: begin|site_cost output)[^\n]*-->\n)(.*?)"
    r"(<!-- (?:END results|site_figures\.py --write: end[^\n]*|site_cell_window\.py --write: end|"
    r"site_regions\.py --write: end|"
    r"site_cost\.py --write: end[^\n]*|end) -->)",
    re.S,
)
# The block names each mixed file's generator owns (the opening line starts with one of these).
OWNS = {
    "pages": ("<!-- BEGIN results",),
    "site-cost": ("<!-- site_cost.py --write: begin", "<!-- site_cost output"),
    "site-cell-window": ("<!-- site_cell_window.py --write: begin",),
    "site-regions": ("<!-- site_regions.py --write: begin",),  # task 507
    "site-figures": ("<!-- site_figures.py --write: begin",),
}

# Snippets run with python3 -B in the tree; exit 0 when the committed outputs are the tree's, else print what to
# run (site-figures: the names for --run, or "write") and exit 1.
STALE_SITE_COST = r"""
import io, contextlib, sys
sys.path.insert(0, "docs/site-cost")
import site_cost
try:
    with contextlib.redirect_stdout(io.StringIO()):
        why = site_cost.quick_check()
except SystemExit as e:
    why = str(e)
print(why or "")
sys.exit(1 if why else 0)
"""
STALE_CELL_WINDOW = r"""
import os, sys
sys.path.insert(0, "site")
import site_cell_window as w, site_figures as sf
fp, _ = sf.fingerprint(".", w.INPUT_FILES)
txt, readme = w.paths(".")
old = open(txt).read() if os.path.isfile(txt) else ""
why = sf.stamp_stale(w.STAMP, fp, old)
if why is None and w.with_block(open(readme).read(), w.readme_block(old)) != open(readme).read():
    why = "site/README.md's section is not the committed output's"
print(why or "")
sys.exit(1 if why else 0)
"""
# Task 507: the regional table (site/site_regions.py), by its own stamp as site-cell-window.
STALE_REGIONS = r"""
import os, sys
sys.path.insert(0, "site")
import site_regions as w, site_figures as sf
fp, _ = sf.fingerprint(".", w.INPUT_FILES)
old = open(w.OUT).read() if os.path.isfile(w.OUT) else ""
why = sf.stamp_stale(w.STAMP, fp, old)
if why is None and w.with_block(open(w.README).read(), w.readme_block(old)) != open(w.README).read():
    why = "site/README.md's regional block is not the committed output's"
print(why or "")
sys.exit(1 if why else 0)
"""
STALE_SITE_FIGURES = r"""
import sys
sys.path.insert(0, "site")
import site_figures as sf
got = sf.load(".")
fp, _ = sf.fingerprint(".")
man = got["manifest"]["outputs"]
names = [n for n in list(sf.FILE) + ["inputs"] if not man.get(n) or man[n]["fingerprint"] != fp]
if sf.benban_stale(".", got["benban"]):
    names.append("benban")
if sf.us_stale(".", got["us"]):      # task 472: the US case
    names.append("us")
if sf.start_stale(".", got["start"], missing=True):   # task 478: the start years, written here when missing
    names.append("start")
if sf.start_stale(".", got["us start"], missing=True, us=True):   # task 478: the US case's
    names.append("us-start")
if sf.land_stale(".", got["land"], missing=True):   # task 482: the reference's land
    names.append("land")
readme = open(sf.README).read()
if names:
    print(" ".join(names))
elif sf.stale_blocks(readme, sf.blocks(got)):
    print("write")
sys.exit(1 if names or sf.stale_blocks(readme, sf.blocks(got)) else 0)
"""


# Task 462: the site films (tools/publish/films.py), re-recorded when their records' inputs moved; prints the
# stale ones ("site", "benban").
STALE_FILMS = r"""
import sys
sys.path.insert(0, "tools/publish")
import films
sys.exit(films.main(["stale"]))
"""


class Gen:
    """name; files: whole files written; blocks: files of which it writes marked blocks; stale: a snippet run in
    the tree, or None: the generator's stamp in tools/publish/stamps.json (task 453); job(stale_out): commands for
    the job; proof(stale_out): commands that prove it runs; check: the command that says its outputs are the
    tree's; entries: [(JSON file, key path)] of the entries it writes in a JSON file whose other entries are the
    branches' (task 462); more(): files it writes or removes whose names the tree decides (task 452: the
    versions' recordings). Task 453, what it reads (tools/publish/inputs.py): reads, keys, history, helpers,
    probe; fp: a snippet printing the site model's own fingerprint (None: inputs.fingerprint)."""

    def __init__(
        self,
        name,
        files,
        blocks,
        stale,
        job,
        proof,
        check,
        entries=(),
        more=None,
        reads=(),
        keys=(),
        history=(),
        helpers=(),
        probe=None,
        fp=None,
    ):
        self.name, self.files, self.blocks, self.stale = name, files, blocks, stale
        self.job, self.proof, self.check, self.entries = job, proof, check, list(entries)
        self.more = more
        self.reads, self.keys, self.history, self.helpers, self.probe = (
            reads,
            list(keys),
            list(history),
            list(helpers),
            probe,
        )
        self.fp_snippet = fp
        self.probe_result = None
        if stale is None:
            self.entries.append((inputs.STAMPS, ("stamps", name)))

    def outputs(self, tree=None):
        """Every whole file: files, then more()'s."""
        return self.files + (self.more() if self.more else [])

    def why_stale(self, tree):
        """Why the job must rerun it at tree (its printout for the job), or None."""
        if self.stale is None:
            return inputs.stamp_stale(self, tree, blocks_of)
        p = py(tree, ["-c", self.stale], capture_output=True, text=True)
        return None if p.returncode == 0 else (p.stdout.strip() or "stale")

    def fp(self, tree):
        if self.fp_snippet is None:
            return inputs.fingerprint(self, tree)
        p = py(tree, ["-c", self.fp_snippet], capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit("publish: %s's fingerprint failed: %s" % (self.name, p.stderr[-800:]))
        return p.stdout.strip()


# Task 453: the files each site model's fingerprint covers (what its own stamp is compared at), for the audit.
SITE_READS = r"""
import json, os, sys
sys.path[:0] = ["site", "tools/publish", "docs/site-cost"]
import site_inputs, site_figures as sf
which = sys.argv[1] if len(sys.argv) > 1 else WHICH
ref = list(site_inputs.read(".")["files"]) + list(sf.MODEL_FILES)
def benban():
    import films
    site = films.BENBAN_SITE
    out = list(sf.MODEL_FILES) + ["site/site_windows.py", site, site[:-len(".json")] + ".weather.md"]
    for name in site_inputs.site(".", site)["operations"]["hours_a_day"]["windows"]:
        out += site_inputs.read(".", os.path.abspath(site), name)["files"]
    return out
def us():                  # task 472: the US case (site_case.py)
    out = list(sf.MODEL_FILES) + list(sf.CASE_CODE) + [sf.US_SITE, sf.US_SITE[:-len(".json")] + ".weather.md"]
    for name in site_inputs.site(".", sf.US_SITE)["operations"]["hours_a_day"]["windows"]:
        out += site_inputs.read(".", os.path.abspath(sf.US_SITE), name)["files"]
    return out
if which == "site-figures":
    out = ref + benban() + us() + list(sf.START_CODE) + list(sf.start_code(".", sf.US_SITE)) + list(sf.LAND_CODE)
    # task 478: start years; task 482: the land
elif which == "site-cell-window":
    import site_cell_window as w
    out = ref + list(w.INPUT_FILES)
elif which == "site-regions":      # task 507
    import site_regions as w
    out = ref + list(w.INPUT_FILES)
elif which == "site-cost":
    import site_cost
    out = ref + [str(f) for f in site_cost.INPUT_FILES] + ["rover_cell/mass/rows.csv"]
else:
    import films
    out = ref + list(films.FILMS["site"][2]) + benban() + list(films.FILMS["benban"][2]) + us() + list(films.FILMS["us"][2])
print(json.dumps(sorted(set(os.path.relpath(os.path.abspath(f)) for f in out))))
"""
# Their fingerprints, as their stamps hold them.
SITE_FP = r"""
import os, sys
sys.path[:0] = ["site", "tools/publish", "docs/site-cost"]
import site_figures as sf
which = WHICH
if which == "site-figures":
    import films
    print(sf.fingerprint(".")[0], sf.site_fingerprint(".", os.path.abspath(films.BENBAN_SITE))[0],
          sf.site_fingerprint(".", os.path.abspath(sf.US_SITE), code=sf.CASE_CODE)[0],
          sf.fingerprint(".", sf.START_CODE)[0],
          sf.site_fingerprint(".", os.path.abspath(sf.US_SITE), code=sf.start_code(".", sf.US_SITE))[0],
          sf.fingerprint(".", sf.LAND_CODE)[0])
elif which == "site-cell-window":
    import site_cell_window as w
    print(sf.fingerprint(".", w.INPUT_FILES)[0])
elif which == "site-regions":      # task 507
    import site_regions as w
    print(sf.fingerprint(".", w.INPUT_FILES)[0])
elif which == "site-cost":
    import io, contextlib, site_cost
    with contextlib.redirect_stdout(io.StringIO()):
        fp = site_cost.inputs_fingerprint()[0]
    print(fp)
else:
    import films
    print(films.fingerprint(".", "site")[0], films.fingerprint(".", "benban")[0], films.fingerprint(".", "us")[0])
"""


def site(snippet, which):
    return snippet.replace("WHICH", repr(which))


# Read by the site models' processes and not inputs: the helpers whose functions do not shape an output.
SITE_HELPERS = [
    (
        "tools/publish/films.py",
        "imported for its stamp's helpers (fingerprint, BENBAN_SITE); films' own code is FILMS' third column",
    ),
    (
        "site/site_figures.py",
        "imported for the stamps' helpers (fingerprint, stamp_stale); for site-figures "
        "itself, the commands of its outputs (SOURCES) are in its fingerprint and its README blocks are "
        "compared whatever the stamp says (stale_blocks)",
    ),
]


def _figures_job(out, force):
    if force:
        return [["site/site_figures.py", "--run"]]
    names = out.split()
    if names == ["write"]:
        return [["site/site_figures.py", "--write"]]
    if "run" in names and len(names) >= 11:
        return [["site/site_figures.py", "--run"]]  # all: about 60-75 min on 4 cores
    return [["site/site_figures.py", "--run"] + names]


def _figures_proof(out, force):
    names = set(out.split())
    cmds = []
    if force or names - {"benban", "us", "start", "us-start", "land", "write"}:
        cmds.append(
            ["site/site_figures.py", "--run", "run", "inputs"]
        )  # the reference case, about 15 s
    if force or "benban" in names:
        cmds.append(
            ["site/site_run.py", "--site", "site/sites/benban_16_2.json"]
        )  # one Benban window, about 7 s
    if force or "us" in names:
        cmds.append(
            ["site/site_run.py", "--site", "site/sites/fifth_standard.json"]
        )  # task 472: one US window, about 35 s
    starts = [
        n for n in ("start", "us-start", "land") if force or n in names
    ]  # task 482: land, under 1 s
    if starts:
        cmds.append(
            ["site/site_figures.py", "--run"] + starts
        )  # task 478: the start years, about 20 s and 40 s
    return cmds + [["site/site_figures.py", "--write"]]


# Not docs/landing/: the landing page's films change only on the owner's word (C18, task 495).
FILMS = (
    [
        "docs/site/" + f
        for f in ("site.gif", "site_close.gif", "site.json", "films_fingerprint.json")
    ]
    + [
        "docs/site-benban/" + f
        for f in ("benban_night.gif", "benban_night_frames.png", "benban_night.json")
    ]
    + [
        "docs/site-us/" + f
        for f in (
            "fifth_standard_permit.gif",
            "fifth_standard_permit_frames.png",
            "fifth_standard_permit.json",
        )
    ]
)


def _recordings():
    """Task 452: docs/evolution/vNN.gif (written by registry.py write) and rover_cell/versions/NAME.gif, the
    uncaptioned recordings it captions and removes (those HEAD tracks, so a removal is staged)."""
    ev = os.path.join(ROOT, "docs", "evolution")
    out = (
        sorted("docs/evolution/" + f for f in os.listdir(ev) if re.fullmatch(r"v\d+\.gif", f))
        if os.path.isdir(ev)
        else []
    )
    tracked = (
        git("ls-files", "--", "rover_cell/versions/*.gif", check=False).stdout.decode().split()
    )
    return out + sorted(tracked)


# The pages read the cards the registry names (each version's and its twin's), not every card: a study card
# re-scored reruns nothing.
PAGES_READS = r"""
import json
reg = json.load(open("rover_cell/versions.json", encoding="utf-8"))
cards = {v["scores"] for v in reg["versions"] if v.get("scores")}
cards |= {v["m8"]["scores"] for v in reg["versions"] if (v.get("m8") or {}).get("scores")}
print(json.dumps(sorted(cards) + [
    "tools/evolution/pages.py", "tools/evolution/gates.py", "layout/gate_rules.json", "rover_cell/versions.json",
    "field_placement/recording.json", "docs/site/site.json", "docs/transport/transport.json",
    "docs/site-cell-window/site_cell_window.txt", "docs/site-benban/benban_cases.json",
    "docs/site-benban/benban_night.json", "docs/site-us/fifth_standard_cases.json",
    "docs/closeups/closeups.json"]))   # task 494: the close-ups shown while of the chosen version
"""
IMPROVEMENT_HISTORY = [
    "rover_cell/versions.json",
    "versions/versions.json",
    "rover_cell/scores",
    "rover_cell/layouts",
    "scores",
    "layouts",  # the cards and layouts before the move of 12-04
    "*_m8.json",
    "rover_cell/bay_count",
    "bay_count",
    "tools/evolution/bay_types.py",
    "layout/scorecard_mix.cc",
    "layout/scorecard_mix.h",
    "layout/gate_rules.json",
]
LEDGER = ["site/ledger/runs.csv", "site/ledger/turns.csv"]

GENERATORS = (
    # Task 452, first: every other generator reads rover_cell/versions.json, written here from rover_cell/versions/
    # (one file a version), numbering the versions that landed since and captioning their recordings.
    Gen(
        "versions",
        ["rover_cell/versions.json"],
        [],
        None,
        lambda out, force: [["tools/evolution/registry.py", "write"]],
        lambda out, force: [["tools/evolution/registry.py", "write"]],
        ["tools/evolution/registry.py", "check"],
        more=_recordings,
        reads=[
            "rover_cell/versions/*",
            "rover_cell/versions.json",
            "tools/evolution/registry.py",
            "tools/evolution/pages.py",
            "tools/evolution/caption.sh",
        ],
        keys=[
            [
                "git",
                "log",
                "--first-parent",
                "--diff-merges=first-parent",
                "--reverse",
                "--diff-filter=A",
                "--format=%H",
                "--",
                "rover_cell/versions",
            ]
        ],
        history=["rover_cell/versions"],
        helpers=[
            (
                "tools/publish/films.py",
                "imported to install ffmpeg on a runner that lacks it (tools())",
            ),
            # Task 430: read only when a new candidate is numbered, and its version file (an input) names them.
            (
                "rover_cell/layouts/*.json",
                "a new version's layout, its sha256 checked against its version file",
            ),
            (
                "rover_cell/plans/*.json",
                "a new version's plan, its sha256 checked against its version file",
            ),
            ("site/", "on the import path pages.py caption sets for a new version's recording"),
            (
                "site/site_figures.py",
                "imported by pages.py caption's site helpers for a new recording",
            ),
        ],
        probe="rover_cell/versions/directions.json",
    ),
    # Then: tools/video/site_film.sh refuses a tree whose site/ has changes, and pages reads docs/site/site.json.
    Gen(
        "site-films",
        FILMS,
        [],
        STALE_FILMS,
        lambda out, force: [
            ["tools/publish/films.py", "run"] + (["site", "benban", "us"] if force else out.split())
        ],
        lambda out, force: [
            ["tools/publish/films.py", "proof"]
            + (["site", "benban", "us"] if force else out.split())
        ],
        ["tools/publish/films.py", "check"],
        entries=[],
        reads=site(SITE_READS, "site-films"),
        helpers=SITE_HELPERS
        + [("site/site_check.py", "the proof's check of a record; the job does not run it")],
        probe="site/weather/tables.md",
        fp=site(SITE_FP, "site-films"),
    ),
    Gen(
        "site-cost",
        ["docs/site-cost/fingerprint.json"],
        ["docs/site-cost/README.md"],
        STALE_SITE_COST,
        lambda out, force: [["-I", "docs/site-cost/site_cost.py", "--write"]],
        lambda out, force: [["-I", "docs/site-cost/site_cost.py", "--write"]],
        ["-I", "docs/site-cost/site_cost.py", "--check"],
        reads=site(SITE_READS, "site-cost"),
        helpers=SITE_HELPERS,
        probe="docs/site-cost/prices.csv",
        fp=site(SITE_FP, "site-cost"),
    ),
    Gen(
        "site-cell-window",
        ["docs/site-cell-window/site_cell_window.txt", "docs/site-cell-window/fingerprint.json"],
        ["site/README.md"],
        STALE_CELL_WINDOW,
        lambda out, force: [["site/site_cell_window.py", "--write"]],
        lambda out, force: [
            ["site/site_cell_window.py", "--quick"]
        ],  # every case to 3,000 bays, about 5 s
        ["site/site_cell_window.py", "--check"],
        reads=site(SITE_READS, "site-cell-window"),
        helpers=SITE_HELPERS,
        probe="site/cell_noise.json",
        fp=site(SITE_FP, "site-cell-window"),
    ),
    # Task 507: modules a day by region beside the reference (docs/site-typical/results.json, tasks 492 and 504).
    Gen(
        "site-regions",
        ["docs/site-regions/regions.md", "docs/site-regions/fingerprint.json"],
        ["site/README.md"],
        STALE_REGIONS,
        lambda out, force: [["site/site_regions.py", "--write"]],
        lambda out, force: [
            ["site/site_regions.py", "--quick"]
        ],  # Bomen's two cases only, about 20 s
        ["site/site_regions.py", "--check"],
        reads=site(SITE_READS, "site-regions"),
        helpers=SITE_HELPERS,
        probe="docs/site-typical/results.json",
        fp=site(SITE_FP, "site-regions"),
    ),
    Gen(
        "site-figures",
        [
            "docs/site-figures/" + f
            for f in (
                "site_run.txt",
                "reset.txt",
                "reset_2.0.txt",
                "reset_5.0.txt",
                "move.txt",
                "weather.txt",
                "levers.txt",
                "sweep.txt",
                "assumptions.txt",
                "losses.txt",
                "inputs.json",
                "manifest.json",
            )
        ]
        + [
            "docs/site-benban/benban_cases.json",
            "docs/site-us/fifth_standard_cases.json",
            "docs/site-figures/start_years.json",
            "docs/site-figures/start_years.svg",  # task 478
            "docs/site-us/fifth_standard_start_years.json",
            "docs/site-us/fifth_standard_start_years.svg",
            "docs/site-figures/land.json",
        ],  # task 482
        ["site/README.md"],
        STALE_SITE_FIGURES,
        _figures_job,
        _figures_proof,
        ["site/site_figures.py", "--check"],
        reads=site(SITE_READS, "site-figures"),
        helpers=SITE_HELPERS,
        probe="site/weather/start_month.csv",
        fp=site(SITE_FP, "site-figures"),
    ),
    Gen(
        "pages",
        ["rover_cell/progress.md", "rover_cell/cycle.svg"],
        ["README.md"],
        None,
        lambda out, force: [["tools/evolution/pages.py", "write"]],
        lambda out, force: [["tools/evolution/pages.py", "write"]],
        ["tools/evolution/pages.py", "check"],
        reads=PAGES_READS,
        helpers=[
            ("site/site_cell_window.py", "imported for parse(), its output's reader"),
            ("site/site_*.py", "imported by site_cell_window.py; parse() calls none of them"),
        ],
        probe="docs/transport/transport.json",
    ),
    Gen(
        "improvement",
        ["site/improvement/README.md", "site/improvement/improvement.svg"],
        [],
        None,
        lambda out, force: [["site/improvement/improvement.py"]],
        lambda out, force: [["site/improvement/improvement.py"]],
        ["site/improvement/improvement.py", "--check"],
        reads=[
            "site/improvement/improvement.py",
            "tools/evolution/gates.py",
            "rover_cell/versions.json",
        ]
        + LEDGER,
        keys=[["site/improvement/improvement.py", "--inputs"]],
        history=IMPROVEMENT_HISTORY,
        probe="site/ledger/turns.csv",
    ),
    Gen(
        "new-part",
        ["site/improvement/new_part.md"],
        [],
        None,
        lambda out, force: [["site/improvement/new_part.py"]],
        lambda out, force: [["site/improvement/new_part.py"]],
        ["site/improvement/new_part.py", "--check"],
        reads=[
            "site/improvement/new_part.py",
            "site/improvement/improvement.py",
            "tools/evolution/gates.py",
            "site/improvement/analogues.csv",
        ]
        + LEDGER,
        keys=[["site/improvement/new_part.py", "--inputs"]],
        history=IMPROVEMENT_HISTORY,
        probe="site/improvement/analogues.csv",
    ),
)


def blocks_of(text, gen=None):
    """{opening line: body} of the marked blocks (of one generator's when gen is given)."""
    out = {}
    for m in BLOCK_RE.finditer(text):
        if gen is None or m.group(1).startswith(OWNS[gen]):
            out[m.group(1).strip()] = m.group(2)
    return out


def splice(text, key, body):
    """text with the body of its block opened by key replaced, every other line as it was."""
    return BLOCK_RE.sub(
        lambda m: m.group(1) + (body if m.group(1).strip() == key else m.group(2)) + m.group(3),
        text,
    )


def entry_of(data, keys):
    """The entry at keys of the JSON bytes data, as canonical text; None when there is none."""
    try:
        doc = json.loads(data)
        for k in keys:
            doc = doc[k]
    except (TypeError, ValueError, KeyError):
        return None
    return json.dumps(doc, sort_keys=True)


def with_entry(data, keys, value):
    """The JSON text of data (bytes) with the entry at keys set to value (canonical text, as entry_of gives)."""
    doc = json.loads(data)
    node = doc
    for k in keys[:-1]:
        node = node.setdefault(k, {})
    node[keys[-1]] = json.loads(value)
    return json.dumps(doc, indent=2, sort_keys=True) + "\n"


def owned_blocks(path):
    """The generators writing blocks of path."""
    return [g.name for g in GENERATORS if path in g.blocks]


def git(*args, tree=ROOT, check=True):
    p = subprocess.run(["git", "-C", tree] + list(args), capture_output=True)
    if check and p.returncode != 0:
        sys.exit(
            "publish: git %s failed: %s"
            % (" ".join(args), p.stderr.decode(errors="replace").strip())
        )
    return p


def show(ref, path):
    """The bytes of path at ref, None when it has none."""
    p = git("show", "%s:%s" % (ref, path), check=False)
    return p.stdout if p.returncode == 0 else None


def read(path):
    full = os.path.join(ROOT, path)
    return open(full, "rb").read() if os.path.isfile(full) else None


def py(tree, args, **kw):
    return subprocess.run([sys.executable, "-B"] + args, cwd=tree, **kw)


# ---------------------------------------------------------------- the branch's changes (check, restore)


def changed_outputs():
    """[(path, block or None, ref to restore from)] the branch changed: neither the merge base's nor origin/main's."""
    if git("rev-parse", "--verify", "-q", MAIN, check=False).returncode != 0:
        sys.exit("publish: no %s here: git fetch origin" % MAIN)
    base = git("merge-base", MAIN, "HEAD").stdout.decode().strip()
    out = []
    for g in GENERATORS:
        for path in g.outputs():
            now, b, m = read(path), show(base, path), show(MAIN, path)
            if now is None or (b is None and m is None):
                continue  # removed, or the branch's own new file
            if now != b and now != m:
                out.append((path, None, MAIN if m is not None else base))
    for path in sorted({p for g in GENERATORS for p in g.blocks}):
        now = read(path)
        if now is None:
            continue
        now = blocks_of(now.decode())
        b = blocks_of((show(base, path) or b"").decode())
        m = blocks_of((show(MAIN, path) or b"").decode())
        for key, body in now.items():
            if key not in b and key not in m:
                continue  # a block the branch adds
            if body != b.get(key) and body != m.get(key):
                out.append((path, key, MAIN if key in m else base))
    for g in GENERATORS:
        for path, keys in g.entries:
            now = read(path)
            if now is None:
                continue
            now, b, m = (
                entry_of(now, keys),
                entry_of(show(base, path), keys),
                entry_of(show(MAIN, path), keys),
            )
            if now is not None and (b is not None or m is not None) and now != b and now != m:
                out.append((path, tuple(keys), MAIN if m is not None else base))
    return out


def label(path, key):
    if isinstance(key, tuple):
        return "%s (entry %s)" % (path, ".".join(key))
    return path if key is None else "%s (block %s)" % (path, key[5:-4].strip())


def restore():
    bad = changed_outputs()
    for path, key, ref in bad:
        full = os.path.join(ROOT, path)
        if key is None:
            with open(full, "wb") as f:
                f.write(show(ref, path))
        elif isinstance(key, tuple):
            text = with_entry(read(path), key, entry_of(show(ref, path), key))
            with open(full, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        else:
            text = splice(
                open(full, encoding="utf-8").read(), key, blocks_of(show(ref, path).decode())[key]
            )
            with open(full, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        print("publish: restored %s from %s" % (label(path, key), ref))
    if not bad:
        print("publish: no derived file or block differs from %s or the merge base" % MAIN)
    return 0


# ---------------------------------------------------------------- proving the generators run (check)


def worktree():
    """A worktree of HEAD with the uncommitted changes and the untracked files, in the git directory."""
    common = git("rev-parse", "--git-common-dir").stdout.decode().strip()
    tmp = os.path.join(ROOT, common, "publish-proof")
    if os.path.exists(tmp):
        git("worktree", "remove", "--force", tmp, check=False)
        shutil.rmtree(tmp, ignore_errors=True)
    git("worktree", "prune")
    git("worktree", "add", "-q", "--detach", tmp, "HEAD")
    diff = git("diff", "HEAD", "--binary").stdout
    if diff:
        p = subprocess.run(
            ["git", "-C", tmp, "apply", "--binary", "-"], input=diff, capture_output=True
        )
        if p.returncode != 0:
            sys.exit(
                "publish: the uncommitted changes do not apply to a worktree of HEAD: %s"
                % p.stderr.decode()
            )
    for rel in git("ls-files", "--others", "--exclude-standard", "-z").stdout.decode().split("\0"):
        if rel:
            os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
            shutil.copy2(os.path.join(ROOT, rel), os.path.join(tmp, rel))
    return tmp


def check(prove_all):
    failed = False
    bad = changed_outputs()
    if bad:
        failed = True
        print(
            "publish: derived files are the publish job's, written after a change lands (tools/publish/README.md);"
            " this branch changes:"
        )
        for path, key, _ in bad:
            print("publish:   " + label(path, key))
        print("publish: restore them from %s (your other edits stay): %s" % (MAIN, RESTORE))
    tmp = worktree()
    gitdir = os.path.join(ROOT, git("rev-parse", "--git-common-dir").stdout.decode().strip())
    try:
        for g in GENERATORS:
            why = g.why_stale(tmp)
            if why is None and not prove_all:
                continue
            out = why if (why and g.stale) else ""
            t0 = time.time()
            # Task 453: the proof runs under the audit's hook; a read the generator does not declare fails.
            problems = inputs.audit(
                g,
                tmp,
                gitdir,
                owned(g),
                g.proof(out, prove_all),
                g.why_stale,
                probe=prove_all,
                after=stamper(g),
            )
            if problems:
                failed = True
                for p in problems:
                    print("publish: %s %s" % (g.name, p))
                continue
            print(
                "publish: %s runs at this tree, every file it read declared (%.1f s%s)"
                % (g.name, time.time() - t0, ": " + (out or why) if (out or why) else "")
            )
            if g.probe_result:
                print("publish: %s: %s" % (g.name, g.probe_result))
    finally:
        git("worktree", "remove", "--force", tmp, check=False)
    return 1 if failed else 0


def stamper(g):
    """For a generator stamped in tools/publish/stamps.json: what the job does after running it."""
    return (
        (lambda tree: inputs.write_stamp(g, tree, "audit", blocks_of)) if g.stale is None else None
    )


def owned(g):
    """Every file g writes (whole, in blocks, or entries of)."""
    return g.outputs() + g.blocks + [e[0] for e in g.entries]


def audit_all(names):
    """publish.py audit: every generator (or those named) run under the hook, then its probe edited (task 453)."""
    failed = False
    tmp = worktree()
    gitdir = os.path.join(ROOT, git("rev-parse", "--git-common-dir").stdout.decode().strip())
    try:
        for g in GENERATORS:
            if names and g.name not in names:
                continue
            t0 = time.time()
            n = len(inputs.declared(g, tmp))
            problems = inputs.audit(
                g, tmp, gitdir, owned(g), g.proof("", True), g.why_stale, after=stamper(g)
            )
            for p in problems:
                print("publish: audit: %s %s" % (g.name, p))
            failed = failed or bool(problems)
            if not problems:
                print(
                    "publish: audit: %s: every file it read is one of its %d inputs, outputs or helpers; %s (%.0f s)"
                    % (g.name, n, g.probe_result, time.time() - t0),
                    flush=True,
                )
    finally:
        git("worktree", "remove", "--force", tmp, check=False)
    print("publish: audit: %s" % ("FAILED" if failed else "ok"))
    return 1 if failed else 0


# ---------------------------------------------------------------- the job (run)


def run(force):
    """Reruns each stale generator in this checkout, then every generator's check."""
    changed = []
    before = {
        p: read(p) for g in GENERATORS for p in g.outputs() + g.blocks + [e[0] for e in g.entries]
    }
    written = {
        g.name: set(g.outputs()) for g in GENERATORS
    }  # more()'s files before the run (some it removes)
    at = git("rev-parse", "--short=7", "HEAD").stdout.decode().strip()
    for g in GENERATORS:
        out = ""
        t0 = time.time()
        if not force:
            why = g.why_stale(ROOT)
            if why is None:
                print("publish: %s: up to date (%.1f s)" % (g.name, time.time() - t0), flush=True)
                continue
            out = why if g.stale else ""
            if not g.stale:
                print("publish: %s: stale: %s" % (g.name, why), flush=True)
        for cmd in g.job(out, force):
            print(
                "publish: %s: python3 %s%s" % (g.name, " ".join(cmd), " (%s)" % out if out else ""),
                flush=True,
            )
            p = py(ROOT, cmd, stdout=subprocess.DEVNULL)
            if p.returncode != 0:
                sys.exit(
                    "publish: %s: python3 %s exited %d" % (g.name, " ".join(cmd), p.returncode)
                )
        if g.stale is None:
            inputs.write_stamp(g, ROOT, at, blocks_of)
        print("publish: %s: %.0f s" % (g.name, time.time() - t0), flush=True)
    for g in GENERATORS:
        p = py(ROOT, g.check, capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit(
                "publish: after the run, python3 %s still fails:\n%s%s"
                % (" ".join(g.check), p.stdout, p.stderr)
            )
        moved = False
        for path in written[g.name] | set(g.outputs()):
            moved = moved or read(path) != before.get(path)
        for path in g.blocks:
            old, new = before[path], read(path)
            moved = moved or blocks_of((old or b"").decode(), g.name) != blocks_of(
                (new or b"").decode(), g.name
            )
        for path, keys in g.entries:
            moved = moved or entry_of(before[path], keys) != entry_of(read(path), keys)
        if moved:
            changed.append(g.name)
    print("publish: changed: %s" % (", ".join(changed) or "nothing"))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("command", choices=("run", "check", "restore", "list", "audit"))
    ap.add_argument("names", nargs="*", help="audit: the generators to audit (default: all)")
    ap.add_argument("--force", action="store_true", help="run: rerun every generator, stale or not")
    ap.add_argument("--all", action="store_true", help="check: prove every generator runs")
    a = ap.parse_args(argv)
    if a.command == "run":
        return run(a.force)
    if a.command == "check":
        return check(a.all)
    if a.command == "restore":
        return restore()
    if a.command == "audit":
        return audit_all(a.names)
    for g in GENERATORS:
        for path in g.outputs():
            print("%s\t%s" % (g.name, path))
        for path in g.blocks:
            print("%s\t%s (blocks)" % (g.name, path))
        for path, keys in g.entries:
            print("%s\t%s (entry %s)" % (g.name, path, ".".join(keys)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
