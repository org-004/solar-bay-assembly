"""Task 477: dated ground records near Bomen against the mud threshold (study only; changes nothing on main).

    python3 -I docs/site-mud/ground_477.py CACHE_DIR [site/weather/weather.py DIR/hours.json MAIN_TREE] > docs/site-mud/ground_477.txt

Reads ERA5-Land hourly 0-7 cm soil moisture (Open-Meteo archive, no key, one call per observation, cached in CACHE_DIR) at
each observation's place and date, over the working window 07:00-18:00 local time (Australia/Sydney), and prints each
observation's call at the thresholds 0.271 / 0.293 / 0.303 / 0.313 m3/m3 against what was observed.
With the three optional arguments (weather.sh's data directory, which also holds sm.json, and a tree of main) it also
prints the mud share of the hours worked and modules a day (site_run.py --hours H, one run at a time) at the ends of the
threshold range the observations support, as task 470 computes H.

Kinds of observation:
  strength  a geotechnical log of the top 0.3 m (consistency, moisture against the plastic limit, DCP blows). The call
            (ours): WET when the top 0.3 m is logged soft or very soft, or firm or softer with MC > PL, or DCP <= 2
            blows/100 mm; DRY when logged stiff or harder, or dry / MC < PL, or granular and medium dense or denser.
  moisture  laboratory moisture content of 0-0.3 m soil samples from contamination investigations (ALS, SGS, Envirolab
            report it on the wet weight; converted here to the dry-weight basis, w / (1 - w)). The call (ours): WET when
            the site median exceeds 23.7 % by dry weight, the chain's own limit (task 469: CL remoulded RCI at the laden
            rover's VCI50). A test of the chain's moisture side only (the CL relation is assumed, not observed).
  news      a dated press statement that the ground was or was not trafficable to farm machinery (regional; weakest).
Independent observations are counted by weather episode (same place within a week, or same day across places).
"""
import json, math, os, re, subprocess, sys, contextlib, io, urllib.request, statistics

CACHE = sys.argv[1]
os.makedirs(CACHE, exist_ok=True)
BOMEN = (-35.06, 147.42)                     # the reference site's ERA5 point (site/weather/weather.sh)
THR = [('0.271 high-loss', 0.271), ('0.293 main', 0.293), ('0.303 (474)', 0.303), ('0.313 low-loss', 0.313)]
PP = 'https://apps.planningportal.nsw.gov.au/prweb/PRRestService/DocMgmt/v1/PublicDocuments/DATA-WORKATTACH-FILE%20PEC-DPE-EP-WORK%20'
def pp(i): return PP + i.replace(' ', '%20') + '%20GMT'
def dry(ws): return [round(100 * (w / 100) / (1 - w / 100), 1) for w in ws]   # wet-weight % -> dry-weight %

