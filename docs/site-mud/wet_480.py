"""Task 480: what wet ground costs conventional builds near Bomen, and what of their practice the system could use.

    site/weather/weather.sh DATA                                   # hours.json + sm.json (ERA5-Land 0-7 cm), ~2 min
    python3 -I docs/site-mud/wet_480.py MAIN DATA > docs/site-mud/wet_480.txt     # ~3 min; writes wet_480.json

MAIN: a checkout of solar-bay-assembly's main (run at 17f69900); its site/weather/weather.py, site/reference_site.json and
site/site_run.py are read and run, nothing is changed. DATA: weather.sh's directory; this script adds DATA/era5land_*.json
(one Open-Meteo call per other site, no key) and DATA/rec480.jsonl.gz (site_run.py --record).

A. The model's mud rule over the months of real builds (R1's theta overlay): the share of the reference window's hours
   (07-18, weather stops removed) with ERA5-Land 0-7 cm theta over 0.293 at Bomen's cell; at the other builds' own cells
   the share of 07-18 hours over 0.293 (no weather removal; Bomen's soil threshold, a proxy). And the model's own build
   from each build's start date: calendar days to bank the reference build's hours (207.6 d x 5.62 h), with the mud rule
   and without it, as site_start_years.py banks them (weather.py's daily hours).
B. Practices as mud thresholds, each through task 469's chain as task 470 coded it (VCI psi -> CL moisture limit ->
   theta at Bomen's 9 SLGA points on ERA5-Land's scale -> share of hours worked), and the model run at that share
   (site_run.py --hours H, H = 9.11 x (1 - share) / (1 - 0.383), task 470's hours_at).
C. Lanes in use (R3, mats moved with the work): from the record, the corridor lane metres and aisle metres the rovers
   drive each working day (a record day is 5.62 h; the lanes a calendar day needs are those of 9.11 / 5.62 record days
   when the mats let the work go on).
D. Costs against the win (ours, labelled): mats bought or hired, labour to move them, lime stabilisation of the
   corridor lanes, against the build days and paid person-hours saved.
"""
import sys, os, io, json, math, gzip, re, subprocess, contextlib, statistics, datetime, collections, urllib.request

MAIN, DATA = [os.path.abspath(a) for a in sys.argv[1:3]]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
def head(s): print('\n' + s); print('=' * len(s))

# ------------------------------------------------------------------ the model's weather rows (weather.py, unchanged)
WPY = os.path.join(MAIN, 'site', 'weather', 'weather.py')
sys.argv = [WPY, os.path.join(DATA, 'hours.json')]
g = {'__file__': WPY, '__name__': 'wp'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(WPY).read(), WPY, 'exec'), g)
rows, win, stopped, W = g['rows'], g['win'], g['stopped'], g['W']
base = win['reference']['share']
ref = json.load(open(os.path.join(MAIN, 'site', 'reference_site.json')))['operations']
H_WEATHER, MUD_MAIN = ref['hours_a_day']['value'], ref['mud_days']['value']
vals = [(r['sm'], stopped(r)) for r in W]
def share(thr, sel=None):
    v = vals if sel is None else [(r['sm'], stopped(r)) for r in W if sel(r)]
    return sum(1 for s, st in v if s > thr and not st) / len(v) / (1 - base)
def hours_at(loss): return H_WEATHER * (1 - loss) / (1 - MUD_MAIN)

# ------------------------------------------------------------------ the chain (469's, as 470 codes it in mud_470.py)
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
def equiv(target):
    lo, hi = 0.15, 0.50
    while hi - lo > 1e-5:
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if share(m) > target else (lo, m)
    return (lo + hi) / 2
def chain(psi):
    mc = mc_limit(psi)
    thr = [to_model(mc / 100 * bd, ll, dul, 1 - bd / 2.65) for bd, ll, dul in PTS]
    s = sum(share(t) for t in thr) / 9
    t = round(equiv(s), 3)
    return mc, t, share(t)
