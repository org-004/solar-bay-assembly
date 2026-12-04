r"""run.py: run 157's probes: probe.py with the moves of the extremes registered.

    python3 layout_gen/rover/probes_157/run.py <probe.py arguments>

The lane_wider move is registered for any lane ("lane_wider 4.5"), so that
probe.py builds the extreme's layout; everything else is probe.py's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))

import moves  # noqa: E402
import probe  # noqa: E402

for _l in ("4.3", "4.4", "4.5"):
    moves.MOVES["lane_wider " + _l] = moves.lane_wider

_tube_height = moves.tube_height


def tube_height(cs, lay):
    """tube_height, and for a range whose top is under 1.505 m (the pin lane
    would go under the floor) or whose bottom is above v2's 1.85 m, the
    probes' own construction: run 157's variants.tube_low / raise_tube."""
    import variants  # noqa: PLC0415
    lo, hi = cs["tube"]["axis_z_m"]
    z = lay["tube"]["axis_z"]
    if hi < 1.505:
        variants.tube_low(lay, hi, keep=(), pin_arms_down=True)
    elif lo > z:
        variants.raise_tube(lay, round(lo - z, 6), keep=TUBE_UP_KEEP)
    else:
        _tube_height(cs, lay)


TUBE_UP_KEEP = tuple(os.environ.get("TUBE_UP_KEEP", "").split(",")) if os.environ.get(
    "TUBE_UP_KEEP") else ()
moves.MOVES["tube_height"] = tube_height

_summary = probe.summary


def summary(report, wall):
    """probe.summary, then every failing row (check, item, figure, detail) when VERBOSE is set."""
    out = _summary(report, wall)
    if os.environ.get("VERBOSE"):
        for r in report.get("rows", []):
            if not r.get("pass"):
                out += "\n    %s | %s | %s | %s" % (r["check"], r["item"], r.get("figure"),
                                                 r.get("detail", "")[:110])
    return out


probe.summary = summary

if __name__ == "__main__":
    sys.exit(probe.main(sys.argv[1:]))
