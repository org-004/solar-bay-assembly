"""The field-placement program's KPIs (task 200) for a checkout TREE:

    python3 kpi/field_placement.py [--kpi placed_s|placed_ok|placement_faults_per_1000|...] TREE

placed_s (P0): seconds per bay placed, from the rover stopped in the aisle beside the
bay's position (the entry, driven in the scene since task 215) to its release of the bay, simulated at TREE by
`placement_sweep --mix`: one bay of each size of SIZES (today 8 and 9 modules) placed
by one controller on the baseline draw (zero errors, 300 kN/m tyres), the mean of
their seconds; the note gives it without the entry. Every KPI is one number (the
owner, 2026-12-07): placing every size is a requirement, not a figure, so a size
whose placement fails a gate or a limit leaves no line. TREE's placement_sweep is built with Bazel
(about 15 s with the shared build cache) and both placements take about 30 s on two
cores (task 215: about 130 s on four, the entries driven and the replayed comparison beside them). A tree from before task 200 (no --mix) is measured with `--baseline` and
`--baseline --bay 8` (task 181 on; before it the 9-module bay alone), counted by
the gates alone.

placed_ok (P0, beside it): the share of draws placed within every gate and every
limit, over all the draws of every size, from the committed sweep record
field_placement/records/mix_sweep.txt (`placement_sweep --mix --sweep 100` at
300 kN/m, seed 1; the weekly //field_placement:mix_sweep_weekly_test holds it equal
to a fresh run). A size missing from the record leaves no line.

placement_faults_per_1000 (P0, the measure since 2026-12-09; task 414): faults per 1,000
bays placed over the mix, from the committed count field_placement/records/fault_count.txt
(`fault_count --bays N`: both types on every draw of one population of sites, the spreads
of field_placement/faults/spreads.csv; a fault is a bay not placed within every gate and
limit); the note gives the bays counted of each type and the share needing a person, or
"fewer than 3 in N" when there are none. Nothing for a record counted at zero or scaled
spreads. Beside it, the gates and the share the rover sets, each from the same record or
the envelope: placement_gate_s, the mean seconds a bay over the mix over the count's draws
(gate < 15.0 s, pass or fail in the note); rover_mass_gate, the rover without its bay
(interfaces/rover_envelope.json mass_counted, gate <= 2,600 kg); rover_sets_share, the
share of the count's bays the rover sets without a person (%); and (P1)
placement_assumed_spreads, the table's drawn rows whose basis is ours, the note naming
what the simulation leaves out. placed_ok (task 200) is retired by task 414: the count
judges the same gates and limits over one population of sourced spreads; placed_ok's
100-draw sweep at 300 kN/m stays in the tree as a record (read for old trees).

Prints one JSON object a line ({"kpi", "series", "value", "note"}, kpi/README.md);
nothing for a KPI TREE has no value for. Exit 0, or 1 when a command failed.
"""

import argparse
import json
import os
import re
import subprocess
import sys

KPIS = (
    "placed_s",
    "placed_ok",
    "placement_faults_per_1000",
    "placement_gate_s",
    "rover_mass_gate",
    "rover_sets_share",
    "placement_assumed_spreads",
)
RECORD = os.path.join("field_placement", "records", "mix_sweep.txt")
COUNT = os.path.join("field_placement", "records", "fault_count.txt")
ENVELOPE = os.path.join("interfaces", "rover_envelope.json")
GATE_S, GATE_KG = 15.0, 2600.0
LEFT_OUT = "wind, mud, damaged tubes, sun, drive post lean, rover leaving, grip slip"
SOURCE = os.path.join("field_placement", "placement_sweep.cc")
SIZES = ("9", "8")  # the bay sizes the controller must place, in modules
ENTRY_S = 5.60  # only to read a tree from before task 200, whose --baseline prints it too


def log(msg):
    print("field_placement.py: " + msg, file=sys.stderr)


def build(tree, bazel):
    subprocess.run(
        [
            bazel,
            "--max_idle_secs=60",
            "build",
            "--config=opt",
            "--config=agent",
            "//field_placement:placement_sweep",
        ],
        cwd=tree,
        check=True,
        stdout=sys.stderr,
        stderr=sys.stderr,
        stdin=subprocess.DEVNULL,
    )
    return os.path.join(tree, "bazel-bin", "field_placement", "placement_sweep")


def sweep(prog, tree, args):
    log("placement_sweep " + " ".join(args))
    p = subprocess.run(
        [prog] + args, cwd=tree, stdout=subprocess.PIPE, text=True, stdin=subprocess.DEVNULL
    )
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
        return {
            m: (got[m]["placed_s"], got[m]["release_s"])
            for m in ("9", "8")
            if m in got and got[m].get("within") == 1
        }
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
    if not got or any(m not in got for m in SIZES):
        return []
    n = len(SIZES)
    return [
        (
            "placed_s",
            "mix",
            round(sum(got[m][0] for m in SIZES) / n, 4),
            "%.3f s without the entry; %d bays" % (sum(got[m][1] for m in SIZES) / n, n),
        )
    ]


