#!/usr/bin/env python3
"""site_run.py: modules placed a day by one working system on the reference site.

    python3 site/site_run.py [--tree TREE] [--record PATH] [--picture PATH]
                             [--fleet N] [--speed V] [--uptime U] [--reset MIN] [--rule best|never|max200|ROWS]
                             [--hours H] [--breaks covered|uncovered]
    python3 site/site_run.py --sweep [--tree TREE]
    python3 site/site_run.py --figure [--tree TREE]
    ... [--site FILE [--window NAME]]   (task 380: another site, e.g. site/sites/benban_16_2.json)

Reads the cell, the placing and the rover from TREE (default: this checkout) and the
reference site (site/reference_site.json), builds the whole site (site_model.py) and prints
the figures of Program 5 (site/README.md, "The figures"). --record writes the run's record
(JSON lines; PATH ending .gz is gzipped), --picture an SVG of the site half built drawn from
that record. --sweep prints the same figures over fleets, field speeds, move rules and uptimes.
The cell's uptime is derived (task 361): its stops (the scorecard's failures a bay) each last
cell_reset_min, and its hardware's downtime comes from site/cell_parts.csv; the rovers have their own
rover_uptime. --reset MIN sets the cell's reset time; --uptime U sets one uptime for the cell and
each rover instead (the rule before 361, so that past commands still run).
Task 408: the model counts post-rain mud days (operations mud_days), the award's breaks (staggered and covered at the
reference; --breaks uncovered for the case without cover) and the first weeks' slower start (ramp_start_rate,
ramp_days). --hours H runs a case with H hours worked a day after the weather (the site file's hours_a_day),
without copying the site file.
--figure prints the reference case's modules a day and its case as one JSON line (the KPI).
--site FILE (task 380) builds another site from its own site file instead of the reference (the default,
site/reference_site.json); --window NAME works it in one of the file's working windows (hours_a_day windows,
each with its hours worked a day; default the file's default_window). A second case, never the reference figure.
"""

import argparse
import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_crew  # noqa: E402
import site_inputs  # noqa: E402
import site_model  # noqa: E402

RULES = ("best", "never", "max200")


def _candidate(args):
    """One candidate of a move rule: (inp, p, rows_per_zone, in_stop) -> (rows, in_stop, sizes, result).
    In the stop rule the zones' cuts are timed to the daily stop (site_model.timed_sizes)."""
    inp, p, n, st = args
    if st and n is not None:
        sizes, res = site_model.timed_sizes(inp, p, n)
        return n, True, sizes, res
    return n, False, None, site_model.run(inp, p, n, rule="best")


def _all(cands):
    if len(cands) == 1:
        return [_candidate(cands[0])]
    import concurrent.futures

    try:
        with concurrent.futures.ProcessPoolExecutor(
            max_workers=min(len(cands), os.cpu_count() or 1, 6)
        ) as ex:
            return list(ex.map(_candidate, cands))
    except (OSError, NotImplementedError):
        return [_candidate(c) for c in cands]


def rows_for(rule, inp, p, in_stop=None):
    """(rows_per_zone, moves in the stop, zone sizes, all the candidates' results) of a move rule. The
    best rule tries every zoning plain and with its moves timed to the daily stop (in_stop None); the
    others take in_stop as given (default plain)."""
    site = site_model.site_for(
        inp, moving=True
    )  # task 482: the site a moving cell works on (max200)
    if rule == "never":
        return None, False, None, []
    if in_stop and not p.get("move_in_stop", 0):
        raise ValueError("--in-stop yes: the window allows no work outside it (move_in_stop 0)")
    if rule == "best":
        stops = (
            ((False, True) if p.get("move_in_stop", 0) else (False,))
            if in_stop is None
            else (bool(in_stop),)
        )
        cands = [(inp, p, None, False)] + [
            (inp, p, n, st) for n in site_model.RULE_ROWS for st in stops
        ]
        tried = []
        for n, st, sizes, res in _all(cands):
            tried.append((res["working_s"], n is None, n or 0, st, n, sizes, res))
        tried.sort(key=lambda x: x[:4])
        return tried[0][4], tried[0][3], tried[0][5], tried
    n = site_model.max200_rows(site) if rule == "max200" else int(rule)
    if in_stop:
        return n, True, site_model.timed_sizes(inp, p, n)[0], []
    return n, False, None, []


