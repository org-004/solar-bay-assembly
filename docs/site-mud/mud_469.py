"""Task 469: the ground strength the rover needs (NRMM vehicle cone index), the mud threshold at it, and one check
against the ground observed at Bomen.

Usage (from the repository's root):
  python3 -I docs/site-mud/mud_469.py interfaces/rover_envelope.json site/weather/weather.py DIR/hours.json DIR/sm.json \
      [--site MAIN_TREE]
DIR as in README.md (site/weather/weather.sh DIR, then the Open-Meteo era5_land curl). With --site, each case's hours
are run through MAIN_TREE/site/site_run.py --hours H (one at a time, ~2 min each) and modules a day are printed.

A. Mobility index (MI) and VCI: the revised MI formula for self-propelled wheeled vehicles in fine-grained soils,
   WES Technical Memorandum 3-240, 18th Supplement (Trafficability of Soils: Development of revised mobility index
   formula for self-propelled wheeled vehicles in fine-grained soils), Appendix A, factors (1)-(8):
     MI = [CPF x WF / (TF x GF) + WLF - CF] x EF x TrF
     CPF = gross weight, lb / (tire width, in x outside diameter / 2, in x No. of tires)
     WF  : X = gross weight, kips / No. of axles; X < 2: 0.553X; 2-13.5: 0.033X + 1.050; 13.5-20: 0.142X - 0.420;
           > 20: 0.278X - 3.115
     TF  = (10 + tire width, in) / 100;  GF = 1.00 without chains, 1.05 with
     WLF = gross weight, kips / No. of wheels;  CF = clearance, in / 10
     EF  = 1.00 at >= 10 hp/ton, 1.05 below;  TrF = 1.00 hydraulic, 1.05 mechanical
   VCI50 (the least RCI for 50 passes): TM 3-240 18th Supp. Table A1 (MI vs VCI), VCI = 25.2 + 0.454 MI above MI ~40
   (note to Table A1); and the NRMM curve fit VCI50 = 28.23 + 0.43 MI - 92.67/(MI + 3.67).
   VCI1 (one pass): 11.48 + 0.2 MI - 39.2/(MI + 3.74) for MI <= 115, 4.1 MI^0.446 above (FM 5-430-00-1 as quoted by
   Cibulova & Priesner 2022, CNDGS'2022, doi:10.47459/cndcgs.2022.1; the same pair in the NRMM literature).
B. Threshold: 466's chain (mud_466.py) at floor = VCI in RCI: CL remoulded RCI = exp(15.506 - 3.530 ln MC) psi
   (CRREL SR04-1 T5.2.1) -> MC -> theta at each of the 9 SLGA points -> ERA5-Land 0-7 cm -> share of hours worked
   lost (not already stopped by weather), site mean; low/high by 466's chain error +-0.026.
C. Observed check: Inland Geotechnical boreholes BH01-BH04, 116 Bavin Rd Bomen, all drilled 15/07/2024 (NSW Planning
   Portal AI-2004118): topsoil 'Sandy to silty CLAY, black, low plasticity, soft, organic, w ~ pl'. ERA5-Land that
   day's working hours (07:00-18:00 AEST) against each threshold, and the chain's MC and RCI that day.
"""
import sys, json, io, contextlib, math, os, re, subprocess

args = sys.argv[1:]
SITE = None
if '--site' in args:
    i = args.index('--site'); SITE = args[i + 1]; del args[i:i + 2]
ENV, WPY, HOURS, SM = args[:4]
HERE = os.path.dirname(os.path.abspath(__file__))
LB, IN, PSI = 2.20462262, 39.3700787, 6.894757    # lb/kg, in/m, kPa/psi

