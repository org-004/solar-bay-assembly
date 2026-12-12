"""Task 504 (R2): dated strength and moisture logs near Arche (OH) against the mud threshold, as task 477 did at Bomen.

    python3 -I docs/site-typical/ground_504.py [DATA_DIR]    the R2 table (logs from ground_504.csv; ERA5-Land
                                                              fetched into DATA_DIR, one call per boring date and place)
    python3 -I docs/site-typical/ground_504.py --extract [PDF_DIR]   ground_504.csv again from the Ohio DOT reports
                                                              (downloads them; needs pdftotext, poppler-utils)

The logs: Ohio DOT geotechnical reports (ftp.dot.state.oh.us, contract reference files, plain download with a browser
user agent) for every Fulton, Williams and Henry county contract listed in December 2026 that has one; each boring log
gives its start date, place, the first stratum's consistency and moisture word, and per split-spoon sample the hand
penetrometer (HP, tsf), Atterberg limits, and moisture content by dry weight (ASTM D2216). Only borings that start in
topsoil (field ground, not through pavement) are kept, and the first sample with a moisture content (SS-1, about
0.3-0.8 m; the topsoil itself is not sampled).

Calls, as task 477 (ground_477.py) makes them:
  log       WET when the first stratum is logged soft or very soft, or medium stiff (firm) with MC > PL; DRY when
            stiff or harder, or MC < PL; granular: DRY when medium dense or denser, else no call.
  relation  the chain's strength side at the sample's own moisture: CRREL SR04-1 remoulded RCI = exp(c1 - c2 ln MC),
            CL (LL < 50) or CH (LL >= 50), against the laden rover's VCI50 75.7 psi: WET below it.
  ERA5-Land the 07:00-18:00 local mean of ERA5-Land 0-7 cm theta at the boring on its date, against Arche's threshold
            by 492's chain (0.312) and by the corrected chain (typical.py --corrected).
  station   Enviroweather hdn (Clayton MI, 0-30 cm, insitu/), 07:00-18:00 mean on the date, against Arche's real-soil
            limit by volume (0.328).
HP converts to strength only roughly (qu = HP; a WES cone index of about 10 su is ~70 psi at 1 tsf); 'stiff' (1-2 tsf)
sits near VCI50 after remoulding, 'very stiff' (2-4 tsf) above it.
"""

import csv
import datetime as dt
import glob
import json
import math
import os
import re
import subprocess
import sys
import urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import insitu  # noqa: E402

ARCHE = (41.66, -84.2733)
REPORTS = [
    "FUL-118185/REFERENCE%20FILES/FUL-118185-GEO.pdf",
    "FUL-119890/REFERENCE%20FILES/FUL-119890-GEO.pdf",
    "FUL-102931/REFERENCE%20FILES/FUL-102931-GEO.pdf",
    "WIL-113097/REFERENCE%20FILES/WIL-113097-GEO.pdf",
    "WIL-114748/REFERENCE%20FILES/WIL-114748-GEO.pdf",
    "HEN-110524/REFERENCE%20FILES/HEN-110524-GEO.pdf",
    "HEN-118189/REFERENCE%20FILES/HEN-118189-GEO.pdf",
]
ODOT = "https://ftp.dot.state.oh.us/pub/Contracts/Attach/"
NUM = r"(-|\d+(?:\.\d+)?)"
ROW = re.compile(
    r"\b(SS-[12][A-C]?)\s+"
    + r"\s+".join([NUM] * 9)
    + r"\s+(\d+(?:\.\d+)?)\s+(A-\d[a-b]?(?:-\d)?[a-b]?)"
)
CONS = re.compile(
    r"\b(VERY SOFT|MEDIUM STIFF|VERY STIFF|SOFT|STIFF|HARD|VERY LOOSE|LOOSE|MEDIUM DENSE|VERY DENSE|"
    r"DENSE)\b"
)
MOIST = re.compile(r"\b(DRY|DAMP|MOIST|WET)\b")
FIELDS = [
    "report",
    "boring",
    "date",
    "lat",
    "lon",
    "consistency",
    "moisture",
    "sample",
    "hp_tsf",
    "ll",
    "pl",
    "mc_pct",
    "odot_class",
]


