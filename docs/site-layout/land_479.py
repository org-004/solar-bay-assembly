"""Task 479: the land the site model's row-end corridors and roads take against Bomen as built, and how narrow
the corridor can be for the laden rover as designed (report only; nothing on main changes).

    python3 -I docs/site-layout/land_479.py MAIN WORKDIR > docs/site-layout/land_479.txt    # ~1 min; curl, pdftocairo
    (--write-sites first writes the two layouts of E into docs/site-layout/sites/)
    python3 -I docs/site-layout/land_479.py MAIN WORKDIR --bomen docs/site-layout/bomen_as_built.json   # task 482

Task 482: --bomen PATH also writes B's figures (Bomen as built, from the drawing) as JSON: the committed input of
site/site_land.py, which writes the reference's land on main from it without downloading the drawing.

MAIN is a solar-bay-assembly tree (the reference site file and the rover envelope are read from it, and the layout
variants beside this script). WORKDIR caches Bomen's drawing.

A. The model's layout, from each site file: the array's tracks (rows, aisles, corridors, roads) and the fence 10 m
   (perimeter_m) outside them, as site/site_geometry.py lays them out.
B. Bomen as built: Beon BOM-CIVIL-DWG-001 rev G, Work As Executed (SSD-8835-PA-4, 2020-04-17), parsed as task 474's
   mud_474.py does (branch org/474-count-mud-at-the-number-of, 61cae14b; its parser is copied here, not re-derived):
   trackers grey, access track red-brown, and (new here) the security fence blue (legend 'SECURITY FENCE').
   Land is counted the same way in both: a row's land is its length x the row pitch; row-end corridor land is a gap
   between successive trackers on a tracker line x the pitch; road land is spacing between neighbouring tracker lines
   beyond one pitch (a north-south road between blocks); the rest of the fence is perimeter and voids.
C. The two compared per MWdc: the extra corridor and road land, at a fixed capacity (ha added) and at a fixed
   footprint (MWdc lost at the model's row-land density).
D. The laden turn from a corridor lane into an aisle (R2): the rover's centre on its least radius (turning_radius,
   counter-phase four-wheel steer: the turn's centre level with the rover's centre), carrying the bay of 9
   (10.616 x 2.382 m, centred); placed rows' modules (2.382 m wide strips at the row pitch) are obstacles on both
   sides of the corridor, the aisles between them are free.
"""

import bisect, collections, json, math, os, re, subprocess, sys

MAIN, WORK = os.path.abspath(sys.argv[1]), sys.argv[2]
BOMEN_JSON = sys.argv[sys.argv.index("--bomen") + 1] if "--bomen" in sys.argv else None  # task 482
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(WORK, exist_ok=True)
sys.path.insert(0, os.path.join(MAIN, "site"))
import site_inputs  # noqa: E402
from site_geometry import Site, CELL_WIDTH  # noqa: E402


def head(s):
    print("\n" + s)
    print("=" * len(s))


def ha(m2):
    return m2 / 1e4


ROVER = site_inputs.rover(MAIN)
MOD = None

# ------------------------------------------------------------------ A. the model's layouts
head(
    "A. The model's layout (site file -> site/site_geometry.py), the fence perimeter_m outside the tracks"
)
VARIANTS = (
    [("reference", os.path.join(MAIN, "site", "reference_site.json"))]
    + [
        (os.path.splitext(f)[0], os.path.join(HERE, "sites", f))
        for f in sorted(os.listdir(os.path.join(HERE, "sites")))
        if f.endswith(".json")
    ]
    if os.path.isdir(os.path.join(HERE, "sites"))
    else []
)
if not VARIANTS:
    VARIANTS = [("reference", os.path.join(MAIN, "site", "reference_site.json"))]
