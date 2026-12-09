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

RULE_ROWS = (208, 104, 52, 26, 13)   # zone widths tried by the "best" and "max200" rules, rows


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


def params(inp, fleet=None, speed=None, uptime=None, overrides=None):
    ops = inp["site"]["operations"]
    p = {k: value(ops, k) for k in ops if k != "about" and isinstance(ops[k], dict)
         and isinstance(ops[k].get("value"), (int, float))}
    p["speed"] = inp["rover"]["speed_travel"]
    p["accel"] = inp["rover"]["accel_travel"]
    if fleet is not None:
        p["fleet"] = fleet
    if speed is not None:
        p["speed"] = speed
    if uptime is not None:
        p["uptime"] = uptime
    p.update(overrides or {})
    p["fleet"] = int(p["fleet"])
    return p


def zones(site, rows_per_zone):
    """[(station (x, corridor), [rows])] in building order. rows_per_zone None: never moved."""
    if rows_per_zone is None:
        rows = sorted(site.rows(), key=lambda r: (r[1], r[0], r[2]))
        return [(never_station(site), rows)]
    n_rows = site.cols * site.rows_per_block
    out = []
    for m in range((site.bands + 1) // 2):
        bands = [b for b in (2 * m, 2 * m + 1) if b < site.bands]
        j = 2 * m + 1
        starts = list(range(0, n_rows, rows_per_zone))
        if m % 2:
            starts.reverse()
        for g0 in starts:
            gs = range(g0, min(g0 + rows_per_zone, n_rows))
            rows = [(g // site.rows_per_block, b, g % site.rows_per_block) for b in bands for g in gs]
            xs = [site.row_x(c, i) for c, _, i in rows]
            out.append(((round((min(xs) + max(xs)) / 2, 3), j), rows))
    return out


def never_station(site):
    """The one station that never moves: the corridor and x nearest the site's centre."""
    j = min(range(site.bands + 1), key=lambda j: (abs(site.corridor_y(j) - site.height / 2), j))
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


def run(inp, p, rows_per_zone, write=None, rule="", stop_after_bays=None):
    """Build the whole site; return the figures. rows_per_zone None: the cell never moves."""
    site = Site(inp["site"], inp["rover"]["bay_length"])
    cell = inp["cell"]
    place = inp["placing"]
    v, a = p["speed"], p["accel"]
    v_corner = min(v, math.sqrt(p["corner_lateral_accel"] * inp["rover"]["turning_radius"]))
    rover_half = inp["rover"]["length"] / 2
    laden_half = {m: max(L, inp["rover"]["length"]) / 2 for m, L in site.bay_length.items()}
    H = p["hours_a_day"] * 3600.0
    u = p["uptime"]
    rng = Rng(int(p["seed"]))
    traffic = tr.Traffic(p["gap_m"])
    zs = zones(site, rows_per_zone)
    emit = write or (lambda obj: None)

    emit({"type": "header", "format": "site-record 1", "rule": rule, "rows_per_zone": rows_per_zone,
          "params": {k: p[k] for k in sorted(p)}, "version": inp["version"], "inputs": inp["files"],
          "cell": {str(m): cell[m] for m in sorted(cell)}, "placing": {str(m): place[m] for m in sorted(place)},
          "rover": {k: inp["rover"][k] for k in ("speed_travel", "accel_travel", "turning_radius", "length", "width")},
          "time": "working seconds from the first bay; day d holds [d H, (d+1) H), H = hours_a_day x 3600",
          "geometry": site.describe(), "commit": inp.get("commit", "unknown"),
          "site": {"name": inp["site"]["site"]["name"], "module_w": value(inp["site"]["module"], "rating_w"),
                   "latitude_deg": value(inp["site"]["site"], "latitude_deg"),
                   "start_date": value(inp["site"]["site"], "start_date")},
          "clock": "working day d starts at work_starts_h (params) of the date of its day line; the site stands "
                   "still for the 24 - hours_a_day h after it",
          "case": {k: p[k] for k in sorted(p) if p[k] != params(inp)[k]}})
    for st, rows in zs:
        for c, b, i in rows:
            emit({"type": "row", "row": [c, b, i], "x": _r(site.row_x(c, i)), "y0": _r(site.band_y0(b)),
                  "y1": _r(site.band_y0(b) + site.row_length), "station": list(st)})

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
    rovers = [{"id": r, "avail": 0.0, "pos": (station[0] - CELL_HALF, site.corridor_y(station[1]))}
              for r in range(p["fleet"])]
    waits = {"fleet": 0.0, "deliveries": 0.0, "moves": 0.0, "faults": 0.0}
    rwaits = {"queue": 0.0, "traffic": 0.0, "row order": 0.0, "faults": 0.0}
    busy = {"cell": 0.0, "driving": 0.0, "placing": 0.0, "in cell": 0.0}
    kit = int(p["kit_bays"])
    cap = int(p["yard_kits"]) * kit
    stock, in_transit, shuttle_free, shuttle_busy, kits = cap, [], 0.0, 0.0, 0
    S_prev, cyc_prev, E_prev, fault_until = None, 0.0, 0.0, 0.0
    t_end, n_bays, n_modules, n_moves, rails, longest = 0.0, 0, 0, 0, 0, 0.0
    first_bay_modules = 0
    emit({"type": "cell", "t": 0.0, "x": station[0], "y": _r(site.corridor_y(station[1])), "state": "standing"})

    def wait(who, t0, t1, cause):
        if t1 > t0 + 1e-9:
            emit({"type": "wait", "who": who, "t0": _r(t0), "t1": _r(t1), "cause": cause})

    for zi, (st, rows) in enumerate(zs):
        if st != station:                                            # the cell moves
            ready = S_prev + cyc_prev if S_prev is not None else 0.0
            m0 = max(ready, E_prev, fault_until)
            m1 = m0 + p["move_hours"] * 3600.0
            if fault_until > ready:
                waits["faults"] += fault_until - ready
                wait("cell", ready, fault_until, "fault")
            waits["moves"] += m1 - max(ready, fault_until)
            wait("cell", max(ready, fault_until), m1, "move")
            path = site.station_to_station(station, st)
            emit({"type": "cell", "t": _r(m0), "x": station[0], "y": _r(site.corridor_y(station[1])),
                  "state": "moving", "path": [[_r(x), _r(y)] for x, y in path], "until": _r(m1)})
            emit({"type": "cell", "t": _r(m1), "x": st[0], "y": _r(site.corridor_y(st[1])), "state": "standing"})
            traffic.prune(m0 - 1.0)
            for rv in rovers:                                        # each rover drives to the new pad
                t0 = max(rv["avail"], m0)
                s, wp, _ = plan_route(site.station_to_station(station, st), t0, rover_half, rv["id"])
                emit({"type": "rover", "rover": rv["id"], "trip": "relocate", "laden": False,
                      "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp]})
                busy["driving"] += wp[-1][0] - s
                rv["avail"] = wp[-1][0]
            station, n_moves, fault_until = st, n_moves + 1, 0.0
            S_prev, cyc_prev = None, 0.0
            E_prev = m1
        for row in rows:
            j = site.corridor_of(row[1], station[0], station[1])
            order = range(len(site.row_bays)) if j == row[1] else range(len(site.row_bays) - 1, -1, -1)
            release_prev = 0.0
            for n_in_row, k in enumerate(order):
                m = site.row_bays[k]
                c_m = cell[m]
                ready = S_prev + cyc_prev if S_prev is not None else E_prev
                t = ready
                if fault_until > t:
                    waits["faults"] += fault_until - t
                    wait("cell", t, fault_until, "fault")
                    t = fault_until
                rv = min(rovers, key=lambda r: (r["avail"], r["id"]))
                if rv["avail"] > t:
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
                    dist = abs(site.laydown[0] - station[0]) + abs(site.laydown[1] - site.corridor_y(station[1]))
                    dep = max(S, shuttle_free)
                    done_t = dep + p["shuttle_load_s"] + dist / p["shuttle_speed"] + p["shuttle_unload_s"]
                    shuttle_free = done_t + dist / p["shuttle_speed"]
                    shuttle_busy += shuttle_free - dep
                    in_transit.append(done_t)
                    kits += 1
                    emit({"type": "delivery", "t0": _r(dep), "t1": _r(done_t), "bays": kit,
                          "pallets": round(kit * sum(site.row_bays) / len(site.row_bays) / value(inp["site"]["module"], "per_pallet"), 2),
                          "distance_m": _r(dist)})
                if rv["avail"] < S:
                    rwaits["queue"] += S - rv["avail"]
                    wait("rover:%d" % rv["id"], rv["avail"], S, "queue at the cell")
                E = S + c_m["one_bay_s"]
                busy["cell"] += c_m["cycle_s"]
                busy["in cell"] += c_m["one_bay_s"]
                xs, yc = station[0], site.corridor_y(station[1])
                cell_pts = [[_r(S), _r(xs - CELL_HALF), _r(yc)], [_r(E), _r(xs + CELL_HALF), _r(yc)]]
                traffic.prune(min(S, release_prev) - 1.0)

                # Laden: from the cell's exit to the stop beside the bay, then the entry and placing.
                pts = site.to_bay(station, row, j, k)
                longest = max(longest, length(pts))
                x_row, y_bay = site.row_x(row[0], row[2]), pts[-1][1]
                aisle_in = site.way_of_segment(pts[-2], pts[-1])[0]
                place_m = place[m]
                rel_prev = release_prev

                def extra_out(wp, aisle_in=aisle_in, y_bay=y_bay, rel_prev=rel_prev, place_m=place_m, rvid=rv["id"], hm=laden_half[m]):
                    A = wp[-1][0]
                    P = max(A, rel_prev)
                    us = [tr.Usage(aisle_in, y_bay, y_bay, A, P + place_m["entry_s"], hm, rvid)]
                    return [], us
                s_out, wp, _ = plan_route(pts, E, laden_half[m], rv["id"], extra_out)
                A = wp[-1][0]
                P = max(A, release_prev)
                T_set = P + place_m["placed_s"]
                wait("rover:%d" % rv["id"], E, s_out, "traffic")
                wait("rover:%d" % rv["id"], A, P, "row order")
                rwaits["traffic"] += s_out - E
                rwaits["row order"] += P - A
                busy["driving"] += A - s_out
                busy["placing"] += place_m["placed_s"]
                emit({"type": "rover", "rover": rv["id"], "trip": "cell", "laden": False, "points": cell_pts})
                emit({"type": "rover", "rover": rv["id"], "trip": "out", "laden": True, "modules": m,
                      "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp] +
                                [[_r(P), _r(pts[-1][0]), _r(y_bay)], [_r(P + place_m["entry_s"]), _r(x_row), _r(y_bay)],
                                 [_r(T_set), _r(x_row), _r(y_bay)]]})
                emit({"type": "bay", "row": list(row), "k": k, "modules": m, "x": _r(x_row), "y": _r(y_bay),
                      "built": _r(E), "set": _r(T_set), "rover": rv["id"], "station": list(station)})
                if n_in_row == 0:
                    first_bay_modules += m

                # Unladen: out from under the bay to the other aisle, back to the cell's entry.
                back = site.from_bay(station, row, j, k)
                aisle_out = site.way_of_segment(back[0], back[1])[0]
                ex = place_m["entry_s"]

                def build_back(t, back=back, aisle_out=aisle_out, ex=ex, rvid=rv["id"], x_row=x_row, y_bay=y_bay):
                    wp = tr.timed(back, t + ex, v, a, v_corner)
                    us = tr.usages(site, wp, rover_half, rvid)
                    us.append(tr.Usage(aisle_out, y_bay, y_bay, t, t + ex, rover_half, rvid))
                    return [(t, x_row, y_bay)] + wp, us
                s_back, wp, _ = traffic.plan(build_back, T_set)
                wait("rover:%d" % rv["id"], T_set, s_back, "traffic")
                rwaits["traffic"] += s_back - T_set
                busy["driving"] += wp[-1][0] - s_back - ex
                busy["placing"] += ex
                emit({"type": "rover", "rover": rv["id"], "trip": "back", "laden": False,
                      "points": [[_r(t), _r(x), _r(y)] for t, x, y in wp]})
                arrive = wp[-1][0]
                rv["avail"] = arrive
                if u < 1.0 and rng.random() < p["rover_stops_a_trip"]:
                    down = (arrive - E) * (1 - u) / (u * p["rover_stops_a_trip"])
                    wait("rover:%d" % rv["id"], arrive, arrive + down, "fault")
                    rwaits["faults"] += down
                    rv["avail"] = arrive + down
                pf = min(1.0, c_m["failures_per_bay"])
                if u < 1.0 and rng.random() < pf:
                    fault_until = S + c_m["cycle_s"] + c_m["cycle_s"] * (1 - u) / (u * pf)
                S_prev, cyc_prev, E_prev = S, c_m["cycle_s"], E
                release_prev = T_set
                t_end = max(t_end, T_set)
                n_bays += 1
                n_modules += m
                rails += m + 1
                if stop_after_bays and n_bays >= stop_after_bays:
                    break
            if stop_after_bays and n_bays >= stop_after_bays:
                break
        if stop_after_bays and n_bays >= stop_after_bays:
            break

    T = t_end
    days = T / H
    rating = value(inp["site"]["module"], "rating_w")
    site_mw = site.modules() * rating / 1e6
    mpd = n_modules / days
    build = busy["cell"]
    wsum = sum(waits.values())
    lost = {}
    for cause, w in waits.items():
        lost[cause] = n_modules / ((T - w) / H) - mpd if w > 0 else 0.0
    per_pallet = value(inp["site"]["module"], "per_pallet")
    yard = (p["yard_s_a_bay"] * n_bays + p["shuttle_unload_s"] * kits) / T
    res = {
        "rule": rule, "rows_per_zone": rows_per_zone, "fleet": p["fleet"], "speed": v, "uptime": u,
        "hours_a_day": p["hours_a_day"], "modules": n_modules, "site_modules": site.modules(), "bays": n_bays,
        "working_s": T, "days": days, "modules_per_day": mpd, "mw_per_day": mpd * rating / 1e6,
        "site_mw": site_mw, "days_100mw": days * 100.0 / site_mw, "days_1gw": days * 1000.0 / site_mw,
        "systems_1gw_90d": math.ceil(days * 1000.0 / site_mw / 90.0),
        "cell_alone_per_day": n_modules / (build / H) if build else 0.0,
        "cell_idle": 1.0 - build / T, "waits": waits, "wait_share": {c: w / T for c, w in waits.items()},
        "lost_per_day": lost, "tail_s": T - build - wsum,
        "rover_idle": rwaits["queue"] / (p["fleet"] * T), "rover_waits": {c: w / (p["fleet"] * T) for c, w in rwaits.items()},
        "rover_busy": {c: w / (p["fleet"] * T) for c, w in busy.items() if c != "cell"},
        "moves": n_moves, "longest_drive_m": longest,
        "pallets_per_day": mpd / per_pallet, "tubes_per_day": n_bays / days, "rails_per_day": rails / days,
        "shuttle_share": shuttle_busy / T, "loader_share": p["shuttle_load_s"] * kits / T, "yard_share": yard,
        "kits": kits, "row_end_share": first_bay_modules / max(n_modules, 1),
        "traffic_delays": traffic.delays,
    }
    for line in site_clock.days(value(inp["site"]["site"], "latitude_deg"), value(inp["site"]["site"], "start_date"),
                                int(math.ceil(days)) + 1):
        emit(line)
    emit({"type": "summary", **{k: v2 for k, v2 in res.items() if not isinstance(v2, dict)},
          "waits": waits, "rover_waits": rwaits})
    return res
