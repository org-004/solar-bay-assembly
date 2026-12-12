#!/usr/bin/env python3
"""site_windows.py: one site's working windows side by side, the same working system in each (task 380).

    python3 site/site_windows.py [--site FILE] [--tree TREE] [--json OUT]
    (default --site site/sites/benban_16_2.json: the second case, Benban plot 16-2, Egypt)

For each working window of the site file (operations.hours_a_day.windows), prints its hours, the weather's
loss a day by cause (table B3 of <site>.weather.md, written by site/weather/era5_site.sh from ERA5 at the
site), the hours worked a day and the modules the working system's rovers place a day there (site_run.py's
model: the fleet, the cell, the reset and the uptimes of the tree; each window's own clock start and move
rule). The windows are run one after another (each run's move rules use up to 6 processes). The last lines
compare each window with the first (the daylight window, the reference's hours): the night lever at one site.
--json writes the cases as JSON too (tools/video/site_film_second.sh writes docs/site-benban/benban_cases.json,
which tools/evolution/pages.py reads for the README; site/site_figures.py --run benban writes it too) with the
commit and a fingerprint of what the cases read (site_figures.site_fingerprint, task 404: the model's code, the
site file and its weather), which site_figures.py --check compares with the tree's. About 70 s.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_inputs  # noqa: E402
import site_run  # noqa: E402
import site_weather  # noqa: E402

DEFAULT = os.path.join("site", "sites", "benban_16_2.json")


def cases(tree, site_file):
    rel = site_inputs.site_rel(tree, site_file)
    path = rel if os.path.isabs(rel) else os.path.join(tree, rel)
    weather = site_weather.site_windows(path[: -len(".json")] + ".weather.md")
    data = site_inputs.site(tree, rel)
    out = []
    for name, w in data["operations"]["hours_a_day"]["windows"].items():
        inp = site_inputs.read(tree, site_file, name)
        r = site_run.run_case(inp)
        if r["modules"] != r["site_modules"]:
            raise RuntimeError(
                "window %s: placed %d modules of the site's %d"
                % (name, r["modules"], r["site_modules"])
            )
        out.append(
            {
                "name": name,
                "label": w["label"],
                "weather": weather[name],
                "hours": r["hours_a_day"],
                "modules_per_day": r["modules_per_day"],
                "days": r["days"],
                "uptime": r["uptime"],
                "fleet": r["fleet"],
                "reset": r["cell_reset_min"],
                "version": inp["version"],
                "commit": inp["commit"],
                "site": data["site"]["name"],
                "label_site": data.get("label", ""),
                "mw": r["site_mw"],
                "moves": r["moves"],
            }
        )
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
        print("site_windows.py: %s" % e, file=sys.stderr)
        return 1
    c0 = cs[0]
    if c0["label_site"]:
        print("A SECOND CASE, NOT THE REFERENCE: %s" % c0["label_site"])
    print(
        "site: %s, %.1f MWdc; at %s: cell %s, fleet %d, reset %g min, the cell's uptime %.3f"
        % (
            c0["site"],
            c0["mw"],
            c0["commit"],
            c0["version"],
            c0["fleet"],
            c0["reset"],
            c0["uptime"],
        )
    )
    print("")
    print(
        "%-9s %-75s %7s %26s %7s %7s %7s %6s"
        % (
            "case",
            "window",
            "open h",
            "lost h a day: heat/gust/rain/thunder",
            "lost",
            "h/day",
            "mod/day",
            "days",
        )
    )
    for c in cs:
        w = c["weather"]
        print(
            "%-9s %-75s %7.2f %10.2f: %s %6.1f%% %7.2f %7.0f %6.1f"
            % (
                c["name"],
                c["label"][:75],
                w["open_h"],
                sum(w["lost_h"].values()),
                "/".join("%.2f" % w["lost_h"][k] for k in ("heat", "gust", "rain", "thunder")),
                100 * w["lost_share"],
                c["hours"],
                c["modules_per_day"],
                c["days"],
            )
        )
    print("")
    for c in cs[1:]:
        print(
            "%s against %s at the same site: %+.0f modules a day (%+.1f %%), %+.2f h worked a day"
            % (
                c["name"],
                c0["name"],
                c["modules_per_day"] - c0["modules_per_day"],
                100 * (c["modules_per_day"] / c0["modules_per_day"] - 1),
                c["hours"] - c0["hours"],
            )
        )
    if a.json:
        import json
        import site_figures

        fp, commit = site_figures.site_fingerprint(os.path.abspath(a.tree), a.site)
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(
                json.dumps(
                    {
                        "site_file": site_inputs.site_rel(a.tree, a.site),
                        "command": "python3 site/site_windows.py",
                        "fingerprint": fp,
                        "commit": commit,
                        "cases": [
                            dict(
                                c,
                                modules_per_day=round(c["modules_per_day"], 1),
                                days=round(c["days"], 1),
                                mw=round(c["mw"], 1),
                                uptime=round(c["uptime"], 4),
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