model = {}
print(
    f"{'layout':<22}{'corridor':>9}{'fence ha':>9}{'rows ha':>8}{'corr ha':>8}{'roads ha':>9}{'perim ha':>9}"
    f"{'corr+rd %':>10}{'MWdc/ha':>8}"
)
for name, path in VARIANTS:
    data = json.load(open(path))
    s = Site(data, ROVER["bay_length"])
    lay = data["layout"]
    per = site_inputs.value(lay, "perimeter_m")
    MOD = (
        site_inputs.value(data["module"], "length_m"),
        site_inputs.value(data["module"], "width_m"),
    )
    n_rows = len(s.rows())
    mw = s.modules() * 620 / 1e6
    fence = (s.width + 2 * per) * (s.height + 2 * per)
    rows = n_rows * s.pitch * s.row_length
    corr = sum(s.cws) * s.width  # every corridor across the full width
    corr_in = sum(s.cws[1:-1]) * s.width  # the interior ones (between two bands)
    roads = (s.cols + 1) * s.rw * s.bands * s.row_length  # roads between corridors
    perim = fence - s.width * s.height
    # a layout whose one cell corridor stays at the reference's 20 m (the cell's pad stands in one corridor only)
    model[name] = dict(
        cw=max(s.cws),
        fence=fence,
        rows=rows,
        corr=corr,
        corr_in=corr_in,
        roads=roads,
        perim=perim,
        mw=mw,
        width=s.width,
        height=s.height,
        row_length=s.row_length,
        pitch=s.pitch,
        n_rows=n_rows,
        bands=s.bands,
    )
    wd = "/".join(f"{w:g}" for w in sorted(set(s.cws), reverse=True))
    print(
        f"{name:<22}{wd:>9}m{ha(fence):>9.1f}{ha(rows):>8.1f}{ha(corr):>8.1f}{ha(roads):>9.1f}{ha(perim):>9.1f}"
        f"{100 * (corr + roads) / fence:>9.1f}%{mw / ha(fence):>8.3f}"
    )
R = model["reference"]
print(
    f"reference: {R['n_rows']} rows of {R['row_length']:.3f} m at pitch {R['pitch']} m, {R['mw']:.1f} MWdc; tracks "
    f"{R['width']:.1f} x {R['height']:.1f} m; {R['bands'] + 1} corridors of {R['cw']:.0f} m x {R['width']:.0f} m "
    f"({(R['bands'] + 1) * R['width'] / 1000:.1f} km; {R['bands'] - 1} between two bands, 2 between a band and the "
    f"perimeter), {5} roads of 6 m; fence to module {R['cw'] + 10:.0f} m north and south (perimeter 10 m + an outer "
    f"corridor), 16 m east and west"
)

# ------------------------------------------------------------------ B. Bomen as built
head("B. Bomen as built (BOM-CIVIL-DWG-001 rev G, Work As Executed, SSD-8835-PA-4)")
URL = (
    "https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?"
    "AttachRef=SSD-8835-PA-4%2120200417T013739.583+GMT"
)
pdf, svg = os.path.join(WORK, "wae.pdf"), os.path.join(WORK, "wae1.svg")
if not os.path.exists(pdf):
    subprocess.run(["curl", "-sL", "-m", "300", "-o", pdf, URL], check=True)
if not os.path.exists(svg):
    subprocess.run(["pdftocairo", "-svg", "-f", "1", "-l", "1", pdf, svg], check=True)
print(f"source: {URL}")
s_ = open(svg).read()
num = r"-?\d+(?:\.\d+)?(?:e-?\d+)?"
paths = collections.defaultdict(list)
for m in re.finditer(r"<path ([^>]*)/?>", s_):
    a = m.group(1)
    st = re.search(r'stroke="rgb\(([^)]*)\)"', a)
    if not st:
        continue
    col = tuple(round(float(v.strip("%"))) for v in st.group(1).split(","))
    tm = re.search(r'transform="matrix\(([^)]*)\)"', a)
    M = (
        tuple(float(x) for x in re.split(r"[ ,]+", tm.group(1).strip()))
        if tm
        else (1, 0, 0, 1, 0, 0)
    )
    ap = lambda x, y: (M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5])
    pts = []
    for cmd, args in re.findall(r"([MLCZ])([^MLCZ]*)", re.search(r' d="([^"]*)"', a).group(1)):
        v = [float(x) for x in re.findall(num, args)]
        if cmd == "M":
            if pts:
                paths[col].append(pts)
            pts = [ap(v[0], v[1])]
        elif cmd == "L":
            pts.append(ap(v[0], v[1]))
        elif cmd == "C":
            pts.append(ap(v[4], v[5]))
        elif cmd == "Z" and pts:
            pts.append(pts[0])
    if pts:
        paths[col].append(pts)