def extract(pdf_dir):
    os.makedirs(pdf_dir, exist_ok=True)
    out = []
    for rep in REPORTS:
        name = os.path.basename(rep)
        pdf = os.path.join(pdf_dir, name)
        if not os.path.exists(pdf):
            open(pdf, "wb").write(insitu.get(ODOT + rep))
        text = subprocess.run(
            ["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True
        ).stdout
        for pg in re.split(r"(?=PROJECT:\s)", text)[1:]:
            m = re.search(r"START:\s*(\d+)/(\d+)/(\d+)", pg)
            ll = re.search(r"(4[01]\.\d{4,6})\s*,\s*(-8[34]\.\d{4,6})", pg)
            if not (m and ll):
                continue
            body = pg[m.end() :]
            first = re.search(r"TOPSOIL|ASPHALT|CONCRETE|AGGREGATE BASE|PAVEMENT", body)
            if not first or first.group(0) != "TOPSOIL":
                continue
            lines = body.splitlines()
            bid = re.search(r"\b(B-\d{3}-\d-\d{2})\b", pg) or re.search(
                r"\b([A-Z]{1,2}-\d{3}-\d-\d{2})\b", pg
            )
            cons = moist = None
            for i, line in enumerate(lines):
                c = CONS.search(line)
                if c:
                    cons = c.group(1)
                    w = [MOIST.search(x) for x in lines[i : i + 6]]
                    w = [x.group(1) for x in w if x]
                    moist = w[0] if w else None
                    break
            for line in lines:
                r = ROW.search(line)
                if r:
                    g = r.groups()
                    out.append(
                        dict(
                            report=name[:-4],
                            boring=bid.group(1) if bid else "?",
                            date="20%s-%02d-%02d" % (m[3], int(m[1]), int(m[2])),
                            lat=ll[1],
                            lon=ll[2],
                            consistency=cons,
                            moisture=moist,
                            sample=g[0],
                            hp_tsf=g[1],
                            ll=g[7],
                            pl=g[8],
                            mc_pct=g[10],
                            odot_class=g[11],
                        )
                    )
                    break
    with open(os.path.join(HERE, "ground_504.csv"), "w", newline="\n") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(
        "%d topsoil borings with a sample, %d reports" % (len(out), len({r["report"] for r in out}))
    )


def era5_day(lat, lon, date, data):
    path = os.path.join(data, "g504_%s_%.3f_%.3f.json" % (date, lat, lon))
    if not os.path.exists(path):
        d0 = (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()
        d1 = (dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat()
        url = (
            "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%s&end_date=%s"
            "&timezone=GMT&hourly=soil_moisture_0_to_7cm&models=era5_land" % (lat, lon, d0, d1)
        )
        raw = insitu.get(url)
        json.loads(raw)
        open(path, "wb").write(raw)
    h = json.load(open(path))["hourly"]
    return day_mean(
        {t[:13]: v for t, v in zip(h["time"], h["soil_moisture_0_to_7cm"]) if v is not None}, date
    )


def day_mean(series, date):
    tz = ZoneInfo("America/New_York")
    vals = []
    for hh in range(7, 18):
        u = dt.datetime.fromisoformat(date).replace(hour=hh, tzinfo=tz).astimezone(dt.timezone.utc)
        k = u.strftime("%Y-%m-%dT%H")
        if k in series:
            vals.append(series[k])
    return sum(vals) / len(vals) if vals else None


def log_call(r):
    c, mc, pl = (
        r["consistency"],
        float(r["mc_pct"]),
        float(r["pl"]) if r["pl"] not in ("-", "") else None,
    )
    if c in ("VERY LOOSE", "LOOSE"):
        return "-"
    if c in ("MEDIUM DENSE", "DENSE", "VERY DENSE"):
        return "DRY"
    if c in ("SOFT", "VERY SOFT"):
        return "WET"
    if c == "MEDIUM STIFF":
        return "WET" if pl is not None and mc > pl else "DRY" if pl is not None else "-"
    return "DRY"


def relation_call(r):
    ll = float(r["ll"]) if r["ll"] not in ("-", "") else None
    cls = (
        "CH"
        if (ll is not None and ll >= 50) or (ll is None and r["odot_class"] == "A-7-6")
        else "CL"
    )
    c1, c2 = insitu.CL_RCI[cls]
    rci = math.exp(c1 - c2 * math.log(float(r["mc_pct"])))
    return cls, rci, "WET" if rci < insitu.VCI50 else "DRY"


def main(argv):
    if argv and argv[0] == "--extract":
        extract(argv[1] if len(argv) > 1 else "/tmp/ground_504_pdf")
        return 0
    data = argv[0] if argv else "/tmp/site-typical-era5"
    os.makedirs(data, exist_ok=True)
    res = json.load(open(os.path.join(HERE, "results.json")))
    arche = [p for p in res["plants"] if p["id"] == "US-405831"][0]
    thr_old = arche["mid_thr"]
    thr_new = res.get("corrected", {}).get("plants", {}).get("US-405831", {}).get("mid_thr")
    lim = arche["theta_limit"]
    st = insitu.read_station([s for s in insitu.STATIONS if s["key"] == "enviroweather-hdn"][0])
    rows = list(csv.DictReader(open(os.path.join(HERE, "ground_504.csv"))))
    print(
        "| date | report, boring | km from Arche | first stratum (moisture) | sample: HP tsf, LL/PL, MC %% dry wt "
        "(ODOT class) | log call | relation at MC (class): RCI psi -> call | ERA5-Land 0-7 cm, 07-18 mean -> "
        "492 (%.3f) / corrected (%s) | station hdn 0-30 cm -> call (%.3f) |"
        % (thr_old, "%.3f" % thr_new if thr_new else "-", lim)
    )
    print("|---|---|---|---|---|---|---|---|---|")
    tally = {}
    for r in sorted(rows, key=lambda r: (r["date"], r["report"], r["boring"])):
        lat, lon = float(r["lat"]), float(r["lon"])
        e = era5_day(lat, lon, r["date"], data)
        s = day_mean(st, r["date"])
        lc = log_call(r)
        cls, rci, rc = relation_call(r)
        old = "WET" if e > thr_old else "DRY"
        new = ("WET" if e > thr_new else "DRY") if thr_new else "-"
        sc = ("WET" if s > lim else "DRY") if s is not None else "-"
        print(
            "| %s | %s %s | %.0f | %s (%s) | %s, %s/%s, %s (%s) | %s | %s: %.0f -> %s | %.3f -> %s / %s | %s -> %s |"
            % (
                r["date"],
                r["report"],
                r["boring"],
                insitu.km(ARCHE, (lat, lon)),
                (r["consistency"] or "-").lower(),
                (r["moisture"] or "-").lower(),
                r["hp_tsf"],
                r["ll"],
                r["pl"],
                r["mc_pct"],
                r["odot_class"],
                lc,
                cls,
                rci,
                rc,
                e,
                old,
                new,
                "%.3f" % s if s is not None else "-",
                sc,
            )
        )
        if lc != "-":
            for k, v in (
                ("relation", rc),
                ("ERA5-Land, 492", old),
                ("ERA5-Land, corrected", new),
                ("station", sc),
            ):
                if v != "-":
                    t = tally.setdefault(k, [0, 0, 0, 0])
                    t[0] += v == lc
                    t[1] += 1
                    t[2] += v == "WET" and lc == "DRY"
                    t[3] += v == "DRY" and lc == "WET"
    print(
        "\nAgreement with the log calls (%d borings, %d dates; log calls: %d DRY, %d WET):"
        % (
            len(rows),
            len({r["date"] for r in rows}),
            sum(log_call(r) == "DRY" for r in rows),
            sum(log_call(r) == "WET" for r in rows),
        )
    )
    for k, (a, n, wd, dw) in tally.items():
        print(
            "- %s: %d of %d agree; %d called WET where the log is DRY, %d called DRY where the log is WET"
            % (k, a, n, wd, dw)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
