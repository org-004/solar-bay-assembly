"""Both types of bay of a chosen rover-cell version (task 197 R1).

The owner's measure (2026-12-04) is seconds a module over three bays of 8
modules and three of 9, built by one layout. So a version of direction
rover-cell registered as chosen carries both types: its layout NAME (a bay of
9 modules) and the 8-module twin NAME_m8 that rover_cell/bay_count/make_m8.py
makes of it, each with its committed plan and scores file. check() refuses,
naming every reason, when

  - the twin's layout, plan or scores file is missing;
  - NAME is not of 9 modules or NAME_m8 not of 8;
  - a scores file is not of its layout and plan as they are (write it again);
  - a gate of either scorecard fails, or either has no motor_torque_ratio gate
    (task 199: every joint of every gated arm within its motor's torque over
    the bays of each plan; a card written before the gate: score_layout
    NAME --refresh);
  - the two layouts are not one cell (rover_cell/bay_count/m8_test.py, task
    196: the twin is make_m8.py's output, and differs only where the bay's
    count decides);
  - NAME's scorecard does not state the mix with this twin (score_layout
    NAME --write after the twin's plan is committed).

and otherwise returns the version's "m8" entry: {"layout": {path, sha256},
"plan": {path, sha256}, "scores": path}. Python 3 standard library only.
"""

import hashlib
import importlib.util
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates as gate_rules  # noqa: E402  (task 453)

TORQUE_GATE = "motor_torque_ratio"  # layout/scorecard_torque.h (task 199).


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _m8_test(root):
    """rover_cell/bay_count/m8_test.py as a module (it imports make_m8.py beside it)."""
    path = os.path.join(root, "rover_cell", "bay_count", "m8_test.py")
    spec = importlib.util.spec_from_file_location("bay_count_m8_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def twin(name):
    return name + "_m8"


def files(name):
    return {k: "rover_cell/%s/%s.json" % (k, name) for k in ("layouts", "plans", "scores")}


def check(root, name):
    """The "m8" entry of a chosen version of layout NAME; ValueError naming each fault."""
    n8 = twin(name)
    f9, f8 = files(name), files(n8)
    missing = [p for p in f8.values() if not os.path.isfile(os.path.join(root, p))]
    if missing:
        raise ValueError(
            "a chosen rover-cell version carries both types of bay (8 and 9 modules), and %s has "
            "no 8-module type: %s missing. Make it with python3 -I rover_cell/bay_count/make_m8.py "
            "%s, plan three bays, score it, then score %s again"
            % (name, ", ".join(missing), name, name)
        )
    faults = []
    l9, l8 = _load(os.path.join(root, f9["layouts"])), _load(os.path.join(root, f8["layouts"]))
    if l9.get("bay_modules", 9) != 9:
        faults.append("%s is a bay of %r modules, not 9" % (name, l9.get("bay_modules")))
    if l8.get("bay_modules") != 8:
        faults.append("%s is a bay of %r modules, not 8" % (n8, l8.get("bay_modules")))
    cards = {}
    for n, f in ((name, f9), (n8, f8)):
        card = cards[n] = _load(os.path.join(root, f["scores"]))
        if card.get("layout_sha256") != _sha(os.path.join(root, f["layouts"])) or card.get(
            "plan_sha256"
        ) != _sha(os.path.join(root, f["plans"])):
            faults.append(
                "%s is not the scorecard of %s and its plan as they are: bazel run "
                "//layout:score_layout -- %s --write" % (f["scores"], n, n)
            )
        bad = gate_rules.failing(card, gate_rules.rules(root))
        if bad or not card.get("gates"):
            faults.append("%s fails a gate: %s" % (n, ", ".join(bad) or "no gates"))
        if TORQUE_GATE not in [g.get("name") for g in card.get("gates", [])]:
            faults.append(
                "%s has no %s gate: bazel run //layout:score_layout -- %s --refresh"
                % (n, TORQUE_GATE, n)
            )
    m8 = _m8_test(root)
    # A twin made before task 464 keeps its grips one hold nearer the plain end (legacy).
    if l8 not in (m8.make_m8.make_m8(l9), m8.make_m8.make_m8(l9, legacy=True)):
        faults.append("%s is not make_m8.py's output for %s: not one cell" % (n8, name))
    faults.extend("%s and %s are not one cell: %s" % (name, n8, x) for x in m8.faults(l9, l8))
    mix = cards[name].get("mix") or {}
    if (
        mix.get("layout_m8") != n8
        or mix.get("layout_m8_sha256") != _sha(os.path.join(root, f8["layouts"]))
        or mix.get("plan_m8_sha256") != _sha(os.path.join(root, f8["plans"]))
    ):
        faults.append(
            "%s does not state the mix with %s as it is: bazel run //layout:score_layout -- %s "
            "--write" % (f9["scores"], n8, name)
        )
    run = "rover_cell/plans/mixed/%s_mix.json" % name  # The mixed run of the changeover (run 206).
    if (
        "plan_mix_sha256" in mix
        and os.path.isfile(os.path.join(root, run))
        and mix["plan_mix_sha256"] != _sha(os.path.join(root, run))
    ):
        faults.append(
            "%s does not state the changeover of %s as it is: bazel run "
            "//layout:score_layout -- %s --write" % (f9["scores"], run, name)
        )
    if faults:
        raise ValueError("; ".join(faults))
    return {
        "layout": {"path": f8["layouts"], "sha256": _sha(os.path.join(root, f8["layouts"]))},
        "plan": {"path": f8["plans"], "sha256": _sha(os.path.join(root, f8["plans"]))},
        "scores": f8["scores"],
    }
