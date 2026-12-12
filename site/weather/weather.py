"""Weather at Bomen / Wagga Wagga and the working hours it takes. Stdlib only.

Task 356's weather study (docs/site-weather/report.md, Appendix B), committed by task 358. Its tables
(A1 weather by month, A2 working hours lost a day by month and over the year at the stricter, proposed
and looser limits, A3 start month) are the study's, unchanged. Task 358 adds only where they go: with
OUT_DIR, OUT_DIR/tables.md (the tables) and OUT_DIR/start_month.csv (the mean working hours banked
by each calendar day from the 1st of each month), which site/site_weather.py reads; and
weather_summary.json beside hours.json rather than in the current directory.
Task 375: the working window is no longer hard-coded. It is read from site/reference_site.json (operations
hours_a_day 'windows': the hours worked on each day of the week, and whether the 11 NSW public holidays are
off); tables A2 and A3 are at the reference window, and table A4 gives each window's hours a calendar day,
its weather loss at the proposed limits and the hours worked a day (the model's hours_a_day).
Usage: python3 -I weather.py hours.json [OUT_DIR]   (hours.json from load.py; weather.sh runs both)"""

import os
import json, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict

H = json.load(open(sys.argv[1]))
TZ = ZoneInfo("Australia/Sydney")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
OPS = json.load(
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference_site.json"))
)["operations"]
WINDOWS = OPS["hours_a_day"][
    "windows"
]  # task 375: {name: {days: [[start, end] or null, Mon..Sun], holidays_off}}
REF = WINDOWS["reference"]
WDAYS = "Mon Tue Wed Thu Fri Sat Sun".split()


def easter(y):  # Anonymous Gregorian algorithm
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mo = (h + l - 7 * m + 114) // 31
    return datetime(y, mo, (h + l - 7 * m + 114) % 31 + 1).date()


def nth_monday(y, mo, n):
    d = datetime(y, mo, 1).date()
    d += timedelta(days=(7 - d.weekday()) % 7)
    return d + timedelta(days=7 * (n - 1))


def holidays(
    y,
):  # the 11 NSW public holidays (Public Holidays Act 2010 (NSW) s 4), the dates themselves, no substitutes
    e = easter(y)
    return {
        datetime(y, 1, 1).date(),
        datetime(y, 1, 26).date(),
        e - timedelta(days=2),
        e - timedelta(days=1),
        e,
        e + timedelta(days=1),
        datetime(y, 4, 25).date(),
        nth_monday(y, 6, 2),
        nth_monday(y, 10, 1),
        datetime(y, 12, 25).date(),
        datetime(y, 12, 26).date(),
    }


HOL = set().union(*(holidays(y) for y in range(2014, 2026)))


def in_window(w, lt):
    """(working, working day) of local time lt in window w: hours past 24 belong to the day before."""
    for back in (0, 1):
        d = (lt - timedelta(days=back)).date()
        span = w["days"][d.weekday()]
        if span is None or (w["holidays_off"] and d in HOL):
            continue
        h = lt.hour + 24 * back
        if span[0] <= h < span[1]:
            return True, d
    return False, (lt - timedelta(hours=REF["days"][0][0] if REF["days"][0] else 0)).date()


def window_h(w):
    return max((s[1] - s[0]) for s in w["days"] if s)


WIN_H = window_h(REF)
T0 = datetime(2015, 1, 1, tzinfo=TZ).astimezone(timezone.utc)
T1 = datetime(2025, 1, 1, tzinfo=TZ).astimezone(timezone.utc)
COV_END = datetime(2022, 7, 1, tzinfo=TZ).astimezone(
    timezone.utc
)  # METAR in the ISD file to mid-2022 only
rows = []
t = T0
while t < T1:
    k = t.strftime("%Y-%m-%dT%H")
    x = H.get(k, {})
    lt = t.astimezone(TZ)
    # working day: the day a shift starts (hours past midnight belong to the previous day's shift)
    work, wd = in_window(REF, lt)
    g = x.get("e_gust")
    gr = x.get("gust_rep")
    rows.append(
        dict(
            t=t,
            lt=lt,
            m=lt.month - 1,
            work=work,
            wd=wd,
            gust=None if g is None else max(g, gr or 0),
            gust_e=g,
            wspd=x.get("wspd"),
            rain=x.get("e_prcp"),
            temp=x.get("temp", x.get("e_temp")),
            ts=bool(x.get("ts") or x.get("ts_syn")),
            dust=bool(x.get("dust") or x.get("dust_syn")),
            cov=t < COV_END,
            m_prcp=x.get("m_prcp"),
        )
    )
    t += timedelta(hours=1)
