#!/usr/bin/env python3
"""The committed score cards computed again on main after a change lands (task 509, the owner's rule C8).

    python3 tools/publish/scores.py status [--json]   # each card: kept (fresh or stale, and why) or frozen
    python3 tools/publish/scores.py stale             # the kept cards the job would compute again (one a line)
    python3 tools/publish/scores.py run [--force] [--all] [--jobs N]
                                                      # the job (.github/workflows/scores.yml): computes each
                                                      # stale kept card again (score_layout <name> --write) and
                                                      # stamps it; prints "publish: changed: scores <names>"

A card (rover_cell/scores/<layout>.json, //layout:score_layout <layout> --write) is kept current or frozen:

- kept: every card that //layout:scorecard_test compared on each push before task 509 (the cards of every layout
  but the weekly ones: rover_cell_v1, WEEKLY_ONE_POSTURE_LAYOUTS of bazel/check_reports.bzl and
  SCORECARD_CANDIDATE_LAYOUTS of layout/BUILD.bazel; that is the lines and the reference v17_legs pair). The
  job computes it again, at main's head, when any file it was computed from changed (its stamp's `inputs`),
  when its bytes are not the ones the stamp's computation wrote, or when it has no stamp yet (a new layout's
  first card, written on its branch), and writes the stamp. The card itself changes in git only when its
  bytes did. Bay-of-8 twins first: a 9-module card's mix reads its twin's card.
- frozen: the weekly layouts' cards (superseded versions and candidates). They stay as their branches computed
  them; //layout:scorecard_weekly_test still holds them to the program each Sunday, and when it goes red,
  `gh workflow run Scores -f all=true` computes every card again on main (no branch does).

The inputs of a card: every file of this repository in the source closure of //layout:score_layout (its code,
its BUILD and .bzl files, the models, rover_cell/mass/rows.csv: `bazel query`), MODULE.bazel, .bazelrc and
.bazelversion, less the layouts' data (rover_cell/{layouts,plans,scores,physics,bound,faults}/*.json,
rover_cell/versions*), plus the card's own: its layout, plan, physics record and bound file, its bay-of-8
twin's layout, plan, bound file and card, its mixed run (rover_cell/plans/mixed/<layout>_mix.json) and
rover_cell/scores/rates.json (what `score_layout <name> --write` opens, by strace, task 509). The stamp
(rover_cell/scores_stamps.json, written by the job, never by a branch; outside rover_cell/scores/, whose every
*.json is a card) keeps a hash of each, so whether a card predates its inputs is known without Bazel:
`status` says so, and kpi/rover_cell.py's notes on the chosen version's figures open STALE until it lands.
"""

import argparse
import ast
import concurrent.futures
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCORES = "rover_cell/scores"
STAMPS = "rover_cell/scores_stamps.json"
TARGET = "//layout:score_layout"
# Files of the tree every computation reads that the query does not name.
ALWAYS = ("MODULE.bazel", ".bazelrc", ".bazelversion")
# The binary's data that a card of a named layout does not read (it reads its own, added per card).
NOT_READ_JSON = (
    "rover_cell/layouts/",
    "rover_cell/plans/",
    "rover_cell/scores/",
    "rover_cell/physics/",
    "rover_cell/bound/",
    "rover_cell/faults/",
    "rover_cell/versions",
)
ABOUT = (
    "Task 509: the score cards the Scores workflow keeps current on main (tools/publish/scores.py): for "
    "each kept card, the hash of every file it was computed from, the hash of the card that computation "
    "wrote, and the commit it was computed at; for each frozen card, the commit that last wrote it. "
    "Written by the job, never by a branch."
)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def starlark_list(path, name):
    """The string list assigned to `name` in a BUILD or .bzl file (a literal list; comments dropped)."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"^%s = (\[.*?\])\n" % re.escape(name), text, re.S | re.M)
    if not m:
        raise ValueError("%s: no list %s" % (path, name))
    return ast.literal_eval(re.sub(r"#[^\n]*", "", m.group(1)))


def cards(tree):
    """The layout names of the committed cards, sorted."""
    return sorted(
        n
        for n in (os.path.basename(p)[:-5] for p in glob.glob(os.path.join(tree, SCORES, "*.json")))
        if n != "rates"
    )


def frozen_names(tree):
    """The weekly layouts: those scorecard_weekly_test holds (SCORECARD_WEEKLY of layout/BUILD.bazel)."""
    bzl = os.path.join(tree, "bazel", "check_reports.bzl")
    per_push = set(starlark_list(bzl, "PER_PUSH_ONE_POSTURE_LAYOUTS"))
    weekly = [n for n in starlark_list(bzl, "ONE_POSTURE_LAYOUTS") if n not in per_push]
    candidates = starlark_list(
        os.path.join(tree, "layout", "BUILD.bazel"), "SCORECARD_CANDIDATE_LAYOUTS"
    )
    return {"rover_cell_v1"} | set(weekly) | set(candidates)


def kept(tree):
    frozen = frozen_names(tree)
    return [
        n
        for n in cards(tree)
        if n not in frozen
        and os.path.isfile(os.path.join(tree, "rover_cell", "plans", n + ".json"))
    ]


def load_stamps(tree):
    p = os.path.join(tree, STAMPS)
    return load(p).get("cards", {}) if os.path.isfile(p) else {}


def write_stamps(tree, entries):
    with open(os.path.join(tree, STAMPS), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"about": ABOUT, "cards": entries}, indent=1, sort_keys=True) + "\n")


def last_commit(tree, rel):
    p = subprocess.run(
        ["git", "-C", tree, "log", "-1", "--format=%h", "--abbrev=8", "--", rel],
        capture_output=True,
        text=True,
    )
    return p.stdout.strip() or None


def moved(tree, entry, name):
    """Why the stamped card predates its inputs ([] when it does not): the inputs whose bytes changed (or that
    are gone), and the card itself when it is not what the stamp's computation wrote."""
    out = [
        rel
        for rel, h in sorted(entry.get("inputs", {}).items())
        if not os.path.isfile(os.path.join(tree, rel)) or sha(os.path.join(tree, rel)) != h
    ]
    card = os.path.join(tree, SCORES, name + ".json")
    if entry.get("output") and os.path.isfile(card) and sha(card) != entry["output"]:
        out.append(SCORES + "/" + name + ".json")
    return out


