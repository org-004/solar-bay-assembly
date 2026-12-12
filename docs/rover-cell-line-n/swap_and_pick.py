#!/usr/bin/env python3
"""Task 385 R4: does the twin head's A6 swap and the presenter pick fit where M's plans put them?

Line M's rivet arms (KR 10 R1100-2, run 350's BAT2 twin battery head) set a module's two rivets
on their side with two tools: the tack with one, then after an A6 half turn the finish with the
other. Each nose is loaded with a loose rivet at the arm's bowl presenter while it waits. Neither
is a segment of the plan. This reads a committed plan and shows, arm by arm:

  * swap: every move from one rivet to the next of the same module (the planned tack-to-finish
    move, during which the A6 half turn runs) against the A6's own time for that move's turn
    plus 180 degrees, the shorter way within its +-350 degrees (run 350's rule, 1.5 x travel / 433 deg/s + the 0.3 s
    settle; 0.92 s for a bare half turn); a move shorter than that would be lengthened by the
    difference. The table's "shortest" is the move with the least slack, as its slack + 0.92;
  * pick: every wait of the arm at its wait pose between two modules' rivets against one
    presenter visit (ours, from the plan's own timing): the arm's longest planned move there and
    back (2 x its longest move), each nose's approach, dwell and retreat (2 x (approach + 1.0 s
    dwell, ours + retreat) from its own legs) and one A6 half turn between the noses.

  python3 -I docs/rover-cell-line-n/swap_and_pick.py PLAN.json [PLAN.json ...]
"""

import json
import sys

import math

SWAP_S = 0.92  # run 350: 1.5 x 180 / 435 + 0.3
A6_DEG_S = 433.0  # the KR 10 R1100-2's A6 (arm/arm_catalog.h)
SETTLE_S = 0.3  # every move's settle (the planner's time model)


A6_LIMIT_DEG = 350.0  # its range, +-350 deg


def half_turn_s(q0_deg, q1_deg):
    """The A6's time from q0 to q1 turned a half turn further, the shorter way that stays in the
    A6's range (the planner's law for one joint: 1.5 x travel / speed, and the settle)."""
    travels = [abs(q1_deg + h - q0_deg) for h in (180.0, -180.0) if abs(q1_deg + h) <= A6_LIMIT_DEG]
    return 1.5 * min(travels) / A6_DEG_S + SETTLE_S


DWELL_S = 1.0  # ours: a nose into the presenter's nest, the rivet's mandrel drawn in


def arm_rows(plan):
    for a in plan["arms"]:
        if not a["name"].startswith("rivet_arm_"):
            continue
        segs = a["segments"]
        moves = [s for s in segs if s["kind"] == "move"]
        longest_move = max(s["t1"] - s["t0"] for s in moves)
        legs = [s["t1"] - s["t0"] for s in segs if s["kind"] in ("approach", "retreat")]
        leg = max(legs)
        pick_s = 2 * longest_move + 2 * (2 * leg + DWELL_S) + SWAP_S
        swaps = []  # tack-to-finish moves: rivet to rivet of one module
        waits = []  # the arm's waits at its wait pose, merged
        cur = None
        for s in segs:
            if s["kind"] == "wait":
                if cur is None:
                    cur = [s["t0"], s["t1"]]
                else:
                    cur[1] = s["t1"]
                continue
            if cur is not None:
                waits.append(cur)
                cur = None
            if (
                s["kind"] == "move"
                and s.get("from", "").startswith("rivet ")
                and s.get("to", "").startswith("rivet ")
            ):
                m_from = s["from"].split()[1].split("/")[0]
                m_to = s["to"].split()[1].split("/")[0]
                if m_from == m_to:
                    q0, q1 = (math.degrees(s["path"][i][5]) for i in (0, -1))
                    swaps.append((s["t1"] - s["t0"], half_turn_s(q0, q1)))
        # Only waits between two visits (not the run's start or end).
        inner = waits[1:] if waits and waits[0][0] == 0.0 else waits
        if cur is None and inner and inner[-1][1] >= segs[-1]["t1"]:
            inner = inner[:-1]
        yield a["name"], swaps, [w[1] - w[0] for w in inner], pick_s


def main(argv):
    worst_swap, worst_pick = None, None
    for path in argv[1:]:
        with open(path) as f:
            plan = json.load(f)
        print("%s (%d bays)" % (plan["layout"], plan.get("bays", 0)))
        print(
            "| arm | tack-to-finish moves | shortest, s | A6 swap 0.92 s: slack | waits | "
            "shortest, s | presenter visit, s | slack |"
        )
        print("|---|---|---|---|---|---|---|---|")
        for name, swaps, waits, pick in arm_rows(plan):
            s_min = min(m - h for m, h in swaps) + SWAP_S
            w_min = min(waits)
            print(
                "| %s | %d | %.3f | %+.3f | %d | %.2f | %.2f | %+.2f |"
                % (name, len(swaps), s_min, s_min - SWAP_S, len(waits), w_min, pick, w_min - pick)
            )
            worst_swap = (
                min(worst_swap, s_min - SWAP_S) if worst_swap is not None else s_min - SWAP_S
            )
            worst_pick = min(worst_pick, w_min - pick) if worst_pick is not None else w_min - pick
    added = max(0.0, -worst_swap) if worst_swap is not None else 0.0
    print(
        "least slack: swap %+.3f s, presenter %+.2f s; seconds the two add to a tack-to-finish "
        "move: %.3f" % (worst_swap, worst_pick, added)
    )
    return 0 if worst_swap >= 0 and worst_pick >= 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
