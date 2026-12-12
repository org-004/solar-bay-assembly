#!/usr/bin/env python3
"""Shared reading of a committed plan for task 218, extended by task 234 and task 257 (v42:
`ways_when_clear`, a stage may close while an arm is still on its way back to wait; standard
library only).

A bay's stages: stage 1 runs from the clamp's end to the first transfer's start, stage k from
transfer k-1's end to the next transfer's start, and the last stage to the bay_out's start (the
bay_out waits for every arm back at its wait pose, so the last stage holds that return). The
critical path of a stage is walked back from its close as tools/time/account.py walks a bay's
(run 188's walk), but clipped to the stage's window so that its pieces tile the window exactly:
every instant of the stage is one piece, of one arm, of one kind (move, approach, retreat,
work, wait, gap).
"""

import json
import re

EPS = 1e-6
PIN_ARMS = ("pin_arm_a", "pin_arm_b", "pin_arm_c")


def load(path):
    with open(path) as f:
        return json.load(f)


def wait_on(reason):
    """Whom or what a wait waits for, from its reason (tools/time/account.py)."""
    m = re.search(r"by (\w+)$", reason)
    if m:
        return m.group(1)
    m = re.match(r"for (\w+) to pass", reason)
    if m:
        return m.group(1) + " (passing)"
    m = re.match(r"for (\w+) to take its", reason)  # v41: pin_arm_c's magazine before a set
    if m:
        return m.group(1)
    if "move to stage" in reason:
        return "stage end"
    if "while the tube moves" in reason:
        return "transfer"
    if "come in and be clamped" in reason:
        return "tube in"
    if reason.startswith("bay out"):
        return "bay out"
    return reason


def bay_events(plan, bay):
    ev = [e for e in plan["events"] if e.get("bay", 0) == bay]
    one = {e["kind"]: e for e in ev if e["kind"] != "transfer"}
    transfers = sorted([e for e in ev if e["kind"] == "transfer"], key=lambda e: e["t0"])
    return one, transfers


def stage_windows(plan, bay):
    one, transfers = bay_events(plan, bay)
    starts = [one["clamp"]["t1"]] + [t["t1"] for t in transfers]
    ends = [t["t0"] for t in transfers] + [one["bay_out"]["t0"]]
    return list(zip(starts, ends))


def steps_of(plan):
    """{step number: step}; numbers run on across bays."""
    return {s["number"]: s for s in plan["steps"]}


def arm_segments(plan):
    return {a["name"]: a["segments"] for a in plan["arms"]}


def stage_path(plan, o, c):
    """Pieces (arm, kind, t0, t1, segment) tiling [o, c], walked back from c."""
    arms = arm_segments(plan)

    def latest_work_before(t):
        best, bt = None, -1e18
        for name, segs in arms.items():
            for i, s in enumerate(segs):
                if (
                    s["kind"] != "wait"
                    and s["t1"] <= t + EPS
                    and s["t1"] > o + EPS
                    and s["t1"] > bt + EPS
                ):
                    best, bt = (name, i), s["t1"]
        return best

    def last_ending(arm, t):
        best = None
        for i, s in enumerate(arms[arm]):
            if s["t1"] <= t + EPS and (best is None or s["t1"] > arms[arm][best]["t1"] + EPS):
                best = i
        return best

    def running_at(t):
        """Task 257, v42's ways_when_clear: a transfer or bay_out may start while an arm is
        still on its way back to wait (no segment ends at the close). As the planner's own chain
        (layout/layout_critical.cc) and the scorecard's walk: the move running then that ends
        last."""
        best, bt = None, -1e18
        for name, segs in arms.items():
            for i, s in enumerate(segs):
                if s["kind"] != "wait" and s["t0"] < t - EPS and s["t1"] > t + EPS and s["t1"] > bt:
                    best, bt = (name, i), s["t1"]
        return best

    path = []
    t = c
    cur = latest_work_before(t)
    if cur is None or arms[cur[0]][cur[1]]["t1"] < t - EPS:
        cur = running_at(t) or cur
    guard = 0
    while t > o + EPS and guard < 100000:
        guard += 1
        if cur is None:
            path.append(("stage open", "wait", o, t, None))
            break
        arm, i = cur
        s = arms[arm][i]
        if s["t1"] < t - EPS:
            path.append((arm, "gap", max(s["t1"], o), t, None))
            t = max(s["t1"], o)
            if t <= o + EPS:
                break
        if s["kind"] != "wait":
            lo = max(s["t0"], o)
            if t - lo > EPS:
                path.append((arm, s["kind"], lo, t, s))
            t = lo
            cur = (arm, i - 1) if i > 0 else None
            continue
        who = wait_on(s["reason"])
        if who in arms:
            j = last_ending(who, min(s["t1"], t))
            frm = max(min(arms[who][j]["t1"], t), o) if j is not None else o
            if t - frm > EPS:
                path.append((arm, "wait", frm, t, s))
            t = frm
            cur = (who, j) if j is not None else None
            continue
        if who.endswith("(passing)"):
            lo = max(s["t0"], o)
            path.append((arm, "wait", lo, t, s))
            t = lo
            cur = (arm, i - 1) if i > 0 else None
            continue
        # Waits for the stage's opening (transfer, tube in, stage end): the rest is the opening.
        path.append((arm, "wait", o, t, s))
        t = o
        break
    path.reverse()
    return path


def hole_steps(plan, bay):
    """{(module, hole): {'locate'|'pin'|'swage': arm}} for one bay."""
    out = {}
    for s in plan["steps"]:
        if s.get("bay", 0) != bay:
            continue
        m = re.match(r"(locate|pin|swage) (\d+)/(\d+)$", s["what"])
        if m:
            out.setdefault((int(m.group(2)), int(m.group(3))), {})[m.group(1)] = s["arm"]
    return out


def what(steps, seg):
    if seg is None:
        return ""
    return steps.get(seg["step"], {}).get("what", "")
