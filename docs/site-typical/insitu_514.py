"""Task 514: correct the Australian wet-ground shares where in-situ topsoil moisture shows them wrong.

    python3 -I docs/site-typical/insitu_514.py [DATA_DIR]         the comparison and the corrected share(s), from the
                                                                   committed station records insitu/oznet-*.csv.gz;
                                                                   ERA5 and ERA5-Land fetched once from Open-Meteo
                                                                   into DATA_DIR (not committed; ~3 min the first
                                                                   time); writes results.json 'insitu' and
                                                                   insitu/insitu_514.json
    python3 -I docs/site-typical/insitu_514.py --r5               Thunder Wolf (CO): the one dryland record in reach,
                                                                   USCRN La Junta 17 WSW (NCEI hourly02 files, no
                                                                   key, 2015-24), on its own (no ERA5): report only
    python3 -I docs/site-typical/insitu_514.py --fetch-stations [CACHE_DIR]   OzNet M5's record again (its 30-minute
                                                                   .xls need python3-xlrd; Y2 and Y4 are 511's,
                                                                   insitu_511.py --fetch-stations)

Stations (ours to list; check_514.md lists the searches): OzNet Y2 and Y4 (Yanco, 0-5 cm, 4 and 9 km from
Darlington Point; 511's records) and OzNet Murrumbidgee M5 (Balranald, 0-8 cm, 17 km from Sunraysia, on the same SLGA
topsoil). The other Australian draws with a share have no open in-situ record within 50 km.

The rule (ours), for each station and then each draw:
  1. The probe reads the wet range: a station's record counts from its start to the end of the last month in which
     it reads above its own soil's field capacity by volume (SLGA's drained upper limit at the point); after that
     month the probe is taken as capped, and a station that never reads above it is not used. Each station's months
     after the cut in which ERA5-Land at the plant passes the same field capacity are printed as the evidence (a
     0-5 cm probe that stays below field capacity through months that wet is not reading the topsoil's wet hours).
  2. On the counted hours 07:00-18:00 local with both a station value and ERA5-Land 0-7 cm at the plant (insitu_511's
     pairs, every counted station of the draw pooled): the station's share above the plant's own limit moisture
     unmapped (era5_site's 'theta': CRREL SR04-1 at VCI50 75.7 psi, by volume) and the ERA5-Land threshold matching
     it (insitu.matched: ERA5-Land's share over it equals the station's share). The limit -0.02 / +0.02 (a probe's
     accuracy) gives the matched thresholds 'high' / 'low' (more / less mud).
  3. The draw's share stands when the matched threshold lies in the chain's own band (492's threshold +-CHAIN_ERR
     0.026, the published low-high); else the matched threshold replaces 492's for that draw and the ten-year share
     is run again by typical.py's run_b5 (era5_site.py, unchanged) at the draw's committed site file, and the modules
     a day by typical.py's model. Nothing else changes; Bomen's threshold (0.293) is not touched.
"""

import csv
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import insitu  # noqa: E402  504's helpers: km, get, share, matched
import insitu_511  # noqa: E402  511's station records, ERA5-Land reader and pairs
import typical  # noqa: E402  the chain (run_b5, model, site files)

era5_site = typical.era5_site
era5_site.RCI.update(typical.RCI_MORE)
era5_site.ERA5_LAND.update(typical.TEXTURES)

S511 = {s["key"]: s for s in insitu_511.STATIONS}
M5 = dict(
    plant="AU-SUNRSF1",
    key="oznet-M5",
    network="OzNet",
    site="MURRUMBIDGEE",
    sid="M5",
    name="OzNet M5 Balranald",
    lat=-34.65837,
    lon=143.54863,
    tz="Australia/Sydney",
    utc_offset=10,
    depth="0-8 cm",
    step="hourly",
    top10=True,
    same_soil=True,
    sheet="30min Data",
    column="SM 0-8cm",
    start="2001-01-01",
    end="2014-12-31",
    soil=dict(
        text="SLGA 0-5 cm at the point: 23/13/65 clay/silt/sand -> USDA SCL, SC (the AU rule)",
        texture="SCL",
        uscs="SC",
        bd=1.37,
        fc=18.25,
        wp=9.49,
    ),
)
# Y2 and Y4: 511's records (2015-) and soils; ERA5-Land read from 2015 as insitu_511 does
STATIONS = [
    dict(S511["oznet-Y2"], start="2015-01-01", end=insitu_511.END),
    dict(S511["oznet-Y4"], start="2015-01-01", end=insitu_511.END),
    M5,
]


