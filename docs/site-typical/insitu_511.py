"""Task 511: ERA5-Land's topsoil moisture against in-situ moisture near the dry-group draws (US West, Texas and the
Southeast) and near Darlington Point (AU), as insitu.py (task 504) did for the Midwest.

    python3 -I docs/site-typical/insitu_511.py [DATA_DIR]        the comparison table, from the committed station
                                                                  records insitu/*.csv.gz (ERA5-Land fetched once from
                                                                  Open-Meteo into DATA_DIR, not committed; ~1 min)
    python3 -I docs/site-typical/insitu_511.py --fetch-stations [CACHE_DIR]   fetch the station records again (OzNet's
                                                                  quarterly .xls need python3-xlrd; CACHE_DIR keeps them)

Every in-situ record without a key within 50 km of a dry draw with a nonzero share was searched (check_511.md lists
the searches); what was found and used (STATIONS, ours to list; each station's soil by SSURGO or SLGA at its point):
  - NRCS SCAN 2199 Riesel (TX), hourly 5 cm, 26 km from Waco Solar: the only Texas record in reach (its soil is a
    silty clay where the plant's is a fine sandy loam);
  - Georgia AEMN Byron and Vidalia, the Southeast's only records in reach: one sensor at 30 cm (12 in), and the open
    pages give only the daily means of the last year (content=YG), so the comparison there is daily and at 30 cm;
  - OzNet Y2 and Y4 (Yanco), 20-minute 0-5 cm, 4 and 9 km from Darlington Point (R4).
For each station, the hours 07:00-18:00 local (the reference's hours, as typical.py runs the sample) with both a station
value and ERA5-Land, or for a daily station the local days (24 h means of ERA5-Land), are compared:
  - bias: ERA5-Land 0-7 cm minus the station (m3/m3); for the 30 cm sensor also ERA5-Land's 7-28 cm layer;
  - shares above a threshold: ERA5-Land over 492's threshold for the plant (era5_site.mud_threshold: the CRREL SR04-1
    limit at VCI50 75.7 psi mapped into ERA5-Land's texture class), which is what the published share counts; the
    station over the plant's own limit unmapped (and +-0.02, a sensor's accuracy) and over its own soil's limit;
  - the chain at the station's soil: ERA5-Land over the threshold 492's chain gives the station's own soil in the
    plant's ERA5-Land class. Against the station over its own soil's limit, this checks the chain itself where the
    station's soil differs from the plant's (as at Riesel);
  - the matched threshold: the ERA5-Land value whose share equals the station's share at the plant's limit.
"""

import csv
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import time
import urllib.parse
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import insitu  # noqa: E402  504's helpers: km, get, share, matched
import typical  # noqa: E402  the chain's relations (RCI_MORE) and ERA5-Land's classes (TEXTURES)

era5_site = typical.era5_site
era5_site.RCI.update(typical.RCI_MORE)
era5_site.ERA5_LAND.update(typical.TEXTURES)

END = "2026-12-04"  # the last whole day Open-Meteo's ERA5-Land had when the station records were fetched
UA = insitu.UA

