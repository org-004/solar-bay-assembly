#!/usr/bin/env python3
r"""rover_cell.py: rover-cell's P0 KPIs at a commit (kpi/README.md).

    python3 kpi/rover_cell.py [--kpi cycle_s|failures_per_bay] TREE

TREE is a checkout of the commit to measure. Reads TREE's rover_cell/versions.json,
takes the chosen version of direction rover-cell (the newest with status
"chosen", as ChosenLayout does), reads the `measures` of its scores file and the
lower bound for its layout, rover_cell/bound/<layout>.json, and prints JSON lines
{"kpi", "series", "value", "note"}:

  cycle_s           series chosen: the scorecard's cycle_s of the chosen layout
                    series bound:  the lower bound on cycle_s for that layout
  failures_per_bay  series chosen: the scorecard's failures_per_bay

A bound file holds the bound's inputs, not its value (true of every file up to
run 148). Then the bound is computed by the bound's own program, cycle_bound,
built from TREE with Bazel (about a minute on a cold container with the shared
cache; under a second for the rest), and the note says so. A file with a
top-level "bound_s" (a number, or {"value": number}) is read as it stands.

Nothing is printed when TREE has no chosen rover-cell version, and nothing for a
series without a value (a measure with value null, no bound file). Exit 0 also
then; 1 only when something it needs fails (a file it names is missing or bad,
the bound's program does not build or run).
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time

DIRECTION = "rover-cell"
KPIS = ("cycle_s", "failures_per_bay")
BOUND_TARGET = "//rover_cell/bound:cycle_bound"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chosen_version(tree):
    """The newest version of direction rover-cell with status chosen, or None."""
    path = os.path.join(tree, "rover_cell", "versions.json")
    if not os.path.isfile(path):
        return None
    chosen = [v for v in load(path).get("versions", [])
              if v.get("direction") == DIRECTION and v.get("status") == "chosen"]
    return chosen[-1] if chosen else None


def layout_name(version):
    lay = version.get("layout")
    path = lay.get("path") if isinstance(lay, dict) else lay
    if not isinstance(path, str) or not path:
        raise SystemExit("rover_cell.py: version %s names no layout" % version.get("id"))
    return os.path.splitext(os.path.basename(path))[0]


def measures(tree, version):
    scores = version.get("scores")
    if not isinstance(scores, str):
        raise SystemExit("rover_cell.py: version %s names no scores file" % version.get("id"))
    return {m["name"]: m for m in load(os.path.join(tree, scores)).get("measures", [])}


def committed_bound(params):
    b = params.get("bound_s")
    if isinstance(b, dict):
        b = b.get("value")
    return float(b) if isinstance(b, (int, float)) and not isinstance(b, bool) else None


def computed_bound(tree, params_path, bazel, prog=None):
    """bound_s as cycle_bound prints it: built from TREE with Bazel, or the
    program given (a cycle_bound already built from TREE, as the test has)."""
    t0 = time.monotonic()
    if prog is None:
        subprocess.run([bazel, "--max_idle_secs=60", "build", "--config=opt", "--config=agent",
                        BOUND_TARGET], cwd=tree, check=True, stdout=sys.stderr,
                       stderr=sys.stderr, stdin=subprocess.DEVNULL)
        prog = os.path.join(tree, "bazel-bin", "rover_cell", "bound", "cycle_bound")
    p = subprocess.run([prog, params_path], cwd=tree, check=True, stdout=subprocess.PIPE,
                       text=True, stdin=subprocess.DEVNULL)
    m = re.search(r"^bound_s ([0-9.eE+-]+)$", p.stdout, re.M)
    if not m:
        raise SystemExit("rover_cell.py: cycle_bound printed no bound_s line")
    print("rover_cell.py: bound_s %s by cycle_bound in %.1f s" % (m.group(1), time.monotonic() - t0),
          file=sys.stderr)
    return float(m.group(1))


def lines(tree, want, bazel, prog=None):
    """The (kpi, series, value, note) of TREE, of the KPIs in want."""
    version = chosen_version(tree)
    if version is None:
        return []
    name, vid = layout_name(version), version.get("id")
    ms = measures(tree, version)
    out = []
    for kpi in KPIS:
        m = ms.get(kpi)
        if kpi in want and m is not None and isinstance(m.get("value"), (int, float)):
            out.append((kpi, "chosen", float(m["value"]), "%s %s, scores %s" % (
                vid, name, m.get("known", ""))))
    if "cycle_s" in want:
        bound_path = os.path.join(tree, "rover_cell", "bound", name + ".json")
        if os.path.isfile(bound_path):
            params = load(bound_path)
            value = committed_bound(params)
            if value is not None:
                note = "bound of %s as its committed file holds it" % name
            else:
                value = computed_bound(tree, bound_path, bazel, prog)
                note = "bound of %s computed by TREE's cycle_bound (the file holds its inputs)" % name
            out.append(("cycle_s", "bound", value, note))
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("--bazel", default=os.environ.get("BAZEL", "bazel"))
    ap.add_argument("--cycle-bound", default=None,
                    help="a cycle_bound built from TREE, in place of building it")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    want = [a.kpi] if a.kpi else list(KPIS)
    try:
        got = lines(os.path.abspath(a.tree), want, a.bazel, a.cycle_bound)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print("rover_cell.py: %s" % e, file=sys.stderr)
        return 1
    for kpi, series, value, note in got:
        print(json.dumps({"kpi": kpi, "series": series, "value": value, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
