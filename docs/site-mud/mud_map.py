"""Mobility relation chain (task 465): RCI/CI of a CL soil (Sullivan et al. 1997 via CRREL SR04-1 Table 5.2.1,
psi, MC % by weight) >= the rover's floor 0.5 MPa -> MC limit -> volumetric for a soil class (Devine et al. 2022
Table 1) -> the ERA5-Land medium-texture theta by relative wetness (Balsamo et al. 2009 Table 2) -> share lost."""
import sys, json, io, contextlib, math
WPY, HOURS, SM = sys.argv[1:4]
sys.argv = [WPY, HOURS]
g = {'__file__': WPY, '__name__': 'wp'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(WPY).read(), WPY, 'exec'), g)
rows, win, stopped = g['rows'], g['win'], g['stopped']
d = json.load(open(SM))['hourly']
sm = {t[:13]: a for t, a in zip(d['time'], d['soil_moisture_0_to_7cm'])}
ww = [r for r in rows if r['work']]; base = win['reference']['share']
vals = [(sm[r['t'].strftime('%Y-%m-%dT%H')], stopped(r)) for r in ww]
def share(thr): return sum(1 for v, s in vals if v > thr and not s) / len(vals) / (1 - base)
M = dict(wp=0.151, fc=0.347, sat=0.439)                      # HTESSEL medium
SOILS = {'clay loam (31 % clay)': (0.138, 0.290, 0.431, 1.40), 'clay (50 % clay)': (0.205, 0.361, 0.490, 1.35),
         'silty clay (50 % clay)': (0.184, 0.347, 0.489, 1.33)}
def to_model(th, s):
    wp, fc, sat, bd = s
    if th <= fc: return M['wp'] + (th - wp) / (fc - wp) * (M['fc'] - M['wp'])
    return M['fc'] + (th - fc) / (sat - fc) * (M['sat'] - M['fc'])
PSI = 6.894757
def mc_limit(c1, c2, mpa): return math.exp((c1 - math.log(mpa * 1000 / PSI)) / c2)
print('threshold sweep (model theta -> share of hours worked):')
for thr in (0.27, 0.28, 0.29, 0.295, 0.30, 0.31, 0.32, 0.33, 0.34, 0.347, 0.36, 0.37, 0.38, 0.39, 0.40, 0.41, 0.42, 0.43):
    print(f'  {thr:.3f} {100*share(thr):5.2f} %')
lo, hi = 0.25, 0.44
while hi - lo > 1e-4:
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if share(mid) > 0.0495 else (lo, mid)
print(f'today 4.95 % equals model theta > {lo:.3f} ({lo/0.347:.2f} theta_fc)')
for name, (c1, c2) in {'RCI CL': (15.506, 3.530), 'CI CL': (10.998, 1.848)}.items():
    for mpa in (0.5, 1.0):
        mc = mc_limit(c1, c2, mpa)
        for sn, s in SOILS.items():
            th = mc / 100 * s[3]; tm = to_model(min(th, s[2]), s)
            print(f'{name} >= {mpa} MPa: MC <= {mc:.1f} %; {sn}: theta {th:.3f} (fc {s[1]}, sat {s[2]}) -> model {tm:.3f} ({tm/0.347:.2f} fc) -> {100*share(tm):.2f} %')
# light clay (40 % clay; ours: linear between Devine's clay loam and clay rows) and days to the threshold after >= 10 mm
f = (40 - 31) / (50 - 31); lc = tuple(a + f * (b - a) for a, b in zip(SOILS['clay loam (31 % clay)'], SOILS['clay (50 % clay)']))
mc = mc_limit(15.506, 3.530, 0.5); tm = to_model(mc / 100 * lc[3], lc)
print('light clay', [round(x, 3) for x in lc], f'RCI 0.5 MPa -> theta {mc/100*lc[3]:.3f} -> model {tm:.4f} ({tm/0.347:.3f} fc) -> {100*share(tm):.2f} %')
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
day_rain = g['day_rain']
def at7(dte):
    t = datetime(dte.year, dte.month, dte.day, 7, tzinfo=ZoneInfo('Australia/Sydney')).astimezone(timezone.utc)
    return sm.get(t.strftime('%Y-%m-%dT%H'))
for name, thr in (('low 0.377', 0.377), ('mid', tm), ('high 0.295', 0.295), ('today-equiv 0.383', 0.383)):
    lag = []; byseason = {'Oct-Mar': [], 'Apr-Sep': []}
    for dte, mm in sorted(day_rain.items()):
        if mm >= 10 and at7(dte + timedelta(days=1)) is not None:
            n = 1
            while n < 60 and (at7(dte + timedelta(days=n)) or 0) > thr: n += 1
            lag.append(n - 1); byseason['Apr-Sep' if 4 <= dte.month <= 9 else 'Oct-Mar'].append(n - 1)
    def q(l, p): l = sorted(l); return l[int(p * (len(l) - 1))]
    print(name, f'mornings lost after a >=10 mm day: median {q(lag,.5)} p25 {q(lag,.25)} p75 {q(lag,.75)};',
          {k: (len(v), q(v, .5), q(v, .75)) for k, v in byseason.items()})