# ---------------------------------------------------------------- A. the rover's inputs, read from interfaces/
env = json.load(open(ENV))
F = {f['name']: f for f in env['fields']}
def fv(n): return F[n]['value']
bay9, bay8 = sorted((b for b in env['bays']), key=lambda b: -[f for f in b['fields'] if f['name'] == 'mass'][0]['value'])
def bmass(b): return [f for f in b['fields'] if f['name'] == 'mass'][0]['value']
EMPTY = fv('mass_counted')                       # kg, rover without its bay, everything counted (task 434)
WIDTH = fv('tyre_section_width_max')             # m, 0.180: the 180/90-16's nominal width (its size), the field's cap
OD = fv('tyre_outside_diameter')                 # m, 0.728 (pub, Trelleborg AF302)
CLEAR = fv('ground_clearance')                   # m, 0.20 (body's underside)
P_PEAK = fv('drive_power_peak')                  # W, 21,710 (drive's peak, electrical)
P_CONT = fv('drive_power_continuous')            # W, 14,991
N_TYRES, N_AXLES = 4, 2                          # the form: four wheels, two axles (wheelbase 4.60 m), all driven
CHAINS = False                                   # none in the envelope
# ours: an electric drive through a fixed reduction gear (no shifting, torque held through the speed range) is
# rated as the 'hydraulic' (torque-converter) transmission, 1.00; 1.05 (mechanical) is taken as the high case.

def weight_factor(X):
    if X < 2.0: return 0.553 * X
    if X <= 13.5: return 0.033 * X + 1.050
    if X <= 20.0: return 0.142 * X - 0.420
    return 0.278 * X - 3.115

def mi(mass_kg, width_m=WIDTH, od_m=OD, clear_m=CLEAR, power_w=P_PEAK, trans=1.00, chains=CHAINS):
    W = mass_kg * LB; kips = W / 1000; w_in = width_m * IN
    cpf = W / (w_in * (od_m * IN / 2) * N_TYRES)
    wf = weight_factor(kips / N_AXLES)
    tf = (10 + w_in) / 100
    gf = 1.05 if chains else 1.00
    wlf = kips / N_TYRES
    cf = clear_m * IN / 10
    hp_ton = power_w / 745.7 / (W / 2000)
    ef = 1.00 if hp_ton >= 10 else 1.05
    m = (cpf * wf / (tf * gf) + wlf - cf) * ef * trans
    return m, dict(W_lb=W, cpf=cpf, X=kips / N_AXLES, wf=wf, tf=tf, gf=gf, wlf=wlf, cf=cf, hp_ton=hp_ton, ef=ef, trf=trans)

A1 = {0: 3.0, .25: 5.5, .5: 7.0, .75: 8.3, 1: 9.0, 1.5: 10.8, 2: 12.5, 2.5: 13.8, 3: 15.1, 4: 17.5, 5: 19.7, 6: 21.5,
      7: 23.0, 8: 24.2, 9: 25.3, 10: 26.4, 11: 27.3, 12: 28.1, 13: 28.9, 14: 29.6, 15: 30.4, 16: 31.0, 17: 31.7,
      18: 32.3, 19: 32.9, 20: 33.5, 21: 34.1, 22: 34.6, 23: 35.2, 24: 35.8, 25: 36.3, 26: 36.8, 27: 37.3, 28: 37.8,
      29: 38.3, 30: 38.7, 31: 39.2, 32: 39.7, 33: 40.1, 34: 40.6, 35: 41.0, 36: 41.5, 37: 42.0, 38: 42.4, 39: 42.9,
      40: 43.4}                                  # TM 3-240 18th Supp. Table A1 to MI 40; above it the table's equation
def vci50_table(m):
    if m > 40: return 25.2 + 0.454 * m
    ks = sorted(A1); j = max(k for k in ks if k <= m); k = min(k for k in ks if k >= m)
    return A1[j] if j == k else A1[j] + (A1[k] - A1[j]) * (m - j) / (k - j)
def vci50_fit(m): return 28.23 + 0.43 * m - 92.67 / (m + 3.67)
def vci1(m): return 11.48 + 0.2 * m - 39.2 / (m + 3.74) if m <= 115 else 4.1 * m ** 0.446