def placed_ok(tree):
    path = os.path.join(tree, RECORD)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        got = measure_lines(f.read())
    sweeps = [got.get(("sweep", m)) for m in SIZES]
    if not all(s and s.get("draws", 0) > 0 for s in sweeps):
        return []
    within, draws = sum(s["within"] for s in sweeps), sum(s["draws"] for s in sweeps)
    return [
        (
            "placed_ok",
            "mix",
            round(within / draws, 6),
            "%d of %d draws (seed %d)" % (within, draws, sweeps[0]["seed"]),
        )
    ]


def count(tree):
    """The committed fault count's `measure faults` lines: {key: {field: value}}, key "9",
    "8", "mix", "assumed" or "zero"; None without one, or for one at zero or scaled spreads."""
    path = os.path.join(tree, COUNT)
    if not os.path.isfile(path):
        return None
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            w = line.split()
            if len(w) < 3 or w[:2] != ["measure", "faults"]:
                continue
            if w[2] == "type":
                key, rest = w[3], w[4:]
            else:
                key, rest = w[2], w[3:]
            vals = {}
            for i in range(0, len(rest) - 1, 2):
                try:
                    vals[rest[i]] = float(rest[i + 1])
                except ValueError:
                    vals[rest[i]] = rest[i + 1]
            out[key] = vals
    if "mix" not in out or out.get("zero", {}).get("zero") or out.get("zero", {}).get("scaled"):
        return None
    return out


def faults(tree, want):
    got = count(tree)
    if got is None:
        return []
    mix, lines = got["mix"], []
    n9, n8 = int(got.get("9", {}).get("bays", 0)), int(got.get("8", {}).get("bays", 0))
    if "placement_faults_per_1000" in want:
        f = int(mix["faulted"])
        note = (
            "%d faults over %d bays (%d of 9, %d of 8); %.1f %% need a person"
            % (f, mix["bays"], n9, n8, 100 * mix["person_share"])
            if f
            else "0 faults: fewer than 3 in %d bays (%d of 9, %d of 8)" % (mix["bays"], n9, n8)
        )
        lines.append(("placement_faults_per_1000", "mix", round(mix["per_1000"], 4), note))
    if "placement_gate_s" in want:
        s = mix["placed_s"]
        lines.append(
            (
                "placement_gate_s",
                "mix",
                round(s, 4),
                "gate < %.1f s: %s; mean over the count's %d bays placed"
                % (
                    GATE_S,
                    "pass" if s < GATE_S else "FAIL",
                    int(got["9"]["placed"] + got["8"]["placed"]),
                ),
            )
        )
    if "rover_sets_share" in want:
        lines.append(
            (
                "rover_sets_share",
                "mix",
                round(100 * (1 - mix["person_share"]), 4),
                "%d of %d bays of the count need a person" % (mix["person"], mix["bays"]),
            )
        )
    if "placement_assumed_spreads" in want and "assumed" in got:
        a = got["assumed"]
        lines.append(
            (
                "placement_assumed_spreads",
                "mix",
                int(a["rows_ours"]),
                "%d of %d rows ours; left out: %s" % (a["rows_ours"], a["rows"], LEFT_OUT),
            )
        )
    return lines


def rover_mass(tree):
    path = os.path.join(tree, ENVELOPE)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        env = json.load(f)
    rows = [
        r for r in env.get("fields", []) if isinstance(r, dict) and r.get("name") == "mass_counted"
    ]
    if not rows or not isinstance(rows[0].get("value"), (int, float)):
        return []
    kg = float(rows[0]["value"])
    return [
        (
            "rover_mass_gate",
            "mix",
            kg,
            "gate <= %.0f kg: %s; the rover without its bay, everything counted"
            % (GATE_KG, "pass" if kg <= GATE_KG else "FAIL"),
        )
    ]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("--bazel", default=os.environ.get("BAZEL", "bazel"))
    ap.add_argument(
        "--placement-sweep",
        default=None,
        help="a placement_sweep built from TREE (the test's; otherwise built with Bazel)",
    )
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    try:
        lines = []
        if a.kpi in (None, "placed_s"):
            lines += placed_s(tree, a.bazel, a.placement_sweep)
        if a.kpi in (None, "placed_ok"):
            lines += placed_ok(tree)
        lines += faults(tree, KPIS if a.kpi is None else (a.kpi,))
        if a.kpi in (None, "rover_mass_gate"):
            lines += rover_mass(tree)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        log("failed: %s" % e)
        return 1
    for kpi, series, value, note in lines:
        print(json.dumps({"kpi": kpi, "series": series, "value": value, "note": note}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
