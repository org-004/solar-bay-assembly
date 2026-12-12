#!/usr/bin/env python3
"""The committed fault records counted again on main after a change lands (task 506, the owner's rule C8).

    python3 tools/publish/faults.py status [--json]   # each record: kept (fresh or stale, and why) or frozen
    python3 tools/publish/faults.py stale             # the kept records the job would count again (one a line)
    python3 tools/publish/faults.py run [--force] [--threads N]
                                                      # the job (.github/workflows/faults.yml): counts each stale
                                                      # kept record again with its own command and stamps it;
                                                      # prints "publish: changed: faults <names>" (or "nothing")

A record (rover_cell/faults/<layout>.json, //physics:count_faults --write) is kept current or frozen:

- kept: the chosen version's record (rover_cell/versions/<layout>.json with "status": "chosen"), and the layouts
  in KEEP. The job counts it again, at main's head, when any file it was counted from changed (its stamp's
  `inputs`), when its bytes are not the ones the stamp's count wrote, or when it has no stamp yet (a record that
  just became the chosen one), and writes the stamp. The record itself changes in git only when its bytes did.
- frozen: every other record. It stays as its branch counted it, history of its line; its stamp names the
  commit that last wrote it. Counting them all would take hours of runner time a push (13-73 min a line on 4
  cores, line O's sensitivity about 4 h) for records no reader computes from: kpi/rover_cell.py reads only the
  chosen version's.

The inputs of a record: every file of this repository in the source closure of //physics:count_faults (its
code, its BUILD and .bzl files, the models, rover_cell/faults/*.csv: `bazel query`), MODULE.bazel, .bazelrc and
.bazelversion, less the other layouts' files (rover_cell/{layouts,plans,scores,physics}/, rover_cell/faults/*.json,
rover_cell/versions.json: data of the binary that a named count does not read), plus the record's own layout and
plan files and its types' score cards and physics records. The stamp (rover_cell/faults/stamps.json, written by
the job, never by a branch) keeps a hash of each input, so whether a record predates its inputs is known without
Bazel: kpi/rover_cell.py's note on faults_per_1000 says so until the re-count lands.
"""

import argparse
import glob
import hashlib
import json
import os
import shlex
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FAULTS = "rover_cell/faults"
STAMPS = FAULTS + "/stamps.json"
PREFIX = "bazel run --config=opt //physics:count_faults --"
TARGET = "//physics:count_faults"
# Layouts whose records are kept current besides the chosen version's (none: see the module's text).
KEEP = ()
# Files of the tree every count reads that the query does not name.
ALWAYS = ("MODULE.bazel", ".bazelrc", ".bazelversion")
# The binary's data that a count of a named layout does not read (it reads its own layout's, added per record).
NOT_READ = (
    "rover_cell/layouts/",
    "rover_cell/plans/",
    "rover_cell/scores/",
    "rover_cell/physics/",
    "rover_cell/versions.json",
    "rover_cell/faults/rover_cell_",
)
ABOUT = (
    "Task 506: the fault records the publish job's faults workflow keeps current on main "
    "(tools/publish/faults.py): for each kept record, the hash of every file it was counted from, the hash "
    "of the record that count wrote, and the commit it was counted at; for each frozen record, the commit "
    "that last wrote it. Written by the job, never by a branch."
)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def records(tree):
    """The layout names of the committed records, sorted."""
    return sorted(
        os.path.basename(p)[:-5] for p in glob.glob(os.path.join(tree, FAULTS, "rover_cell_*.json"))
    )


def chosen(tree):
    """The chosen version's layout name, from the version files (the job's versions.json may lag a promotion)."""
    for p in sorted(glob.glob(os.path.join(tree, "rover_cell", "versions", "*.json"))):
        try:
            v = load(p)
        except (OSError, ValueError):
            continue
        if (
            isinstance(v, dict)
            and v.get("status") == "chosen"
            and isinstance(v.get("layout"), dict)
        ):
            return os.path.splitext(os.path.basename(v["layout"]["path"]))[0]
    return None


def kept(tree):
    names = set(records(tree))
    want = set(KEEP) | ({chosen(tree)} - {None})
    return sorted(names & want)


def load_stamps(tree):
    p = os.path.join(tree, STAMPS)
    return load(p).get("records", {}) if os.path.isfile(p) else {}


def write_stamps(tree, entries):
    with open(os.path.join(tree, STAMPS), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"about": ABOUT, "records": entries}, indent=1, sort_keys=True) + "\n")


def last_commit(tree, rel):
    p = subprocess.run(
        ["git", "-C", tree, "log", "-1", "--format=%h", "--abbrev=8", "--", rel],
        capture_output=True,
        text=True,
    )
    return p.stdout.strip() or None


def moved(tree, entry, name):
    """Why the stamped record predates its inputs ([] when it does not): the inputs whose bytes changed, and
    the record itself when it is not what the stamp's count wrote."""
    out = [
        rel
        for rel, h in sorted(entry.get("inputs", {}).items())
        if not os.path.isfile(os.path.join(tree, rel)) or sha(os.path.join(tree, rel)) != h
    ]
    rec = os.path.join(tree, FAULTS, name + ".json")
    if entry.get("output") and os.path.isfile(rec) and sha(rec) != entry["output"]:
        out.append(FAULTS + "/" + name + ".json")
    return out