print('A. The rover\'s vehicle cone index (NRMM, WES TM 3-240 18th Supp. revised wheeled MI formula)')
print(f'  inputs (interfaces/rover_envelope.json): mass_counted {EMPTY} kg; bays {bmass(bay9)} / {bmass(bay8)} kg (9 / 8 modules); '
      f'tyre width {WIDTH} m ({WIDTH*IN:.2f} in), OD {OD} m ({OD*IN:.2f} in); ground_clearance {CLEAR} m ({CLEAR*IN:.2f} in); '
      f'drive_power_peak {P_PEAK} W ({P_PEAK/745.7:.1f} hp), continuous {P_CONT} W; {N_TYRES} tyres, {N_AXLES} axles, all driven, no chains')
CASES = [('laden, 9-module bay', EMPTY + bmass(bay9)), ('laden, 8-module bay', EMPTY + bmass(bay8)), ('empty', EMPTY)]
vci = {}
for lab, m_kg in CASES:
    m, f = mi(m_kg)
    vci[lab] = dict(mass=m_kg, MI=m, VCI50=vci50_table(m), VCI50_fit=vci50_fit(m), VCI1=vci1(m))
    print(f'  {lab:20s} {m_kg:7.1f} kg = {f["W_lb"]:6.0f} lb | CPF {f["cpf"]:5.2f} WF {f["wf"]:.3f} (X {f["X"]:.2f} kips/axle) '
          f'TF {f["tf"]:.4f} GF {f["gf"]:.2f} WLF {f["wlf"]:.3f} CF {f["cf"]:.3f} EF {f["ef"]:.2f} ({f["hp_ton"]:.1f} hp/ton) TrF {f["trf"]:.2f}')
    print(f'  {"":20s} MI {m:6.1f} -> VCI50 {vci50_table(m):5.1f} psi = {vci50_table(m)*PSI/1000:.3f} MPa (curve fit {vci50_fit(m):5.1f}); '
          f'VCI1 {vci1(m):5.1f} psi = {vci1(m)*PSI/1000:.3f} MPa')
# the inputs that are ours or ranged: laden 9-module bay, every combination
lad = EMPTY + bmass(bay9); band = []
for w in (0.175, 0.180, 0.192):                  # 175 new (pub), 180 nominal, 192 most in service (pub)
    for p in (P_PEAK, P_CONT):
        for tr in (1.00, 1.05):
            for cl in (CLEAR, CLEAR - 0.05):     # 0.05 m less: the laden strut's sag, ours
                m, _ = mi(lad, width_m=w, power_w=p, trans=tr, clear_m=cl); band.append((vci50_table(m), vci1(m), m, w, p, tr, cl))
lo, hi = min(band), max(band)
print(f'  laden 9 over the ranged inputs (width 175/180/192 mm, power peak/continuous, transmission 1.00/1.05, '
      f'clearance 0.20/0.15 m): VCI50 {lo[0]:.1f}-{hi[0]:.1f} psi (MI {lo[2]:.1f}-{hi[2]:.1f}); VCI1 {min(b[1] for b in band):.1f}-{max(b[1] for b in band):.1f}')
print('  367\'s floor, 0.5 MPa = 72.5 psi: a penetration resistance (in-situ cone index), USDA FS NTDP 2125-1815 (2022) citing '
      'Droogers et al. 1996 and Rab et al. 2005 (farm and forest-harvesting machines; no vehicle named); not an RCI, not a VCI.')

# ---------------------------------------------------------------- B. 466's chain at the floor the method calls for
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
M = dict(wp=0.151, fc=0.347, sat=0.439)          # ERA5-Land medium texture (as 465, 466)
def to_model(th, wp, fc, sat):
    if th <= fc: return M['wp'] + (th - wp) / (fc - wp) * (M['fc'] - M['wp'])
    return M['fc'] + (min(th, sat) - fc) / (sat - fc) * (M['sat'] - M['fc'])