# ---- station records -------------------------------------------------------------------------------------------------


def fetch_oznet_m(s, cache):
    """30-minute 0-8 cm moisture (%v/v) from OzNet's seasonal processed .xls of a Murrumbidgee site (listed in
    mdbdata/jsonData.json), to hourly means (both half hours); logger time taken as AEST (UTC+10), as insitu_511."""
    try:
        import xlrd
    except ImportError:
        raise SystemExit("insitu_514.py: reading OzNet .xls needs xlrd (apt install python3-xlrd)")
    links = json.loads(insitu.get("https://www.oznet.org.au/mdbdata/jsonData.json"))["data"]
    urls = sorted(
        {
            re.search(r"href='([^']+)'", x["link"]).group(1)
            for x in links
            if x["site"] == s["site"] and x["station"] == s["sid"]
        }
    )
    os.makedirs(cache, exist_ok=True)
    acc = {}
    for u in urls:
        path = os.path.join(cache, os.path.basename(u))
        if not (os.path.exists(path) and os.path.getsize(path) > 10000):
            with open(path, "wb") as f:
                f.write(insitu.get(u))
            time.sleep(1)
        try:
            sh = xlrd.open_workbook(path).sheet_by_name(s["sheet"])
        except Exception as e:  # noqa: BLE001  a page in place of a workbook: skip it, say so
            print("  %s: %s" % (os.path.basename(u), e), file=sys.stderr)
            continue
        cols = [j for j, h in enumerate(sh.row_values(1)) if str(h).strip() == s["column"]]
        if not cols:
            print("  %s: no %s column" % (os.path.basename(u), s["column"]), file=sys.stderr)
            continue
        for r in range(2, sh.nrows):
            t, v = sh.cell_value(r, 0), sh.cell_value(r, cols[0])
            if not isinstance(t, float) or not isinstance(v, float) or not 0.0 < v < 80.0:
                continue
            stamp = xlrd.xldate_as_datetime(t, 0) - dt.timedelta(
                minutes=1
            )  # the 30 min ending at the stamp
            u_h = (stamp - dt.timedelta(hours=s["utc_offset"])).strftime("%Y-%m-%dT%H")
            acc.setdefault(u_h, {})[round(t * 48)] = v / 100.0  # one value a half hour
    return {k: sum(v.values()) / len(v) for k, v in acc.items() if len(v) >= 2}


# ---- ERA5-Land at the plant over the station's years ----------------------------------------------------------------


def era5_land(lat, lon, start, end, data):
    """Hourly ERA5-Land 0-7 and 7-28 cm at the point, UTC hours (Open-Meteo archive, no key)."""
    if start >= "2015-01-01":
        return insitu_511.era5_land(lat, lon, data)
    path = os.path.join(data, "insitu514_%.4f_%.4f_%s_%s.json" % (lat, lon, start, end))
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        url = (
            "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%s&end_date=%s"
            "&timezone=GMT&hourly=soil_moisture_0_to_7cm,soil_moisture_7_to_28cm&models=era5_land"
            % (lat, lon, start, end)
        )
        raw = insitu.get(url)
        json.loads(raw)
        with open(path, "wb") as f:
            f.write(raw)
    h = json.load(open(path))["hourly"]
    return {
        t[:13]: (a, b)
        for t, a, b in zip(h["time"], h["soil_moisture_0_to_7cm"], h["soil_moisture_7_to_28cm"])
        if a is not None and b is not None
    }


# ---- step 1: the months the probe reads the wet range ---------------------------------------------------------------


