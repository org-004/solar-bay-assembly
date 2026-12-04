"""conform.py: what comparing a layout with its constraint set needs, whatever the form.

The lane-and-rover form's comparison is conform_rover.py; this file holds the
parts it shares with the generators (layout_gen/rover/): reading a field, JSON
equality with a tolerance, a port's side, the opt-in fields a layout uses, a
staging list's indices, and the tool working point (R8 of run 103): the
harness refuses a layout in which a tool's last box does not hold its working
point (tool_differences), and reach_working_points makes the repair run 101
made to the gripper's cups. constraint-set/0's comparison (the two-rack form)
was retired with that benchmark on 2026-12-03; it is in git history at
e95c63d.
"""

import math

MODELS = ["kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2", "ur10e"]
OPTIONS = ["staging", "order", "retreat_legs", "path_tries", "one_posture_per_module",
           "shares_beam_with", "rail_magazine"]
FLOWS = {"tubes": "tubes_in", "bays": "bays_out", "modules": "modules", "rails": "rails",
         "pin_magazines": "pin_magazines"}
_YAW_SIDE = {0: "+X", 90: "+Y", 180: "-X", -180: "-X", -90: "-Y", 270: "-Y"}
_MISSING = object()


def _get(d, path):
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return _MISSING
        d = d[k]
    return d


def _show(v):
    return "missing" if v is _MISSING else repr(v)


def _eq(a, b):
    if a is _MISSING or b is _MISSING:
        return False
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=0.0, abs_tol=1e-9)
    return a == b


def port_side(port):
    """The side of the cell a port faces, from its frame's yaw; None if not square."""
    yaw = port.get("frame_yaw_deg")
    if not isinstance(yaw, (int, float)) or abs(yaw - round(yaw)) > 1e-6:
        return None
    return _YAW_SIDE.get(int(round(yaw)))


def options_used(layout):
    """The opt-in fields of OPTIONS that the layout uses (conform_rover adds
    lane_floor)."""
    used = set()
    for k in ("staging", "order", "retreat_legs", "path_tries"):
        if k in layout:
            used.add(k)
    for arm in layout.get("arms", []):
        if arm.get("one_posture_per_module"):
            used.add("one_posture_per_module")
        if (arm.get("track") or {}).get("shares_beam_with"):
            used.add("shares_beam_with")
        for tool in arm.get("tools", []):
            if "rail_magazine" in tool:
                used.add("rail_magazine")
    return [o for o in OPTIONS if o in used]


def _indices(spec):
    """Indices of a staging list: "0-3", "4", 5 or a list of those; None if unread."""
    if isinstance(spec, bool):
        return None
    if isinstance(spec, int):
        return [spec]
    if isinstance(spec, str):
        parts = spec.split("-")
        if all(p.strip().isdigit() for p in parts) and len(parts) in (1, 2):
            lo, hi = int(parts[0]), int(parts[-1])
            return list(range(lo, hi + 1))
        return None
    if isinstance(spec, list):
        out = []
        for s in spec:
            got = _indices(s)
            if got is None:
                return None
            out += got
        return out
    return None


def tool_differences(layout):
    """R8 (run 103): each tool's last box, the one that touches the work, must
    hold the tool's working point (0, 0, length) in the tool's frame. The
    checker's ReadTool does not require it, so a tool whose last box stops
    short of its working point would pass clearance rows it should fail
    (run 097). Every layout in rover_cell/layouts/ at 65436a8 has its gripper's cups box
    1 mm short (top 0.299 of 0.300) and is refused here."""
    out = []
    for a in layout.get("arms") or []:
        if not isinstance(a, dict):
            continue
        for t in a.get("tools") or []:
            if not isinstance(t, dict):
                continue
            boxes = t.get("boxes") or []
            length = t.get("length")
            where = "tool %s of arm %s" % (t.get("name"), a.get("name"))
            if not boxes or not isinstance(length, (int, float)):
                out.append("tool reach: %s has no last box or no length" % where)
                continue
            b = boxes[-1]
            try:
                lo = [b["pos"][i] - b["size"][i] / 2.0 for i in range(3)]
                hi = [b["pos"][i] + b["size"][i] / 2.0 for i in range(3)]
            except (KeyError, IndexError, TypeError):
                out.append("tool reach: %s: its last box has no pos or size" % where)
                continue
            point = [0.0, 0.0, float(length)]
            short = max(max(lo[i] - point[i], point[i] - hi[i]) for i in range(3))
            if short > 1e-6:
                out.append("tool reach: %s: its last box %s misses the working point "
                           "(0, 0, %.4f) by %.4f m" % (where, b.get("name"), length, short))
    return out


def reach_working_points(layout, within=0.01):
    """Extends, in place, each tool's last box that ends short of its working
    point by less than `within` m so that it ends there, keeping its bottom:
    the repair run 101 made to the gripper's cups (20 to 21 mm). Returns the
    tools repaired."""
    fixed = []
    for a in layout.get("arms", []):
        for t in a.get("tools", []):
            b = t["boxes"][-1]
            lo = b["pos"][2] - b["size"][2] / 2.0
            top = b["pos"][2] + b["size"][2] / 2.0
            if lo < t["length"] and 1e-9 < t["length"] - top < within:
                b["size"][2] = t["length"] - lo
                b["pos"][2] = lo + b["size"][2] / 2.0
                fixed.append(t["name"])
    return fixed
