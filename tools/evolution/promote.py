#!/usr/bin/env python3
"""Promote a landed candidate to chosen (task 452): every gate of a chosen version, then one status flip.

    python3 tools/evolution/promote.py gates NAME [--root DIR]   # print each gate; exit 1 naming the failing ones
    python3 tools/evolution/promote.py flip NAME [--root DIR]    # gates, then the flip; prints the files changed

tools/evolution/promote.sh NAME runs `flip` and commits the files it changed, nothing else. The flip writes
rover_cell/versions/NAME.json's status "chosen" (and, for a rover-cell version, its 8-module type, the "m8" entry
tools/evolution/bay_types.py gives) and the direction's chosen version's file "superseded". Every other file
follows on main: the publish job writes rover_cell/versions.json from those files, then the pages, the site
models and the rest (tools/publish/README.md); the tests read the chosen version from rover_cell/versions.json.

The gates of a chosen rover-cell version (task 409, rover_cell/README.md), each read from a committed record:
  landed        NAME is a candidate that rover_cell/versions.json numbers (it landed and the job ran)
  bay types     NAME and NAME_m8, each with its plan and current scorecard, one cell, every scorecard gate
                passing (checker rows, clearances, platform loads, motor torque, s_per_module < 18.0 at seed 1:
                bay_types.check)
  platforms     each platform of each type at most 10,700 kg (transit_load_a_kg, transit_load_b_kg)
  seed 2        plan_layout --seed 2 --summary of both types, kept as docs/<study>/seed2_NAME{,_m8}.txt: each
                exit 0 and complete, and the mix (cycle_s at 9 + cycle_s at 8) / 17 under 18.0 s a module
  mixed runs    docs/rover-cell-line-mixed/NAME_{999888,888999}.txt (run_mixed.sh): both of NAME, exit 0
  physics       rover_cell/physics/NAME{,_m8}.json of the current layout and plan, with arm steps and no clip
                (rover_cell/physics_check/chosen_physics_test.py)
  no canopy     NAME and NAME_m8 carry no "canopy" (task 493): the owner's rule of 2026-12-10, the cell is assumed
                to work in shade set up on site, which is not part of the product; no canopy, mast or shade
                structure on the platforms and no ceiling on the arms for one. Older versions with one (v60, v61)
                still load, score and replay; they cannot be chosen again.
A version of another direction: landed, and every gate of its scorecard passing. Standard library only.
"""

import argparse
import glob
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bay_types  # noqa: E402
import gates as gate_rules  # noqa: E402
import registry  # noqa: E402

# Task 453: the limits are the gates' rules (layout/gate_rules.json), read where they are used.
MIX_GATE, PLATFORM_GATE = "s_per_module", "transit_load_a_kg"
ORDERS = ("999888", "888999")


def summary(path):
    """The key: value lines of a plan_layout --summary (the first of each key)."""
    keys = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"([a-z_0-9]+): (.*)", line.strip())
            if m:
                keys.setdefault(m.group(1), m.group(2))
    return keys


