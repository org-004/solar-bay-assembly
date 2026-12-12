"""site_traffic.py: timing a rover's route and keeping rovers apart (site/README.md, "Traffic").

A route is a list of points joined by straight pieces on lanes, aisles and short connectors.
It is driven rest to rest: speed v, acceleration a (half of v/a lost at each end), and each
corner taken at sqrt(a_lat R) at most (the loss counted as a dwell at the corner). Positions
are linear between the timed points the record holds.

Every piece on a way (a lane or an aisle) is a usage: (way, s0, s1, t0, t1, half length).
Every lane a piece crosses gets a usage that stands at the crossing while the rover's body is
on it. Two usages of one way conflict when the rovers' centres along it come closer than
their half lengths and the gap, or pass through each other. Plans are made one at a time,
each yielding to those made before it (prioritised planning): a conflicting plan is delayed
at its start, where the rover waits off the ways (the cell's pad, or under the bay it set).
"""

import math


class Usage:
    """sep: a clearance of its own (centre to centre) instead of the half lengths and the gap: a bay
    held still across the end of an aisle is kept from crossings of the corridor by widths, not lengths."""

    __slots__ = ("way", "s0", "s1", "t0", "t1", "half", "owner", "sep")

    def __init__(self, way, s0, s1, t0, t1, half, owner, sep=None):
        self.way, self.s0, self.s1, self.t0, self.t1 = way, s0, s1, t0, t1
        self.half, self.owner, self.sep = half, owner, sep

    def s(self, t):
        if self.t1 <= self.t0:
            return self.s0
        return self.s0 + (self.s1 - self.s0) * (t - self.t0) / (self.t1 - self.t0)

    def speed(self):
        return 0.0 if self.t1 <= self.t0 else (self.s1 - self.s0) / (self.t1 - self.t0)


def leg_time(d, v, a):
    """Rest-to-rest time over d (the trapezoid of field_placement/row_travel.h)."""
    if d <= 0:
        return 0.0
    if d >= v * v / a:
        return d / v + v / a
    return 2.0 * math.sqrt(d / a)


def timed(pts, t0, v, a, v_corner):
    """[(t, x, y)] along pts from rest at t0 to rest: start and end dwells of v/2a, corner dwells."""
    d = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(pts, pts[1:]))
    if d <= 1e-9:
        return [(t0, pts[0][0], pts[0][1])]
    if d >= v * v / a:
        vv, ends = v, v / (2 * a)
    else:
        vv, ends = d / leg_time(d, v, a), 0.0
    dwell = (vv - v_corner) ** 2 / (a * vv) if v_corner < vv else 0.0
    out = [(t0, pts[0][0], pts[0][1])]
    t = t0 + ends
    if ends > 0:
        out.append((t, pts[0][0], pts[0][1]))
    for i in range(1, len(pts)):
        p, q = pts[i - 1], pts[i]
        t += (abs(p[0] - q[0]) + abs(p[1] - q[1])) / vv
        out.append((t, q[0], q[1]))
        if i < len(pts) - 1 and dwell > 0 and _turns(pts[i - 1], q, pts[i + 1]):
            t += dwell
            out.append((t, q[0], q[1]))
    if ends > 0:
        out.append((t + ends, pts[-1][0], pts[-1][1]))
    return out


def _turns(p, q, r):
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (r[0] - q[0], r[1] - q[1])
    return abs(d1[0] * d2[1] - d1[1] * d2[0]) > 1e-9


def usages(site, way_pts, half, owner, cross_pad=3.0):
    """The usages of a timed route [(t, x, y)]. A rover turning from one way onto another
    has its body on both for half its length: each end of a piece that turns adds a usage
    standing at the junction for that long."""
    out = []
    pieces = []
    for (ta, xa, ya), (tb, xb, yb) in zip(way_pts, way_pts[1:]):
        if abs(xa - xb) < 1e-9 and abs(ya - yb) < 1e-9:
            pieces.append(("dwell", ta, tb, None, None))
            continue
        hit = site.way_of_segment((xa, ya), (xb, yb))
        dist = abs(xa - xb) + abs(ya - yb)
        v = dist / (tb - ta) if tb > ta else 1.0
        pieces.append(("move", ta, tb, hit, v))
        for w, s, f in site.crossings((xa, ya), (xb, yb)):
            tc = ta + f * (tb - ta)
            pad = (half + cross_pad) / v
            out.append(Usage(w, s, s, tc - pad, tc + pad, half, owner))
    moves = [p for p in pieces if p[0] == "move" and p[3] is not None]
    last = None
    for kind, ta, tb, hit, v in pieces:
        if kind == "dwell":
            if last is not None:
                out.append(Usage(last[0], last[2], last[2], ta, tb, half, owner))
            elif moves:  # standing at the start: the first way, where it starts
                out.append(
                    Usage(moves[0][3][0], moves[0][3][1], moves[0][3][1], ta, tb, half, owner)
                )
            continue
        if hit is None:
            last = None
            continue
        w, s0, s1 = hit
        out.append(Usage(w, s0, s1, ta, tb, half, owner))
        out.extend(_beside(site, w, s0, s1, ta, tb, half, owner))
        i = moves.index((kind, ta, tb, hit, v))
        if i > 0 and moves[i - 1][3][0] != w:
            out.append(Usage(w, s0, s0, ta - half / v, ta, half, owner))
        if i < len(moves) - 1 and moves[i + 1][3][0] != w:
            out.append(Usage(w, s1, s1, tb, tb + half / v, half, owner))
        last = hit
    # A turn at a road's junction with a corridor holds the junction while the rover's body
    # sweeps it.
    timed_moves = [(ta, tb, hit, v) for kind, ta, tb, hit, v in pieces if kind == "move"]
    for (ta, tb, h1, v1), (tc, td, h2, v2) in zip(timed_moves, timed_moves[1:]):
        if h1 is None or h2 is None or h1[0] == h2[0]:
            continue
        x, y = _point_at(way_pts, tb)
        jn = site.junction_at(x, y)
        if jn is not None:
            pad = (half + 5.0) / min(v1, v2)
            out.append(Usage(jn, 0.0, 0.0, tb - pad, tc + pad, half, owner))
    return out


