"""Weather at a second site from ERA5 alone (task 380), with the reference site's limits. Stdlib only.

    python3 -I era5_site.py --url SITE_FILE                 the Open-Meteo archive URL of the site's ERA5
    python3 -I era5_site.py --sm-url SITE_FILE              the ERA5-Land soil moisture URL (a site file with 'soil' only)
    python3 -I era5_site.py SITE_FILE ERA5_JSON OUT.md [SM_JSON]   the tables (era5_site.sh runs them)
    python3 -I era5_site.py --ssurgo SITE_FILE              the site's NRCS SSURGO map unit and topsoil, read again from
                                                             Soil Data Access (no key) to compare with the site file's

SITE_FILE's 'weather' block gives the grid point (latitude_deg, longitude_deg), the years and the local time
zone (IANA; the fetch takes a day either side, so that every local hour of the years is in it); its operations.hours_a_day.windows the working windows (as site/reference_site.json's: the hours
worked each day of the week, Monday first; hours past 24 belong to the day before). A working hour is lost when
any of the reference's proposed limits (task 356, site/weather/weather.py; tasks 358, 376) is passed in it:
  - a gust over 12 m/s at 10 m (ERA5 wind_gusts_10m, the hour's maximum),
  - rain over 1 mm in the hour (ERA5 precipitation),
  - air over 35 degC at 2 m (ERA5 temperature_2m),
  - thunder in the hour or the hour before (ERA5 weather_code 95-99, as Open-Meteo derives it).
Dust, which the reference counts from its station's reports, has no station here and is not counted (ERA5 has
no dust; site/README.md says so). Open-Meteo's hourly values at T are for the hour ending at T: keyed T - 1 h,
as weather/load.py keys them for the reference.

The tables: B1 the weather by month over all hours; B2 the hours each window loses a working day by month;
B3 each window's hours a week, its hours a calendar day, the hours lost a day by cause (each hour put to the
first cause in the order heat, gust, rain, thunder) and the hours worked a day: the site file's hours_a_day of
that window (site/sites_test.py holds them equal).

Task 472 (a US case): a window may take public holidays off (holidays_off, the dates from the site file's
operations.hours_a_day.holidays: fixed dates and nth weekdays of a month, the dates themselves, no substitutes) and
may count an hour only while the sun is up (sun_up: the sun above the horizon at the hour's middle, NOAA's solar
position; a permit's hours worked by daylight only). A site file with a 'soil' block gets table B5, the reference's
mud method (task 467 on 469; site/weather/weather.py table A5): an hour of a window is lost to mud when ERA5-Land's
hourly 0-7 cm soil moisture at the site (SM_JSON, fetched by era5_site.sh) is above the threshold, unless the weather
already stops it. The threshold is 469's chain at the site's own topsoil: the laden rover's VCI50 75.7 psi -> the
moisture by weight at which the topsoil's USCS class's remoulded cone index (CRREL SR04-1 T5.2.1) meets it -> a
volumetric water content by the horizon's bulk density -> ERA5-Land's scale by relative wetness between the
horizon's wilting point (15 bar) and field capacity (1/3 bar), onto the texture class of ERA5-Land at the cell
(above field capacity, between it and saturation); low and high loss the chain's +/-0.026 (task 466, OzNet).
Table B4 (408's rain rule) is still written; where B5 is, the site file's mud_days is B5's.
"""

import json
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LIMITS = dict(gust=12.0, rain=1.0, heat=35.0)
CAUSES = ("heat", "gust", "rain", "thunder")
VARS = "temperature_2m,precipitation,wind_speed_10m,wind_gusts_10m,weather_code"
# Task 472: 469's chain (site/weather/weather.py MUD_RULES; reference_site.json mud_days, S28, S29).
VCI50_PSI = 75.7  # the laden rover's 50-pass vehicle cone index (task 469, WES TM 3-240)
RCI = {
    "CL": (15.506, 3.530),
    "CH": (13.686, 2.705),
}  # remoulded RCI = exp(c1 - c2 ln MC) psi (CRREL SR04-1 T5.2.1)
ERA5_LAND = {
    "medium": (0.151, 0.347, 0.439)
}  # wilting point, field capacity, saturation (H-TESSEL, as 466, 469)
CHAIN_ERR = 0.026  # task 466: the chain against OzNet K14/K12


