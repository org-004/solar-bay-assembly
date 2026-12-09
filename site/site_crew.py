"""site_crew.py: the people one working system needs on the site, by trade, and its output per person
(task 347; site/README.md, "The crew").

Reads the crew of site/reference_site.json ('crew') and a run's figures (site_model.run's result or
the record's summary line: working_s, days, hours_a_day, moves, move_h, fleet, rover_modules,
modules). Shift trades work every working hour of the build; the move crew works each move's hours
and its prep. Standard library only; no wage or cost.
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


def crew(inp, r, case="reference"):
    """{rows: [(trade, id, part, scales_with, people, person-hours over the build)], shift: {system, others,
    site}, person_hours: {system, others, site} over the build, per_day: the same a day, mph: modules a
    person-hour {system: rover-set over the system's crew, site: all the site's modules over everyone}}."""
    work_h = r["working_s"] / 3600.0
    rows = []
    shift = {"system": 0, "others": 0}
    ph = {"system": 0.0, "others": 0.0}
    for t in trades(inp):
        n = people(t, case, r["fleet"])
        if t["scales_with"] == "move":
            h = r["moves"] * (n * r["move_h"] + (t.get("prep_person_hours", 0.0) if n else 0.0))
        else:
            h = n * work_h
            shift[t["part"]] += n
        ph[t["part"]] += h
        rows.append((t["trade"], t["id"], t["part"], t["scales_with"], n, h))
    shift["site"] = shift["system"] + shift["others"]
    ph["site"] = ph["system"] + ph["others"]
    per_day = {k: v / r["days"] for k, v in ph.items()}
    mph = {"system": r["rover_modules"] / ph["system"] if ph["system"] else 0.0,
           "site": r["modules"] / ph["site"] if ph["site"] else 0.0}
    return {"case": case, "rows": rows, "shift": shift, "person_hours": ph, "per_day": per_day, "mph": mph}


def bar_line(inp):
    b = inp["site"]["crew"]["bar"]
    return ("the published bar (claimed, run 335's study, S13): by hand %g-%g modules a person-hour; robot-assisted "
            "crews %g (Maximo) and %g (Luminous); Gritt claims %g-%g panels a person a day (3,000-4,000 for an "
            "8-person crew; hours not published)" % (
                b["by_hand"][0], b["by_hand"][1], b["maximo"], b["luminous"], b["gritt_a_person_a_day"][0],
                b["gritt_a_person_a_day"][1]))


def lines(inp, r):
    """The lines site_run.py prints."""
    c = crew(inp, r)
    out = []
    w = out.append
    shift_rows = [x for x in c["rows"] if x[3] != "move"]
    move_rows = [x for x in c["rows"] if x[3] == "move"]
    w("people a shift (reference_site.json 'crew', every number ours): %d -- the system's %d (%s), others' %d (%s); "
      "a move: %s" % (
          c["shift"]["site"], c["shift"]["system"],
          ", ".join("%s %d" % (x[1].replace("_", " "), x[4]) for x in shift_rows if x[2] == "system"),
          c["shift"]["others"], ", ".join("%s %d" % (x[1].replace("_", " "), x[4]) for x in shift_rows if x[2] == "others"),
          ", ".join("%s %d (%d moves of %.2f h)" % (x[1].replace("_", " "), x[4], r["moves"], r["move_h"]) for x in move_rows)))
    w("person-hours a day: the system's %.1f, the site's %.1f (%d and %d people a shift over %.0f h a day; the move "
      "crew %.0f person-hours over the build's %.1f days)" % (
          c["per_day"]["system"], c["per_day"]["site"], c["shift"]["system"], c["shift"]["site"], r["hours_a_day"],
          sum(x[5] for x in move_rows), r["days"]))
    w("modules a person-hour (simulated): the system's own work %.1f (%.0f rover-set modules a day over %.1f "
      "person-hours); everything the site gets from the system %.1f (%.0f modules a day, rover-set and the row-end "
      "crew's, over %.1f)" % (
          c["mph"]["system"], r["rover_modules"] / r["days"], c["per_day"]["system"], c["mph"]["site"],
          r["modules"] / r["days"], c["per_day"]["site"]))
    cs = [crew(inp, r, k) for k in CASES]
    w("crew cases low / reference / high (each trade's in reference_site.json): people a shift, the system's %s, the "
      "site's %s; modules a person-hour (simulated), the system's %s, the site's %s" % (
          " / ".join("%d" % x["shift"]["system"] for x in cs), " / ".join("%d" % x["shift"]["site"] for x in cs),
          " / ".join("%.1f" % x["mph"]["system"] for x in cs), " / ".join("%.1f" % x["mph"]["site"] for x in cs)))
    w(bar_line(inp))
    return out
