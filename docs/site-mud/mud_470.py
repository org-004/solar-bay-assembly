"""Task 470: which levers would win back the hours mud costs the site, by how much, and how sure.

Usage (one command; ~15 min, the site model run one case at a time):
  python3 -I docs/site-mud/mud_470.py MAIN_TREE DIR > docs/site-mud/mud_470.txt
MAIN_TREE: a checkout of solar-bay-assembly at task 467's commit (5364a7eb), whose interfaces/rover_envelope.json,
site/weather/weather.py, site/reference_site.json and site/site_run.py are read and run. DIR: site/weather/weather.sh DIR
(hours.json and sm.json, ERA5-Land 0-7 cm soil moisture). Writes mud_470.json beside this file.
Nothing on main is changed; every lever is a case of main's model at another number of hours worked a day.

R1  passes on an aisle, counted from main's record (site_run.py --record), and the vehicle cone index (VCI) at that
    count. Published: VCI1 and VCI50 only (WES TR M-71-4 'ANAMOB', 1971, App. A fig. A1; WES TM 3-240 18th Supp.).
    No published relation for 1 < n < 50 was found (see the report). Between them, ours: log-linear in passes,
    VCIn = VCI1 + (VCI50 - VCI1) ln n / ln 50 (the strength lost most in the first passes, as TM 3-240 18th Supp.'s
    test notes record: immobilisations near VCI50 came on the 1st-6th pass); the low-loss bound linear in n.
R2  running gear at R1's count: the same chain for each variant (wheeled MI: TM 3-240 18th Supp. App. A; tracked MI
    and VCI1/VCI50 for tracked vehicles: ANAMOB table A1 and fig. A1); tyre pressure by the WES clay mobility
    numeric's deflection term (ANAMOB eq. 7b: required RCI ~ (h/delta)^0.5), since the MI has none.
R3  a stock of bays: wet spells in working days from the hourly record, and an hourly simulation of the cell building
    into a stock in mud hours and the fleet's slack placing it in dry hours.
R5  every lever at the chain's low / mid / high (466's +-0.026 against OzNet).
"""
import sys, json, io, contextlib, math, os, re, subprocess, gzip, tempfile, statistics
from collections import defaultdict

MAIN, DATA = [os.path.abspath(a) for a in sys.argv[1:3]]
CACHE = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else None   # optional: keep site runs between calls
HERE = os.path.dirname(os.path.abspath(__file__))
ENV, WPY = os.path.join(MAIN, 'interfaces', 'rover_envelope.json'), os.path.join(MAIN, 'site', 'weather', 'weather.py')
HOURS = os.path.join(DATA, 'hours.json')
LB, IN, PSI = 2.20462262, 39.3700787, 6.894757
OUT = {}

def head(s): print('\n' + s); print('=' * len(s))

# ------------------------------------------------------------------ main's own figures (467's commit)
ref = json.load(open(os.path.join(MAIN, 'site', 'reference_site.json')))['operations']
H_WEATHER, MUD_MAIN = ref['hours_a_day']['value'], ref['mud_days']['value']
KPI_CACHE = {}
if CACHE and os.path.exists(CACHE): KPI_CACHE = {(None if k == 'None' else float(k), ()): v for k, v in json.load(open(CACHE)).items()}
def kpi(H=None, extra=()):
    key = (None if H is None else round(H, 3), tuple(extra))
    if key not in KPI_CACHE:
        cmd = [sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py')] + ([] if H is None else ['--hours', '%.3f' % H]) + list(extra)
        out = subprocess.run(cmd, cwd=MAIN, capture_output=True, text=True).stdout
        m = re.findall(r"modules placed a day by the working system's rovers \(over the whole build\): (\d+)", out)
        KPI_CACHE[key] = int(m[0]) if m else None
        if CACHE: json.dump({str(k[0]): v for k, v in KPI_CACHE.items()}, open(CACHE, 'w'))
    return KPI_CACHE[key]
def hours_at(loss):   # site_run --hours H works H x (1 - mud_days on main): H for a mud loss `loss`
    return H_WEATHER * (1 - loss) / (1 - MUD_MAIN)

# ------------------------------------------------------------------ the chain (469's, mud_469.py, unchanged)
sys.argv = [WPY, HOURS]
g = {'__file__': WPY, '__name__': 'wp'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(WPY).read(), WPY, 'exec'), g)
rows, win, stopped = g['rows'], g['win'], g['stopped']
ww = [r for r in rows if r['work']]; base = win['reference']['share']
vals = [(r['sm'], stopped(r)) for r in ww]
def share(thr): return sum(1 for v, s in vals if v > thr and not s) / len(vals) / (1 - base)
M = dict(wp=0.151, fc=0.347, sat=0.439)
def to_model(th, wp, fc, sat):
    if th <= fc: return M['wp'] + (th - wp) / (fc - wp) * (M['fc'] - M['wp'])
    return M['fc'] + (min(th, sat) - fc) / (sat - fc) * (M['sat'] - M['fc'])