# id, kind, episode, date, place, lat, lon, source, what was observed, call
OBS = [
 ('S1', 'strength', 'E1', '2024-07-15', 'Bomen, 116 Bavin Rd (BH01-04)', -35.070, 147.420, pp('AI-2004118!20260129T045706.359'),
  'Inland Geotechnical: topsoil CL to 0.05 m "soft, w ~ pl"; CL-CI to 0.3 m "firm, w ~ pl"', 'wet'),
 ('S2', 'strength', 'E2', '2023-10-26', 'Wagga, 456-474 Plumpton Rd (BH1-8)', -35.163, 147.363, pp('PP-2023-2907!20231222T045105.021'),
  'ACT Geotechnical Engineers: topsoil sandy SILT "dry" to 0.1-0.15 m; slopewash "dry, medium dense to dense" to 0.3-0.4 m', 'dry'),
 ('S3', 'strength', 'E3', '2014-10-28', 'Wagga, Gurwood St (Leagues Club, BH1-5)', -35.110, 147.358,
  'https://meetings.wagga.nsw.gov.au/Open/2020/02/OC_10022020_AGN_3729_AT_files/OC_10022020_AGN_3729_AT_Attachment_17282_7.PDF',
  'ARTL S14-352: fill/topsoil MC<PL very stiff (3 of 5), dry loose sand (1), MC<PL firm (1); "less than optimum moisture"', 'dry'),
 ('S4', 'strength', 'E4', '2014-11-07', 'Wagga, Gurwood St (Leagues Club, BH6-9)', -35.110, 147.358,
  'https://meetings.wagga.nsw.gov.au/Open/2020/02/OC_10022020_AGN_3729_AT_files/OC_10022020_AGN_3729_AT_Attachment_17282_7.PDF',
  'ARTL S14-352: fill/topsoil MC<PL very stiff; dry loose-medium dense gravel; dry-moist very loose sand', 'dry'),
 ('S5', 'strength', 'E5', '2022-11-16', 'Junee, 29 Bolton St (BH1-2)', -34.867, 147.586, pp('PAN-295618!20221224T013236.160'),
  'ARTL SC22-285: topsoil sandy SILT "MC>PL, very soft", seepage 0.1-0.7 m; DCP 0-1 blows/100 mm to 0.4 m', 'wet'),
 ('S6', 'strength', 'E6', '2023-09-04', 'Junee, 14 John Potts Dr (BH1-2)', -34.868, 147.577, pp('PAN-375286!20230926T232824.099'),
  'ARTL SC23-178: sandy SILT / topsoil sandy CLAY "MC<PL, very stiff"; DCP 13, 4, 11 blows/100 mm over 0-0.3 m', 'dry'),
 ('S7', 'strength', 'E7', '2022-07-25', 'Wagga, 80-82 Murray St (BH1-3, 25-26 Jul)', -35.113, 147.361, pp('PPSSTH-342!20260414T054640.085'),
  'ARTL: fill sandy silty CLAY "MC>PL, firm" (BH1-2), natural silty CLAY "MC>PL, firm-stiff" under 0.3 m moist sand fill (BH3)', 'wet'),
 ('S8', 'strength', 'E8', '2022-09-01', 'Wagga, 80-82 Murray St (BH4-6, 31 Aug-3 Sep)', -35.113, 147.361, pp('PPSSTH-342!20260414T054640.085'),
  'ARTL: fill CLAY "MC>PL, soft-firm" (31/08), "MC>PL, firm" (01/09), "MC>PL, soft" (03/09)', 'wet'),
 ('S9', 'strength', 'E9', '2018-08-22', 'Munyabla, 553 Dick Knobels Rd (BH01-08, 22 and 24 Aug)', -35.320, 147.060,
  'https://lockhart.nsw.gov.au/wp-content/uploads/2022/12/Appendix-D-McMahon-Geotech.pdf',
  'DM McMahon: thin topsoil to 0.2 m "generally dry to moderately moist", firm clay below; field MC 8 % at 0.2-0.8 m', 'dry'),
 ('M1', 'moisture', 'E10', '2020-02-13', 'Wagga, Base Hospital (BH501-507, TP501-504)', -35.119, 147.357, pp('PPSSTH-64!20200928T013331.753'),
  'Douglas Partners / Envirolab: 9 samples at 0.1-0.2 m, moisture %% wet weight %s' % [9.9, 16, 9.6, 12, 15, 13, 18, 11, 15], dry([9.9, 16, 9.6, 12, 15, 13, 18, 11, 15])),
 ('M2', 'moisture', 'E11', '2024-04-09', 'Wagga, Charles Sturt University, Maybal Lane (BH1-6)', -35.058, 147.350, pp('PPSSTH-442!20251013T044157.561'),
  'DM McMahon / ALS: 6 samples at 0.0-0.3 m, moisture %% wet weight %s' % [10.8, 11.3, 10.4, 11.7, 10.0, 11.2], dry([10.8, 11.3, 10.4, 11.7, 10.0, 11.2])),
 ('M3', 'moisture', 'E12', '2024-12-04', 'Boorooma, 11 Farrer Rd (8 locations)', -35.060, 147.370, pp('PP-2025-493!20250317T042602.867'),
  'DM McMahon / SGS: 8 samples at 0.0-0.3 m, moisture %% w/w %s' % [15, 10, 12, 11, 9.4, 12, 15, 11], dry([15, 10, 12, 11, 9.4, 12, 15, 11])),
 ('M4', 'moisture', 'E13', '2022-08-03', 'Coolamon, 93 Campbells Lane (12 locations)', -34.830, 147.210, pp('PP-2022-4192!20230227T025815.380'),
  'DM McMahon / ALS: 12 samples at 0-0.3 m, moisture %% wet weight %s' % [15.8, 18.4, 17.6, 15.1, 14.2, 8.9, 13.2, 20.7, 10.4, 16.8, 12.2, 19.7],
  dry([15.8, 18.4, 17.6, 15.1, 14.2, 8.9, 13.2, 20.7, 10.4, 16.8, 12.2, 19.7])),
 ('M5', 'moisture', 'E14', '2019-10-08', 'Coolamon, Wade St (10 surface samples)', -34.820, 147.200, pp('PP-2020-1806!20201127T225519.641'),
  'DM McMahon / ALS: 10 samples at 0-0.2 m, moisture %% wet weight %s' % [3.5, 4.8, 4.4, 3.9, 6.0, 4.6, 2.8, 3.1, 6.2, 3.5], dry([3.5, 4.8, 4.4, 3.9, 6.0, 4.6, 2.8, 3.1, 6.2, 3.5])),
 ('M6', 'moisture', 'E15', '2019-03-22', 'Lake Albert, Brunskill/Mitchell/Silverwood/Birch Rds', -35.170, 147.390, pp('PP-2020-2747!20201127T233747.224'),
  'DM McMahon / ALS: 15 samples "n/1" (depth not stated; ours: the first, surface sample), moisture % wet weight 2.9-6.0', dry([4.3, 4.7, 4.8, 4.5, 4.4, 4.6, 3.6, 2.9, 2.9, 3.5, 4.2, 6.0, 4.4, 5.3])),
 ('M7', 'moisture', 'E16', '2020-09-08', 'Wagga, 1 Simmons St (TP1, TP2 under road base)', -35.106, 147.365, pp('PPSSTH-33!20201001T234134.617'),
  'Envirolab: 2 samples at 0.3-0.4 m (below the top 0.3 m), moisture % wet weight [21, 9.7]', dry([21, 9.7])),
 ('M8', 'moisture', 'E18', '2024-09-11', 'Junee, 192 Waterworks Rd (10 locations)', -34.870, 147.580, pp('PP-2024-1693!20241112T001453.309'),
  'DM McMahon / SGS: samples at 0.0-0.3 m, moisture % w/w 1.6-11.2', dry([3.1, 1.7, 7.5, 5.1, 9.6, 2.5, 3.3, 4.6, 2.4, 6.7, 10.6, 5.8, 5.4, 7.5, 3.6, 3.7, 5.3, 3.6, 4.7, 3.7, 11.2, 1.6])),
 ('N1', 'news', 'E17', '2021-11-16', 'Wagga district (NSW Farmers Wagga chairman)', -35.060, 147.420,
  'https://www.dailyadvertiser.com.au/story/7513011/farmers-fear-more-rain-could-cause-havoc-ahead-of-harvest/',
  'Daily Advertiser 17/11/2021: "the ground in some areas has not been stable enough to carry heavy harvesting machinery"', 'wet'),
]
LIMIT_MC = 23.7

