#!/usr/bin/env python3
"""Task 257 (R1, R2's chains), from task 234's account.py: a committed plan's one_bay_s and
cycle_s from the floor up, on v42 (TOPP-timed moves, `ways_when_clear`; three pin arms; a
stage's floor may be module_arm_a's group). New here: the track-limited seconds of every move on
the path are a term of their own (`--track`, track_time.cc's output: each move's planned time
less its time with the track's acceleration, speed and servo force lifted), taken out of the
arm's own term; "pin moves against the time model" is then TOPP with the track lifted - model_s.

    python3 -I docs/rover-cell-v42-time/account.py <plan.json> <cycle_bound output> \
        <bound parameter file> --track <track_time output> [--chains]

The floor is cycle_bound's (rover_cell/bound/cycle_bound.cc): exchange share + the stage
windows' floors w_s + the transfers. Each stage's floor w_s is the pin arms' group term
(`stage N window ... head H + work W + moves M + tail T`), and W is split here into the holes'
process over two arms and their visits (approach + retreat + settle), from the parameter file.
The plan's side of each stage is its critical path, walked back from the stage's close and
clipped to the stage's window (planpath.py), so its pieces tile the window. Each term below is
(what the path spends on it) - (what the floor gives it); the terms of a stage sum to its span
by construction, and the script checks the sums against the plan's events.

one_bay_s is bay 0 from its tube_in to its bay_out's end (layout/scorecard.md); cycle_s is
(the last bay_out's end - bay 0's tube_in) / 3. Standard library only; plans nothing.
"""

import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planpath as pp  # noqa: E402

TERMS = [
    (
        "floor",
        "floor w_s: cycle_bound's stage term (head + work / arms + moves + tail)",
        "cycle_bound `stage N window`",
    ),
    (
        "rail",
        "module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm)",
        "plan path; cycle_bound head",
    ),
    ("bolt", "bolt_arm (strap bolts) on the path", "plan path"),
    (
        "mset",
        "module_arm_a (module take, hold, set) on the path, less the floor's head, work "
        "and moves where they are this arm's (group module_arm)",
        "plan path; cycle_bound",
    ),
    (
        "proc",
        "pin process on the path, less the floor's even split of the stage's holes over "
        "the pin arms, or the floor's tail after the last set",
        "plan path; process_s; cycle_bound",
    ),
    (
        "legs",
        "pin legs and settles on the path, less the floor's visits",
        "plan path; cycle_bound work less process",
    ),
    (
        "mmodel",
        "pin moves at the time model (settle out), less the floor's moves",
        "plan Segment.model_s; cycle_bound moves",
    ),
    (
        "mslow",
        "pin moves against the time model (TOPP with the track lifted - model_s)",
        "plan Segment.model_s; track_time free_s",
    ),
    (
        "track",
        "track-limited seconds of every arm's moves on the path (planned - TOPP with the "
        "track's acceleration, speed and force lifted)",
        "track_time.cc (ToppTime twice)",
    ),
    (
        "pwait",
        "pin arms waiting on the path (for another arm to pass, or on its step)",
        "plan path",
    ),
    ("open", "waits for the stage's opening", "plan path"),
]
SETTLE = 0.3


def bound_stages(text):
    """[(window, head, who, work, moves, tail)] per stage, and the scalar lines."""
    st = []
    for m in re.finditer(
        r"^stage (\d+)\s+window\s+([\d.]+)\s+(\S+)\s+head ([\d.]+) \((\w+)\) \+ "
        r"work ([\d.]+) \+ moves ([\d.]+) \+ tail ([\d.]+)",
        text,
        re.M,
    ):
        st.append(
            dict(
                window=float(m.group(2)),
                group=m.group(3),
                head=float(m.group(4)),
                head_by=m.group(5),
                work=float(m.group(6)),
                moves=float(m.group(7)),
                tail=float(m.group(8)),
            )
        )
    npin = int(re.search(r"^group:pin_arms .*\) / (\d+) \+", text, re.M).group(1))
    for x in st:
        x["npin"] = npin
    ex = float(re.search(r"exchange share .* = ([\d.]+) s", text).group(1))
    bound = float(re.search(r"^bound_s ([\d.]+)", text, re.M).group(1))
    tr = re.search(r"transfers ([\d.]+)\s*$", re.search(r"^stages .*$", text, re.M).group(0))
    return st, ex, bound, float(tr.group(1))


