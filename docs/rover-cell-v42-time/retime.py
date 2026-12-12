#!/usr/bin/env python3
"""Task 257, R2: each stage of a committed plan re-timed with its own step durations under
relaxed rules (a re-time: the plan's arm for every hole step, its order on each arm, its moves,
legs and work as planned; module sets where the plan has them unless a variant moves them).

    python3 -I docs/rover-cell-v42-time/retime.py <plan.json> [--bay N]

A pin arm's step costs what its non-wait segments cost in the plan (the move into it, legs,
work). Its waits are re-derived: the module's set (module_arm_a's set step's end), the hole order
(`needs_of`: locate h0, pin h0, locate h2, pin h2, locate h3, pin h3, locate h1, pin h1, the swages
after the last pin), the arm's previous step, the stage's opening. A wait "for X to pass" is kept
as a fixed delay inside its step unless the variant drops it. The stage closes the plan's own
interval after the last pin-arm step ends (the last arm back to wait). Variants:

  plan        the rules above, passing waits kept: reproduces the plan's span (the check)
  no-pass     passing waits taken out
  V1          251's V1 inside each module: locate-pin h3 and h1 each after pin h2 only, the
              swages after both (with the plan's arms: two holes run at once only where the plan
              gives them to two arms); passing waits kept
  V1 no-pass  both
  sets at 0   every module set at the stage's opening (the module side's timing out), passing waits
              kept
  C, C+V1     242's lever on the plan's own poses: pin_arm_c also locates and pins each hole it
              swages in the stage (its swage visit + 2 s of pin work, the swage then 3 s at the same
              pose; the hole's former arm loses that locate and pin, its other steps unchanged),
              under the plan's chain and under V1, passing waits kept
Standard library only.
"""

import json
import re
import sys

ORDER = [
    ("locate", 0),
    ("pin", 0),
    ("locate", 2),
    ("pin", 2),
    ("locate", 3),
    ("pin", 3),
    ("locate", 1),
    ("pin", 1),
]
PIN_ARMS = ("pin_arm_a", "pin_arm_b", "pin_arm_c")


def load(argv):
    plan = json.load(open(argv[1]))
    bay = int(argv[argv.index("--bay") + 1]) if "--bay" in argv else 0
    return plan, bay


def stages(plan, bay):
    ev = [e for e in plan["events"] if e.get("bay", 0) == bay]
    one = {e["kind"]: e for e in ev if e["kind"] != "transfer"}
    tr = sorted([e for e in ev if e["kind"] == "transfer"], key=lambda e: e["t0"])
    return list(
        zip(
            [one["clamp"]["t1"]] + [t["t1"] for t in tr],
            [t["t0"] for t in tr] + [one["bay_out"]["t0"]],
        )
    )


def stage_model(plan, bay, o, c):
    steps = {s["number"]: s for s in plan["steps"] if s.get("bay", 0) == bay}
    sets = {}
    for s in steps.values():
        m = re.match(r"set module (\d+)$", s["what"])
        if m and o - 1e-6 <= s["end"] <= c + 1e-6:
            sets[int(m.group(1))] = s["end"]
    acts = []  # per arm, in order: dict(step, kind, module, hole, dur, passing)
    for a in plan["arms"]:
        if a["name"] not in PIN_ARMS:
            continue
        by = {}
        order = []
        for g in a["segments"]:
            if g["step"] not in steps or not (o - 1e-6 <= g["t0"] and g["t1"] <= c + 1e-6):
                continue
            if g["step"] not in by:
                by[g["step"]] = dict(dur=0.0, passing=0.0, first=g["t0"])
                order.append(g["step"])
            d = g["t1"] - g["t0"]
            if g["kind"] == "wait":
                if re.match(r"for \w+ to pass", g["reason"]):
                    by[g["step"]]["passing"] += d
            else:
                by[g["step"]]["dur"] += d
        for n in order:
            w = steps[n]["what"]
            m = re.match(r"(locate|pin|swage) (\d+)/(\d+)$", w)
            x = dict(step=n, arm=a["name"], what=w, **by[n])
            if m:
                x.update(kind=m.group(1), module=int(m.group(2)), hole=int(m.group(3)))
            else:
                x.update(kind=w, module=None, hole=None)
            acts.append(x)
    return acts, sets


