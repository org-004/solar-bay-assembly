"""The field-placement program's KPIs (task 200) for a checkout TREE:

    python3 kpi/field_placement.py [--kpi placed_s|placed_ok] TREE

placed_s (P0): seconds per bay placed, from the rover stopped in the aisle beside the
bay's position (the entry, driven in the scene since task 215) to its release of the bay, simulated at TREE by
`placement_sweep --mix`: the bays of 8 and 9 modules placed by one controller on the
baseline draw (zero errors, 300 kN/m tyres). Series mix (the mean of the two types),
m8 and m9; the notes give the seconds without the entry, the worse type and
(s8 + s9) / 17, the seconds a module. A type whose placement fails a gate or a limit
prints no line, and then there is no mix. TREE's placement_sweep is built with Bazel
(about 15 s with the shared build cache) and both placements take about 30 s on two
cores (task 215: about 130 s on four, the entries driven and the replayed comparison beside them). A tree from before task 200 (no --mix) is measured with `--baseline` and
`--baseline --bay 8` (task 181 on; before it the 9-module bay alone), counted by
the gates alone.

placed_ok (P0, beside it): the share of draws placed within every gate and every
limit, for each type, from the committed sweep record
field_placement/records/mix_sweep.txt (`placement_sweep --mix --sweep 100` at
300 kN/m, seed 1; the weekly //field_placement:mix_sweep_weekly_test holds it equal
to a fresh run). Series mix (the mean of the two shares), m8, m9.

Prints one JSON object a line ({"kpi", "series", "value", "note"}, kpi/README.md);
nothing for a KPI TREE has no value for. Exit 0, or 1 when a command failed.
"""

import argparse
import json
import os
import re
import subprocess
import sys

KPIS = ("placed_s", "placed_ok")
RECORD = os.path.join("field_placement", "records", "mix_sweep.txt")
SOURCE = os.path.join("field_placement", "placement_sweep.cc")
ENTRY_S = 5.60  # only to read a tree from before task 200, whose --baseline prints it too


def log(msg):
    print("field_placement.py: " + msg, file=sys.stderr)


def build(tree, bazel):
    subprocess.run([bazel, "--max_idle_secs=60", "build", "--config=opt", "--config=agent",
                    "//field_placement:placement_sweep"], cwd=tree, check=True,
                   stdout=sys.stderr, stderr=sys.stderr, stdin=subprocess.DEVNULL)
    return os.path.join(tree, "bazel-bin", "field_placement", "placement_sweep")


def sweep(prog, tree, args):
    log("placement_sweep " + " ".join(args))
    p = subprocess.run([prog] + args, cwd=tree, stdout=subprocess.PIPE, text=True,
                       stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout


def measure_lines(text):
    """The `measure ...` lines of placement_sweep --mix: {key: {field: value}}, key
    "9", "8", "mix", or ("sweep", "9") and ("sweep", "8")."""
    out = {}
    for line in text.splitlines():
        w = line.split()
        if not w or w[0] != "measure":
            continue
        if w[1] == "bay":
            key, rest = w[2], w[3:]
        elif w[1] == "sweep" and w[2] == "bay":
            key, rest = ("sweep", w[3]), w[4:]
        else:
            key, rest = w[1], w[2:]
        out[key] = {rest[i]: float(rest[i + 1]) for i in range(0, len(rest) - 1, 2)}
    return out


def placements(tree, bazel, prog):
    """{modules: (placed_s, release_s)} for each type placed within every gate (and
    limit, with --mix) at TREE, or None when TREE has no placement_sweep."""
    src = os.path.join(tree, SOURCE)
    if not os.path.isfile(src):
        return None
    with open(src, encoding="utf-8") as f:
        text = f.read()
    if "--baseline" not in text:
        return None
    prog = prog or build(tree, bazel)
    if '"--mix"' in text:
        rc, out = sweep(prog, tree, ["--mix"])
        if rc not in (0, 1):
            raise subprocess.CalledProcessError(rc, "placement_sweep --mix")
        got = measure_lines(out)
        return {m: (got[m]["placed_s"], got[m]["release_s"]) for m in ("9", "8")
                if m in got and got[m].get("within") == 1}
    res = {}
    for m, extra in (("9", []), ("8", ["--bay", "8"])):
        if extra and '"--bay"' not in text:
            continue
        rc, out = sweep(prog, tree, ["--baseline"] + extra)
        release = re.search(r"^total\s+([0-9.]+)", out, re.M)
        if rc == 0 and release and re.search(r"counts yes", out):
            r = float(release.group(1))
            placed = re.search(r"^TOTAL\s+([0-9.]+)", out, re.M)
            res[m] = (float(placed.group(1)) if placed else r + ENTRY_S, r)
    return res


def placed_s(tree, bazel, prog):
    got = placements(tree, bazel, prog)
    if not got:
        return []
    lines = []
    if "8" in got and "9" in got:
        s8, s9 = got["8"][0], got["9"][0]
        mix = round((s8 + s9) / 2, 4)
        worse = "9" if s9 >= s8 else "8"
        lines.append(("placed_s", "mix", mix, "%.3f s without the entry; worse m%s %.3f s; %.4f s a module"
                      % ((got["8"][1] + got["9"][1]) / 2, worse, got[worse][0], (s8 + s9) / 17)))
    for m in ("8", "9"):
        if m in got:
            lines.append(("placed_s", "m" + m, round(got[m][0], 4),
                          "%.3f s without the entry, %.4f s a module" % (got[m][1], got[m][0] / int(m))))
    return lines


def placed_ok(tree):
    path = os.path.join(tree, RECORD)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        got = measure_lines(f.read())
    share = {}
    for m in ("8", "9"):
        s = got.get(("sweep", m))
        if s and s.get("draws", 0) > 0:
            share[m] = (s["within"] / s["draws"], s)
    lines = []
    if len(share) == 2:
        lines.append(("placed_ok", "mix", round((share["8"][0] + share["9"][0]) / 2, 6),
                      "mean of the two types' shares"))
    for m in ("8", "9"):
        if m in share:
            s = share[m][1]
            lines.append(("placed_ok", "m" + m, round(share[m][0], 6),
                          "%d of %d draws (seed %d); median %.3f s, p95 %.3f s without the entry"
                          % (s["within"], s["draws"], s["seed"], s["median_s"], s["p95_s"])))
    return lines


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("--bazel", default=os.environ.get("BAZEL", "bazel"))
    ap.add_argument("--placement-sweep", default=None,
                    help="a placement_sweep built from TREE (the test's; otherwise built with Bazel)")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    try:
        lines = []
        if a.kpi in (None, "placed_s"):
            lines += placed_s(tree, a.bazel, a.placement_sweep)
        if a.kpi in (None, "placed_ok"):
            lines += placed_ok(tree)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        log("failed: %s" % e)
        return 1
    for kpi, series, value, note in lines:
        print(json.dumps({"kpi": kpi, "series": series, "value": value, "note": note}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