KPI = {}
def kpi(H=None):
    k = None if H is None else round(H, 3)
    if k not in KPI:
        cmd = [sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py')] + ([] if H is None else ['--hours', '%.3f' % H])
        out = subprocess.run(cmd, cwd=MAIN, capture_output=True, text=True).stdout
        m = re.search(r"modules placed a day by the working system's rovers \(over the whole build\): (\d+)", out)
        d = re.search(r"days to build: the site ([\d.]+)", out)
        KPI[k] = (int(m.group(1)), float(d.group(1)))
    return KPI[k]

# ------------------------------------------------------------------ A. theta over the months of real builds
head('A. The model\'s mud rule over real builds\' months (R1 overlay)')
print(f'main: share of the hours worked over 0.293 at Bomen\'s cell, 2015-2024: {100 * share(0.293):.2f} % (main\'s mud_days {100 * MUD_MAIN:.2f} %)')
BUILDS = [  # name, cell (lat, lon), first day, last day, what the window is (sources in the report)
    ('Bomen (Beon), modules: first row to mechanical completion', None, '2019-08-23', '2020-01-31'),
    ('Avonlie (Beon), first rows to last module', (-34.93, 146.55), '2022-06-15', '2023-03-31'),
    ('Wyalong, construction start to mid-2023', (-33.93, 147.24), '2022-06-09', '2023-06-30'),
    ('Sunraysia (Decmil), 2019 build to mechanical completion', (-34.70, 143.55), '2019-01-15', '2019-12-15'),
]
def era5land(lat, lon):
    f = os.path.join(DATA, f'era5land_{lat}_{lon}.json')
    if not os.path.exists(f):
        u = (f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2019-01-01'
             f'&end_date=2023-12-31&hourly=soil_moisture_0_to_7cm&timezone=Australia%2FSydney&models=era5_land')
        open(f, 'wb').write(urllib.request.urlopen(u, timeout=120).read())
    h = json.load(open(f))['hourly']
    return [(datetime.datetime.fromisoformat(t), v) for t, v in zip(h['time'], h['soil_moisture_0_to_7cm']) if v is not None]
A = []
for name, cell, d0, d1 in BUILDS:
    a, b = datetime.date.fromisoformat(d0), datetime.date.fromisoformat(d1)
    sel = lambda r: a <= r['lt'].date() <= b
    s_bomen = share(0.293, sel)
    mean_b = statistics.mean(r['sm'] for r in W if sel(r))
    rec = dict(build=name, start=d0, end=d1, bomen_cell_share=round(s_bomen, 4), bomen_cell_mean_theta=round(mean_b, 3))
    line = f'{name} {d0}..{d1}: at Bomen\'s cell {100 * s_bomen:.1f} % of hours worked over 0.293 (mean theta {mean_b:.3f})'
    if cell:
        hs = [(t, v) for t, v in era5land(*cell) if a <= t.date() <= b and 7 <= t.hour < 18]
        own = sum(v > 0.293 for t, v in hs) / len(hs)
        rec.update(own_cell=cell, own_cell_share_0718=round(own, 4), own_cell_mean_theta=round(statistics.mean(v for t, v in hs), 3))
        line += f'; at its own cell {cell} {100 * own:.1f} % of 07-18 hours over 0.293 (mean {rec["own_cell_mean_theta"]:.3f})'
    print(line); A.append(rec)
OUT['builds'] = A

# the model's own build from each start: days to bank the reference build's hours, with and without the mud rule
NEED_H = 207.59 * 5.62   # the reference build's hours worked (site_run.py, main)
mud_d, dry_d = collections.defaultdict(float), collections.defaultdict(float)
for r in rows: mud_d[r['wd']] += 0; dry_d[r['wd']] += 0
for r in W:
    st = stopped(r)
    dry_d[r['wd']] += 0 if st else 1
    mud_d[r['wd']] += 0 if (st or r['sm'] > 0.293) else 1
# weather.py's hours are window hours less the weather; the model works 5.62 of 9.11 a day after the weather (breaks
# and mud): scale the bank so that the 2015-2024 mean day banks the model's 5.62 h with mud (and 9.11 x 5.62/(9.11 x
# (1 - mud)) without it)
days_all = sorted(d for d in mud_d if datetime.date(2015, 1, 1) <= d <= datetime.date(2024, 12, 31))
k_mud = 5.62 / (sum(mud_d[d] for d in days_all) / len(days_all))
k_dry = 5.62 / (1 - MUD_MAIN) / (sum(dry_d[d] for d in days_all) / len(days_all))
def bank(start, avail, k):
    d, acc, n = start, 0.0, 0
    while acc < NEED_H:
        if d not in avail: return None
        acc += k * avail[d]; n += 1; d += datetime.timedelta(days=1)
    return n
print(f'\nthe model\'s reference build from a start date: calendar days to work its {NEED_H:.0f} h (mean-year scale: '
      f'{k_mud:.3f} h worked per weather.py hour with mud, {k_dry:.3f} without)')
MB = {}
for lab, d0 in (('Bomen, 2019-08-23', '2019-08-23'), ('Avonlie, 2022-06-15', '2022-06-15'), ('Wyalong, 2022-06-09', '2022-06-09')):
    s = datetime.date.fromisoformat(d0)
    m, n = bank(s, mud_d, k_mud), bank(s, dry_d, k_dry)
    MB[lab] = dict(with_mud=m, without_mud=n)
    print(f'  {lab}: {m} days with the mud rule, {n} without it (mud stretches the build x{m / n:.2f})')
OUT['model_builds'] = MB
# the conventional pair (both Beon EPC, both about 250 workers at peak; sources in the report)
CONV = {'Bomen': dict(modules=310000, days=(datetime.date(2020, 1, 31) - datetime.date(2019, 8, 23)).days),
        'Avonlie': dict(modules=455868, days=(datetime.date(2023, 3, 31) - datetime.date(2022, 6, 15)).days)}
for k, v in CONV.items(): v['per_day'] = round(v['modules'] / v['days'])
conv_ratio = (CONV['Avonlie']['days'] / CONV['Avonlie']['modules']) / (CONV['Bomen']['days'] / CONV['Bomen']['modules'])
mod_ratio = MB['Avonlie, 2022-06-15']['with_mud'] / MB['Bomen, 2019-08-23']['with_mud']
mod_dry_ratio = MB['Avonlie, 2022-06-15']['without_mud'] / MB['Bomen, 2019-08-23']['without_mud']
print(f'\nconventional (Beon, ~250 workers at peak): Bomen {CONV["Bomen"]["modules"]} modules in {CONV["Bomen"]["days"]} days '
      f'({CONV["Bomen"]["per_day"]} a day, 2019 dry), Avonlie {CONV["Avonlie"]["modules"]} in {CONV["Avonlie"]["days"]} days '
      f'({CONV["Avonlie"]["per_day"]} a day, 2022-23 wet)')
print(f'  time per module, wet build / dry build: conventional x{conv_ratio:.2f}; the model\'s system x{mod_ratio:.2f} '
      f'(x{mod_dry_ratio:.2f} from the weather alone, without the mud rule)')
s_b, s_a = A[0]['bomen_cell_share'], A[1]['bomen_cell_share']
print(f'  ours: charged wholly to wet ground, the conventional wet build lost at most {100 * (1 - 1 / conv_ratio):.0f} % of its '
      f'dry pace; the mud rule took {100 * s_a:.0f} % of the hours worked over Avonlie\'s months at Bomen\'s cell '
      f'({100 * s_b:.0f} % over Bomen\'s)')
OUT['conventional'] = dict(CONV, time_per_module_ratio=round(conv_ratio, 3), model_ratio=round(mod_ratio, 3),
                           model_ratio_no_mud=round(mod_dry_ratio, 3))

# ------------------------------------------------------------------ B. practices as thresholds, run in the model
head('B. Practices as mud thresholds, run in the model (site_run.py --hours H)')
k_main = kpi()
print(f'main (site_run.py, no flag): {k_main[0]} a day, {k_main[1]} days')
G = 2600 * 9.81
CASES = [
    ('wait (main): VCI50 75.7 psi on soil corridor lanes (469)', 75.7),
    ('mats (or lime) on the corridor lanes in use: the aisle binds, VCI20 65.8 psi (470, ours log-linear)', 65.8),
    ('mats on lanes and aisles, conservative: every pass a first pass, VCI1 33.4 psi (469)', 33.4),
]
B = []
for lab, psi in CASES:
    mc, t, s = chain(psi)
    H = hours_at(s); k = kpi(None if psi == 75.7 else H)
    B.append(dict(case=lab, vci_psi=psi, mc=round(mc, 2), threshold=t, share=round(s, 4), H=round(H, 3), kpi=k[0], days=k[1]))
    print(f'  {lab}\n    MC {mc:.1f} % -> theta {t:.3f} -> {100 * s:.2f} % of the hours worked lost'
          + ('' if psi == 75.7 else f'; site_run.py --hours {H:.3f}') + f': {k[0]} a day, {k[1]} days')
# mats with full spread: an axle (both wheels, 1.10 m track) on one 2.4 x 1.2 m mat laid across the lane (ours)
q = (G / 2) / 2.88 + 36 * 9.81 / 2.88
su_need = q / math.pi                     # kPa: the elastic limit of a clay under a flexible footing (pi x su), ours
print(f'  mats on lanes and aisles, full spread (ours): an axle {G / 2 / 1000:.2f} kN on a 2.88 m2 mat -> {q / 1000:.2f} kPa, '
      f'needs su >= {su_need / 1000:.2f} kPa (pi x su): below a clay\'s strength at its liquid limit (about 1.7 kPa, ours), '
      f'so only standing water stops it; at theta over 0.400 / 0.420 (ERA5-Land saturation 0.439):')
for t in (0.400, 0.420):
    s = share(t); H = hours_at(s); k = kpi(H)
    B.append(dict(case=f'mats full spread, theta {t}', threshold=t, share=round(s, 4), H=round(H, 3), kpi=k[0], days=k[1]))
    print(f'    theta {t:.3f}: {100 * s:.2f} % lost; site_run.py --hours {H:.3f}: {k[0]} a day, {k[1]} days')
s = 0.0; H = hours_at(s); k = kpi(H)
B.append(dict(case='no mud at all (bound)', threshold=None, share=0.0, H=round(H, 3), kpi=k[0], days=k[1]))
print(f'  no mud at all (bound): site_run.py --hours {H:.3f}: {k[0]} a day, {k[1]} days')
OUT['practices'] = B

# ------------------------------------------------------------------ C. lanes in use, from the record
head('C. Lanes the rovers use each working day (main\'s record)')
rec = os.path.join(DATA, 'rec480.jsonl.gz')
if not os.path.exists(rec):
    subprocess.run([sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py'), '--record', rec], cwd=MAIN,
                   capture_output=True, text=True, check=True)
geo, trips, nrows = None, [], 0
for line in gzip.open(rec, 'rt'):
    o = json.loads(line)
    if o['type'] == 'header': geo = o['geometry']
    elif o['type'] == 'rover' and o['trip'] in ('out', 'back'): trips.append(o)
    elif o['type'] == 'row': nrows += 1
DAY_S = 5.62 * 3600
cor = geo['corridors_y']; cw = geo['corridor_width_m']; roads = geo['roads_x']; rw = geo['road_width_m']
def in_cor(y): return any(abs(y - c) <= cw / 2 + 1e-6 for c in cor)
def on_road(x): return any(abs(x - r) <= rw / 2 + 1e-6 for r in roads)
lane_day = collections.defaultdict(set); aisle_day = collections.defaultdict(set)
for o in trips:
    p = o['points']
    for (t1, x1, y1), (t2, x2, y2) in zip(p, p[1:]):
        d = int(t1 // DAY_S)
        if abs(y1 - y2) < 1e-6 and in_cor(y1) and abs(x2 - x1) > 0.5:            # along a corridor lane
            for x in range(int(min(x1, x2)), int(max(x1, x2)) + 1): lane_day[d].add((round(y1, 1), x))
        elif abs(x1 - x2) < 1e-6 and abs(y2 - y1) > 0.5 and not on_road(x1):       # north-south off the roads
            for y in range(int(min(y1, y2)), int(max(y1, y2)) + 1):
                (lane_day if in_cor(y) else aisle_day)[d].add((round(x1, 1), y))
days = sorted(set(lane_day) | set(aisle_day))
L = sorted(len(lane_day[d]) for d in days); Ai = sorted(len(aisle_day[d]) for d in days)
def q(v, f): return v[min(len(v) - 1, int(f * len(v)))]
REAL = H_WEATHER / 5.62    # record days in a calendar day worked on mats (9.11 h)
lane_all = set().union(*lane_day.values())
lane_cal = []
for i in range(len(days)):
    seen = set()
    for d in days[i:i + 2]: seen |= lane_day[d]
    lane_cal.append(len(seen))
lane_cal.sort()
print(f'{len(days)} record days of 5.62 h; corridor metres driven a record day (lanes and the links from a lane to a row end): median {statistics.median(L):.0f}, '
      f'p90 {q(L, 0.9)}, max {L[-1]}; over the build {len(lane_all)} m (the E-W lanes alone are {len(cor) * 2 * geo["width_m"]:.0f} m)')
print(f'aisle metres driven a record day: median {statistics.median(Ai):.0f}, p90 {q(Ai, 0.9)}, max {Ai[-1]}')
print(f'a calendar day worked on mats is {REAL:.2f} record days: lane metres over two record days, median '
      f'{statistics.median(lane_cal):.0f}, p90 {q(lane_cal, 0.9)}, max {lane_cal[-1]}')
new = [len(lane_day[b] - lane_day[a]) for a, b in zip(days, days[1:])]
print(f'lane metres new each record day (to be matted ahead): median {statistics.median(new):.0f}, p90 {q(sorted(new), 0.9)}')
OUT['lanes'] = dict(record_days=len(days), lane_m_day_median=statistics.median(L), lane_m_day_p90=q(L, 0.9), lane_m_day_max=L[-1],
                    lane_m_2days_p90=q(lane_cal, 0.9), lane_m_2days_max=lane_cal[-1], lane_m_build=len(lane_all),
                    aisle_m_day_median=statistics.median(Ai), aisle_m_day_p90=q(Ai, 0.9), new_lane_m_day_median=statistics.median(new),
                    new_lane_m_day_p90=q(sorted(new), 0.9), rows=nrows)

# ------------------------------------------------------------------ D. costs against the win (ours)
head('D. Costs against the win (ours; prices in the report, A$ excl. GST)')
MAT_M2, MAT_BUY, MAT_HIRE_WK = 2.88, 358.0, (80.0, 150.0)     # Ground Nurse HD 2.4 x 1.2 m; iseekplant hire estimates
LANE_W = 2.4                                                 # a mat across the lane covers both wheel lines (track 1.10 m)
UR_RATE = 60 / 5                                              # mats an hour a person: 4 people and a forklift driver, 60 mats/h
PAID_PH_DAY = 110.0                                           # the site's paid person-hours a day (site_run.py, main)
SYS_USD_DAY = 4.11e6 / (5 * 365 * 0.8)                        # the system's capital a working day (library site.md, run 366)
LANE_M = OUT['lanes']['lane_m_2days_max']
mats_lane = math.ceil(LANE_M * LANE_W / MAT_M2 * 1.1)         # 10 % spare
WET_DAYS = 140.8 / 365                                        # days a year with a mud hour (weather.py table A5, main)
def move_ph_of(m): return m * REAL * LANE_W / MAT_M2 * 2 / UR_RATE                 # lift and lay, a calendar day
move_lo = move_ph_of(OUT['lanes']['new_lane_m_day_median']) * WET_DAYS              # mats moved only on days with a mud hour
move_ph = move_ph_of(OUT['lanes']['new_lane_m_day_median'])                         # central: moved with the work every day
move_hi = move_ph_of(OUT['lanes']['new_lane_m_day_p90'])
k_lane = B[1]['kpi']; d_lane = B[1]['days']; d0 = k_main[1]
saved = d0 - d_lane
print(f'1. Mats on the corridor lanes in use, moved with the work ({k_lane} a day, +{k_lane - k_main[0]}; build {d_lane} days, '
      f'{saved:.1f} fewer):')
print(f'   lanes in use over a calendar day (max) {LANE_M} m x {LANE_W} m -> {mats_lane} mats with 10 % spare: bought '
      f'A${mats_lane * MAT_BUY / 1e3:.0f}k, or hired A${mats_lane * MAT_HIRE_WK[0] * d_lane / 7 / 1e6:.2f}-'
      f'{mats_lane * MAT_HIRE_WK[1] * d_lane / 7 / 1e6:.2f} M over {d_lane:.0f} days')
print(f'   moving them (lift and lay at {UR_RATE:.0f} mats a person-hour): {move_ph:.1f} person-hours a calendar day with the work '
      f'(median new lane; {move_hi:.1f} at p90; {move_lo:.1f} if moved only on the {100 * WET_DAYS:.0f} % of days with a mud hour) '
      f'= {move_ph * d_lane:.0f} ({move_lo * d_lane:.0f}-{move_hi * d_lane:.0f}) over the build; the build saves {saved * PAID_PH_DAY:.0f} paid person-hours '
      f'and {saved:.1f} days of the system (US${saved * SYS_USD_DAY / 1e3:.0f}k of its capital at 80 % of days over 5 years)')
mph_main = k_main[0] * d0 / (PAID_PH_DAY * d0)
mph_lane = k_lane * d_lane / (PAID_PH_DAY * d_lane + move_ph * d_lane)
mph_lane_lo = k_lane * d_lane / (PAID_PH_DAY * d_lane + move_lo * d_lane)
print(f'   modules a paid site person-hour (rover-set): {mph_main:.2f} -> {mph_lane:.2f} ({mph_lane_lo:.2f} moved only on mud days)')
print(f'   ours, break-even: the mats would have to be free and moved for under {saved * PAID_PH_DAY / d_lane:.1f} person-hours a '
      f'day to save labour at all ({move_lo:.1f}-{move_hi:.1f} needed)')
LIME = (3.75, 6.50)   # A$/m2 2009, AustStab trials in the Riverina (3 % lime, 150 mm)
area = len(cor) * 2 * 4 * geo['width_m']
print(f'2. Lime on every corridor lane (permanent; same rule as 1): {area / 1e4:.1f} ha x A${LIME[0]}-{LIME[1]}/m2 (2009) = '
      f'A${area * LIME[0] / 1e6:.2f}-{area * LIME[1] / 1e6:.2f} M, before lime on farmland is agreed with the landholder')
aisle_mats = math.ceil(geo['row_length_m'] * LANE_W / MAT_M2)
rows_day = nrows / d0
k3 = B[2]['kpi']; d3 = B[2]['days']
gain_share = B[0]['share'] - B[2]['share']
wet_rows_day = rows_day * (k3 / k_main[0]) * (gain_share / (1 - B[2]['share']))
aisle_ph = wet_rows_day * aisle_mats * 2 / UR_RATE
print(f'3. Mats in the aisles too ({k3} a day, +{k3 - k_main[0]}, conservative VCI1): each row\'s aisle {geo["row_length_m"]} m '
      f'-> {aisle_mats} mats, laid and lifted for each row built in the hours won ({wet_rows_day:.1f} rows a worked day): '
      f'{aisle_ph:.0f} person-hours a day on top of 1\'s, against the site\'s {PAID_PH_DAY:.0f}')
mph3 = k3 * d3 / (PAID_PH_DAY * d3 + (move_ph + aisle_ph) * d3)
print(f'   modules a paid site person-hour: {mph_main:.2f} -> {mph3:.2f}')
OUT['costs'] = dict(lane_mats=mats_lane, lane_mats_buy_aud=mats_lane * MAT_BUY, lane_move_ph_day=round(move_ph, 1),
                    lane_move_ph_day_range=(round(move_lo, 1), round(move_hi, 1)), mph_lane_mud_days_only=round(mph_lane_lo, 2),
                    days_saved_lane=round(saved, 1), ph_saved_lane=round(saved * PAID_PH_DAY), mph_main=round(mph_main, 2),
                    mph_lane=round(mph_lane, 2), lime_aud=(round(area * LIME[0]), round(area * LIME[1])),
                    aisle_mats_row=aisle_mats, aisle_ph_day=round(aisle_ph), mph_aisles=round(mph3, 2))
json.dump(OUT, open(os.path.join(HERE, 'wet_480.json'), 'w'), indent=1, default=str)
