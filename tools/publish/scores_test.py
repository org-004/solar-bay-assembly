#!/usr/bin/env python3
"""scores_test (task 509): tools/publish/scores.py keeps current the cards scorecard_test compared on each push
(every layout's but the weekly ones) and freezes the weekly layouts'; a card is stale when, and only when, a file
its stamp lists or the card itself moved; and kpi/rover_cell.py's notes say STALE until the job's computation
lands. A made-up tree; no Bazel, no computation."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scores  # noqa: E402

KPI = os.path.join(HERE, "..", "..", "kpi", "rover_cell.py")
spec = importlib.util.spec_from_file_location("rover_cell_kpi", KPI)
kpi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kpi)

failures = []


def check(ok, what):
    if not ok:
        failures.append(what)


def put(tree, rel, data):
    p = os.path.join(tree, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(data if isinstance(data, str) else json.dumps(data, indent=1))


with tempfile.TemporaryDirectory() as tree:
    line, old, cand = "rover_cell_line_x", "rover_cell_v3", "rover_cell_v9"
    put(
        tree,
        "bazel/check_reports.bzl",
        'ONE_POSTURE_LAYOUTS = [\n    "rover_cell_v1",\n    "rover_cell_v3",\n'
        '    "rover_cell_v9",  # a candidate\n    "rover_cell_v17",\n]\n\nPER_PUSH_ONE_POSTURE_LAYOUTS = [\n'
        '    "rover_cell_v17",  # the reference\n]\n',
    )
    put(tree, "layout/BUILD.bazel", 'SCORECARD_CANDIDATE_LAYOUTS = [\n    "rover_cell_v9",\n]\n')
    names = [line, line + "_m8", old, cand, "rover_cell_v1", "rover_cell_v17"]
    for n in names:
        put(tree, "rover_cell/layouts/%s.json" % n, "{}")
        put(tree, "rover_cell/plans/%s.json" % n, "{}")
        put(tree, "rover_cell/scores/%s.json" % n, '{"layout": "%s"}' % n)
    put(tree, "rover_cell/scores/rates.json", "{}")
    put(tree, "rover_cell/bound/%s.json" % line, "{}")
    put(tree, "rover_cell/mass/rows.csv", "layout,kg\n")
    put(tree, "layout/scorecard.cc", "int x;\n")
    put(tree, "rover_cell/plans/without_card.json", "{}")
    subprocess.run(["git", "-C", tree, "init", "-q"], check=True)

    check(
        scores.cards(tree) == sorted(names),
        "every card, rates.json not one: %r" % scores.cards(tree),
    )
    check(
        scores.kept(tree) == [line, line + "_m8", "rover_cell_v17"],
        "the lines and the per-push reference are kept: %r" % scores.kept(tree),
    )
    st = scores.status(tree)
    check(
        st[line]["state"] == "kept-stale"
        and all(st[n]["state"] == "frozen" for n in (old, cand, "rover_cell_v1")),
        "a kept card without a stamp is stale, the weekly ones frozen: %r" % st,
    )
    own = scores.own_files(tree, line)
    check(
        set(own)
        == {
            "rover_cell/layouts/%s.json" % line,
            "rover_cell/plans/%s.json" % line,
            "rover_cell/bound/%s.json" % line,
            "rover_cell/scores/rates.json",
            "rover_cell/layouts/%s_m8.json" % line,
            "rover_cell/plans/%s_m8.json" % line,
            "rover_cell/scores/%s_m8.json" % line,
        },
        "its own files and its twin's, its twin's card among them: %r" % own,
    )

    code = ["layout/scorecard.cc", "rover_cell/mass/rows.csv"]
    entries = {}
    for n in (line, line + "_m8", "rover_cell_v17"):
        entries[n] = {
            "commit": "abc",
            "inputs": scores.inputs(tree, n, code),
            "output": scores.sha(os.path.join(tree, "rover_cell/scores/%s.json" % n)),
        }
    scores.write_stamps(tree, entries)
    check(scores.stale_names(tree) == [], "fresh with their stamps: %r" % scores.stale_names(tree))
    check(kpi.card_stale(tree, [line, line + "_m8"]) is None, "no STALE note on fresh cards")

    put(tree, "rover_cell/plans/%s.json" % old, '{"moved": 1}')
    put(tree, "docs/notes.md", "a doc\n")
    check(scores.stale_names(tree) == [], "another layout's plan or a doc leaves them fresh")

    put(tree, "rover_cell/mass/rows.csv", "layout,kg\nx,1\n")
    check(
        scores.stale_names(tree) == [line, line + "_m8", "rover_cell_v17"],
        "a mass-row edit moves every kept card",
    )
    note = kpi.card_stale(tree, [line, line + "_m8"])
    check(note == line + " computed at abc before rows.csv changed", "the KPIs' note: %r" % note)
    put(tree, "rover_cell/mass/rows.csv", "layout,kg\n")
    put(tree, "layout/scorecard.cc", "int y;\n")
    check(len(scores.stale_names(tree)) == 3, "a code edit moves every kept card")
    put(tree, "layout/scorecard.cc", "int x;\n")
    put(tree, "rover_cell/scores/%s_m8.json" % line, '{"layout": "moved"}')
    st = scores.status(tree)
    check(
        st[line + "_m8"]["why"] == ["rover_cell/scores/%s_m8.json" % line]
        and st[line]["state"] == "kept-stale",
        "a twin's card written over is stale, and so is the card whose mix reads it: %r" % st,
    )
    put(tree, "rover_cell/scores/%s_m8.json" % line, '{"layout": "%s_m8"}' % line)
    put(tree, "rover_cell/bound/%s.json" % line, '{"moved": 1}')
    check(scores.stale_names(tree) == [line], "its bound file moves only its card")
    put(tree, "rover_cell/bound/%s.json" % line, "{}")
    check(scores.stale_names(tree) == [], "fresh again with the inputs back")
    os.remove(os.path.join(tree, "layout/scorecard.cc"))
    check(kpi.card_stale(tree, [line]) is None, "the KPI cannot tell on a tree without every input")

if failures:
    print("\n".join("FAIL: " + f for f in failures))
    sys.exit(1)
print("scores_test: ok")