mg = sorted(paths[(100, 0, 100)], key=lambda p: -math.dist(p[0], p[-1]))
pair = [p for p in mg if 180 < min(p[0][0], p[-1][0]) < 215 and 560 < max(p[0][1], p[-1][1]) < 600][
    :2
]
(ax, ay), (bx, by) = pair[0][0], pair[0][-1]
dx, dy = bx - ax, by - ay
L_ = math.hypot(dx, dy)
off = abs((pair[1][0][0] - ax) * dy - (pair[1][0][1] - ay) * dx) / L_
S = 30.48 / off
print(f"scale (474): easement (A) 30.48 m = {off:.2f} pt -> {S:.3f} m a point")
tr = []
for p in paths[(60, 60, 60)]:
    px = [q[0] * S for q in p]
    py = [q[1] * S for q in p]
    if 1.5 < max(px) - min(px) < 2.5 and max(py) - min(py) > 50:
        tr.append(((min(px) + max(px)) / 2, min(py), max(py)))
tr = sorted(set((round(x, 2), round(a, 2), round(b, 2)) for x, a, b in tr))
tr.sort()
txs = [t[0] for t in tr]
nn = []
for x, a, b in tr:
    for j in range(
        bisect.bisect_right(txs, x + 0.3), min(len(tr), bisect.bisect_right(txs, x + 0.3) + 400)
    ):
        x2, a2, b2 = tr[j]
        if x2 - x > 15:
            break
        if min(b, b2) - max(a, a2) > 20:
            nn.append(x2 - x)
            break
