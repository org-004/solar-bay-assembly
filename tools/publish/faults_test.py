#!/usr/bin/env python3
"""faults_test (task 506): tools/publish/faults.py keeps the chosen version's fault record current and freezes
the others; a record is stale when, and only when, a file its stamp lists or the record itself moved; its count
is the record's own command; and kpi/rover_cell.py's note says STALE until the re-count lands. A made-up tree;
no Bazel, no count."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import faults  # noqa: E402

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
    name, old = "rover_cell_line_x", "rover_cell_line_w"
    put(
        tree,
        "rover_cell/versions/%s.json" % name,
        {"status": "chosen", "layout": {"path": "rover_cell/layouts/%s.json" % name}},
    )
    put(
        tree,
        "rover_cell/versions/%s.json" % old,
        {"status": "candidate", "layout": {"path": "rover_cell/layouts/%s.json" % old}},
    )
    for n in (name, name + "_m8", old):
        put(tree, "rover_cell/layouts/%s.json" % n, "{}")
        put(tree, "rover_cell/plans/%s.json" % n, "{}")
    put(tree, "rover_cell/faults/disturbances.csv", "row,spread\nwind,1\n")
    put(tree, "physics/fault_count.cc", "int x;\n")
    record = {
        "layout": name,
        "command": faults.PREFIX + " %s --slots 7.1x13.5 --write" % name,
        "types": [{"layout": name}, {"layout": name + "_m8"}],
        "faults_per_1000": 0,
    }
    put(tree, "rover_cell/faults/%s.json" % name, record)
    put(
        tree,
        "rover_cell/faults/%s.json" % old,
        dict(record, layout=old, command=faults.PREFIX + " " + old),
    )
    subprocess.run(["git", "-C", tree, "init", "-q"], check=True)

    check(
        faults.kept(tree) == [name],
        "only the chosen version's record is kept: %r" % faults.kept(tree),
    )
    st = faults.status(tree)
    check(
        st[name]["state"] == "kept-stale" and st[old]["state"] == "frozen",
        "a kept record without a stamp is stale, the other frozen: %r" % st,
    )
    check(
        faults.args_of(record) == [name, "--slots", "7.1x13.5", "--write"],
        "the count is the record's command",
    )
    files = faults.type_files(tree, record)
    check(
        set(files)
        == {
            "rover_cell/layouts/%s.json" % name,
            "rover_cell/plans/%s.json" % name,
            "rover_cell/layouts/%s_m8.json" % name,
            "rover_cell/plans/%s_m8.json" % name,
        },
        "the record's own layout and plan files, of both types: %r" % files,
    )

    code = ["physics/fault_count.cc", "rover_cell/faults/disturbances.csv"]
    entry = {
        "commit": "abc",
        "inputs": faults.inputs(tree, record, code),
        "output": faults.sha(os.path.join(tree, "rover_cell/faults/%s.json" % name)),
    }
    faults.write_stamps(tree, {name: entry})
    check(faults.status(tree)[name]["state"] == "kept-fresh", "fresh with its stamp")
    check(kpi.fault_stale(tree, name) is None, "no STALE note on a fresh record")

    put(tree, "rover_cell/plans/%s.json" % old, '{"moved": 1}')
    put(tree, "docs/notes.md", "a doc\n")
    check(
        faults.status(tree)[name]["state"] == "kept-fresh",
        "another layout's plan or a doc leaves it fresh",
    )

    put(tree, "rover_cell/faults/disturbances.csv", "row,spread\nwind,2\n")
    st = faults.status(tree)[name]
    check(
        st["state"] == "kept-stale" and st["why"] == ["rover_cell/faults/disturbances.csv"],
        "a table edit makes it stale: %r" % st,
    )
    check(faults.stale_names(tree) == [name], "stale names it")
    note = kpi.fault_stale(tree, name)
    check(note == "counted at abc before disturbances.csv changed", "the KPI's note: %r" % note)
    put(tree, "rover_cell/faults/disturbances.csv", "row,spread\nwind,1\n")
    put(tree, "physics/fault_count.cc", "int y;\n")
    check(faults.status(tree)[name]["state"] == "kept-stale", "a code edit makes it stale")
    put(tree, "physics/fault_count.cc", "int x;\n")
    put(tree, "rover_cell/plans/%s_m8.json" % name, '{"moved": 1}')
    check(faults.status(tree)[name]["state"] == "kept-stale", "its twin's plan edit makes it stale")
    put(tree, "rover_cell/plans/%s_m8.json" % name, "{}")
    check(faults.status(tree)[name]["state"] == "kept-fresh", "fresh again with the inputs back")
    put(tree, "rover_cell/faults/%s.json" % name, dict(record, faults_per_1000=1))
    check(
        faults.status(tree)[name]["state"] == "kept-stale" and kpi.fault_stale(tree, name),
        "a record a branch wrote over is stale until the job counts it",
    )
    os.remove(os.path.join(tree, "physics/fault_count.cc"))
    check(kpi.fault_stale(tree, name) is None, "the KPI cannot tell on a tree without every input")

if failures:
    print("\n".join("FAIL: " + f for f in failures))
    sys.exit(1)
print("faults_test: ok")