for i in range(1, len(rows)):
    rows[i]["ts_prev"] = rows[i - 1]["ts"]
rows[0]["ts_prev"] = False


def share(sel, f, key):
    s = [r for r in rows if sel(r) and r[key] is not None]
    return (sum(1 for r in s if f(r)) / len(s)) if s else float("nan"), len(s)


pc = lambda v: f"{100 * v:.1f}"
out = []
P = out.append
P(
    "## R1 weather by month, all 24 h (station 94910 Wagga Wagga AMO + ERA5 cell -35.00, 147.50; 2015-2024 local time)\n"
)
P(
    "| Month | "
    + " | ".join(f"mean>{v}" for v in (8, 10, 12, 15, 20))
    + " | "
    + " | ".join(f"gust>{v}" for v in (8, 10, 12, 15, 20))
    + " | rain>0.2 | rain>1 | TS h | dust days/mo | >35 °C h | >40 °C h |"
)
P("|" + "---|" * 17)


def dust_days(sel):
    d = defaultdict(set)
    mon = defaultdict(set)
    for r in rows:
        if r["cov"] and sel(r):
            mon[r["m"]].add((r["lt"].year, r["m"]))
            if r["dust"]:
                d[r["m"]].add(r["lt"].date())
    return d, mon


dd, dmon = dust_days(lambda r: True)
tot = dict(n=0)
for m in list(range(12)) + ["yr"]:
    sel = (lambda r, m=m: r["m"] == m) if m != "yr" else (lambda r: True)
    c = [pc(share(sel, lambda r, v=v: r["wspd"] > v, "wspd")[0]) for v in (8, 10, 12, 15, 20)]
    c += [pc(share(sel, lambda r, v=v: r["gust"] > v, "gust")[0]) for v in (8, 10, 12, 15, 20)]
    c += [
        pc(share(sel, lambda r: r["rain"] > 0.2, "rain")[0]),
        pc(share(sel, lambda r: r["rain"] > 1.0, "rain")[0]),
    ]
    c += [pc(share(lambda r: sel(r) and r["cov"], lambda r: r["ts"], "ts")[0])]
    if m != "yr":
        c += [f"{len(dd[m]) / max(1, len(dmon[m])):.2f}"]
    else:
        c += [
            f"{sum(len(v) for v in dd.values()) / sum(len(v) for v in dmon.values()) * 12:.1f}/yr"
        ]
    c += [
        pc(share(sel, lambda r: r["temp"] > 35, "temp")[0]),
        pc(share(sel, lambda r: r["temp"] > 40, "temp")[0]),
    ]
    P(f"| {MON[m] if m != 'yr' else 'Year'} | " + " | ".join(c) + " |")
P(
    "\nShares are % of hours. mean = station 10-min mean at 10 m (synop, hourly); gust = hour's max 3-s gust at 10 m, ERA5 (fg10) or the station's METAR gust if higher; rain = ERA5 hourly precipitation; TS = METAR/SPECI TS or VCTS or synop thunder code in the hour (2015-01 to 2022-06, METAR coverage); dust = METAR DU/BLDU/DS/SS or synop dust code (same period); temperature = station hourly.\n"
)
# cross-checks
P(
    "Cross-checks (all hours): "
    + "; ".join(
        [
            f"gust>{v} ERA5 only {pc(share(lambda r: True, lambda r, v=v: r['gust_e'] > v, 'gust_e')[0])} %, station mean x1.6 {pc(share(lambda r: True, lambda r, v=v: r['wspd'] * 1.6 > v, 'wspd')[0])} %"
            for v in (10, 12, 15)
        ]
    )
)
q = [r for r in rows if r["m_prcp"] is not None and r["rain"] is not None]
P(
    f"Rain 2021-2024 where both: station (Meteostat) >0.2 {pc(sum(r['m_prcp'] > 0.2 for r in q) / len(q))} % vs ERA5 {pc(sum(r['rain'] > 0.2 for r in q) / len(q))} %; >1 station {pc(sum(r['m_prcp'] > 1 for r in q) / len(q))} % vs ERA5 {pc(sum(r['rain'] > 1 for r in q) / len(q))} % (n {len(q)} h)\n"
)
# stop rules
TIERS = {
    "stricter": dict(g=10, rain=0.2, ts_next=True, dust=True, heat=35),
    "proposed": dict(g=12, rain=1.0, ts_next=True, dust=True, heat=35),
    "looser": dict(g=15, rain=None, ts_next=False, dust=True, heat=40),
}


