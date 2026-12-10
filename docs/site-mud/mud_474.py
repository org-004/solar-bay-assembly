"""Task 474: are the rovers' corridors all-weather tracks at the reference (Bomen)? (R2; the decision R3 rests on it)

    python3 -I docs/site-mud/mud_474.py MAIN WORKDIR > docs/site-mud/mud_474.txt     # ~2 min; needs curl, pdftocairo

A. Passes on the model's corridor lanes and roads, from MAIN's record (site/site_run.py --record): every rover trip's
   segments counted at points 1 m apart. An aisle takes 20 passes (task 470); the corridor lane a rover drives to reach
   that aisle takes far more, so the aisle's count sets the mud rule only if the corridors are all-weather.
B. Bomen as built: Beon Energy Solutions, BOM-CIVIL-DWG-001 rev G "Site equipment layout, solar farm area" (the Work As
   Executed drawing lodged on the NSW Major Projects portal, SSD-8835-PA-4, 2020-04-17). Its trackers and access tracks are
   vector paths: trackers are 2.0 x 88 m / 2.0 x 59 m rectangles (grey), access tracks double lines (legend 'ACCESS TRACK',
   rgb 87/43/43 %). Scale from the 30.48 m transmission easement (A): 10.6 pt -> 2.876 m a point; checked by the row pitch
   (4.92 m = GCR 39.2 % of a ~1.93 m module) and the 88 m three-string NX tracker. Along each tracker line (trackers sharing
   an x), the gaps between successive trackers are measured and tested for an access track crossing them.
"""
import bisect, collections, gzip, json, math, os, re, statistics, subprocess, sys, tempfile

MAIN, WORK = sys.argv[1], sys.argv[2]
os.makedirs(WORK, exist_ok=True)
def head(s): print('\n' + s); print('=' * len(s))

# ------------------------------------------------------------------ A. the model's record
head('A. Passes on the model\'s corridors (main\'s record)')
rec = os.path.join(WORK, 'rec.jsonl.gz')
if not os.path.exists(rec):
    subprocess.run([sys.executable, '-I', os.path.join(MAIN, 'site', 'site_run.py'), '--record', rec], cwd=MAIN,
                   capture_output=True, text=True, check=True)
trips, rows = [], []
for line in gzip.open(rec, 'rt'):
    o = json.loads(line)
    if o['type'] == 'rover' and o['trip'] in ('out', 'back', 'relocate'): trips.append(o)
    elif o['type'] == 'row': rows.append(o)
bands = sorted({(r['y0'], r['y1']) for r in rows})
cor, prev = [], bands[0][0] - 20
for y0, y1 in bands:
    if y0 - prev > 1: cor.append((round(prev, 2), round(y0, 2)))
    prev = y1
cor.append((round(prev, 2), round(prev + 20, 2)))
cor = sorted(set(cor))
def cidx(y): return next((i for i, (a, b) in enumerate(cor) if a - 1e-6 <= y <= b + 1e-6), None)
ew, ns = collections.Counter(), collections.Counter()
for o in trips:
    p = o['points']
    for (t1, x1, y1), (t2, x2, y2) in zip(p, p[1:]):
        if abs(y1 - y2) < 1e-6 and cidx(y1) is not None and abs(x2 - x1) > 0.5:
            for x in range(int(min(x1, x2)) + 1, int(max(x1, x2)) + 1): ew[(round(y1, 1), x)] += 1
        elif abs(x1 - x2) < 1e-6 and abs(y2 - y1) > 0.5:
            for y in range(int(min(y1, y2)) + 1, int(max(y1, y2)) + 1):
                if cidx(y) is None: ns[(round(x1, 1), y)] += 1
xs = sorted({round(r['x'], 3) for r in rows}); pitch = min(b - a for a, b in zip(xs, xs[1:]) if b - a > 0.5)
aisle_x = {round(x + s * pitch / 2, 1) for x in xs for s in (-1, 1)}
def summ(c, lab):
    v = sorted(c.values()); n = len(v)
    print(f'{lab}: {n} m-points driven; passes median {statistics.median(v):g}, p10 {v[n // 10]}, p90 {v[9 * n // 10]}, '
          f'max {v[-1]}; over 50 passes at {100 * sum(a > 50 for a in v) / n:.1f} % of them')
print(f'{len(cor)} corridors, {len(trips)} rover trips; the cell stands at one station all site long')
summ(ew, 'corridor lanes (E-W)')
summ(collections.Counter({k: v for k, v in ns.items() if k[0] not in aisle_x}), 'roads (N-S, outside the aisles)')
lc = collections.defaultdict(int)
for (y, x), v in ew.items(): k = (cidx(y), x); lc[k] = max(lc[k], v)
am = []
for r in rows:
    for xa in (r['x'] - pitch / 2, r['x'] + pitch / 2):
        for y in (r['y0'] - 0.5, r['y1'] + 0.5):
            v = lc.get((cidx(y), int(round(xa))), 0)
            if v: am.append(v)
am.sort(); n = len(am)
print(f'at each aisle\'s mouth, the busier lane of its corridor: n {n}, median {statistics.median(am):g}, p10 {am[n // 10]}, '
      f'p25 {am[n // 4]}, min {am[0]}; over 50 passes at {100 * sum(a > 50 for a in am) / n:.1f} % of mouths')
W = max(r['x'] for r in rows) + pitch / 2
print(f'corridor length: {len(cor)} x {W:.0f} m = {len(cor) * W / 1000:.1f} km, two 4 m lanes each '
      f'({2 * 4 * len(cor) * W / 1e4:.1f} ha of lane)')

