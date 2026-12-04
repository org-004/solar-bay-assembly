r"""sample.py: which moves the rover generator lacks, over many held-out draws (run 175).

    python3 probes_175/sample.py --seeds 175001-175100 --csv probes_175/draws.csv \
        --md probes_175/tables.md
    python3 probes_175/sample.py --public --csv probes_175/public.csv --md probes_175/public.md

Draws the 10 held-out sets of each seed with draw_1.held_out_sets (the code
`draw_1.py --held-out SEED` and `harness.py --held-out-seed SEED` run) and
plans each with generate.build, the generator's own move choice, followed by
the same conformity test generate.main applies before its check. It never
calls the checker: it stops where generate.main would call full_check.

Per draw it records the status the generator would reach:
  written   a layout with restatements only (written without a check)
  check     a layout whose moves go to the generator's full check
  differs   a layout that still differs from the set (generate exits 1)
  none      no layout: the moves it lacks (`missing`, the generator's words)
Each missing entry maps to one buildable move (GROUPS): the move key with
"mirror_x of " stripped, and the case a shown move refuses (its ValueError).

Gains: a group is "added" by running generate.build again with the group's
keys appended to generate.SHOWN and its refusals turned into no-ops
(moves.MOVES patched for the call), so the alternate templates and the
mirror are tried exactly as the generator tries them. A draw counts as
plannable when build returns a layout (conformity is not asked of a no-op
move's layout).
"""

import argparse
import collections
import contextlib
import csv
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "rover"))
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "bench"))

import conform  # noqa: E402
import conform_rover  # noqa: E402
import draw_1  # noqa: E402
import generate  # noqa: E402
import moves  # noqa: E402
import schema  # noqa: E402

# Buildable moves: (id, what it is, [(move key, text of the refusal or None)]).
GROUPS = [
    ("kr210_only", "pin and bolt arms when the set allows neither KR 20 nor UR10e (KR 210 only)",
     [("no_kr20", "only UR10e pin arms are built"),
      ("no_kr10 kr20", "neither a UR10e nor a KR 20")]),
    ("modules_-X", "modules port -X (not built)", [("modules_port -X", None)]),
    ("pins_+X", "pin magazines port +X (not built)", [("pins_port +X", None)]),
    ("rails_-X", "rails port -X (not built)", [("rails_port -X", None)]),
    ("lane4.2_tube>=1.75", "lane 4.2 m with the tube's axis at 1.75 m or higher",
     [("lane_wider 4.2", "tube's axis must be at 1.60 m")]),
    ("modules_+X4.0_tube>=1.75", "modules +X at the 4.0 m lane with the tube at 1.75 m or higher",
     [("modules_port +X 4.0", "needs the tube at 1.60 m")]),
    ("modules_+X_lane4.2", "modules +X at the 4.2 m lane",
     [("modules_port +X 4.0", "+X wide built at the 4.0 m lane only")]),
    ("ur10e_pins_-X_no_kr20", "UR10e pin arms with pins -X (deck nests of pins_port -X)",
     [("no_kr20", "pins -X need the deck nests")]),
    ("bays_+Y_pins_+Y_floor", "bays +Y with pins +Y on the lane floor",
     [("bays_port +Y", "only bays +Y with tubes")]),
]
GROUP_IDS = [g[0] for g in GROUPS]
TIERS = ["loose", "nominal", "tight"]


def split(entry):
    """(move key, refusal text or None, via mirror) of one missing entry."""
    mirror = entry.startswith("mirror_x of ")
    if mirror:
        entry = entry[len("mirror_x of "):]
    if " (" in entry and entry.endswith(")"):
        key, why = entry.split(" (", 1)
        return key, why[:-1], mirror
    return entry, None, mirror


def group_of(entry):
    key, why, _ = split(entry)
    for gid, _, matchers in GROUPS:
        for k, text in matchers:
            if k == key and (text is None) == (why is None) and (text is None or text in why):
                return gid
    return "other: " + entry  # kept whole so that no draw is lost


@contextlib.contextmanager
def added(gids):
    """generate.build with the groups' moves allowed and their refusals dropped."""
    shown, saved = list(generate.SHOWN), dict(moves.MOVES)
    for gid, _, matchers in GROUPS:
        if gid not in gids:
            continue
        for key, text in matchers:
            if text is None:
                generate.SHOWN.append(key)
            else:
                def wrap(f, text=text):
                    def g(cs, lay):
                        try:
                            return f(cs, lay)
                        except ValueError as e:
                            if text in str(e):
                                return None
                            raise
                    return g
                moves.MOVES[key] = wrap(moves.MOVES[key])
    try:
        yield
    finally:
        generate.SHOWN[:] = shown
        moves.MOVES.clear()
        moves.MOVES.update(saved)