def base_stop(r, T):  # causes known for all 10 years
    return (
        (r["gust"] or 0) > T["g"]
        or (T["rain"] is not None and (r["rain"] or 0) > T["rain"])
        or (r["temp"] is not None and r["temp"] > T["heat"])
    )


def ts_stop(r, T):
    return r["ts"] or (T["ts_next"] and r["ts_prev"]) or (T["dust"] and r["dust"])


W = [r for r in rows if r["work"]]


def lost(T, sel=lambda r: True, extra=None):
    """lost share of working hours: base causes over 2015-2024 + thunder/dust increment over the covered period"""
    s = [r for r in W if sel(r)]
    b = sum(1 for r in s if base_stop(r, T) or (extra and extra(r))) / len(s)
    c = [r for r in s if r["cov"]]
    inc = sum(
        1 for r in c if ts_stop(r, T) and not (base_stop(r, T) or (extra and extra(r)))
    ) / len(c)
    return b + inc


P(f"## R3 working hours lost a day (of {WIN_H:g}, the reference window: {REF['label']})\n")
P(
    "| Month | "
    + " | ".join(f"gust>{v} only" for v in (8, 10, 12, 15, 20))
    + " | rain>0.2 only | rain>1 only | TS(+1 h)/dust only | >35 °C only | >40 °C only | **stricter** | **proposed** | **looser** |"
)
P("|" + "---|" * 14)
res = {}
for m in list(range(12)) + ["yr"]:
    sel = (lambda r, m=m: r["m"] == m) if m != "yr" else (lambda r: True)
    s = [r for r in W if sel(r)]
    c = [r for r in s if r["cov"]]
    cells = [sum((r["gust"] or 0) > v for r in s) / len(s) * WIN_H for v in (8, 10, 12, 15, 20)]
    cells += [sum((r["rain"] or 0) > v for r in s) / len(s) * WIN_H for v in (0.2, 1.0)]
    cells += [sum(1 for r in c if r["ts"] or r["ts_prev"] or r["dust"]) / len(c) * WIN_H]
    cells += [
        sum(1 for r in s if r["temp"] is not None and r["temp"] > v) / len(s) * WIN_H
        for v in (35, 40)
    ]
    tiers = {k: lost(T, sel) * WIN_H for k, T in TIERS.items()}
    res[m] = tiers
    P(
        f"| {MON[m] if m != 'yr' else 'Year'} | "
        + " | ".join(f"{v:.2f}" for v in cells)
        + " | "
        + " | ".join(f"**{tiers[k]:.2f}**" for k in TIERS)
        + " |"
    )
# wet ground sensitivity: rovers also stop while >= 10 mm fell in the past 24 h
idx = {id(r): i for i, r in enumerate(rows)}


def wet(r):
    i = idx[id(r)]
    return sum((rows[j]["rain"] or 0) for j in range(max(0, i - 24), i + 1)) >= 10


wetl = lost(TIERS["proposed"], extra=wet) * WIN_H
P(
    f"\nSensitivity: proposed + rovers stopped while >= 10 mm fell in the past 24 h (wet ground): {wetl:.2f} h lost a day over the year."
)
P(
    f"Sensitivity: proposed with ERA5 gusts only (no METAR gusts): {sum(1 for r in W if (r['gust_e'] or 0) > 12 or (r['rain'] or 0) > 1 or (r['temp'] or 0) > 35) / len(W) * WIN_H:.2f} h a day before the thunder/dust increment."
)
# A5 (task 467; 408's rain rule removed): an hour of a window is lost to mud when ERA5-Land's 0-7 cm soil moisture at
# the site's cell (sm.json beside hours.json, fetched by weather.sh) is above the threshold at that hour, unless the
# proposed limits already stop it (no hour counted twice). Thresholds in m3/m3 (volumetric water content), task 469's:
# the rover's laden NRMM vehicle cone index VCI50 75.7 psi (WES TM 3-240 18th Supp.) -> CL remoulded moisture limit
# 23.7 % by weight (CRREL SR04-1 T5.2.1) -> theta at the 9 SLGA points of Bomen (task 466) on ERA5-Land's scale;
# low-loss and high-loss are the chain's +/-0.026 against OzNet K14/K12 (task 466).
MUD_RULES = {"low": 0.313, "mid": 0.293, "high": 0.271}  # m3/m3, ERA5-Land soil_moisture_0_to_7cm
_sm = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "sm.json")))[
    "hourly"
]
SM = {t[:13]: v for t, v in zip(_sm["time"], _sm["soil_moisture_0_to_7cm"]) if v is not None}
for r in rows:
    r["sm"] = SM.get(r["t"].strftime("%Y-%m-%dT%H"))