def wet_range(s, st, e5):
    """(last counted month or None, months by month: (station max, ERA5-Land max at the plant), the evidence)."""
    fc = s["soil"]["fc"] / 100.0 * s["soil"]["bd"]
    months = {}
    for k, v in st.items():
        m = months.setdefault(k[:7], [0.0, 0.0])
        m[0] = max(m[0], v)
        if k in e5:
            m[1] = max(m[1], e5[k][0])
    over = [m for m in sorted(months) if months[m][0] > fc]
    last = over[-1] if over else None
    after = [m for m in sorted(months) if (last is None or m > last)]
    missed = [m for m in after if months[m][1] > fc]
    return dict(
        fc=fc,
        last=last,
        months=len(months),
        counted=sum(1 for m in months if last and m <= last),
        first=min(months),
        end=max(months),
        max_after=max((months[m][0] for m in after), default=None),
        e5_max_after=max((months[m][1] for m in after), default=None),
        missed=missed,
        max_counted=max((months[m][0] for m in months if last and m <= last), default=None),
    )


# ---- steps 2 and 3 ---------------------------------------------------------------------------------------------------


def compare(data):
    res = json.load(open(os.path.join(HERE, "results.json")))
    plants = {p["id"]: p for p in res["plants"]}
    stations, draws = [], {}
    for s in STATIONS:
        p = plants[s["plant"]]
        st = insitu_511.read_station(s)
        e5 = era5_land(
            p["lat"], p["lon"], max(s["start"], min(st)[:10]), min(s["end"], max(st)[:10]), data
        )
        w = wet_range(s, st, e5)
        pairs = insitu_511.pairs_of(s, st, e5)
        kept = [x for x in pairs if w["last"] and x[3][:7] <= w["last"]]
        row = dict(
            station=s["name"],
            key=s["key"],
            plant=p["id"],
            depth=s["depth"],
            soil=s["soil"]["text"],
            km=insitu.km((p["lat"], p["lon"]), (s["lat"], s["lon"])),
            n_all=len(pairs),
            n=len(kept),
            **w,
        )
        for tag, xs in (("all", pairs), ("kept", kept)):
            if xs:
                sv, ev = [x[0] for x in xs], [x[1] for x in xs]
                row[tag] = dict(
                    n=len(xs),
                    years=len({x[3] for x in xs}) / 365.25,
                    period="%s to %s" % (min(x[3] for x in xs), max(x[3] for x in xs)),
                    st_mean=sum(sv) / len(sv),
                    e5_mean=sum(ev) / len(ev),
                    bias=sum(a - b for a, b in zip(ev, sv)) / len(sv),
                    st_share=insitu.share(sv, p["theta_limit"]),
                    era5_share=insitu.share(ev, p["mid_thr"]),
                    matched=insitu.matched(ev, insitu.share(sv, p["theta_limit"])),
                )
        stations.append(row)
        draws.setdefault(p["id"], []).extend(kept)
    out = {}
    for pid, kept in draws.items():
        p = plants[pid]
        d = dict(
            id=pid,
            name=p["name"],
            state=p["state"],
            stations=[r["station"] for r in stations if r["plant"] == pid and r["n"]],
            limit=p["theta_limit"],
            was_thr=p["mid_thr"],
            band=[p["high_thr"], p["low_thr"]],
            was_pct=p["mid_pct"],
            was_modules=p["modules"],
            hours_weather=p["hours_weather"],
        )
        if not kept:
            d["verdict"] = "no station reads the wet range: nothing to compare, nothing changed"
            out[pid] = d
            continue
        sv, ev = [x[0] for x in kept], [x[1] for x in kept]
        lim = p["theta_limit"]
        d.update(
            n=len(kept),
            st_share=insitu.share(sv, lim),
            era5_share=insitu.share(ev, p["mid_thr"]),
            st_share_lo=insitu.share(sv, lim - 0.02),
            st_share_hi=insitu.share(sv, lim + 0.02),
        )
        d["matched"] = round(insitu.matched(ev, d["st_share"]), 3)
        d["matched_low"] = round(
            insitu.matched(ev, d["st_share_hi"]), 3
        )  # the limit +0.02: less mud
        d["matched_high"] = round(
            insitu.matched(ev, d["st_share_lo"]), 3
        )  # the limit -0.02: more mud
        by_year = {}
        for x in kept:
            by_year.setdefault(x[3][:4], []).append(x)
        d["by_year"] = {
            y: dict(
                n=len(v),
                matched=round(
                    insitu.matched([x[1] for x in v], insitu.share([x[0] for x in v], lim)), 3
                ),
            )
            for y, v in sorted(by_year.items())
        }
        d["stands"] = p["high_thr"] <= d["matched"] <= p["low_thr"]
        d["verdict"] = (
            "stands: the matched threshold %.3f lies in the chain's band %.3f-%.3f"
            if d["stands"]
            else "corrected: the matched threshold %.3f lies outside the chain's band %.3f-%.3f"
        ) % (d["matched"], p["high_thr"], p["low_thr"])
        out[pid] = d
    return res, stations, out