STATIONS = [
    dict(
        plant="US-405984",
        key="scan-2199",
        network="NRCS SCAN",
        sid="2199:TX:SCAN",
        name="SCAN 2199 Riesel TX",
        lat=31.47914,
        lon=-96.88173,
        start="2014-09-16",
        tz="America/Chicago",
        utc_offset=-6,
        depth="5 cm",
        step="hourly",
        top10=True,
        same_soil=False,
        soil=dict(
            text="SSURGO 365457 (38) Lott silty clay, H1 0-38 cm: SIC, CL (CH/CL; 42.5 % clay)",
            texture="SIC",
            uscs="CL",
            bd=1.30,
            fc=31.6,
            wp=24.2,
        ),
    ),
    dict(
        plant="US-402512",
        key="aemn-BYRON",
        network="Georgia AEMN",
        sid="BYRON",
        name="AEMN Byron GA",
        lat=32.65755,
        lon=-83.73745,
        tz="America/New_York",
        depth="30 cm (12 in)",
        step="daily",
        top10=False,
        same_soil=True,
        soil=dict(
            text="SSURGO 325917 (NgA) Norfolk loamy fine sand, Ap 0-15 cm: LFS, SC-SM",
            texture="LFS",
            uscs="SC-SM",
            bd=1.57,
            fc=17.5,
            wp=7.8,
        ),
    ),
    dict(
        plant="US-406954",
        key="aemn-VIDALIA",
        network="Georgia AEMN",
        sid="VIDALIA",
        name="AEMN Vidalia GA",
        lat=32.14,
        lon=-82.34511,
        tz="America/New_York",
        depth="30 cm (12 in)",
        step="daily",
        top10=False,
        same_soil=True,
        soil=dict(
            text="SSURGO 326067 (TqA) Tifton loamy sand, Apc 0-28 cm: LS, SM (SP-SM/SM)",
            texture="LS",
            uscs="SM",
            bd=1.63,
            fc=14.0,
            wp=5.4,
        ),
    ),
    dict(
        plant="AU-DARLSF1",
        key="oznet-Y2",
        network="OzNet",
        sid="Y2",
        name="OzNet Y2 Yanco",
        lat=-34.65478,
        lon=146.11028,
        tz="Australia/Sydney",
        utc_offset=10,
        depth="0-5 cm",
        step="hourly",
        top10=True,
        same_soil=True,
        soil=dict(
            text="SLGA 0-5 cm at the point: 27/15/58 clay/silt/sand -> USDA SCL, SC (the AU rule)",
            texture="SCL",
            uscs="SC",
            bd=1.34,
            fc=21.64,
            wp=11.94,
        ),
    ),
    dict(
        plant="AU-DARLSF1",
        key="oznet-Y4",
        network="OzNet",
        sid="Y4",
        name="OzNet Y4 Yanco",
        lat=-34.71943,
        lon=146.02003,
        tz="Australia/Sydney",
        utc_offset=10,
        depth="0-5 cm",
        step="hourly",
        top10=True,
        same_soil=True,
        soil=dict(
            text="SLGA 0-5 cm at the point: 26/14/60 clay/silt/sand -> USDA SCL, SC (the AU rule)",
            texture="SCL",
            uscs="SC",
            bd=1.30,
            fc=22.31,
            wp=10.77,
        ),
    ),
]


# ---- station records -------------------------------------------------------------------------------------------------


def fetch_scan(s):
    """Hourly SMS at -2 in (5 cm), % by volume, from the NRCS AWDB REST API (no key); hours in local standard time."""
    out = {}
    y = int(s["start"][:4])
    while y <= int(END[:4]):
        url = (
            "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets=%s&elements=SMS:-2:1"
            "&duration=HOURLY&beginDate=%d-01-01&endDate=%d-12-31%%2023:59" % (s["sid"], y, y + 1)
        )
        for e in json.loads(insitu.get(url))[0].get("data", []):
            for x in e["values"]:
                v = x.get("value")
                if v is not None and 0.0 < v < 80.0:
                    t = dt.datetime.fromisoformat(x["date"]) - dt.timedelta(hours=s["utc_offset"])
                    out[t.strftime("%Y-%m-%dT%H")] = v / 100.0
        y += 2
        time.sleep(2)
    return out


def fetch_aemn(s):
    """Daily mean soil moisture (one sensor, 12 in) of the last year, from the station's daily graph page."""
    today = dt.date.today()
    f = {
        "fromDate": (today - dt.timedelta(days=366)).strftime("%b-%d-%Y"),
        "toDate": (today - dt.timedelta(days=1)).strftime("%b-%d-%Y"),
        "Unit": "Metric",
        "submitted": "true",
    }
    text = insitu.get(
        "http://weather.uga.edu/index.php?content=YG&site=%s" % s["sid"],
        urllib.parse.urlencode(f).encode(),
    ).decode("latin-1")
    days = re.search(r"categories: \[([^\]]*)\]", text).group(1).replace("'", "").split(",")
    vals = re.search(r"SoilMoisture = \[([^\]]*)\]", text).group(1).split(",")
    out = {}
    for d, v in zip(days, vals):
        if d.strip() and v.strip() not in ("", "null") and 0.0 < float(v) < 80.0:
            out[dt.datetime.strptime(d.strip(), "%b-%d-%Y").strftime("%Y-%m-%d")] = float(v) / 100.0
    return out


