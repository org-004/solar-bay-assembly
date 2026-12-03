"""conform_rover.py: does a layout keep every figure a constraint-set/1 set fixes?

The lane-and-rover form's counterpart of conform.py (run 133): the checker
trusts the figures a layout states, so before it counts, the harness compares
each field the set fixes with the layout, and after it, the set's limits the
checker does not hold. Any difference makes the layout invalid, with the field
named.

What is compared (set field -> layout field):

  base.kind                 base == "rover_lane"
  base.lane_m, lane_lo_m, lane_hi_m
                            rover_lane.width_m, width_lo_m, width_hi_m
  base.misalign_m, end_frames
                            rover_lane.<same>
  bay.pallet                every pallets[].modules and .stands
  bay.modules, bay.rails    the modules and rails of staging's stages, when staged
  rover.form, grips, grip_length_m, angle_pin_hold
                            rover.<same>: the shared portal, cradles at hold_3/hold_7
  rover.figures             rover.figures: the same names, each value equal (the
                            envelope's figures are not the layout's: the checker
                            reads them from interfaces/ of its commit and refuses
                            them in the layout)
  ports.tubes_in, bays_out  also the rover's paths: at the first point of
                            tube_in_path (stage 1's offset) the tube lies wholly
                            beyond the platforms' end on the tubes_in side, and
                            at the last of bay_out_path (the last stage's) the bay
                            beyond the end on the bays_out side, so that the
                            checker's rover times are those of a tube brought
                            in and a bay taken out (ways_differences)
  margins.*                 margins.<same>
  arms.models               every arms[].model is one of them
  arms.max_arms             len(arms) <= max_arms
  tube.axis_z_m             lo <= tube.axis_z <= hi (null: the envelope's range,
                            which the checker's "tube axis height" row holds)
  ports.<flow>              every port that crosses the flow faces that side
  times.process_s           every work[].process_s, by its kind
  options                   every opt-in field the layout uses is listed
                            (lane_floor: an arm, stock or item on the lane floor)
  platforms.mass_limit_kg   (report) every "rack <r> mass" transport row's figure
  checker.bay_time_cap_s    (report) bay_time_s <= cap
  (no set field)            each tool's last box holds its working point
                            (conform.tool_differences, R8 of run 103)

Not compared, because the checker's code or the envelope fixes them for every
layout: the platform's size, bay.pins, platforms.stow_height_m, the rover's
size, mass, payload, speeds, tube axis range and roll. keepouts is empty in v1.
Planner-only fields (sample_s, plan_seed, torque_limit_scale and the like)
change no row of the checker and are not options of a set.
"""

import math

import conform

SCHEMA = "constraint-set/1"
OPTIONS = ["staging", "lane_floor", "order", "retreat_legs", "path_tries",
           "one_posture_per_module", "shares_beam_with", "rail_magazine"]
PLATFORM_HALF_LENGTH_M = 6.058 / 2.0  # src/flat_rack.h kLength, along Y
BAY_LENGTH_M = 10.616                 # src/bay_hardware.h kBayLength
_LANE = {"lane_m": "width_m", "lane_lo_m": "width_lo_m", "lane_hi_m": "width_hi_m",
         "misalign_m": "misalign_m", "end_frames": "end_frames"}
_MISSING = conform._MISSING  # noqa: SLF001 - one sentinel for both forms
_get, _eq, _show = conform._get, conform._eq, conform._show  # noqa: SLF001


def is_rover_set(cs):
    return isinstance(cs, dict) and cs.get("schema") == SCHEMA


def options_used(layout):
    """The opt-in fields of constraint-set/1's options that the layout uses."""
    used = set(conform.options_used(layout))
    things = (layout.get("arms") or []) + (layout.get("stocks") or []) + (layout.get("items") or [])
    if any(isinstance(t, dict) and "lane_floor" in t for t in things):
        used.add("lane_floor")
    return [o for o in OPTIONS if o in used]


def _offsets(layout):
    stages = _get(layout, "staging.stages")
    if isinstance(stages, list) and stages:
        got = [s.get("tube_offset_m") if isinstance(s, dict) else None for s in stages]
        if all(isinstance(o, (int, float)) for o in got):
            return got
        return None
    return [0.0]


def ways_differences(cs, layout):
    """Where the rover's paths take the tube in and the bay out (module comment)."""
    out = []
    plain = _get(layout, "tube.plain_end_y")
    offsets = _offsets(layout)
    paths = [_get(layout, "rover.tube_in_path"), _get(layout, "rover.bay_out_path")]
    if not isinstance(plain, (int, float)) or offsets is None or not all(
            isinstance(p, list) and p and all(isinstance(q, list) and len(q) == 3 for q in p)
            for p in paths):
        return ["rover paths: tube.plain_end_y, the stages' offsets or the rover's paths unread"]
    end = PLATFORM_HALF_LENGTH_M + cs["base"]["misalign_m"]
    for field, offset, point, what in (("tubes_in", offsets[0], paths[0][0], "tube_in_path's first"),
                                       ("bays_out", offsets[-1], paths[1][-1], "bay_out_path's last")):
        lo = plain + offset + point[1]
        hi = lo + BAY_LENGTH_M
        side = cs["ports"][field]
        beyond = lo - end if side == "+Y" else -end - hi
        if beyond < -1e-9:
            out.append("ports.%s (rover paths): set %s, at %s point the tube spans y %.3f to %.3f, "
                       "%.3f m short of beyond the platforms' %s end" % (field, side, what, lo, hi,
                                                                       -beyond, side))
    return out


