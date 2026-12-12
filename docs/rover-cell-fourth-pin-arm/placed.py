#!/usr/bin/env python3
"""Task 272, R2-R3: a placed fourth pin arm's reach, and the pin side's floor with it.

    # R2: which holes the placed arm reaches (from its probe's checker report):
    python3 -I docs/rover-cell-fourth-pin-arm/placed.py reach <report.json> > reach_d.json
    # R3: 251's floor (pin_chain.py, unchanged) with pin_arm_d placed: its own poses (from
    # reach_d.json, kept per slot as 247's reach_poses.json), its own wait pose and track
    # figures (from the candidate's layout), and the other three arms as in 251 (checker reach):
    python3 -I docs/rover-cell-fourth-pin-arm/placed.py floor <plan> <layout> <candidate layout> \
        <reach_d.json> --chain V1 [--split-a]

reach: a hole counts for pin_arm_d when its work, approach and retreat poses were reached and
every nominal row that names it (reach, clearance, approach of `locate m/h`, `pin m/h`,
`swage m/h`) passes (247's rule, `extract_poses.py`); the rover-tolerance and lane-gap rows
are summary rows and are listed apart.

--split-a: V1 alone split between pin_arm_a and the placed arm: every step on the arm the plan
gives it (v44's work rows), except that at pin_arm_a's modules lp h1 and lp h3 may also go to
pin_arm_d where it reaches them, so that the two can run at once. pin_arm_b and pin_arm_c keep
their own rows. --plan-split: the same with nothing on pin_arm_d (the base it is measured from).
--c-cap Y: pin_arm_c's poses only at track <= Y (a sensitivity: pin_arm_d waits at 1.0, and the
checker found pin_arm_c's base 0.051 m into pin_arm_d's at module 8's h1, h3, track 1.1-1.25).
"""

import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-pin-chain"))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-pin-geometry"))
import pin_chain as pc  # noqa: E402  (251's, unchanged)

pr = pc.pr
pf = pr.pf
D = "pin_arm_d"
OFFS = {"1": 0, "2": 3, "3": 5}  # the stages' tube offsets in module pitches (247)


def reach(path):
    rep = json.load(open(path))
    r = rep["report"]
    stage_of = {}
    for s in r["steps"]:
        mm = re.match(r"(locate|swage) (\d+)/(\d+)$", s["what"]) if s.get("arm") == D else None
        if mm:
            stage_of[(int(mm.group(2)), int(mm.group(3)))] = s["stage"]
    bad = {}
    for row in r["rows"]:
        mm = re.search(r"(locate|pin|swage) (\d+)/(\d+)", row["item"])
        if (
            mm
            and row.get("arm") in (D, "", None)
            and row["check"] in ("reach", "clearance", "approach")
            and not row["pass"]
            and D in (row.get("arm") or row["item"])
        ):
            bad.setdefault((int(mm.group(2)), int(mm.group(3))), []).append(
                "%s %s %.4f" % (row["check"], row["item"], row["figure"])
            )
    out = {
        "layout": rep["layout"],
        "holes": {},
        "arms": {D: {}},
        "tolerance_rows": [
            "%s %s: %.4f (limit %.4f) %s; %s"
            % (
                row["check"],
                row["item"],
                row["figure"],
                row["limit"],
                "pass" if row["pass"] else "fail",
                row["detail"].split(";")[0],
            )
            for row in r["rows"]
            if row["check"] in ("rover", "gap")
        ],
    }
    for p in r["points"]:
        mm = re.match(r"(locate|swage) (\d+)/(\d+)$", p["item"])
        if p["arm"] != D or not mm:
            continue
        m, h = int(mm.group(2)), int(mm.group(3))
        kind = "lp" if mm.group(1) == "locate" else "swage"
        ok = (
            p["work_reached"]
            and p["approach_reached"]
            and p["retreat_reached"]
            and (m, h) not in bad
        )
        out["holes"].setdefault("%d/%d" % (m, h), {})[kind] = (
            "counts" if ok else "fails: " + "; ".join(bad.get((m, h), ["not reached"]))
        )
        key = "%d/%d/%s" % (m - OFFS[stage_of[(m, h)]], h, kind)
        if ok and key not in out["arms"][D]:
            out["arms"][D][key] = {
                "module": m,
                "track": p["track"],
                "qa": [math.radians(x) for x in p["approach_deg"]],
                "qr": [math.radians(x) for x in p["retreat_deg"]],
            }
    out["arms"][D] = dict(sorted(out["arms"][D].items()))
    json.dump(out, sys.stdout, indent=1)
    print()
    return 0


