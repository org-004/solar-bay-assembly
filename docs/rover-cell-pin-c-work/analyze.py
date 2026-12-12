#!/usr/bin/env python3
"""Task 244's reading of plans (python3 only; plans nothing).

python3 -I docs/rover-cell-pin-c-work/analyze.py spans PLAN.json [...]
    cycle_s, each bay's stage spans (tools/time/stages.py's windows) and the swages whose
    work starts before the module's last pin's work ends, from the arms' segments (run 212's
    screen.py reads step spans, whose start includes the arm's wait before the step, so it
    flags v41's pin_arm_c swage 1/3 that waits from 42 s; the work segment is the process).
python3 -I docs/rover-cell-pin-c-work/analyze.py stage PLAN.json BAY
    per stage of the bay and per pin arm: seconds of work, of moves, of approach and retreat
    legs, and of waits by what they wait for (an arm's step, an arm to pass, other).
python3 -I docs/rover-cell-pin-c-work/analyze.py mix DIR BASE NAME [NAME ...]
    AC3's table from DIR/<name>_b3_s<seed>.json and DIR/<name>_m8_b3_s<seed>.json, seeds 1
    and 2: cycle_s at 9 and 8, the mix (cycle_s 8 + cycle_s 9) / 17 and the change against BASE.
"""

import collections
import json
import os
import re
import sys


def windows(events, bay):
    """tools/time/stages.py's: clamp or transfer end to the next transfer's (or bay out's) start."""
    e = [x for x in events if x.get("bay", 0) == bay]
    clamp = [x for x in e if x["kind"] == "clamp"][0]
    moves = sorted([x for x in e if x["kind"] == "transfer"], key=lambda x: x["t0"])
    out = [x for x in e if x["kind"] == "bay_out"][0]
    return list(
        zip([clamp["t1"]] + [t["t1"] for t in moves], [t["t0"] for t in moves] + [out["t0"]])
    )


def cycle_s(plan):
    ev = plan["events"]
    last = max(e.get("bay", 0) for e in ev)
    t0 = min(e["t0"] for e in ev if e["kind"] == "tube_in" and e.get("bay", 0) == 0)
    t1 = max(e["t1"] for e in ev if e["kind"] == "bay_out" and e.get("bay", 0) == last)
    return (t1 - t0) / (last + 1), last + 1


def step_info(plan):
    return {s["number"]: s for s in plan["steps"]}


def early_swages(plan):
    steps = step_info(plan)
    pins, swages = {}, []
    for arm in plan["arms"]:
        for g in arm["segments"]:
            if g["kind"] != "work":
                continue
            s = steps.get(g["step"])
            m = re.match(r"(pin|swage) (\d+)/(\d+)$", s["what"]) if s else None
            if not m:
                continue
            key = (s.get("bay", 0), int(m.group(2)))
            if m.group(1) == "pin":
                pins[key] = max(pins.get(key, 0.0), g["t1"])
            else:
                swages.append((key, g["t0"], s["what"], arm["name"]))
    return [
        "bay %d %s (%s) at %.1f s, last pin of module %d ends %.1f s"
        % (k[0], what, arm, t0, k[1], pins[k])
        for k, t0, what, arm in swages
        if t0 < pins.get(k, 0.0) - 1e-6
    ]


def spans(paths):
    for path in paths:
        plan = json.load(open(path))
        if not plan.get("complete"):
            print("%s | incomplete (the plan's fault is in its log)" % os.path.basename(path))
            continue
        c, bays = cycle_s(plan)
        sp = " ; ".join(
            "/".join("%.1f" % (b - a) for a, b in windows(plan["events"], k)) for k in range(bays)
        )
        bad = early_swages(plan)
        print(
            "%s | cycle_s %.2f | bays %d | stage spans %s | swages before the last pin: %d"
            % (os.path.basename(path), c, bays, sp, len(bad))
        )
        for b in bad[:6]:
            print("    " + b)


def stage(path, bay):
    plan = json.load(open(path))
    win = windows(plan["events"], bay)
    print("%s, bay %d" % (os.path.basename(path), bay))
    print("| stage | span | arm | work | moves | legs | waits on (s) |")
    print("|---|---:|---|---:|---:|---:|---|")
    for k, (a, b) in enumerate(win):
        for arm in plan["arms"]:
            if not arm["name"].startswith("pin_arm"):
                continue
            t = collections.Counter()
            for g in arm["segments"]:
                lo, hi = max(g["t0"], a), min(g["t1"], b)
                if hi <= lo:
                    continue
                d = hi - lo
                if g["kind"] == "wait":
                    r = g.get("reason", "")
                    m = re.search(r"by (\w+)$", r) or re.search(r"for (\w+) to pass", r)
                    if m and "to pass" in r:
                        t["pass " + m.group(1)] += d
                    elif m:
                        t["step of " + m.group(1)] += d
                    else:
                        t["other: " + r[:24]] += d
                elif g["kind"] in ("approach", "retreat"):
                    t["legs"] += d
                else:
                    t[g["kind"]] += d
            waits = ", ".join(
                "%s %.1f" % (w, v)
                for w, v in sorted(t.items())
                if w not in ("work", "move", "legs") and v >= 0.05
            )
            print(
                "| %d | %.1f | %s | %.1f | %.1f | %.1f | %s |"
                % (k + 1, b - a, arm["name"], t["work"], t["move"], t["legs"], waits)
            )


def mix(d, base, names):
    rows = {}
    for n in [base] + names:
        for s in (1, 2):
            got = []
            for suffix in ("", "_m8"):
                p = os.path.join(d, "%s%s_b3_s%d.json" % (n, suffix, s))
                got.append(cycle_s(json.load(open(p)))[0] if os.path.exists(p) else None)
            rows[(n, s)] = got
    print("| layout | seed | cycle_s at 9 | cycle_s at 8 | mix s a module | Δ9 | Δ8 | Δ mix |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for n in [base] + names:
        for s in (1, 2):
            c9, c8 = rows[(n, s)]
            b9, b8 = rows[(base, s)]
            f = lambda x: "%.2f" % x if x is not None else "-"
            g = lambda x: "%+.2f" % x if x is not None else "-"
            m = (c9 + c8) / 17 if None not in (c9, c8) else None
            bm = (b9 + b8) / 17 if None not in (b9, b8) else None
            print(
                "| %s | %d | %s | %s | %s | %s | %s | %s |"
                % (
                    n,
                    s,
                    f(c9),
                    f(c8),
                    f(m),
                    g(c9 - b9 if None not in (c9, b9) else None),
                    g(c8 - b8 if None not in (c8, b8) else None),
                    g(m - bm if None not in (m, bm) else None),
                )
            )


def main(argv):
    if len(argv) >= 3 and argv[1] == "spans":
        spans(argv[2:])
    elif len(argv) == 4 and argv[1] == "stage":
        stage(argv[2], int(argv[3]))
    elif len(argv) >= 5 and argv[1] == "mix":
        mix(argv[2], argv[3], argv[4:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
