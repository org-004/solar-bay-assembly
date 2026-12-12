#!/usr/bin/env python3
"""site_case.py: a second site's case with its mud and the mud's edges, each working window (task 472).

    python3 site/site_case.py [--site FILE] [--tree TREE] [--json OUT]
    (default --site site/sites/fifth_standard.json: the US case, Fifth Standard Solar, California)

For each working window of the site file (operations.hours_a_day.windows) prints the window, its hours a calendar
day, the weather's loss (table B3 of <site>.weather.md, written by site/weather/era5_site.sh from ERA5 at the site),
the hours worked after the weather, the mud's share of them at the threshold and at its low and high edges (table
B5: ERA5-Land soil moisture over the threshold of the site's own topsoil, the reference's method, tasks 467, 469),
the hours worked a day after the mud, and the modules the working system's rovers place a day and the days the site
takes at each (site_run.py's model: the fleet, the cell, the reset and the uptimes of the tree; each window's own
clock start and move rule; the window's own mud share, where site_run.py --site applies the default window's).
The runs go one after another (each run's move rules use up to 6 processes); about 4 min for the US case's two
windows. --json writes the cases as JSON (site/site_figures.py --run us writes docs/site-us/fifth_standard_cases.json,
from which it writes the US section of site/README.md) with the commit and a fingerprint of what the cases read
(site_figures.site_fingerprint: the model's code with this file, the site file and its weather), which
site_figures.py --check compares with the tree's (as the Benban cases, task 404).
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_inputs  # noqa: E402
import site_run  # noqa: E402
import site_weather  # noqa: E402

DEFAULT = os.path.join("site", "sites", "fifth_standard.json")
RULES = ("mid", "low", "high")


def mud_table(md_path):
    """Table B5 of a site's weather: {window: {rule: (share of the hours worked lost to mud, threshold m3/m3)}}."""
    text = open(md_path).read()
    if "## B5 " not in text:
        raise ValueError(
            "%s: no table B5 (the site file needs a soil block; site/weather/era5_site.sh)"
            % md_path
        )
    out = {}
    for r in text[text.index("## B5 ") :].splitlines():
        c = [x.strip().strip("*") for x in r.strip().strip("|").split("|")]
        if not r.startswith("| ") or len(c) != 8 or c[0] == "Window" or c[0].startswith("---"):
            continue
        out.setdefault(c[0], {})[c[1].split(":")[0]] = (
            float(c[5].rstrip(" %")) / 100.0,
            float(c[1].split("over ")[1].split()[0]),
        )
    return out


def cases(tree, site_file):
    rel = site_inputs.site_rel(tree, site_file)
    path = rel if os.path.isabs(rel) else os.path.join(tree, rel)
    weather = site_weather.site_windows(path[: -len(".json")] + ".weather.md")
    mud = mud_table(path[: -len(".json")] + ".weather.md")
    data = site_inputs.site(tree, rel)
    out = []
    for name in data["operations"]["hours_a_day"]["windows"]:
        inp = site_inputs.read(tree, site_file, name)
        c = {
            "name": name,
            "label": weather[name]["label"],
            "weather": weather[name],
            "commit": inp["commit"],
            "version": inp["version"],
            "site": data["site"]["name"],
            "label_site": data.get("label", ""),
            "mud": {},
            "threshold": {},
            "hours": {},
            "modules_per_day": {},
            "days": {},
        }
        for rule in RULES:
            share, thr = mud[name][rule]
            r = site_run.run_case(inp, overrides={"mud_days": share})
            if r["modules"] != r["site_modules"]:
                raise RuntimeError(
                    "window %s, mud %s: placed %d modules of the site's %d"
                    % (name, rule, r["modules"], r["site_modules"])
                )
            c["mud"][rule], c["threshold"][rule] = share, thr
            c["hours"][rule], c["modules_per_day"][rule], c["days"][rule] = (
                r["hours_a_day"],
                r["modules_per_day"],
                r["days"],
            )
            if rule == "mid":
                c.update(
                    hours_weather=r["hours_weather"],
                    uptime=r["uptime"],
                    fleet=r["fleet"],
                    reset=r["cell_reset_min"],
                    mw=r["site_mw"],
                    modules=r["site_modules"],
                    moves=r["moves"],
                    others_per_day=r["others_per_day"],
                )
        out.append(c)
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--site", default=DEFAULT)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    try:
        cs = cases(a.tree, a.site)
    except (site_inputs.InputError, ValueError, KeyError, RuntimeError) as e:
        print("site_case.py: %s" % e, file=sys.stderr)
        return 1
    c0 = cs[0]
    if c0["label_site"]:
        print("A SECOND CASE, NOT THE REFERENCE: %s" % c0["label_site"])
    print(
        "site: %s; %d modules, %.1f MWdc; at %s: cell %s, fleet %d, reset %g min, the cell's uptime %.3f"
        % (
            c0["site"],
            c0["modules"],
            c0["mw"],
            c0["commit"],
            c0["version"],
            c0["fleet"],
            c0["reset"],
            c0["uptime"],
        )
    )
    print(
        "mud: an hour is lost when ERA5-Land's 0-7 cm soil moisture is over %.3f m3/m3 (low loss %.3f, high loss %.3f; "
        "table B5)" % (c0["threshold"]["mid"], c0["threshold"]["low"], c0["threshold"]["high"])
    )
    for c in cs:
        w = c["weather"]
        print("")
        print("case %s: %s" % (c["name"], c["label"]))
        print("  window: %g h a week, %.2f h a calendar day" % (w["week_h"], w["open_h"]))
        print(
            "  weather: %.2f h a day lost (heat %.2f / gust %.2f / rain %.2f / thunder %.2f), %.2f %% of the window: "
            "%.2f h a day after the weather"
            % (
                sum(w["lost_h"].values()),
                w["lost_h"]["heat"],
                w["lost_h"]["gust"],
                w["lost_h"]["rain"],
                w["lost_h"]["thunder"],
                100 * w["lost_share"],
                c["hours_weather"],
            )
        )
        print(
            "  mud: %.2f %% of the hours worked (low %.2f %%, high %.2f %%)"
            % tuple(100 * c["mud"][k] for k in RULES)
        )
        print(
            "  hours worked a day: %.2f (low-loss %.2f, high-loss %.2f)"
            % tuple(c["hours"][k] for k in RULES)
        )
        print(
            "  modules a day (the rovers'): %.0f (%.0f-%.0f at the mud's edges)"
            % (
                c["modules_per_day"]["mid"],
                c["modules_per_day"]["high"],
                c["modules_per_day"]["low"],
            )
        )
        print(
            "  site days: %.1f (%.1f-%.1f)"
            % (c["days"]["mid"], c["days"]["low"], c["days"]["high"])
        )
    if a.json:
        import json
        import site_figures

        fp, commit = site_figures.site_fingerprint(
            os.path.abspath(a.tree), a.site, code=site_figures.CASE_CODE
        )
        r1 = lambda d, n: {k: round(v, n) for k, v in d.items()}
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(
                json.dumps(
                    {
                        "site_file": site_inputs.site_rel(a.tree, a.site),
                        "command": "python3 site/site_case.py",
                        "fingerprint": fp,
                        "commit": commit,
                        "cases": [
                            dict(
                                c,
                                modules_per_day=r1(c["modules_per_day"], 1),
                                days=r1(c["days"], 1),
                                mud=r1(c["mud"], 4),
                                mw=round(c["mw"], 1),
                                uptime=round(c["uptime"], 4),
                                others_per_day=round(c["others_per_day"], 1),
                            )
                            for c in cs
                        ],
                    },
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