def mc_limit(psi, c1=15.506, c2=3.530): return math.exp((c1 - math.log(psi)) / c2)
pts = {}
for line in open(os.path.join(HERE, 'slga_bomen.txt')):
    a = line.split()
    if a[0].split('_')[1] != 'ev': continue
    pts.setdefault(a[0][5:8], {})[a[1]] = [float(v) for v in a[2:]]
def lay(k, i): return (pts[k]['000_005'][i] + pts[k]['005_015'][i]) / 2
PTS = [(lay('bdw', i), lay('l15', i) / 100, lay('dul', i) / 100) for i in range(9)]
CHAIN_ERR = 0.026
def equiv(target):
    lo_, hi_ = 0.15, 0.50
    while hi_ - lo_ > 1e-5:
        m = (lo_ + hi_) / 2; (lo_, hi_) = (m, hi_) if share(m) > target else (lo_, m)
    return (lo_ + hi_) / 2
CHAIN_CACHE = {}
def chain(psi):
    """VCI (psi, as RCI) -> {'mid','low','high': threshold (rounded to ERA5's 0.001, as main), loss at it, H}."""
    k = round(psi, 2)
    if k not in CHAIN_CACHE:
        mc = mc_limit(psi)
        thr = [to_model(mc / 100 * bd, ll, dul, 1 - bd / 2.65) for bd, ll, dul in PTS]
        out = {}
        for lab, dd in (('mid', 0), ('low', CHAIN_ERR), ('high', -CHAIN_ERR)):
            s = sum(share(t + dd) for t in thr) / 9
            t = round(equiv(s), 3); l = share(t)
            out[lab] = dict(threshold=t, loss=round(l, 4), H=round(hours_at(l), 3))
        CHAIN_CACHE[k] = (mc, out)
    return CHAIN_CACHE[k]
def kpis(c): return {b: kpi(c[b]['H']) for b in ('low', 'mid', 'high')}

# ------------------------------------------------------------------ vehicle cone index
env = json.load(open(ENV)); F = {f['name']: f for f in env['fields']}
def fv(n): return F[n]['value']
def bmass(b): return [f for f in b['fields'] if f['name'] == 'mass'][0]['value']
bay9, bay8 = sorted(env['bays'], key=lambda b: -bmass(b))
EMPTY, LADEN, LADEN8 = fv('mass_counted'), fv('mass_counted') + bmass(bay9), fv('mass_counted') + bmass(bay8)
WIDTH, OD, CLEAR, P_PEAK, TRACK, BODY = (fv('tyre_section_width_max'), fv('tyre_outside_diameter'), fv('ground_clearance'),
                                         fv('drive_power_peak'), fv('track'), fv('width'))
GATE = 2600.0   # kg, a rover without its bay (the manager's gate, program 3; rover_envelope mass_counted's basis)
def weight_factor(X):
    if X < 2.0: return 0.553 * X
    if X <= 13.5: return 0.033 * X + 1.050
    if X <= 20.0: return 0.142 * X - 0.420
    return 0.278 * X - 3.115
def mi_wheeled(mass, width=WIDTH, od=OD, clear=CLEAR, n_tyres=4, n_axles=2, power=P_PEAK, trans=1.00):
    W = mass * LB; kips = W / 1000; w_in = width * IN
    cpf = W / (w_in * (od * IN / 2) * n_tyres)
    ef = 1.00 if power / 745.7 / (W / 2000) >= 10 else 1.05
    return (cpf * weight_factor(kips / n_axles) / ((10 + w_in) / 100) + kips / n_tyres - clear * IN / 10) * ef * trans