nn.sort()
P = nn[len(nn) // 2]
print(
    f"trackers drawn: {len(tr)}, {sum(b - a for _, a, b in tr) / 1000:.1f} km of tracker; row pitch: median {P:.2f} m"
)


# the security fence: chained into closed loops
def chain(ps, tol=0.5):
    segs = [list(p) for p in ps if len(p) > 1]
    loops = []
    while segs:
        cur = segs.pop(0)
        changed = True
        while changed:
            changed = False
            if math.dist(cur[0], cur[-1]) < tol and len(cur) > 3:
                break
            for i, s2 in enumerate(segs):
                if math.dist(cur[-1], s2[0]) < tol:
                    cur = cur + s2[1:]
                    segs.pop(i)
                    changed = True
                    break
                if math.dist(cur[-1], s2[-1]) < tol:
                    cur = cur + s2[::-1][1:]
                    segs.pop(i)
                    changed = True
                    break
                if math.dist(cur[0], s2[-1]) < tol:
                    cur = s2[:-1] + cur
                    segs.pop(i)
                    changed = True
                    break
                if math.dist(cur[0], s2[0]) < tol:
                    cur = s2[::-1][:-1] + cur
                    segs.pop(i)
                    changed = True
                    break
        loops.append(cur)
    return loops


def parea(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


fences = [
    [(q[0] * S, q[1] * S) for q in l]
    for l in chain(paths[(0, 0, 100)])
    if len(l) > 4 and math.dist(l[0], l[-1]) < 0.5 and parea(l) * S * S > 1e5
]
fence_b = sum(parea(f) for f in fences)
in_fence = sum(1 for x, a, b in tr if any(inside((x, (a + b) / 2), f) for f in fences))
print(
    f"security fence (blue, legend SECURITY FENCE): {len(fences)} closed loops, "
    f"{' + '.join(f'{ha(parea(f)):.1f}' for f in fences)} = {ha(fence_b):.1f} ha; "
    f"{in_fence} of {len(tr)} trackers inside it"
)
segs = []
for p in paths[(87, 43, 43)]:
    pts = [(q[0] * S, q[1] * S) for q in p]
    segs += list(zip(pts, pts[1:]))
track_km = sum(math.dist(a, b) for a, b in segs) / 2000
track_in = (
    sum(
        math.dist(a, b)
        for a, b in segs
        if any(inside(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), f) for f in fences)
    )
    / 2000
)
print(
    f"access track (474: a double line): {track_km:.1f} km, {track_in:.1f} km of it inside the fence; "
    f"4 m wide (EIS 3.2.10): {ha(track_in * 4000):.1f} ha inside the fence, gravel"
)
rows_b = sum(b - a for _, a, b in tr) * P
# row-end corridors: gaps between successive trackers on a tracker line, x the pitch
lines = collections.defaultdict(list)
for x, a, b in tr:
    lines[round(x / 0.5)].append((a, b, x))
gaps = []
for v in lines.values():
    v.sort()
    for (a1, b1, x), (a2, b2, _) in zip(v, v[1:]):
        if 0 < a2 - b1 < 400:
            gaps.append(a2 - b1)
BIN = [(0, 2), (2, 5), (5, 10), (10, 25), (25, 50), (50, 400)]
print(
    f"gaps between successive trackers on a line: {len(gaps)} (474: 3309), median {sorted(gaps)[len(gaps) // 2]:.1f} m"
)
for lo, hi in BIN:
    g = [t for t in gaps if lo <= t < hi]
    print(f"  {lo:3d}-{hi:3d} m: {len(g):5d}, {ha(sum(g) * P):5.2f} ha (gap x pitch)")
corr_b = sum(g for g in gaps if g < 25) * P
void_gaps = sum(g for g in gaps if g >= 25) * P
# north-south roads: spacing between neighbouring tracker lines beyond one pitch (1.5 pitch to 40 m), x overlap
road_b, road_len, wide = 0.0, 0.0, collections.Counter()
for i, (x, a, b) in enumerate(tr):
    best = None
    for j in range(bisect.bisect_right(txs, x + 0.3), len(tr)):
        x2, a2, b2 = tr[j]
        if x2 - x > 40:
            break
        if min(b, b2) - max(a, a2) > 0:
            if best is None:
                best = x2
            if x2 - best > 0.3:
                break
            ov = min(b, b2) - max(a, a2)
            if 1.5 * P < x2 - x:
                road_b += (x2 - x - P) * ov
                road_len += ov
                wide[round(x2 - x - P)] += ov
print(
    f"north-south roads (neighbouring lines 1.5 pitch-40 m apart): {road_len / 1000:.1f} km, "
    f"{ha(road_b):.2f} ha beyond one pitch; widths beyond a pitch (m: km) "
    + ", ".join(f"{k}: {v / 1000:.1f}" for k, v in sorted(wide.items()) if v > 300)
)
rest_b = fence_b - rows_b - corr_b - road_b
B = dict(fence=fence_b, rows=rows_b, corr=corr_b, roads=road_b, mw=120.0)
if BOMEN_JSON:  # task 482: B as the committed input of site/site_land.py (areas in m2)
    with open(BOMEN_JSON, "w", newline="\n") as f_:
        json.dump(
            {
                "about": "Bomen Solar Farm as built, measured on its Work As Executed drawing by task 479's "
                "docs/site-layout/land_479.py (B); written by that script's --bomen. Areas in m2. Read by "
                "site/site_land.py (task 482). Land is counted as for the model: a row's land its length x "
                "the pitch; corridor land the gaps between successive trackers on a line x the pitch; road "
                "land the spacing between neighbouring tracker lines beyond one pitch.",
                "drawing": "Beon BOM-CIVIL-DWG-001 rev G, Work As Executed (SSD-8835-PA-4, 2020-04-17)",
                "source": URL,
                "command": "python3 -I docs/site-layout/land_479.py MAIN WORKDIR --bomen PATH",
                "trackers": len(tr),
                "pitch_m": round(P, 3),
                "fence_m2": round(fence_b, 1),
                "rows_m2": round(rows_b, 1),
                "corridors_m2": round(corr_b, 1),
                "roads_m2": round(road_b, 1),
                "track_inside_fence_m2": round(track_in * 4000, 1),
                "mwdc": 120.0,
                "mwdc_source": "S2 (sparkrenewables.com)",
            },
            f_,
            indent=1,
        )
        f_.write("\n")
print(
    f"{'Bomen':<22}{'fence ha':>9}{'rows ha':>8}{'corr ha':>8}{'roads ha':>9}{'rest ha':>8}{'corr+rd %':>10}{'MWdc/ha':>8}"
)
print(
    f"{'as built':<22}{ha(fence_b):>9.1f}{ha(rows_b):>8.1f}{ha(corr_b):>8.1f}{ha(road_b):>9.1f}{ha(rest_b):>8.1f}"
    f"{100 * (corr_b + road_b) / fence_b:>9.1f}%{120.0 / ha(fence_b):>8.3f}"
)
print(
    "  rest: perimeter (10 m defendable space), track outside gaps and roads, PCUs, gaps >= 25 m "
    f"({ha(void_gaps):.1f} ha: easements, the dam), the heritage and planting zones; MWdc 120 (S2, sparkrenewables.com)"
)

# ------------------------------------------------------------------ C. compared per MWdc
head(
    "C. Extra land: the model against Bomen as built, at Bomen's ratio of corridor and road land to row land"
)
kB = (B["corr"] + B["roads"]) / B["rows"]
bpm = (B["corr"] + B["roads"]) / B["mw"]
dens = R["mw"] / ha(R["rows"])
print(
    f"corridor and road land to row land: Bomen {100 * kB:.1f} % (corridors {100 * B['corr'] / B['rows']:.1f}, roads "
    f"{100 * B['roads'] / B['rows']:.1f}); the model {100 * (R['corr'] + R['roads']) / R['rows']:.1f} % "
    f"(row land a MWdc: Bomen {ha(B['rows'] / B['mw']):.3f} ha at ~386 W modules, the model {ha(R['rows'] / R['mw']):.3f} "
    f"at 620 W: compared by row land, not by MWdc, so the module's watts do not enter; the model's {dens:.3f} MWdc a ha "
    f"of row land)"
)
print(
    f"{'layout':<22}{'corr+rd ha':>11}{'% rows':>7}{'extra ha':>9}{'% fence':>8}{'MWdc lost':>10}{'interior':>9}"
    f"{'MWdc lost':>10}{'per MWdc':>9}"
)
EXTRA = {}
for name, m in model.items():
    cr = m["corr"] + m["roads"]
    extra = cr - kB * m["rows"]  # at a fixed capacity: the land added
    lost = (
        ((m["rows"] + cr) / (1 + kB) - m["rows"]) * m["mw"] / m["rows"]
    )  # at a fixed fence: rows in its place
    extra_in = m["corr_in"] + m["roads"] - kB * m["rows"]
    lost_in = ((m["rows"] + m["corr_in"] + m["roads"]) / (1 + kB) - m["rows"]) * m["mw"] / m["rows"]
    EXTRA[name] = (extra, lost)
    print(
        f"{name:<22}{ha(cr):>11.1f}{100 * cr / m['rows']:>6.1f}%{ha(extra):>9.1f}{100 * extra / m['fence']:>7.1f}%"
        f"{lost:>10.1f}{ha(extra_in):>9.1f}{lost_in:>10.1f}{ha(cr - bpm * m['mw']):>9.1f}"
    )
print(
    "extra ha: corridor and road land beyond Bomen's ratio to the layout's row land = the land added at a fixed capacity; "
    "% fence: of the layout's fence; MWdc lost: at a fixed fence, the rows that land would hold at Bomen's ratio; "
    "interior: the two outer corridors left out (Bomen's equivalent sits in its perimeter); per MWdc: the extra "
    "counted per MWdc instead (Bomen 120 MWdc)"
)
kH = (B["corr"] + B["roads"] + track_in * 4000) / B["rows"]
print(
    f"bracket: with all of Bomen's {ha(track_in * 4000):.1f} ha of 4 m track added to its corridors and roads (an upper "
    f"bound: some of it lies in the gaps already) its ratio is {100 * kH:.1f} %; extra ha then "
    + ", ".join(f"{n} {ha(m['corr'] + m['roads'] - kH * m['rows']):.1f}" for n, m in model.items())
)
print(
    f"fenced ha a MWdc: model {ha(R['fence'] / R['mw']):.3f} ({R['mw'] / ha(R['fence']):.3f} MWdc/ha), Bomen "
    f"{ha(B['fence'] / B['mw']):.3f} ({B['mw'] / ha(B['fence']):.3f} MWdc/ha; its fence holds voids the model has none "
    f"of: easements, a dam, heritage and planting zones, and ~386 W modules)"
)

# ------------------------------------------------------------------ D. the laden turn (R2)
head("D. The laden turn into an aisle: the corridor it needs (rover as designed)")
fields = {
    f["name"]: f["value"]
    for f in json.load(open(os.path.join(MAIN, "interfaces", "rover_envelope.json")))["fields"]
}
Rt = ROVER["turning_radius"]
BL = ROVER["bay_length"][9]
BW = MOD[0]
p = R["pitch"]
aisle = p - BW
# driving error (library rover.md, run 166, published design error): +-0.10 m across, +-1.0 deg of heading
MARG = 0.10 + BL / 2 * math.sin(math.radians(1.0))
print(
    f"turning radius {Rt} m (counter-phase four-wheel steer, lock {math.degrees(fields['steering_lock']):.0f} deg, "
    f"wheelbase {fields['wheelbase']}; the turn's centre level with the rover's centre); bay of 9 {BL} x {BW} m "
    f"centred (the bay of 8 reaches the same 5.308 m one way, less the other); pitch {p} m, aisle {aisle:.3f} m"
)
print(
    f"bay corners about the turn's centre: {math.hypot(Rt + BW / 2, BL / 2):.2f} m outer, "
    f"{math.hypot(Rt - BW / 2, BL / 2):.2f} m inner; clearance kept on every side {MARG:.3f} m = 0.10 m + "
    f"half the bay x sin 1 deg (run 166's design error, driving); placed rows' modules are obstacles at the bay's height"
)


def rect(cx, cy, h, m=None):
    m = MARG if m is None else m
    c, s = math.cos(h), math.sin(h)
    u0, v0 = BL / 2 + m, BW / 2 + m
    return [
        (cx + c * u - s * v, cy + s * u + c * v)
        for u, v in ((u0, v0), (-u0, v0), (-u0, -v0), (u0, -v0))
    ]


def sep(A, Bq):
    """True if convex polygons A and B do not overlap (separating axis)."""
    for poly in (A, Bq):
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            nx, ny = y1 - y2, x2 - x1
            a = [nx * x + ny * y for x, y in A]
            b = [nx * x + ny * y for x, y in Bq]
            if max(a) <= min(b) + 1e-9 or max(b) <= min(a) + 1e-9:
                return True
    return False


def hits(poly, W):
    """Does the bay's footprint touch a row's modules? North band y >= 0, south band y <= -W, rows centred at
    x = (k + 1/2) p, modules BW wide; the aisle to enter is centred at x = 0."""
    xs = [q[0] for q in poly]
    ys = [q[1] for q in poly]
    for k in range(math.floor(min(xs) / p) - 1, math.ceil(max(xs) / p) + 1):
        xc = (k + 0.5) * p
        if max(ys) > 0 and not sep(
            poly, [(xc - BW / 2, 0), (xc + BW / 2, 0), (xc + BW / 2, 200), (xc - BW / 2, 200)]
        ):
            return True
        if min(ys) < -W and not sep(
            poly,
            [
                (xc - BW / 2, -W),
                (xc + BW / 2, -W),
                (xc + BW / 2, -W - 200),
                (xc - BW / 2, -W - 200),
            ],
        ):
            return True
    return False


def turn_poses(yl, r, m=None, steps=180):
    """Heading east on the lane y = yl, then left on radius r into the aisle at x = 0, then north into it."""
    xc, yc = -r, yl + r
    out = [rect(xc - d, yl, 0.0, m) for d in (0.0, 2.0, 5.0, 10.0)]
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        out.append(rect(xc + r * math.sin(a), yc - r * math.cos(a), a, m))
    out += [rect(0.0, yc + d, math.pi / 2, m) for d in (0.5, 2.0, 5.0, 10.0)]
    return out


def turn_ok(yl, r, W, m=None):
    return not any(hits(q, W) for q in turn_poses(yl, r, m))


def least(f, lo, hi, tol=0.01):
    """Least x in [lo, hi] with f(x) true (f monotone)."""
    if not f(hi):
        return None
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) else (mid, hi)
    return hi


