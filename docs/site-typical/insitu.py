"""Task 504: ERA5-Land's topsoil moisture against in-situ moisture near the Midwest draws of task 492 (R1).

    python3 -I docs/site-typical/insitu.py [DATA_DIR]            the R1 table (station data committed in insitu/;
                                                                  ERA5-Land fetched once into DATA_DIR, ~1 min)
    python3 -I docs/site-typical/insitu.py --fetch-stations       fetch the stations' hourly records again

For each station (STATIONS: within 50 km of the plant, on the plant's USDA texture by SSURGO at the station's point),
the hours 07:00-18:00 local (the reference's hours, every day, as typical.py runs the sample) on which both the
station and ERA5-Land have a value are compared:
  - bias: ERA5-Land's 0-7 cm theta minus the station's theta (m3/m3), mean over those hours; for a 0-30 cm probe also
    ERA5-Land's 0-28 cm (layers 0-7 and 7-28 by thickness) against it, which is the like-for-like depth;
  - share above the threshold: ERA5-Land's hours over the plant's mud threshold of 492 (era5_site.mud_threshold: the
    CRREL SR04-1 limit moisture at VCI50 75.7 psi, by volume at the plant's bulk density, mapped into ERA5-Land's
    texture between wilting point and field capacity), and the station's hours over the same limit unmapped (the
    limit by volume in the real soil: what the station measures), at the plant's soil and at the station's own soil;
  - the matched threshold: the ERA5-Land 0-7 cm value whose share of those hours equals the station's share at the
    plant's limit (quantile matching); 'shift' is it minus 492's threshold. typical.py --corrected applies it.
Station records are committed (insitu/*.csv.gz: UTC hour, theta m3/m3); ERA5-Land goes to DATA_DIR (not committed).
"""

import csv
import datetime as dt
import gzip
import io
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
END = "2026-11-30"  # the last day ERA5-Land is read for (Open-Meteo's archive lags about five days)
VCI50, CL_RCI = 75.7, {"CL": (15.506, 3.530), "ML": (11.936, 2.407), "CH": (13.686, 2.705)}

# Plant points, soils and 492's thresholds are read from results.json; the stations and their soils (SSURGO by
# NRCS Soil Data Access at the station's point, the major component's top horizon) are ours to list.
STATIONS = [
    dict(
        plant="US-406727",
        key="wisconet-DUDA",
        network="Wisconet",
        sid="DUDA",
        name="Wisconet DUDA Walworth",
        lat=42.527,
        lon=-88.639999,
        start="2024-05-22",
        tz="America/Chicago",
        depth="10 cm",
        top10=True,
        soil=dict(
            text="SSURGO 425667 (7748A) Plano silt loam, Ap 0-41 cm: SIL, ML",
            texture="SIL",
            uscs="ML",
            bd=1.34,
        ),
    ),
    dict(
        plant="US-406727",
        key="wisconet-COSP",
        network="Wisconet",
        sid="COSP",
        name="Wisconet COSP Cold Spring",
        lat=42.898701,
        lon=-88.737198,
        start="2023-10-19",
        tz="America/Chicago",
        depth="10 cm",
        top10=True,
        soil=dict(
            text="SSURGO 7370B Saylesville silt loam, Ap 0-25 cm: SIL, CL",
            texture="SIL",
            uscs="CL",
            bd=1.45,
        ),
    ),
    dict(
        plant="US-405831",
        key="enviroweather-hdn",
        network="Enviroweather (MAWN)",
        sid="hdn",
        name="Enviroweather hdn Clayton MI",
        lat=41.8729,
        lon=-84.2259,
        start="2015-01-01",
        tz="America/Detroit",
        depth="0-30 cm",
        top10=False,
        soil=dict(
            text="SSURGO BntaaA Blount loam, Ap 0-23 cm: L, CL/CL-ML",
            texture="L",
            uscs="CL",
            bd=1.45,
        ),
    ),
]


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return (
        6371
        * 2
        * math.asin(
            math.sqrt(
                math.sin((la2 - la1) / 2) ** 2
                + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
            )
        )
    )