def run_case(
    inp,
    fleet=None,
    speed=None,
    uptime=None,
    rule="best",
    record=None,
    overrides=None,
    in_stop=None,
    reset=None,
):
    if reset is not None:
        overrides = dict(overrides or {}, cell_reset_min=reset)
    p = site_model.params(inp, fleet, speed, uptime, overrides)
    n, st, sizes, tried = rows_for(rule, inp, p, in_stop)
    if tried and not record:
        res = tried[0][6]
    elif record:
        opener = gzip.open if record.endswith(".gz") else open
        with opener(record, "wt", encoding="utf-8") as f:
            res = site_model.run(
                inp, p, n, write=site_model.Writer(f), rule=rule, in_stop=st, sizes=sizes
            )
    else:
        res = site_model.run(inp, p, n, rule=rule, in_stop=st, sizes=sizes)
    res["tried"] = [(t[4], t[3], t[0]) for t in tried]
    return res


def zone_name(n, in_stop=False):
    return (
        "never moved"
        if n is None
        else "a station each %d rows%s" % (n, ", moves timed to the daily stop" if in_stop else "")
    )


OUTSIDE = ("fleet", "moves", "deliveries")
NAMES = {
    "fleet": "the fleet",
    "moves": "the cell's moves",
    "faults": "the cell's stops (resets and hardware)",
    "deliveries": "deliveries",
}


def limit(r):
    """What limits the day: the cell (its cycle and its own faults) when what it waits for from
    outside it (the fleet, its moves, deliveries) costs under 2 % of the working time together;
    else the largest of those."""
    outside = sum(r["wait_share"][c] for c in OUTSIDE)
    if outside < 0.02:
        return "the cell"
    return NAMES[max(OUTSIDE, key=lambda c: (r["wait_share"][c], c))]


def limit_line(r):
    shares = r["wait_share"]
    parts = sorted(shares, key=lambda c: (-shares[c], c))
    return "%s -- the cell builds %.1f %% of the working time; it waits for %s" % (
        limit(r),
        100 * (1.0 - r["cell_idle"]),
        ", ".join(
            "%s %.1f %% (%.0f modules a day)" % (NAMES[c], 100 * shares[c], r["lost_per_day"][c])
            for c in parts
        ),
    )