TRACK = {}  # (arm, step, t0 rounded) -> track-limited seconds of that move


def load_track(path):
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        arm, step, t0, t1, planned, replay, noacc, free = line.split()
        TRACK[(arm, int(step), round(float(t0), 4))] = (
            float(planned) - float(free),
            float(planned) - float(noacc),
        )


def track_of(arm, s, frac):
    if s is None or s["kind"] != "move":
        return 0.0
    return TRACK.get((arm, s["step"], round(s["t0"], 4)), (0.0, 0.0))[0] * frac


def stage_account(plan, steps, o, c, fl, holes_n, proc_per_hole):
    """{term: s} for one stage window [o, c] against its floor fl."""
    path = pp.stage_path(plan, o, c)
    t = collections.defaultdict(float)
    t["floor"] = fl["window"]
    # The floor's head goes to the arm whose group the bound names (rail_arm is the arm
    # module_arm, module_arm the arm module_arm_a); a tail by the path goes to the pin side (it
    # is the module's locate-pins and swage after the stage's last set).
    head_row = {"rail_arm": "rail", "module_arm": "mset", "bolt_arm": "bolt"}.get(
        fl["head_by"], "proc"
    )
    t[head_row] -= fl["head"]
    t["proc"] -= fl["tail"]
    if fl["group"] == "group:pin_arms":
        # The pin arms' work over npin arms: the holes' process, the rest their visits.
        proc_f = holes_n * proc_per_hole / float(fl["npin"])
        t["proc"] -= proc_f
        t["legs"] -= fl["work"] - proc_f
        t["mmodel"] -= fl["moves"]
    elif fl["group"] == "group:module_arm":
        # module_arm_a's group binds: its takes, sets and moves are the floor's work.
        t["mset"] -= fl["work"] + fl["moves"]
    else:
        raise SystemExit("stage floor of %s: not accounted" % fl["group"])
    chain = []
    for arm, kind, t0, t1, s in path:
        d = t1 - t0
        chain.append((arm, kind, t0, t1, pp.what(steps, s), s))
        if kind == "move" and s is not None:
            full = s["t1"] - s["t0"]
            tr = track_of(arm, s, d / full if full > 0 else 1.0)
            t["track"] += tr
            d -= tr  # the rest of the piece goes to the arm's own term
        if arm in pp.PIN_ARMS:
            if kind == "work":
                t["proc"] += d
            elif kind in ("approach", "retreat"):
                t["legs"] += d
            elif kind == "move":
                full = s["t1"] - s["t0"]
                frac = (t1 - t0) / full if full > 0 else 1.0
                model = s["model_s"] * frac
                settle = min(SETTLE, model) if s["model_s"] > 0 else 0.0
                t["legs"] += settle * frac
                t["mmodel"] += model - settle * frac
                t["mslow"] += d - model
            else:
                t["pwait"] += d
        elif arm == "module_arm":
            t["rail"] += d
        elif arm == "bolt_arm":
            t["bolt"] += d
        elif arm == "module_arm_a":
            t["mset"] += d
        else:
            t["open"] += d
    return t, chain


def pose_of(plan, steps, arm, wait):
    """Where an arm waits: the end of its segment before the wait (task 257)."""
    segs = [g for a in plan["arms"] if a["name"] == arm for g in a["segments"]]
    prev = None
    for g in segs:
        if g is wait:
            break
        if g["kind"] != "wait":
            prev = g
    if prev is None:
        return "its wait pose"
    if prev["kind"] == "move":
        return prev.get("to", "") or "?"
    return "%s of %s" % (prev["kind"], steps.get(prev["step"], {}).get("what", "?"))


def bay_account(plan, bound_text, params, bay):
    st, ex, _, _ = bound_stages(bound_text)
    steps = pp.steps_of(plan)
    stages = params["staging"]["stages"]
    proc = sum(params["kinds"][k]["process_s"]["value"] for k in ("locate", "pin", "swage"))
    per_hole = params["bay"]["pins_per_module"]["value"]
    out = []
    for k, (o, c) in enumerate(pp.stage_windows(plan, bay)):
        n = len(stages[k]["modules"]["value"]) * per_hole
        t, chain = stage_account(plan, steps, o, c, st[k], n, proc)
        out.append((o, c, t, chain))
    return out