def rerun(pid, d, data):
    """The draw's ten-year share at the matched threshold (typical.py's run_b5 on its committed site file)."""
    pause = float(os.environ.get("TYPICAL_PAUSE", "20"))
    sf = json.load(open(os.path.join(HERE, "sites", pid + ".json")))
    e, s = os.path.join(data, pid + ".era5.json"), os.path.join(data, pid + ".sm.json")
    u1, u2 = typical.urls(sf)
    typical.fetch(u1, e, pause)
    typical.fetch(u2, s, pause)
    slt = json.load(open(os.path.join(HERE, "era5_slt.json")))
    tex, _, how = typical.texture(s, slt[pid]["slt"])
    sf["soil"]["era5_land_texture"] = {"value": tex, "basis": "derived", "source": how}
    path = os.path.join(tempfile.mkdtemp(), pid + ".json")
    json.dump(sf, open(path, "w"), indent=1)
    base, _ = typical.run_b5(path, e, s)  # 492's chain again: must give the committed share
    thr = dict(mid=d["matched"], low=d["matched_low"], high=d["matched_high"])
    x, _ = typical.run_b5(path, e, s, threshold=thr)
    row = dict(
        x,
        id=pid,
        group="au_insitu",
        era5_class=tex,
        rerun_492_pct=base["mid_pct"],
        was_pct=d["was_pct"],
        was_thr=d["was_thr"],
        was_modules=d["was_modules"],
        stations=d["stations"],
        matched=d["matched"],
        rule="insitu_514.py: ERA5-Land threshold matched to %s while its probe reads the wet range"
        % " + ".join(d["stations"]),
    )
    row["modules"], row["hours"], _ = typical.model(row["hours_weather"], row["mid_pct"])
    return row


