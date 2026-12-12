#!/usr/bin/env python3
"""Can a rivet arm insert while the KR 210 on its skid moves? (task 349)

Reads what each KR 210 puts into its mount along the committed plans (`base_wrench`, inverse
dynamics, data/wrench_<layout>.csv.gz), rocks each skid on run 344's pad model as a spring-mass,
and moves every small arm's tool with its skid against the part on the rover's tube:

  * R1: the tool's motion against its hole during each insertion (the rivet body rising into its
    slot: the approach leg, the camera's look at rest at its start), per pad modulus 50/100/200
    MN/m3; the skid's rocking frequencies and settling time; 344's changing against full moment.
  * R2: every insertion that overlaps its skid's KR 210 moving or settling; the seconds a
    "no insert while it moves or settles" rule adds at most (no re-planning); s a module.
  * R3/R4: the remedy's seconds and kilograms, the KR 10 load row with a float unit.

  python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py            # the README, printed
  python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --check    # fails if README.md differs
  python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --write    # rewrites README.md
  python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --list rover_cell_line_k   # every insertion
"""

import argparse
import bisect
import csv
import gzip
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
G = 9.81

# --- run 344's skid and pad (docs/rover-cell-skids/skid.py) ------------------------------------
L_SKID, W_SKID = 6.058, 2.438  # m, the 20 ft skid (325)
BF = 5.03 * 0.0254  # W14x26 runner flange, m (AISC)
R_IN, R_OUT = 0.89, 0.83  # 344's K runners: inner (lane side), outer, m from the centre
PADS = (50e6, 100e6, 200e6)  # N/m3: 100 is 344's (ours), 50-200 plausible
PAD = 100e6
H_CG = 0.9  # m, height of a loaded skid's centre of mass above the pad (ours: deck 0.37 m,
# arms and pedestals above it, steel below)
ZETA = 0.05  # damping ratio of the skid rocking on gravel (ours; 0.02-0.10 in the sensitivity)
SHARE = 0.25  # of a tolerance, the base's (344's rule, ours)

# Each layout: its lane (the layout file), its platforms' masses in transit (rows.csv for K;
# 326's C6 for L, which has no rows on main), what a module costs in the mix.
LAYOUTS = {
    "rover_cell_line_k": dict(lane=1.841, rows="rover_cell_line_k", mix="rover_cell_line_k_m8"),
    "rover_cell_line_l": dict(
        lane=1.841, mass={"a": 7215.0, "b": 3744.0}, mix="rover_cell_line_l_m8"
    ),
}
TOL = {"rivet": 0.20e-3, "rail": 1.40e-3, "nut": 1.00e-3}
TOL_WHAT = {
    "rivet": "rivet body ≤ 6.60 mm into the frame's and the rail's 7.0 mm slot widths, ±0.20 mm (parts.md, 287)",
    "rail": "rail along the tube by sensing, ±1.4 mm (parts.md, 287)",
    "nut": "socket onto the strap's M8 nut, ±1.0 mm (ours, 344)",
}


def cls_of(arm):
    for c in ("rivet", "rail", "nut"):
        if arm.startswith(c + "_arm"):
            return c
    return None


# --- data ---------------------------------------------------------------------------------------
def load(layout):
    path = os.path.join(HERE, "data", "wrench_%s.csv.gz" % layout)
    d = {"bases": {}, "w": {}, "tool": [], "bay_of": {}, "events": []}
    with gzip.open(path, "rt") as f:
        for r in csv.reader(f):
            k = r[0]
            if k == "B":
                d["bases"][r[1]] = tuple(float(x) for x in r[2:5])
            elif k == "W":
                d["w"].setdefault(r[1], []).append(
                    (float(r[5]), r[3], int(r[2]), tuple(float(x) for x in r[6:12]))
                )
            elif k == "T":
                d["tool"].append(
                    dict(
                        arm=r[1],
                        step=int(r[2]),
                        kind=r[3],
                        t0=float(r[4]),
                        t1=float(r[5]),
                        p0=tuple(float(x) for x in r[6:9]),
                        p1=tuple(float(x) for x in r[9:12]),
                    )
                )
            elif k == "S":
                d["bay_of"][int(r[1])] = int(r[2])
                d.setdefault("step_end", {})[int(r[1])] = float(r[4])
            elif k == "E":
                d["events"].append(
                    dict(bay=int(r[1]), kind=r[2], t0=float(r[3]), t1=float(r[4]), to=int(r[5]))
                )
    d["end"] = max(e["t1"] for e in d["events"] if e["kind"] == "bay_out")
    d["modules"] = 3 * (8 if layout.endswith("_m8") else 9)
    return d


def platform_mass(spec):
    if "mass" in spec:
        return dict(spec["mass"])
    t = {}
    with open(os.path.join(ROOT, "rover_cell", "mass", "rows.csv")) as f:
        for r in csv.DictReader(f):
            if spec["rows"] in r["layouts"].split():
                t[r["platform"]] = t.get(r["platform"], 0.0) + float(r["qty"]) * float(r["unit_kg"])
    return t


# --- the skid as a spring-mass ------------------------------------------------------------------
class Skid:
    """One skid rocking on its two shimmed runners (344's pad model), about its long axis (roll,
    at the runners' mid-line, pad level) and across (pitch, mid-length, pad level)."""

    def __init__(self, side, lane, mass, pad):
        s = -1.0 if side == "a" else 1.0
        centre = lane / 2.0 + W_SKID / 2.0
        self.x_axis = s * (centre - (R_IN - R_OUT) / 2.0)
        strip = pad * BF  # N/m per m of runner
        d2 = ((R_IN + R_OUT) / 2.0) ** 2
        self.k_roll = 2 * strip * L_SKID * d2  # N m/rad
        self.k_pitch = 2 * strip * L_SKID**3 / 12.0
        self.j_roll = mass * (W_SKID**2 / 12.0 + H_CG**2)
        self.j_pitch = mass * (L_SKID**2 / 12.0 + H_CG**2)
        self.mass = mass

    def freq(self):
        return (
            math.sqrt(self.k_roll / self.j_roll) / (2 * math.pi),
            math.sqrt(self.k_pitch / self.j_pitch) / (2 * math.pi),
        )


