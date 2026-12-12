#!/usr/bin/env python3
"""site_sensitivity.py: what modules a day does when each assumption of ours is halved or
doubled, and when each input from another program moves (site/README.md, "Assumptions").

    python3 site/site_sensitivity.py [--tree TREE] [--levers | --move | --weather | --reset | --losses]

Every case is the reference (fleet, field speed, the cell's reset time and the rovers' uptime of site/reference_site.json
and the envelope) with the best move rule chosen again for it. A halved or doubled value that
cannot be (an uptime over 1, more than 24 hours a day) is held at its bound, and the line says so.
The cell's hardware (cell_hardware_q, site/cell_parts.csv) is halved and doubled as a whole.
--reset: the figure at the cell's reset cases (task 361): the reference 4.08 min (task 400: the technician based
at the cell), the 4.6 min before it (a roaming technician, task 375), study 395's low and high 3.46 and 4.50, the 3.6 min
before task 375, an attendant with few escalations 1.0 min, no attendant (a roaming technician) 10 min, with
the cell's derived uptime.
--levers: the inputs of the other programs instead (the cell's cycle, the placing, the rover).
--move: the figure at the derived move's low and high cases (reference_site.json move_steps), each
step at its low or high time, the move rule chosen again (task 339, R5).
--losses: the figure at task 408's losses, each at its low and high and left out (site/reference_site.json operations
mud_days, breaks with break_cover, ramp_start_rate and ramp_days), the uncovered breaks' case, and none of the three
(the figure before task 408).
--weather: the figure at the weather study's three limit sets (the reference window's hours less table A2's
year loss at each, site/weather/tables.md), at each working window (table A4, task 375: the reference
07:00-18:00 every day, the consent as written, and "if night work were approved", 06:00-02:00), and the calendar days to build the site from the 1st
of each month at the proposed limits (the reference case's working hours banked as the weather of
that month on allows, site/weather/start_month.csv; task 358, R2 and R4).
"""

import argparse
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_inputs  # noqa: E402
import site_run  # noqa: E402
import site_weather  # noqa: E402

OPS = (
    "hours_a_day",
    "cell_reset_min",
    "rover_uptime",
    "move_hours",
    "rover_stops_a_trip",
    "corner_lateral_accel",
    "gap_m",
    "kit_bays",
    "yard_kits",
    "shuttle_speed",
    "shuttle_load_s",
    "shuttle_unload_s",
    "yard_s_a_bay",
    "row_end_set_s",
)
LAYOUT = (
    "corridor_widths_m",
    "corridor_width_m",
    "road_width_m",
    "row_bays",
    "blocks_east_west",
)  # a site file
# has one of the corridors' two (task 482: the reference each corridor's width, the second sites one for all)
BOUNDS = {
    "rover_uptime": (0.0, 1.0),
    "hours_a_day": (0.0, 24.0),
    "kit_bays": (1, 1e9),
    "yard_kits": (1, 1e9),
    "blocks_east_west": (1, 44),
}


def scaled(name, v, f):
    if name == "row_bays":
        n = max(2, int(round(len(v) * f)))
        return [v[i % 2] for i in range(n)], ""
    if name == "corridor_widths_m":  # task 482: every corridor's width scaled
        return [w * f for w in v], ""
    x = v * f
    if name in ("kit_bays", "yard_kits", "blocks_east_west"):
        x = max(1, int(round(x)))
    lo, hi = BOUNDS.get(name, (None, None))
    note = ""
    if hi is not None and x > hi:
        x, note = hi, " (held at %g)" % hi
    return x, note


