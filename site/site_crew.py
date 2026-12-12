"""site_crew.py: the people one working system needs on the site, by trade, and its output per person
(task 347; site/README.md, "The crew").

Reads the crew of site/reference_site.json ('crew') and a run's figures (site_model.run's result or
the record's summary line: working_s, days, hours_a_day, moves, move_h, fleet, rover_modules,
modules). Shift trades are paid every hour of the shift window, the weather's stops included up to the
award's limit (crew 'paid', task 371) and the public holidays averaged into the window (task 375): the working hours of the build times paid_h_a_day / hours_a_day;
the move crew works each move's hours and its prep. Standard library only; no wage or cost.
"""

import math

CASES = ("low", "reference", "high")


def trades(inp):
    return inp["site"]["crew"]["trades"]


def people(t, case="reference", fleet=10):
    """A trade's people a shift (a move for the move crew) in a case, at a fleet."""
    n = t["people"] if case == "reference" else t[case]
    if t["scales_with"] == "fleet":
        n *= int(math.ceil(fleet / float(t["rovers_each"])))
    return n


def paid(inp, hours_a_day, hours_weather=None):
    """Hours a shift position is paid a working day: the hours worked, the weather's stop (the window
    less the public holidays averaged in and the reference hours worked) paid up to the award's limit
    (crew 'paid'), and the public holidays averaged in (paid, not worked; task 375):
    {stop_h, stop_paid_h, holiday_h, limit_h_a_day, lost_h_per_period, paid_h_a_day}."""
    h = inp["site"]["operations"]["hours_a_day"]
    w = h["window_h"]
    hol = (
        w * h.get("public_holidays_a_year", 0) / 365.25
        if h["windows"]["reference"]["holidays_off"]
        else 0.0
    )
    stop = max(0.0, w - hol - h["value"])
    a = inp["site"]["crew"]["paid"]
    limit = w * a["limit_h_per_period"] / a["ordinary_h_per_period"]
    stop_paid = min(stop, limit)
    # task 408: the hours the weather leaves but the mud days (and, uncovered, the breaks) take are paid: the crew is
    # rostered and on site (ours)
    mud = max(0.0, (hours_a_day if hours_weather is None else hours_weather) - hours_a_day)
    return {
        "window_h": w,
        "stop_h": stop,
        "stop_paid_h": stop_paid,
        "holiday_h": hol,
        "limit_h_a_day": limit,
        "mud_h": mud,
        "lost_h_per_period": a["ordinary_h_per_period"] * stop / w,
        "paid_h_a_day": hours_a_day + mud + stop_paid + hol,
    }


def crew(inp, r, case="reference"):
    """{rows: [(trade, id, part, scales_with, people, person-hours over the build)], shift: {system, others,
    site}, person_hours: {system, others, site} over the build, per_day: the same a day, mph: modules a
    person-hour {system: rover-set over the system's crew, site: all the site's modules over everyone}}."""
    pay = paid(inp, r["hours_a_day"], r.get("hours_weather"))
    paid_h = (
        r["days"] * pay["paid_h_a_day"]
    )  # every day of the build, the ramp's included (task 408)
    rows = []
    shift = {"system": 0, "others": 0}
    ph = {"system": 0.0, "others": 0.0}
    for t in trades(inp):
        n = people(t, case, r["fleet"])
        if t["scales_with"] == "move":
            h = r["moves"] * (n * r["move_h"] + (t.get("prep_person_hours", 0.0) if n else 0.0))
        else:
            h = n * paid_h
            shift[t["part"]] += n
        ph[t["part"]] += h
        rows.append((t["trade"], t["id"], t["part"], t["scales_with"], n, h))
    shift["site"] = shift["system"] + shift["others"]
    ph["site"] = ph["system"] + ph["others"]
    per_day = {k: v / r["days"] for k, v in ph.items()}
    mph = {
        "system": r["rover_modules"] / ph["system"] if ph["system"] else 0.0,
        "site": r["modules"] / ph["site"] if ph["site"] else 0.0,
    }
    return {
        "case": case,
        "pay": pay,
        "rows": rows,
        "shift": shift,
        "person_hours": ph,
        "per_day": per_day,
        "mph": mph,
    }


