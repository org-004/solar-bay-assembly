"""Task 356's weather study (docs/site-weather/report.md, Appendix B), committed by task 358 unchanged
but for this header. Run by weather.sh, which fetches the data.

Load station (NOAA ISD 94910099999 = BoM 072150 Wagga Wagga AMO) and ERA5 (Open-Meteo archive) hourly data
into one table keyed by UTC hour. Stdlib only. Usage: python3 -I load.py DATA_DIR OUT.json"""

import csv, json, sys, re, gzip
from datetime import datetime, timedelta, timezone

D = sys.argv[1]
Y0, Y1 = 2015, 2024


def hkey(dt):  # UTC hour key 'YYYY-MM-DDTHH'
    return dt.strftime("%Y-%m-%dT%H")


st = {}  # hour -> dict
TS = re.compile(r" (?:\+|-)?(?:VC)?TS\w*(?= |=)")
DU = re.compile(r" (?:\+|-)?(?:VC|BL)?(?:DU|DS|SS|PO)(?= |=)")
RA = re.compile(r" (?:\+|-)?(?:SH|TS)?(?:RA|DZ)\w*(?= |=)")
for y in range(Y0, Y1 + 1):
    for x in csv.DictReader(open(f"{D}/isd{y}.csv")):
        t = datetime.fromisoformat(x["DATE"]).replace(tzinfo=timezone.utc)
        rt = x["REPORT_TYPE"].strip()
        if rt == "FM-12":  # hourly synop: 10-min mean wind, air temperature
            if t.minute:
                continue
            h = st.setdefault(hkey(t), {})
            w = x["WND"].split(",")
            if w[3] != "9999" and w[4] in "0145":
                h["wspd"] = int(w[3]) / 10
            tt = x["TMP"].split(",")
            if tt[0] != "+9999" and tt[1] in "0145":
                h["temp"] = int(tt[0]) / 10
        elif rt in ("FM-15", "FM-16"):  # METAR/SPECI: weather codes, gust when reported
            # convention: obs at HH:00 belongs to hour HH-1..HH; obs at HH:30 / HH:01 belongs to HH..HH+1 -> key = start hour
            k = hkey((t - timedelta(minutes=1)).replace(minute=0))
            h = st.setdefault(k, {})
            rem = " " + x["REM"].replace("=", " =") + " "
            if "METAR" not in rem and "SPECI" not in rem:
                continue
            h["metar"] = 1
            if TS.search(rem):
                h["ts"] = 1
            if DU.search(rem):
                h["dust"] = 1
            if RA.search(rem):
                h["rain_wx"] = 1
            if x["OC1"]:
                g = x["OC1"].split(",")
                if g[0] != "9999":
                    h["gust_rep"] = max(h.get("gust_rep", 0), int(g[0]) / 10)
# FM-12 synop present weather (MW1 manual, AW1 automatic) for thunder and dust in years without METAR in ISD
for y in range(Y0, Y1 + 1):
    for x in csv.DictReader(open(f"{D}/isd{y}.csv")):
        if x["REPORT_TYPE"].strip() != "FM-12":
            continue
        t = datetime.fromisoformat(x["DATE"]).replace(tzinfo=timezone.utc)
        k = hkey((t - timedelta(minutes=1)).replace(minute=0))
        for f in ("MW1", "MW2"):
            c = x.get(f, "").split(",")[0]
            if c.isdigit():
                c = int(c)
                if c in (17, 29) or 91 <= c <= 99:
                    st.setdefault(k, {})["ts_syn"] = 1
                if c in (6, 7, 8, 9, 30, 31, 32, 33, 34, 35, 98):
                    st.setdefault(k, {})["dust_syn"] = 1
        c = x.get("AW1", "").split(",")[0]
        if c.isdigit():
            c = int(c)
            if c in (13, 17, 90, 91, 92, 93, 94, 95, 96, 99):
                st.setdefault(k, {})["ts_syn"] = 1
            if c in (6, 7, 27, 28, 29, 30, 31, 32, 33, 34, 35):
                st.setdefault(k, {})["dust_syn"] = 1
# ERA5 via Open-Meteo: values at T are for the hour ending at T (precip sum, gust max) -> key by T-1h
e = json.load(open(f"{D}/era5.json"))["hourly"]
for i, ts in enumerate(e["time"]):
    t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(hours=1)
    h = st.setdefault(hkey(t), {})
    h["e_gust"] = e["wind_gusts_10m"][i]
    h["e_wspd"] = e["wind_speed_10m"][i]
    h["e_prcp"] = e["precipitation"][i]
    h["e_temp"] = e["temperature_2m"][i]
# Meteostat station hourly precipitation (2021+ only): column 6 prcp mm, keyed by obs hour (hour ending) -> T-1h
for row in csv.reader(gzip.open(f"{D}/ms.csv.gz", "rt")):
    if row[0][:4] < "2021" or row[0][:4] > "2025" or row[5] == "":
        continue
    t = datetime.fromisoformat(row[0]).replace(hour=int(row[1]), tzinfo=timezone.utc) - timedelta(
        hours=1
    )
    st.setdefault(hkey(t), {})["m_prcp"] = float(row[5])
json.dump(st, open(sys.argv[2], "w"))
print(len(st), "hours")