def status(tree):
    """{name: {"state": kept-fresh|kept-stale|frozen, "why": [...], "commit": ...}} for each record."""
    stamps, keep, out = load_stamps(tree), kept(tree), {}
    for name in records(tree):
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
                "commit": last_commit(tree, FAULTS + "/" + name + ".json"),
            }
    return out


def stale_names(tree):
    return [name for name, s in status(tree).items() if s["state"] == "kept-stale"]


def args_of(record):
    """The count_faults arguments the record was counted with, from its "command"."""
    cmd = record.get("command", "")
    if not cmd.startswith(PREFIX):
        raise ValueError("its command is not %r..." % PREFIX)
    return shlex.split(cmd[len(PREFIX) :])


def type_files(tree, record):
    """The record's own layout and plan files, and its types' score cards and physics records (that exist)."""
    out = []
    for t in record.get("types") or []:
        n = t.get("layout")
        if not n:
            continue
        for rel in (
            "rover_cell/layouts/%s.json",
            "rover_cell/plans/%s.json",
            "rover_cell/scores/%s.json",
            "rover_cell/physics/%s.json",
        ):
            if os.path.isfile(os.path.join(tree, rel % n)):
                out.append(rel % n)
    return out


def closure(tree):
    """The files of the tree in //physics:count_faults's source closure and its BUILD/.bzl files (bazel query),
    less the binary's data a named count does not read."""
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
        if not rel.startswith(NOT_READ) and os.path.isfile(os.path.join(tree, rel)):
            out.append(rel)
    return out


def inputs(tree, record, code):
    files = (
        set(code)
        | set(type_files(tree, record))
        | {f for f in ALWAYS if os.path.isfile(os.path.join(tree, f))}
    )
    return {rel: sha(os.path.join(tree, rel)) for rel in sorted(files)}


def count(tree, name, threads, log):
    """Counts the record again with its own command; True when its bytes changed."""
    rel = FAULTS + "/" + name + ".json"
    path = os.path.join(tree, rel)
    before = open(path, "rb").read()
    args = args_of(load(path))
    if "--write" not in args:
        args += ["--out", path]
    cmd = (
        ["bazel", "run", "--config=opt", "--noshow_progress", TARGET, "--"]
        + args
        + ["--threads", str(threads)]
    )
    print(
        "faults: counting %s again: %s" % (name, " ".join(shlex.quote(a) for a in cmd)),
        file=log,
        flush=True,
    )
    t0 = time.time()
    p = subprocess.run(cmd, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    took = time.time() - t0
    tail = "\n".join(p.stdout.splitlines()[-6:])
    if p.returncode != 0:
        raise RuntimeError(
            "count_faults %s exited %d after %.0f s:\n%s" % (name, p.returncode, took, tail)
        )
    after = open(path, "rb").read()
    print(
        "faults: %s counted in %.0f s (%.1f min); the record is %s"
        % (
            name,
            took,
            took / 60,
            "changed" if after != before else "byte-identical to the committed one",
        ),
        file=log,
        flush=True,
    )
    return after != before


def run(tree, force, threads, log=sys.stdout):
    stamps, st = load_stamps(tree), status(tree)
    head = (
        subprocess.run(
            ["git", "-C", tree, "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
        or "this"
    )
    entries, changed, code = {}, [], None
    for name, s in st.items():
        if s["state"] == "frozen":
            entries[name] = {
                "frozen": "not kept current: counted on its own branch, history of its line (tools/publish/faults.py)",
                "commit": s["commit"],
            }
            continue
        if s["state"] == "kept-fresh" and not force:
            entries[name] = stamps[name]
            print(
                "faults: %s is fresh (counted at %s)" % (name, stamps[name].get("commit")), file=log
            )
            continue
        print(
            "faults: %s is stale: %s"
            % (
                name,
                ", ".join(s["why"][:6])
                + (" and %d more" % (len(s["why"]) - 6) if len(s["why"]) > 6 else "")
                if s["why"]
                else "forced",
            ),
            file=log,
        )
        if count(tree, name, threads, log):
            changed.append(name)
        code = closure(tree) if code is None else code
        record = load(os.path.join(tree, FAULTS, name + ".json"))
        entries[name] = {
            "commit": head,
            "inputs": inputs(tree, record, code),
            "output": sha(os.path.join(tree, FAULTS, name + ".json")),
        }
    if entries != stamps:
        write_stamps(tree, entries)
    print(
        "publish: changed: %s"
        % (
            "faults " + " ".join(changed)
            if changed
            else "faults stamps"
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
        "--force", action="store_true", help="count every kept record again, stale or not"
    )
    r.add_argument("--threads", type=int, default=os.cpu_count() or 4)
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
                    "%-30s %-10s %-9s %s"
                    % (name, s["state"], s["commit"] or "-", ", ".join(s["why"][:3]))
                )
        return 0
    if a.cmd == "stale":
        for name in stale_names(tree):
            print(name)
        return 0
    return run(tree, a.force, a.threads)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