def figures(inp, r):
    rating = site_inputs.value(inp["site"]["module"], "rating_w")
    ops = inp["site"]["operations"]
    out = []
    w = out.append
    if inp["site"].get("label"):
        w("A SECOND CASE, NOT THE REFERENCE: %s" % inp["site"]["label"])
    if inp["site"].get("window"):
        w(
            "window: %s"
            % inp["site"]["operations"]["hours_a_day"]["windows"][inp["site"]["window"]]["label"]
        )
    w(
        "site: %s; %d modules of %.0f W in %d bays, %.1f MWdc"
        % (inp["site"]["site"]["name"], r["site_modules"], rating, r["bays"], r["site_mw"])
    )
    w(
        "inputs at %s: cell %s (cycle %.2f / %.2f s a bay of 9 / 8, in the cell %.2f / %.2f s); placing %.3f / %.3f s "
        "with the entry; rover %.2f m/s, %.2f m/s^2"
        % (
            os.path.basename(inp["tree"]) or inp["tree"],
            inp["version"],
            inp["cell"][9]["cycle_s"],
            inp["cell"][8]["cycle_s"],
            inp["cell"][9]["one_bay_s"],
            inp["cell"][8]["one_bay_s"],
            inp["placing"][9]["placed_s"],
            inp["placing"][8]["placed_s"],
            inp["rover"]["speed_travel"],
            inp["rover"]["accel_travel"],
        )
    )
    w(
        "case: fleet %d, field speed %.1f m/s, uptime %.2f, %g h a day, cell %s (rule %s), %d moves of %.2f h"
        % (
            r["fleet"],
            r["speed"],
            r["uptime"],
            r["hours_a_day"],
            zone_name(r["rows_per_zone"], r["in_stop"]),
            r["rule"],
            r["moves"],
            r["move_h"],
        )
    )
    w(uptime_line(inp, r))
    w(losses_line(r))
    w("")
    w(
        "modules placed a day by the working system's rovers (over the whole build): %.0f"
        % r["modules_per_day"]
    )
    w(
        "beside it, set by others: %.0f modules a day, each row's first bay (%d bays, %.1f %% of the modules), set by "
        "the row-end crew (a telehandler and two people, ours: %.0f min a bay, busy %.0f %% of the working time); "
        "the site's whole: %.0f modules a day"
        % (
            r["others_per_day"],
            r["crew_bays"],
            100.0 * r["others_modules"] / max(r["modules"], 1),
            site_inputs.value(ops, "row_end_set_s") / 60.0,
            100 * r["crew_share"],
            r["site_modules_per_day"],
        )
    )
    w("MW a day: %.3f MWdc" % r["mw_per_day"])
    w(
        "days to build: the site %.1f, 100 MW %.1f, 1 GW %.1f; working systems for 1 GW in 90 days: %d"
        % (r["days"], r["days_100mw"], r["days_1gw"], r["systems_1gw_90d"])
    )
    w("the cell alone (never waiting, same hours): %.0f a day" % r["cell_alone_per_day"])
    w("limit: %s" % limit_line(r))
    w(
        "idle: the cell %.1f %%, the rovers %.1f %% (waiting at the cell for a bay)"
        % (100 * r["cell_idle"], 100 * r["rover_idle"])
    )
    w(
        "rovers' time: in the cell %.1f %%, driving %.1f %%, placing and leaving %.1f %%, waiting for traffic %.2f %%, "
        "for the bay ahead %.2f %%, faults %.1f %%"
        % tuple(
            100 * x
            for x in (
                r["rover_busy"]["in cell"],
                r["rover_busy"]["driving"],
                r["rover_busy"]["placing"],
                r["rover_waits"]["traffic"],
                r["rover_waits"]["row order"],
                r["rover_waits"]["faults"],
            )
        )
    )
    w("longest laden drive %.0f m" % r["longest_drive_m"])
    w(
        "to the cell a day: %.1f pallets of %d modules, %.0f tubes, %.0f rails (%.1f shuttle loads of %d bays)"
        % (
            r["pallets_per_day"],
            site_inputs.value(inp["site"]["module"], "per_pallet"),
            r["tubes_per_day"],
            r["rails_per_day"],
            r["kits"] / r["days"],
            site_inputs.value(ops, "kit_bays"),
        )
    )
    shares = (
        ("shuttle driver", r["shuttle_share"]),
        ("laydown telehandler", r["loader_share"]),
        ("yard hand at the cell", r["yard_share"]),
    )
    w(
        "people a shift feeding the cell (ours): %d -- %s"
        % (
            sum(max(1, math.ceil(s - 1e-9)) for _, s in shares),
            ", ".join("%s busy %.0f %%" % (n, 100 * s) for n, s in shares),
        )
    )
    w(
        "left to people (library field.md): row-end bays %.1f %% of the modules (each row's first bay joins no "
        "placed neck; published end spans 6.90-8.06 m are not enterable), set by the row-end crew and not counted in "
        "the figure; dipped ground up to 0.4-1.0 %% more (run 312's fleet bound), still counted"
        % (100 * r["row_end_share"])
    )
    out.extend(site_crew.lines(inp, r))
    if r.get("tried"):
        w(
            "move rules tried (working days): "
            + ", ".join(
                "%s %.1f" % (zone_name(n, st), s / (r["hours_a_day"] * 3600))
                for n, st, s in r["tried"]
            )
        )
    return "\n".join(out)