def differences(cs, layout):
    """Each field the set fixes that the layout does not keep, as one line."""
    out = []

    def same(field, want, got):
        if not _eq(want, got):
            out.append("%s: set %s, layout %s" % (field, _show(want), _show(got)))

    if not isinstance(layout, dict):
        return ["layout: not a JSON object"]
    same("base.kind", cs["base"]["kind"], layout.get("base", _MISSING))
    for k, lk in _LANE.items():
        same("base." + k, cs["base"][k], _get(layout, "rover_lane." + lk))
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
                got = conform._indices(s.get(what)) if isinstance(s, dict) else None  # noqa: SLF001
                if got is None:
                    seen = None
                    break
                seen |= set(got)
            if seen is not None:
                same("bay." + what + " (staging)", cs["bay"][what], len(seen))
    rover = cs["rover"]
    for k in ("form", "grip_length_m", "angle_pin_hold"):
        same("rover." + k, rover[k], _get(layout, "rover." + k))
    grips = _get(layout, "rover.grips")
    if not (isinstance(grips, list) and len(grips) == len(rover["grips"])
            and all(_eq(a, b) for a, b in zip(rover["grips"], grips))):
        out.append("rover.grips: set %r, layout %s" % (rover["grips"], _show(grips)))
    figures = _get(layout, "rover.figures")
    if not isinstance(figures, dict):
        out.append("rover.figures: layout %s" % _show(figures))
    else:
        for name, want in rover["figures"].items():
            got = figures.get(name, _MISSING)
            same("rover.figures." + name, want, got.get("value", _MISSING) if isinstance(got, dict) else got)
        for name in sorted(set(figures) - set(rover["figures"])):
            out.append("rover.figures: the set has no %s, the layout writes it" % name)
    for k in ("holder", "tube_in", "bay_out", "two_flat_racks"):
        if k in layout:
            out.append("rover: the layout has %s, which the rover replaces" % k)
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
    window = cs["tube"]["axis_z_m"]
    if window is not None:
        z = _get(layout, "tube.axis_z")
        if not isinstance(z, (int, float)) or not window[0] - 1e-9 <= z <= window[1] + 1e-9:
            out.append("tube.axis_z_m: set %r, layout %s" % (window, _show(z)))
    ports = layout.get("ports") or []
    for flow, field in conform.FLOWS.items():
        crossing = [p for p in ports if isinstance(p, dict) and p.get("crosses") == flow]
        if not crossing:
            out.append("ports.%s: set %s, layout has no port that crosses %s"
                       % (field, cs["ports"][field], flow))
        for p in crossing:
            same("ports.%s (port %s)" % (field, p.get("name")), cs["ports"][field], conform.port_side(p))
    out += ways_differences(cs, layout)
    for i, w in enumerate(layout.get("work") or []):
        kind = w.get("kind") if isinstance(w, dict) else None
        want = cs["times"]["process_s"].get(kind, _MISSING)
        same("times.process_s.%s (work[%d])" % (kind, i), want,
             w.get("process_s", _MISSING) if isinstance(w, dict) else _MISSING)
    for o in options_used(layout):
        if o not in cs["options"]:
            out.append("options: set %r, layout uses %s" % (cs["options"], o))
    return out


def report_differences(cs, report):
    """The set's limits that the checker does not hold, judged on its report."""
    out = []
    limit = cs["platforms"]["mass_limit_kg"]
    for r in report.get("rows", []):
        item = r.get("item", "")
        if r.get("check") == "transport" and item.startswith("rack ") and item.endswith(" mass"):
            if float(r["figure"]) > limit:
                out.append("platforms.mass_limit_kg: set %s, %s %s kg" % (limit, item, r["figure"]))
    cap = cs["checker"]["bay_time_cap_s"]
    if cap is not None and float(report.get("bay_time_s", math.inf)) > cap:
        out.append("checker.bay_time_cap_s: set %s, bay time %s s" % (cap, report.get("bay_time_s")))
    return out


def conditions_of(layout):
    """The parts of a constraint-set/1 set under which this rover layout is an
    answer: what an anchor copies from its witness (draw_1.py)."""
    lane = layout["rover_lane"]
    used = {a["model"] for a in layout["arms"]}
    sides = {}
    for flow, field in conform.FLOWS.items():
        got = {conform.port_side(p) for p in layout["ports"] if p.get("crosses") == flow}
        if len(got) != 1 or None in got:
            raise ValueError("%s: the ports of %s face %r" % (layout.get("name"), flow, got))
        sides[field] = got.pop()
    return {
        "base": {k: lane[lk] for k, lk in _LANE.items()},
        "margins": {k: layout["margins"][k] for k in ("clearance_m", "joint_margin_deg")},
        "models": [m for m in conform.MODELS if m in used],
        "max_arms": len(layout["arms"]),
        "ports": sides,
        "options": options_used(layout),
    }


def module_for(cs):
    """conform_rover for a constraint-set/1 set, conform for the rest."""
    import sys  # noqa: PLC0415 - this module, by name
    return sys.modules[__name__] if is_rover_set(cs) else conform