def case(inp, layout=None, ops=None):
    i2 = copy.deepcopy(inp)
    for k, v in (layout or {}).items():
        i2["site"]["layout"][k]["value"] = v
        if k == "blocks_east_west":  # keep the site's 44 blocks
            i2["site"]["layout"]["blocks_north_south"]["value"] = -(-44 // v)
    return site_run.run_case(i2, overrides=ops)


def assumptions(inp, out=sys.stdout):
    ref = case(inp)["modules_per_day"]
    rows = []
    for name in OPS + LAYOUT:
        where = inp["site"]["operations"] if name in OPS else inp["site"]["layout"]
        if name not in where and name in ("corridor_widths_m", "corridor_width_m"):
            continue
        v = where[name]["value"]
        got = []
        for f in (0.5, 2.0):
            x, note = scaled(name, v, f)
            r = case(inp, ops={name: x}) if name in OPS else case(inp, layout={name: x})
            got.append((x, note, r["modules_per_day"]))
        worst = max(abs(g[2] - ref) for g in got) / ref
        rows.append((worst, name, where[name].get("basis", ""), v, got))
    q = inp["hardware"]["q"]
    got = [
        (q * f, "", case(inp, ops={"cell_hardware_q": q * f})["modules_per_day"])
        for f in (0.5, 2.0)
    ]
    rows.append((max(abs(g[2] - ref) for g in got) / ref, "cell_hardware_q", "derived", q, got))
    rows.sort(key=lambda r: (-r[0], r[1]))
    print("reference: %.0f modules a day" % ref, file=out)
    print(
        "%-22s %-8s %-28s %-34s %-34s" % ("assumption", "basis", "value", "halved", "doubled"),
        file=out,
    )
    for worst, name, basis, v, got in rows:
        cells = [
            "%s%s: %.0f (%+.1f %%)" % (_fmt(x), note, m, 100 * (m - ref) / ref)
            for x, note, m in got
        ]
        # Two spaces after the value, which may be wider than its column (task 491: paired corridors' widths):
        # site_figures.assumption_rows splits there.
        print(
            "%-22s %-8s %-28s  %-34s %-34s" % (name, basis, _fmt(v), cells[0], cells[1]), file=out
        )
        out.flush()


def _fmt(v):
    if (
        isinstance(v, list) and v and isinstance(v[0], float)
    ):  # corridor widths (task 482): runs as "15.5x5"
        runs = []
        for w in v:
            if runs and runs[-1][0] == w:
                runs[-1][1] += 1
            else:
                runs.append([w, 1])
        return "/".join("%g" % w + ("x%d" % n if n > 1 else "") for w, n in runs)
    if isinstance(v, list):
        return "%d bays a row" % len(v)
    return "%g" % v


def levers(inp, out=sys.stdout):
    """The inputs of the other programs, moved one at a time. (The cell's failures a bay set how often
    it stops; each stop lasts the reset time, ours: task 361.)"""
    ref = case(inp)["modules_per_day"]
    print("reference: %.0f modules a day" % ref, file=out)
    tries = [
        (
            "rover-cell: cycle a bay -10 %",
            lambda i: [c.update(cycle_s=c["cycle_s"] * 0.9) for c in i["cell"].values()],
        ),
        (
            "rover-cell: cycle a bay -20 %",
            lambda i: [c.update(cycle_s=c["cycle_s"] * 0.8) for c in i["cell"].values()],
        ),
        (
            "rover-cell: failures a bay -20 %",
            lambda i: [
                c.update(failures_per_bay=c["failures_per_bay"] * 0.8) for c in i["cell"].values()
            ],
        ),
        (
            "rover-cell: a rover's time in the cell -20 %",
            lambda i: [c.update(one_bay_s=c["one_bay_s"] * 0.8) for c in i["cell"].values()],
        ),
        (
            "field-placement: placing halved",
            lambda i: [
                c.update(placed_s=c["placed_s"] * 0.5, entry_s=c["entry_s"] * 0.5)
                for c in i["placing"].values()
            ],
        ),
        ("rover: field speed 2.0 m/s", lambda i: i["rover"].update(speed_travel=2.0)),
        (
            "rover: field speed 2.0 m/s, 2.0 m/s^2",
            lambda i: i["rover"].update(speed_travel=2.0, accel_travel=2.0),
        ),
    ]
    for name, f in tries:
        i2 = copy.deepcopy(inp)
        f(i2)
        m = site_run.run_case(i2)["modules_per_day"]
        print("%-46s %6.0f (%+.1f %%)" % (name, m, 100 * (m - ref) / ref), file=out)
        out.flush()


def move(inp, out=sys.stdout):
    """The figure at the move's derived case and at its low and high cases."""
    steps = inp["site"]["operations"]["move_steps"]["steps"]
    stop_h = 24.0 - inp["site"]["operations"]["hours_a_day"]["value"]
    ref = None
    for c in ("hours", "low", "high"):
        r = site_run.run_case(inp, overrides={"move_case": c})
        ref = ref or r["modules_per_day"]
        total = sum(st[c] for st in steps)
        free = sum(st[c] for st in steps if not st["powered"])
        where = (
            "%+.2f h against the %.2f h stop" % (stop_h - free, stop_h)
            if inp["site"]["operations"]["move_in_stop"]["value"]
            else "all in working time: no work outside the window, move_in_stop 0"
        )
        print(
            "move %-5s %.2f h (%.2f h without cell power, %s): %4.0f modules a day "
            "(%+.1f %%), %s"
            % (
                "ref" if c == "hours" else c,
                total,
                free,
                where,
                r["modules_per_day"],
                100 * (r["modules_per_day"] - ref) / ref,
                site_run.zone_name(r["rows_per_zone"], r["in_stop"]),
            ),
            file=out,
        )
        out.flush()


def weather(inp, tree, out=sys.stdout):
    """The figure at each limit set, and the days to build the site by start month."""
    h = inp["site"]["operations"]["hours_a_day"]
    sets = site_weather.hours_a_day(tree, h["window_h"])
    ref = None
    for s in ("proposed", "stricter", "looser"):
        r = site_run.run_case(inp, overrides={"hours_a_day": sets[s]})
        if ref is None:
            ref = r
        print(
            "weather %-8s %5.2f h a day (%.2f lost to the weather): %4.0f modules a day (%+.1f %%), site %.1f days"
            % (
                s,
                sets[s],
                site_weather.windows(tree)["reference"]["open_h"] - sets[s],
                r["modules_per_day"],
                100 * (r["modules_per_day"] - ref["modules_per_day"]) / ref["modules_per_day"],
                r["days"],
            ),
            file=out,
        )
        out.flush()
    windows(inp, tree, out)
    need = ref["days"] * ref["hours_a_day"]
    days = site_weather.calendar_days(tree, need)
    print(
        "start month (proposed limits; %.0f working hours, %.1f days at the year's %.2f h): %s"
        % (
            need,
            ref["days"],
            ref["hours_a_day"],
            ", ".join("%s %.1f" % (m, d) for m, d in days.items()),
        ),
        file=out,
    )


def windows(inp, tree, out=sys.stdout):
    """Task 375: the figure at each working window of reference_site.json (hours_a_day windows), its hours a
    day table A4's at the proposed limits, its clock start and move rule the window's own."""
    rows = site_weather.windows(tree)
    ref = None
    for name, w in inp["site"]["operations"]["hours_a_day"]["windows"].items():
        a4 = rows[name]
        r = site_run.run_case(
            inp,
            overrides={
                "hours_a_day": a4["hours"],
                "work_starts_h": w["work_starts_h"],
                "move_in_stop": w["move_in_stop"],
                "window_h": max(s[1] - s[0] for s in w["days"] if s),
            },
        )
        ref = ref or r["modules_per_day"]
        print(
            "window %-9s %5.2f h a day (%g h a week, %.3f h a calendar day, %.2f %% lost to the weather): %4.0f modules "
            "a day (%+.1f %%), site %.1f days -- %s"
            % (
                name,
                a4["hours"],
                a4["week_h"],
                a4["open_h"],
                100 * a4["lost_share"],
                r["modules_per_day"],
                100 * (r["modules_per_day"] - ref) / ref,
                r["days"],
                w["label"],
            ),
            file=out,
        )
        out.flush()


RESETS = (
    (
        "reference: an attendant tries first, 26 % escalated to the technician based at the cell",
        None,
    ),
    ("before task 400: the technician roaming the site, 2 + 0.26 x 10", 4.6),
    ("study 395's low, the technician at the cell", 3.46),
    ("study 395's high, the technician at the cell", 4.5),
    ("before task 375: an attendant, 20 % escalated, no try billed", 3.6),
    ("an attendant, few escalations", 1.0),
    ("no attendant, a roaming technician", 10.0),
)


def resets(inp, out=sys.stdout):
    """The figure at the reset cases: who stands at the cell is the lever."""
    ref = None
    for name, m in RESETS:
        r = site_run.run_case(inp, reset=m)
        ref = ref or r["modules_per_day"]
        print(
            "reset %5s min (%s): the cell's uptime %.3f, %4.0f modules a day (%+.1f %%), site %.1f days"
            % (
                "%g" % r["cell_reset_min"],
                name,
                r["uptime"],
                r["modules_per_day"],
                100 * (r["modules_per_day"] - ref) / ref,
                r["days"],
            ),
            file=out,
        )
        out.flush()


def loss_cases(ops):
    """Task 408: (loss, case, overrides) of each loss at its low and high and left out, the uncovered breaks, and
    none of the three. The first is the reference."""
    mud, r0, w = ops["mud_days"], ops["ramp_start_rate"], ops["ramp_days"]
    rule = mud["rule"]
    return [
        ("all three", "the reference: mud mid, breaks staggered and covered, ramp mid", {}),
        (
            "none",
            "none of the three (the figure before task 408)",
            {"mud_days": 0.0, "break_reset_extra_min": 0.0, "ramp_days": 0},
        ),
        (
            "mud days",
            "low: %s (%.2f %%)" % (rule["low"], 100 * mud["low"]),
            {"mud_days": mud["low"]},
        ),
        (
            "mud days",
            "high: %s (%.2f %%)" % (rule["high"], 100 * mud["high"]),
            {"mud_days": mud["high"]},
        ),
        ("mud days", "left out", {"mud_days": 0.0}),
        (
            "breaks",
            "uncovered: both away together, nobody clears a stop (a case, not the reference)",
            {"break_cover": 0},
        ),
        ("breaks", "left out", {"break_reset_extra_min": 0.0}),
        (
            "ramp",
            "low: from %g over %g days" % (r0["low"], w["low"]),
            {"ramp_start_rate": r0["low"], "ramp_days": w["low"]},
        ),
        (
            "ramp",
            "high: from %g over %g days" % (r0["high"], w["high"]),
            {"ramp_start_rate": r0["high"], "ramp_days": w["high"]},
        ),
        ("ramp", "left out", {"ramp_days": 0}),
    ]


def losses(inp, out=sys.stdout):
    """Task 408: the figure at each loss's low and high, without it, and at the uncovered breaks."""
    ref = None
    for loss, name, over in loss_cases(inp["site"]["operations"]):
        r = site_run.run_case(inp, overrides=over or None)
        ref = ref or r["modules_per_day"]
        print(
            "loss %-9s | %s | mud %.2f %%, %.2f h a day, stop +%.2f min, breaks %.2f %% of the hours, ramp %.1f days: "
            "%4.0f modules a day (%+.1f %%), site %.1f days"
            % (
                loss,
                name,
                100 * r["mud_days"],
                r["hours_a_day"],
                r["break_reset_extra_min"],
                100 * r["break_lost_share"],
                r["ramp_days_lost"],
                r["modules_per_day"],
                100 * (r["modules_per_day"] - ref) / ref,
                r["days"],
            ),
            file=out,
        )
        out.flush()


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--levers", action="store_true")
    ap.add_argument("--move", action="store_true")
    ap.add_argument("--weather", action="store_true")
    ap.add_argument("--reset", action="store_true")
    ap.add_argument("--losses", action="store_true")
    a = ap.parse_args(argv)
    inp = site_inputs.read(a.tree)
    if a.losses:
        losses(inp)
        return 0
    if a.reset:
        resets(inp)
        return 0
    if a.weather:
        weather(inp, a.tree)
        return 0
    (levers if a.levers else move if a.move else assumptions)(inp)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
