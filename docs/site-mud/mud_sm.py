"""Mud loss from ERA5-Land soil moisture (task 465). Runs weather.py's own code for rows/limits, then
counts working hours (reference window) not already stopped by the weather on which the 0-7 cm water content
exceeds f * theta_fc (HTESSEL medium texture theta_fc 0.347, Balsamo et al. 2009 Table 2)."""
import sys, json, io, contextlib
from datetime import datetime, timedelta, timezone
from collections import defaultdict
WPY, HOURS, SM = sys.argv[1:4]
sys.argv = [WPY, HOURS]
g = {'__file__': WPY, '__name__': 'wp'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(WPY).read(), WPY, 'exec'), g)
rows, win, stopped, REF, in_window, mud = g['rows'], g['win'], g['stopped'], g['REF'], g['in_window'], g['mud']
d = json.load(open(SM))['hourly']
# Open-Meteo hourly value at T: state at T (soil moisture is instantaneous); key by the hour starting at T
sm = {}
for t, a, b, p in zip(d['time'], d['soil_moisture_0_to_7cm'], d['soil_moisture_7_to_28cm'], d['precipitation']):
    sm[t[:13]] = (a, b, p)
FC = 0.347
ww = [r for r in rows if r['work']]
years = 10
base = win['reference']['share']
print('weather share', round(base, 4), 'current mid', mud['reference']['mid'])
def run(f, layer=0, mode='hour'):
    thr = f * FC
    wet = lambda r: (sm.get((r['t']).strftime('%Y-%m-%dT%H')) or (0, 0, 0))[layer] > thr
    if mode == 'hour':
        lost = [r for r in ww if wet(r) and not stopped(r)]
    else:   # day: decided at the window's start; the whole day's unstopped hours lost
        first = {}
        for r in ww: first.setdefault(r['wd'], r)
        wetday = {k for k, r in first.items() if wet(r)}
        lost = [r for r in ww if r['wd'] in wetday and not stopped(r)]
    wetall = [r for r in ww if wet(r)]
    sh = len(lost) / len(ww) / (1 - base)
    days = len({r['wd'] for r in lost}) / years
    return dict(f=f, layer=layer, mode=mode, thr=round(thr, 3), share=round(sh, 4), days=round(days, 1),
                already=round(1 - len(lost) / max(1, len(wetall)), 3), hours=round(9.11 * (1 - sh) / 0.9505, 3))
res = []
for mode in ('hour', 'day'):
    for layer in (0, 1):
        for f in (0.75, 0.80, 0.85, 0.90, 0.95, 1.00):
            res.append(run(f, layer, mode)); print(res[-1])
# monthly share at 85 % hourly, layer 0
thr = 0.85 * FC
mon = defaultdict(lambda: [0, 0])
for r in ww:
    mon[r['m']][1] += 1
    if not stopped(r) and sm[r['t'].strftime('%Y-%m-%dT%H')][0] > thr: mon[r['m']][0] += 1
print('monthly 85% hour share of window', {m: round(a / b, 3) for m, (a, b) in sorted(mon.items())})
# days after a >=10 mm local day until 0-7 cm first below threshold at 07:00 local
day_rain = g['day_rain']
def at7(dte):
    from zoneinfo import ZoneInfo
    t = datetime(dte.year, dte.month, dte.day, 7, tzinfo=ZoneInfo('Australia/Sydney')).astimezone(timezone.utc)
    v = sm.get(t.strftime('%Y-%m-%dT%H')); return v[0] if v else None
for f in (0.80, 0.85, 0.90, 1.0):
    lag = []
    for dte, mm in sorted(day_rain.items()):
        if mm >= 10:
            n = 1
            while n < 30 and (at7(dte + timedelta(days=n)) or 0) > f * FC: n += 1
            lag.append(n - 1)
    lag.sort(); q = lambda p: lag[int(p * (len(lag) - 1))]
    print(f'f={f}: wet mornings after a >=10 mm day (n={len(lag)}): median {q(.5)}, p25 {q(.25)}, p75 {q(.75)}, p90 {q(.9)}, share 0: {sum(x==0 for x in lag)/len(lag):.2f}')
json.dump(res, open('mud_sm.json', 'w'), indent=0)