def plan(cs):
    """The generator's plan step: (status, template, moves used, missing)."""
    lay, template, used, missing = generate.build(cs)
    if lay is None:
        return "none", template, used, missing
    diffs = conform_rover.differences(cs, lay) + conform.tool_differences(lay)
    if diffs:
        return "differs", template, used, diffs
    return ("check" if generate.combination(used) else "written"), template, used, []


def full_signature(cs, missing):
    """The moves a draw lacks in all: the generator reports a shown move's
    refusal only up to the first one it meets, so add what it names and plan
    again until it plans (or names nothing new: "stuck")."""
    sig = {group_of(m) for m in missing}
    while True:
        with added(sig):
            lay, _, _, more = generate.build(cs)
        if lay is not None:
            return sorted(sig), True
        new = {group_of(m) for m in more} - sig
        if not new:
            return sorted(sig), False
        sig |= new


def plannable(cs, gids):
    with added(gids):
        return generate.build(cs)[0] is not None


def draws(seeds):
    for seed in seeds:
        for cs in draw_1.held_out_sets(seed):
            problems = schema.validate(cs)
            if problems:
                raise SystemExit("%s of seed %d: %s" % (cs["id"], seed, problems))
            yield seed, cs


def public():
    for f in sorted(glob.glob(os.path.join(ROOT, "layout_gen", "bench", "sets_1", "rv_*.json"))):
        with open(f, encoding="utf-8") as fh:
            yield "public", json.load(fh)


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    return "%.1f %%" % (100.0 * k / n) if n else "-"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--seeds", default="175001-175100", help="FIRST-LAST held-out seeds")
    ap.add_argument("--public", action="store_true", help="the 30 public sets instead")
    ap.add_argument("--csv", required=True)
    ap.add_argument("--md", required=True)
    a = ap.parse_args(argv)
    if a.public:
        source = list(public())
    else:
        lo, hi = (int(x) for x in a.seeds.split("-"))
        source = list(draws(range(lo, hi + 1)))

    rows = []
    for seed, cs in source:
        status, template, used, missing = plan(cs)
        first = sorted({group_of(m) for m in missing}) if status == "none" else []
        sig, closed = full_signature(cs, missing) if status == "none" else ([], True)
        rows.append({
            "seed": seed, "id": cs["id"], "tier": draw_1.tier_of(cs["id"]),
            "cap_s": cs["checker"]["bay_time_cap_s"] or "", "status": status,
            "template": template, "moves": " ; ".join(generate.combination(used)),
            "missing": " ; ".join(missing), "first_named": " + ".join(first),
            "signature": " + ".join(sig) + ("" if closed else " + (stuck)"),
            "_cs": cs, "_sig": tuple(sig)})
    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if not k.startswith("_")],
                           extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    tiers = [t for t in ["anchor"] + TIERS if any(r["tier"] == t for r in rows)]
    nt = collections.Counter(r["tier"] for r in rows)
    out = ["# %s: %d draws (%s)" % ("public sets" if a.public else "held-out seeds " + a.seeds, n,
                                    ", ".join("%s %d" % (t, nt[t]) for t in tiers)), ""]

    # Status today.
    st = collections.Counter((r["tier"], r["status"]) for r in rows)
    out += ["## Plan step today", "",
            "| status | " + " | ".join(tiers) + " | all | share |",
            "|---|" + "---|" * (len(tiers) + 2)]
    for s in ("written", "check", "differs", "none"):
        k = sum(st[(t, s)] for t in tiers)
        out.append("| %s | %s | %d | %s |" % (s, " | ".join(str(st[(t, s)]) for t in tiers),
                                              k, pct(k, n)))
    ok = sum(1 for r in rows if r["status"] in ("written", "check"))
    lo_, hi_ = wilson(ok, n)
    out += ["", "Predicted plannable today: %d of %d = %s (95 %% Wilson %.1f-%.1f %%)."
            % (ok, n, pct(ok, n), 100 * lo_, 100 * hi_), ""]

    # Signatures.
    stuck = sum(1 for r in rows if r["signature"].endswith("(stuck)"))
    sigs = collections.Counter(r["_sig"] for r in rows if r["status"] == "none")
    bytier = collections.Counter((r["_sig"], r["tier"]) for r in rows if r["status"] == "none")
    out += ["## Lacking-move signatures (exact set of moves missing)", "",
            "The moves the generator names, then those it names once they are added, until it "
            "plans (%d draws never do: none)." % stuck, "",
            "| signature | count | share | " + " | ".join(tiers) + " |",
            "|---|---|---|" + "---|" * len(tiers)]
    out.append("| (plannable today) | %d | %s | %s |" % (
        ok, pct(ok, n), " | ".join(str(st[(t, "written")] + st[(t, "check")]) for t in tiers)))
    for sig, k in sorted(sigs.items(), key=lambda x: (-x[1], x[0])):
        out.append("| %s | %d | %s | %s |" % (" + ".join(sig), k, pct(k, n),
                                             " | ".join(str(bytier[(sig, t)]) for t in tiers)))
    dif = sum(1 for r in rows if r["status"] == "differs")
    out += ["| (built, still differs) | %d | %s | %s |" % (
        dif, pct(dif, n), " | ".join(str(st[(t, "differs")]) for t in tiers)),
        "| **total** | **%d** | 100 %% | %s |" % (n, " | ".join(str(nt[t]) for t in tiers)), ""]

    # How often each group is in a signature.
    need = collections.Counter(g for r in rows for g in r["_sig"])
    needt = collections.Counter((g, r["tier"]) for r in rows for g in r["_sig"])
    out += ["## Draws whose signature holds each move", "",
            "| move | draws | share | " + " | ".join(tiers) + " |", "|---|---|---|" + "---|" * len(tiers)]
    for g, k in need.most_common():
        out.append("| %s | %d | %s | %s |" % (g, k, pct(k, n), " | ".join(str(needt[(g, t)]) for t in tiers)))
    out.append("")

    if not a.public:
        # Gains, by generate.build with the moves added.
        blocked = [r for r in rows if r["status"] == "none"]
        memo = {}

        def gain(gids):
            key = frozenset(gids)
            if key not in memo:
                got = [r for r in blocked if plannable(r["_cs"], key)]
                memo[key] = (len(got), collections.Counter(r["tier"] for r in got))
            return memo[key]

        out += ["## Gain per move: draws that become plannable (generate.build re-run)", "",
                "Share of all %d draws. Greedy: the move, then the partner that gains most with it, "
                "then the third." % n, "",
                "| move | alone | + partner 1 | together | + partner 2 | together (three) |",
                "|---|---|---|---|---|---|"]
        singles = sorted(GROUP_IDS, key=lambda g: -gain([g])[0])
        for g in singles:
            k1 = gain([g])[0]
            p1 = max((h for h in GROUP_IDS if h != g), key=lambda h: (gain([g, h])[0], -GROUP_IDS.index(h)))
            k2 = gain([g, p1])[0]
            p2 = max((h for h in GROUP_IDS if h not in (g, p1)),
                     key=lambda h: (gain([g, p1, h])[0], -GROUP_IDS.index(h)))
            k3 = gain([g, p1, p2])[0]
            out.append("| %s | %d (%s) | %s | %d (%s) | %s | %d (%s) |"
                       % (g, k1, pct(k1, n), p1, k2, pct(k2, n), p2, k3, pct(k3, n)))
        # Greedy sequence from today.
        out += ["", "## Greedy sequence from today (plannable rate after each move)", "",
                "| step | move added | newly plannable | plannable rate | loose | nominal | tight |",
                "|---|---|---|---|---|---|---|"]
        chosen, prev = [], 0
        out.append("| 0 | (today) | - | %s | %s |" % (pct(ok, n), " | ".join(
            pct(st[(t, "written")] + st[(t, "check")], nt[t]) for t in TIERS)))
        while len(chosen) < len(GROUP_IDS):
            best = max((h for h in GROUP_IDS if h not in chosen),
                       key=lambda h: (gain(chosen + [h])[0], -GROUP_IDS.index(h)))
            k, ct = gain(chosen + [best])
            if k == prev:
                break
            chosen.append(best)
            out.append("| %d | %s | %d | %s | %s |" % (len(chosen), best, k - prev, pct(ok + k, n), " | ".join(
                pct(st[(t, "written")] + st[(t, "check")] + ct[t], nt[t]) for t in TIERS)))
            prev = k
        everything = gain(GROUP_IDS)[0]
        out += ["", "All %d moves together: %d of %d blocked draws plannable (%s of all)."
                % (len(GROUP_IDS), everything, len(blocked), pct(ok + everything, n)), ""]
    with open(a.md, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