def axis_moments(base, samples, x_axis):
    """(t, kind, step, roll N m about +Y at the runners' mid-line, pitch N m about +X at y = 0),
    both at pad level, from what the arm puts on its base (force, moment about its origin)."""
    bx, by, bz = base
    rx = bx - x_axis
    out = []
    for t, kind, step, (fx, fy, fz, mx, my, mz) in samples:
        roll = my + bz * fx - rx * fz
        pitch = mx + by * fz - bz * fy
        out.append((t, kind, step, roll, pitch))
    return out


class Response:
    """Exact response of J th'' + c th' + k th = M(t) to M piecewise linear between samples."""

    def __init__(self, ts, ms, k, j, zeta):
        self.k, self.j = k, j
        self.w = math.sqrt(k / j)
        self.z = zeta
        self.wd = self.w * math.sqrt(1 - zeta**2)
        self.ts, self.ms = ts, ms
        self.state = []
        th, v = ms[0] / k, 0.0
        for i in range(len(ts)):
            self.state.append((th, v))
            if i + 1 < len(ts):
                th, v = self._step(i, ts[i + 1] - ts[i], th, v)

    def _slope(self, i):
        h = self.ts[i + 1] - self.ts[i]
        return (self.ms[i + 1] - self.ms[i]) / h if h > 0 else 0.0

    def _step(self, i, tau, th, v):
        if tau <= 0:
            return th, v
        k, zw, wd = self.k, self.z * self.w, self.wd
        f0, s = self.ms[i], self._slope(i)
        c = 2 * self.z * self.w * self.j
        p0 = f0 / k - c * s / k**2
        a = th - p0
        b = (v - s / k + zw * a) / wd
        e = math.exp(-zw * tau)
        cs, sn = math.cos(wd * tau), math.sin(wd * tau)
        x = e * (a * cs + b * sn)
        xd = e * ((-zw * a + wd * b) * cs + (-zw * b - wd * a) * sn)
        return p0 + s * tau / k + x, s / k + xd

    def at(self, t):
        i = max(0, bisect.bisect_right(self.ts, t) - 1)
        th, v = self.state[i]
        if i + 1 >= len(self.ts):
            return self.ms[-1] / self.k + (th - self.ms[-1] / self.k) * math.exp(
                -self.z * self.w * (t - self.ts[i])
            )
        return self._step(i, t - self.ts[i], th, v)[0]

    def ringing(self, i):
        """Amplitude of the free part at sample i (rad), the load then held."""
        th, v = self.state[i]
        x = th - self.ms[i] / self.k
        return math.hypot(x, (v + self.z * self.w * x) / self.wd)


def displacement(roll, pitch, p, x_axis):
    """Horizontal (dx, dy) of a point p on the skid for small rotations roll (about +Y through
    x_axis, pad level) and pitch (about +X through y = 0, pad level)."""
    return roll * p[2], -pitch * p[2]


# --- the study ----------------------------------------------------------------------------------
def motions(samples):
    """The KR 210's moving intervals (move, approach, retreat), merged."""
    out = []
    cur = None
    for t, kind, step, *_ in samples:
        moving = kind in ("move", "approach", "retreat")
        if moving:
            if cur is None:
                cur = [t, t]
            cur[1] = t
        elif cur is not None:
            out.append(tuple(cur))
            cur = None
    if cur is not None:
        out.append(tuple(cur))
    merged = []
    for a, b in out:
        if merged and a <= merged[-1][1] + 1e-9:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged


def stage_at(d, bay, t):
    st = 1
    for e in d["events"]:
        if e["bay"] == bay and e["kind"] == "transfer" and e["t1"] <= t + 1e-9:
            st = e["to"]
    return st