def status(tree):
    """{name: {"state": kept-fresh|kept-stale|frozen, "why": [...], "commit": ...}} for each card."""
    stamps, keep, out = load_stamps(tree), set(kept(tree)), {}
    for name in cards(tree):
        e = stamps.get(name, {})
        if name in keep:
            why = moved(tree, e, name) if e.get("inputs") else ["no stamp of its inputs yet"]
            out[name] = {
                "state": "kept-stale" if why else "kept-fresh",
                "why": why,
                "commit": e.get("commit"),
            }
        else:
            out[name] = {
                "state": "frozen",
                "why": [],
                "commit": last_commit(tree, SCORES + "/" + name + ".json"),
            }
    return out


def stale_names(tree):
    return [name for name, s in status(tree).items() if s["state"] == "kept-stale"]


def own_files(tree, name):
    """The card's own files that exist (what score_layout <name> --write opens besides the code)."""
    twin = name + "_m8"
    rels = [
        "rover_cell/layouts/%s.json" % name,
        "rover_cell/plans/%s.json" % name,
        "rover_cell/physics/%s.json" % name,
        "rover_cell/bound/%s.json" % name,
        "rover_cell/plans/mixed/%s_mix.json" % name,
        SCORES + "/rates.json",
        "rover_cell/layouts/%s.json" % twin,
        "rover_cell/plans/%s.json" % twin,
        "rover_cell/bound/%s.json" % twin,
        SCORES + "/%s.json" % twin,
    ]
    return [r for r in rels if os.path.isfile(os.path.join(tree, r))]


