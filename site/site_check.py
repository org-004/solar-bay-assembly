"""site_check.py: checks a site record on its own terms (site/README.md, "Checks").

    python3 site/site_check.py RECORD      (gzipped if it ends .gz)

Independent of the model's traffic rules, from the record alone:
  apart   no two rovers' footprints overlap while either drives (trips out, back and
          relocate; inside the cell the line's own plan keeps them apart). A laden rover's
          footprint is its bay (length x the module's length), an unladen one its body;
          footprints turn with the direction of travel, and lie north-south inside a band.
  rows    inside a band a rover is only on an aisle's centre line, or on the row line of the
          bay it is setting or has just set (its entry and exit): never across a row.
  set     every row's bays are set once each, each after the bay before it in the row.
Prints one line a finding and a last line "site_check: ok" or "site_check: N findings".
"""

import gzip
import json
import sys

EPS = 1e-6


def load(lines):
    recs = [json.loads(s) for s in lines if s.strip()]
    return recs[0], recs


def segments(header, recs):
    """Per rover: [(t0, t1, x0, y0, x1, y1, laden, modules, trip, bay)]."""
    g = header["geometry"]
    out = {}
    for r in recs:
        if r.get("type") != "rover" or r["trip"] == "cell":
            continue
        pts = r["points"]
        segs = out.setdefault(r["rover"], [])
        for (ta, xa, ya), (tb, xb, yb) in zip(pts, pts[1:]):
            if tb < ta - EPS:
                raise ValueError("rover %d: time runs back at %.3f" % (r["rover"], ta))
            segs.append((ta, tb, xa, ya, xb, yb, r["laden"], r.get("modules"), r["trip"], pts[-1], pts[0]))
    for segs in out.values():
        segs.sort()
    return out


def in_band(g, y):
    L = g["row_length_m"]
    return any(y0 - EPS <= y <= y0 + L + EPS for y0 in g["blocks"]["y0"])


def extent(g, seg, rover_len, rover_w):
    """Half sizes (hx, hy) of the footprint on a piece."""
    ta, tb, xa, ya, xb, yb, laden, modules = seg[:8]
    if laden:
        L, W = g["bay_length_m"][str(modules)], g["module_m"][0]
    else:
        L, W = rover_len, rover_w
    ns = in_band(g, ya) and in_band(g, yb) or abs(xa - xb) < EPS and abs(ya - yb) > EPS
    if not ns and abs(xa - xb) < EPS and abs(ya - yb) < EPS:
        ns = in_band(g, ya)
    return (W / 2, L / 2) if ns else (L / 2, W / 2)


def _interval(p0, dp, lim, t0, t1):
    """Times in [t0, t1] with |p0 + dp (t - t0)| < lim."""
    if abs(dp) < 1e-12:
        return (t0, t1) if abs(p0) < lim - EPS else None
    a = (-lim - p0) / dp + t0
    b = (lim - p0) / dp + t0
    lo, hi = max(min(a, b), t0), min(max(a, b), t1)
    return (lo, hi) if hi - lo > 1e-6 else None


def overlap(sa, ea, sb, eb):
    t0, t1 = max(sa[0], sb[0]), min(sa[1], sb[1])
    if t1 - t0 <= 1e-6:
        return None

    def at(s, t):
        f = 0.0 if s[1] <= s[0] else (t - s[0]) / (s[1] - s[0])
        return s[2] + (s[4] - s[2]) * f, s[3] + (s[5] - s[3]) * f
    xa0, ya0 = at(sa, t0)
    xa1, ya1 = at(sa, t1)
    xb0, yb0 = at(sb, t0)
    xb1, yb1 = at(sb, t1)
    dt = t1 - t0
    ix = _interval(xa0 - xb0, ((xa1 - xb1) - (xa0 - xb0)) / dt, ea[0] + eb[0], t0, t1)
    iy = _interval(ya0 - yb0, ((ya1 - yb1) - (ya0 - yb0)) / dt, ea[1] + eb[1], t0, t1)
    if ix and iy and min(ix[1], iy[1]) - max(ix[0], iy[0]) > 1e-6:
        return max(ix[0], iy[0])
    return None