_miss = sum(1 for r in rows if r["sm"] is None)
if _miss:
    raise SystemExit("weather.py: sm.json lacks %d of the %d hours" % (_miss, len(rows)))
# R5 start month: calendar days to bank the reference build's working hours
NEED = 54.5 * 20
avail = defaultdict(float)
for r in rows:
    avail[r["wd"]] += 0  # every calendar day, a day off included
for r in W:  # task 467: an hour lost to mud (A5's mid threshold) banks nothing either
    st = base_stop(r, TIERS["proposed"]) or (r["cov"] and ts_stop(r, TIERS["proposed"]))
    avail[r["wd"]] += 0 if (st or r["sm"] > MUD_RULES["mid"]) else 1
days = sorted(avail)
# Task 467: with mud the years differ far more (a wet winter holds a start for months), so the mean of the years' days
# is not the day the years' mean banked hours reach the need; the first column is the latter (start_month.csv, what
# the site model reads), the second the former. A start that has not banked the need by the record's end is left out.
DAYS = 395  # with mud a start may take over a year to bank its hours; 2023-12-01 + 395 days is the record's end
cum = {}
for m in range(12):
    tot = [0.0] * DAYS
    for y in range(2015, 2024):
        d = datetime(y, m + 1, 1).date()
        acc = 0.0
        for n in range(DAYS):
            acc += avail.get(d, 0.0)
            tot[n] += acc
            d += timedelta(days=1)
    cum[m] = [v / 9 for v in tot]


def curve_days(c, need):
    b = [0.0] + c
    n = next(i for i in range(1, len(b)) if b[i] >= need)
    return n - 1 + (need - b[n - 1]) / (b[n] - b[n - 1])


P(
    "\n## R5 start month (proposed limits and mud at A5's mid threshold, task 467; 1st of the month, 2015-2023 starts)\n\n"
    "| Start | calendar days to work 1,090 h (the years' mean banked hours, start_month.csv) | mean of years | min | max | years |\n|---|---|---|---|---|---|"
)
r5 = {}
for m in range(12):
    ds = []
    for y in range(2015, 2024):
        d0 = datetime(y, m + 1, 1).date()
        acc = 0
        n = 0
        d = d0
        while acc < NEED and d in avail:
            acc += avail[d]
            n += 1
            d += timedelta(days=1)
        if acc >= NEED:
            ds.append(n)
    r5[m] = curve_days(cum[m], NEED)
    P(f"| {MON[m]} | {r5[m]:.1f} | {sum(ds) / len(ds):.1f} | {min(ds)} | {max(ds)} | {len(ds)} |")
P(f"\nWithout weather or mud: {NEED / WIN_H:.1f} working days.")
# A4 (task 375): each window of reference_site.json, at the proposed limits, over 2015-2024
P("\n## R6 working windows (proposed limits; 2015-2024; public holidays the 11 of NSW)\n")
P(
    "| Window | case | hours a week | public holidays off | window hours a calendar day | lost to the weather | hours worked a day |"
)
P("|---|---|---|---|---|---|---|")
win = {}
for name, w in WINDOWS.items():
    ww = [r for r in rows if in_window(w, r["lt"])[0]]
    ndays = len({r["lt"].date() for r in rows})
    open_h = len(ww) / ndays
    b = sum(1 for r in ww if base_stop(r, TIERS["proposed"])) / len(ww)
    cw = [r for r in ww if r["cov"]]
    share = b + sum(
        1 for r in cw if ts_stop(r, TIERS["proposed"]) and not base_stop(r, TIERS["proposed"])
    ) / len(cw)
    week = sum(s[1] - s[0] for s in w["days"] if s)
    win[name] = dict(open_h=open_h, share=share, hours=round(open_h * (1 - share), 2))
    P(
        f"| {name} | {w['label']} | {week:g} | {'yes' if w['holidays_off'] else 'no'} | {open_h:.3f} | {100 * share:.2f} % | **{win[name]['hours']:.2f}** |"
    )