def study(layout, pad=PAD, zeta=ZETA, j_factor=1.0):
    spec = LAYOUTS[layout.replace("_m8", "")]
    d = load(layout)
    masses = platform_mass(spec)
    big = {}
    for arm, base in d["bases"].items():
        side = "a" if base[0] < 0 else "b"
        sk = Skid(side, spec["lane"], masses[side] * j_factor, pad)
        mom = axis_moments(base, d["w"][arm], sk.x_axis)
        ts = [m[0] for m in mom]
        rr = Response(ts, [m[3] for m in mom], sk.k_roll, sk.j_roll, zeta)
        rp = Response(ts, [m[4] for m in mom], sk.k_pitch, sk.j_pitch, zeta)
        big[side] = dict(arm=arm, skid=sk, mom=mom, roll=rr, pitch=rp, moving=motions(d["w"][arm]))
    out = dict(layout=layout, d=d, big=big, ins=[], settle={})
    # Settling: after each motion ends, the free rocking's amplitude at the farthest working point
    # of the skid decays below the tightest share on it.
    for side, b in big.items():
        tools = [
            t
            for t in d["tool"]
            if t["kind"] == "approach"
            and cls_of(t["arm"])
            and abs(t["p1"][0]) <= 1.0
            and (t["p1"][0] < 0) == (side == "a")
        ]
        lever = max((t["p1"][2] for t in tools), default=2.0)
        tight = min((TOL[cls_of(t["arm"])] for t in tools), default=TOL["rivet"]) * SHARE
        worst = 0.0
        ts = b["roll"].ts
        for m0, m1 in b["moving"]:
            i = bisect.bisect_left(ts, m1)
            amp = (b["roll"].ringing(i) + b["pitch"].ringing(i)) * lever
            zw = zeta * b["roll"].w
            ts_ = math.log(amp / tight) / zw if amp > tight else 0.0
            worst = max(worst, ts_)
        out["settle"][side] = worst
    for t in d["tool"]:
        c = cls_of(t["arm"])
        if c is None or t["kind"] != "approach" or abs(t["p1"][0]) > 1.0:
            continue
        side = "a" if t["p1"][0] < 0 else "b"
        b = big.get(side)
        bay = d["bay_of"].get(t["step"], 0)
        rec = dict(
            arm=t["arm"],
            cls=c,
            step=t["step"],
            bay=bay,
            stage=stage_at(d, bay, t["t0"]),
            t0=t["t0"],
            t1=t["t1"],
            p=t["p1"],
            err=0.0,
            moving=False,
            over=0.0,
            side=side,
        )
        if b is not None:
            ts_ = out["settle"][side]
            for m0, m1 in b["moving"]:
                lo, hi = max(t["t0"], m0), min(t["t1"], m1 + ts_)
                if hi > lo:
                    rec["over"] += hi - lo
                if t["t1"] > m0 and t["t0"] < m1:
                    rec["moving"] = True
            r0, p0 = b["roll"].at(t["t0"]), b["pitch"].at(t["t0"])
            n = max(2, int(math.ceil((t["t1"] - t["t0"]) / 0.002)))
            e = 0.0
            for k in range(n + 1):
                tt = t["t0"] + (t["t1"] - t["t0"]) * k / n
                dx, dy = displacement(b["roll"].at(tt) - r0, b["pitch"].at(tt) - p0, t["p1"], 0)
                e = max(e, math.hypot(dx, dy))
            rec["err"] = e
        out["ins"].append(rec)
    return out


def delay_of(rec, moving, settle):
    """Seconds an insertion waits under "no insert while its KR 210 moves or settles"."""
    dur = rec["t1"] - rec["t0"]
    tau = rec["t0"]
    blocks = [(m0, m1 + settle) for m0, m1 in moving]
    changed = True
    while changed:
        changed = False
        for a, b in blocks:
            if tau < b and tau + dur > a:
                tau = b
                changed = True
    return tau - rec["t0"]


def rule_seconds(s, which):
    """Sum of the delays (an upper bound on the plan's added seconds: each delay at most lengthens
    the timeline by itself) over the insertions `which` selects."""
    tot = 0.0
    for r in s["ins"]:
        if r["cls"] != "rivet" or not which(r):
            continue
        b = s["big"][r["side"]]
        tot += delay_of(r, b["moving"], s["settle"][r["side"]])
    return tot


def stop_estimate(s, which):
    """Seconds the rule adds if only the rivet arms wait (the KR 210s keep their planned times):
    per stop of a bay, each rivet arm's delays add up along its own insertions in that stop
    (each re-tested at its shifted time); the stop lengthens by what its latest rivet arm then
    ends past the bay's next transfer. Summed over the stops."""
    d = s["d"]
    nxt = {}
    for e in d["events"]:
        if e["kind"] == "transfer":
            nxt[(e["bay"], e["to"] - 1)] = e["t0"]
        elif e["kind"] == "release":
            nxt[(e["bay"], "last")] = e["t0"]
    groups = {}
    for r in s["ins"]:
        if r["cls"] == "rivet":
            groups.setdefault((r["bay"], r["stage"]), {}).setdefault(r["arm"], []).append(r)
    total = 0.0
    for (bay, stage), arms in groups.items():
        end_by = nxt.get((bay, stage), nxt.get((bay, "last")))
        late = 0.0
        for arm, recs in arms.items():
            recs.sort(key=lambda r: r["t0"])
            shift = 0.0
            for r in recs:
                b = s["big"].get(r["side"])
                if b is not None and which(r):
                    moved = dict(r, t0=r["t0"] + shift, t1=r["t1"] + shift)
                    shift += delay_of(moved, b["moving"], s["settle"][r["side"]])
            last = max(d["step_end"][r["step"]] for r in recs)
            late = max(late, last + shift - end_by)
        total += max(0.0, late)
    return total


# --- R3/R4: the float unit on the KR 10's load row (run 332's reading of KUKA's diagram) -------
HEAD_KG, HEAD_LZ = 8.0, 0.102  # K's rivet head and its centre along the flange axis (332)
# KR 10 R1100-2 payload diagram (KUKA data sheet, read by 332): curve kg -> Lz on the axis, m
KR10_CURVES = ((8.0, 0.155), (9.0, 0.133), (10.0, 0.111), (10.5, 0.074))
FLOATS = (
    # name, float +/- mm, kg, height m, rated load, source
    (
        "SCHUNK AGE-F-XY-040-1",
        2.0,
        0.23,
        0.032,
        "4.0 kg vertical (recommended)",
        "https://schunk.com/us/en/p/000000000000324920",
    ),
    (
        "SCHUNK AGE-F-XY-063-1",
        4.0,
        0.78,
        0.047,
        "12.5 kg vertical (recommended)",
        "https://schunk.com/us/en/p/000000000000324940",
    ),
    (
        "ATI L1-063 lateral compliance compensator",
        1.5,
        0.9,
        0.0558,
        "30 kg vertical re-centre",
        "https://www.ati-ia.com/Library/documents/L1-063%20LCC_Lateral_Compliance_Compensator_Flyer.pdf",
    ),
)