def losses_line(r):
    """Task 408: what the site loses that the cell and the weather do not: post-rain mud days, the award's breaks
    and the first weeks' slower start."""
    if r["break_cover"]:
        brk = (
            "staggered, the attendant and the technician covering each other: each stop %.2f min longer"
            % (r["break_reset_extra_min"])
        )
    else:
        brk = (
            "uncovered (a case): the cell stands through them after its first stop, %.2f %% of the hours"
            % (100 * r["break_lost_share"])
        )
    return (
        "losses (task 408): mud (soil moisture over the rover's threshold, task 467) %.2f %% of the hours worked (%.2f -> %g h a day with the "
        "breaks); the award's breaks %s; the first weeks' slower start %.1f days of the build's %.1f"
        % (
            100 * r["mud_days"],
            r["hours_weather"],
            r["hours_a_day"],
            brk,
            r["ramp_days_lost"],
            r["days"],
        )
    )


def uptime_line(inp, r):
    """The cell's uptime, derived (or given), and the rovers'."""
    if r["uptime_given"]:
        return (
            "uptime: given %.3f for the cell and each rover (--uptime), not derived" % r["uptime"]
        )
    c9 = inp["cell"][9]
    stops_h = 3600.0 * c9["failures_per_bay"] / c9["cycle_s"]
    return (
        "uptime: the cell's %.3f, derived -- stops %.4f / %.4f a bay of 9 / 8 (%.2f an hour at the bay of 9's "
        "cycle) each cleared in %g min (cell_reset_min), and its hardware down %.5f h a working hour "
        "(site/cell_parts.csv, spares on site); each rover's %.2f (rover_uptime, ours)"
        % (
            r["uptime"],
            c9["failures_per_bay"],
            inp["cell"][8]["failures_per_bay"],
            stops_h,
            r["cell_reset_min"],
            r["cell_hardware_q"],
            r["rover_uptime"],
        )
    )