def get(url, data=None, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as f:
                return f.read()
        except Exception as e:  # noqa: BLE001  rate limits and flaky servers: wait and try again
            print("  fetch failed (%s), waiting" % e, file=sys.stderr)
            time.sleep(20 * (i + 1))
    raise SystemExit("insitu.py: could not fetch %s" % url)


def fetch_wisconet(s):
    """Hourly 10 cm (4 in) volumetric moisture, month by month (API v1, no key)."""
    out = {}
    t = dt.datetime.fromisoformat(s["start"]).replace(tzinfo=dt.timezone.utc)
    end = dt.datetime.fromisoformat(END).replace(tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    while t < end:
        t2 = min(end, (t.replace(day=1) + dt.timedelta(days=32)).replace(day=1))
        url = (
            "https://api.wisconet.wisc.edu/api/v1/stations/%s/measures?fields=60min_soil_moisture_pct_avg@4in"
            "&start_time=%d&end_time=%d" % (s["sid"], t.timestamp(), t2.timestamp())
        )
        for rec in json.loads(get(url))["data"]:
            for fid, v in rec["measures"]:
                if v is not None and 0.0 < v < 0.8:
                    # the 60 min average ending at collection_time: the hour starting an hour before
                    h = dt.datetime.fromtimestamp(rec["collection_time"] - 3600, dt.timezone.utc)
                    out[h.strftime("%Y-%m-%dT%H")] = v
        t = t2
    return out


def fetch_enviroweather(s):
    """Hourly 0-30 cm volumetric moisture (mstr0) from MAWN's data-on-demand form, a year at a time. Its hours are
    local clock time (the spring-forward hour is blank), labelled at the hour's end (01:00 ... 24:00)."""
    out = {}
    tz = ZoneInfo(s["tz"])
    for y in range(int(s["start"][:4]), int(END[:4]) + 1):
        ey, em, ed = (y, 12, 31) if y < int(END[:4]) else tuple(int(x) for x in END.split("-"))
        f = dict(
            id=s["sid"],
            rt="hourly",
            var="mstr0",
            ft="",
            smm=1,
            sdd=1,
            syy=y,
            shh=1,
            snn="00",
            emm=em,
            edd=ed,
            eyy=ey,
            ehh=24,
            enn="00",
            unit="metric",
            format="csv",
            submit="Generate Report",
        )
        text = get("https://mawn.geo.msu.edu/dod.asp", urllib.parse.urlencode(f).encode()).decode(
            "latin-1"
        )
        seen = set()
        for line in text.splitlines():
            p = line.strip().split(",")
            if len(p) != 3 or len(p[0]) != 10 or p[0][2] != "/" or not p[2]:
                continue
            m, d, yy = (int(x) for x in p[0].split("/"))
            hh = int(p[1][:2])
            local = dt.datetime(yy, m, d) + dt.timedelta(hours=hh - 1)  # the hour starting at hh-1
            fold = 1 if (local in seen) else 0  # the repeated autumn hour
            seen.add(local)
            v = float(p[2])
            if 0.0 < v < 0.8:
                u = local.replace(tzinfo=tz, fold=fold).astimezone(dt.timezone.utc)
                out[u.strftime("%Y-%m-%dT%H")] = v
        time.sleep(2)
    return out


def station_path(s):
    return os.path.join(HERE, "insitu", s["key"] + ".csv.gz")


def write_station(s, rec):
    os.makedirs(os.path.join(HERE, "insitu"), exist_ok=True)
    buf = io.StringIO()
    buf.write(
        "# %s %s (%.4f, %.4f), %s volumetric soil moisture m3/m3, hourly; hour start in UTC\n"
        % (s["network"], s["sid"], s["lat"], s["lon"], s["depth"])
    )
    buf.write("utc_hour,theta\n")
    for k in sorted(rec):
        buf.write("%s,%.3f\n" % (k, rec[k]))
    with gzip.GzipFile(station_path(s), "wb", mtime=0) as f:
        f.write(buf.getvalue().encode())


def read_station(s):
    with gzip.open(station_path(s), "rt") as f:
        return {
            r[0]: float(r[1])
            for r in csv.reader(x for x in f if not x.startswith("#"))
            if r[0] != "utc_hour"
        }


def era5_land(lat, lon, data):
    path = os.path.join(data, "insitu_%.4f_%.4f.json" % (lat, lon))
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        url = (
            "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=2015-01-01"
            "&end_date=%s&timezone=GMT&hourly=soil_moisture_0_to_7cm,soil_moisture_7_to_28cm&models=era5_land"
            % (lat, lon, END)
        )
        raw = get(url)
        json.loads(raw)
        with open(path, "wb") as f:
            f.write(raw)
    h = json.load(open(path))["hourly"]
    return {
        t[:13]: (a, b)
        for t, a, b in zip(h["time"], h["soil_moisture_0_to_7cm"], h["soil_moisture_7_to_28cm"])
        if a is not None and b is not None
    }


def limit_theta(uscs, bd):
    c1, c2 = CL_RCI[uscs]
    return math.exp((c1 - math.log(VCI50)) / c2) / 100 * bd


def share(vals, thr):
    return 100.0 * sum(1 for v in vals if v > thr) / len(vals)


def matched(vals, pct):
    """The threshold whose share of vals above it is pct (the (100-pct)th percentile)."""
    v = sorted(vals)
    if pct <= 0:
        return v[-1]
    if pct >= 100:
        return v[0]
    i = (1 - pct / 100.0) * (len(v) - 1)
    lo = int(i)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)


def compare(data):
    res = json.load(open(os.path.join(HERE, "results.json")))
    plants = {p["id"]: p for p in res["plants"]}
    rows = []
    for s in STATIONS:
        p = plants[s["plant"]]
        st = read_station(s)
        e5 = era5_land(p["lat"], p["lon"], data)
        tz = ZoneInfo(s["tz"])
        pairs = []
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
                pairs.append((v, a, (7 * a + 21 * b) / 28.0, k))
        days = len({k[:10] for *_, k in pairs})
        first, last = min(k for *_, k in pairs)[:10], max(k for *_, k in pairs)[:10]
        sv = [x[0] for x in pairs]
        ev = [x[1] for x in pairs]
        ev28 = [x[2] for x in pairs]
        lim_plant = p["theta_limit"]
        lim_own = limit_theta(s["soil"]["uscs"], s["soil"]["bd"])
        st_sh = share(sv, lim_plant)
        m = matched(ev, st_sh)
        rows.append(
            dict(
                plant=p["name"],
                plant_id=p["id"],
                plant_soil="%s, %s" % (p["texture"], p["uscs"]),
                station=s["name"],
                station_soil=s["soil"]["text"],
                km=km((p["lat"], p["lon"]), (s["lat"], s["lon"])),
                depth=s["depth"],
                top10=s["top10"],
                period="%s to %s" % (first, last),
                years=days / 365.25,
                hours=len(pairs),
                era5_mean=sum(ev) / len(ev),
                st_mean=sum(sv) / len(sv),
                bias=sum(a - b for a, b in zip(ev, sv)) / len(sv),
                bias28=sum(a - b for a, b in zip(ev28, sv)) / len(sv),
                era5_thr=p["mid_thr"],
                lim_plant=lim_plant,
                lim_own=lim_own,
                era5_share=share(ev, p["mid_thr"]),
                st_share=st_sh,
                st_share_own=share(sv, lim_own),
                matched=m,
                shift=m - p["mid_thr"],
                share_492=p["mid_pct"],
                st_share_lo=share(sv, lim_plant - 0.02),
                st_share_hi=share(sv, lim_plant + 0.02),
                unscaled=share(ev, lim_plant + 0.0),
                st_p10=matched(sv, 90),
                st_p90=matched(sv, 10),
                e5_p10=matched(ev, 90),
                e5_p90=matched(ev, 10),
            )
        )
    return rows


def table(rows):
    out = [
        "| plant (soil) | station (soil at its point) | distance km | depth | period (years; hours 07-18 with both) "
        "| mean theta ERA5-Land 0-7 / station | bias ERA5-Land 0-7 minus station (0-28 cm for a 0-30 cm probe) "
        "| P10-P90 ERA5-Land / station | threshold ERA5-Land (492) / real soil limit at the plant / at the "
        "station's soil | share above threshold: ERA5-Land / station (plant's limit) / station (own soil's "
        "limit) | station share at the plant's limit -0.02 / +0.02 (sensor accuracy) | ERA5-Land share over the "
        "plant's limit unmapped | 492's share (10 y, hours worked) | ERA5-Land threshold matching the station (shift) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        out.append(
            "| %s (%s) | %s (%s) | %.0f | %s | %s (%.2f; %d) | %.3f / %.3f | %+.3f%s | %.3f-%.3f / %.3f-%.3f | "
            "%.3f / %.3f / %.3f | **%.1f %%** / **%.1f %%** / %.1f %% | %.1f / %.1f %% | %.1f %% | %.1f %% | "
            "%.3f (%+.3f) |"
            % (
                r["plant"],
                r["plant_soil"],
                r["station"],
                r["station_soil"],
                r["km"],
                r["depth"],
                r["period"],
                r["years"],
                r["hours"],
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
                r["st_share_own"],
                r["st_share_lo"],
                r["st_share_hi"],
                r["unscaled"],
                r["share_492"],
                r["matched"],
                r["shift"],
            )
        )
    b = sum(r["bias"] for r in rows) / len(rows)
    out.append(
        "\nMean bias, ERA5-Land 0-7 cm minus station, over the %d stations (each station once): %+.3f m3/m3; "
        "typical.py --corrected reads it from insitu/insitu.json." % (len(rows), b)
    )
    return "\n".join(out)


def main(argv):
    if argv and argv[0] == "--fetch-stations":
        for s in STATIONS:
            rec = fetch_wisconet(s) if s["network"] == "Wisconet" else fetch_enviroweather(s)
            write_station(s, rec)
            print("%s: %d hours, %s to %s" % (s["key"], len(rec), min(rec), max(rec)))
        return 0
    data = argv[0] if argv else os.path.join("/tmp", "site-typical-era5")
    os.makedirs(data, exist_ok=True)
    rows = compare(data)
    print(table(rows))
    with open(os.path.join(HERE, "insitu", "insitu.json"), "w", newline="\n") as f:
        json.dump(rows, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