def closure(tree):
    """The files of the tree in //layout:score_layout's source closure and its BUILD/.bzl files (bazel query),
    less the layouts' data a named card does not read."""
    q = 'kind("source file", deps(%s)) + buildfiles(deps(%s))' % (TARGET, TARGET)
    p = subprocess.run(
        ["bazel", "query", "--noshow_progress", q, "--output=label"],
        cwd=tree,
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        raise RuntimeError("bazel query failed: %s" % p.stderr[-800:])
    out = []
    for label in p.stdout.split():
        if not label.startswith("//"):
            continue  # an external repository: pinned by MODULE.bazel
        pkg, _, name = label[2:].partition(":")
        rel = (pkg + "/" + name) if pkg else name
        if rel.endswith(".json") and rel.startswith(NOT_READ_JSON):
            continue
        if os.path.isfile(os.path.join(tree, rel)):
            out.append(rel)
    return out


def inputs(tree, name, code):
    files = (
        set(code)
        | set(own_files(tree, name))
        | {f for f in ALWAYS if os.path.isfile(os.path.join(tree, f))}
    )
    return {rel: sha(os.path.join(tree, rel)) for rel in sorted(files)}


def runner(tree):
    """A script that runs the built score_layout as `bazel run` would (its env, its runfiles), so that many
    cards can be computed side by side without Bazel's lock."""
    build = ["bazel", "build", "--config=opt", "--noshow_progress", TARGET]
    p = subprocess.run(build, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode != 0:
        raise RuntimeError("bazel build failed:\n%s" % "\n".join(p.stdout.splitlines()[-20:]))
    script = os.path.join(tempfile.mkdtemp(prefix="scores-"), "score_layout.sh")
    p = subprocess.run(
        ["bazel", "run", "--config=opt", "--noshow_progress", "--script_path=" + script, TARGET],
        cwd=tree,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if p.returncode != 0:
        raise RuntimeError(
            "bazel run --script_path failed:\n%s" % "\n".join(p.stdout.splitlines()[-20:])
        )
    return script


def compute(tree, script, name, log):
    """Computes the card again (score_layout <name> --write); True when its bytes changed."""
    path = os.path.join(tree, SCORES, name + ".json")
    before = open(path, "rb").read()
    t0 = time.time()
    p = subprocess.run(
        [script, name, "--write"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    took = time.time() - t0
    # Exit 1 is a card with a failing gate (many are: the torque gate, a candidate's clearance): it is written.
    if p.returncode not in (0, 1) or "wrote " not in p.stdout:
        tail = "\n".join(p.stdout.splitlines()[-8:])
        raise RuntimeError(
            "score_layout %s --write exited %d after %.0f s:\n%s" % (name, p.returncode, took, tail)
        )
    after = open(path, "rb").read()
    print(
        "scores: %s computed in %.0f s; the card is %s"
        % (name, took, "changed" if after != before else "byte-identical to the committed one"),
        file=log,
        flush=True,
    )
    return after != before


def run(tree, force, every, jobs, log=sys.stdout):
    t0 = time.time()
    stamps, st = load_stamps(tree), status(tree)
    head = (
        subprocess.run(
            ["git", "-C", tree, "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
        or "this"
    )
    todo = []
    for name, s in st.items():
        if s["state"] == "kept-stale" or (force and s["state"] != "frozen") or every:
            why = ", ".join(s["why"][:4]) + (
                " and %d more" % (len(s["why"]) - 4) if len(s["why"]) > 4 else ""
            )
            print(
                "scores: %s is %s: %s"
                % (
                    name,
                    s["state"],
                    why or ("forced" if s["state"] != "frozen" else "frozen, --all"),
                ),
                file=log,
            )
            todo.append(name)
        elif s["state"] == "kept-fresh":
            print("scores: %s is fresh (computed at %s)" % (name, s["commit"]), file=log)
    changed = []
    if todo:
        script = runner(tree)
        print(
            "scores: built %s in %.0f s; computing %d cards, %d at a time"
            % (TARGET, time.time() - t0, len(todo), jobs),
            file=log,
            flush=True,
        )
        # The bays of 8 first: a 9-module card's mix holds its twin's torque gate, read from the twin's card.
        twins = [n for n in todo if n.endswith("_m8")]
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            for n, c in zip(twins, pool.map(lambda n: compute(tree, script, n, log), twins)):
                if c:
                    changed.append(n)
            rest = [n for n in todo if n not in twins]
            rest += [
                n
                for n in st
                if st[n]["state"] != "frozen" and n not in todo and n + "_m8" in changed
            ]
            for n, c in zip(rest, pool.map(lambda n: compute(tree, script, n, log), rest)):
                if c:
                    changed.append(n)
            todo = twins + rest
    code = closure(tree) if todo else None
    entries = {}
    for name, s in st.items():
        if s["state"] == "frozen":
            entries[name] = {
                "frozen": "not kept current: written on its own branch, held weekly by "
                "scorecard_weekly_test (tools/publish/scores.py)",
                "commit": head if name in todo else s["commit"],
            }
        elif name in todo:
            entries[name] = {
                "commit": head,
                "inputs": inputs(tree, name, code),
                "output": sha(os.path.join(tree, SCORES, name + ".json")),
            }
        else:
            entries[name] = stamps[name]
    if entries != stamps:
        write_stamps(tree, entries)
    print(
        "scores: %d computed, %d changed, %.0f s" % (len(todo), len(changed), time.time() - t0),
        file=log,
    )
    print(
        "publish: changed: %s"
        % (
            "scores " + " ".join(sorted(changed))
            if changed
            else "scores stamps"
            if entries != stamps
            else "nothing"
        ),
        file=log,
    )
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("--json", action="store_true")
    sub.add_parser("stale")
    r = sub.add_parser("run")
    r.add_argument(
        "--force", action="store_true", help="compute every kept card again, stale or not"
    )
    r.add_argument(
        "--all", action="store_true", help="compute every card again, the frozen ones too"
    )
    r.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--tree", default=ROOT)
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    if a.cmd == "status":
        st = status(tree)
        if a.json:
            print(json.dumps(st, indent=1, sort_keys=True))
        else:
            for name, s in st.items():
                print(
                    "%-40s %-10s %-9s %s"
                    % (name, s["state"], s["commit"] or "-", ", ".join(s["why"][:3]))
                )
        return 0
    if a.cmd == "stale":
        for name in stale_names(tree):
            print(name)
        return 0
    return run(tree, a.force, a.all, a.jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
