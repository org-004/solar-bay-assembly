"""conform.py: does a layout keep every figure its constraint set fixes?

The checker trusts the figures a layout states (margins, holder, gap band,
process and way times, transfer, clamp and release) and judges a layout's
requirements by them (library layout-gen; run 086, R4's gaming table). So
before the checker counts, the harness compares each field the set fixes with
the layout, and after it, the set's own limits that the checker does not hold
(the rack mass limit below 13,608 kg, the bay-time cap) with the checker's
report. Any difference makes the layout invalid, with the field named.

What is compared (set field -> layout field):

  base.kind                 base == "two_flat_racks"
  base.gap_m, gap_lo_m, gap_hi_m, misalign_m, end_frames
                            two_flat_racks.<same>
  bay.holder                holder.resists_nm, holder.holds_within_deg
  bay.pallet                every pallets[].modules and .stands
  bay.modules, bay.rails    the modules and rails of staging's stages, when staged
  margins.*                 margins.<same>
  arms.models               every arms[].model is one of them
  arms.max_arms             len(arms) <= max_arms
  tube.rack                 holder.rack
  tube.axis_z_m             lo <= tube.axis_z <= hi (null: free)
  ports.<flow>              every port that crosses the flow faces that side
                            (frame_yaw_deg 0 +X, 90 +Y, 180 -X, -90 -Y)
  times.process_s           every work[].process_s, by its kind
  times.tube_in_s           tube_in.time_s; bay_out_s: bay_out.time_s
  times.transfer_s          staging.transfer_s; clamp_s, release_s: holder.<same>
  options                   every opt-in field the layout uses is listed
  racks.mass_limit_kg       (report) every "rack <r> mass" transport row's figure
  checker.bay_time_cap_s    (report) bay_time_s <= cap
  (no set field)            each tool's last box holds its working point
                            (tool_differences, R8 of run 103)

Not compared, because the checker's code fixes them for every layout: the rack
size, bay.pins, racks.stow_height_m. keepouts is empty in v0.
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
    """The opt-in fields of constraint-set/0's options that the layout uses."""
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


def differences(cs, layout):
    """Each field the set fixes that the layout does not keep, as one line."""
    out = []

    def same(field, want, got):
        if not _eq(want, got):
            out.append("%s: set %s, layout %s" % (field, _show(want), _show(got)))

    if not isinstance(layout, dict):
        return ["layout: not a JSON object"]
    same("base.kind", cs["base"]["kind"], layout.get("base", _MISSING))
    for k in ("gap_m", "gap_lo_m", "gap_hi_m", "misalign_m", "end_frames"):
        same("base." + k, cs["base"][k], _get(layout, "two_flat_racks." + k))
    for k in ("resists_nm", "holds_within_deg"):
        same("bay.holder." + k, cs["bay"]["holder"][k], _get(layout, "holder." + k))
    pallets = layout.get("pallets") or []
    if not pallets:
        out.append("bay.pallet: set %r, layout has no pallet" % cs["bay"]["pallet"])
    for i, p in enumerate(pallets):
        for k in ("modules", "stands"):
            same("bay.pallet.%s (pallets[%d])" % (k, i), cs["bay"]["pallet"][k],
                 p.get(k, _MISSING) if isinstance(p, dict) else _MISSING)
    stages = _get(layout, "staging.stages")
    if isinstance(stages, list):
        for what in ("modules", "rails"):
            seen = set()
            for s in stages:
                got = _indices(s.get(what)) if isinstance(s, dict) else None
                if got is None:
                    seen = None
                    break
                seen |= set(got)
            if seen is not None:
                same("bay." + what + " (staging)", cs["bay"][what], len(seen))
    for k in ("clearance_m", "joint_margin_deg"):
        same("margins." + k, cs["margins"][k], _get(layout, "margins." + k))
    arms = layout.get("arms") or []
    for a in arms:
        model = a.get("model") if isinstance(a, dict) else None
        if model not in cs["arms"]["models"]:
            out.append("arms.models: set %r, layout's arm %s is %r"
                       % (cs["arms"]["models"], a.get("name") if isinstance(a, dict) else "?", model))
    if len(arms) > cs["arms"]["max_arms"]:
        out.append("arms.max_arms: set %d, layout has %d arms" % (cs["arms"]["max_arms"], len(arms)))
    same("tube.rack", cs["tube"]["rack"], _get(layout, "holder.rack"))
    window = cs["tube"]["axis_z_m"]
    if window is not None:
        z = _get(layout, "tube.axis_z")
        if not isinstance(z, (int, float)) or not window[0] - 1e-9 <= z <= window[1] + 1e-9:
            out.append("tube.axis_z_m: set %r, layout %s" % (window, _show(z)))
    ports = layout.get("ports") or []
    for flow, field in FLOWS.items():
        crossing = [p for p in ports if isinstance(p, dict) and p.get("crosses") == flow]
        if not crossing:
            out.append("ports.%s: set %s, layout has no port that crosses %s"
                       % (field, cs["ports"][field], flow))
        for p in crossing:
            same("ports.%s (port %s)" % (field, p.get("name")), cs["ports"][field], port_side(p))
    times = cs["times"]
    for i, w in enumerate(layout.get("work") or []):
        kind = w.get("kind") if isinstance(w, dict) else None
        want = times["process_s"].get(kind, _MISSING)
        same("times.process_s.%s (work[%d])" % (kind, i), want,
             w.get("process_s", _MISSING) if isinstance(w, dict) else _MISSING)
    same("times.tube_in_s", times["tube_in_s"], _get(layout, "tube_in.time_s"))
    same("times.bay_out_s", times["bay_out_s"], _get(layout, "bay_out.time_s"))
    if "staging" in layout:
        same("times.transfer_s", times["transfer_s"], _get(layout, "staging.transfer_s"))
    same("times.clamp_s", times["clamp_s"], _get(layout, "holder.clamp_s"))
    same("times.release_s", times["release_s"], _get(layout, "holder.release_s"))
    for o in options_used(layout):
        if o not in cs["options"]:
            out.append("options: set %r, layout uses %s" % (cs["options"], o))
    return out


