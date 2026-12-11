#!/usr/bin/env python3
r"""site.py: the site program's KPI at a commit (kpi/README.md).

    python3 kpi/site.py [--kpi modules_per_day] [--site FILE [--window NAME]] TREE

modules_per_day (P0): modules placed a day by one working system (the cell and a fleet of 10
rovers) building the whole reference site, averaged over the build, counting only the modules
its rovers place (every bay since task 525, each row built out from its drive; a placement the rover fails
is finished by a person and counted. From task 339 to 525 each row's first bay, set by a row-end crew, was
left out), in the
reference case: the fleet of 10, the rover envelope's field speed, the cell's reset time (its
uptime derived from it since task 361), the rovers' uptime and the hours a day of TREE's
site/reference_site.json, the cell moved by the best rule (plain or timed
to the daily stop). Simulated at TREE by TREE's own site model (`python3 site/site_run.py
--figure --tree TREE`, standard library, about 40 s on 6 cores), which reads the chosen rover-cell
version's scores, the field-placement sweep record and the rover envelope at TREE. Prints one
line {"kpi", "series": "reference", "value", "note"}.
--site FILE (task 380): the same at another site file of TREE (e.g. site/sites/benban_16_2.json), in its
default window or --window NAME; the series is then "second case: <file>, <window>", never "reference".
Task 491: the reference's note ends with the layout's extra land against Bomen as built (site/site_land.py at TREE,
"+11.8 ha land"), so that a change of layout shows in the series; left out where TREE has no such command.
Nothing is printed when TREE has no site model (before task 333). Exit 0 also then; 1 when
the model fails.
"""

import argparse
import json
import os
import re
import subprocess
import sys

KPIS = ("modules_per_day",)
MODEL = os.path.join("site", "site_run.py")
LAND = os.path.join("site", "site_land.py")                        # task 482
BOMEN = os.path.join("docs", "site-layout", "bomen_as_built.json")   # what site_land.py measures against


def lines(tree, site=None, window=None):
    model = os.path.join(tree, MODEL)
    if not os.path.isfile(model):
        return []
    extra = (["--site", site] if site else []) + (["--window", window] if window else [])
    out = subprocess.run([sys.executable, "-B", model, "--figure", "--tree", tree] + extra,
                         stdout=subprocess.PIPE, check=True, text=True).stdout
    got = json.loads(out.strip().splitlines()[-1])
    note = "%s, fleet %d, %.1f m/s, uptime %.2f, %g h a day, %.1f MW" % (
        got["version"], got["fleet"], got["speed"], got["uptime"], got["hours_a_day"], got["site_mw"])
    if site:
        return [("modules_per_day", "second case: %s, %s" % (os.path.basename(got["site"]), got["window"]),
                 got["modules_per_day"], note)]
    extra = extra_land(tree)
    if extra is not None:
        note += ", +%s ha land" % extra
    return [("modules_per_day", "reference", got["modules_per_day"], note)]


def extra_land(tree):
    """Task 491: the reference layout's extra land against Bomen as built (ha, as TREE's site/site_land.py prints
    it), so that a change of layout shows in the series; None at a tree without it (before task 482)."""
    land = os.path.join(tree, LAND)
    if not (os.path.isfile(land) and os.path.isfile(os.path.join(tree, BOMEN))):
        return None
    out = subprocess.run([sys.executable, "-B", land, "--tree", tree], stdout=subprocess.PIPE, check=True,
                         text=True).stdout
    m = re.search(r"^reference: .*?extra land ([0-9.]+) ha", out, re.M)
    return m.group(1) if m else None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("--site", help="another site file of TREE (task 380): a second case, not the reference")
    ap.add_argument("--window", help="one of that site file's working windows")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    try:
        got = lines(os.path.abspath(a.tree), a.site, a.window)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print("site.py: %s" % e, file=sys.stderr)
        return 1
    for kpi, series, val, note in got:
        print(json.dumps({"kpi": kpi, "series": series, "value": val, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