def fetch_oznet(s, cache):
    """20-minute 0-5 cm moisture (%v/v, 'averaged over 20 minutes prior to time stamp') from OzNet's quarterly
    processed .xls (listed in mdbdata/jsonData.json), to hourly means; logger time taken as AEST (UTC+10)."""
    try:
        import xlrd
    except ImportError:
        raise SystemExit("insitu_511.py: reading OzNet .xls needs xlrd (apt install python3-xlrd)")
    links = json.loads(insitu.get("https://www.oznet.org.au/mdbdata/jsonData.json"))["data"]
    urls = sorted(
        {
            re.search(r"href='([^']+)'", x["link"]).group(1)
            for x in links
            if x["site"] == "YANCO" and x["station"] == s["sid"] and x["year"] >= "2015"
        }
    )
    os.makedirs(cache, exist_ok=True)
    acc = {}
    for u in urls:
        path = os.path.join(cache, os.path.basename(u))
        if not (os.path.exists(path) and os.path.getsize(path) > 100000):
            with open(path, "wb") as f:
                f.write(insitu.get(u))
            time.sleep(1)
        try:
            sh = xlrd.open_workbook(path).sheet_by_name("20min Data")
        except Exception as e:  # noqa: BLE001  a page in place of a workbook: skip it, say so
            print("  %s: %s" % (os.path.basename(u), e), file=sys.stderr)
            continue
        col = [j for j, h in enumerate(sh.row_values(1)) if "0-5" in str(h)][0]
        for r in range(3, sh.nrows):
            t, v = sh.cell_value(r, 0), sh.cell_value(r, col)
            if not isinstance(t, float) or not isinstance(v, float) or not 0.0 < v < 80.0:
                continue
            stamp = xlrd.xldate_as_datetime(t, 0) - dt.timedelta(
                minutes=1
            )  # the 20 min ending at the stamp
            u_h = (stamp - dt.timedelta(hours=s["utc_offset"])).strftime("%Y-%m-%dT%H")
            acc.setdefault(u_h, []).append(v / 100.0)
    return {k: sum(v) / len(v) for k, v in acc.items() if len(v) >= 2}


def path_of(s):
    return os.path.join(HERE, "insitu", s["key"] + ".csv.gz")


def write_station(s, rec):
    buf = io.StringIO()
    buf.write(
        "# %s %s (%.5f, %.5f), %s volumetric soil moisture m3/m3, %s; %s\n"
        % (
            s["network"],
            s["sid"],
            s["lat"],
            s["lon"],
            s["depth"],
            s["step"],
            "hour start in UTC" if s["step"] == "hourly" else "local date, daily mean",
        )
    )
    buf.write("%s,theta\n" % ("utc_hour" if s["step"] == "hourly" else "local_date"))
    for k in sorted(rec):
        buf.write("%s,%.4f\n" % (k, rec[k]))
    with gzip.GzipFile(path_of(s), "wb", mtime=0) as f:
        f.write(buf.getvalue().encode())


def read_station(s):
    with gzip.open(path_of(s), "rt") as f:
        return {
            r[0]: float(r[1])
            for r in csv.reader(x for x in f if not x.startswith("#"))
            if r[0] not in ("utc_hour", "local_date")
        }


# ---- ERA5-Land -------------------------------------------------------------------------------------------------------