def mi_tracked(mass, width, length, units, bogies, pitch, clear=CLEAR, power=P_PEAK, grouser=1.0, trans=1.0):
    """ANAMOB table A1 (eq. A2): MI = (CPF x WF / (TF x GF) + BF - CF) x EF x TrF."""
    W = mass * LB; w_in, l_in = width * IN, length * IN
    cpf = W / (units * w_in * l_in); wf = 1.0 if W < 50000 else 1.2
    tf = w_in / 100; bf = (W / 10) / (bogies * w_in * pitch * IN); cf = clear * IN / 10
    ef = 1.00 if power / 745.7 / (W / 2000) >= 10 else 1.05
    return (cpf * wf / (tf * grouser) + bf - cf) * ef * trans
def vci_wheeled(mi): return 11.48 + 0.2 * mi - 39.2 / (mi + 3.74), 28.23 + 0.43 * mi - 92.67 / (mi + 3.67)
def vci_tracked(mi): return 7.0 + 0.2 * mi - 39.2 / (mi + 5.6), 19.27 + 0.43 * mi - 125.79 / (mi + 7.08)
def vci_table50(mi):   # TM 3-240 18th Supp. table A1's equation above MI 40 (469's mid; the curve fit within 0.4 psi)
    return 25.2 + 0.454 * mi
RELS = {'log-linear in passes (ours, central)': lambda v1, v50, n: v50 if n >= 50 else v1 + (v50 - v1) * math.log(n) / math.log(50),
        'linear in passes (ours, low-loss bound)': lambda v1, v50, n: v50 if n >= 50 else v1 + (v50 - v1) * (n - 1) / 49,
        'VCI50 (main, 469)': lambda v1, v50, n: v50}
CENTRAL = 'log-linear in passes (ours, central)'

# ------------------------------------------------------------------ 0. main
head('0. main at 467\'s commit')
k0 = kpi()
c50 = chain(vci_table50(mi_wheeled(LADEN)))[1]
print(f'site_run.py (no flag): {k0} modules a day; mud_days {MUD_MAIN}, hours after weather {H_WEATHER}')
print(f'chain at laden VCI50 {vci_table50(mi_wheeled(LADEN)):.1f} psi: threshold {c50["mid"]["threshold"]} loss '
      f'{100*c50["mid"]["loss"]:.2f} % H {c50["mid"]["H"]} -> {kpi(c50["mid"]["H"])} a day (check: main\'s figure)')
OUT['main'] = dict(kpi=k0, chain=c50)

