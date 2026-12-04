r"""contexts.py: the ports, lane, tube and arms of the draws each move unlocks (run 175, R4).

    python3 probes_175/contexts.py --seeds 175001-175100

For each move of sample.GROUPS: the draws that become plannable with it alone
(generate.build re-run, as sample.py), counted by the set's sides and arms, so
that a move's feasibility can be read against the README's findings, which are
per side combination.
"""
import argparse
import collections
import sys

import sample


def ctx(cs):
    p, m = cs["ports"], cs["arms"]["models"]
    z = cs["tube"]["axis_z_m"]
    arms = "+".join(x.split("_")[0] for x in m if x != "kr210_r2700_2") or "kr210 only"
    return "mod %s rails %s pins %s bays %s | lane %.1f tube %s | %s, max %d%s" % (
        p["modules"], p["rails"], p["pin_magazines"], p["bays_out"], cs["base"]["lane_m"],
        "-" if z is None else "%.2f-%.2f" % tuple(z), arms, cs["arms"]["max_arms"],
        " | cap %d" % cs["checker"]["bay_time_cap_s"] if cs["checker"]["bay_time_cap_s"] else "")


# Classes the README records as not found, refuted or open (runs 156, 164).
KNOWN_HARD = {"KR210-only", "mod/rails opposite X", "pins+modules +X", "pins+rails +X",
              "pins+rails -X"}


def flags(cs):
    """The README's per-side findings a draw meets (layout_gen/rover/README.md, runs 156, 164)."""
    p, m = cs["ports"], cs["arms"]["models"]
    z = cs["tube"]["axis_z_m"]
    xs = {"+X", "-X"}
    f = []
    if "kr20_r1810_2" not in m and "ur10e" not in m:
        f.append("KR210-only")
    if p["modules"] in xs and p["rails"] in xs and p["modules"] != p["rails"]:
        f.append("mod/rails opposite X")
    if p["pin_magazines"] in xs and p["pin_magazines"] == p["rails"]:
        f.append("pins+rails %s" % p["rails"])
    if p["pin_magazines"] in xs and p["pin_magazines"] == p["modules"]:
        f.append("pins+modules %s" % p["modules"])
    if z is not None and z[0] >= 1.75 - 1e-9 and cs["base"]["lane_m"] > 3.9:
        f.append("tube>=1.75 at lane %.1f" % cs["base"]["lane_m"])
    return f or ["none of these"]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="175001-175100")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--combo", action="append", default=[],
                    help="moves added together (comma-separated GROUPS ids): print its gain only")
    a = ap.parse_args(argv)
    lo, hi = (int(x) for x in a.seeds.split("-"))
    blocked = [(s, cs) for s, cs in sample.draws(range(lo, hi + 1)) if sample.plan(cs)[0] == "none"]
    if a.combo:
        n = (hi - lo + 1) * 10
        for combo in a.combo:
            gids = combo.split(",")
            got = [cs for _, cs in blocked if sample.plannable(cs, gids)]
            clean = [cs for cs in got if not set(flags(cs)) & KNOWN_HARD]
            tiers = collections.Counter(sample.draw_1.tier_of(cs["id"]) for cs in got)
            print("%s: %d of %d draws (%.1f %%), clean %d (%.1f %%); %s"
                  % (combo, len(got), n, 100.0 * len(got) / n, len(clean), 100.0 * len(clean) / n,
                     dict(tiers)))
        return 0
    for gid, what, _ in sample.GROUPS:
        got = [cs for _, cs in blocked if sample.plannable(cs, [gid])]
        print("## %s (%s): %d draws alone" % (gid, what, len(got)))
        c = collections.Counter(ctx(cs) for cs in got)
        sides = collections.Counter(ctx(cs).split(" | ")[0] for cs in got)
        for k, v in sides.most_common(a.top):
            print("  %3d  %s" % (v, k))
        fl = collections.Counter(x for cs in got for x in flags(cs))
        print("  flags: " + ", ".join("%s %d" % kv for kv in fl.most_common()))
        sets = collections.Counter(" & ".join(flags(cs)) for cs in got)
        print("  flag sets: " + ", ".join("%s %d" % kv for kv in sets.most_common()))
        clean = [cs for cs in got if not set(flags(cs)) & KNOWN_HARD]
        print("  clean (no flag of a not-found/refuted/open class): %d" % len(clean))
        caps = collections.Counter(cs["checker"]["bay_time_cap_s"] for cs in got)
        maxa = collections.Counter(cs["arms"]["max_arms"] for cs in got)
        tubes = collections.Counter(str(cs["tube"]["axis_z_m"]) for cs in got)
        lanes = collections.Counter(cs["base"]["lane_m"] for cs in got)
        print("  caps %s; max_arms %s; tube %s; lane %s" % (dict(caps), dict(maxa), dict(tubes), dict(lanes)))
    allf = collections.Counter(x for _, cs in blocked for x in flags(cs))
    print("## all %d blocked draws, flags: %s" % (len(blocked), ", ".join("%s %d" % kv for kv in allf.most_common())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