def url(site):
    w = site["weather"]
    return (
        "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%d-12-31&end_date=%d-01-01"
        "&hourly=%s&wind_speed_unit=ms&timezone=GMT&models=era5"
        % (
            w["latitude_deg"]["value"],
            w["longitude_deg"]["value"],
            w["years"][0] - 1,
            w["years"][1] + 1,
            VARS,
        )
    )


def sm_url(site):
    w = site["weather"]
    return (
        "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%d-12-31&end_date=%d-01-01"
        "&hourly=soil_moisture_0_to_7cm&timezone=GMT&models=era5_land"
        % (
            w["latitude_deg"]["value"],
            w["longitude_deg"]["value"],
            w["years"][0] - 1,
            w["years"][1] + 1,
        )
    )


def holidays(rules, years):
    """Task 472: the dates of the site file's public holidays: fixed [month, day(, first year)] and nth weekdays
    [month, weekday (Monday 0), n (-1 the last)]."""
    out = set()
    for y in years:
        for f in rules.get("fixed", []):
            if len(f) < 3 or y >= f[2]:
                out.add(date(y, f[0], f[1]))
        for m, wd, n in rules.get("nth_weekday", []):
            days = [
                date(y, m, d)
                for d in range(1, 32)
                if _ok(y, m, d) and date(y, m, d).weekday() == wd
            ]
            out.add(days[n - 1] if n > 0 else days[n])
    return out


def _ok(y, m, d):
    try:
        date(y, m, d)
        return True
    except ValueError:
        return False