def load_row(kg, lz):
    """The 332 rule: a curve of at least this mass whose reach on the axis holds Lz."""
    for m, reach in KR10_CURVES:
        if m >= kg - 1e-9:
            return lz <= reach + 1e-9, m, reach
    return False, None, None


def with_float(fl):
    _, _, kg, h, _, _ = fl
    m = HEAD_KG + kg
    lz = (HEAD_KG * (HEAD_LZ + h) + kg * h / 2.0) / m
    return m, lz


# --- the README ---------------------------------------------------------------------------------
def mm(x):
    return "%.2f" % (x * 1e3)


def mix(layout, pad, which, est):
    tot, mods, add = 0.0, 0, 0.0
    for name in (layout, layout + "_m8"):
        s = study(name, pad)
        tot += s["d"]["end"]
        mods += s["d"]["modules"]
        add += stop_estimate(s, which) if est else rule_seconds(s, which)
    return tot / mods, (tot + add) / mods, add


def readme():
    K, L = "rover_cell_line_k", "rover_cell_line_l"
    over = lambda r: r["over"] > 0
    S = {(n, p): study(n, p) for n in (K, K + "_m8", L, L + "_m8") for p in PADS}
    k100 = S[(K, PAD)]
    out = []
    w = out.append
    sk = {side: b["skid"] for side, b in k100["big"].items()}
    hole_z = [r["p"][2] for r in k100["ins"] if r["cls"] == "rivet"]
    z_hole = max(hole_z)

    def ins(n, p, cls="rivet"):
        return [r for r in S[(n, p)]["ins"] if r["cls"] == cls]

    # discrepancy (used in the headline)
    c_roll = 1.0 / sk["a"].k_roll
    dmax_r = dmax_p = 0.0
    for side, b in k100["big"].items():
        for r in k100["ins"]:
            if r["cls"] != "rivet" or r["side"] != side:
                continue
            ts = [m[0] for m in b["mom"]]
            i0 = bisect.bisect_left(ts, r["t0"])
            i1 = bisect.bisect_right(ts, r["t1"])
            win = b["mom"][max(0, i0 - 1) : i1 + 1]
            m0r, m0p = win[0][3], win[0][4]
            dmax_r = max(dmax_r, max(abs(m[3] - m0r) for m in win))
            dmax_p = max(dmax_p, max(abs(m[4] - m0p) for m in win))
    swing = max(
        max(m[3] for m in b["mom"]) - min(m[3] for m in b["mom"]) for b in k100["big"].values()
    )
    DM = {"r": dmax_r, "p": dmax_p, "swing": swing}
    # headline figures
    mixes = {(n, p, e): mix(n, p, over, e) for n in (K, L) for p in PADS for e in (False, True)}
    errmax = {
        (n, p): max(max(r["err"] for r in ins(n, p)), max(r["err"] for r in ins(n + "_m8", p)))
        for n in (K, L)
        for p in PADS
    }
    novr = {
        n: (sum(over(r) for r in ins(n, PAD)), len(ins(n, PAD)))
        for n in (K, K + "_m8", L, L + "_m8")
    }
    still_max = max(r["err"] for n in (K, K + "_m8") for r in ins(n, PAD) if not over(r))
    fl = FLOATS[1]
    fm, flz = with_float(fl)
    ok, cm, creach = load_row(fm, flz)

    w("# Can a rivet arm insert while the KR 210 on its skid moves? (task 349)")
    w("")
    w(
        "A study for the line run that follows: it changes no row, plan or layout. Run 344 found that a KR 210"
    )
    w(
        "moving on its skid rocks the whole skid on the gravel pad and every small arm on it with it, and"
    )
    w(
        "that no steel fixes it (`docs/rover-cell-skids/`). Here the rocking is taken from K's committed plans"
    )
    w("(and L's, run 331's branch) by inverse dynamics, and every insertion is checked against it.")
    w(
        "**Basis**: *published* (a maker's figure, linked), *derived* (computed here from published or"
    )
    w("committed inputs), *ours* (an estimate with its reasoning).")
    w("")
    w("## Headline")
    w("")
    w(
        "- **Yes, it matters, and only while the KR 210 moves.** In K's plans %d of %d rivet insertions (9-module"
        % novr[K]
    )
    w(
        "  bays; %d of %d at 8) overlap their skid's KR 210 moving: the finish rivets set while it fetches the next"
        % novr[K + "_m8"]
    )
    w(
        "  module, and the tacks of the module place held by the other skid's KR 210. During those the rivet tool"
    )
    w(
        "  moves against its hole by up to **%s / %s / %s mm at 50 / 100 / 200 MN/m³** against ±0.20 mm of slot"
        % (mm(errmax[(K, 50e6)]), mm(errmax[(K, 100e6)]), mm(errmax[(K, 200e6)]))
    )
    w(
        "  play (and 0.05 mm, 344's share for the base). Insertions with the KR 210 still move ≤ %s mm (100 MN/m³)."
        % mm(still_max)
    )
    w(
        "- **The skid rocks at %.1f Hz (roll) and %.1f Hz (pitch)** at 100 MN/m³ (derived; mass from rows.csv, height of"
        % sk["a"].freq()
    )
    w(
        "  its centre ours), five times or more above the plans' fastest ramps (0.3 s to full speed): it follows the"
    )
    w(
        "  moment quasi-statically, and after the KR 210 stops it settles within 0.05 mm at the hole in **%.2f s** at most (ζ %.2f, ours)."
        % (max(S[(K, PAD)]["settle"].values()), ZETA)
    )
    w(
        "- **344's two figures:** what moves a tool is the *change* of the moment between the camera's look and the"
    )
    w(
        "  insertion, which the plans' inverse dynamics give: up to %.1f kN m about the roll axis inside one insertion,"
        % (DM["r"] / 1e3)
    )
    w(
        "  between 344's changing moment (10.96, which leaves out the static part's swing as the load is carried)"
    )
    w(
        "  and its full moment (28.0, a bound only for a tool that never looks again; the plans' whole swing is %.1f)."
        % (DM["swing"] / 1e3)
    )
    a, b_, add = mixes[(K, PAD, False)]
    a2, b2, add2 = mixes[(K, PAD, True)]
    w(
        '- **A "no insert while its KR 210 moves or settles" rule** costs K at most **+%.2f s a module** (%.2f -> %.2f,'
        % (b_ - a, a, b_)
    )
    w(
        "  the timeline's upper bound at 100 MN/m³; %.2f at 50, %.2f at 200) and about +%.2f (-> %.2f) if only the rivet"
        % (mixes[(K, 50e6, False)][1], mixes[(K, 200e6, False)][1], b2 - a2, b2)
    )
    w(
        "  arms wait. The bound crosses the 18.0 s gate; on L (%.2f s planned) even the estimate does (%.2f)."
        % (mixes[(L, PAD, True)][0], mixes[(L, PAD, True)][1])
    )
    w(
        "- **Recommended remedy: a compliant (XY float) mount on each rivet head**, e.g. SCHUNK AGE-F-XY-063-1"
    )
    w(
        "  (±%.0f mm, %.2f kg, published): **0 s a module, +%.2f kg in transit** (four heads), on K and on L alike."
        % (fl[1], fl[2], 4 * fl[2])
    )
    w(
        "  On the KR 10 R1100-2 (run 332) stacked under the 8 kg head it %s KUKA's diagram as 332 reads it"
        % ("passes" if ok else "fails")
    )
    w(
        "  (%.2f kg at Lz %.0f mm against the %.0f kg curve's %.0f mm): the line run must fold the float into the"
        % (fm, flz * 1e3, cm, creach * 1e3)
    )
    w(
        "  head's own 1 kg mount and prove it in KUKA.Load, or carry the head on 332's UR10e (+0.20 s a module by"
    )
    w("  332's plans); keeping the KR 20 costs the ~1.1 t the KR 10 saves.")
    w("")
    w("## Run it")
    w("")
    w(
        "    python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --check   # fails if this README differs"
    )
    w(
        "    python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --list rover_cell_line_k [--pad 50]"
    )
    w("    # the data (inverse dynamics along the committed plans; on 331's branch for L):")
    w(
        "    bazel build --config=agent --nocheck_visibility //layout:torque_steps //docs/rover-cell-rivet-crosstalk:base_wrench"
    )
    w(
        "    cd bazel-bin/layout/torque_steps.runfiles/_main && LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans \\"
    )
    w(
        "      MODELS_DIR=models VERSIONS_JSON=rover_cell/versions.json UR10E_XML=$(find -L . -name ur10e.xml) \\"
    )
    w(
        "      ../../../docs/rover-cell-rivet-crosstalk/base_wrench rover_cell_line_k | gzip -9 -n > wrench_rover_cell_line_k.csv.gz"
    )
    w("")
    w(
        "`--check` takes about 10 s. `base_wrench` (C++, manual) runs the torque gate's model (`ArmDynamics`:"
    )
    w(
        "arm links, tool, held module; `layout/layout_torque.h`) along every segment of each KR 210 every 10 ms,"
    )
    w(
        "as the gate reads the plan (`ConfigAt`, 1 ms central differences), and writes what the moving arm puts on"
    )
    w(
        "its base (`mj_rnePostConstraint`'s `cfrc_int` of link 1, gravity included), each small arm's tool point"
    )
    w("at each approach and work, and the plan's steps and events (`data/`, 11 s a plan).")
    w("")

    # R1
    w("## R1: the tool's motion against its hole")
    w("")
    w(
        "**Model.** Each skid is 344's (runners W14x26 at −%.2f / +%.2f m, shimmed full length, pad modulus ours)"
        % (R_IN, R_OUT)
    )
    w(
        "rocking as a rigid body on the pad: about its long axis (roll, at the runners' mid-line, pad level) and"
    )
    w(
        "across (pitch, mid-length): k = 2 K b L (d/2)² and 2 K b L³/12. The KR 210's moment about each axis is"
    )
    w(
        "its base moment plus its base force times the lever to the axis. J = m (W²/12 + h²) and m (L²/12 + h²),"
    )
    w(
        "m the platform's mass in transit (rows.csv: a %.0f, b %.0f kg), h %.1f m (ours). Damping ζ %.2f (ours)."
        % (sk["a"].mass, sk["b"].mass, H_CG, ZETA)
    )
    w(
        "The response is solved exactly for the moment taken linear between samples. A tool on the skid moves"
    )
    w(
        "horizontally by roll x and pitch x its height above the pad (the hole at z %.3f m; 344 used the arm's"
        % z_hole
    )
    w(
        "reach, 1.813 m); the hole is on the tube, carried by the rover in the lane, so it does not move with"
    )
    w("the skid. The cell's camera looks at rest at the start of each approach leg (the layout's")
    w(
        "`approach_legs`), so the error of an insertion is the largest horizontal change of the tool's"
    )
    w(
        "position from that look to the leg's end (the rivet body rising 140 mm into its slot, %.2f s)."
        % next(r["t1"] - r["t0"] for r in k100["ins"] if r["cls"] == "rivet")
    )
    w("")
    w("<!-- skid -->")
    w(
        "| Skid (K) | KR 210 | roll / pitch Hz at 50, 100, 200 MN/m³ | settles to 0.05 mm at the hole, s (50 / 100 / 200) | planned moment at pad level, kN m: roll min..max, pitch min..max |"
    )
    w("|---|---|---|---|---|")
    for side in ("a", "b"):
        fr = " ; ".join("%.1f / %.1f" % S[(K, p)]["big"][side]["skid"].freq() for p in PADS)
        st = " / ".join("%.2f" % S[(K, p)]["settle"][side] for p in PADS)
        mo = k100["big"][side]["mom"]
        w(
            "| %s | %s | %s | %s | %.1f..%.1f, %.1f..%.1f |"
            % (
                side,
                k100["big"][side]["arm"],
                fr,
                st,
                min(m[3] for m in mo) / 1e3,
                max(m[3] for m in mo) / 1e3,
                min(m[4] for m in mo) / 1e3,
                max(m[4] for m in mo) / 1e3,
            )
        )
    w("")
    w(
        "**344's changing against full moment, at 100 MN/m³, roll, the hole %.3f m above the pad:**"
        % z_hole
    )
    w("")
    w("<!-- moment -->")
    w("| Moment | kN m | skid roll mrad | at the hole mm | what it stands for |")
    w("|---|---|---|---|---|")
    for what, m in (
        ("344 R1: KUKA normal less static (R3300-2 K, 210 kg)", 10.96e3),
        ("344 cross-talk table: KUKA normal, full", 28.0e3),
        ("K's plans: largest roll change inside one insertion (look to end)", dmax_r),
        ("K's plans: the KR 210's whole roll swing over the plan", swing),
    ):
        w(
            "| %s | %.2f | %.3f | %s | %s |"
            % (
                what,
                m / 1e3,
                m * c_roll * 1e3,
                mm(m * c_roll * z_hole),
                "the change during a stop"
                if "R1" in what
                else "a tool that never looks again"
                if "full" in what
                else "what an insertion sees"
                if "inside" in what
                else "a tool taught once, KR 210 anywhere",
            )
        )
    w("")
    w(
        "Pitch adds to it: K's largest pitch change inside one insertion is %.2f kN m (%s mm at the hole; pitch is"
        % (dmax_p / 1e3, mm(dmax_p / sk["a"].k_pitch * z_hole))
    )
    w(
        "%.1f times stiffer). **Reading, which is right:** neither as 344 used them. What moves a tool is the change"
        % (sk["a"].k_pitch / sk["a"].k_roll)
    )
    w(
        "of the moment between the look and the act. 344's R1 rule (normal less static) is a change, but it takes"
    )
    w(
        "the static part as constant, and it is not while the KR 210 moves: its 1,077 kg and its load swing across"
    )
    w(
        "the skid, so a change inside one 0.3 s insertion reaches %.0f %% of 10.96. The full normal moment (28.0) is"
        % (100 * dmax_r / 10.96e3)
    )
    w(
        "the right bound only for a tool taught once and never re-sensed, which then sees the whole swing (%.1f"
        % (swing / 1e3)
    )
    w(
        "in the plans). K's layout looks at the start of every approach, so the plans' own changes govern: the"
    )
    w(
        "per-insertion errors below, not either table of 344. The plans' figures are an R2700-2 with a 68 kg load,"
    )
    w(
        "not KUKA's R3300-2 K with 210 kg, so they sit under KUKA's normal envelope (28.0), which stays the bound."
    )
    w("")
    # per rivet arm (AC2)
    w("## R2: K's insertions against its KR 210s")
    w("")
    w(
        "An insertion overlaps when its approach leg meets its own skid's KR 210 moving (a move, approach or"
    )
    w(
        "retreat) or settling after it. Per rivet arm, 9-module plan (`rover_cell_line_k`; `--list` prints every"
    )
    w(
        "insertion of either plan); stop = the tube's stage; error = the tool against its hole, mm, at 50 / 100 /"
    )
    w(
        "200 MN/m³, worst of the arm's overlapping insertions; s = what the rule delays that arm's insertions, summed."
    )
    w("")
    w("<!-- arms -->")
    w(
        "| Rivet arm (skid, its KR 210) | insertions | overlapping: bay.stop seconds | error mm 50 / 100 / 200 | error mm when not overlapping (100) | rule s (100) |"
    )
    w("|---|---|---|---|---|---|")
    for arm in ("rivet_arm_0a", "rivet_arm_1a", "rivet_arm_0b", "rivet_arm_1b"):
        rs = {p: [r for r in ins(K, p) if r["arm"] == arm] for p in PADS}
        ov = [r for r in rs[PAD] if over(r)]
        lst = ", ".join("%d.%d %.2f" % (r["bay"], r["stage"], r["over"]) for r in ov) or "none"
        errs = " / ".join(mm(max([r["err"] for r in rs[p] if over(r)] or [0.0])) for p in PADS)
        quiet = mm(max([r["err"] for r in rs[PAD] if not over(r)] or [0.0]))
        side = rs[PAD][0]["side"]
        bb = k100["big"][side]
        secs = sum(delay_of(r, bb["moving"], k100["settle"][side]) for r in ov)
        w(
            "| %s (%s, %s) | %d | %d: %s | %s | %s | %.2f |"
            % (arm, side, bb["arm"], len(rs[PAD]), len(ov), lst, errs, quiet, secs)
        )
    w("")
    w(
        "**The rule's seconds.** Each overlapping insertion waits until its KR 210 has stopped and settled"
    )
    w(
        "(re-tested at its new time); the plan is not re-made. *Bound*: the sum of every wait, each lengthening"
    )
    w(
        "the whole timeline (no wait can add more than itself). *Estimate*: only the rivet arms wait, the KR 210s"
    )
    w(
        "keep their times; per stop each rivet arm's waits add along its own insertions, and the stop lengthens by"
    )
    w(
        "what its latest rivet arm then ends past the bay's next transfer. s a module = (three bays of 9 + three"
    )
    w("of 8, end to end) / 51, as the scorecard's mix.")
    w("")
    w("<!-- rule -->")
    w(
        "| Layout | pad MN/m³ | overlapping (9 / 8) | added s, bound (9 + 8) | added s, estimate | s a module: planned -> bound / estimate | gate 18.0 |"
    )
    w("|---|---|---|---|---|---|---|")
    for n in (K, L):
        for p in PADS:
            a, bnd, addb = mixes[(n, p, False)]
            _, est, adde = mixes[(n, p, True)]
            o9 = sum(over(r) for r in ins(n, p))
            o8 = sum(over(r) for r in ins(n + "_m8", p))
            w(
                "| %s | %.0f | %d / %d | %.1f | %.1f | %.2f -> %.2f / %.2f | %s |"
                % (
                    n.replace("rover_cell_", ""),
                    p / 1e6,
                    o9,
                    o8,
                    addb,
                    adde,
                    a,
                    bnd,
                    est,
                    "bound and estimate pass"
                    if bnd < 18.0
                    else ("estimate passes, bound fails" if est < 18.0 else "fails"),
                )
            )
    w("")
    # R3
    w("## R3: what an insertion tolerates and what widens it")
    w("")
    w(
        "- **The slot** (parts.md, 287, published/derived): the rivet body ≤ 6.60 mm (Howmet ABP-4U8) through the"
    )
    w(
        "  frame's 10 x 7 slot and the rail's 7.0 x 9.0 slot laid across each other: 7.0 mm both ways, ±0.20 mm"
    )
    w(
        "  when centred, less by however far the two slots sit apart. The skid's roll moves the tool across the"
    )
    w("  tube and its pitch along it, so both 7.0 mm widths bind; neither direction is spared.")
    w(
        "- **The nose and the rivet:** Gesipa publishes no nose lead-in or float for the GAV HF (its page names a"
    )
    w(
        "  sprung pressure-booster suspension, not a float); Howmet publishes no chamfer on the ABP's blind end."
    )
    w("  So no lead-in is claimed: today the insertion tolerates ±0.20 mm and no more.")
    w(
        "- **Practice** (published, patents): robot blind-rivet heads carry a compensating unit that lets the setter"
    )
    w(
        "  move against the robot hand so the hole's edge pulls the fastener into line (US 7,685,700), or a sprung,"
    )
    w(
        "  ball-jointed self-centring nose (US 11,738,384); a hole-finding sensor is the alternative."
    )
    w("- **Float units (published):**")
    w("")
    w("<!-- floats -->")
    w(
        "| Unit | float XY | mass kg | height mm | rated | KR 10 load row with the 8 kg head (332's curves) | source |"
    )
    w("|---|---|---|---|---|---|---|")
    for f in FLOATS:
        m, lz = with_float(f)
        okf, c_, r_ = load_row(m, lz)
        w(
            "| %s | ±%.1f mm | %.2f | %.1f | %s | %.2f kg at Lz %.0f mm: %s | [link](%s) |"
            % (
                f[0],
                f[1],
                f[2],
                f[3] * 1e3,
                f[4],
                m,
                lz * 1e3,
                ("passes (%.0f kg curve, %.0f mm)" % (c_, r_ * 1e3))
                if okf
                else (
                    "fails (%.0f kg curve ends at %.0f mm)" % (c_, r_ * 1e3)
                    if c_
                    else "fails (over 10.5 kg)"
                ),
                f[5],
            )
        )
    w("")
    w(
        "A float needs to take the worst error, %s mm at 50 MN/m³, with the rest of the ±0.20 budget: ≥ ±1 mm with"
        % mm(errmax[(K, 50e6)])
    )
    w(
        "re-centring, which the AGE-F-XY-063-1 (±4) and the ATI L1-063 (±1.5) give. The AGE-F-XY-040-1 is light"
    )
    w(
        "enough for the diagram but rated for half the head. Stacked between flange and head, each of the two"
    )
    w(
        "rated units moves the head's centre past the 9 kg curve's 133 mm. The head's 8 kg already holds a 1 kg"
    )
    w(
        "mount (304's envelope): a float that replaces it keeps Lz near 102 mm and the load near 8 kg (ours, to be"
    )
    w(
        "proven in KUKA.Load, which KUKA requires for any load case anyway). If it cannot, the KR 10 is lost: the"
    )
    w(
        "UR10e (332: 12.5 kg, 10 kg to 150 mm) carries it at 332's +0.20 s a module, the KR 20 at ~+1.1 t."
    )
    w("")
    # R4
    w("## R4: the remedy")
    w("")
    w("<!-- remedy -->")
    w("| Remedy | s a module (K) | kg in transit (K) | holds for L | verdict |")
    w("|---|---|---|---|---|")
    w(
        "| none | 0 | 0 | no | %d of %d insertions see up to %s mm against ±0.20 |"
        % (novr[K][0], novr[K][1], mm(errmax[(K, PAD)]))
    )
    w(
        "| timing rule | +%.2f (bound) / +%.2f (estimate) | 0 | no: L %.2f -> %.2f / %.2f | the bound crosses 18.0 at 100 MN/m³ |"
        % (
            mixes[(K, PAD, False)][1] - mixes[(K, PAD, False)][0],
            mixes[(K, PAD, True)][1] - mixes[(K, PAD, True)][0],
            mixes[(L, PAD, False)][0],
            mixes[(L, PAD, False)][1],
            mixes[(L, PAD, True)][1],
        )
    )
    w(
        "| **XY float on each rivet head (AGE-F-XY-063-1)** | **0** | **+%.2f** (4 x %.2f) | yes, same heads | **recommended**: needs its mount folded into the head's (KR 10) |"
        % (4 * fl[2], fl[2])
    )
    w(
        "| sensing at the insert | 0 if it tracks within the 0.3 s leg | camera exists; tracking sensor unsourced | yes | no product found that tracks a hole at 12 ms |"
    )
    w("")
    w(
        "On **L** (one KR 210 with the two-module gripper on skid a, run 331's branch d55a3e3, not on main) only"
    )
    w(
        "skid a's rivet arms see it: %d of %d insertions overlap (9-module bays), up to %s / %s / %s mm at 50 / 100 /"
        % (
            novr[L][0],
            novr[L][1],
            mm(errmax[(L, 50e6)]),
            mm(errmax[(L, 100e6)]),
            mm(errmax[(L, 200e6)]),
        )
    )
    w(
        "200 MN/m³; the heavier gripper swings more and its moves are longer, so the rule costs more there and the float"
    )
    w(
        "holds the same. L's masses for J are 326's C6 (a %.0f, b %.0f kg; L has no rows)."
        % (LAYOUTS[L]["mass"]["a"], LAYOUTS[L]["mass"]["b"])
    )
    w("")
    # R5
    w("## R5: rail and nut arms")
    w("")
    for cls in ("rail", "nut"):
        rr = {p: ins(K, p, cls) + ins(K + "_m8", p, cls) for p in PADS}
        o = sum(over(r) for r in rr[PAD])
        w(
            "- **%s arms** (%s): %d of %d insertions overlap; error up to %s / %s / %s mm at 50 / 100 / 200 MN/m³ against a share of %s mm: %s."
            % (
                cls,
                TOL_WHAT[cls],
                o,
                len(rr[PAD]),
                mm(max(r["err"] for r in rr[50e6])),
                mm(max(r["err"] for r in rr[100e6])),
                mm(max(r["err"] for r in rr[200e6])),
                mm(TOL[cls] * SHARE),
                (
                    "inside the tolerance at every modulus"
                    + (
                        ""
                        if max(r["err"] for r in rr[50e6]) <= TOL[cls] * SHARE
                        else ", over the share at 50 MN/m³"
                    )
                )
                if max(r["err"] for r in rr[50e6]) < TOL[cls]
                else "over the tolerance",
            )
        )
    w("")
    # sensitivity
    w("## Sensitivity (K, 100 MN/m³)")
    w("")
    w("<!-- sens -->")
    w("| Case | settle s (a / b) | worst error mm | rule bound s (9-module plan) |")
    w("|---|---|---|---|")
    for lab, z, jf in (
        ("as above", ZETA, 1.0),
        ("ζ 0.02", 0.02, 1.0),
        ("ζ 0.10", 0.10, 1.0),
        ("J x 0.5", ZETA, 0.5),
        ("J x 2", ZETA, 2.0),
    ):
        s_ = study(K, PAD, z, jf)
        rv = [r for r in s_["ins"] if r["cls"] == "rivet"]
        w(
            "| %s | %.2f / %.2f | %s | %.1f |"
            % (
                lab,
                s_["settle"]["a"],
                s_["settle"]["b"],
                mm(max(r["err"] for r in rv)),
                rule_seconds(s_, over),
            )
        )
    w("")
    w("## Readings and assumptions")
    w("")
    w(
        "- The insertion is the approach leg (the camera's look at rest at its start, the body in its slot at its"
    )
    w("  end): the set itself (3 s) holds the rivet in its hole and is not counted.")
    w(
        "- Each skid rocks alone: the pad under one skid is not loaded by the other, and the rover holding the"
    )
    w(
        "  tube stands on its own ground. A skid does not slide (344: Fh normal 8.2 kN against ~35 kN of friction)."
    )
    w(
        "- The vertical part of the rocking (along the rivet's axis) is left out: it changes how far the nose"
    )
    w("  rises, not whether it enters.")
    w(
        "- K's pad, runners and their offsets are 344's; L is taken on the same skid design. The KR 210 base"
    )
    w(
        "  wrench is the torque gate's model (KUKA's links via kroshu's URDF, the 36 kg gripper and 32.4 kg module ours)."
    )
    w(
        "- What settles it: the pad plate load test (344), a timed insertion on a coupon with the float, and KUKA.Load."
    )
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--list", default=None)
    ap.add_argument("--pad", type=float, default=100.0)
    a = ap.parse_args()
    if a.list:
        s = study(a.list, a.pad * 1e6)
        for r in sorted(s["ins"], key=lambda r: r["t0"]):
            b = s["big"].get(r["side"])
            dl = delay_of(r, b["moving"], s["settle"][r["side"]]) if b and r["over"] > 0 else 0.0
            print(
                "%-13s step %3d bay %d stop %d  t %8.2f-%8.2f  overlap %.2f s  error %s mm  wait %.2f s"
                % (
                    r["arm"],
                    r["step"],
                    r["bay"],
                    r["stage"],
                    r["t0"],
                    r["t1"],
                    r["over"],
                    mm(r["err"]),
                    dl,
                )
            )
        return 0
    text = readme()
    path = os.path.join(HERE, "README.md")
    if a.write:
        open(path, "w").write(text)
        return 0
    if a.check:
        old = open(path).read() if os.path.exists(path) else ""
        if old != text:
            import difflib

            sys.stdout.writelines(
                difflib.unified_diff(
                    old.splitlines(True), text.splitlines(True), "README.md", "computed"
                )
            )
            print("README.md differs from what the model gives")
            return 1
        print("README.md matches")
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