def band(W, r=Rt, step=0.05):
    """Lane centres (y) from which a turn into either band's aisles clears, at corridor width W."""
    ok = [-(i * step) for i in range(int(W / step) + 1)]
    ok = [y for y in ok if turn_ok(y, r, W) and turn_ok(-W - y, r, W)]
    return (min(ok), max(ok)) if ok else None


PASS = BW + 2 * MARG  # two laden rovers on parallel lanes, each inside its driving error
print(
    f"one forward turn at a constant radius from a lane d m off the row ends it turns towards; two one-way lanes "
    f"{PASS:.2f} m apart centre to centre (laden passing laden, each within its error); corridor widths in m:"
)
print(
    f"{'radius':>8}{'d least':>9}{'swept':>7}{'one band:':>11}{'two lanes':>10}{'both bands:':>13}{'two lanes':>10}"
)
print(f"{'':>8}{'':>9}{'away':>7}{'one lane':>11}{'':>10}{'one lane':>13}{'':>10}")
TURN = {}
for r in (Rt, 4.0, 5.0, 6.0):
    d = least(lambda d: turn_ok(-d, r, 1e3), 0.0, 30.0)
    lowest = min(min(q[1] for q in pose) for pose in turn_poses(-d, r))
    w1 = least(lambda W: turn_ok(-d, r, W), 0.0, 60.0)
    w1b = least(lambda W: turn_ok(-(d + PASS), r, W), 0.0, 60.0)
    w2 = least(lambda W: turn_ok(-W / 2, r, W), 0.0, 60.0)
    w2b = (
        least(
            lambda W: (lambda b_: b_ is not None and b_[1] - b_[0] >= PASS - 1e-9)(band(W, r)),
            w2,
            40.0,
            0.05,
        )
        if r == Rt
        else None
    )
    TURN[r] = (d, w1, w1b, w2, w2b)
    print(
        f"{r:>8.2f}{d:>9.2f}{-lowest - d:>7.2f}{w1:>11.2f}{w1b:>10.2f}{w2:>13.2f}"
        + (f"{w2b:>10.2f}" if w2b else "")
    )
