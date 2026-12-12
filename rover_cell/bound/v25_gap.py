#!/usr/bin/env python3
"""v25_gap.py: where v25's committed plan spends the time the bound does not.

Reads rover_cell/plans/<v25 layout>.json (the committed plan of versions.json's v25) and,
for every bay's window (end of its clamp to start of its release) and for each
group of arms, splits the arms' time in the window into the categories the
bound counts and those it does not: process (work segments of steps that touch
the bay), legs (their approach and retreat segments), settle (0.3 s of each
move into such a step), move beyond settle, tool changes, pin magazine takes,
module and rail takes, other steps, and waiting. Prints seconds per arm,
averaged over the arms of the group and the bays, and the exchanges.

    python3 -I rover_cell/bound/v25_gap.py
    python3 -I rover_cell/bound/v25_gap.py rover_cell/plans/rover_cell_v1.json   # another plan (run 107)
With a plan named, the groups are its arms: every pin_arm* one group, each other
arm a group of its own.
Standard library only; run from the repository's root.
"""

import json
import sys

PLAN = (
    "rover_cell/plans/flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_"
    "clear_out_infeed_rail_mag_early_next_fill_pallet_near_borrowed_early.json"
)
GROUPS = {"pin_arms": ["pin_arm_a", "pin_arm_b", "pin_arm_c"], "module_arm": ["module_arm"]}
TOUCH = ("set rail", "bolt rail", "set module", "locate", "pin ", "swage")


def category(what, kind):
    if kind == "wait":
        return "wait"
    if what.startswith(TOUCH):
        return {"work": "process", "approach": "legs", "retreat": "legs"}.get(kind, kind)
    if what.startswith("tool change") or what.startswith("back to wait"):
        return "tool change and parking"
    if what.startswith("take a pin magazine"):
        return "pin magazine take"
    if what.startswith("take"):
        return "rail and module takes"
    return "other: " + what


def main():
    plan = json.load(open(sys.argv[1] if len(sys.argv) > 1 else PLAN))
    settle = plan["figures"]["settle_s"]
    what = {s["number"]: s["what"] for s in plan["steps"]}
    ev = {(e["bay"], e["kind"]): e for e in plan["events"]}
    bays = plan["bays"]
    windows = [(ev[(b, "clamp")]["t1"], ev[(b, "release")]["t0"]) for b in range(bays)]
    end = ev[(bays - 1, "bay_out")]["t1"]
    print("cycle_s %.3f" % (end / bays))
    ex = [ev[(b + 1, "clamp")]["t1"] - ev[(b, "release")]["t0"] for b in range(bays - 1)]
    print(
        "first_in %.3f, between %s, last_out %.3f, exchange share %.3f"
        % (
            windows[0][0],
            " ".join("%.3f" % x for x in ex),
            end - windows[-1][1],
            (windows[0][0] + sum(ex) + end - windows[-1][1]) / bays,
        )
    )
    print(
        "windows %s, mean %.3f"
        % (" ".join("%.3f" % (b - a) for a, b in windows), sum(b - a for a, b in windows) / bays)
    )
    arms = {a["name"]: a for a in plan["arms"]}
    groups = GROUPS
    if len(sys.argv) > 1:
        groups = {"pin_arms": [n for n in arms if n.startswith("pin_arm")]}
        groups.update({n: [n] for n in arms if not n.startswith("pin_arm")})
    for group, names in groups.items():
        total = {}
        for name in names:
            for seg in arms[name]["segments"]:
                for a, b in windows:
                    t = max(0.0, min(b, seg["t1"]) - max(a, seg["t0"]))
                    if t <= 0:
                        continue
                    c = category(what.get(seg["step"], "?"), seg["kind"])
                    if c == "move":
                        s = (
                            min(t, settle)
                            if seg["t1"] <= b
                            else max(0.0, t - (seg["t1"] - seg["t0"] - settle))
                        )
                        total["settle"] = total.get("settle", 0.0) + s
                        total["move beyond settle"] = total.get("move beyond settle", 0.0) + t - s
                    else:
                        total[c] = total.get(c, 0.0) + t
        n = len(names) * bays
        print(
            "\n%s: seconds a window, per arm (mean of %d arms x %d bays)"
            % (group, len(names), bays)
        )
        for c, t in sorted(total.items(), key=lambda kv: -kv[1]):
            print("  %-28s %8.3f" % (c, t / n))
        print("  %-28s %8.3f" % ("sum", sum(total.values()) / n))


if __name__ == "__main__":
    main()