def bar_line(inp):
    b = inp["site"]["crew"]["bar"]
    return (
        "the published bar (claimed, run 335's study, S13): by hand %g-%g modules a person-hour; robot-assisted "
        "crews %g (Maximo) and %g (Luminous); Gritt claims %g-%g panels a person a day (3,000-4,000 for an "
        "8-person crew; hours not published)"
        % (
            b["by_hand"][0],
            b["by_hand"][1],
            b["maximo"],
            b["luminous"],
            b["gritt_a_person_a_day"][0],
            b["gritt_a_person_a_day"][1],
        )
    )


def lines(inp, r):
    """The lines site_run.py prints (none for a site file without a crew, task 380)."""
    if "crew" not in inp["site"]:
        return [
            "people: this site file carries no crew (the reference's crew and pay are Australian; task 380)"
        ]
    c = crew(inp, r)
    out = []
    w = out.append
    shift_rows = [x for x in c["rows"] if x[3] != "move"]
    move_rows = [x for x in c["rows"] if x[3] == "move"]
    w(
        "people a shift (reference_site.json 'crew', every number ours): %d -- the system's %d (%s), others' %d (%s); "
        "a move: %s"
        % (
            c["shift"]["site"],
            c["shift"]["system"],
            ", ".join(
                "%s %d" % (x[1].replace("_", " "), x[4]) for x in shift_rows if x[2] == "system"
            ),
            c["shift"]["others"],
            ", ".join(
                "%s %d" % (x[1].replace("_", " "), x[4]) for x in shift_rows if x[2] == "others"
            ),
            ", ".join(
                "%s %d (%d moves of %.2f h)"
                % (x[1].replace("_", " "), x[4], r["moves"], r["move_h"])
                for x in move_rows
            ),
        )
    )
    p = c["pay"]
    a = inp["site"]["crew"]["paid"]
    w(
        "paid hours a day (crew 'paid'): %.2f -- %g h worked, %.2f h of mud (paid, not worked), %.2f of the "
        "weather's %.2f h stop (%s: up to %g h in %g "
        "ordinary hours, %.2f h a day of the %g h window; the stop takes %.1f h of them) and %.2f h of public holidays "
        "averaged in (paid, not worked)"
        % (
            p["paid_h_a_day"],
            r["hours_a_day"],
            p.get("mud_h", 0.0),
            p["stop_paid_h"],
            p["stop_h"],
            a["clause"],
            a["limit_h_per_period"],
            a["ordinary_h_per_period"],
            p["limit_h_a_day"],
            p["window_h"],
            p["lost_h_per_period"],
            p["holiday_h"],
        )
    )
    w(
        "person-hours a day (paid): the system's %.1f, the site's %.1f (%d and %d people a shift over %.2f paid h a day; "
        "the move crew %.0f person-hours over the build's %.1f days)"
        % (
            c["per_day"]["system"],
            c["per_day"]["site"],
            c["shift"]["system"],
            c["shift"]["site"],
            p["paid_h_a_day"],
            sum(x[5] for x in move_rows),
            r["days"],
        )
    )
    w(
        "modules a person-hour (simulated): the system's own work %.1f (%.0f rover-set modules a day over %.1f "
        "paid person-hours); everything the site gets from the system %.1f (%.0f modules a day, rover-set and the row-end "
        "crew's, over %.1f)"
        % (
            c["mph"]["system"],
            r["rover_modules"] / r["days"],
            c["per_day"]["system"],
            c["mph"]["site"],
            r["modules"] / r["days"],
            c["per_day"]["site"],
        )
    )
    cs = [crew(inp, r, k) for k in CASES]
    w(
        "crew cases low / reference / high (each trade's in reference_site.json): people a shift, the system's %s, the "
        "site's %s; modules a person-hour (simulated), the system's %s, the site's %s"
        % (
            " / ".join("%d" % x["shift"]["system"] for x in cs),
            " / ".join("%d" % x["shift"]["site"] for x in cs),
            " / ".join("%.1f" % x["mph"]["system"] for x in cs),
            " / ".join("%.1f" % x["mph"]["site"] for x in cs),
        )
    )
    w(bar_line(inp))
    return out
