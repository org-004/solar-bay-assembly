"""Task 479: every site_check 'apart' finding of a record (site_check stops listing at 20), placed: at the cell's
door (its corridor, within 25 m of the cell), in corridor j, or elsewhere.

    python3 -I docs/site-layout/where_479.py RECORD.jsonl.gz
"""

import gzip, json, os, sys, collections

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "site"))
import site_check as sc

lines = list(gzip.open(sys.argv[1], "rt"))
h, recs = sc.load(lines)
g = h["geometry"]
rv = h.get("rover", {})
RL, RW = rv.get("length", 5.2), rv.get("width", 1.4)
segs = sc.segments(h, recs)
cy = g["corridors_y"]
cws = g.get("corridor_widths_m") or [g["corridor_width_m"]] * len(cy)  # task 482: each corridor's
cell = [r for r in recs if r.get("type") == "cell"][0]
allsegs = sorted((s[0], s[1], r, i) for r, ss in segs.items() for i, s in enumerate(ss))
active = []
out = collections.Counter()
for t0, t1, r, i in allsegs:
    active = [x for x in active if x[1] > t0 + 1e-6]
    sa = segs[r][i]
    ea = sc.extent(g, sa, RL, RW)
    for u0, u1, q, j in active:
        if q == r:
            continue
        sb = segs[q][j]
        t = sc.overlap(sa, ea, sb, sc.extent(g, sb, RL, RW))
        if t is not None:
            f = 0 if sa[1] <= sa[0] else (t - sa[0]) / (sa[1] - sa[0])
            x = sa[2] + (sa[4] - sa[2]) * f
            y = sa[3] + (sa[5] - sa[3]) * f
            jj = min(range(len(cy)), key=lambda k: abs(cy[k] - y))
            where = (
                "cell corridor near the cell"
                if abs(y - cell["y"]) < max(cws) and abs(x - cell["x"]) < 25
                else ("corridor %d" % jj if abs(cy[jj] - y) <= cws[jj] / 2 + 1 else "other")
            )
            out[where] += 1
    active.append((t0, t1, r, i))
print(sys.argv[1], sum(out.values()), dict(out))