def fmt(v):
    return "%.2f" % v


def table(rows_by_stage, head, extra_rows, total, check_label, check):
    n = len(rows_by_stage)
    print("| term | source | " + " | ".join("stage %d" % (k + 1) for k in range(n)) + " | total |")
    print("|---|---|" + "---:|" * (n + 1))
    for row in extra_rows[:head]:
        print("| %s | %s |" % (row[0], row[1]) + " |" * n + " %s |" % fmt(row[2]))
    for key, label, src in TERMS:
        vals = [r[key] for r in rows_by_stage]
        if all(abs(v) < 0.005 for v in vals):
            continue
        print(
            "| %s | %s | " % (label, src)
            + " | ".join(fmt(v) for v in vals)
            + " | %s |" % fmt(sum(vals))
        )
    spans = [sum(r.values()) for r in rows_by_stage]
    print(
        "| stage span (sum of the terms above) | plan events | "
        + " | ".join(fmt(v) for v in spans)
        + " | %s |" % fmt(sum(spans))
    )
    for row in extra_rows[head:]:
        print("| %s | %s |" % (row[0], row[1]) + " |" * n + " %s |" % fmt(row[2]))
    print("| **%s** | sum of the rows | " % check_label + " |" * n + " **%s** |" % fmt(total))
    print(
        "\n%s: plan %.4f, terms %.4f, difference %.4f s"
        % (check_label, check, total, total - check)
    )


