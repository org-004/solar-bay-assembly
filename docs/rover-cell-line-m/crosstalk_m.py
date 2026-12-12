#!/usr/bin/env python3
"""Run 349's cross-talk check on line M's committed plans (task 368, R5).

Uses docs/rover-cell-rivet-crosstalk/crosstalk.py as it is (the skid rocking on 344's pad, its
response to the KR 210's base wrench from base_wrench along the plan) with M's platform masses
from rows.csv, and prints, per rivet arm and pad modulus, the insertions that overlap the KR 210
moving and the worst tool offset against its hole during an insertion, against the float's
+-4 mm (SCHUNK AGE-F-XY-063-1) and the slot's +-0.20 mm without it.

  # data first (from the root; ~11 s a plan):
  bazel build --config=agent --nocheck_visibility //layout:torque_steps //docs/rover-cell-rivet-crosstalk:base_wrench
  cd bazel-bin/layout/torque_steps.runfiles/_main && LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans \\
    MODELS_DIR=models VERSIONS_JSON=rover_cell/versions.json UR10E_XML=$(find -L . -name ur10e.xml) \\
    ../../../docs/rover-cell-rivet-crosstalk/base_wrench rover_cell_line_m | gzip -9 -n \\
    > $ROOT/docs/rover-cell-rivet-crosstalk/data/wrench_rover_cell_line_m.csv.gz      # and _m8
  python3 -I docs/rover-cell-line-m/crosstalk_m.py
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "crosstalk", os.path.join(HERE, "..", "rover-cell-rivet-crosstalk", "crosstalk.py")
)
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)

M = "rover_cell_line_m"
X.LAYOUTS[M] = dict(lane=1.841, rows=M, mix=M + "_m8")
FLOAT_MM = 4.0
SLOT_MM = 0.20


def table():
    out = [
        "| Plan | Rivet arm | insertions | overlapping the KR 210 moving | worst offset mm at 50 / 100 / 200 MN/m³ | "
        "against the float ±4 mm | against the slot ±0.20 mm (no float) |",
        "|---|---|---|---|---|---|---|",
    ]
    worst_all = 0.0
    for name in (M, M + "_m8"):
        studies = {pad: X.study(name, pad * 1e6) for pad in (50, 100, 200)}
        arms = sorted({r["arm"] for r in studies[100]["ins"] if r["cls"] == "rivet"})
        for arm in arms:
            recs = {pad: [r for r in s["ins"] if r["arm"] == arm] for pad, s in studies.items()}
            n = len(recs[100])
            over = sum(1 for r in recs[100] if r["over"] > 0 or r["moving"])
            worst = {
                pad: max((r["err"] for r in rs), default=0.0) * 1e3 for pad, rs in recs.items()
            }
            worst_all = max(worst_all, worst[50])
            out.append(
                "| %s | %s | %d | %d | %.2f / %.2f / %.2f | %s (%.1f %% of it) | %s |"
                % (
                    name,
                    arm,
                    n,
                    over,
                    worst[50],
                    worst[100],
                    worst[200],
                    "inside" if worst[50] <= FLOAT_MM else "OUTSIDE",
                    100.0 * worst[50] / FLOAT_MM,
                    "inside"
                    if worst[50] <= SLOT_MM
                    else "outside at 50"
                    if worst[100] <= SLOT_MM
                    else "outside",
                )
            )
    out.append("")
    out.append(
        "Worst offset during an insertion, any rivet arm, either plan, 50 MN/m³: %.2f mm against the "
        "float's ±%.1f mm." % (worst_all, FLOAT_MM)
    )
    return "\n".join(out)


def main():
    print(table())
    return 0


if __name__ == "__main__":
    sys.exit(main())