def era5_land(lat, lon, data):
    """Hourly ERA5-Land 0-7 and 7-28 cm at the point, 2015-01-01 to END (Open-Meteo archive, no key), UTC hours."""
    path = os.path.join(data, "insitu511_%.4f_%.4f.json" % (lat, lon))
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        url = (
            "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=2015-01-01"
            "&end_date=%s&timezone=GMT&hourly=soil_moisture_0_to_7cm,soil_moisture_7_to_28cm&models=era5_land"
            % (lat, lon, END)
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


# ---- the comparison --------------------------------------------------------------------------------------------------


def soil_block(s, era5_class):
    """era5_site's soil block for the station's own soil, in the plant's ERA5-Land class."""
    v = lambda x: {"value": x}  # noqa: E731
    so = s["soil"]
    return {
        "uscs": v(so["uscs"]),
        "era5_land_texture": v(era5_class),
        "bulk_density_g_cm3": v(so["bd"]),
        "field_capacity_pct": v(so["fc"]),
        "wilting_point_pct": v(so["wp"]),
    }


def pairs_of(s, st, e5):
    tz = ZoneInfo(s["tz"])
    out = []
    if s["step"] == "hourly":
        for k, v in st.items():
            if k not in e5:
                continue
            loc = (
                dt.datetime.strptime(k, "%Y-%m-%dT%H")
                .replace(tzinfo=dt.timezone.utc)
                .astimezone(tz)
            )
            if 7 <= loc.hour < 18:
                a, b = e5[k]
                out.append((v, a, b, loc.strftime("%Y-%m-%d")))
        return out
    days = {}
    for k, (a, b) in e5.items():
        loc = dt.datetime.strptime(k, "%Y-%m-%dT%H").replace(tzinfo=dt.timezone.utc).astimezone(tz)
        days.setdefault(loc.strftime("%Y-%m-%d"), []).append((a, b))
    for d, v in st.items():
        x = days.get(d)
        if x and len(x) >= 23:
            out.append((v, sum(p[0] for p in x) / len(x), sum(p[1] for p in x) / len(x), d))
    return out


def compare(data):
    res = json.load(open(os.path.join(HERE, "results.json")))
    b504 = round(
        sum(r["bias"] for r in json.load(open(os.path.join(HERE, "insitu", "insitu.json")))) / 3, 3
    )
    plants = {p["id"]: p for p in res["plants"]}
    rows = []
    for s in STATIONS:
        p = plants[s["plant"]]
        pairs = pairs_of(s, read_station(s), era5_land(p["lat"], p["lon"], data))
        sv, ev, ev28 = [x[0] for x in pairs], [x[1] for x in pairs], [x[2] for x in pairs]
        days = sorted({x[3] for x in pairs})
        own = era5_site.mud_threshold(soil_block(s, p["era5_class"]))
        lim_p, lim_o = p["theta_limit"], own["theta"]
        st_sh = insitu.share(sv, lim_p)
        m = insitu.matched(ev, st_sh)
        porosity = 1 - s["soil"]["bd"] / 2.65
        band = (p["high_thr"], p["low_thr"])  # the chain's own +-CHAIN_ERR, the published low-high
        if not s["same_soil"]:
            verdict = "no test of the draw: the station is on another soil"
        elif band[0] <= m <= band[1]:
            verdict = "stands: the matched threshold lies in the chain's band %.3f-%.3f" % band
        else:
            verdict = (
                "does not stand: the matched threshold lies outside the chain's band %.3f-%.3f"
                % band
            )
        rows.append(
            dict(
                verdict=verdict,
                band=list(band),
                plant=p["name"],
                plant_id=p["id"],
                state=p["state"],
                plant_soil="%s, %s" % (p["texture"].split(" ")[0], p["uscs"]),
                era5_class=p["era5_class"],
                station=s["name"],
                station_soil=s["soil"]["text"],
                step=s["step"],
                km=insitu.km((p["lat"], p["lon"]), (s["lat"], s["lon"])),
                depth=s["depth"],
                top10=s["top10"],
                period="%s to %s" % (days[0], days[-1]),
                years=len(days) / 365.25,
                n=len(pairs),
                era5_mean=sum(ev) / len(ev),
                st_mean=sum(sv) / len(sv),
                bias=sum(a - b for a, b in zip(ev, sv)) / len(sv),
                bias28=sum(a - b for a, b in zip(ev28, sv)) / len(sv),
                era5_thr=p["mid_thr"],
                lim_plant=lim_p,
                lim_own=lim_o,
                chain_own_thr=own["mid"],
                era5_share=insitu.share(ev, p["mid_thr"]),
                st_share=st_sh,
                st_share_lo=insitu.share(sv, lim_p - 0.02),
                st_share_hi=insitu.share(sv, lim_p + 0.02),
                st_share_own=insitu.share(sv, lim_o),
                st_own_lo=insitu.share(sv, lim_o - 0.02),
                st_own_hi=insitu.share(sv, lim_o + 0.02),
                chain_own=insitu.share(ev, own["mid"]),
                share_492=p["mid_pct"],
                b504=b504,
                c504_plant=insitu.share(ev, lim_p + b504),
                c504_own=insitu.share(ev, lim_o + b504),
                matched=m,
                shift=m - p["mid_thr"],
                above_porosity=insitu.share(sv, porosity),
                st_p10=insitu.matched(sv, 90),
                st_p90=insitu.matched(sv, 10),
                e5_p10=insitu.matched(ev, 90),
                e5_p90=insitu.matched(ev, 10),
            )
        )
    return rows


def table(rows):
    out = [
        "| draw (soil; ERA5-Land class) | station (soil at its point) | distance km | depth, step | period (years; "
        "hours 07-18 or days with both) | mean theta ERA5-Land 0-7 / station | bias ERA5-Land 0-7 minus station "
        "(7-28 cm for the 30 cm sensor) | P10-P90 ERA5-Land / station | threshold 492 (ERA5-Land) / plant's limit "
        "/ station soil's limit | **share above threshold: ERA5-Land (492) / station (plant's limit)** | station "
        "at the plant's limit -0.02 / +0.02 | the chain at the station's soil: ERA5-Land / station (own limit; "
        "-0.02 / +0.02) | 504's corrected chain (limit unmapped + 504's bias): ERA5-Land at the plant's limit / "
        "at the station soil's limit | 492's share (10 y, hours worked) | ERA5-Land threshold matching the station (shift) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        out.append(
            "| %s, %s (%s; %s) | %s (%s) | %.0f | %s, %s | %s (%.2f; %d) | %.3f / %.3f | %+.3f%s | "
            "%.3f-%.3f / %.3f-%.3f | %.3f / %.3f / %.3f | **%.1f %%** / **%.1f %%** | %.1f / %.1f %% | "
            "%.1f %% / %.1f %% (%.1f / %.1f) | %.1f %% / %.1f %% | %.2f %% | %.3f (%+.3f) |"
            % (
                r["plant"],
                r["state"],
                r["plant_soil"],
                r["era5_class"],
                r["station"],
                r["station_soil"],
                r["km"],
                r["depth"],
                r["step"],
                r["period"],
                r["years"],
                r["n"],
                r["era5_mean"],
                r["st_mean"],
                r["bias"],
                "" if r["top10"] else " (%+.3f)" % r["bias28"],
                r["e5_p10"],
                r["e5_p90"],
                r["st_p10"],
                r["st_p90"],
                r["era5_thr"],
                r["lim_plant"],
                r["lim_own"],
                r["era5_share"],
                r["st_share"],
                r["st_share_lo"],
                r["st_share_hi"],
                r["chain_own"],
                r["st_share_own"],
                r["st_own_lo"],
                r["st_own_hi"],
                r["c504_plant"],
                r["c504_own"],
                r["share_492"],
                r["matched"],
                r["shift"],
            )
        )
    out.append(
        "\nVerdict by draw (a share stands when the ERA5-Land threshold matching the station lies within the "
        "chain's own band, its threshold +-%.3f, the published low-high range):"
        % era5_site.CHAIN_ERR
    )
    for r in rows:
        out.append(
            "- %s, by %s: %s (matched %.3f)."
            % (r["plant"], r["station"], r["verdict"], r["matched"])
        )
    out.append(
        "\nStation readings above their soil's porosity (1 - bulk density / 2.65): "
        + "; ".join("%s %.1f %%" % (r["station"], r["above_porosity"]) for r in rows)
        + "."
    )
    return "\n".join(out)


def main(argv):
    if argv and argv[0] == "--fetch-stations":
        cache = argv[1] if len(argv) > 1 else os.path.join("/tmp", "site-typical-oznet")
        os.makedirs(os.path.join(HERE, "insitu"), exist_ok=True)
        for s in STATIONS:
            rec = (
                {"NRCS SCAN": fetch_scan, "Georgia AEMN": fetch_aemn}[s["network"]](s)
                if s["network"] != "OzNet"
                else fetch_oznet(s, cache)
            )
            write_station(s, rec)
            print(
                "%s: %d %s values, %s to %s" % (s["key"], len(rec), s["step"], min(rec), max(rec))
            )
        return 0
    data = argv[0] if argv else os.path.join("/tmp", "site-typical-era5")
    os.makedirs(data, exist_ok=True)
    rows = compare(data)
    print(table(rows))
    with open(os.path.join(HERE, "insitu", "insitu_511.json"), "w", newline="\n") as f:
        json.dump(rows, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
