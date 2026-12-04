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

def lane_wider(cs, lay):
    """moves.lane_wider, blind to the set's tube range above 4.2 m: there the
    probe's patch variants.lane_wide_low puts the tube at 1.40 m."""
    if wide_patched(cs):
        cs = dict(cs, tube=dict(cs["tube"], axis_z_m=None))
    moves.lane_wider(cs, lay)


def wide_patched(cs):
    """A lane above 4.2 m, or 4.2 m with a tube range that excludes 1.6 m:
    the probe's patch (variants.lane_wide_low / lane_42_high) sets the tube."""
    lane, z = cs["base"]["lane_m"], cs["tube"]["axis_z_m"]
    if lane > moves.WIDE_LANE_M + moves.EPS:
        return True
    return lane > moves.WIDE_LANE_M - moves.EPS and z is not None and not \
        z[0] - moves.EPS <= moves.WIDE_LANE_TUBE_Z <= z[1] + moves.EPS


for _l in ("4.2", "4.3", "4.35", "4.4", "4.5", "4.6", "4.7"):
    moves.MOVES["lane_wider " + _l] = lane_wider

_tube_height = moves.tube_height


def tube_height(cs, lay):
    """tube_height, and for a range whose top is under 1.505 m (the pin lane
    would go under the floor) or whose bottom is above v2's 1.85 m, the
    probes' own construction: run 157's variants.tube_low / raise_tube."""
    import variants  # noqa: PLC0415
    lo, hi = cs["tube"]["axis_z_m"]
    z = lay["tube"]["axis_z"]
    if wide_patched(cs):
        return  # the patch sets the tube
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