def from_model(tm, wp, fc, sat):                 # inverse of to_model
    if tm <= M['fc']: return wp + (tm - M['wp']) / (M['fc'] - M['wp']) * (fc - wp)
    return fc + (tm - M['fc']) / (M['sat'] - M['fc']) * (sat - fc)
def mc_limit(psi, c1=15.506, c2=3.530): return math.exp((c1 - math.log(psi)) / c2)
def rci(mc, c1=15.506, c2=3.530): return math.exp(c1 - c2 * math.log(mc))
pts = {}
for line in open(os.path.join(HERE, 'slga_bomen.txt')):
    a = line.split()
    if a[0].split('_')[1] != 'ev': continue
    pts.setdefault(a[0][5:8], {})[a[1]] = [float(v) for v in a[2:]]
def lay(k, i): return (pts[k]['000_005'][i] + pts[k]['005_015'][i]) / 2
PTS = [(lay('bdw', i), lay('l15', i) / 100, lay('dul', i) / 100) for i in range(9)]
CHAIN_ERR = 0.026                                # 466: largest |chain - ground-matched| at OzNet K14/K12
def equiv(target):
    lo_, hi_ = 0.15, 0.44
    while hi_ - lo_ > 1e-5:
        m = (lo_ + hi_) / 2; (lo_, hi_) = (m, hi_) if share(m) > target else (lo_, m)
    return (lo_ + hi_) / 2
def chain(psi):
    mc = mc_limit(psi)
    thr = [to_model(mc / 100 * bd, ll, dul, 1 - bd / 2.65) for bd, ll, dul in PTS]
    out = {}
    for lab, dd in (('mid', 0), ('low', CHAIN_ERR), ('high', -CHAIN_ERR)):
        s = sum(share(t + dd) for t in thr) / 9
        out[lab] = dict(threshold=round(equiv(s), 4), share=round(s, 4), H=round(9.11 * (1 - s) / 0.9505, 3))
    return mc, out

L9 = vci['laden, 9-module bay']
FLOORS = [('466: 0.5 MPa (367\'s in-situ floor read as RCI)', 500 / PSI),
          ('469 mid: VCI50 laden 9', L9['VCI50']),
          ('469: VCI50 laden 9, ranged inputs low', lo[0]),
          ('469: VCI50 laden 9, ranged inputs high', hi[0]),
          ('469: VCI50 empty', vci['empty']['VCI50']),
          ('469: VCI1 laden 9 (one pass)', L9['VCI1'])]
print('\nB. Threshold, mud share of hours worked and H (site mean of 9 SLGA points; low/high = chain -/+0.026 in loss terms)')
res = []
for lab, psi in FLOORS:
    mc, out = chain(psi)
    res.append(dict(case=lab, rci_psi=round(psi, 2), mpa=round(psi * PSI / 1000, 4), mc=round(mc, 2), **{k: v for k, v in out.items()}))
    print(f'  {lab:45s} RCI {psi:5.1f} psi ({psi*PSI/1000:.3f} MPa) -> MC {mc:4.1f} % | threshold mid {out["mid"]["threshold"]:.4f} '
          f'loss {100*out["mid"]["share"]:5.2f} % H {out["mid"]["H"]:.3f} | low loss {100*out["low"]["share"]:5.2f} % '
          f'(thr {out["low"]["threshold"]:.4f}, H {out["low"]["H"]:.3f}) | high loss {100*out["high"]["share"]:5.2f} % '
          f'(thr {out["high"]["threshold"]:.4f}, H {out["high"]["H"]:.3f})')

# ---------------------------------------------------------------- C. the observed check: 15 July 2024 at Bomen
# working hours 07:00-18:00 AEST (UTC+10) = 21:00 UTC 14 July to 08:00 UTC 15 July; hours ending 08..18 local
day = [sm[f'2024-07-14T{h:02d}'] for h in range(21, 24)] + [sm[f'2024-07-15T{h:02d}'] for h in range(0, 8)]
mean_d = sum(day) / len(day)
print(f'\nC. Bomen boreholes BH01-04, 15/07/2024 (Inland Geotechnical; topsoil logged CL "soft, w ~ pl"):')
print(f'  ERA5-Land 0-7 cm theta over 07:00-18:00 AEST: min {min(day):.3f} mean {mean_d:.3f} max {max(day):.3f} '
      f'(hours {", ".join(f"{v:.3f}" for v in day)})')
