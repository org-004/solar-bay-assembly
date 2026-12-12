#!/usr/bin/env python3
"""Task 234 (R4): re-timed sizes of the levers on a plan's critical path, per bay and the 3-bay
mean (s off one stage span each, summed over the stages: an upper bound on the lever's gain with
the rest of the plan held, as the next chain may take over; run 218 found a re-time bound
tenfold over its re-plan).

    python3 -I docs/rover-cell-v41-time/levers.py <plan.json> <cycle_bound output> \
        <bound parameter file> <torque_moves bay 0> <bay 1> <bay 2>

The torque_moves outputs (layout/torque_moves.cc, --limit at the arm's move_torque_limit) give
each module_arm_a move's duration at the KR 210's datasheet speed (scale 1, no torque limit).
"""

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import account as ac  # noqa: E402
import module_arm_a as ma  # noqa: E402
import planpath as pp  # noqa: E402

GANTRY_MOVE_S = 2.5  # library/mechanisms-and-fastening.md: Güdel FP-5, 3 m on Y + 1 m on Z (D)


def bay_of_step(plan, n):
    if "_bay" not in plan:
        plan["_bay"] = {st["number"]: st.get("bay", 0) for st in plan["steps"]}
    return plan["_bay"].get(n, 0)


def main(argv):
    if len(argv) < 7:
        print(__doc__, file=sys.stderr)
        return 2
    plan = pp.load(argv[1])
    bound_text = open(argv[2]).read()
    params = pp.load(argv[3])
    full = [ma.moves_of(p, "module_arm_a") for p in argv[4:7]]
    bays = max(e.get("bay", 0) for e in plan["events"]) + 1
    rows = collections.OrderedDict()
    for b in range(bays):
        seen = collections.defaultdict(int)
        idx = {}
        for a in plan["arms"]:
            if a["name"] != "module_arm_a":
                continue
            for s in a["segments"]:
                if s["kind"] == "move":
                    idx[id(s)] = seen[s["step"]]
                    seen[s["step"]] += 1
        got = collections.defaultdict(float)
        for k, (o, c, t, chain) in enumerate(ac.bay_account(plan, bound_text, params, b)):
            for arm, kind, t0, t1, w, seg in chain:
                d = t1 - t0
                if arm == "module_arm_a":
                    got["module_arm_a: every piece on the path (a setter taking no time)"] += d
                    if kind == "move":
                        got["module_arm_a: its moves on the path"] += d
                        f = full[b][seg["step"]][idx[id(seg)]]
                        span = seg["t1"] - seg["t0"]
                        frac = d / span if span > 0 else 1.0
                        settle = span - f[1]
                        # The move at datasheet speed: full_s + settle in place of planned_s + settle.
                        got[
                            "module_arm_a: s saved, its moves on the path at the KR 210's datasheet speed"
                        ] += frac * (f[1] - f[3])
                        got[
                            "module_arm_a: s saved, its moves on the path at a gantry's %.1f s + settle"
                            % GANTRY_MOVE_S
                        ] += max(0.0, frac * (f[1] - GANTRY_MOVE_S))
                    elif kind == "wait":
                        got[
                            "module_arm_a: its waits on the path (on "
                            + pp.wait_on(seg["reason"])
                            + ")"
                        ] += d
                if arm in pp.PIN_ARMS and kind == "wait" and seg is not None:
                    who = pp.wait_on(seg["reason"])
                    if who.endswith("(passing)"):
                        got["pin arms waiting for another arm to pass (230: timed motion)"] += d
                        got["  of which %s for %s" % (arm, who)] += d
                if arm == "pin_arm_c" and k == 2:
                    got["pin_arm_c on stage 3's path (all its pieces)"] += d
                if w == "back to wait":
                    got["pin arm back to wait at a stage's end (222: ways_when_clear)"] += d
                if w.startswith("take rail") and arm == "module_arm":
                    got["rail take on the path (222: first_rail_early)"] += d
                if w == "take a pin magazine" or (
                    arm == "pin_arm_c"
                    and kind == "wait"
                    and k == 0
                    and seg is not None
                    and "bolt_arm" in seg["reason"]
                ):
                    got["pin_arm_c's magazine take and its wait in stage 1"] += d
                if arm in pp.PIN_ARMS and kind == "move" and seg is not None:
                    span = seg["t1"] - seg["t0"]
                    got["pin moves slower than the time model"] += d - seg["model_s"] * (
                        d / span if span > 0 else 1.0
                    )
        # The magazine wait's own size: module_arm_a's set of module 0 waits for pin_arm_c's
        # magazine; without it, the set waits for its rails' (0, 1) strap bolts.
        bolts = max(
            st["end"]
            for st in plan["steps"]
            if st.get("bay", 0) == b and st["what"] in ("bolt rail 0", "bolt rail 1")
        )
        for a in plan["arms"]:
            for seg in a["segments"]:
                if (
                    a["name"] == "module_arm_a"
                    and seg["kind"] == "wait"
                    and "pin magazine" in seg["reason"]
                    and bay_of_step(plan, seg["step"]) == b
                ):
                    got["module 0's set without the magazine wait (next: bolt rails 0, 1)"] += max(
                        0.0, seg["t1"] - max(bolts, seg["t0"])
                    )
        for key, v in got.items():
            rows.setdefault(key, [0.0] * bays)[b] = v
    print("# %s: re-timed lever sizes on the critical path (s)\n" % plan["layout"])
    print("| piece | " + " | ".join("bay %d" % b for b in range(bays)) + " | mean (cycle_s) |")
    print("|---|" + "---:|" * (bays + 1))
    main_ = [k for k in rows if not k.startswith("  ")]
    order = []
    for k in main_:
        order.append(k)
        if k.startswith("pin arms waiting"):
            order += sorted(k2 for k2 in rows if k2.startswith("  "))
    for key in order:
        vals = rows[key]
        print(
            "| %s | " % key
            + " | ".join("%.2f" % v for v in vals)
            + " | %.2f |" % (sum(vals) / bays)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