def _beside(site, w, s0, s1, ta, tb, half, owner):
    """Task 491: a road lane passes 1.5 m from the edge aisle of the block beside it (the southbound lane the west
    block's last aisle, the northbound the east block's first), nearer than a bay's width: a piece on the lane
    alongside a band also uses that aisle, over the part of it it passes. (Before pairs a route never ran alongside a
    band being built: each band was served from the end nearer the cell.)"""
    if w[0] != "R" or s1 == s0:
        return []
    k, d = w[1], w[2]
    c, a = (k - 1, site.rows_per_block) if d == "S" else (k, 0)
    if not 0 <= c < site.cols:
        return []
    out = []
    lo, hi = min(s0, s1), max(s0, s1)
    for b in range(site.bands):
        y0 = site.band_y0(b)
        e0, e1 = max(lo, y0), min(hi, y0 + site.row_length)
        if e1 - e0 <= 1e-9:
            continue
        p0, p1 = (e0, e1) if s1 > s0 else (e1, e0)
        t0 = ta + (p0 - s0) / (s1 - s0) * (tb - ta)
        t1 = ta + (p1 - s0) / (s1 - s0) * (tb - ta)
        out.append(Usage(("A", c, b, a), p0, p1, t0, t1, half, owner))
    return out


def _point_at(way_pts, t):
    for tt, x, y in way_pts:
        if abs(tt - t) < 1e-9:
            return x, y
    return way_pts[-1][1], way_pts[-1][2]


class Traffic:
    def __init__(self, gap):
        self.gap = gap
        self.ways = {}
        self.delays = 0

    def prune(self, before):
        for w in list(self.ways):
            kept = [u for u in self.ways[w] if u.t1 >= before]
            if kept:
                self.ways[w] = kept
            else:
                del self.ways[w]

    def commit(self, us):
        for u in us:
            self.ways.setdefault(u.way, []).append(u)

    def needed(self, us):
        """The delay that clears this plan's worst conflict, 0 when it has none."""
        need = 0.0
        for u in us:
            for o in self.ways.get(u.way, ()):
                if o.owner == u.owner:
                    continue
                d = self._pair(u, o)
                if d > need:
                    need = d
        return need

    def _pair(self, u, o):
        sep = u.half + o.half + self.gap
        if u.sep is not None or o.sep is not None:
            sep = max(x for x in (u.sep, o.sep) if x is not None)
        ta, tb = max(u.t0, o.t0), min(u.t1, o.t1)
        if ta > tb:
            return 0.0
        fa, fb = u.s(ta) - o.s(ta), u.s(tb) - o.s(tb)
        if fa * fb > 0 and min(abs(fa), abs(fb)) >= sep:
            return 0.0
        vu, vo = u.speed(), o.speed()
        clear = o.t1 - u.t0 + sep / max(abs(vu), abs(vo), 0.1) + 0.01
        if vu != 0 and abs(vu - vo) < 1e-6 * max(1.0, abs(vu)):
            c = fa  # constant gap, both at one speed
            behind = c * vu < 0
            follow = ((sep - abs(c)) if behind else (sep + abs(c))) / abs(vu) + 0.01
            return min(follow, clear) if follow > 0 else clear
        return max(clear, 0.01)

    def plan(self, build, t_earliest, max_iter=2000):
        """Delay build(t) from t_earliest until it conflicts with nothing; commit it.
        build(t) -> (points, usages). Returns (start, points, usages)."""
        t = t_earliest
        for _ in range(max_iter):
            pts, us = build(t)
            d = self.needed(us)
            if d <= 0:
                self.commit(us)
                return t, pts, us
            t += d
            self.delays += 1
        raise RuntimeError(
            "site_traffic: no free plan after %d delays from t=%.1f" % (max_iter, t_earliest)
        )
