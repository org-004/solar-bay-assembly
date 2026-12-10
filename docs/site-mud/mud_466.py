"""Task 466: 465's chain (mud_map.py) for each source of Bomen's 0-10 cm retention. MC limit from the CL remoulded
cone index relation at the strength floor -> theta = MC * BD -> relative wetness between LL15, DUL, SAT of the source
-> ERA5-Land medium texture (0.151/0.347/0.439) -> share of hours worked lost (not already stopped by weather).
Usage: python3 -I mud_466.py site/weather/weather.py DIR/hours.json DIR/sm.json [floor_MPa ...]"""
import sys, json, io, contextlib, math
WPY, HOURS, SM = sys.argv[1:4]
FLOORS = [float(a) for a in sys.argv[4:]] or [0.5]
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
M = dict(wp=0.151, fc=0.347, sat=0.439)
def to_model(th, wp, fc, sat):
    if th <= fc: return M['wp'] + (th - wp) / (fc - wp) * (M['fc'] - M['wp'])
    return M['fc'] + (min(th, sat) - fc) / (sat - fc) * (M['sat'] - M['fc'])
PSI = 6.894757
def mc_limit(mpa, c1=15.506, c2=3.530): return math.exp((c1 - math.log(mpa * 1000 / PSI)) / c2)
# (label, clay %, BD, LL15, DUL, SAT or None -> 1 - BD/2.65); 0-10 cm = mean of the 0-5 and 5-15 cm grid layers
SRC = [
 ('SLGA 9-pt mean 0-10', 37.3, 1.405, 0.216, 0.383, None),
 ('SLGA 9-pt 5 % least retentive (DUL 0.31, LL 0.155)', 28.0, 1.38, 0.155, 0.31, None),
 ('SLGA site cell 0-10', 45.0, 1.39, 0.27, 0.45, None),
 ('SLGA 9-pt mean, LL15/DUL 5-95 % pred. limits: wettest', 37.3, 1.405, 0.180, 0.367, None),
 ('SLGA 9-pt mean, 95 % DUL, 95 % LL', 37.3, 1.405, 0.261, 0.399, None),
 ('SLGA 9-pt mean, BD 5 % (1.255)', 37.3, 1.255, 0.216, 0.383, None),
 ('SLGA 9-pt mean, BD 95 % (1.55)', 37.3, 1.55, 0.216, 0.383, None),
 ('SoilGrids 250m site 0-10 (own BD)', 44.3, 1.18, 0.192, 0.327, None),
 ('SoilGrids theta with SLGA BD', 44.3, 1.405, 0.192, 0.327, None),
 ('APSoil The Rock No755 0-15 (44 km)', 43.5, 1.50, 0.17, 0.294, 0.404),
 ('APSoil Lockhart 2 No1085 0-10 (50 km)', 32.4, 1.41, 0.12, 0.387, 0.437),
 ('465 mid: light clay Rosetta interp.', 40.0, 1.3763, 0.1716, 0.3236, 0.4565),
 ('465 low: clay loam', 31.0, 1.40, 0.138, 0.290, 0.431),
]
out = []
for mpa in FLOORS:
    mc = mc_limit(mpa)
    print(f'floor {mpa} MPa: MC <= {mc:.1f} % by weight')
    for lab, cl, bd, ll, dul, sat in SRC:
        sat = sat or 1 - bd / 2.65
        th = mc / 100 * bd; tm = to_model(th, ll, dul, sat); s = share(tm)
        H = 9.11 * (1 - s) / 0.9505
        out.append(dict(src=lab, mpa=mpa, mc=round(mc, 2), theta=round(th, 3), rel=round((th - ll) / (dul - ll), 3), model=round(tm, 4), share=round(s, 4), H=round(H, 3)))
        print(f'  {lab:55s} clay {cl:4.1f} BD {bd:.3f} LL {ll:.3f} DUL {dul:.3f} SAT {sat:.3f} | DUL by wt {100*dul/bd:4.1f} % | '
              f'theta {th:.3f} rw {(th-ll)/(dul-ll):.2f} -> ERA5 {tm:.3f} -> {100*s:5.2f} % (H {H:.3f})')
json.dump(out, open('mud_466.json', 'w'), indent=0)
# --- site mean over the 9 SLGA points (slga_bomen.txt from slga_drill.sh), each point's own chain threshold -----------
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slga_bomen.txt')
pts = {}
for line in open(P):
    a = line.split()
    if a[0].split('_')[1] != 'ev': continue
    pts.setdefault(a[0][5:8], {})[a[1]] = [float(v) for v in a[2:]]
def lay(k, i): return (pts[k]['000_005'][i] + pts[k]['005_015'][i]) / 2
CHAIN_ERR = 0.026            # largest |chain - ground-matched| ERA5 threshold at OzNet K14/K12 (oz_era5.py)
def equiv(target):
    lo, hi = 0.15, 0.44
    while hi - lo > 1e-5:
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if share(m) > target else (lo, m)
    return (lo + hi) / 2
for mpa in FLOORS:
    mc = mc_limit(mpa); thr = []
    for i in range(9):
        bd, ll, dul, cl = lay('bdw', i), lay('l15', i) / 100, lay('dul', i) / 100, lay('cly', i)
        thr.append(to_model(mc / 100 * bd, ll, dul, 1 - bd / 2.65))
    res = {}
    for lab, d in (('mid', 0), ('low (chain +0.026)', CHAIN_ERR), ('high (chain -0.026)', -CHAIN_ERR)):
        s = sum(share(t + d) for t in thr) / 9; res[lab] = s
        print(f'site mean {mpa} MPa {lab:20s}: points {[round(t + d, 3) for t in thr]} -> mean share {100*s:.2f} % '
              f'= single threshold {equiv(s):.4f} (H {9.11*(1-s)/0.9505:.3f})')
    sh = [share(t) for t in thr]
    print(f'  per-point shares % {[round(100*x, 1) for x in sh]}; point thresholds median {sorted(thr)[4]:.3f}')
