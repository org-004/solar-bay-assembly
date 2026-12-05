#!/usr/bin/env python3
r"""rover_cell.py: rover-cell's P0 KPIs at a commit (kpi/README.md).

    python3 kpi/rover_cell.py [--kpi s_per_module|failures_per_bay|assumed_s|changeover_s|torque_ratio] TREE

TREE is a checkout of the commit to measure. Reads TREE's rover_cell/versions.json,
takes the chosen version of direction rover-cell (the newest with status
"chosen", as ChosenLayout does) and its two types of bay: the 9-module layout
(the version's "layout" and "scores") and, from task 197 on, the 8-module one
(its "m8": {"layout", "plan", "scores"}). Reads the `measures` of each scores
file and the lower bound of each layout, rover_cell/bound/<layout>.json, and
prints JSON lines {"kpi", "series", "value", "note"}:

  s_per_module      the owner's mix (2026-12-04): three bays of 8 modules and three
                    of 9 back to back, all the seconds over all 51 modules
    series mix:   (cycle_s at 8 + cycle_s at 9) / 17
    series m8:    cycle_s at 8 / 8
    series m9:    cycle_s at 9 / 9
    series bound: (bound at 8 + bound at 9) / 17
  changeover_s      what the cell does by itself to change from one type of bay
                    to the other, in seconds (run 206): the 9-module layout's
                    card's mix measures changeover_s_9to8 and changeover_s_8to9,
                    from the committed mixed run plans/mixed/<layout>_mix
    series 9to8, 8to9: the interval of the first bay of the new type less
                    that type's steady interval (layout/scorecard.md)
  failures_per_bay  the scorecard's failures_per_bay
    series mix:   the mean of the two types' (a bay over the six bays)
    series m8, m9: each type's
  assumed_s         P1 (task 205): seconds of bay 0's critical path that rest on a
                    process time with no source but our estimate, the scores file's
                    process.critical_assumed_s (layout/scorecard.md, "Process seconds")
    series m9, m8: each type's (a scores file without a process block: nothing)
  torque_ratio      P1 (task 199), beside s_per_module: the scores file's gate
                    motor_torque_ratio, the worst demand of torque over a motor's
                    limit by inverse dynamics over every gated arm (every arm since
                    task 220), joint and segment of the plan (layout/scorecard.md,
                    "The motor torque gate"); a chosen version holds at most the
                    gate's limit (1.0 less physics' measured excess since task 220)
    series m9, m8: each type's (a scores file without the gate: nothing)

A version without one of the two types (every version before task 197) has no
mix: nothing for series mix and bound, and the type it has is still printed.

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
KPIS = ("s_per_module", "failures_per_bay", "assumed_s", "changeover_s", "torque_ratio")
TORQUE_GATE = "motor_torque_ratio"
BOUND_TARGET = "//rover_cell/bound:cycle_bound"
MODULES = {"m8": 8, "m9": 9}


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


def layout_name(entry, vid):
    lay = entry.get("layout")
    path = lay.get("path") if isinstance(lay, dict) else lay
    if not isinstance(path, str) or not path:
        raise SystemExit("rover_cell.py: version %s names no layout" % vid)
    return os.path.splitext(os.path.basename(path))[0]


def card(tree, entry, vid):
    scores = entry.get("scores")
    if not isinstance(scores, str):
        raise SystemExit("rover_cell.py: version %s names no scores file" % vid)
    return load(os.path.join(tree, scores))


def types(tree, version):
    """{"m9": (layout, measures, card), "m8": ...} of the types the version carries."""
    vid = version.get("id")
    out = {}
    for t, entry in (("m9", version), ("m8", version.get("m8"))):
        if isinstance(entry, dict):
            c = card(tree, entry, vid)
            out[t] = (layout_name(entry, vid), {m["name"]: m for m in c.get("measures", [])}, c)
    return out


def value(ms, name):
    v = ms.get(name, {}).get("value")
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def committed_bound(params):
    b = params.get("bound_s")
    if isinstance(b, dict):
        b = b.get("value")
    return float(b) if isinstance(b, (int, float)) and not isinstance(b, bool) else None


class Bounds:
    """bound_s of a layout's bound file: as the file holds it, or as cycle_bound
    prints it, built from TREE with Bazel once (or the program given, a
    cycle_bound already built from TREE, as the test has)."""

    def __init__(self, tree, bazel, prog=None):
        self.tree, self.bazel, self.prog = tree, bazel, prog
        self.computed = False

    def of(self, name):
        path = os.path.join(self.tree, "rover_cell", "bound", name + ".json")
        if not os.path.isfile(path):
            return None
        held = committed_bound(load(path))
        if held is not None:
            return held
        self.computed = True
        t0 = time.monotonic()
        if self.prog is None:
            subprocess.run([self.bazel, "--max_idle_secs=60", "build", "--config=opt", "--config=agent",
                            BOUND_TARGET], cwd=self.tree, check=True, stdout=sys.stderr,
                           stderr=sys.stderr, stdin=subprocess.DEVNULL)
            self.prog = os.path.join(self.tree, "bazel-bin", "rover_cell", "bound", "cycle_bound")
        p = subprocess.run([self.prog, path], cwd=self.tree, check=True, stdout=subprocess.PIPE,
                           text=True, stdin=subprocess.DEVNULL)
        m = re.search(r"^bound_s ([0-9.eE+-]+)$", p.stdout, re.M)
        if not m:
            raise SystemExit("rover_cell.py: cycle_bound printed no bound_s line")
        print("rover_cell.py: bound_s of %s %s by cycle_bound in %.1f s" % (
            name, m.group(1), time.monotonic() - t0), file=sys.stderr)
        return float(m.group(1))


def lines(tree, want, bazel, prog=None):
    """The (kpi, series, value, note) of TREE, of the KPIs in want."""
    version = chosen_version(tree)
    if version is None:
        return []
    vid = version.get("id")
    have = types(tree, version)
    out = []
    if "s_per_module" in want:
        cycle = {t: value(ms, "cycle_s") for t, (_, ms, _) in have.items()}
        cycle = {t: c for t, c in cycle.items() if c is not None}
        if len(cycle) == 2:
            out.append(("s_per_module", "mix", round((cycle["m8"] + cycle["m9"]) / 17.0, 6),
                        "%s: (cycle_s %.2f at 8 + %.2f at 9) / 17, three bays of each" % (
                            vid, cycle["m8"], cycle["m9"])))
        for t in ("m8", "m9"):
            if t in cycle:
                out.append(("s_per_module", t, round(cycle[t] / MODULES[t], 6),
                            "%s %s: cycle_s %.2f / %d" % (vid, have[t][0], cycle[t], MODULES[t])))
        if len(cycle) == 2:
            bounds = Bounds(tree, bazel, prog)
            b = {t: bounds.of(have[t][0]) for t in ("m8", "m9")}
            if None not in b.values():
                how = "cycle_bound of TREE" if bounds.computed else "the bound files"
                out.append(("s_per_module", "bound", round((b["m8"] + b["m9"]) / 17.0, 6),
                            "%s: (bound %.2f at 8 + %.2f at 9) / 17, by %s" % (vid, b["m8"], b["m9"], how)))
    if "changeover_s" in want and "m8" in have:
        card = load(os.path.join(tree, version["scores"]))
        mix = {m["name"]: m for m in (card.get("mix") or {}).get("measures", [])}
        for series in ("9to8", "8to9"):
            v = value(mix, "changeover_s_" + series)
            if v is not None:
                out.append(("changeover_s", series, round(v, 6), "%s %s_mix: %.2f s, %s" % (
                    vid, have["m9"][0], v, "first bay of the new type less its steady interval")))
    if "failures_per_bay" in want:
        f = {t: value(ms, "failures_per_bay") for t, (_, ms, _) in have.items()}
        f = {t: x for t, x in f.items() if x is not None}
        if len(f) == 2:
            out.append(("failures_per_bay", "mix", round((f["m8"] + f["m9"]) / 2.0, 6),
                        "%s: the mean a bay over three bays of 8 and three of 9, modelled" % vid))
        for t in ("m8", "m9"):
            if t in f:
                out.append(("failures_per_bay", t, f[t], "%s %s, scores modelled" % (vid, have[t][0])))
    if "assumed_s" in want:
        for t in ("m9", "m8"):
            if t not in have:
                continue
            p = have[t][2].get("process")
            v = p.get("critical_assumed_s") if isinstance(p, dict) else None
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(("assumed_s", t, round(float(v), 6),
                            "%s %s: bay 0's critical %.2f s, %.2f assumed; all %.2f, %.2f assumed" % (
                                vid, have[t][0], p["critical_s"], v, p["all_s"], p["all_assumed_s"])))
    if "torque_ratio" in want:
        for t in ("m9", "m8"):
            if t not in have:
                continue
            g = [g for g in have[t][2].get("gates", []) if g.get("name") == TORQUE_GATE]
            v = g[0].get("figure") if g else None
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                where = re.search(r"bays: (\S+ \S+), step (\d+)", g[0].get("basis", ""))
                out.append(("torque_ratio", t, round(float(v), 6), "%s %s: %s%s, %s" % (
                    vid, have[t][0], "%s step %s" % where.groups() if where else "worst",
                    "" if g[0].get("pass") else " FAIL",
                    "inverse dynamics, limit %g" % g[0].get("limit", 1.0))))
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
    for kpi, series, val, note in got:
        print(json.dumps({"kpi": kpi, "series": series, "value": val, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