d0, W1, W1B, W2, W2B = TURN[Rt]
z = least(lambda d: turn_ok(-d, Rt, 1e3, 0.0), 0.0, 30.0)
print(
    f"without the clearance (bay touching the modules): d {z:.2f} m, one band one lane "
    f"{least(lambda W: turn_ok(-z, Rt, W, 0.0), 0.0, 60.0):.2f} m"
)
print(
    f"at the reference's 20 m the lanes sit 3 m in from the row ends (site_geometry lane_off): a laden turn into the "
    f"near band from its lane needs {d0:.2f} m, so it swings out across the corridor first (the 'headland' of the "
    f"site file's how); turning from the far lane ({20 - 3:.0f} m off) clears"
)


def fits(h, W, step=0.2):
    for i in range(int(p / step)):
        x = i * step
        for j in range(int((W + BL) / step) + 1):
            y = -W - BL / 2 + j * step
            if not hits(rect(x, y, h), W):
                return True
    return False


fl, fdeg = 0.0, 0
for deg in range(0, 91, 5):
    w = least(lambda W: fits(math.radians(deg), W), 0.0, 14.0, 0.1)
    if w and w > fl:
        fl, fdeg = w, deg
print(
    f"floor for any manoeuvre (reversing, several points): the bay at {fdeg} deg fits nowhere in a corridor under "
    f"{fl:.1f} m with rows both sides (necessary, not sufficient); Bomen's gaps between tracker ends (0-10 m, 96.8 %) "
    f"take no turning laden rover; a gap the rover only drives straight across (aisle to aligned aisle) needs no width"
)
# which corridor each band is served from in the model (site_model.never_station, site_geometry.corridor_of)
sys.path.insert(0, os.path.join(MAIN, "site"))
import site_model  # noqa: E402