# ------------------------------------------------------------------ B. Bomen as built
head('B. Bomen as built (BOM-CIVIL-DWG-001 rev G, Work As Executed, SSD-8835-PA-4)')
URL = ('https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?'
       'AttachRef=SSD-8835-PA-4%2120200417T013739.583+GMT')
pdf, svg = os.path.join(WORK, 'wae.pdf'), os.path.join(WORK, 'wae1.svg')
if not os.path.exists(pdf): subprocess.run(['curl', '-sL', '-m', '300', '-o', pdf, URL], check=True)
if not os.path.exists(svg): subprocess.run(['pdftocairo', '-svg', '-f', '1', '-l', '1', pdf, svg], check=True)
s = open(svg).read()
num = r'-?\d+(?:\.\d+)?(?:e-?\d+)?'
paths = collections.defaultdict(list)
for m in re.finditer(r'<path ([^>]*)/?>', s):
    a = m.group(1)
    st = re.search(r'stroke="rgb\(([^)]*)\)"', a)
    if not st: continue
    col = tuple(round(float(v.strip('%'))) for v in st.group(1).split(','))
    tm = re.search(r'transform="matrix\(([^)]*)\)"', a)
    M = tuple(float(x) for x in re.split(r'[ ,]+', tm.group(1).strip())) if tm else (1, 0, 0, 1, 0, 0)
    ap = lambda x, y: (M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5])
    pts = []
    for cmd, args in re.findall(r'([MLCZ])([^MLCZ]*)', re.search(r' d="([^"]*)"', a).group(1)):
        v = [float(x) for x in re.findall(num, args)]
        if cmd == 'M':
            if pts: paths[col].append(pts)
            pts = [ap(v[0], v[1])]
        elif cmd == 'L': pts.append(ap(v[0], v[1]))
        elif cmd == 'C': pts.append(ap(v[4], v[5]))
    if pts: paths[col].append(pts)
# scale: the two lines of easement (A), 30.48 m wide (magenta, the pair running NE from about (200, 580) pt)
mg = sorted(paths[(100, 0, 100)], key=lambda p: -math.dist(p[0], p[-1]))
pair = [p for p in mg if 180 < min(p[0][0], p[-1][0]) < 215 and 560 < max(p[0][1], p[-1][1]) < 600][:2]
(ax, ay), (bx, by) = pair[0][0], pair[0][-1]
dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)
off = abs((pair[1][0][0] - ax) * dy - (pair[1][0][1] - ay) * dx) / L
S = 30.48 / off
print(f'scale: easement (A) 30.48 m = {off:.2f} pt -> {S:.3f} m a point')
tr = []
for p in paths[(60, 60, 60)]:
    px = [q[0] * S for q in p]; py = [q[1] * S for q in p]
    if 1.5 < max(px) - min(px) < 2.5 and max(py) - min(py) > 50: tr.append(((min(px) + max(px)) / 2, min(py), max(py)))
print(f'trackers drawn: {len(tr)} (88 m: {sum(t[2] - t[1] > 80 for t in tr)}, 59 m: {sum(t[2] - t[1] < 80 for t in tr)}); '
      'RtS (S1): about 4,500')
tr.sort(); txs = [t[0] for t in tr]; nn = []
for x, a, b in tr:
    for j in range(bisect.bisect_right(txs, x + 0.3), min(len(tr), bisect.bisect_right(txs, x + 0.3) + 400)):
        x2, a2, b2 = tr[j]
        if x2 - x > 15: break
        if min(b, b2) - max(a, a2) > 20: nn.append(x2 - x); break
nn.sort(); print(f'row pitch: median {nn[len(nn) // 2]:.2f} m (RtS: rows 5-6 m apart, GCR 39.2 %)')
segs = []
for p in paths[(87, 43, 43)]:
    pts = [(q[0] * S, q[1] * S) for q in p]; segs += list(zip(pts, pts[1:]))
tl = sum(math.dist(a, b) for a, b in segs)
print(f'access track drawn: {tl / 1000:.1f} km of line, a double line: about {tl / 2000:.1f} km of track '
      '(EIS 3.2.10: all-weather, 4 m wide, up to 16 km; 3.3.9: about 20,000 m3 of gravel with the hard stands)')
def crossed(x, ya, yb):
    for (x1, y1), (x2, y2) in segs:
        if x1 != x2 and (x1 - x) * (x2 - x) < 0:
            y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
            if ya < y < yb: return True
    return False
lines = collections.defaultdict(list)
for x, a, b in tr: lines[round(x / 0.5)].append((a, b, x))
gaps = []
for v in lines.values():
    v.sort()
    for (a1, b1, x), (a2, b2, _) in zip(v, v[1:]):
        if 0 < a2 - b1 < 400: gaps.append((a2 - b1, crossed(x, b1, a2)))
print(f'gaps between successive trackers on a tracker line (where the model draws a 20 m corridor at every row end): {len(gaps)}')
for lo, hi in [(0, 2), (2, 5), (5, 10), (10, 15), (15, 25), (25, 50), (50, 400)]:
    g = [t for t in gaps if lo <= t[0] < hi]
    print(f'  {lo:3d}-{hi:3d} m: {len(g):5d} ({100 * len(g) / len(gaps):4.1f} %), an access track crosses '
          f'{100 * sum(t[1] for t in g) / max(1, len(g)):5.1f} %')
print(f'all gaps: an access track crosses {sum(t[1] for t in gaps)} of {len(gaps)} '
      f'({100 * sum(t[1] for t in gaps) / len(gaps):.1f} %); the rest are soil between tracker ends')