def sun_elevation(t, lat, lon):
    """Degrees above the horizon at UTC time t (NOAA's solar position, low accuracy: well under 1 degree)."""
    n = (t - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400.0
    L = math.radians((280.460 + 0.9856474 * n) % 360)
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps = math.radians(23.439 - 0.0000004 * n)
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    gmst = (18.697374558 + 24.06570982441908 * n) % 24
    ha = math.radians(gmst * 15 + lon) - ra
    la = math.radians(lat)
    return math.degrees(
        math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    )


def in_window(w, lt, hol=frozenset(), sun=None):
    """Whether local time lt is in window w (hours past 24 belong to the day before); task 472: not on a public
    holiday of hol where the window takes them off, and only while the sun is up (sun: the elevation at the hour's
    middle) where it says sun_up."""
    if w.get("sun_up") and (sun is None or sun <= 0):
        return False
    for back in (0, 1):
        d = (lt - timedelta(days=back)).date()
        span = w["days"][d.weekday()]
        if w.get("holidays_off") and d in hol:
            continue
        if span and span[0] <= lt.hour + 24 * back < span[1]:
            return True
    return False


def mud_threshold(soil):
    """Task 472: 469's chain at the site's topsoil -> {mc, theta, wp, fc, sat, model, mid, low, high} (m3/m3)."""
    uscs, tex = soil["uscs"]["value"], soil["era5_land_texture"]["value"]
    if uscs not in RCI or tex not in ERA5_LAND:
        raise SystemExit(
            "era5_site.py: no committed relation for USCS %s or ERA5-Land texture %s" % (uscs, tex)
        )
    c1, c2 = RCI[uscs]
    mc = math.exp((c1 - math.log(VCI50_PSI)) / c2)
    bd = soil["bulk_density_g_cm3"]["value"]
    th, wp, fc, sat = (
        mc / 100 * bd,
        soil["wilting_point_pct"]["value"] / 100 * bd,
        soil["field_capacity_pct"]["value"] / 100 * bd,
        1 - bd / 2.65,
    )
    mwp, mfc, msat = ERA5_LAND[tex]
    if th <= fc:
        tm = mwp + (th - wp) / (fc - wp) * (mfc - mwp)
    else:
        tm = mfc + (min(th, sat) - fc) / (sat - fc) * (msat - mfc)
    mid = round(tm, 3)
    return dict(
        mc=mc,
        theta=th,
        wp=wp,
        fc=fc,
        sat=sat,
        model=tm,
        mid=mid,
        low=round(mid + CHAIN_ERR, 3),
        high=round(mid - CHAIN_ERR, 3),
    )


def ssurgo(site):
    """Task 472: the site's map unit and its major component's top horizon from NRCS Soil Data Access (no key)."""
    import urllib.request

    w = site["weather"]

    def q(sql):
        req = urllib.request.Request(
            "https://SDMDataAccess.sc.egov.usda.gov/Tabular/post.rest",
            data=json.dumps({"query": sql, "format": "JSON+COLUMNNAME"}).encode(),
            headers={"Content-Type": "application/json"},
        )
        return json.load(urllib.request.urlopen(req, timeout=120)).get("Table", [])

    pt = site["soil"].get("point_deg", {}).get("value") or [
        w["latitude_deg"]["value"],
        w["longitude_deg"]["value"],
    ]
    mu = q(
        "SELECT mukey, musym, muname FROM mapunit WHERE mukey IN (SELECT * FROM "
        "SDA_Get_Mukey_from_intersection_with_WktWgs84('point(%s %s)'))" % (pt[1], pt[0])
    )
    for r in mu[1:]:
        print("map unit %s (%s): %s" % tuple(r))
        rows = q(
            "SELECT c.compname, c.comppct_r, h.hzname, h.hzdept_r, h.hzdepb_r, h.dbthirdbar_r, h.wthirdbar_r, "
            "h.wfifteenbar_r, (SELECT STRING_AGG(u.unifiedcl, '/') FROM chunified u WHERE u.chkey = h.chkey) "
            "FROM component c JOIN chorizon h ON h.cokey = c.cokey WHERE c.mukey = '%s' AND c.majcompflag = 'Yes' "
            "ORDER BY c.comppct_r DESC, h.hzdept_r" % r[0]
        )
        for x in rows[1:]:
            print(
                "  %s %s %%: %s %s-%s cm, bulk density (1/3 bar) %s g/cm3, water 1/3 bar %s %%, 15 bar %s %%, USCS %s"
                % tuple(x)
            )
    return 0


def cause(r):
    if r["temp"] is not None and r["temp"] > LIMITS["heat"]:
        return "heat"
    if (r["gust"] or 0) > LIMITS["gust"]:
        return "gust"
    if (r["rain"] or 0) > LIMITS["rain"]:
        return "rain"
    if r["ts"] or r["ts_prev"]:
        return "thunder"
    return None


def main(argv):
    if argv[0] == "--url":
        print(url(json.load(open(argv[1]))))
        return 0
    if argv[0] == "--sm-url":
        site = json.load(open(argv[1]))
        print(sm_url(site) if "soil" in site else "")
        return 0
    if argv[0] == "--ssurgo":
        return ssurgo(json.load(open(argv[1])))
    site = json.load(open(argv[0]))
    w = site["weather"]
    tz = ZoneInfo(w["timezone"])
    e = json.load(open(argv[1]))["hourly"]
    H = {}
    for i, ts in enumerate(e["time"]):
        t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(hours=1)
        code = e["weather_code"][i]
        H[t] = dict(
            gust=e["wind_gusts_10m"][i],
            rain=e["precipitation"][i],
            temp=e["temperature_2m"][i],
            ts=code is not None and 95 <= code <= 99,
        )
    y0, y1 = w["years"]
    t, T1 = (
        datetime(y0, 1, 1, tzinfo=tz).astimezone(timezone.utc),
        datetime(y1 + 1, 1, 1, tzinfo=tz).astimezone(timezone.utc),
    )
    rows, prev = [], False
    while t < T1:
        x = H.get(t)
        if x is None:
            raise SystemExit("era5_site.py: no ERA5 hour %s" % t.isoformat())
        lt = t.astimezone(tz)
        rows.append(dict(x, t=t, lt=lt, m=lt.month - 1, ts_prev=prev))
        prev = x["ts"]
        t += timedelta(hours=1)
    for r in rows:
        r["cause"] = cause(r)
    ndays = len({r["lt"].date() for r in rows})
    out = []
    P = out.append
    lat, lon = w["latitude_deg"]["value"], w["longitude_deg"]["value"]
    P("# Weather at %s: the hours each working window loses\n" % site["site"]["name"].split(",")[0])
    P(
        "Written by `site/weather/era5_site.sh %s` (do not edit) from ERA5 hourly at %s N, %s E (the Open-Meteo "
        "archive, %d-%d, %d hours; local time %s), at the reference site's proposed limits: a gust over 12 m/s, "
        "rain over 1 mm/h, over 35 degC, thunder (ERA5 weather code 95-99) in the hour or the hour before. Dust is "
        "not counted: no station here. The working windows are read from the site file "
        "(`operations.hours_a_day.windows`); table B3's hours worked a day are the site file's, held to it by "
        "`//site:sites_test`.\n"
        % (
            argv[0].split("site/", 1)[-1] if "site/" in argv[0] else argv[0],
            lat,
            lon,
            y0,
            y1,
            len(rows),
            w["timezone"],
        )
    )
    P("## B1 weather by month, all 24 h (share of hours, %)\n")
    P("| Month | gust>12 | rain>1 | thunder (95-99) | >35 degC | >40 degC | mean max degC |")
    P("|---|---|---|---|---|---|---|")
    for m in list(range(12)) + ["yr"]:
        s = [r for r in rows if m == "yr" or r["m"] == m]
        daily = defaultdict(lambda: -99.0)
        for r in s:
            daily[r["lt"].date()] = max(daily[r["lt"].date()], r["temp"])
        P(
            "| %s | %.1f | %.2f | %.2f | %.1f | %.1f | %.1f |"
            % (
                MON[m] if m != "yr" else "Year",
                100 * sum((r["gust"] or 0) > 12 for r in s) / len(s),
                100 * sum((r["rain"] or 0) > 1 for r in s) / len(s),
                100 * sum(r["ts"] for r in s) / len(s),
                100 * sum(r["temp"] > 35 for r in s) / len(s),
                100 * sum(r["temp"] > 40 for r in s) / len(s),
                sum(daily.values()) / len(daily),
            )
        )
    wins = site["operations"]["hours_a_day"]["windows"]
    hol = frozenset()
    if any(win.get("holidays_off") for win in wins.values()):
        rules = site["operations"]["hours_a_day"].get("holidays")
        if not rules:
            raise SystemExit(
                "era5_site.py: a window takes public holidays off and the site file names none "
                "(operations.hours_a_day.holidays)"
            )
        hol = frozenset(holidays(rules["value"], range(y0 - 1, y1 + 2)))
    if any(win.get("sun_up") for win in wins.values()):
        for r in rows:
            r["sun"] = sun_elevation(r["t"] + timedelta(minutes=30), lat, lon)
    sel = {
        name: [r for r in rows if in_window(win, r["lt"], hol, r.get("sun"))]
        for name, win in wins.items()
    }
    P("\n## B2 working hours lost a day by month, each window (all causes)\n")
    P("| Month | " + " | ".join(sel) + " |")
    P("|" + "---|" * (len(sel) + 1))
    for m in list(range(12)) + ["yr"]:
        cells = []
        for name, ww in sel.items():
            s = [r for r in ww if m == "yr" or r["m"] == m]
            days = len({r["lt"].date() for r in rows if m == "yr" or r["m"] == m})
            cells.append("%.2f" % (sum(1 for r in s if r["cause"]) / days))
        P("| %s | %s |" % (MON[m] if m != "yr" else "Year", " | ".join(cells)))
    if hol or any(win.get("sun_up") for win in wins.values()):
        P(
            "\n## B3 working windows (%d-%d; %s off where a window says so (%d dates); only while the sun is up where a "
            "window says so)\n"
            % (y0, y1, site["operations"]["hours_a_day"]["holidays"]["value"]["name"], len(hol))
        )
    else:
        P("\n## B3 working windows (%d-%d; every day, no public holiday off)\n" % (y0, y1))
    P(
        "| Window | case | hours a week | window hours a calendar day | lost a day: heat / gust / rain / thunder "
        "| lost to the weather | hours worked a day |"
    )
    P("|---|---|---|---|---|---|---|")
    for name, ww in sel.items():
        win = wins[name]
        open_h = len(ww) / ndays
        by = {c: sum(1 for r in ww if r["cause"] == c) / ndays for c in CAUSES}
        lost = sum(by.values())
        week = sum(s[1] - s[0] for s in win["days"] if s)
        P(
            "| %s | %s | %g | %.3f | %s | %.2f %% | **%.2f** |"
            % (
                name,
                win["label"],
                week,
                open_h,
                " / ".join("%.2f" % by[c] for c in CAUSES),
                100 * lost / open_h,
                open_h - lost,
            )
        )
    # B4 (task 408): post-rain days too wet to drive, as the reference's table A5 (site/weather/weather.py): the
    # day's rain the sum of the ERA5 hours over the local calendar day; a rule (mm, n) loses the window's hours of
    # the n days after a day of at least mm that the weather has not already stopped.
    day_rain = {}
    for r in rows:
        day_rain[r["lt"].date()] = day_rain.get(r["lt"].date(), 0.0) + (r["rain"] or 0.0)
    years = y1 - y0 + 1
    P(
        "\n## B4 post-rain days too wet to drive (task 408; ERA5 daily rain; the reference's rules)\n"
    )
    P(
        "Days a year with at least 10 mm: %.1f; at least 20 mm: %.1f; rain a year %.0f mm.\n"
        % (
            sum(v >= 10 for v in day_rain.values()) / years,
            sum(v >= 20 for v in day_rain.values()) / years,
            sum(day_rain.values()) / years,
        )
    )
    P("| Window | rule | lost to mud, share of the hours worked | hours worked a day after mud |")
    P("|---|---|---|---|")
    for name, ww in sel.items():
        start = wins[name]["work_starts_h"]
        worked = sum(1 for r in ww if not r["cause"])
        for rule, (mm, n) in (("low", (20.0, 1)), ("mid", (10.0, 1)), ("high", (10.0, 2))):
            lost = sum(
                1
                for r in ww
                if not r["cause"]
                and any(
                    day_rain.get((r["lt"] - timedelta(hours=start)).date() - timedelta(days=k), 0.0)
                    >= mm
                    for k in range(1, n + 1)
                )
            )
            sh = round(lost / worked, 4)
            P(
                "| %s | %s: at least %g mm, the next %d day%s | **%.2f %%** | %.2f |"
                % (name, rule, mm, n, "s" if n > 1 else "", 100 * sh, (worked / ndays) * (1 - sh))
            )
    day = None
    if "soil" in site:
        day = b5(site, rows, sel, wins, ndays, argv[3] if len(argv) > 3 else None, P)
    with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    if day is not None and argv[2].endswith(".weather.md"):
        # Task 478: each calendar day's hours worked in the site's default window (the weather's causes and B5's mid
        # mud threshold off; the day a shift starts), from which site/site_start_years.py takes each start year's days.
        with open(
            argv[2][: -len(".weather.md")] + ".day_hours.csv", "w", encoding="utf-8", newline="\n"
        ) as f:
            f.write(
                "day,hours\n"
                + "".join("%s,%g\n" % (d.isoformat(), h) for d, h in sorted(day.items()))
            )
    print("\n".join(out))
    return 0


def b5(site, rows, sel, wins, ndays, sm_path, P):
    """Task 472: table B5, hours too wet to drive by the reference's method (site/weather/weather.py table A5)."""
    if not sm_path:
        raise SystemExit(
            "era5_site.py: the site file has a soil block: give the ERA5-Land soil moisture (SM_JSON)"
        )
    d = json.load(open(sm_path))["hourly"]
    sm = {t[:13]: v for t, v in zip(d["time"], d["soil_moisture_0_to_7cm"]) if v is not None}
    for r in rows:
        r["sm"] = sm.get(r["t"].strftime("%Y-%m-%dT%H"))
    miss = sum(1 for r in rows if r["sm"] is None)
    if miss:
        raise SystemExit(
            "era5_site.py: the soil moisture lacks %d of the %d hours" % (miss, len(rows))
        )
    soil = site["soil"]
    c = mud_threshold(soil)
    tex = soil["era5_land_texture"]["value"]
    top = max(r["sm"] for r in rows)
    if top > ERA5_LAND[tex][2] + 0.001:
        raise SystemExit(
            "era5_site.py: ERA5-Land reads %.3f, over the %s class's saturation %.3f"
            % (top, tex, ERA5_LAND[tex][2])
        )
    rules = (("low", c["low"]), ("mid", c["mid"]), ("high", c["high"]))
    P(
        "\n## B5 hours too wet to drive (task 472, the reference's method: ERA5-Land hourly 0-7 cm soil moisture over "
        "the threshold; the proposed limits; %d-%d)\n" % tuple(site["weather"]["years"])
    )
    P(
        "The chain (task 469's, at this site's topsoil): the laden rover's VCI50 %.1f psi; NRCS SSURGO map unit %s, "
        "%s, horizon %s, USCS %s: remoulded cone index exp(%.3f - %.3f ln MC) psi (CRREL SR04-1) meets it at %.1f %% by "
        "weight; x bulk density %.2f g/cm3 = %.3f m3/m3, between its wilting point %.3f and field capacity %.3f "
        "(saturation %.3f); onto ERA5-Land's %s texture (%.3f / %.3f / %.3f; ERA5-Land's wettest hour here %.3f) by "
        "relative wetness: **%.3f m3/m3** (low loss %.3f, high loss %.3f: the chain's +/-%.3f). Window hours' soil "
        "moisture: mean %.3f m3/m3.\n"
        % (
            VCI50_PSI,
            soil["map_unit"]["value"],
            soil["component"]["value"],
            soil["horizon"]["value"],
            soil["uscs"]["value"],
            RCI[soil["uscs"]["value"]][0],
            RCI[soil["uscs"]["value"]][1],
            c["mc"],
            soil["bulk_density_g_cm3"]["value"],
            c["theta"],
            c["wp"],
            c["fc"],
            c["sat"],
            tex,
            *ERA5_LAND[tex],
            top,
            c["mid"],
            c["low"],
            c["high"],
            CHAIN_ERR,
            sum(r["sm"] for ww in sel.values() for r in ww)
            / max(1, sum(len(ww) for ww in sel.values())),
        )
    )
    # eight columns: site_weather.site_windows reads the seven-column rows after B3 as windows
    P(
        "| Window | threshold | days a year with a mud hour in the window | wet window hours already stopped by the weather "
        "| lost to mud, share of the window | lost to mud, share of the hours worked | hours worked a day before mud (B3) "
        "| hours worked a day after mud |"
    )
    P("|---|---|---|---|---|---|---|---|")
    years = site["weather"]["years"][1] - site["weather"]["years"][0] + 1
    dw = site["operations"]["hours_a_day"].get("default_window") or next(iter(sel))
    day = {}
    for r in rows:
        day.setdefault((r["lt"] - timedelta(hours=wins[dw]["work_starts_h"])).date(), 0)
    for r in sel[dw]:
        if not r["cause"] and r["sm"] <= c["mid"]:
            day[(r["lt"] - timedelta(hours=wins[dw]["work_starts_h"])).date()] += 1
    for name, ww in sel.items():
        worked = [r for r in ww if not r["cause"]]
        for rule, thr in rules:
            wet = [r for r in ww if r["sm"] > thr]
            md = [r for r in wet if not r["cause"]]
            nd = (
                len({(r["lt"] - timedelta(hours=wins[name]["work_starts_h"])).date() for r in md})
                / years
            )
            sh = round(len(md) / len(worked), 4)
            P(
                "| %s | %s: soil moisture over %.3f m3/m3 | %.1f | %.1f %% | %.2f %% | **%.2f %%** | %.2f | %.2f |"
                % (
                    name,
                    rule,
                    thr,
                    nd,
                    100 * (len(wet) - len(md)) / max(1, len(wet)),
                    100 * len(md) / len(ww),
                    100 * sh,
                    round(len(worked) / ndays, 2),
                    round(len(worked) / ndays, 2) * (1 - sh),
                )
            )
    return day


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
