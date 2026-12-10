"""Task 466 (R3): ERA5-Land soil_moisture_0_to_7cm against OzNet Kyeamba Hydra-Probe 0-5 cm (K14, K12; oznet.org.au
processed seasonal .xls, %v/v, 20-min, assumed AEST = UTC+10), and a direct check of 465's chain: share of daytime hours
(07-18 AEST) the ground's 0-5 cm exceeds MC_limit * BD (SLGA BD at the station) against the share ERA5 exceeds the
threshold the chain gives from SLGA's LL15/DUL at the station.  Needs python3-xlrd.
Usage: python3 -I oz_era5.py OZ_XLS_DIR CACHE_DIR"""
import sys, os, glob, json, math, urllib.request, statistics as st
from datetime import datetime, timedelta
import xlrd
OZ, CACHE = sys.argv[1:3]
ST = {'K14': (-35.12493, 147.4974), 'K12': (-35.2275, 147.4850)}
M = dict(wp=0.151, fc=0.347, sat=0.439)
MC = math.exp((15.506 - math.log(0.5 * 1000 / 6.894757)) / 3.530) / 100     # 0.240 by weight at 0.5 MPa
G = ("https://geoserver.tern.org.au/geoserver/wms?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&SRS=EPSG:4326"
     "&WIDTH=3&HEIGHT=3&X=1&Y=1&INFO_FORMAT=application/json")
LAY = dict(bd='bdw_ev_n_p_au_trn_n_20230607', dul='dul_ev_n_p_au_trn_n_20210614', ll='l15_ev_n_p_au_trn_n_20210614',
           clay='cly_ev_n_p_au_trn_n_20210902')
def slga(lat, lon):
    out = {}
    for k, L in LAY.items():
        v = []
        for z in ('000_005', '005_015'):
            u = f"{G}&LAYERS=slga:{L}&QUERY_LAYERS=slga:{L}&BBOX={lon-.001},{lat-.001},{lon+.001},{lat+.001}&DIM_DEPTH={z}"
            v.append(float(list(json.load(urllib.request.urlopen(u, timeout=60))['features'][0]['properties'].values())[0]))
        out[k] = sum(v) / 2 / (100 if k in ('dul', 'll') else 1)
    return out
def era5(name, lat, lon):
    f = os.path.join(CACHE, f'era5_{name}.json')
    if not os.path.exists(f):
        u = (f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2003-09-01"
             f"&end_date=2024-12-31&hourly=soil_moisture_0_to_7cm&timezone=GMT&models=era5_land")
        open(f, 'wb').write(urllib.request.urlopen(u, timeout=300).read())
    d = json.load(open(f))['hourly']
    return {t[:13]: v for t, v in zip(d['time'], d['soil_moisture_0_to_7cm']) if v is not None}
def ground(name):
    acc = {}
    for f in sorted(glob.glob(os.path.join(OZ, f'[kK]{name[1:]}_*.xls'))):
        s = xlrd.open_workbook(f).sheet_by_index(0)
        hdr = [str(x) for x in s.row_values(1)]
        c = hdr.index('SM 0-5cm')
        for r in range(3, s.nrows):
            t, v = s.cell_value(r, 0), s.cell_value(r, c)
            if not isinstance(t, float) or not isinstance(v, float) or v <= 0 or v > 70: continue
            # 20-min mean ending at t (AEST) -> UTC hour bin of the hour it falls in
            utc = datetime(1899, 12, 30) + timedelta(days=t) - timedelta(hours=10) - timedelta(minutes=10)
            acc.setdefault(utc.strftime('%Y-%m-%dT%H'), []).append(v / 100)
    return {k: sum(v) / len(v) for k, v in acc.items()}
def to_model(th, wp, fc, sat):
    if th <= fc: return M['wp'] + (th - wp) / (fc - wp) * (M['fc'] - M['wp'])
    return M['fc'] + (min(th, sat) - fc) / (sat - fc) * (M['sat'] - M['fc'])
def stats(a, b):
    n = len(a); ma, mb = st.fmean(a), st.fmean(b)
    r = st.correlation(a, b); bias = mb - ma
    rmse = math.sqrt(st.fmean([(y - x) ** 2 for x, y in zip(a, b)]))
    return dict(n=n, ground=round(ma, 3), era5=round(mb, 3), bias=round(bias, 3), rmse=round(rmse, 3),
                ubrmse=round(math.sqrt(max(0, rmse ** 2 - bias ** 2)), 3), R=round(r, 3))
res = {}
for name, (lat, lon) in ST.items():
    s = slga(lat, lon); s['sat'] = 1 - s['bd'] / 2.65
    e, g = era5(name, lat, lon), ground(name)
    keys = sorted(k for k in g if k in e)
    # daily means (UTC days) with >= 20 hours
    days = {}
    for k in keys: days.setdefault(k[:10], []).append((g[k], e[k]))
    dd = [(st.fmean(x for x, _ in v), st.fmean(y for _, y in v)) for v in days.values() if len(v) >= 20]
    out = dict(slga={k: round(v, 3) for k, v in s.items()}, years=f'{keys[0][:7]}..{keys[-1][:7]}',
               daily=stats([x for x, _ in dd], [y for _, y in dd]))
    # lag check: R of hourly series at offsets (validates the AEST assumption)
    def sh(k, L): return (datetime.strptime(k, '%Y-%m-%dT%H') + timedelta(hours=L)).strftime('%Y-%m-%dT%H')
    out['R_by_lag_h'] = {}
    for L in (-2, -1, 0, 1, 2):
        pr = [(g[k], e[sh(k, L)]) for k in keys[::7] if sh(k, L) in e]
        out['R_by_lag_h'][L] = round(st.correlation([x for x, _ in pr], [y for _, y in pr]), 4)
    # near threshold: daily pairs with ERA5 in 0.28-0.38
    near = [(x, y) for x, y in dd if 0.28 <= y <= 0.38]
    out['near_0.28_0.38'] = stats([x for x, _ in near], [y for _, y in near])
    # relative wetness: ground by SLGA LL15/DUL at the station, ERA5 by HTESSEL medium
    rw = [((x - s['ll']) / (s['dul'] - s['ll']), (y - M['wp']) / (M['fc'] - M['wp'])) for x, y in dd]
    out['relwet_daily'] = stats([x for x, _ in rw], [y for _, y in rw])
    # direct chain check over daytime hours 07-18 AEST (= 21-08 UTC)
    day = [k for k in keys if (int(k[11:13]) + 10) % 24 in range(7, 18)]
    th_g = MC * s['bd']; th_e = to_model(th_g, s['ll'], s['dul'], s['sat'])
    sg = sum(g[k] > th_g for k in day) / len(day); se = sum(e[k] > th_e for k in day) / len(day)
    ev = sorted(e[k] for k in day); th_cdf = ev[min(len(ev) - 1, int((1 - sg) * len(ev)))]
    out['chain_check'] = dict(daytime_hours=len(day), ground_threshold=round(th_g, 3), ground_share=round(sg, 4),
                              era5_threshold_from_chain=round(th_e, 4), era5_share=round(se, 4),
                              era5_threshold_matching_ground_share=round(th_cdf, 4),
                              ground_p05_p50_p95=[round(sorted(g[k] for k in day)[int(p * (len(day) - 1))], 3) for p in (.05, .5, .95)],
                              era5_p05_p50_p95=[round(ev[int(p * (len(ev) - 1))], 3) for p in (.05, .5, .95)])
    res[name] = out
    print(name, json.dumps(out, indent=1))
json.dump(res, open('oz_era5.json', 'w'), indent=1)