def report(stations, draws, rows):
    out = [
        "| station (soil at its point) | draw | km | depth | months logged | field capacity by volume | last month "
        "over it (max then) | after it: station max / ERA5-Land max (months ERA5-Land over it) | hours 07-18 "
        "compared: all / counted | counted period (years) | bias ERA5-Land minus station: all / counted | "
        "station over the plant's limit: all / counted | ERA5-Land over 492's threshold: counted | matched "
        "threshold: all / counted |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in stations:
        a, k = r.get("all"), r.get("kept")
        out.append(
            "| %s (%s) | %s | %.0f | %s | %d (%s to %s) | %.3f | %s | %s | %d / %d | %s | %s | %s | %s | %s |"
            % (
                r["station"],
                r["soil"],
                r["plant"],
                r["km"],
                r["depth"],
                r["months"],
                r["first"],
                r["end"],
                r["fc"],
                "%s (%.3f)" % (r["last"], r["max_counted"])
                if r["last"]
                else "never (max %.3f)" % r["max_after"],
                "%.3f / %.3f (%d)" % (r["max_after"], r["e5_max_after"], len(r["missed"]))
                if r["max_after"] is not None
                else "-",
                r["n_all"],
                r["n"],
                "%s (%.2f)" % (k["period"], k["years"]) if k else "-",
                "%+.3f / %s" % (a["bias"], "%+.3f" % k["bias"] if k else "-"),
                "%.1f %% / %s" % (a["st_share"], "%.1f %%" % k["st_share"] if k else "-"),
                "%.1f %%" % k["era5_share"] if k else "-",
                "%.3f / %s" % (a["matched"], "%.3f" % k["matched"] if k else "-"),
            )
        )
    out.append(
        "\n| draw | stations counted | plant's limit | 492's threshold (band) | station over the limit "
        "(-0.02 / +0.02) | ERA5-Land over 492's threshold, same hours | matched threshold (high / low) | "
        "matched by year | verdict | ten-year mud % of hours worked: 492 -> this (low-high) | modules a day |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for pid, d in draws.items():
        r = rows.get(pid)
        out.append(
            "| %s, %s | %s | %.3f | %.3f (%.3f-%.3f) | %s | %s | %s | %s | %s | %s | %s |"
            % (
                d["name"],
                d["state"],
                ", ".join(d["stations"]) or "-",
                d["limit"],
                d["was_thr"],
                *d["band"],
                "%.1f %% (%.1f / %.1f)" % (d["st_share"], d["st_share_lo"], d["st_share_hi"])
                if "n" in d
                else "-",
                "%.1f %%" % d["era5_share"] if "n" in d else "-",
                "%.3f (%.3f / %.3f)" % (d["matched"], d["matched_high"], d["matched_low"])
                if "n" in d
                else "-",
                ", ".join("%s %.3f" % (y, v["matched"]) for y, v in d.get("by_year", {}).items())
                or "-",
                d["verdict"],
                "%.2f -> **%.2f** (%.2f-%.2f)"
                % (d["was_pct"], r["mid_pct"], r["low_pct"], r["high_pct"])
                if r
                else "%.2f (unchanged)" % d["was_pct"],
                "%.1f -> **%.1f**" % (d["was_modules"], r["modules"])
                if r
                else "%.1f" % d["was_modules"],
            )
        )
    for pid, r in rows.items():
        out.append(
            "\n%s: 492's chain run again here gives %.2f %% (committed %.2f %%)."
            % (pid, r["rerun_492_pct"], r["was_pct"])
        )
    return "\n".join(out)


def au_quantiles(res, rows):
    """Australia's MW-weighted mud % and modules a day at P25 / median / P75 by results.json's committed modules,
    before and after (site/site_regions.py publishes them by the tree's model)."""
    cor = res.get("corrected", {}).get("plants", {})
    out = []
    for label, take in (("before", {}), ("after", rows)):
        mud, mod = [], []
        for p in res["plants"]:
            if p["country"] != "AU":
                continue
            src = take.get(p["id"]) or (
                cor[p["id"]] if cor.get(p["id"], {}).get("group") == "au_bore" else p
            )
            if "mid_pct" in src:
                mud.append((src["mid_pct"], p["step_mw"]))
                mod.append((src["modules"], p["step_mw"]))
        out.append(
            "Australia %s: mud %s %%, modules a day %s (P25 / median / P75; %d draws)"
            % (
                label,
                " / ".join("%.1f" % typical.wq(mud, q) for q in (0.25, 0.5, 0.75)),
                " / ".join("%.0f" % typical.wq(mod, q) for q in (0.25, 0.5, 0.75)),
                len(mod),
            )
        )
    return "\n".join(out)


LA_JUNTA = dict(
    name="USCRN La Junta 17 WSW (CO)",
    wban="03063",
    file="CO_La_Junta_17_WSW",
    lat=37.86,
    lon=-103.82,
    tz="America/Denver",
    soil=dict(
        text="SSURGO 94736 (MaB) Manvel silt loam, dry, A 0-18 cm: SIL, CL (22 % clay)",
        uscs="CL",
        bd=1.35,
        fc=28.8,
        wp=13.7,
    ),
)


def r5():
    """Thunder Wolf (US-404622): USCRN La Junta 17 WSW's 5 cm moisture (SOIL_MOISTURE_5, hour ending UTC) over the
    07-18 local hours of 2015-24, against its own soil's limit (era5_site's CL relation, unmapped) and Thunder Wolf's.
    Not a correction: the station is 60 km away on another soil (R5 corrects only on like-soil evidence)."""
    s = LA_JUNTA
    tz = typical.TZ["CO"]
    from zoneinfo import ZoneInfo

    vals, top = [], {}
    for y in range(2015, 2025):
        url = "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/%d/CRNH0203-%d-%s.txt" % (
            y,
            y,
            s["file"],
        )
        for line in insitu.get(url).decode().splitlines():
            f = line.split()
            v = float(f[28])
            if not 0.0 <= v <= 0.6:
                continue
            t = dt.datetime.strptime(f[1] + f[2], "%Y%m%d%H%M").replace(
                tzinfo=dt.timezone.utc
            ) - dt.timedelta(hours=1)
            top[y] = max(top.get(y, 0.0), v)
            if 7 <= t.astimezone(ZoneInfo(tz)).hour < 18:
                vals.append(v)
    res = json.load(open(os.path.join(HERE, "results.json")))
    p = {x["id"]: x for x in res["plants"]}["US-404622"]
    own = era5_site.mud_threshold(insitu_511.soil_block(s, p["era5_class"]))
    fc = s["soil"]["fc"] / 100.0 * s["soil"]["bd"]
    print(
        "%s, %.0f km from %s; station soil %s; plant soil %s, %s"
        % (
            s["name"],
            insitu.km((p["lat"], p["lon"]), (s["lat"], s["lon"])),
            p["name"],
            s["soil"]["text"],
            p["texture"],
            p["uscs"],
        )
    )
    print(
        "5 cm, 07-18 local, 2015-24: %d hours; mean %.3f, P90 %.3f, max %.3f; yearly max %s"
        % (
            len(vals),
            sum(vals) / len(vals),
            insitu.matched(vals, 10),
            max(vals),
            ", ".join("%d %.3f" % kv for kv in sorted(top.items())),
        )
    )
    print(
        "its own soil: limit %.3f (wilting point %.3f, field capacity %.3f): station over it %.1f %% "
        "(-0.02 / +0.02: %.1f / %.1f %%); over field capacity %.1f %%"
        % (
            own["theta"],
            own["wp"],
            own["fc"],
            insitu.share(vals, own["theta"]),
            insitu.share(vals, own["theta"] - 0.02),
            insitu.share(vals, own["theta"] + 0.02),
            insitu.share(vals, fc),
        )
    )
    print(
        "Thunder Wolf: limit %.3f (wilting point %.3f), 492's ERA5-Land threshold %.3f, share %.2f %%; this "
        "station over the plant's limit %.1f %%"
        % (
            p["theta_limit"],
            p["wp"],
            p["mid_thr"],
            p["mid_pct"],
            insitu.share(vals, p["theta_limit"]),
        )
    )
    print("Verdict: not tested and not corrected (60 km, another soil); see check_514.md.")
    return 0


def main(argv):
    if argv and argv[0] == "--r5":
        return r5()
    if argv and argv[0] == "--fetch-stations":
        cache = (
            argv[1]
            if len(argv) > 1
            else os.path.join(tempfile.gettempdir(), "site-typical-oznet-m")
        )
        rec = fetch_oznet_m(M5, cache)
        insitu_511.write_station(M5, rec)
        print("%s: %d hourly values, %s to %s" % (M5["key"], len(rec), min(rec), max(rec)))
        return 0
    data = argv[0] if argv else os.path.join(tempfile.gettempdir(), "site-typical-era5")
    os.makedirs(data, exist_ok=True)
    res, stations, draws = compare(data)
    rows = {
        pid: rerun(pid, d, data) for pid, d in draws.items() if "stands" in d and not d["stands"]
    }
    for pid, r in rows.items():
        if abs(r["rerun_492_pct"] - r["was_pct"]) > 0.5:
            raise SystemExit(
                "insitu_514.py: %s: 492's chain gives %.2f %% here, committed %.2f %%: the ERA5 read "
                "is not the committed one" % (pid, r["rerun_492_pct"], r["was_pct"])
            )
    print(report(stations, draws, rows))
    print("\n" + au_quantiles(res, rows))
    res["insitu"] = dict(
        task=514,
        rule=__doc__.split("The rule (ours), for each station and then each draw:")[1].strip(),
        plants=rows,
        checked={pid: {k: v for k, v in d.items() if k != "by_year"} for pid, d in draws.items()},
    )
    with open(os.path.join(HERE, "results.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(HERE, "insitu", "insitu_514.json"), "w", newline="\n") as f:
        json.dump(dict(stations=stations, draws=draws), f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