def check(lines, rover_len=5.2, rover_w=1.4, limit=20):
    header, recs = load(lines)
    g = header["geometry"]
    rover = header.get("rover", {})
    rover_len, rover_w = rover.get("length", rover_len), rover.get("width", rover_w)
    found = []
    segs = segments(header, recs)
    # apart: sweep over time.
    allsegs = sorted((s[0], s[1], r, i) for r, ss in segs.items() for i, s in enumerate(ss))
    active = []
    for t0, t1, r, i in allsegs:
        active = [x for x in active if x[1] > t0 + 1e-6]
        sa = segs[r][i]
        ea = extent(g, sa, rover_len, rover_w)
        for u0, u1, q, j in active:
            if q == r:
                continue
            sb = segs[q][j]
            t = overlap(sa, ea, sb, extent(g, sb, rover_len, rover_w))
            if t is not None and len(found) < limit:
                found.append("apart: rovers %d and %d overlap at t=%.2f (%s / %s)" % (r, q, t, sa[8], sb[8]))
        active.append((t0, t1, r, i))
    # rows: inside a band only aisles' centre lines, or the row line of the rover's own bay.
    aisles = set()
    for c, x0 in enumerate(g["blocks"]["x0"]):
        for k in range(g["blocks"]["rows_each"] + 1):
            aisles.add(round(x0 + g["pitch_m"] * k, 3))
    # A rover leaving a bay it set passes under that bay's row line: a back trip starting beside a bay
    # that rover set, at its y.
    set_at = {}
    for b in recs:
        if b.get("type") == "bay":
            set_at.setdefault((b["rover"], round(b["y"], 3)), set()).add(round(b["x"], 3))
    for r, ss in segs.items():
        for s in ss:
            own = set_at.get((r, round(s[10][2], 3)), ()) if s[8] == "back" else ()
            for (x, y) in ((s[2], s[3]), (s[4], s[5])):
                if in_band(g, y) and round(x, 3) not in aisles and abs(x - s[9][1]) > 1e-3 \
                        and not (s[8] == "back" and abs(x - s[2]) < 1e-3) \
                        and round(x, 3) not in own and len(found) < limit:
                    found.append("rows: rover %d at (%.3f, %.3f) off the aisles (%s)" % (r, x, y, s[8]))
            if s[8] in ("out", "back", "relocate") and in_band(g, s[3]) and in_band(g, s[5]) \
                    and abs(s[3] - s[5]) > EPS and round(s[2], 3) not in aisles and len(found) < limit:
                found.append("rows: rover %d drives along a row at x=%.3f" % (r, s[2]))
    # set: each bay once, after the bay its neck joins (task 525: each row out from its drive both ways; the two
    # bays onto the drive join none).
    nb = len(g["row_bays"])
    d = g.get("drive_after_bays", nb // 2)
    rows = {tuple(r["row"]) for r in recs if r.get("type") == "row"}
    count, set_at = {}, {}
    for b in recs:
        if b.get("type") == "bay":
            set_at[(tuple(b["row"]), b["k"])] = b["set"]
    for b in sorted((r for r in recs if r.get("type") == "bay"), key=lambda b: b["set"]):
        key = tuple(b["row"])
        count[key] = count.get(key, 0) + 1
        k = b["k"]
        inner = None if k in (d, d - 1) else (k + 1 if k < d else k - 1)
        if inner is not None and b["set"] < set_at.get((key, inner), float("inf")) and len(found) < limit:
            found.append("set: row %s bay %d set before the bay its neck joins (%d)" % (key, k, inner))
    n_bays = len(g["row_bays"])
    for key in rows:
        if count.get(key, 0) != n_bays and len(found) < limit:
            found.append("set: row %s has %d bays set of %d" % (key, count.get(key, 0), n_bays))
    return found


def main(argv):
    opener = gzip.open if argv[0].endswith(".gz") else open
    with opener(argv[0], "rt", encoding="utf-8") as f:
        found = check(f)
    for s in found:
        print(s)
    print("site_check: ok" if not found else "site_check: %d findings" % len(found))
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