sref = Site(json.load(open(VARIANTS[0][1])), ROVER["bay_length"])
st = site_model.never_station(sref)
serves = collections.defaultdict(set)
for c, b, i in sref.rows():
    serves[sref.corridor_of(b, st[0], st[1])].add(b)
print(
    f"the model's corridors (cell at corridor {st[1]}, never moved): "
    + "; ".join(
        f"{j}: " + ("bands " + "+".join(map(str, sorted(serves[j]))) if serves[j] else "none")
        for j in range(sref.bands + 1)
    )
)
one = [j for j in range(sref.bands + 1) if len(serves[j]) == 1]
two_ = [j for j in range(sref.bands + 1) if len(serves[j]) == 2]
none_ = [j for j in range(sref.bands + 1) if not serves[j]]
print(
    f"  {len(one)} corridors turn rovers into one band only, {len(two_)} (the cell's) into both, {len(none_)} "
    f"(the outer two) into none: no route of the model uses them"
)

# the cell's corridor: a laden rover leaves the cell's door at the corridor's centre and turns across to its lane,
# its bay along the aisle direction (site_check.extent: a north-south piece); a rover on the other lane must clear it
door = BL / 2 + BW / 2 + 2 * MARG
print(
    f"the cell's door: a laden rover crossing from the corridor's centre to its lane spans {BL / 2:.3f} m either side; "
    f"a laden rover on the other lane clears it at {door:.2f} m off the centre ({BL / 2:.3f} + {BW / 2:.3f} + 2 x "
    f"{MARG:.3f}): lanes 3 m in from the edges (site_geometry) need {2 * (door + 3):.1f} m; the reference's 20 m "
    f"leaves {7 - door:.2f} m; site_check finds overlaps at the door, and only there, at 16, 14 and 12 m "
    f"(docs/site-layout/runs/)"
)

