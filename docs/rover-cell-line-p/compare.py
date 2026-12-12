#!/usr/bin/env python3
"""Line P (task 409) against line O (v56) and line K (v52): mass by platform, category and basis
(rover_cell/mass/rows.csv), the complexity counts, the steady stop's busy / hold / idle seconds by
arm (bay 1, stop 4, index included; task 368's rule, docs/rover-cell-line-m/compare.py), the KR
210s' worst physics ratio by joint (the committed records) and C16's gap from each pallet's deck
and its forklift strip (3.0 m behind the stack) to each keep-out (task 382's geometry).

  python3 -I docs/rover-cell-line-p/compare.py            (from the root: markdown tables)
"""

import importlib.util
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "docs", rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _load("compare_m", os.path.join("rover-cell-line-m", "compare.py"))
R = _load("record_385", os.path.join("rover-cell-line-n", "record.py"))
PAL = _load("pallets_382", os.path.join("rover-cell-pallet-presentation", "pallets.py"))
NAMES = ("rover_cell_line_o", "rover_cell_line_p")
LABEL = {"rover_cell_line_k": "K (v52)", "rover_cell_line_o": "O (v56)", "rover_cell_line_p": "P"}


def layout(n):
    with open(os.path.join(ROOT, "rover_cell", "layouts", n + ".json")) as f:
        return json.load(f)


def mass_table():
    C.NAMES = NAMES
    t = C.mass_tables().split("\n")
    t[0] = "| | %s | %s | P − O |" % (LABEL[NAMES[0]], LABEL[NAMES[1]])
    return "\n".join(t)


def counts():
    out = [
        "| | " + " | ".join(LABEL[n] for n in ("rover_cell_line_k",) + NAMES) + " |",
        "|---|---|---|---|",
    ]
    cells = {}
    for n in ("rover_cell_line_k",) + NAMES:
        L = layout(n)
        arms = L["arms"]
        models = Counter(a["model"] for a in arms)
        tools = sum(len(a["tools"]) for a in arms)
        feeders = [
            it["name"] for it in L["items"] if "presenter" in it["name"] or "feed" in it["name"]
        ]
        cells[n] = {
            "arms": str(len(arms)),
            "arm models": "%d (%s)"
            % (len(models), ", ".join("%d %s" % (v, k) for k, v in sorted(models.items()))),
            "arm axes (6 an arm)": str(6 * len(arms)),
            "module arms / grippers": "%d / %s"
            % (
                sum(1 for a in arms if a["name"].startswith("module_arm")),
                ", ".join(
                    sorted(
                        {
                            t["name"]
                            for a in arms
                            if a["name"].startswith("module_arm")
                            for t in a["tools"]
                        }
                    )
                ),
            ),
            "module pallets": str(len(L["pallets"])),
            "rivet feeders": "%d (%s)"
            % (
                len(feeders),
                "presenters" if any("presenter" in f for f in feeders) else "GAV HF supply units",
            ),
        }
    for k in cells[NAMES[0]]:
        out.append(
            "| %s | %s |" % (k, " | ".join(cells[n][k] for n in ("rover_cell_line_k",) + NAMES))
        )
    return "\n".join(out)


def stop_table():
    stops = {n: C.steady_stop(n) for n in NAMES}
    out = [
        "| Arm | %s busy / hold / idle, s | %s busy / hold / idle, s |"
        % (LABEL[NAMES[0]], LABEL[NAMES[1]]),
        "|---|---|---|",
        "| **stop (bay 1, stop 4, index included)** | **%.2f** | **%.2f** |"
        % (stops[NAMES[0]][0], stops[NAMES[1]][0]),
    ]
    arms = list(stops[NAMES[1]][1]) + [a for a in stops[NAMES[0]][1] if a not in stops[NAMES[1]][1]]
    for arm in arms:
        cells = []
        for n in NAMES:
            x = stops[n][1].get(arm)
            cells.append("%.2f / %.2f / %.2f" % x if x else "-")
        out.append("| %s | %s | %s |" % (arm, cells[0], cells[1]))
    return "\n".join(out)


def physics_table():
    out = [
        "| joint | "
        + " | ".join(
            "%s %s" % (a, n)
            for n in ("rover_cell_line_p", "rover_cell_line_p_m8")
            for a in ("module_arm_a", "module_arm_b")
        )
        + " |",
        "|---|---|---|---|---|",
    ]
    worst = {}
    for n in ("rover_cell_line_p", "rover_cell_line_p_m8"):
        with open(os.path.join(ROOT, "rover_cell", "physics", n + ".json")) as f:
            rec = json.load(f)
        for arm in ("module_arm_a", "module_arm_b"):
            w, seen = [(0.0, 0)] * 6, set()
            for s in R.steps(rec):
                key = (s["number"], s.get("arm", ""), s.get("what", ""))
                if s.get("arm") != arm or key in seen:
                    continue
                seen.add(key)
                for j, v in enumerate(s["torque_ratio"][:6]):
                    if v > w[j][0]:
                        w[j] = (v, s["number"])
            worst[(n, arm)] = w
    for j in range(6):
        out.append(
            "| j%d | %s |"
            % (
                j + 1,
                " | ".join(
                    "%.4f (step %d)" % worst[(n, a)][j]
                    for n in ("rover_cell_line_p", "rover_cell_line_p_m8")
                    for a in ("module_arm_a", "module_arm_b")
                ),
            )
        )
    return "\n".join(out)


def c16_table():
    pal = layout(NAMES[1])["pallets"]
    out = [
        "| pallet | what | " + " | ".join(PAL.KEEP_OUT) + " | the other deck |",
        "|---|---|" + "---|" * (len(PAL.KEEP_OUT) + 1),
    ]
    for i, p in enumerate(pal):
        other = PAL.deck(pal[1 - i])
        for what, poly in (("deck", PAL.deck(p)), ("fork strip", PAL.behind(p))):
            gaps = [PAL.gap(poly, k) for k in PAL.KEEP_OUT.values()]
            out.append(
                "| %d (%g, %g, yaw %g) | %s | %s | %.3f |"
                % (
                    i,
                    p["pos"][0],
                    p["pos"][1],
                    p["yaw_deg"],
                    what,
                    " | ".join("%.3f" % g for g in gaps),
                    PAL.gap(poly, other),
                )
            )
    return "\n".join(out)


def main():
    for title, f in (
        ("Mass in transit, kg", mass_table),
        ("Complexity", counts),
        ("The steady stop", stop_table),
        ("The KR 210s' worst physics ratio by joint (bay 0)", physics_table),
        ("C16 gaps of each pallet (m, against 0.050)", c16_table),
    ):
        print("### %s\n\n%s\n" % (title, f()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