c_mid = res[1]['mid']['threshold']
for lab, thr in (('408 rule (theta > 0.383)', 0.383), ('465 (0.3518)', 0.3518), ('466 (0.296)', 0.296),
                 ('469 mid', c_mid), ('469 low-loss (chain +0.026)', res[1]['low']['threshold']),
                 ('469 high-loss (chain -0.026)', res[1]['high']['threshold'])):
    n = sum(v > thr for v in day)
    print(f'  {lab:30s} threshold {thr:.4f}: {n:2d} of {len(day)} working hours mud -> day called {"MUD" if n > len(day) / 2 else "firm"}')
mcs = [100 * from_model(mean_d, ll, dul, 1 - bd / 2.65) / bd for bd, ll, dul in PTS]
mc_m = sum(mcs) / 9
print(f'  the chain read backwards that day: MC at the 9 points {min(mcs):.1f}-{max(mcs):.1f} % (mean {mc_m:.1f}) -> CL RCI '
      f'{rci(max(mcs)):.0f}-{rci(min(mcs)):.0f} psi (mean MC: {rci(mc_m):.0f} psi = {rci(mc_m)*PSI/1000:.2f} MPa) '
      f'against VCI50 {L9["VCI50"]:.0f} psi, VCI1 {L9["VCI1"]:.0f} psi')
# observed: AS 1726-2017 Table 11 'soft' = undrained shear strength 12-25 kPa; cone resistance ~ Nk x su with
# Nk 10-20 (ours: the usual cone factor range) -> 0.12-0.50 MPa
print('  observed: "soft" (AS 1726-2017: su 12-25 kPa) x cone factor 10-20 (ours) = cone resistance 0.12-0.50 MPa '
      f'= {120/PSI:.0f}-{500/PSI:.0f} psi')
# every day the log could have been written on agrees only if the chain calls it mud; how wet the record is around it
for dd in ('2024-07-13', '2024-07-14', '2024-07-15', '2024-07-16'):
    hs = [sm[f'{dd}T{h:02d}'] for h in range(0, 24)]
    print(f'  {dd} UTC day theta {min(hs):.3f}-{max(hs):.3f}')

json.dump(dict(vci={k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in vci.items()},
               vci50_laden9_band=[round(lo[0], 2), round(hi[0], 2)], floors=res,
               bomen_15jul2024=dict(theta_min=min(day), theta_mean=round(mean_d, 4), theta_max=max(day),
                                    chain_mc_mean=round(mc_m, 2), chain_rci_psi=round(rci(mc_m), 1))),
          open(os.path.join(HERE, 'mud_469.json'), 'w'), indent=1)

# ---------------------------------------------------------------- D. modules a day at main (optional)
if SITE:
    print('\nD. Modules a day, site_run.py --hours H at', SITE)
    runs = [('4.95 % (main, no --hours)', None)] + [(f'{r["case"]} {k}', r[k]['H']) for r in res
                                                     for k in ('mid', 'low', 'high')
                                                     if r['case'].startswith(('466', '469 mid')) or k == 'mid']
    for lab, H in runs:
        cmd = [sys.executable, '-I', os.path.join(SITE, 'site', 'site_run.py')] + ([] if H is None else ['--hours', str(H)])
        out = subprocess.run(cmd, cwd=SITE, capture_output=True, text=True).stdout
        mm = re.findall(r"modules placed a day by the working system's rovers \(over the whole build\): (\d+)", out)
        print(f'  {lab:55s} H {"-" if H is None else f"{H:.3f}":>6s}: {mm[0] if mm else "?"} modules a day', flush=True)