def sweep(inp, out=sys.stdout):
    u_work = None  # the derived cell uptime
    v_env = inp["rover"]["speed_travel"]
    head = "rule    uptime fleet speed  mod/day  MW/day  days  1GW-days sys90 cell-idle rover-idle fleet%% moves%% faults%% deliv%% longest-m limit"
    print(head.replace("%%", "%"), file=out)
    cell_limit = {}
    for rule in RULES:
        for uptime in (u_work, 1.0):
            for fleet in (5, 10, 15, 20):
                for speed in (1.0, 2.0, 3.0):
                    if rule != "best" and uptime == 1.0 and not (fleet == 10 and speed == v_env):
                        continue
                    r = run_case(inp, fleet, speed, uptime, rule)
                    lim = limit(r)
                    print(
                        "%-7s %5.3f %5d %5.1f %8.0f %7.3f %6.1f %8.1f %5d %8.1f %9.1f %6.1f %6.1f %7.1f %6.1f %9.0f %s"
                        % (
                            rule,
                            r["uptime"],
                            fleet,
                            speed,
                            r["modules_per_day"],
                            r["mw_per_day"],
                            r["days"],
                            r["days_1gw"],
                            r["systems_1gw_90d"],
                            100 * r["cell_idle"],
                            100 * r["rover_idle"],
                            100 * r["wait_share"]["fleet"],
                            100 * r["wait_share"]["moves"],
                            100 * r["wait_share"]["faults"],
                            100 * r["wait_share"]["deliveries"],
                            r["longest_drive_m"],
                            lim,
                        ),
                        file=out,
                    )
                    out.flush()
                    if lim == "the cell":
                        key = (rule, r["uptime"], speed)
                        cell_limit[key] = min(cell_limit.get(key, 99), fleet)
    print("", file=out)
    print(
        "the cell becomes the limit (the fleet, moves and deliveries cost it under 2 % of the time) from:",
        file=out,
    )
    for (rule, uptime, speed), fleet in sorted(cell_limit.items()):
        print("  rule %s, uptime %.3f, %.1f m/s: fleet %d" % (rule, uptime, speed, fleet), file=out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--record")
    ap.add_argument("--picture")
    ap.add_argument("--fleet", type=int)
    ap.add_argument("--speed", type=float)
    ap.add_argument(
        "--uptime",
        type=float,
        help="one uptime for the cell and each rover (overrides the derived)",
    )
    ap.add_argument(
        "--reset", type=float, help="minutes to clear a stop of the cell (default cell_reset_min)"
    )
    ap.add_argument(
        "--hours",
        type=float,
        help="hours worked a day after the weather (task 408; default hours_a_day); "
        "the mud days and the breaks are still taken from them",
    )
    ap.add_argument(
        "--breaks",
        choices=("covered", "uncovered"),
        help="the award's breaks staggered and covered (the reference) or uncovered (a case; task 408)",
    )
    ap.add_argument("--rule", default="best")
    ap.add_argument(
        "--in-stop",
        choices=("best", "yes", "no"),
        default="best",
        help="moves' unpowered steps through the daily stop (best: tried both, with --rule best, where the "
        "window allows work outside it: move_in_stop 1; the reference allows none, task 375)",
    )
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--figure", action="store_true")
    ap.add_argument("--site", help="another site file than site/reference_site.json (task 380)")
    ap.add_argument("--window", help="one of the site file's working windows (hours_a_day windows)")
    a = ap.parse_args(argv)
    try:
        inp = site_inputs.read(a.tree, a.site, a.window)
    except site_inputs.InputError as e:
        print("site_run.py: %s" % e, file=sys.stderr)
        return 1
    if a.sweep:
        sweep(inp)
        return 0
    st = {"best": None, "yes": True, "no": False}[a.in_stop]
    over = {}
    if a.hours is not None:
        over["hours_a_day"] = a.hours
    if a.breaks:
        over["break_cover"] = 1 if a.breaks == "covered" else 0
    r = run_case(
        inp,
        a.fleet,
        a.speed,
        a.uptime,
        a.rule,
        a.record,
        in_stop=st,
        reset=a.reset,
        overrides=over or None,
    )
    if r["modules"] != r["site_modules"]:
        print(
            "site_run.py: placed %d modules of the site's %d" % (r["modules"], r["site_modules"]),
            file=sys.stderr,
        )
        return 1
    if a.figure:
        print(
            json.dumps(
                {
                    "modules_per_day": round(r["modules_per_day"], 1),
                    "fleet": r["fleet"],
                    "others_per_day": round(r["others_per_day"], 1),
                    "in_stop": r["in_stop"],
                    "speed": r["speed"],
                    "uptime": round(r["uptime"], 4),
                    "rover_uptime": r["rover_uptime"],
                    "cell_reset_min": r["cell_reset_min"],
                    "hours_a_day": r["hours_a_day"],
                    "rows_per_zone": r["rows_per_zone"],
                    "version": inp["version"],
                    "site_mw": round(r["site_mw"], 1),
                    **(
                        {"site": inp["files"][-2], "window": inp["site"].get("window")}
                        if a.site
                        else {}
                    ),
                },
                sort_keys=True,
            )
        )
        return 0
    print(figures(inp, r))
    if a.record:
        print("record: %s" % a.record)
        if a.picture:
            import site_picture

            opener = gzip.open if a.record.endswith(".gz") else open
            with opener(a.record, "rt", encoding="utf-8") as f:
                text = site_picture.svg(f)
            with open(a.picture, "w", encoding="utf-8") as f:
                f.write(text)
            print("picture: %s" % a.picture)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