def main(argv):
    if len(argv) < 4:
        print(__doc__, file=sys.stderr)
        return 2
    plan = pp.load(argv[1])
    bound_text = open(argv[2]).read()
    params = pp.load(argv[3])
    chains = "--chains" in argv
    if "--track" in argv:
        load_track(argv[argv.index("--track") + 1])
    st, ex, bound, transfers = bound_stages(bound_text)
    bays = max(e.get("bay", 0) for e in plan["events"]) + 1
    first_in = params["exchange"]["first_in_s"]["value"]
    last_out = params["exchange"]["last_out_s"]["value"]
    acc = [bay_account(plan, bound_text, params, b) for b in range(bays)]

    def bay_extra(b):
        one, trs = pp.bay_events(plan, b)
        tr = sum(e["t1"] - e["t0"] for e in trs)
        return tr

    print("# %s: from cycle_bound's floor to the plan" % plan["layout"])
    print(
        "\nfloor (cycle_bound bound_s) %.3f s; plan one_bay_s %.2f s, cycle_s %.2f s\n"
        % (
            bound,
            plan["events"][[e["kind"] for e in plan["events"]].index("bay_out")]["t1"],
            max(e["t1"] for e in plan["events"]) / bays,
        )
    )

    # One bay (bay 0).
    one, _ = pp.bay_events(plan, 0)
    one_bay = one["bay_out"]["t1"] - one["tube_in"]["t0"]
    tr0 = bay_extra(0)
    rows = [a[2] for a in acc[0]]
    stage_sum = sum(sum(r.values()) for r in rows)
    print("## Bay 0 (one_bay_s)\n")
    extra = [
        (
            "first in + last out (tube_in, clamp; bay_out)",
            "parameter file `exchange`",
            first_in + last_out,
        ),
        (
            "transfers between stages (two, at the least transfer)",
            "cycle_bound `stages`",
            transfers,
        ),
        ("transfers beyond the least", "plan events", tr0 - transfers),
    ]
    total = extra[0][2] + extra[1][2] + extra[2][2] + stage_sum
    table(rows, 2, extra, total, "one_bay_s", one_bay)
    print(
        "\nfloor of one bay: first in + last out + transfers + sum of w_s = %.3f s"
        % (first_in + last_out + transfers + sum(s["window"] for s in st))
    )

    # Three bays (cycle_s): the mean of each bay's stage terms.
    print("\n## Three bays, the mean (cycle_s)\n")
    mean = []
    for k in range(len(st)):
        m = collections.defaultdict(float)
        for b in range(bays):
            for key, v in acc[b][k][2].items():
                m[key] += v / bays
        mean.append(m)
    tr_mean = sum(bay_extra(b) for b in range(bays)) / bays
    span = max(e["t1"] for e in plan["events"]) - one["tube_in"]["t0"]
    extra = [
        (
            "exchange share (first_in + last_out + 2 between) / 3",
            "cycle_bound `exchange share`",
            ex,
        ),
        (
            "transfers between stages (two, at the least transfer)",
            "cycle_bound `stages`",
            transfers,
        ),
        ("transfers beyond the least", "plan events", tr_mean - transfers),
    ]
    stage_sum = sum(sum(r.values()) for r in mean)
    total = ex + transfers + (tr_mean - transfers) + stage_sum
    table(mean, 2, extra, total, "cycle_s", span / bays)

    print("\n## Stage spans per bay (s)\n")
    print("| bay | " + " | ".join("stage %d" % (k + 1) for k in range(len(st))) + " |")
    print("|---|" + "---:|" * len(st))
    for b in range(bays):
        print("| %d | " % b + " | ".join(fmt(c - o) for o, c, _, _ in acc[b]) + " |")
    print("| floor w_s | " + " | ".join(fmt(s["window"]) for s in st) + " |")

    # Re-timed lever sizes: what the path spends on a piece a lever would take off it, the mean
    # over the bays (cycle_s) and bay 0 (one_bay_s). Each is an upper bound on that lever's gain
    # with the rest of the plan held (the next-longest chain may take over).
    print(
        "\n## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)\n"
    )
    print("| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |")
    print("|---|---:|---:|---:|---:|")
    pieces = collections.OrderedDict()
    for b in range(bays):
        got = collections.defaultdict(float)
        for k, (o, c, t, chain) in enumerate(acc[b]):
            first_take = True
            for arm, kind, t0, t1, w, seg in chain:
                d = t1 - t0
                if w.startswith("take rail") and arm == "module_arm" and first_take:
                    got["first rail take of a stage on the path (module_arm)"] += d
                if w.startswith("set rail") or w.startswith("bolt rail"):
                    first_take = False
                if w == "back to wait":
                    got[
                        "pin arm back to its wait pose at a stage's end (transfer, bay_out wait)"
                    ] += d
                if w.startswith("bolt rail"):
                    got["strap bolt on the path (the set waits for its rails' bolts)"] += d
                if (
                    kind == "wait"
                    and seg is not None
                    and pp.wait_on(seg["reason"]).endswith("(passing)")
                    and arm in pp.PIN_ARMS
                ):
                    got["pin arm waiting for another arm to pass"] += d
                if (
                    kind == "wait"
                    and seg is not None
                    and arm in pp.PIN_ARMS
                    and not pp.wait_on(seg["reason"]).endswith("(passing)")
                ):
                    got["pin arm waiting on another arm's step"] += d
                if arm in pp.PIN_ARMS and kind == "move" and seg is not None:
                    full = seg["t1"] - seg["t0"]
                    got["pin moves against the time model (track lifted)"] += (
                        d
                        - seg["model_s"] * (d / full if full > 0 else 1.0)
                        - track_of(arm, seg, d / full if full > 0 else 1.0)
                    )
                if kind == "move" and seg is not None:
                    full = seg["t1"] - seg["t0"]
                    got["track-limited seconds, every arm's moves"] += track_of(
                        arm, seg, d / full if full > 0 else 1.0
                    )
                if arm == "module_arm_a" and kind == "move" and seg is not None:
                    got["module_arm_a moves on the path"] += d
                if arm == "module_arm_a" and w.startswith("take module"):
                    got["module take on the path (module_arm_a)"] += d
                    if (
                        k > 0
                        and seg is not None
                        and all(
                            not x[4].startswith("take module")
                            or x[0] != "module_arm_a"
                            or x[2] >= t0 - 1e-9
                            or x[4] == w
                            for x in chain
                        )
                    ):
                        got["first module take of stages 2 and 3 on the path"] += d
                if kind in ("approach", "retreat") and seg is not None:
                    got["legs on the path above the leg law at full speed (d x (1 - scale))"] += (
                        d * (1.0 - seg.get("speed_scale", 1.0))
                    )
        for key, v in got.items():
            pieces.setdefault(key, [0.0] * bays)[b] = v
    for key, vals in pieces.items():
        print(
            "| %s | " % key + " | ".join(fmt(v) for v in vals) + " | %s |" % fmt(sum(vals) / bays)
        )

    # R2: who holds each stage of bay 0's path, by arm and kind (the pieces tile the span).
    print("\n## Bay 0: who holds each stage's critical path (s)\n")
    hold = []
    for k, (o, c, t, chain) in enumerate(acc[0]):
        h = collections.defaultdict(float)
        for arm, kind, t0, t1, w, seg in chain:
            if kind in ("move", "approach", "retreat"):
                kk = "moves and legs"
            elif kind == "work":
                kk = "work"
            elif kind == "wait" and seg is not None:
                kk = "waits on " + pp.wait_on(seg["reason"])
            else:
                kk = kind
            h[(arm, kk)] += t1 - t0
        hold.append(h)
    keys = sorted({x for h in hold for x in h})
    side = lambda arm: (
        "module side (module_arm_a)"
        if arm == "module_arm_a"
        else "pin side"
        if arm in pp.PIN_ARMS
        else "rails (module_arm)"
        if arm == "module_arm"
        else "bolts (bolt_arm)"
        if arm == "bolt_arm"
        else "opening"
    )
    print(
        "| side | arm | kind | "
        + " | ".join("stage %d" % (k + 1) for k in range(len(hold)))
        + " | bay 0 |"
    )
    print("|---|---|---|" + "---:|" * (len(hold) + 1))
    for arm, kk in sorted(keys, key=lambda x: (side(x[0]), x)):
        vals = [h.get((arm, kk), 0.0) for h in hold]
        print(
            "| %s | %s | %s | " % (side(arm), arm, kk)
            + " | ".join(fmt(v) for v in vals)
            + " | %s |" % fmt(sum(vals))
        )
    for sd in sorted({side(a) for a, _ in keys}):
        vals = [sum(v for (a, _), v in h.items() if side(a) == sd) for h in hold]
        print(
            "| **%s** | | all | " % sd
            + " | ".join(fmt(v) for v in vals)
            + " | %s |" % fmt(sum(vals))
        )
    print(
        "| **stage span** | | | "
        + " | ".join(fmt(c - o) for o, c, _, _ in acc[0])
        + " | %s |" % fmt(sum(c - o for o, c, _, _ in acc[0]))
    )

    if chains:
        print(
            "\n## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)\n"
        )
        for k, (o, c, t, chain) in enumerate(acc[0]):
            print("### Stage %d: %.2f -> %.2f (%.2f s)\n" % (k + 1, o, c, c - o))
            runs = []
            for arm, kind, t0, t1, w, s in chain:
                label = (
                    w
                    if kind not in ("wait", "gap")
                    else ("wait on " + pp.wait_on(s["reason"]) if s else kind)
                )
                if kind == "wait" and s is not None:  # task 257: where it waits, and why
                    label += " at " + pose_of(plan, pp.steps_of(plan), arm, s)
                    m = re.match(r"for \w+ to pass: (\S+) to (\S+)", s["reason"])
                    if m:
                        label += " (%s to %s)" % (m.group(1), m.group(2))
                if kind in ("approach", "retreat", "move", "work") and w:
                    label = w
                if (
                    runs
                    and runs[-1][0] == arm
                    and (runs[-1][3] == label or kind in ("approach", "retreat"))
                ):
                    runs[-1][2] = t1
                    continue
                if runs and runs[-1][0] == arm and kind == "work" and runs[-1][3] == w:
                    runs[-1][2] = t1
                    continue
                runs.append([arm, t0, t1, label])
            # merge consecutive pieces of the same arm and label
            merged = []
            for r in runs:
                if merged and merged[-1][0] == r[0] and merged[-1][3] == r[3]:
                    merged[-1][2] = r[2]
                else:
                    merged.append(r)
            for arm, t0, t1, label in merged:
                print("- %7.2f - %7.2f (%6.2f) %s: %s" % (t0 - o, t1 - o, t1 - t0, arm, label))
            print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
