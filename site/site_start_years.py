#!/usr/bin/env python3
"""site_start_years.py (task 478): the days to build the site from the 1st of each month in each weather year.

    python3 site/site_start_years.py [--tree TREE] [--site FILE] [--json OUT] [--svg OUT]

The site model keeps the year's average hours (the KPI's definition); the start month is a view of the weather
record, as site_sensitivity.py --weather's start-month line is (task 358): the reference case's working hours (its
days at the year's hours a day, the model's run at the proposed limits) banked from the start as the weather, the
mud and the public holidays allow. That line banks the years' mean (weather/start_month.csv); this one banks each
start year's own hours (weather/day_hours.csv, each calendar day's hours worked, written by weather/weather.sh):
for each month and each start year 2015-2023, the calendar days until the bank reaches the hours (the finishing day
counted, as table A3's years), and from the nine years the median, the shortest and the longest.

Task 481: the award's breaks are counted here as the model counts them. The day file's hours are window hours the
weather and the mud leave, a break's minutes among them; the model's hours a day are the same (break_cover 1, the
reference: staggered and covered breaks take no hour, they lengthen the cell's stops, so their cost is in the
modules a day and so in the days and the hours banked; site_model.params). The record's year average, AVG_YEARS'
hours over their calendar days, is printed and written beside the model's hours a day (bank_h_a_day, and
bank_days: the days the year-average bank takes to the need); //site:site_test holds both day files' year average
to the model's hours a day within 1 %, so a model that took breaks out of its hours would fail until the day files
did too.

--json writes the figures with the commit and a fingerprint of what they read (site_figures.fingerprint: the
model's inputs and code with this file and day_hours.csv), which site_figures.py --check compares with the tree's;
--svg draws them (the median a point, the years' range a bar, the year average a line), titled a simulation at
its commit. site/site_figures.py --run start writes both into docs/site-figures/ and the README's section from
them; the publish job reruns it on main when the fingerprint moves. About 20 s (one run of the model).

--site FILE (a labelled second case with a soil block; site_figures.py --run us-start for the US case): the same at
that site in its default window, the model's run as site_case.py's at the mud's mid threshold (table B5), each
day's hours from <site>.day_hours.csv (written by site/weather/era5_site.sh beside <site>.weather.md); its
fingerprint is site_figures.site_fingerprint's with this file and the day file. About 40 s.
"""

import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_inputs  # noqa: E402
import site_run  # noqa: E402
import site_weather  # noqa: E402

DAY_HOURS = os.path.join("site", "weather", "day_hours.csv")
CODE = (
    "site/site_start_years.py",
    "site/weather/day_hours.csv",
)  # what the fingerprint adds to the model's
YEARS = range(
    2015, 2024
)  # table A3's start years: the record (2015-2024) holds the slowest 2023 start's end
AVG_YEARS = range(
    2015, 2025
)  # task 481: the years the model's hours a day average (reference_site.json, 2015-2024)
PLAN_YEAR = 2027  # the finish dates are for a start in this year (the median year's days)
MONTHS = site_weather.MONTHS


def day_hours(path):
    out = {}
    with open(path) as f:
        for line in f.read().split()[1:]:
            d, h = line.split(",")
            out[datetime.date.fromisoformat(d)] = float(h)
    return out


def days_to_bank(bank, start, need):
    """Calendar days from start (counted) to the day the bank reaches need; None if the record ends first."""
    acc, n, d = 0.0, 0, start
    while acc < need and d in bank:
        acc += bank[d]
        n += 1
        d += datetime.timedelta(days=1)
    return n if acc >= need else None


def year_average(bank, years=AVG_YEARS):
    """Task 481: hours banked a calendar day over the whole years given (the model's hours a day are the same
    average: the window's hours a calendar day, public holidays off, less the weather and the mud)."""
    days = [d for d in bank if d.year in years]
    if len(days) != sum((datetime.date(y + 1, 1, 1) - datetime.date(y, 1, 1)).days for y in years):
        raise ValueError("day file: the years %d-%d are not whole" % (years[0], years[-1]))
    return sum(bank[d] for d in days) / len(days)


def site_day_hours(tree, site_file):
    """A second site's day file, relative to the tree: <site>.day_hours.csv beside the site file."""
    rel = site_inputs.site_rel(tree, site_file)
    return rel[: -len(".json")] + ".day_hours.csv"