def dist(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0]); dl = math.radians(b[1] - a[1])
    return 6371 * math.acos(min(1, math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)))

def theta(lat, lon, date):
    f = os.path.join(CACHE, f'sm_{lat}_{lon}_{date}.json')
    if not os.path.exists(f):
        u = (f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={date}&end_date={date}'
             '&hourly=soil_moisture_0_to_7cm&timezone=Australia%2FSydney&models=era5_land')
        with urllib.request.urlopen(u, timeout=60) as r: open(f, 'wb').write(r.read())
    d = json.load(open(f)); h = d['hourly']['soil_moisture_0_to_7cm'][7:18]   # hours starting 07:00 .. 17:00 local
    return sum(h) / len(h), min(h), max(h), (d['latitude'], d['longitude'])

def head(s): print('\n' + s); print('=' * len(s))

rows = []
for o in OBS:
    oid, kind, ep, date, place, lat, lon, src, what, call = o
    if kind == 'moisture':
        med = statistics.median(call); n_wet = sum(v > LIMIT_MC for v in call)
        what = what + f'; dry weight median {med:.1f} %, {n_wet} of {len(call)} over {LIMIT_MC} %'
        call = 'wet' if med > LIMIT_MC else 'dry'
    m, lo, hi, cell = theta(lat, lon, date)
    rows.append(dict(id=oid, kind=kind, ep=ep, date=date, place=place, km=dist(BOMEN, (lat, lon)), src=src, what=what,
                     obs=call, theta=m, lo=lo, hi=hi, cell=cell))

head('R1. Dated observations near Bomen, ERA5-Land 0-7 cm theta over 07:00-18:00 local, and each threshold\'s call')
print('agree = Y when the threshold\'s call (wet when the day\'s mean theta is above it) matches the observed call\n')
print('| id | kind | date | place | km from Bomen | ERA5-Land cell | theta mean (min-max) | observed | ' +
      ' | '.join(f'{lab}' for lab, _ in THR) + ' |')
print('|---|---|---|---|---|---|---|---|' + '---|' * len(THR))
for r in rows:
    calls = []
    for lab, t in THR:
        c = 'wet' if r['theta'] > t else 'dry'
        calls.append(f'{c} {"Y" if c == r["obs"] else "N"}')
    print(f'| {r["id"]} | {r["kind"]} | {r["date"]} | {r["place"]} | {r["km"]:.0f} | {r["cell"][0]:.2f}, {r["cell"][1]:.2f} | '
          f'{r["theta"]:.3f} ({r["lo"]:.3f}-{r["hi"]:.3f}) | {r["obs"]} | ' + ' | '.join(calls) + ' |')
print('\nWhat each observed (source URL):')
for r in rows: print(f'  {r["id"]} {r["date"]}: {r["what"]}\n      {r["src"]}')