def plan_owner(layout):
    """(m, h, kind) -> arm, from the layout's locate and swage rows."""
    import make_geometry as mg

    own = {}
    for w in layout["work"]:
        if w["kind"] in ("locate", "swage"):
            for x in mg.make_m8.parse_points(w["points"]):
                own[(x // 4, x % 4, "lp" if w["kind"] == "locate" else "swage")] = w["arm"]
    return own


def floor(argv):
    plan_p, lay_p, cand_p, reach_p = argv[:4]
    rest = argv[4:]
    cap = None
    if "--c-cap" in rest:  # pin_arm_c's track at most this (out of pin_arm_d's waiting place)
        i = rest.index("--c-cap")
        cap = float(rest[i + 1])
        rest = rest[:i] + rest[i + 2 :]
    split_a = "--split-a" in rest or "--plan-split" in rest
    plan_split = "--plan-split" in rest
    rest = [x for x in rest if x not in ("--split-a", "--plan-split")]
    cand = json.load(open(cand_p))
    darm = next(a for a in cand["arms"] if a["name"] == D)
    poses = pr.slot_poses(reach_p)[D]
    base = json.load(open(lay_p))
    own = plan_owner(base)
    # pin_arm_d works only the holes the candidate gives it (the rows its checker run passed)
    mine_d = {k[:2] + (k[2],) for k, a in plan_owner(cand).items() if a == D}
    Base = pr.Model

    class Placed(Base):
        def __init__(self, plan, layout, reach_kind, n_arms, poses_path):
            Base.__init__(self, plan, layout, "checker", 4, poses_path)
            for k in [k for k in self.at if k[0] == D]:
                del self.at[k]
            for m, s in self.slots.items():
                for h in range(4):
                    for kind in ("lp", "swage"):
                        if (s, h, kind) in poses and (m, h, kind) in mine_d:
                            qa, qr = poses[(s, h, kind)]
                            self.at[(D, m, h, kind)] = (qa, qr, "placed", 0)
            # Every arm only where the candidate's track lets it stand (pin_arm_c's is cut to
            # -2.75..1.60 there: 247's probe posed it at module 8's h1, h2 from 2.15 and 1.85).
            lim = {a["name"]: (a["track"]["lo"], a["track"]["hi"]) for a in cand["arms"]}
            if cap is not None:
                lim["pin_arm_c"] = (lim["pin_arm_c"][0], cap)
            for k in [
                k
                for k, v in self.at.items()
                if not lim[k[0]][0] - 1e-9 <= v[0][6] <= lim[k[0]][1] + 1e-9
                or not lim[k[0]][0] - 1e-9 <= v[1][6] <= lim[k[0]][1] + 1e-9
            ]:
                del self.at[k]
            self.arms[D] = pf.Arm(darm, plan["figures"])
            self.wait[D] = [math.radians(x) for x in darm["wait_joints_deg"]] + [darm["wait_track"]]
            if split_a:
                for k in list(self.at):
                    an, m, h, kind = k
                    mine = own.get((m, h, kind))
                    if an == D:
                        if plan_split or not (
                            own.get((m, 0, "lp")) == "pin_arm_a" and kind == "lp" and h in (1, 3)
                        ):
                            del self.at[k]
                    elif an != mine:
                        del self.at[k]

    pr.Model = Placed
    note = (
        " pin_arm_d placed as %s (its own poses from %s, wait pose and track; every arm's "
        "poses within its track there%s)%s."
        % (
            cand["name"],
            os.path.basename(reach_p),
            "; pin_arm_c's track at most %.2f" % cap if cap is not None else "",
            (
                "; the plan's split: every step on the arm v44's rows give it, none on pin_arm_d"
                if plan_split
                else "; V1 alone split between pin_arm_a and pin_arm_d: every step on "
                "the plan's arm, lp h1 and h3 of pin_arm_a's modules also on pin_arm_d"
            )
            if split_a
            else "",
        )
    )
    real_print = print

    def tagged(*a, **k):
        if a and isinstance(a[0], str) and a[0].startswith("Chain (task 251)"):
            a = (a[0].rstrip("\n") + note + "\n",) + a[1:]
        return real_print(*a, **k)

    pc.print = tagged
    # The other three arms keep 247's reach_poses.json (pin_reach.py's default --poses);
    # pin_arm_d's come from reach_p above.
    return pc.main(["pin_chain.py", plan_p, lay_p] + rest + ["--reach", "checker", "--arms", "4"])


def main(argv):
    if len(argv) > 2 and argv[1] == "reach":
        return reach(argv[2])
    if len(argv) > 5 and argv[1] == "floor":
        return floor(argv[2:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