# ------------------------------------------------------------------ E. the narrowest layouts as designed: land
head(
    "E. The narrowest layouts as designed (each corridor by what it serves): site files and their land"
)
cw_ref = R["cw"]
r1 = lambda w: math.ceil(w * 2) / 2
CASES = [
    (
        "layout_two_lanes",
        "two one-way lanes in each corridor (as the model routes)",
        [0.0 if j in none_ else cw_ref if j in two_ else r1(W1B) for j in range(sref.bands + 1)],
    ),
    (
        "layout_one_lane",
        "one lane, both ways, in each one-band corridor (a traffic rule the model does not have)",
        [0.0 if j in none_ else cw_ref if j in two_ else r1(W1) for j in range(sref.bands + 1)],
    ),
]
print(
    "the cell's corridor kept at the reference's 20 m (its pad and door, above); a corridor turning rovers into one "
    "band at the least width of D rounded up to 0.5 m; the outer two at 0 (fence 10 m from the row ends, S5)"
)
base = json.load(open(VARIANTS[0][1]))
for name, what, ws in CASES:
    e = json.loads(json.dumps(base))
    e["layout"]["corridor_widths_m"] = {
        "value": ws,
        "basis": "derived",
        "how": f"task 479 (docs/site-layout/land_479.py, D and E): {what}. South to north; corridor {two_[0]}, where "
        f"the cell stands, {cw_ref:g} m (its pad and door); corridors {one[0]}-{one[-1]} turn laden rovers into "
        f"one band each: {r1(W1B) if 'two' in name else r1(W1):g} m (one forward turn at the least radius "
        f"{Rt} m from {d0:.2f} m off the row ends, the bay of 9, run 166's driving error); corridors "
        f"{', '.join(map(str, none_))} serve no band: 0 m. Read by site/site_geometry.py on the branch "
        f"org/479-find-how-much-land-the only.",
    }
    out = os.path.join(HERE, "sites", name + ".json")
    text = json.dumps(e, indent=2) + "\n"
    if "--write-sites" in sys.argv:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w").write(text)
    same = os.path.exists(out) and open(out).read() == text
    print(
        f"  {name}: widths {'/'.join(f'{w:g}' for w in ws)} m; {os.path.relpath(out, MAIN)} "
        f"{'matches' if same else 'DIFFERS: rerun with --write-sites'}; its land in A and C"
    )

# ------------------------------------------------------------------ F. what the extra land costs (R4; internal)
head("F. What the extra land costs a builder in NSW (internal; AUD, undiscounted, 30-year lease)")
RATES = [
    ("CEC & Farmers for Climate Action, Billions in the Bush (2024), solar host payment, low", 750),
    (
        "Darlington Point Solar Farm (Riverina), 539 ha leased at $582,209 a year (LAWD, 2022)",
        582209 / 539,
    ),
    ("CEC & Farmers for Climate Action, Billions in the Bush (2024), high", 1250),
]
print(
    "sources: https://cleanenergycouncil.org.au/getmedia/2f9d50cb-60d1-4bec-86f0-65d77ce998ec/"
    'Billions-in-the-Bush-November-2024-Final-compressed.pdf (p. "$750-1250 per hectare"); '
    "https://www.lawd.com.au/opportunity-to-purchase-interest-in-darlington-point-solar-farm-rental/"
)
for r_name, rate in RATES:
    print(f"  ${rate:,.0f}/ha/yr: {r_name}")
print(
    f"{'layout':<22}{'extra ha':>9}"
    + "".join(f"{'$' + format(round(r), ','):>14}" for _, r in RATES)
    + "   (AUD c/W over 30 y)"
)
for name, (extra, lost) in EXTRA.items():
    m = model[name]
    print(
        f"{name:<22}{ha(extra):>9.1f}"
        + "".join(
            f"{ha(extra) * r * 30 / 1e3:>7,.0f}k {100 * ha(extra) * r * 30 / (m['mw'] * 1e6):.2f}c"
            for _, r in RATES
        )
    )
print(
    "each cell: the extra land's rent over 30 years in thousand AUD, then AUD cents a watt of the layout's MWdc; "
    "at a fixed fence the cost is the MWdc lost (C) instead"
)

# not run (the model picks each band's corridor by distance from the cell): bands paired back to back, each pair
# served from the corridor between them, the pairs' far ends facing across a gap no rover turns in
gap = sorted(gaps)[len(gaps) // 2]
pairs = (sref.bands - 1) // 2
for lab, both, one_w in (("two one-way lanes", r1(W2B), r1(W1B)), ("one lane", r1(W2), r1(W1))):
    tot = pairs * both + one_w + pairs * gap + (cw_ref - both)
    now = (sref.bands - 1) * one_w + cw_ref
    print(
        f"paired bands, {lab} (ours, arithmetic; not run): {pairs} corridors turning into both bands at {both:g} m, "
        f"one into one band at {one_w:g} m, the cell's at {cw_ref:g} m, {pairs} gaps of {gap:.1f} m (Bomen's median): "
        f"{tot:.0f} m of corridor north to south against {now:.0f} m in its layout above: "
        f"{ha((now - tot) * sref.width):.1f} ha less"
    )
