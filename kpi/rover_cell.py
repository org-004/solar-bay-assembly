#!/usr/bin/env python3
r"""rover_cell.py: rover-cell's KPIs at a commit (kpi/README.md).

    python3 kpi/rover_cell.py [--kpi s_per_module|assumed_s|torque_ratio|faults_per_1000|assumed_spreads] TREE

TREE is a checkout of the commit to measure. Reads TREE's rover_cell/versions.json,
takes the chosen version of direction rover-cell (the newest with status
"chosen", as ChosenLayout does) and the bays of the test set it is measured on:
three bays back to back of each bay type of TEST_SET, today 8 and 9 modules (the
9-module layout is the version's "layout" and "scores"; the 8-module one, from
task 197 on, its "m8": {"layout", "plan", "scores"}). Every KPI is one number over
the whole test set (the owner, 2026-12-07): building every type is a requirement
of the design, not a figure. A version that lacks a type of the test set has no
value. Prints JSON lines {"kpi", "series": "mix", "value", "note"}:

  s_per_module      all the seconds over all the modules of the test set:
                    sum of cycle_s over the types / sum of their modules
  assumed_s         P1 (task 205): seconds of bay 0's critical path that rest on a
                    process time with no source but our estimate, the scores file's
                    process.critical_assumed_s (layout/scorecard.md, "Process
                    seconds"), a module as s_per_module counts it: their sum over
                    the types / the sum of the modules
  torque_ratio      P1 (task 199): the scores file's gate motor_torque_ratio, the
                    worst demand of torque over a motor's limit by inverse dynamics
                    over every gated arm, joint and segment (layout/scorecard.md,
                    "The motor torque gate"), the worst over the types
  faults_per_1000   P0 (task 410): the committed fault count of the chosen
                    layout, rover_cell/faults/<layout>.json (physics/fault_count.h:
                    both types in physics with the world disturbed), its
                    faults_per_1000 and, in the note, the modules it was counted
                    over ("fewer than 3 in N" when it found none); nothing when
                    the record is not of the chosen version's layout file.
                    Task 506: the note opens "STALE counted at <commit> before
                    <file> changed" while the record predates a file it was
                    counted from (rover_cell/faults/stamps.json), until the
                    faults job on main has counted it again
  assumed_spreads   P1 (task 410): the same record's disturbance rows whose
                    basis is ours, and in the note what physics leaves out

Task 509: the notes of s_per_module, assumed_s and torque_ratio open "STALE
<layout> computed at <commit> before <file> changed" while one of the chosen
version's cards predates a file it was computed from (rover_cell/scores_stamps.json),
until the scores job on main has computed it again.

Read from the files alone, no build. Nothing is printed when TREE has no chosen
rover-cell version, or for a KPI one of whose types has no value. Exit 0 also
then; 1 only when a file it names is missing or bad.
"""

import argparse
import hashlib
import json
import os
import re
import sys

DIRECTION = "rover-cell"
KPIS = ("s_per_module", "assumed_s", "torque_ratio", "faults_per_1000", "assumed_spreads")
TORQUE_GATE = "motor_torque_ratio"
# The bay types of the test set and their modules; "m9" is the version itself.
TEST_SET = {"m9": 9, "m8": 8}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chosen_version(tree):
    """The newest version of direction rover-cell with status chosen, or None."""
    path = os.path.join(tree, "rover_cell", "versions.json")
    if not os.path.isfile(path):
        return None
    chosen = [
        v
        for v in load(path).get("versions", [])
        if v.get("direction") == DIRECTION and v.get("status") == "chosen"
    ]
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


