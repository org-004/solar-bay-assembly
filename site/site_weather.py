"""site_weather.py: the weather tables at a tree (task 358), as the site model's users read them.

site/weather/weather.sh writes site/weather/tables.md (task 356's study, tables A1-A3) and
site/weather/start_month.csv from the fetched records; this module reads those committed files and
never the raw data:
  - limits(tree): table A2's hours lost a day over the year at each limit set ("stricter",
    "proposed", "looser"), and by month (lost(tree)[set][month]);
  - windows(tree): table A4 (task 375), each working window of site/reference_site.json
    (hours_a_day windows: reference, consent, night) with its hours a week, window hours a
    calendar day, weather share lost and hours worked a day (the reference row is the model's
    hours_a_day, held to it by //site:weather_test);
  - hours_a_day(tree, window_h): the reference window's hours a calendar day less the year's loss
    at each limit set (A2's Year over the window_h of a day, as a share);
  - calendar_days(tree, need_h): the calendar days from the 1st of each month to work need_h
    hours at the proposed limits (the mean of the 2015-2023 starts' hours banked, linear between
    days).
"""

import os

SETS = ("stricter", "proposed", "looser")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _dir(tree):
    return os.path.join(tree, "site", "weather")


def lost(tree):
    """{set: {month or 'Year': hours lost a day}} from table A2 of tables.md."""
    with open(os.path.join(_dir(tree), "tables.md")) as f:
        text = f.read()
    a2 = text[text.index("## A2 ") : text.index("## A3 ")]
    rows = [r for r in a2.splitlines() if r.startswith("| ")]
    head = [c.strip().strip("*") for c in rows[0].strip("|").split("|")]
    out = {s: {} for s in SETS}
    for r in rows[1:]:
        cells = [c.strip().strip("*") for c in r.strip("|").split("|")]
        for s in SETS:
            out[s][cells[0]] = float(cells[head.index(s)])
    if sorted(out["proposed"]) != sorted(MONTHS + ("Year",)):
        raise ValueError("tables.md: table A2 has rows %s" % sorted(out["proposed"]))
    return out


def limits(tree):
    return {s: v["Year"] for s, v in lost(tree).items()}


def windows(tree):
    """{name: {week_h, holidays_off, open_h, lost_share, hours}} from table A4 of tables.md."""
    with open(os.path.join(_dir(tree), "tables.md")) as f:
        text = f.read()
    out = {}
    a4 = text[text.index("## A4 ") :]
    for r in (a4[: a4.index("## A5 ")] if "## A5 " in a4 else a4).splitlines():
        c = [x.strip().strip("*") for x in r.strip().strip("|").split("|")]
        if not r.startswith("| ") or len(c) != 7 or c[0] in ("Window",) or c[0].startswith("---"):
            continue
        out[c[0]] = {
            "label": c[1],
            "week_h": float(c[2]),
            "holidays_off": c[3] == "yes",
            "open_h": float(c[4]),
            "lost_share": float(c[5].rstrip(" %")) / 100.0,
            "hours": float(c[6]),
        }
    if "reference" not in out:
        raise ValueError("tables.md: table A4 has no reference row")
    return out


def mud(tree):
    """Task 408: {window: {rule: share of the hours worked lost to post-rain mud days}} from table A5 of tables.md."""
    with open(os.path.join(_dir(tree), "tables.md")) as f:
        text = f.read()
    out = {}
    for r in text[text.index("## A5 ") :].splitlines():
        c = [x.strip().strip("*") for x in r.strip().strip("|").split("|")]
        if not r.startswith("| ") or len(c) != 7 or c[0] in ("Window",) or c[0].startswith("---"):
            continue
        out.setdefault(c[0], {})[c[1].split(":")[0]] = float(c[5].rstrip(" %")) / 100.0
    return out


def hours_a_day(tree, window_h):
    open_h = windows(tree)["reference"]["open_h"]
    return {s: round(open_h * (1.0 - v / window_h), 2) for s, v in limits(tree).items()}


def calendar_days(tree, need_h):
    """{month: calendar days from its 1st to work need_h hours at the proposed limits}."""
    with open(os.path.join(_dir(tree), "start_month.csv")) as f:
        lines = f.read().split()
    cols = lines[0].split(",")
    banked = {m: [0.0] for m in MONTHS}
    for line in lines[1:]:
        v = line.split(",")
        for m in MONTHS:
            banked[m].append(float(v[cols.index(m)]))
    out = {}
    for m in MONTHS:
        b = banked[m]
        n = next((i for i in range(1, len(b)) if b[i] >= need_h), None)
        if n is None:
            raise ValueError("start_month.csv: %s banks %.0f h, under %.0f" % (m, b[-1], need_h))
        out[m] = n - 1 + (need_h - b[n - 1]) / (b[n] - b[n - 1])
    return out


def site_windows(md_path):
    """Task 380: table B3 of a second site's weather (site/weather/era5_site.sh writes <site>.weather.md):
    {name: {label, week_h, open_h, lost_h: {heat, gust, rain, thunder}, lost_share, hours}}."""
    with open(md_path) as f:
        text = f.read()
    out = {}
    for r in text[text.index("## B3 ") :].splitlines():
        c = [x.strip().strip("*") for x in r.strip().strip("|").split("|")]
        if not r.startswith("| ") or len(c) != 7 or c[0] == "Window" or c[0].startswith("---"):
            continue
        lost = [float(x) for x in c[4].split("/")]
        out[c[0]] = {
            "label": c[1],
            "week_h": float(c[2]),
            "open_h": float(c[3]),
            "lost_h": dict(zip(("heat", "gust", "rain", "thunder"), lost)),
            "lost_share": float(c[5].rstrip(" %")) / 100.0,
            "hours": float(c[6]),
        }
    if not out:
        raise ValueError("%s: table B3 has no window" % md_path)
    return out


def site_mud(md_path):
    """Task 408: table B4 of a second site's weather: {window: {rule: share of the hours worked lost to mud days}}."""
    with open(md_path) as f:
        text = f.read()
    out = {}
    for r in text[text.index("## B4 ") :].splitlines():
        c = [x.strip().strip("*") for x in r.strip().strip("|").split("|")]
        if not r.startswith("| ") or len(c) != 4 or c[0] == "Window" or c[0].startswith("---"):
            continue
        out.setdefault(c[0], {})[c[1].split(":")[0]] = float(c[2].rstrip(" %")) / 100.0
    return out