def physics_check(root):
    path = os.path.join(root, "rover_cell", "physics_check", "chosen_physics_test.py")
    spec = importlib.util.spec_from_file_location("chosen_physics_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def measure(card, name):
    return next((m.get("value") for m in card.get("measures", []) if m.get("name") == name), None)


def gates(root, name):
    """[(gate, None when it passes else what fails)] for layout NAME to be chosen."""
    out = []
    src = os.path.join(root, registry.source_path(name))
    if not os.path.isfile(src):
        return [
            (
                "landed",
                "%s does not exist: %s is not registered (tools/evolution/add.sh)"
                % (registry.source_path(name), name),
            )
        ]
    entry = registry.load(src)
    numbered = {}
    if os.path.isfile(os.path.join(root, registry.OUT)):
        numbered = {
            registry.layout_name(v): v
            for v in registry.load(os.path.join(root, registry.OUT))["versions"]
            if v.get("layout")
        }
    v = numbered.get(name)
    if entry.get("status") != "candidate":
        out.append(("landed", "%s is %s, not a candidate" % (name, entry.get("status"))))
    elif v is None or v.get("status") != "candidate":
        out.append(
            (
                "landed",
                "%s has no number in %s yet: promote a candidate after it lands on main and the "
                "publish job numbers it" % (name, registry.OUT),
            )
        )
    else:
        out.append(("landed", None))
    if entry.get("direction") != "rover-cell":
        card = registry.load(os.path.join(root, entry["scores"]))
        bad = gate_rules.failing(card, gate_rules.rules(root))
        out.append(
            (
                "scorecard",
                "fails a gate: %s" % ", ".join(bad) if bad or not card.get("gates") else None,
            )
        )
        return out
    names = (name, bay_types.twin(name))
    try:
        bay_types.check(root, name)
        out.append(("bay types", None))
    except ValueError as e:
        out.append(("bay types", str(e)))
    over = []
    rules = gate_rules.rules(root)
    PLATFORM_LIMIT_KG, MIX_LIMIT_S = rules[PLATFORM_GATE]["limit"], rules[MIX_GATE]["limit"]
    for n in names:
        p = os.path.join(root, "rover_cell", "scores", n + ".json")
        if not os.path.isfile(p):
            over.append("%s has no scorecard" % n)
            continue
        card = registry.load(p)
        for key in ("transit_load_a_kg", "transit_load_b_kg"):
            kg = measure(card, key)
            if kg is None or kg > PLATFORM_LIMIT_KG:
                over.append("%s %s %s kg (at most %.0f)" % (n, key, kg, PLATFORM_LIMIT_KG))
    out.append(("platforms", "; ".join(over) or None))
    seed2, cycles = [], []
    for n in names:
        found = sorted(glob.glob(os.path.join(root, "docs", "*", "seed2_%s.txt" % n)))
        if not found:
            seed2.append(
                "no docs/<study>/seed2_%s.txt (plan_layout -- %s --seed 2 --summary)" % (n, n)
            )
            continue
        k = summary(found[0])
        rel = os.path.relpath(found[0], root)
        if k.get("layout") != n or k.get("exit") != "0" or k.get("complete") != "true":
            seed2.append(
                "%s: layout %s, exit %s, complete %s"
                % (rel, k.get("layout"), k.get("exit"), k.get("complete"))
            )
        elif "cycle_s" not in k:
            seed2.append("%s holds no cycle_s" % rel)
        else:
            cycles.append(float(k["cycle_s"]))
    if not seed2 and len(cycles) == 2:
        mix = sum(cycles) / 17.0
        if mix >= MIX_LIMIT_S:
            seed2.append("mix at seed 2 %.3f s a module, not under %.1f" % (mix, MIX_LIMIT_S))
    out.append(("seed 2", "; ".join(seed2) or None))
    mixed = []
    for order in ORDERS:
        p = os.path.join(root, "docs", "rover-cell-line-mixed", "%s_%s.txt" % (name, order))
        rel = os.path.relpath(p, root)
        if not os.path.isfile(p):
            mixed.append("no %s (docs/rover-cell-line-mixed/run_mixed.sh %s)" % (rel, name))
            continue
        k = summary(p)
        if k.get("layout") != name or k.get("exit") != "0":
            mixed.append("%s: layout %s, exit %s" % (rel, k.get("layout"), k.get("exit")))
    out.append(("mixed runs", "; ".join(mixed) or None))
    phys = []
    check = physics_check(root)
    for n in names:
        rec = os.path.join(root, "rover_cell", "physics", n + ".json")
        lay, plan = (os.path.join(root, "rover_cell", d, n + ".json") for d in ("layouts", "plans"))
        if not os.path.isfile(rec):
            phys.append(
                "no rover_cell/physics/%s.json (run_physics -- %s --bay 0 --write)" % (n, n)
            )
        elif not (os.path.isfile(lay) and os.path.isfile(plan)):
            phys.append("%s has no layout or plan" % n)
        else:
            phys.extend("%s: %s" % (n, x) for x in check.faults(registry.load(rec), lay, plan))
    out.append(("physics", "; ".join(phys) or None))
    out.append(("no canopy", canopy_gate(root, names)))
    return out


SHADE_RULE = (
    "the owner's rule (2026-12-10): the cell is assumed to work in shade set up on site, which is not "
    "part of the product; no canopy, mast or shade structure on the platforms and no ceiling on the arms"
)


def canopy_gate(root, names):
    """None when no layout of NAMES carries a "canopy"; else which do, with the owner's rule (task 493)."""
    carry = []
    for n in names:
        p = os.path.join(root, "rover_cell", "layouts", n + ".json")
        if os.path.isfile(p) and "canopy" in registry.load(p):
            carry.append(n)
    if not carry:
        return None
    return "%s carr%s a canopy: %s" % (
        " and ".join(carry),
        "ies" if len(carry) == 1 else "y",
        SHADE_RULE,
    )


def flip(root, name):
    """Writes the flip; returns the files changed (relative to root)."""
    src = registry.source_path(name)
    entry = registry.load(os.path.join(root, src))
    changed = []
    for rel, e in registry.sources(root):
        if (
            rel != src
            and e.get("status") == "chosen"
            and e.get("direction") == entry.get("direction")
        ):
            e["status"] = "superseded"
            registry.write_text(os.path.join(root, rel), registry.dumps(e))
            changed.append(rel)
    out = {}
    for key, val in entry.items():
        out[key] = "chosen" if key == "status" else val
        if key == "scores" and entry.get("direction") == "rover-cell" and "m8" not in entry:
            out["m8"] = bay_types.check(root, name)
    registry.write_text(os.path.join(root, src), registry.dumps(out))
    return [src] + changed


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("command", choices=("gates", "flip"))
    ap.add_argument("name")
    ap.add_argument("--root", default=registry.ROOT)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    name = os.path.splitext(os.path.basename(a.name))[0]
    result = gates(root, name)
    failed = [(g, why) for g, why in result if why]
    for g, why in result:
        print("promote: %-10s %s" % (g, "FAILS: " + why if why else "passes"), file=sys.stderr)
    if failed:
        print(
            "promote: refused: %s fails %s" % (name, ", ".join(g for g, _ in failed)),
            file=sys.stderr,
        )
        return 1
    if a.command == "flip":
        for rel in flip(root, name):
            print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
