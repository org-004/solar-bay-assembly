"""site_model.py: one working system building the whole reference site (site/README.md).

A deterministic discrete-event model: the cell (its cycle a bay and a rover's time in it,
read from the chosen rover-cell version), a fleet of rovers carrying each bay laden along the
site's tracks and aisles to its place, placing it (the placing record's seconds), leaving
unladen by the other aisle and driving back; the order rows are built in; where the cell
stands and its moves; a shuttle bringing the parts to the cell's yard; hours a day and faults.
run() returns the figures and, given a writer, writes the record (site/README.md, "Record").
"""

import math

from site_geometry import Site, length, CELL_HALF
from site_inputs import value
import site_traffic as tr
import site_clock

RULE_ROWS = (208, 104, 52, 26, 13)  # zone widths tried by the "best" and "max200" rules, rows
MOVE_CASES = ("hours", "low", "high")  # move_steps' columns: the derived case, its low and its high


def move_steps(ops, case="hours", hours=None):
    """[(seconds, powered)] of one move: reference_site.json's move_steps in the column of `case`,
    scaled so that the derived case sums to `hours` when move_hours is moved (the sensitivity)."""
    steps = ops["move_steps"]["steps"]
    scale = 1.0
    if hours is not None:
        scale = hours / sum(st["hours"] for st in steps)
    return [(st[case] * scale * 3600.0, bool(st["powered"])) for st in steps]


def _day_of(t, H):
    """The working day t falls in; a time on a day's end belongs to the day it ends."""
    return max(0, int(math.ceil(t / H - 1e-12)) - 1)


def move_end(m0, steps, H, stop_s, in_stop):
    """Working time a move started at m0 ends. Powered steps (and every step when not in_stop)
    take working time; the others go on through the stop of stop_s between working days."""
    t, d = m0, _day_of(m0, H)
    credit = 0.0  # time left in the stop just passed, when a step ended in it
    for dur, powered in steps:
        if powered or not in_stop:
            t += dur
            d = max(d, _day_of(t, H))
            credit = 0.0
            continue
        use = min(credit, dur)
        left, credit = dur - use, credit - use
        while left > 1e-9:
            to_end = (d + 1) * H - t
            if left <= to_end:
                t += left
                break
            left -= to_end  # to the day's end, then through the stop
            d += 1
            t = d * H
            if left <= stop_s:
                credit = stop_s - left
                break
            left -= stop_s
    return t