def tool_differences(layout):
    """R8 (run 103): each tool's last box, the one that touches the work, must
    hold the tool's working point (0, 0, length) in the tool's frame. The
    checker's ReadTool does not require it, so a tool whose last box stops
    short of its working point would pass clearance rows it should fail
    (run 097). Every layout in layouts/ at 65436a8 has its gripper's cups box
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


def report_differences(cs, report):
    """The set's limits that the checker does not hold, judged on its report."""
    out = []
    limit = cs["racks"]["mass_limit_kg"]
    for r in report.get("rows", []):
        item = r.get("item", "")
        if r.get("check") == "transport" and item.startswith("rack ") and item.endswith(" mass"):
            if float(r["figure"]) > limit:
                out.append("racks.mass_limit_kg: set %s, %s %s kg" % (limit, item, r["figure"]))
    cap = cs["checker"]["bay_time_cap_s"]
    if cap is not None and float(report.get("bay_time_s", math.inf)) > cap:
        out.append("checker.bay_time_cap_s: set %s, bay time %s s" % (cap, report.get("bay_time_s")))
    return out


def conditions_of(layout):
    """The parts of a constraint set under which this layout is an answer:
    what an anchor set copies from its witness (draw.py)."""
    racks = layout["two_flat_racks"]
    used = {m for m in (a["model"] for a in layout["arms"])}
    sides = {}
    for flow, field in FLOWS.items():
        got = {port_side(p) for p in layout["ports"] if p.get("crosses") == flow}
        if len(got) != 1 or None in got:
            raise ValueError("%s: the ports of %s face %r" % (layout.get("name"), flow, got))
        sides[field] = got.pop()
    return {
        "base": {k: racks[k] for k in ("gap_m", "gap_lo_m", "gap_hi_m", "misalign_m", "end_frames")},
        "margins": {k: layout["margins"][k] for k in ("clearance_m", "joint_margin_deg")},
        "models": [m for m in MODELS if m in used],
        "max_arms": len(layout["arms"]),
        "tube_rack": layout["holder"]["rack"],
        "ports": sides,
        "options": options_used(layout),
    }