def stopped(r, T=TIERS["proposed"]):
    return base_stop(r, T) or (r["cov"] and ts_stop(r, T))


def mud_hour(r, thr):
    return r["sm"] > thr and not stopped(r)


years = len({r["lt"].year for r in rows})
sw = [r["sm"] for r in W]
P(
    "\n## R7 hours too wet to drive (task 467; ERA5-Land hourly 0-7 cm soil moisture above the threshold; proposed limits; 2015-2024)\n"
)
P(
    f"Reference window's hours: soil moisture mean {sum(sw) / len(sw):.3f} m3/m3, above 0.313 {pc(sum(v > 0.313 for v in sw) / len(sw))} %, "
    f"above 0.293 {pc(sum(v > 0.293 for v in sw) / len(sw))} %, above 0.271 {pc(sum(v > 0.271 for v in sw) / len(sw))} % "
    "(thresholds: task 469, the laden rover's VCI50 through 466's chain; low and high loss the chain's +/-0.026).\n"
)
P(
    "| Window | threshold | days a year with a mud hour in the window | wet window hours already stopped by the weather | lost to mud, share of the window | lost to mud, share of the hours worked | hours worked a day after mud |"
)
P("|---|---|---|---|---|---|---|")
mud = {}
for name, w in WINDOWS.items():
    ww = [r for r in rows if in_window(w, r["lt"])[0]]
    mud[name] = {}
    for rule, thr in MUD_RULES.items():
        wet = [r for r in ww if r["sm"] > thr]
        md = [r for r in wet if not stopped(r)]
        nd = len({in_window(w, r["lt"])[1] for r in md}) / years
        already = sum(1 for r in wet if stopped(r)) / max(1, len(wet))
        lost_w = len(md) / len(ww)
        sh = lost_w / (1 - win[name]["share"])
        mud[name][rule] = dict(
            threshold=thr,
            days_a_year=round(nd, 1),
            already=round(already, 4),
            window_share=round(lost_w, 4),
            share=round(sh, 4),
            hours=round(win[name]["hours"] * (1 - round(sh, 4)), 2),
        )
        P(
            f"| {name} | {rule}: soil moisture over {thr:.3f} m3/m3 | {nd:.1f} | {100 * already:.1f} % | "
            f"{100 * lost_w:.2f} % | **{100 * round(sh, 4):.2f} %** | {mud[name][rule]['hours']:.2f} |"
        )
json.dump(
    {
        "tiers_year_h": res["yr"],
        "tiers_month_h": {MON[m]: res[m] for m in range(12)},
        "r5": {MON[m]: r5[m] for m in range(12)},
        "wet_sens": wetl,
        "windows": win,
        "mud": mud,
    },
    open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "weather_summary.json"), "w"),
    indent=1,
)
print("\n".join(out))
if (
    len(sys.argv) > 2
):  # task 358: the committed tables, and the hours banked by day from each start month
    with open(os.path.join(sys.argv[2], "tables.md"), "w") as f:
        f.write(
            "# Weather at the reference site: the tables of task 356's study\n\n"
            "Written by `site/weather/weather.sh` from the fetched records (do not edit). "
            "The working windows are read from `site/reference_site.json` (`operations.hours_a_day.windows`); "
            "tables A2 and A3 are at the reference window. The site model's hours a day are table A4's "
            "reference row (`hours_a_day`, held to it by `//site:weather_test`).\n\n"
        )
        f.write(
            "\n".join(out)
            .replace("## R1 ", "## A1 ")
            .replace("## R3 ", "## A2 ")
            .replace("## R5 ", "## A3 ")
            .replace("## R6 ", "## A4 ")
            .replace("## R7 ", "## A5 ")
            + "\n"
        )
    # Task 478: each calendar day's hours worked (the reference window at the proposed limits, less A5's mid-threshold
    # mud), the bank of each start year on its own; site/site_start_years.py reads it for the years' days by start month.
    with open(os.path.join(sys.argv[2], "day_hours.csv"), "w") as f:
        f.write("day,hours\n" + "".join("%s,%g\n" % (d.isoformat(), avail[d]) for d in days))
    with open(os.path.join(sys.argv[2], "start_month.csv"), "w") as f:
        f.write("day," + ",".join(MON) + "\n")
        for n in range(DAYS):
            f.write("%d," % (n + 1) + ",".join("%.2f" % cum[m][n] for m in range(12)) + "\n")