head('R2. Agreement by threshold, and the threshold range each set of observations supports')
def fit(sel, lab):
    s = [r for r in rows if r['kind'] in sel]
    eps = len({r['ep'] for r in s})
    print(f'\n{lab}: {len(s)} observations, {eps} independent (weather episodes), '
          f'{sum(r["obs"] == "wet" for r in s)} wet / {sum(r["obs"] == "dry" for r in s)} dry; '
          f'inside 0.27-0.32: {sum(0.27 <= r["theta"] <= 0.32 for r in s)}')
    for l, t in THR:
        ok = sum(('wet' if r['theta'] > t else 'dry') == r['obs'] for r in s)
        print(f'  {l:16s}: agrees with {ok} of {len(s)}')
    grid = [round(0.20 + i * 0.001, 3) for i in range(201)]
    err = {t: sum(('wet' if r['theta'] > t else 'dry') != r['obs'] for r in s) for t in grid}
    best = min(err.values()); ok = [t for t in grid if err[t] == best]
    gaps = any(round(b - a, 3) > 0.001 for a, b in zip(ok, ok[1:]))
    print(f'  fewest disagreements {best}: thresholds {ok[0]:.3f}-{ok[-1]:.3f} of the 0.200-0.400 grid'
          + (' (not contiguous)' if gaps else ''))
    wd = [r['theta'] for r in s if r['obs'] == 'dry']; ww = [r['theta'] for r in s if r['obs'] == 'wet']
    print(f'  wettest day observed dry {max(wd) if wd else float("nan"):.3f}; '
          f'driest day observed wet {min(ww) if ww else float("nan"):.3f}')
    return ok[0], ok[-1], best
def loo(sel):
    # each observation inside 0.26-0.32 left out in turn: how far the strength range moves
    keep = [r for r in rows if r['kind'] in sel]
    grid = [round(0.20 + i * 0.001, 3) for i in range(201)]
    inb = [r for r in keep if 0.26 <= r['theta'] <= 0.32]
    cases = [[r] for r in inb] + [[r for r in inb if r['obs'] == 'wet'], [r for r in inb if r['obs'] == 'dry']]
    for out in cases:
        r0 = dict(id='+'.join(r['id'] for r in out), obs='/'.join(sorted({r['obs'] for r in out})),
                  theta=max(r['theta'] for r in out))
        s = [r for r in keep if all(r is not o for o in out)]
        err = {t: sum(('wet' if r['theta'] > t else 'dry') != r['obs'] for r in s) for t in grid}
        b = min(err.values()); ok = [t for t in grid if err[t] == b]
        print(f'  without {r0["id"]} ({r0["obs"]}): {ok[0]:.3f}-{ok[-1]:.3f} ({b} disagreements)')
S = fit({'strength'}, 'Strength (geotechnical logs of the top 0.3 m: what the rover meets)')
print('Strength, each observation inside 0.26-0.32 left out in turn:')
loo({'strength'})
fit({'strength', 'news'}, 'Strength and news')
fit({'moisture'}, 'Moisture (laboratory moisture of 0-0.3 m against the chain\'s 23.7 % by dry weight)')
fit({'strength', 'news', 'moisture'}, 'All')

if len(sys.argv) > 4:
    WPY, HOURS, MAIN = sys.argv[2:5]
    head('R2. Mud share of hours worked and modules a day at the ends of the supported range (site_run.py --hours H at MAIN)')
    sys.argv = [WPY, HOURS]
    g = {'__file__': WPY, '__name__': 'wp'}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(WPY).read(), WPY, 'exec'), g)
    wr, win, stopped = g['rows'], g['win'], g['stopped']
    ww = [r for r in wr if r['work']]; base = win['reference']['share']
    vals = [(r['sm'], stopped(r)) for r in ww]
    def share(t): return sum(1 for v, s in vals if v > t and not s) / len(vals) / (1 - base)
    ref = json.load(open(os.path.join(MAIN, 'site', 'reference_site.json')))['operations']
    HW, MUD = ref['hours_a_day']['value'], ref['mud_days']['value']
    print(f'main: hours_a_day {HW}, mud_days {MUD} (share at 0.293 here: {share(0.293):.4f})')
    cases = [('strength range, low end', S[0]), ('main mid', 0.293), ('strength range, high end', S[1]),
             ('474 (if it lands)', 0.303), ('main low-loss', 0.313), ('main high-loss', 0.271)]
    for lab, t in cases:
        l = share(t); H = HW * (1 - l) / (1 - MUD)
        out = subprocess.run([sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py'), '--hours', '%.3f' % H],
                             cwd=MAIN, capture_output=True, text=True).stdout
        mm = re.findall(r"modules placed a day by the working system's rovers \(over the whole build\): (\d+)", out)
        print(f'  {lab:26s} threshold {t:.3f}: mud {100 * l:5.2f} % of hours worked, H {H:.3f} -> {mm[0] if mm else "?"} modules a day',
              flush=True)