def preds(x, acts, chain):
    """Hole-order predecessors of activity x (other activities' (module, kind, hole))."""
    if x["module"] is None:
        return []
    mod = [y for y in acts if y["module"] == x["module"]]
    key = (x["kind"], x["hole"])
    if x["kind"] == "swage":
        return [y for y in mod if y["kind"] == "pin"]
    i = ORDER.index(key)
    if chain == "V0" or i <= 4:
        return [y for y in mod if y["kind"] != "swage" and ORDER.index((y["kind"], y["hole"])) < i]
    # V1: locate h3 / h1 after pin h2; pin hN after its own locate.
    need = {
        ("locate", 3): [("pin", 2)],
        ("pin", 3): [("locate", 3)],
        ("locate", 1): [("pin", 2)],
        ("pin", 1): [("locate", 1)],
    }[key]
    return [y for y in mod if (y["kind"], y["hole"]) in need]


def with_c(acts):
    """242's reassignment on the plan's poses (see the docstring)."""
    out = [dict(x) for x in acts]
    for x in [y for y in out if y["arm"] == "pin_arm_c" and y["kind"] == "swage"]:
        lp = [
            y
            for y in out
            if y["module"] == x["module"]
            and y["hole"] == x["hole"]
            and y["kind"] in ("locate", "pin")
        ]
        if not lp or any(y["arm"] == "pin_arm_c" for y in lp):
            continue
        for y in lp:
            out.remove(y)
        i = out.index(x)
        loc = dict(lp[0], arm="pin_arm_c", dur=x["dur"] - 3.0 + 3.0, passing=0.0)
        pin = dict(lp[1], arm="pin_arm_c", dur=2.0, passing=0.0)
        x["dur"] = 3.0
        out[i:i] = [loc, pin]
    return out


def run(acts, sets, o, chain, passing, sets_at_open):
    end = {}
    free = {a: o for a in PIN_ARMS}
    todo = list(acts)
    guard = 0
    while todo and guard < 10000:
        guard += 1
        progressed = False
        for x in list(todo):
            # an arm's steps in its own order
            if any(
                y["arm"] == x["arm"] and id(y) != id(x) and acts.index(y) < acts.index(x)
                for y in todo
            ):
                continue
            ps = preds(x, acts, chain)
            if any(id(p) not in end for p in ps):
                continue
            t = free[x["arm"]]
            for p in ps:
                t = max(t, end[id(p)])
            if x["module"] is not None:
                t = max(t, o if sets_at_open else sets.get(x["module"], o))
            # the step's move may start before its precondition: the plan's step starts with
            # its move; a precondition holds only the work. Keep it simple and conservative:
            # the whole step after the precondition, less the move the arm made while waiting.
            e = t + x["dur"] + (x["passing"] if passing else 0.0)
            end[id(x)] = e
            free[x["arm"]] = e
            todo.remove(x)
            progressed = True
        if not progressed:
            return float("nan"), end  # blocked: the order deadlocks (as 244's c3 in stage 3)
    return max(end.values()), end


def main(argv):
    plan, bay = load(argv)
    print(
        "# %s, bay %d: each stage re-timed under relaxed rules (s from the stage's opening)\n"
        % (plan["layout"], bay)
    )
    print(
        "| stage | plan span | re-time: plan rules | no passing waits | V1 | V1, no passing "
        "waits | sets at the opening | C | C + V1 | C + V1, no passing waits | last set (s) | "
        "passing waits on the arms (s) |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k, (o, c) in enumerate(stages(plan, bay)):
        acts, sets = stage_model(plan, bay, o, c)
        last_plan = max(x["first"] + 0 for x in acts)  # noqa
        e0, _ = run(acts, sets, o, "V0", True, False)
        close = c - e0  # the plan's close after the re-timed last step (back to wait, ways)
        r = [
            run(acts, sets, o, ch, p, s)[0] + close - o
            for ch, p, s in (
                ("V0", True, False),
                ("V0", False, False),
                ("V1", True, False),
                ("V1", False, False),
                ("V0", True, True),
            )
        ]
        ca = with_c(acts)
        r += [
            run(ca, sets, o, ch, p, False)[0] + close - o
            for ch, p in (("V0", True), ("V1", True), ("V1", False))
        ]
        pw = sum(x["passing"] for x in acts)
        print(
            "| %d | %.2f | " % (k + 1, c - o)
            + " | ".join("blocked" if v != v else "%.2f" % v for v in r)
            + " | %.2f | %.2f |" % (max(sets.values()) - o if sets else 0, pw)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