class Rng:
    """splitmix64: the same draws on every machine."""

    def __init__(self, seed):
        self.x = seed & 0xFFFFFFFFFFFFFFFF

    def random(self):
        self.x = (self.x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.x
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return ((z ^ (z >> 31)) >> 11) / float(1 << 53)


def site_case(data):
    """Task 380: what a second site's record says of itself (nothing for the reference): its label, the window
    worked and what the averaged stop at the end of a window is."""
    out = {}
    if data.get("label"):
        out["label"] = data["label"]
    if data.get("window"):
        label = data["operations"]["hours_a_day"]["windows"][data["window"]]["label"]
        out["case"] = "second case: %s" % label.split(" every")[0].split(" (")[0].replace(
            ":", "", 1
        )
    if data["operations"]["hours_a_day"].get("stop_label"):
        out["stop"] = data["operations"]["hours_a_day"]["stop_label"]
    return out


def params(inp, fleet=None, speed=None, uptime=None, overrides=None):
    ops = inp["site"]["operations"]
    p = {
        k: value(ops, k)
        for k in ops
        if k != "about"
        and isinstance(ops[k], dict)
        and isinstance(ops[k].get("value"), (int, float))
    }
    p["speed"] = inp["rover"]["speed_travel"]
    p["accel"] = inp["rover"]["accel_travel"]
    if fleet is not None:
        p["fleet"] = fleet
    if speed is not None:
        p["speed"] = speed
    p["cell_hardware_q"] = inp["hardware"]["q"]
    p["uptime"] = None  # the cell's uptime is derived (cell_uptime) unless given
    if uptime is not None:  # --uptime: one uptime for the cell and each rover, as before 361
        p["uptime"] = uptime
        p["rover_uptime"] = uptime
    p["move_case"] = "hours"
    p["window_h"] = ops["hours_a_day"][
        "window_h"
    ]  # the clock's window (task 375): the site stands still after it
    p.update(overrides or {})
    p["fleet"] = int(p["fleet"])
    # Task 408: the hours a day the model works are the weather's (hours_a_day, the input) less the post-rain mud
    # days and, uncovered (break_cover 0), the cell standing through its people's breaks; covered (1, the
    # reference) the breaks lengthen each stop instead (cell_down_s). A site file without them loses nothing.
    p["hours_weather"] = p["hours_a_day"]
    if "break_reset_extra_min" not in (
        overrides or {}
    ):  # an override of it: a case without the breaks
        p["break_reset_extra_min"] = (
            break_reset_extra_min(ops, p) if p.get("break_cover", 1) else 0.0
        )
    p["break_lost_share"] = (
        0.0 if p.get("break_cover", 1) else break_lost_share(ops, p, inp["cell"])
    )
    p["hours_a_day"] = round(
        p["hours_weather"] * (1.0 - p.get("mud_days", 0.0)) * (1.0 - p["break_lost_share"]), 2
    )
    return p


def break_reset_extra_min(ops, p):
    """Task 408: minutes a stop of the cell lasts longer on average with the award's breaks staggered (operations
    breaks): for each break one of the attendant and the technician is away. The attendant away: the technician
    reaches the stop and makes the try (+ response, and an escalation is then the technician's work less the
    response). The technician away: an escalation waits for the break's end, sum(b^2) / (2 sum(b)) on average."""
    b = ops.get("breaks")
    if not b:
        return 0.0
    r = b["reset_parts"]
    mins = b["minutes"]
    away = sum(mins) / (p["window_h"] * 60.0)
    attendant_away = (
        r["technician_response_min"] - r["escalated_share"] * r["technician_response_min"]
    )
    technician_away = r["escalated_share"] * sum(x * x for x in mins) / (2.0 * sum(mins))
    return away * (attendant_away + technician_away)


def break_lost_share(ops, p, cell):
    """Task 408, the uncovered case: nobody at the cell through each break; it builds until its first stop
    (lambda an hour from the bay of 9's failures a bay and cycle) and stands to the break's end. The share of the
    window's hours (so of the hours worked) lost: sum(b - (1 - exp(-lambda b)) / lambda) / window."""
    b = ops.get("breaks")
    if not b:
        return 0.0
    c9 = cell[9]
    lam = min(1.0, c9["failures_per_bay"]) / c9["cycle_s"] * 60.0  # stops a minute of building
    if lam <= 0.0:
        return 0.0
    lost = sum(x - (1.0 - math.exp(-lam * x)) / lam for x in b["minutes"])
    return lost / (p["window_h"] * 60.0)


def ramp_days_lost(p):
    """Task 408: working days the build loses to its slower first weeks, the rate rising linearly from
    ramp_start_rate to 1 over ramp_days: ramp_days x (1 - ramp_start_rate) / 2. 0 without a ramp."""
    return p.get("ramp_days", 0.0) * (1.0 - p.get("ramp_start_rate", 1.0)) / 2.0


def cell_down_s(p, c_m):
    """Seconds the cell is down after a bay that fails (probability failures_per_bay): the reset time
    (cell_reset_min, a person clears the stop) and the hardware's downtime carried on the same stops
    (cell_hardware_q a working hour, from site/cell_parts.csv: q x cycle / failures a bay). With an
    uptime given (p["uptime"]), the old rule: the stop that makes the cell's share come out at it."""
    pf = min(1.0, c_m["failures_per_bay"])
    if pf <= 0.0:
        return 0.0
    u = p.get("uptime")
    if u is not None:
        return c_m["cycle_s"] * (1 - u) / (u * pf) if u < 1.0 else 0.0
    return (p["cell_reset_min"] + p.get("break_reset_extra_min", 0.0)) * 60.0 + p[
        "cell_hardware_q"
    ] * c_m["cycle_s"] / pf


def cell_uptime(p, c_m):
    """The cell's share of working time not stopped by a fault, for one bay type: cycle / (cycle +
    expected downtime a bay) = 1 / (1 + q + pf x reset / cycle)."""
    pf = min(1.0, c_m["failures_per_bay"])
    return c_m["cycle_s"] / (c_m["cycle_s"] + pf * cell_down_s(p, c_m))


def cell_extra_s(p):
    """Seconds a placing day of the cell's own hours outside the placing window (task 389): the cell window's
    hours beyond the placing window's (cell_window_h - window_h), lost to the weather and the public holidays
    in the placing window's share (hours_a_day / window_h), times the share of the cell's days at stands
    where it may lawfully work them (cell_stand_share, site/cell_noise.json). 0 at the reference."""
    extra = max(0.0, p.get("cell_window_h", p["window_h"]) - p["window_h"])
    return extra * p["hours_a_day"] / p["window_h"] * p.get("cell_stand_share", 1.0) * 3600.0


def stock_pick_s(p, c_m):
    """A rover's seconds to lift a bay off its stand in the stock: stock_pick_s, or (0, the reference's
    rule, ours) as long as its time in the cell for the bay (one_bay_s): no rover time is saved."""
    v = p.get("stock_pick_s", 0.0)
    return v if v > 0 else c_m["one_bay_s"]


def strip_sizes(site, rows_per_zone):
    """Zone widths (rows) of each strip (a pair of bands either side of a corridor) in building order:
    whole widths west to east, the strips in a serpentine (odd strips east to west)."""
    n_rows = site.cols * site.rows_per_block
    out = []
    for m in range((site.bands + 1) // 2):
        ws = [min(rows_per_zone, n_rows - g0) for g0 in range(0, n_rows, rows_per_zone)]
        out.append(list(reversed(ws)) if m % 2 else ws)
    return out


def zones(site, rows_per_zone, sizes=None):
    """[(station (x, corridor), [rows])] in building order. rows_per_zone None: never moved.
    sizes: the zone widths of each strip in building order (strip_sizes; timed_sizes moves its cuts)."""
    if rows_per_zone is None:
        rows = sorted(site.rows(), key=lambda r: (r[1], r[0], r[2]))
        return [(never_station(site), rows)]
    n_rows = site.cols * site.rows_per_block
    sizes = sizes or strip_sizes(site, rows_per_zone)
    out = []
    for m in range((site.bands + 1) // 2):
        bands = [b for b in (2 * m, 2 * m + 1) if b < site.bands]
        j = 2 * m + 1
        edge = 0 if m % 2 == 0 else n_rows
        for w in sizes[m]:
            g0, g1 = (edge, edge + w) if m % 2 == 0 else (edge - w, edge)
            edge = g1 if m % 2 == 0 else g0
            gs = range(g0, g1)
            rows = [
                (g // site.rows_per_block, b, g % site.rows_per_block) for b in bands for g in gs
            ]
            xs = [site.row_x(c, i) for c, _, i in rows]
            out.append(((round((min(xs) + max(xs)) / 2, 3), j), rows))
    return out


def timed_sizes(inp, p, rows_per_zone, passes=3):
    """(sizes, result) of the stop rule at a zone width: each cut inside a strip moved by whole rows so
    that the cell is done with the zone just as its powered steps can end at a day's end, and the
    unpowered steps of the move fall in the daily stop. A few passes, since shorter moves shift the
    later zones; the pass that builds the site soonest is kept (the first is the plain cut)."""
    site = site_for(inp, rows_per_zone is not None)
    H = p["hours_a_day"] * 3600.0
    steps = run_steps(inp, p)
    prefix = 0.0
    for dur, powered in steps:
        if not powered:
            break
        prefix += dur
    sizes = strip_sizes(site, rows_per_zone)
    best = None
    for _ in range(passes):
        res = run(inp, p, rows_per_zone, in_stop=True, sizes=sizes)
        if best is None or res["working_s"] < best[1]["working_s"] - 1e-6:
            best = ([list(x) for x in sizes], res)
        new = [list(x) for x in sizes]
        for m, i, n, t0, t1 in res["zone_log"]:
            if i + 1 >= len(new[m]) or t1 <= t0:
                continue
            target = round((t1 + prefix) / H) * H - prefix
            d = int(math.floor((target - t1) * n / (t1 - t0)))
            d = max(d, 1 - new[m][i])
            d = min(d, new[m][i + 1] - 1)
            new[m][i] += d
            new[m][i + 1] -= d
        if new == sizes:
            break
        sizes = new
    return best


def site_for(inp, moving=False):
    """Task 482: the site a move rule works on. A layout whose corridors differ in width (the reference's since task
    482, task 479's widths) is laid out for the cell that never moves: only the corridor where it stands is wide
    enough for its pad and door. A rule that moves the cell stands it in each strip's corridor (zones: 2m + 1), so
    those are widened to the widest (the cell's): the land that rule would need; the rest are kept. Task 491: such a
    rule serves each band from the corridor the cell stands in (its end nearer the cell), not the site file's
    band_corridors, which are the never-moved cell's."""
    data = inp["site"]
    ws = data["layout"].get("corridor_widths_m")
    if moving and ws:
        widths = [float(w) for w in value(ws)]
        cell_w = max(widths)
        for j in range(1, len(widths), 2):
            widths[j] = max(widths[j], cell_w)
        lay = {k: v for k, v in data["layout"].items() if k != "band_corridors"}
        data = dict(data, layout=dict(lay, corridor_widths_m=dict(ws, value=widths)))
    return Site(data, inp["rover"]["bay_length"])


def never_station(site):
    """The one station that never moves: the corridor and x nearest the site's centre, of the widest corridors (task
    491: a paired layout's gap may lie nearer the centre than the cell's corridor; every corridor at one width: any)."""
    widest = max(site.cws)
    j = min(
        (j for j in range(site.bands + 1) if site.cws[j] == widest),
        key=lambda j: (abs(site.corridor_y(j) - site.height / 2), j),
    )
    return (round(site.width / 2, 3), j)


def drives(site, zs):
    """The longest and the mean laden drive (m) from the cell's exit to a bay's stop."""
    longest, total, n = 0.0, 0.0, 0
    for st, rows in zs:
        for row in rows:
            j = site.corridor_of(row[1], st[0], st[1])
            for k in (0, len(site.row_bays) - 1):
                d = length(site.to_bay(st, row, j, k))
                longest = max(longest, d)
            n += 1
            total += length(site.to_bay(st, row, j, len(site.row_bays) // 2))
    return longest, total / max(n, 1)


def max200_rows(site):
    for n in RULE_ROWS:
        if drives(site, zones(site, n))[0] <= 200.0:
            return n
    raise RuntimeError("site_model: no zone width keeps every drive within 200 m")


class Writer:
    """The record as JSON lines (site/README.md, "Record")."""

    def __init__(self, f):
        self.f = f

    def __call__(self, obj):
        self.f.write(_dumps(obj) + "\n")


def _dumps(obj):
    import json

    return json.dumps(obj, separators=(",", ":"), sort_keys=True)


def _r(x):
    return round(x, 3)


def bay_order(site, station, rows, lead=1):
    """[(row, n in its row, bay k, corridor)] in the order the cell builds a zone's bays: each row from
    its corridor's end outward; a row's first bay (set by the row-end crew) is built `lead` rows ahead,
    so that the crew sets it while the rovers set the row before."""
    per = []
    for row in rows:
        j = site.corridor_of(row[1], station[0], station[1])
        order = range(len(site.row_bays)) if j == row[1] else range(len(site.row_bays) - 1, -1, -1)
        per.append([(tuple(row), n, k, j) for n, k in enumerate(order)])
    out = [b[0] for b in per[:lead]]
    for i, bays in enumerate(per):
        if i + lead < len(per):
            out.append(per[i + lead][0])
        out.extend(bays[1:] if lead else bays)
    return out if lead else [b for bays in per for b in bays]


def run_steps(inp, p):
    """[(seconds, powered)] of a move in the case p (move_case; move_hours when it is moved)."""
    ops = inp["site"]["operations"]
    ref = sum(x for x, _ in move_steps(ops))
    return move_steps(
        ops, p["move_case"], None if abs(p["move_hours"] * 3600.0 - ref) < 1.0 else p["move_hours"]
    )


def run(
    inp,
    p,
    rows_per_zone,
    write=None,
    rule="",
    stop_after_bays=None,
    in_stop=False,
    lead=1,
    sizes=None,
):
    """Build the whole site; return the figures. rows_per_zone None: the cell never moves.
    in_stop: the move steps that need no cell power go on through the daily stop; only where the window
    allows work outside it (move_in_stop 1). At the reference (move_in_stop 0, task 375) no work of the
    model, a move's steps included, falls outside the window."""
    if in_stop and not p.get("move_in_stop", 0):
        raise ValueError(
            "a move's steps in the daily stop: the window allows no work outside it (move_in_stop 0)"
        )
    site = site_for(inp, rows_per_zone is not None)
    cell = inp["cell"]
    place = inp["placing"]
    v, a = p["speed"], p["accel"]
    v_corner = min(v, math.sqrt(p["corner_lateral_accel"] * inp["rover"]["turning_radius"]))
    rover_half = inp["rover"]["length"] / 2
    held_sep = site.module_length + p["gap_m"]
    laden_half = {m: max(L, inp["rover"]["length"]) / 2 for m, L in site.bay_length.items()}
    H = p["hours_a_day"] * 3600.0
    stop_s = (24.0 - p["hours_a_day"]) * 3600.0
    # Task 389: a cell window beyond the placing window and a stock of bays on stands. Off at the reference
    # (stock_bays 0): every line below behaves as before. On: the cell builds every bay onto a stand in a
    # stock beside it, on its own clock (each placing day of H followed by X of the cell's hours alone), and
    # a rover lifts the bays off the stands in order, by day only (stock_pick).
    stock_cap = int(p.get("stock_bays", 0))
    X = cell_extra_s(p) if stock_cap > 0 else 0.0
    Hc = H + X
    if stock_cap > 0 and rows_per_zone is not None:
        raise ValueError(
            "a stock of bays (stock_bays > 0) is modelled for the cell that never moves only"
        )

    def to_place(c):
        """The placing time a bay finished at the cell's time c may be lifted: a bay done in the cell's own
        hours waits for the next placing day's start."""
        d = int(c // Hc)
        o = c - d * Hc
        return d * H + o if o <= H else (d + 1) * H

    def to_cell(t):
        d = int(t // H)
        return d * Hc + (t - d * H)

    picks, built = [], []
    steps = run_steps(inp, p)
    row_end_s = p["row_end_set_s"]
    ur = p["rover_uptime"]
    rng = Rng(int(p["seed"]))
    traffic = tr.Traffic(p["gap_m"])
    zs = zones(site, rows_per_zone, sizes)
    strip_of = []  # (strip, zone in strip) of each zone
    for st0, rows0 in zs:
        m = (st0[1] - 1) // 2
        strip_of.append((m, sum(1 for x in strip_of if x[0] == m)))
    zone_log, zone_t0 = [], 0.0
    emit = write or (lambda obj: None)

    emit(
        {
            "type": "header",
            "format": "site-record 1",
            "rule": rule,
            "rows_per_zone": rows_per_zone,
            "move_in_stop": bool(in_stop),
            "move_h": _r(sum(x for x, _ in steps) / 3600.0),
            "zone_sizes": sizes,
            "params": {k: p[k] for k in sorted(p)},
            "version": inp["version"],
            "inputs": inp["files"],
            "cell": {str(m): cell[m] for m in sorted(cell)},
            "placing": {str(m): place[m] for m in sorted(place)},
            "rover": {
                k: inp["rover"][k]
                for k in ("speed_travel", "accel_travel", "turning_radius", "length", "width")
            },
            "time": "working seconds from the first bay; day d holds [d H, (d+1) H), H = hours_a_day x 3600",
            "geometry": site.describe(),
            "commit": inp.get("commit", "unknown"),
            "site": {
                "name": inp["site"]["site"]["name"],
                "module_w": value(inp["site"]["module"], "rating_w"),
                "latitude_deg": value(inp["site"]["site"], "latitude_deg"),
                "start_date": value(inp["site"]["site"], "start_date"),
                **site_case(inp["site"]),
            },
            "clock": "working day d starts at work_starts_h (params) of the date of its day line; the site stands "
            "still for the 24 - hours_a_day h after it: the window_h - hours_a_day h of it the weather's and "
            "the public holidays' stop (averaged), then outside the window",
            "case": {k: p[k] for k in sorted(p) if p[k] != params(inp)[k]},
        }
    )
    for st, rows in zs:
        for c, b, i in rows:
            emit(
                {
                    "type": "row",
                    "row": [c, b, i],
                    "x": _r(site.row_x(c, i)),
                    "y0": _r(site.band_y0(b)),
                    "y1": _r(site.band_y0(b) + site.row_length),
                    "station": list(st),
                }
            )

    def plan_route(pts, t0, half, owner, extra=None):
        def build(t):
            wp = tr.timed(pts, t, v, a, v_corner)
            us = tr.usages(site, wp, half, owner)
            if extra:
                wp2, us2 = extra(wp)
                wp = wp + wp2
                us = us + us2
            return wp, us

        return traffic.plan(build, t0)

    # State.
    station = zs[0][0]
    rovers = [
        {"id": r, "avail": 0.0, "pos": (station[0] - CELL_HALF, site.corridor_y(station[1]))}
        for r in range(p["fleet"])
    ]
    waits = {"fleet": 0.0, "deliveries": 0.0, "moves": 0.0, "faults": 0.0}
    if stock_cap > 0:
        waits["stock"] = 0.0
    rwaits = {"queue": 0.0, "traffic": 0.0, "row order": 0.0, "faults": 0.0}
    busy = {"cell": 0.0, "driving": 0.0, "placing": 0.0, "in cell": 0.0}
    kit = int(p["kit_bays"])
    cap = int(p["yard_kits"]) * kit
    stock, in_transit, shuttle_free, shuttle_busy, kits = cap, [], 0.0, 0.0, 0
    S_prev, cyc_prev, E_prev, fault_until = None, 0.0, 0.0, 0.0
    t_end, n_bays, n_modules, n_moves, rails, longest = 0.0, 0, 0, 0, 0, 0.0
    rover_modules = 0
    cyc_sum, down_sum = 0.0, 0.0  # the cell's cycles and expected fault downtime (its uptime)
    first_bay_modules, crew_bays = 0, 0
    emit(
        {
            "type": "cell",
            "t": 0.0,
            "x": station[0],
            "y": _r(site.corridor_y(station[1])),
            "state": "standing",
        }
    )

    def wait(who, t0, t1, cause):
        if t1 > t0 + 1e-9:
            emit({"type": "wait", "who": who, "t0": _r(t0), "t1": _r(t1), "cause": cause})

    for zi, (st, rows) in enumerate(zs):
        if st != station:  # the cell moves
            ready = S_prev + cyc_prev if S_prev is not None else 0.0
            done = max(ready, E_prev, fault_until)
            zone_log.append(
                strip_of[zi - 1] + (len({(c, i) for c, _, i in zs[zi - 1][1]}), zone_t0, done)
            )
            m0, m1 = done, move_end(done, steps, H, stop_s, in_stop)
            if fault_until > ready:
                waits["faults"] += fault_until - ready
                wait("cell", ready, fault_until, "fault")
            waits["moves"] += m1 - max(ready, fault_until)
            wait("cell", max(ready, fault_until), m1, "move")
            path = site.station_to_station(station, st)
            emit(
                {
                    "type": "cell",
                    "t": _r(m0),
                    "x": station[0],
                    "y": _r(site.corridor_y(station[1])),
                    "state": "moving",
                    "path": [[_r(x), _r(y)] for x, y in path],
                    "until": _r(m1),
                }
            )
            emit(
                {
                    "type": "cell",
                    "t": _r(m1),
                    "x": st[0],
                    "y": _r(site.corridor_y(st[1])),
                    "state": "standing",
                }
            )
            traffic.prune(m0 - 1.0)
            for rv in rovers:  # each rover drives to the new pad
                t0 = max(rv["avail"], m0)
                s, wp, _ = plan_route(
                    site.station_to_station(station, st), t0, rover_half, rv["id"]
                )
                emit(
                    {
                        "type": "rover",
                        "rover": rv["id"],
                        "trip": "relocate",
                        "laden": False,
                        "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp],
                    }
                )
                busy["driving"] += wp[-1][0] - s
                rv["avail"] = wp[-1][0]
            station, n_moves, fault_until = st, n_moves + 1, 0.0
            S_prev, cyc_prev = None, 0.0
            E_prev = zone_t0 = m1
        released = {}
        for row, n_in_row, k, j in bay_order(site, station, rows, lead):
            release_prev = released.get(row, 0.0)
            m = site.row_bays[k]
            c_m = cell[m]
            ready = S_prev + cyc_prev if S_prev is not None else E_prev
            if stock_cap > 0 and S_prev is None:
                ready = 0.0
            t = ready
            if fault_until > t:
                waits["faults"] += fault_until - t
                wait("cell", t, fault_until, "fault")
                t = fault_until
            rv = min(rovers, key=lambda r: (r["avail"], r["id"]))
            if stock_cap > 0:  # a free stand: the bay stock_cap back has been lifted
                if len(picks) >= stock_cap:
                    free = to_cell(picks[-stock_cap])
                    if free > t:
                        waits["stock"] += free - t
                        wait("cell", t, free, "stock full")
                        t = free
            elif rv["avail"] > t:
                waits["fleet"] += rv["avail"] - t
                wait("cell", t, rv["avail"], "fleet")
                t = rv["avail"]
            done = [d for d in in_transit if d <= t]
            stock += kit * len(done)
            in_transit = [d for d in in_transit if d > t]
            if stock < 1:
                t2 = min(in_transit)
                waits["deliveries"] += t2 - t
                wait("cell", t, t2, "deliveries")
                t = t2
                stock += kit
                in_transit.remove(t2)
            S = t
            stock -= 1
            while stock + kit * len(in_transit) <= cap - kit:
                dist = abs(site.laydown[0] - station[0]) + abs(
                    site.laydown[1] - site.corridor_y(station[1])
                )
                dep = max(S, shuttle_free)
                done_t = (
                    dep + p["shuttle_load_s"] + dist / p["shuttle_speed"] + p["shuttle_unload_s"]
                )
                shuttle_free = done_t + dist / p["shuttle_speed"]
                shuttle_busy += shuttle_free - dep
                in_transit.append(done_t)
                kits += 1
                emit(
                    {
                        "type": "delivery",
                        "t0": _r(dep),
                        "t1": _r(done_t),
                        "bays": kit,
                        "pallets": round(
                            kit
                            * sum(site.row_bays)
                            / len(site.row_bays)
                            / value(inp["site"]["module"], "per_pallet"),
                            2,
                        ),
                        "distance_m": _r(dist),
                    }
                )
            if stock_cap > 0:  # the bay on its stand; a rover lifts it by day
                done_c = S + c_m["one_bay_s"]
                Pk = max(to_place(done_c), rv["avail"])
                if rv["avail"] < Pk:
                    rwaits["queue"] += Pk - rv["avail"]
                    wait("rover:%d" % rv["id"], rv["avail"], Pk, "queue at the stock")
                E = Pk + stock_pick_s(p, c_m)
                built.append((S, done_c))
                picks.append(E)
            else:
                Pk = S
                if rv["avail"] < S:
                    rwaits["queue"] += S - rv["avail"]
                    wait("rover:%d" % rv["id"], rv["avail"], S, "queue at the cell")
                E = S + c_m["one_bay_s"]
            busy["cell"] += c_m["cycle_s"]
            busy["in cell"] += c_m["one_bay_s"] if stock_cap <= 0 else E - Pk
            xs, yc = station[0], site.corridor_y(station[1])
            cell_pts = [[_r(Pk), _r(xs - CELL_HALF), _r(yc)], [_r(E), _r(xs + CELL_HALF), _r(yc)]]
            traffic.prune(min(S, release_prev) - 1.0)

            # Laden: from the cell's exit to the stop beside the bay, then the entry and placing.
            pts = site.to_bay(station, row, j, k)
            longest = max(longest, length(pts))
            x_row, y_bay = site.row_x(row[0], row[2]), pts[-1][1]
            aisle_in = site.way_of_segment(pts[-2], pts[-1])[0]
            place_m = place[m]
            rel_prev = release_prev
            # Each row's first bay is set by the row-end crew (row_end_set_s): the rover stands in
            # the aisle beside its place while they lift it off, then crosses under the end span.
            crew = n_in_row == 0
            hold = row_end_s + place_m["entry_s"] if crew else place_m["entry_s"]

            # Held at the corridor's end of its aisle, the bay reaches over where rovers cross the
            # corridor at that aisle, or at a cell's door beside it (site_check): crossings closer than
            # a bay's width and the gap wait for the crew; the next aisle's (a row pitch away) do not.

            def extra_out(
                wp,
                aisle_in=aisle_in,
                y_bay=y_bay,
                rel_prev=rel_prev,
                hold=hold,
                rvid=rv["id"],
                hm=laden_half[m],
                crew=crew,
                jc=j,
                xa=pts[-1][0],
            ):
                A = wp[-1][0]
                P = max(A, rel_prev)
                us = [tr.Usage(aisle_in, y_bay, y_bay, A, P + hold, hm, rvid)]
                if crew:
                    us.append(tr.Usage(("K", jc), xa, xa, A, P + hold, 0.0, rvid, sep=held_sep))
                return [], us

            s_out, wp, _ = plan_route(pts, E, laden_half[m], rv["id"], extra_out)
            A = wp[-1][0]
            P = max(A, release_prev)
            T_set = P + (row_end_s if crew else place_m["placed_s"])
            wait("rover:%d" % rv["id"], E, s_out, "traffic")
            wait("rover:%d" % rv["id"], A, P, "row order")
            rwaits["traffic"] += s_out - E
            rwaits["row order"] += P - A
            busy["driving"] += A - s_out
            busy["placing"] += T_set - P
            emit(
                {
                    "type": "rover",
                    "rover": rv["id"],
                    "trip": "cell",
                    "laden": False,
                    "points": cell_pts,
                }
            )
            tail = (
                [[_r(P), _r(pts[-1][0]), _r(y_bay)], [_r(T_set), _r(pts[-1][0]), _r(y_bay)]]
                if crew
                else [
                    [_r(P), _r(pts[-1][0]), _r(y_bay)],
                    [_r(P + place_m["entry_s"]), _r(x_row), _r(y_bay)],
                    [_r(T_set), _r(x_row), _r(y_bay)],
                ]
            )
            emit(
                {
                    "type": "rover",
                    "rover": rv["id"],
                    "trip": "out",
                    "laden": True,
                    "modules": m,
                    "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp] + tail,
                }
            )
            emit(
                {
                    "type": "bay",
                    "row": list(row),
                    "k": k,
                    "modules": m,
                    "x": _r(x_row),
                    "y": _r(y_bay),
                    "built": _r(E),
                    "set": _r(T_set),
                    "rover": rv["id"],
                    "station": list(station),
                    "by": "crew" if crew else "rover",
                }
            )
            if crew:
                first_bay_modules += m
                crew_bays += 1

            # Unladen: out from under the bay to the other aisle, back to the cell's entry.
            back = site.from_bay(station, row, j, k)
            aisle_out = site.way_of_segment(back[0], back[1])[0]
            ex = place_m["entry_s"]
            pre = (
                place_m["entry_s"] if crew else 0.0
            )  # under the end span from the aisle it stood in

            def build_back(
                t,
                back=back,
                aisle_out=aisle_out,
                ex=ex,
                rvid=rv["id"],
                x_row=x_row,
                y_bay=y_bay,
                pre=pre,
                x_in=pts[-1][0],
                aisle_in=aisle_in,
            ):
                wp = tr.timed(back, t + pre + ex, v, a, v_corner)
                us = tr.usages(site, wp, rover_half, rvid)
                us.append(
                    tr.Usage(aisle_out, y_bay, y_bay, t + pre, t + pre + ex, rover_half, rvid)
                )
                head = [(t + pre, x_row, y_bay)]
                if pre:
                    us.append(tr.Usage(aisle_in, y_bay, y_bay, t, t + pre, rover_half, rvid))
                    head = [(t, x_in, y_bay)] + head
                return head + wp, us

            s_back, wp, _ = traffic.plan(build_back, T_set)
            wait("rover:%d" % rv["id"], T_set, s_back, "traffic")
            rwaits["traffic"] += s_back - T_set
            busy["driving"] += wp[-1][0] - s_back - ex - pre
            busy["placing"] += ex + pre
            emit(
                {
                    "type": "rover",
                    "rover": rv["id"],
                    "trip": "back",
                    "laden": False,
                    "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp],
                }
            )
            arrive = wp[-1][0]
            rv["avail"] = arrive
            if ur < 1.0 and rng.random() < p["rover_stops_a_trip"]:
                down = (arrive - E) * (1 - ur) / (ur * p["rover_stops_a_trip"])
                wait("rover:%d" % rv["id"], arrive, arrive + down, "fault")
                rwaits["faults"] += down
                rv["avail"] = arrive + down
            pf = min(1.0, c_m["failures_per_bay"])
            down = cell_down_s(p, c_m)
            cyc_sum += c_m["cycle_s"]
            down_sum += pf * down
            if down > 0.0 and rng.random() < pf:
                fault_until = S + c_m["cycle_s"] + down
            S_prev, cyc_prev, E_prev = S, c_m["cycle_s"], E
            released[row] = T_set
            t_end = max(t_end, T_set)
            n_bays += 1
            n_modules += m
            if not crew:
                rover_modules += m
            rails += m + 1
            if stop_after_bays and n_bays >= stop_after_bays:
                break
        if stop_after_bays and n_bays >= stop_after_bays:
            break

    T = t_end
    ramp = ramp_days_lost(p)  # task 408: the first weeks' slower start, added to the build's days
    days = T / H + ramp
    rating = value(inp["site"]["module"], "rating_w")
    site_mw = site.modules() * rating / 1e6
    mpd = rover_modules / days  # the figure: modules the working system's rovers set
    others_pd = (n_modules - rover_modules) / days
    build = busy["cell"]
    wsum = sum(waits.values())
    Tc = (
        to_cell(T) if stock_cap > 0 else T
    )  # the cell's own time over the build (T without a stock)
    lost = {}
    for cause, w in waits.items():
        lost[cause] = (
            rover_modules / ((T - (w if Tc == T else w * T / Tc)) / H + ramp) - mpd
            if w > 0
            else 0.0
        )
    per_pallet = value(inp["site"]["module"], "per_pallet")
    yard = (p["yard_s_a_bay"] * n_bays + p["shuttle_unload_s"] * kits) / T
    res = {
        "rule": rule,
        "rows_per_zone": rows_per_zone,
        "fleet": p["fleet"],
        "speed": v,
        "uptime": cyc_sum / (cyc_sum + down_sum) if cyc_sum else 1.0,
        "rover_uptime": ur,
        "uptime_given": p["uptime"] is not None,
        "cell_reset_min": p["cell_reset_min"],
        "cell_hardware_q": p["cell_hardware_q"],
        "hours_a_day": p["hours_a_day"],
        "hours_weather": p["hours_weather"],
        "mud_days": p.get("mud_days", 0.0),
        "break_cover": p.get("break_cover", 1),
        "break_reset_extra_min": p["break_reset_extra_min"],
        "break_lost_share": p["break_lost_share"],
        "ramp_days_lost": ramp,
        "modules": n_modules,
        "site_modules": site.modules(),
        "bays": n_bays,
        "rover_modules": rover_modules,
        "others_modules": n_modules - rover_modules,
        "crew_bays": crew_bays,
        "working_s": T,
        "days": days,
        "modules_per_day": mpd,
        "mw_per_day": mpd * rating / 1e6,
        "others_per_day": others_pd,
        "site_modules_per_day": n_modules / days,
        "crew_share": crew_bays * row_end_s / T,
        "in_stop": bool(in_stop),
        "move_h": sum(x for x, _ in steps) / 3600.0,
        "site_mw": site_mw,
        "days_100mw": days * 100.0 / site_mw,
        "days_1gw": days * 1000.0 / site_mw,
        "systems_1gw_90d": math.ceil(days * 1000.0 / site_mw / 90.0),
        "cell_alone_per_day": rover_modules / (build / H) if build else 0.0,
        "cell_idle": 1.0 - build / Tc,
        "waits": waits,
        "wait_share": {c: w / Tc for c, w in waits.items()},
        "lost_per_day": lost,
        "tail_s": T - build - wsum,
        "rover_idle": rwaits["queue"] / (p["fleet"] * T),
        "rover_waits": {c: w / (p["fleet"] * T) for c, w in rwaits.items()},
        "rover_busy": {c: w / (p["fleet"] * T) for c, w in busy.items() if c != "cell"},
        "moves": n_moves,
        "longest_drive_m": longest,
        "pallets_per_day": mpd / per_pallet,
        "tubes_per_day": n_bays / days,
        "rails_per_day": rails / days,
        "shuttle_share": shuttle_busy / T,
        "loader_share": p["shuttle_load_s"] * kits / T,
        "yard_share": yard,
        "kits": kits,
        "row_end_share": first_bay_modules / max(n_modules, 1),
        "traffic_delays": traffic.delays,
        "zone_log": zone_log,
        "zone_sizes": sizes,
    }
    if stock_cap > 0:  # the stock: bays on stands at most, and bays begun in the cell's own hours
        ev = sorted(
            [(c, 1) for _, c in built] + [(to_cell(e), -1) for e in picks],
            key=lambda e: (e[0], e[1]),
        )
        level = top = 0
        for _, dlt in ev:
            level += dlt
            top = max(top, level)
        nights = {}
        for s0, _ in built:
            d = int(s0 // Hc)
            if s0 - d * Hc > H:
                nights[d] = nights.get(d, 0) + 1
        res.update(
            {
                "stock_bays": stock_cap,
                "stock_max": top,
                "night_bays_max": max(nights.values()) if nights else 0,
                "cell_extra_h": X / 3600.0,
                "yard_kits": int(p["yard_kits"]),
                "cell_window_h": p.get("cell_window_h"),
                "cell_stand_share": p.get("cell_stand_share"),
            }
        )
    for line in site_clock.days(
        value(inp["site"]["site"], "latitude_deg"),
        value(inp["site"]["site"], "start_date"),
        int(math.ceil(days)) + 1,
    ):
        emit(line)
    emit(
        {
            "type": "summary",
            **{k: v2 for k, v2 in res.items() if not isinstance(v2, (dict, list))},
            "waits": waits,
            "rover_waits": rwaits,
        }
    )
    return res