def number(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def over_types(have, get):
    """{type: value} of every type of the test set, or None when one lacks it."""
    got = {t: number(get(*have[t])) if t in have else None for t in TEST_SET}
    return None if None in got.values() else got


def lines(tree, want):
    """The (kpi, series, value, note) of TREE, of the KPIs in want."""
    version = chosen_version(tree)
    if version is None:
        return []
    vid = version.get("id")
    have = types(tree, version)
    modules = sum(TEST_SET.values())
    bays = "%d bays, %d modules" % (3 * len(TEST_SET), 3 * modules)
    out = []
    stale = card_stale(tree, [have[t][0] for t in sorted(have)])
    mark = ("STALE " + stale + "; ") if stale else ""
    if "s_per_module" in want:
        got = over_types(have, lambda _, ms, __: value(ms, "cycle_s"))
        if got:
            out.append(
                (
                    "s_per_module",
                    "mix",
                    round(sum(got.values()) / modules, 6),
                    mark + "%s: all the seconds over all the modules, %s" % (vid, bays),
                )
            )
    if "assumed_s" in want:
        got = over_types(have, lambda _, __, c: (c.get("process") or {}).get("critical_assumed_s"))
        if got:
            out.append(
                (
                    "assumed_s",
                    "mix",
                    round(sum(got.values()) / modules, 6),
                    mark + "%s: critical path seconds assumed, %s" % (vid, bays),
                )
            )
    if "torque_ratio" in want:
        gate = lambda c: ([g for g in c.get("gates", []) if g.get("name") == TORQUE_GATE] or [{}])[
            0
        ]
        got = over_types(have, lambda _, __, c: gate(c).get("figure"))
        if got:
            worst = max(TEST_SET, key=lambda t: got[t])
            g = gate(have[worst][2])
            where = re.search(r"bays: (\S+ \S+), step (\d+)", g.get("basis", ""))
            out.append(
                (
                    "torque_ratio",
                    "mix",
                    round(got[worst], 6),
                    mark
                    + "%s: %s%s, limit %g"
                    % (
                        vid,
                        "%s step %s" % where.groups() if where else "worst",
                        "" if g.get("pass") else " FAIL",
                        g.get("limit", 1.0),
                    ),
                )
            )
    if "faults_per_1000" in want or "assumed_spreads" in want:
        record = fault_record(tree, version)
        if record is not None and "faults_per_1000" in want:
            n = record.get("faults_total", 0)
            none = record.get("if_none")
            note = (
                "%s: %s, both bay types" % (vid, none)
                if none
                else "%s: %d faults over %d modules, both bay types; %d stop the line"
                % (vid, n, record.get("modules", 0), record.get("line_stops", 0))
            )
            stale = fault_stale(tree, layout_name(version, vid))
            if stale:
                note = "STALE " + stale + "; " + note
            out.append(("faults_per_1000", "mix", number(record.get("faults_per_1000")), note))
        if record is not None and "assumed_spreads" in want:
            a = record.get("assumed_spreads", {})
            out.append(
                (
                    "assumed_spreads",
                    "mix",
                    number(a.get("rows_ours")),
                    "%s: %s of %s rows ours; left out: %s"
                    % (
                        vid,
                        a.get("rows_ours"),
                        a.get("rows"),
                        ", ".join(a.get("left_out_rows", []) + a.get("left_out_kinds", [])),
                    ),
                )
            )
    return out


def fault_stale(tree, name):
    """Task 506: "counted at <commit>, before <file> changed" when the chosen record predates a file it was
    counted from (rover_cell/faults/stamps.json, written by the faults job on main, tools/publish/faults.py),
    until the job's re-count lands; None when it does not, or when no stamp or input can tell."""
    return stamp_stale(
        tree,
        "rover_cell/faults/stamps.json",
        "records",
        "rover_cell/faults/" + name + ".json",
        name,
        "counted",
        "the record",
    )


def card_stale(tree, names):
    """Task 509: "computed at <commit> before <file> changed" when one of the chosen version's cards predates a
    file it was computed from (rover_cell/scores_stamps.json, written by the scores job on main,
    tools/publish/scores.py), until the job's computation lands; None when none does or nothing can tell."""
    for name in names:
        why = stamp_stale(
            tree,
            "rover_cell/scores_stamps.json",
            "cards",
            "rover_cell/scores/" + name + ".json",
            name,
            "computed",
            "the card",
        )
        if why:
            return name + " " + why
    return None


def stamp_stale(tree, stamps, section, output, name, verb, itself):
    path = os.path.join(tree, stamps)
    if not os.path.isfile(path):
        return None
    entry = (load(path).get(section) or {}).get(name) or {}
    moved = []
    for rel, h in sorted((entry.get("inputs") or {}).items()):
        p = os.path.join(tree, rel)
        if not os.path.isfile(p):
            return None  # a tree without every input (a test's runfiles): it cannot tell
        with open(p, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest()[:16] != h:
                moved.append(os.path.basename(rel))
    rec = os.path.join(tree, output)
    if not moved and entry.get("output") and os.path.isfile(rec):
        with open(rec, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest()[:16] != entry["output"]:
                moved.append(itself)
    if not moved:
        return None
    return "%s at %s before %s%s changed" % (
        verb,
        entry.get("commit"),
        moved[0],
        " +%d" % (len(moved) - 1) if len(moved) > 1 else "",
    )


def fault_record(tree, version):
    """The committed fault count of the chosen version's layout, or None when there is none
    or it was counted on another layout file."""
    name = layout_name(version, version.get("id"))
    path = os.path.join(tree, "rover_cell", "faults", name + ".json")
    if not os.path.isfile(path):
        return None
    record = load(path)
    lay = version.get("layout")
    sha = lay.get("sha256") if isinstance(lay, dict) else None
    types = record.get("types") or [{}]
    if record.get("layout") != name or (sha and types[0].get("layout_sha256") != sha):
        return None
    if record.get("zero") or record.get("scale") or record.get("fixed"):
        return None
    # Task 428: a variant of the rail station's hold or of the rail's tab. Task
    # 489 made the 10 mm tab the rail's; a record counted before it, at the
    # then default 12 mm (no `--tab` in its command), still stands for its line.
    if record.get("rail_hold", "level") != "level":
        return None
    tab = record.get("tab_mm", 12)
    if tab != 10 and (tab != 12 or "--tab" in record.get("command", "")):
        return None
    return record


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    want = [a.kpi] if a.kpi else list(KPIS)
    try:
        got = lines(os.path.abspath(a.tree), want)
    except (OSError, ValueError, KeyError) as e:
        print("rover_cell.py: %s" % e, file=sys.stderr)
        return 1
    for kpi, series, val, note in got:
        print(json.dumps({"kpi": kpi, "series": series, "value": val, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