# ------------------------------------------------------------------ R1. passes on an aisle, from main's record
head('R1. Passes on an aisle (main\'s record) and the vehicle cone index at that count')
rec = os.path.join(tempfile.mkdtemp(), 'rec.jsonl.gz')
subprocess.run([sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py'), '--record', rec], cwd=MAIN,
               capture_output=True, text=True, check=True)
rowl, trips, bays_row, mods = [], [], defaultdict(int), []
for line in gzip.open(rec, 'rt'):
    o = json.loads(line)
    if o['type'] == 'row': rowl.append(o)
    elif o['type'] == 'rover' and o['trip'] in ('out', 'back', 'relocate'): trips.append(o)
    elif o['type'] == 'bay':
        bays_row[tuple(o['row'])] += 1
        if o['by'] == 'rover': mods.append(o['modules'])
xs = sorted({round(r['x'], 3) for r in rowl}); pitch = min(b - a for a, b in zip(xs, xs[1:]) if b - a > 0.5)
aisles = {}   # (x, y0, y1) -> list of (ylo, yhi, laden, t)
for r in rowl:
    for x in (r['x'] - pitch / 2, r['x'] + pitch / 2):
        aisles.setdefault((round(x, 2), round(r['y0'], 2), round(r['y1'], 2)), [])
by_x = defaultdict(list)
for k in aisles: by_x[k[0]].append(k)
for o in trips:
    p = o['points']
    for (t1, x1, y1), (t2, x2, y2) in zip(p, p[1:]):
        if abs(x1 - x2) > 1e-6 or abs(y1 - y2) < 1e-6: continue
        for k in by_x.get(round(x1, 2), ()):
            lo, hi = max(min(y1, y2), k[1]), min(max(y1, y2), k[2])
            if hi - lo > 0.05: aisles[k].append((lo, hi, o['laden'], t1))
stats = []
for k, segs in aisles.items():
    if not segs: continue
    best = (0, 0, 0); tot = 0.0; ys = [k[1] + 0.25 + 0.5 * i for i in range(int((k[2] - k[1]) / 0.5))]
    for y in ys:
        la = sum(1 for lo, hi, l, _ in segs if l and lo <= y <= hi); em = sum(1 for lo, hi, l, _ in segs if not l and lo <= y <= hi)
        tot += la + em
        if la + em > best[0]: best = (la + em, la, em)
    ts = [s[3] for s in segs]
    stats.append(dict(n=best[0], laden=best[1], empty=best[2], mean=tot / len(ys), span_h=(max(ts) - min(ts)) / 3600))
ns = sorted(s['n'] for s in stats); n_med = statistics.median(ns)
lad_med = statistics.median(s['laden'] for s in stats); emp_med = statistics.median(s['empty'] for s in stats)
span_med = statistics.median(s['span_h'] for s in stats)
bpr = sorted(bays_row.values())
print(f'record: {len(rowl)} rows, bays a row {bpr[0]}-{bpr[-1]} (median {statistics.median(bpr):g}); {len(stats)} aisles driven, '
      f'row pitch {pitch:.2f} m. A laden rover enters by the aisle on one side of its row and leaves empty by the other, so '
      f'an aisle carries one row\'s laden trips and its neighbour\'s empty ones.')
print(f'passes at an aisle\'s most-driven point (its corridor end): median {n_med:g} (laden {lad_med:g} + empty {emp_med:g}), '
      f'range {ns[0]}-{ns[-1]}; 90th percentile {ns[int(0.9 * len(ns))]}; mean along the aisle {statistics.median(s["mean"] for s in stats):.1f}')
print(f'all of an aisle\'s passes come within a median {span_med:.2f} working hours (one row built): the same wet spell')
N_C = int(round(n_med))     # central: every pass at the busiest point, empty passes counted as laden (conservative)
N_LO = int(round(lad_med))  # low-loss: laden passes only
mi9 = mi_wheeled(LADEN); v1, v50 = vci_wheeled(mi9); v50t = vci_table50(mi9)
print(f'laden 9-module rover: MI {mi9:.1f}; VCI1 {v1:.1f} psi (ANAMOB fig. A1, wheeled); VCI50 {v50t:.1f} (TM 3-240 18th Supp. table A1, '
      f'469\'s and main\'s) / {v50:.1f} (ANAMOB fig. A1 curve)')
r1 = []
for name, f in RELS.items():
    for n in ([N_C, N_LO] if name != 'VCI50 (main, 469)' else [50]):
        v = f(v1, v50t, n); mc, c = chain(v); kk = kpis(c)
        r1.append(dict(relation=name, n=n, vci=round(v, 1), mc=round(mc, 2), chain=c, kpi=kk))
        print(f'  {name:42s} n {n:2d}: VCI {v:5.1f} psi ({v*PSI/1000:.3f} MPa) -> MC {mc:4.1f} % -> threshold {c["mid"]["threshold"]:.3f} '
              f'loss {100*c["mid"]["loss"]:5.2f} % (low {100*c["low"]["loss"]:.2f}, high {100*c["high"]["loss"]:.2f}) -> '
              f'{kk["mid"]} a day ({kk["low"]}-{kk["high"]})')
R1C = [r for r in r1 if r['relation'] == CENTRAL and r['n'] == N_C][0]
print(f'VCI50 overstates: at n {N_C} the central relation gives {R1C["kpi"]["mid"]} a day against main\'s {k0} '
      f'(+{R1C["kpi"]["mid"] - k0}, loss {100*c50["mid"]["loss"]:.2f} -> {100*R1C["chain"]["mid"]["loss"]:.2f} % of hours worked)')
print('Holds only if the corridors and roads the rovers drive between aisles are all-weather (Bomen\'s internal tracks, '
      'S1, ours to read the model\'s 20 m corridors as them): they carry far over 50 passes, where VCI50 applies.')
OUT['R1'] = dict(passes_median=n_med, laden=lad_med, empty=emp_med, range=[ns[0], ns[-1]], span_h=span_med,
                 bays_a_row=[bpr[0], bpr[-1]], pitch=pitch, mi=mi9, vci1=v1, vci50=v50t, cases=r1)

# ------------------------------------------------------------------ R2. running gear at R1's count
head(f'R2. Running gear at R1\'s count (n {N_C}, central relation); mass and width against interfaces/')
CORNER = fv('drive_mass') / 4 + fv('suspension_added_mass') / 4 + 25.0   # kg a driven, sprung wheel (wheel 25 kg, envelope's)
def wheeled(lab, add=0.0, **kw):
    mi = mi_wheeled(LADEN + add, **kw); a, b = vci_wheeled(mi); b = vci_table50(mi) if mi > 40 else b
    return lab, mi, a, b, add
def tracked(lab, add, **kw):
    mi = mi_tracked(LADEN + add, **kw); a, b = vci_tracked(mi); return lab, mi, a, b, add
DEF_BASE = 'today: 4 x 180/90-16 AF302, 2.2 bar'
variants = [
    (wheeled(DEF_BASE), BODY, 'none'),
    (wheeled('wider tyres, 250 mm section (OD kept)', add=4 * 6.0, width=0.25), TRACK + 0.25 + 0.01,
     'body 1.36 m > 1.29: ten rovers no longer two abreast on 2 trucks (run 328: 4 trucks); +24 kg (ours)'),
    (wheeled('wider tyres, 300 mm section (OD kept)', add=4 * 10.0, width=0.30), TRACK + 0.30 + 0.01,
     'body 1.41 m; 4 trucks; +40 kg (ours)'),
    (wheeled('larger diameter, 0.90 m (body +0.086 m)', add=4 * 12.0, od=0.90, clear=CLEAR + (0.90 - OD) / 2), BODY,
     'cradle and tube axis +0.086 m (tube_axis_height_min 0.912 -> 0.998 vs pile tops 1.21); +48 kg; drive torque +24 % (ours)'),
    (wheeled('larger diameter, 1.00 m (body +0.136 m)', add=4 * 20.0, od=1.00, clear=CLEAR + (1.00 - OD) / 2), BODY,
     'tube axis min 1.048 m; +80 kg; drive torque +37 % (ours)'),
    (wheeled('six wheels (3 axles, all driven)', add=2 * CORNER, n_tyres=6, n_axles=3), BODY,
     f'+{2*CORNER:.0f} kg (2 driven, sprung corners: drive, strut, wheel, the envelope\'s per-corner masses)'),
    (tracked('tracks, 4 rubber track units 0.18 x 0.90 m', 4 * 35.0, width=0.18, length=0.90, units=4, bogies=16, pitch=0.072),
     BODY, '+140 kg (4 x 35 kg over the wheel, ours); unit length 0.90 m within the 4.60 m wheelbase'),
    (tracked('tracks, 4 rubber track units 0.30 x 0.90 m', 4 * 50.0, width=0.30, length=0.90, units=4, bogies=16, pitch=0.072),
     TRACK + 0.30 + 0.01, 'body 1.41 m; 4 trucks; +200 kg (ours)'),
    (wheeled('lighter 8-module bay (every bay)', add=LADEN8 - LADEN), BODY, f'none to the rover; {bmass(bay8):.1f} kg bay; modules a day x 8 / {sum(mods)/len(mods):.2f} (the record\'s modules a rover-set bay)'),
]
r2 = []
n = N_C; f = RELS[CENTRAL]
for (lab, mi, a, b, add), body, cost in variants:
    v = f(a, b, n); mc, c = chain(v); kk = kpis(c)
    if 'bay' in lab:   # every bay of 8 modules: the cell's bays a day held, modules a bay 8 / the record's rover-set mean
        MPB = sum(mods) / len(mods); kk = {q: round(x * 8 / MPB) for q, x in kk.items()}
    mass = EMPTY + add if 'bay' not in lab else EMPTY
    r2.append(dict(lever=lab, mi=round(mi, 1), vci1=round(a, 1), vci50=round(b, 1), vci=round(v, 1), chain=c, kpi=kk,
                   mass_counted=round(mass, 1), gate_margin=round(GATE - mass, 1), body=round(body, 3),
                   aisle_margin=round(3.33 - max(body, 1.60), 2), cost=cost))
# tyre pressure: the MI has no pressure term (ANAMOB table A2: deflection held at the recommended pressure); the WES
# clay numeric (ANAMOB eq. 7b) Nc = RCI b d / W (delta/h)^0.5 / (1 + b/2d): at a fixed Nc, required RCI ~ (h/delta)^0.5
D0 = fv('tyre_deflection_ratio')
base_r = [r for r in r2 if r['lever'] == DEF_BASE][0]
for d1, note in ((0.28, 'the envelope\'s soil-inflation point (run 370)'), (0.35, 'ours: a farm IF/VF tyre\'s low-pressure deflection')):
    v = base_r['vci'] * (D0 / d1) ** 0.5; mc, c = chain(v); kk = kpis(c)
    r2.append(dict(lever=f'lower tyre pressure, deflection {D0} -> {d1} ({note})', mi=None, vci1=None, vci50=None,
                   vci=round(v, 1), chain=c, kpi=kk, mass_counted=EMPTY, gate_margin=round(GATE - EMPTY, 1), body=BODY,
                   aisle_margin=round(3.33 - 1.60, 2),
                   cost='AF302 rated 720 kg at 2.0 bar vs 732 kg needed on a 15 % grade: a larger tyre (wider or taller) to carry it'))
r2.sort(key=lambda r: -r['kpi']['mid'])
print(f'{"lever":66s} {"MI":>6s} {"VCI1":>5s} {"VCI50":>5s} {"VCI_n":>5s} {"thr":>6s} {"loss %":>6s} {"a day":>6s} {"low-high":>9s} '
      f'{"mass":>7s} {"gate":>6s} {"body m":>6s}  cost')
for r in r2:
    c = r['chain']['mid']
    print(f'{r["lever"][:66]:66s} {r["mi"] or 0:6.1f} {r["vci1"] or 0:5.1f} {r["vci50"] or 0:5.1f} {r["vci"]:5.1f} {c["threshold"]:6.3f} '
          f'{100*c["loss"]:6.2f} {r["kpi"]["mid"]:6d} {r["kpi"]["low"]:4d}-{r["kpi"]["high"]:<4d} {r["mass_counted"]:7.1f} '
          f'{r["gate_margin"]:+6.1f} {r["body"]:6.2f}  {r["cost"]}')
print('MI of tracks (ANAMOB table A1): contact pressure on 4 units, track factor = width in / 100, bogie factor on 16 road '
      'wheels with 72 mm pitch shoes (ours), grousers < 1.5 in, clearance 0.20 m; the aisle is 3.33 m (rover.md), '
      'the swept width at full lock 1.60 m (run 140) binds before any body here')
OUT['R2'] = r2

# ------------------------------------------------------------------ R3. a stock of bays
head('R3. A stock of bays, re-weighed at main\'s threshold (hourly record 2015-2024)')
sys.path.insert(0, os.path.join(MAIN, 'site'))
with contextlib.redirect_stdout(io.StringIO()):
    import site_inputs, site_cell_window
    from site_geometry import Site
inp = site_inputs.read(MAIN)
if (-1.0, ()) not in KPI_CACHE:   # the fleet alone (cached as key -1 with --cache)
    KPI_CACHE[(-1.0, ())] = site_cell_window.run_case(inp, 1000, 1.0, site_cell_window.UNLIMITED, False)['modules_per_day']
    if CACHE: json.dump({str(k[0]): v for k, v in KPI_CACHE.items()}, open(CACHE, 'w'))
fleet = KPI_CACHE[(-1.0, ())]
site = Site(inp['site'], inp['rover']['bay_length']); bl = max(inp['rover']['bay_length'].values()); SM_ = site_cell_window.STAND_M
area_bay = (bl + 2 * SM_[0]) * (site.module_length + SM_[1]) + SM_[2] * (site.module_length + SM_[1])
H_WORK = H_WEATHER * (1 - MUD_MAIN)
c_rate, f_rate = k0 / H_WORK, fleet / H_WORK          # rover-set modules a worked hour: the system (cell-bound), the fleet alone
tot_mod = 194480; tot_bays = 22880; rover_share = 1 - 0.0995      # reference: modules, bays; the row-end crew's share
CELL_DAY = c_rate * H_WEATHER                          # rover-set modules the cell builds in a day's hours after the weather
bays_per_cellday = CELL_DAY / rover_share / (tot_mod / tot_bays)
print(f'main: {k0} a day over {H_WORK:.2f} h worked = {c_rate:.1f} rover-set modules a worked hour; the fleet alone '
      f'(site_cell_window: a cell that never keeps a rover waiting) {fleet:.0f} a day = {f_rate:.1f} an hour; slack {f_rate - c_rate:.1f} an hour')
print(f'one cell-day (ours: the cell\'s rate over the {H_WEATHER} h a day after the weather) = {CELL_DAY:.0f} rover-set modules = '
      f'{bays_per_cellday:.0f} bays; a bay on its stand {area_bay:.1f} m2 (site_cell_window\'s stand density, task 389, STAND_M ours)')
# working days and spells
day_h = defaultdict(lambda: [0, 0])     # date -> [hours not stopped by the weather, of them mud]
for r in ww:
    if stopped(r): continue
    d = r['lt'].date(); day_h[d][0] += 1; day_h[d][1] += r['sm'] > 0.293
def spells(thr):
    dh = defaultdict(lambda: [0, 0])
    for r in ww:
        if stopped(r): continue
        d = r['lt'].date(); dh[d][0] += 1; dh[d][1] += r['sm'] > thr
    days = sorted(dh); out = []; run = 0
    for d in days:
        if dh[d][1] * 2 > dh[d][0]: run += 1
        elif run: out.append(run); run = 0
    if run: out.append(run)
    return out, len(days)
sp, nd = spells(0.293)
BINS = [(1, 1), (2, 2), (3, 5), (6, 10), (11, 20), (21, 50), (51, 10000)]
print(f'wet spells at 0.293 (a working day is mud when over half its hours not stopped by the weather are; {nd} working days, '
      f'{sum(sp)} mud days = {100*sum(sp)/nd:.1f} %, {len(sp)} spells, median {statistics.median(sp):g} d, longest {max(sp)} d):')
dist = []
for a, b in BINS:
    k = [s for s in sp if a <= s <= b]
    dist.append(dict(days=f'{a}-{b}' if b < 10000 else f'>{a-1}', spells=len(k), mud_days=sum(k), share=round(sum(k) / sum(sp), 3)))
    print(f'  {dist[-1]["days"]:>6s} working days: {len(k):4d} spells, {sum(k):5d} mud days ({100*sum(k)/sum(sp):5.1f} % of mud days)')
def simulate(thr, stock_days):
    """Hour by hour over the reference window 2015-2024: a weather-stopped hour does nothing; a mud hour the cell builds
    c into the stock up to its cap, the rovers stand; a dry hour the rovers place the cell's c and up to the fleet's
    slack from the stock. Returns rover-set modules placed / those placed with no stock."""
    cap = stock_days * CELL_DAY; s = 0.0; placed = 0.0; dry = 0
    for r in ww:
        if stopped(r): continue
        if r['sm'] > thr:
            s = min(cap, s + c_rate)
        else:
            dry += 1; take = min(s, f_rate - c_rate); s -= take; placed += c_rate + take
    return placed / (dry * c_rate)
USD_GRAVEL_MOD = 84000 / 1285          # 463: new gravel at least US$84k for a day's stock (its cell-day at 1,285 a day)
SITE_MOD = tot_mod * rover_share
USD_DAY = 62000 / (SITE_MOD / 1285 - SITE_MOD / (1285 + 49))   # 463: US$62k earned by 417's +49 a day at 1,285: per site-day
print(f'463\'s prices, per module stocked US${USD_GRAVEL_MOD:.1f} (US$84k / 1,285); per site-day saved US${USD_DAY/1000:.1f}k '
      f'(US$62k / the {SITE_MOD/1285 - SITE_MOD/1334:.2f} days 417\'s +49 a day saved at 1,285)')
r3 = []
for sd in (0.5, 1, 2, 5):
    row = dict(stock_cell_days=sd, bays=round(sd * bays_per_cellday), ha=round(sd * bays_per_cellday * area_bay / 1e4, 2))
    for lab in ('low', 'mid', 'high'):
        thr = c50[lab]['threshold']; ratio = simulate(thr, sd); kb = kpi(c50[lab]['H'])
        row[lab] = dict(ratio=round(ratio, 4), kpi=round(kb * ratio))
    days_saved = SITE_MOD / k0 - SITE_MOD / row['mid']['kpi']
    row.update(days_saved=round(days_saved, 1), earned_usd=round(days_saved * USD_DAY), gravel_usd=round(sd * CELL_DAY * USD_GRAVEL_MOD))
    r3.append(row)
    print(f'  stock {sd:3g} cell-days = {row["bays"]:4d} bays, {row["ha"]:5.2f} ha: {row["mid"]["kpi"]} a day '
          f'({row["low"]["kpi"]}-{row["high"]["kpi"]}; x{row["mid"]["ratio"]:.3f}), site {days_saved:.1f} days sooner, '
          f'earned US${row["earned_usd"]/1000:.0f}k against new gravel US${row["gravel_usd"]/1000:.0f}k')
OUT['R3'] = dict(fleet_alone=fleet, c_rate=c_rate, f_rate=f_rate, cell_day=CELL_DAY, bays_per_cellday=bays_per_cellday,
                 area_bay=area_bay, spells=dist, n_spells=len(sp), longest=max(sp), median=statistics.median(sp), stocks=r3)
# stock with R1's threshold too (levers compound)
c1 = R1C['chain']; both = {}
for lab in ('low', 'mid', 'high'):
    both[lab] = round(kpi(c1[lab]['H']) * simulate(c1[lab]['threshold'], 1))
print(f'  with R1\'s threshold ({c1["mid"]["threshold"]}) and a 1 cell-day stock: {both["mid"]} a day ({both["low"]}-{both["high"]})')
OUT['R3']['with_R1_1day'] = both

# ------------------------------------------------------------------ R5. every lever
head('R5. Every lever, modules a day at the chain\'s low-loss / mid / high-loss edge (main: '
     f'{kpi(c50["low"]["H"])} / {k0} / {kpi(c50["high"]["H"])})')
r5 = [('main today (VCI50, 0.293)', 'site', kpi(c50['low']['H']), k0, kpi(c50['high']['H']))]
for r in r1:
    if r['relation'] != 'VCI50 (main, 469)':
        r5.append((f'R1 {r["relation"]}, n {r["n"]}', 'site (a reading of the ground; no machine changes)', r['kpi']['low'], r['kpi']['mid'], r['kpi']['high']))
for r in r2:
    if r['lever'] != DEF_BASE:
        r5.append((f'R2 {r["lever"]} (at R1 n {N_C})', 'rover cell (C13)' if 'bay' not in r['lever'] else 'rover cell and site (C13)',
                   r['kpi']['low'], r['kpi']['mid'], r['kpi']['high']))
for r in r3:
    r5.append((f'R3 stock {r["stock_cell_days"]:g} cell-days ({r["ha"]} ha)', 'site (stands: rover cell\'s)', r['low']['kpi'], r['mid']['kpi'], r['high']['kpi']))
r5.append((f'R1 central + R3 stock 1 cell-day', 'site', both['low'], both['mid'], both['high']))
r5.sort(key=lambda x: -x[3])
def gear(lab, mid): return '%+d' % (mid - R1C['kpi']['mid']) if lab.startswith('R2') else ''
print(f'{"lever":80s} {"low":>5s} {"mid":>5s} {"high":>5s} {"vs main":>8s} {"vs R1":>6s}  owner   (vs R1: the gear\'s own gain over R1 central, {R1C["kpi"]["mid"]})')
for lab, own, lo, mid, hi in r5:
    print(f'{lab[:80]:80s} {lo:5d} {mid:5d} {hi:5d} {mid - k0:+8d} {gear(lab, mid):>6s}  {own}')
OUT['R5'] = [dict(lever=a, owner=b, low=c, mid=d, high=e) for a, b, c, d, e in r5]
json.dump(OUT, open(os.path.join(HERE, 'mud_470.json'), 'w'), indent=1, default=str)