def figures(tree, site_file=None):
    if site_file is None:
        inp = site_inputs.read(tree)
        h = inp["site"]["operations"]["hours_a_day"]
        sets = site_weather.hours_a_day(tree, h["window_h"])
        r = site_run.run_case(
            inp, overrides={"hours_a_day": sets["proposed"]}
        )  # site_sensitivity.py --weather's
        day_file = DAY_HOURS
    else:
        import site_case

        rel = site_inputs.site_rel(tree, site_file)
        path = rel if os.path.isabs(rel) else os.path.join(tree, rel)
        window = site_inputs.site(tree, rel)["operations"]["hours_a_day"]["default_window"]
        inp = site_inputs.read(tree, site_file, window)
        share = site_case.mud_table(path[: -len(".json")] + ".weather.md")[window]["mid"][0]
        r = site_run.run_case(inp, overrides={"mud_days": share})  # site_case.py's, at the mid rule
        day_file = site_day_hours(tree, site_file)
    need = r["days"] * r["hours_a_day"]
    bank = day_hours(day_file if os.path.isabs(day_file) else os.path.join(tree, day_file))
    avg = year_average(bank)
    mean_bank = site_weather.calendar_days(tree, need) if site_file is None else None
    months = []
    for i, mo in enumerate(MONTHS):
        years = {y: days_to_bank(bank, datetime.date(y, i + 1, 1), need) for y in YEARS}
        if any(v is None for v in years.values()):
            raise ValueError(
                "day_hours.csv: a %s start does not bank %.0f h by the record's end: %s"
                % (mo, need, years)
            )
        order = sorted(YEARS, key=lambda y: (years[y], y))
        med = order[len(order) // 2]
        finish = datetime.date(PLAN_YEAR, i + 1, 1) + datetime.timedelta(days=years[med] - 1)
        months.append(
            {
                "month": mo,
                "years": {str(y): years[y] for y in YEARS},
                "median": years[med],
                "shortest": [years[order[0]], order[0]],
                "longest": [years[order[-1]], order[-1]],
                "mean_bank": round(mean_bank[mo], 1) if mean_bank else None,
                "finish": finish.isoformat(),
            }
        )
    site = inp["site"]["site"]
    return {
        "site": site["name"],
        "label": inp["site"].get("label", ""),
        "day_file": day_file,
        "mud": round(r["mud_days"], 4),
        "modules": r["site_modules"],
        "mw": round(r["site_mw"], 1),
        "version": inp["version"],
        "modules_per_day": round(r["modules_per_day"], 1),
        "days": round(r["days"], 1),
        "hours_a_day": r["hours_a_day"],
        "need_h": round(need, 1),
        "bank_h_a_day": round(avg, 3),
        "bank_days": round(need / avg, 1),
        "bank_years": [AVG_YEARS[0], AVG_YEARS[-1]],
        "years": [YEARS[0], YEARS[-1]],
        "plan_year": PLAN_YEAR,
        "months": months,
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(d, label=None):
    """The figure: start month across, days to build up; each month's years as a bar (shortest to longest, the
    years named at the ends), the median year a point, the model's year average a dashed line."""
    W, H = 800, 500
    x0, x1, y0, y1 = 70, 780, 156, 440  # the plot's box
    ms = d["months"]
    lo = min(m["shortest"][0] for m in ms + [{"shortest": [d["days"]]}])
    hi = max(m["longest"][0] for m in ms + [{"longest": [d["days"]]}])
    vmin, vmax = 50 * int(lo // 50), 50 * (int(hi // 50) + 1)
    if vmax - hi < 20:
        vmax += 50
    Y = lambda v: y1 - (v - vmin) * (y1 - y0) / float(vmax - vmin)
    step = (x1 - x0) / 12.0
    X = lambda i: x0 + step * (i + 0.5)
    t = []
    a = t.append
    a(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'font-family="DejaVu Sans, Arial, Helvetica, sans-serif">' % (W, H, W, H)
    )
    a('<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H))
    title = label or (
        "SIMULATED: days to build the reference site by the month it starts"
        if not d.get("label")
        else "SIMULATED, A SECOND CASE (not the reference): days to build by start month"
    )
    a('<text x="20" y="28" font-size="17" font-weight="bold" fill="#111">%s</text>' % esc(title))
    name = d["site"].split(",")[0]
    sub = [
        "%s: %s modules, %.1f MWdc."
        % (
            ("A site laid out like %s, by daylight within its permit" % name)
            if d.get("label")
            else name + " rebuilt",
            "{:,}".format(d["modules"]),
            d["mw"],
        ),
        "Site model at commit %s (cell %s): %s modules a day; %.1f days at the year's average %.2f h a day."
        % (
            d["commit"],
            d["version"],
            "{:,}".format(int(round(d["modules_per_day"]))),
            d["days"],
            d["hours_a_day"],
        ),
        "Each start banks those %s working hours as that year's weather, mud and public holidays allow"
        % ("{:,}".format(int(round(d["need_h"])))),
        "(ERA5 at the site, starts %d-%d). A simulation, not a record of a build."
        % tuple(d["years"]),
    ]
    for k, line in enumerate(sub):
        a('<text x="20" y="%d" font-size="12" fill="#333">%s</text>' % (50 + 16 * k, esc(line)))
    # legend
    ly = 124
    a('<rect x="22" y="%d" width="12" height="16" fill="#9ecae1" stroke="#4a90c2"/>' % (ly - 12))
    a(
        '<text x="40" y="%d" font-size="12" fill="#333">the %d weather years, shortest to longest</text>'
        % (ly, d["years"][1] - d["years"][0] + 1)
    )
    a('<circle cx="330" cy="%d" r="5" fill="#08306b"/>' % (ly - 4))
    a('<text x="340" y="%d" font-size="12" fill="#333">median year</text>' % ly)
    a(
        '<line x1="450" y1="%d" x2="478" y2="%d" stroke="#d95f02" stroke-width="2" stroke-dasharray="6,4"/>'
        % (ly - 4, ly - 4)
    )
    a(
        '<text x="484" y="%d" font-size="12" fill="#333">the model\'s year average, %.1f days</text>'
        % (ly, d["days"])
    )
    # grid and axes
    for v in range(vmin, vmax + 1, 50):
        a('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e3e3e3"/>' % (x0, Y(v), x1, Y(v)))
        a(
            '<text x="%d" y="%.1f" font-size="11" fill="#555" text-anchor="end">%d</text>'
            % (x0 - 6, Y(v) + 4, v)
        )
    a('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#888"/>' % (x0, y1, x1, y1))
    a(
        '<text x="18" y="%.1f" font-size="12" fill="#333" transform="rotate(-90 18 %.1f)" text-anchor="middle">'
        "calendar days to build the site</text>" % ((y0 + y1) / 2.0, (y0 + y1) / 2.0)
    )
    ya = Y(d["days"])
    a(
        '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#d95f02" stroke-width="2" stroke-dasharray="6,4"/>'
        % (x0, ya, x1, ya)
    )
    for i, m in enumerate(ms):
        x = X(i)
        s, l = m["shortest"], m["longest"]
        a(
            '<rect x="%.1f" y="%.1f" width="16" height="%.1f" fill="#9ecae1" stroke="#4a90c2"/>'
            % (x - 8, Y(l[0]), max(1.0, Y(s[0]) - Y(l[0])))
        )
        a(
            '<text x="%.1f" y="%.1f" font-size="10" fill="#555" text-anchor="middle">%d</text>'
            % (x, Y(l[0]) - 4, l[1])
        )
        a(
            '<text x="%.1f" y="%.1f" font-size="10" fill="#555" text-anchor="middle">%d</text>'
            % (x, Y(s[0]) + 12, s[1])
        )
        a('<circle cx="%.1f" cy="%.1f" r="5" fill="#08306b"/>' % (x, Y(m["median"])))
        a(
            '<text x="%.1f" y="%.1f" font-size="10" fill="#08306b">%d</text>'
            % (x + 9, Y(m["median"]) + 4, m["median"])
        )
        a(
            '<text x="%.1f" y="%d" font-size="12" fill="#333" text-anchor="middle">%s</text>'
            % (x, y1 + 18, m["month"])
        )
    a(
        '<text x="%.1f" y="%d" font-size="12" fill="#333" text-anchor="middle">starting on the 1st of the month</text>'
        % ((x0 + x1) / 2.0, y1 + 38)
    )
    a(
        '<text x="%d" y="%d" font-size="10" fill="#777" text-anchor="end">%s</text>'
        % (
            W - 12,
            H - 8,
            esc(
                "written by %s at %s, fingerprint %s"
                % (d["command"], d["commit"], d["fingerprint"])
            ),
        )
    )
    a("</svg>")
    return "\n".join(t) + "\n"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--site", help="a labelled second case (its default window)")
    ap.add_argument("--json")
    ap.add_argument("--svg")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    try:
        d = figures(tree, a.site)
    except (site_inputs.InputError, ValueError, KeyError) as e:
        print("site_start_years.py: %s" % e, file=sys.stderr)
        return 1
    import site_figures

    if a.site is None:
        d["fingerprint"], d["commit"] = site_figures.fingerprint(tree, CODE)
        d["command"] = "python3 site/site_start_years.py"
    else:
        d["site_file"] = site_inputs.site_rel(tree, a.site)
        d["fingerprint"], d["commit"] = site_figures.site_fingerprint(
            tree, a.site, code=site_figures.start_code(tree, a.site)
        )
        d["command"] = "python3 site/site_start_years.py --site %s" % d["site_file"]
    print(
        "start years (%s; %.0f working hours, %.1f days at the year's %.2f h; starts %d-%d): month median shortest "
        "longest finish-of-median-%d"
        % (
            d["site"],
            d["need_h"],
            d["days"],
            d["hours_a_day"],
            d["years"][0],
            d["years"][1],
            d["plan_year"],
        )
    )
    print(
        "year average banked (%d-%d): %.3f h a calendar day, the model's %.2f h: %.1f days to the need, the model's %.1f "
        "(%+.2f %%)"
        % (
            d["bank_years"][0],
            d["bank_years"][1],
            d["bank_h_a_day"],
            d["hours_a_day"],
            d["bank_days"],
            d["days"],
            100 * (d["bank_days"] - d["days"]) / d["days"],
        )
    )
    for m in d["months"]:
        print(
            "%s %d %d (%d) %d (%d) %s   years %s"
            % (
                m["month"],
                m["median"],
                m["shortest"][0],
                m["shortest"][1],
                m["longest"][0],
                m["longest"][1],
                m["finish"],
                " ".join(str(v) for v in m["years"].values()),
            )
        )
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(d, indent=1, sort_keys=True) + "\n")
    if a.svg:
        with open(a.svg, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg(d))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
