#!/usr/bin/env python3
"""Time-optimal timing of planned move paths under joint torque and speed limits (task 241).

    python3 -B topp.py DUMP.json --limit 0.88 --profiles OUT.txt [--json OUT.json]

DUMP.json is `topp_probe dump`'s: per move, the planned path in rest-to-rest
pieces on a grid of arc length s, with q'(s) and the inverse dynamics split as
tau = A s.. + B s.^2 + D s. + C per axis (six joints and the track). The
re-timing is TOPP-RA (Pham & Pham 2018): on each piece's grid, x = s.^2 and
u = s.., x_{i+1} = x_i + 2 ds u_i; a backward pass gives each grid point's
controllable set of x (a two-variable linear programme per point, solved here
by enumerating vertices), a forward pass takes the largest u that stays in it,
from rest to rest. Constraints at every grid point:
  |tau_j| <= limit * forcerange_j * gear_j    (j = joints 1-6 and the track)
  |q'_j| s. <= catalogue speed_j              (x <= (speed_j / |q'_j|)^2)
The damping term D s. is not linear in x: it is fixed from the previous pass's
profile and the passes repeated (five; it moves the total by under 0.1 %).
The profile's own torque is checked exactly by `topp_probe check`, every 1 ms.

Prints per move: planned s (without the 0.3 s settle), the joint-speed floor
of the polyline (each waypoint leg at its slowest joint's top speed, run 237's
reader), the speed floor on the planned path itself, the TOPP time, and what
binds it: the constraint at its limit (>= 0.995) for the largest share of the
move's time, "jN torque", "track force" or "jN speed".
"""

import argparse
import json
import subprocess
import sys

import numpy as np

AXES = ["j1", "j2", "j3", "j4", "j5", "j6", "track"]


def lp_range(G, h):
    """Min and max of x over {(u, x): G @ (u, x) <= h}, by vertices; None if empty."""
    n = len(h)
    i, j = np.triu_indices(n, 1)
    a, b, c, d = G[i, 0], G[i, 1], G[j, 0], G[j, 1]
    det = a * d - b * c
    ok = np.abs(det) > 1e-12
    i, j, a, b, c, d, det = i[ok], j[ok], a[ok], b[ok], c[ok], d[ok], det[ok]
    u = (h[i] * d - b * h[j]) / det
    x = (a * h[j] - c * h[i]) / det
    viol = G[:, 0][None, :] * u[:, None] + G[:, 1][None, :] * x[:, None] - h[None, :]
    tol = 1e-9 * (1 + np.abs(h))[None, :]
    feas = np.all(viol <= tol, axis=1)
    if not feas.any():
        return None
    return x[feas].min(), x[feas].max()


def topp_piece(rows, lim_abs, vel, limit, damp_x=None):
    """x on the piece's grid, rest to rest; damp_x: x of the previous pass for the damping term."""
    s = np.array([r["s"] for r in rows])
    A = np.array([r["A"] for r in rows])
    B = np.array([r["B"] for r in rows])
    D = np.array([r["D"] for r in rows])
    C = np.array([r["C"] for r in rows])
    dq = np.abs(np.array([r["dq"] for r in rows]))
    n = len(s) - 1
    ds = np.diff(s)
    hi = limit * lim_abs
    with np.errstate(divide="ignore"):
        xv = np.min(np.where(dq > 1e-12, (vel / np.maximum(dq, 1e-12)) ** 2, np.inf), axis=1)
    xv = np.minimum(xv, 1e6)
    damp = np.zeros_like(C) if damp_x is None else D * np.sqrt(np.maximum(damp_x, 0))[:, None]
    Ceff = C + damp
    U = 1e7

    def stage(i):
        # G (u, x) <= h for point i: torque both sides, 0 <= x <= xv, |u| <= U.
        G = np.vstack([np.stack([A[i], B[i]], 1), -np.stack([A[i], B[i]], 1),
                       [[0, 1], [0, -1], [1, 0], [-1, 0]]])
        h = np.concatenate([hi - Ceff[i], hi + Ceff[i], [xv[i], 0, U, U]])
        return G, h

    K = [None] * (n + 1)
    K[n] = (0.0, 0.0)
    for i in range(n - 1, -1, -1):
        G, h = stage(i)
        lo, up = K[i + 1]
        G2 = np.vstack([G, [[2 * ds[i], 1], [-2 * ds[i], -1]]])
        h2 = np.concatenate([h, [up, -lo]])
        r = lp_range(G2, h2)
        if r is None:
            raise RuntimeError("no controllable set at grid point %d of %d" % (i, n))
        K[i] = (max(0.0, r[0]), max(0.0, r[1]))
    if K[0][0] > 1e-9:
        raise RuntimeError("cannot start from rest")
    x = np.zeros(n + 1)
    for i in range(n):
        lo_u, up_u = -U, U
        for j in range(7):
            a = A[i, j]
            rest = B[i, j] * x[i] + Ceff[i, j]
            if abs(a) < 1e-12:
                continue
            b1, b2 = (-hi[j] - rest) / a, (hi[j] - rest) / a
            lo_u, up_u = max(lo_u, min(b1, b2)), min(up_u, max(b1, b2))
        lo_k, up_k = K[i + 1]
        up_u = min(up_u, (up_k - x[i]) / (2 * ds[i]))
        lo_u = max(lo_u, (lo_k - x[i]) / (2 * ds[i]))
        u = up_u if up_u >= lo_u else lo_u  # round-off: stay controllable
        x[i + 1] = min(max(0.0, x[i] + 2 * ds[i] * u), xv[i + 1])
    x[n] = 0.0
    return s, x


def duration(s, x):
    v = np.sqrt(np.maximum(x, 0))
    return float(np.sum(2 * np.diff(s) / np.maximum(v[1:] + v[:-1], 1e-12)))


def binding(rows, s, x, lim_abs, vel, limit):
    """Seconds each constraint is at its limit (>= 0.995), by name."""
    A = np.array([r["A"] for r in rows])
    B = np.array([r["B"] for r in rows])
    D = np.array([r["D"] for r in rows])
    C = np.array([r["C"] for r in rows])
    dq = np.abs(np.array([r["dq"] for r in rows]))
    ds = np.diff(s)
    u = np.append(np.diff(x) / (2 * ds), 0.0)
    sd = np.sqrt(np.maximum(x, 0))
    tau = A * u[:, None] + B * x[:, None] + D * sd[:, None] + C
    tr = np.abs(tau) / (limit * lim_abs)
    vr = dq * sd[:, None] / vel
    dt = np.append(2 * ds / np.maximum(sd[1:] + sd[:-1], 1e-12), 0.0)
    out = {}
    for i in range(len(s)):
        jt, jv = int(np.argmax(tr[i])), int(np.argmax(vr[i]))
        if max(tr[i, jt], vr[i, jv]) < 0.995:
            continue
        if tr[i, jt] >= vr[i, jv]:
            name = "track force" if jt == 6 else AXES[jt] + " torque"
        else:
            name = AXES[jv] + " speed"
        out[name] = out.get(name, 0.0) + dt[i]
    return out


def path_speed_floor(rows, s, vel):
    dq = np.abs(np.array([r["dq"] for r in rows]))
    rate = np.max(dq / vel, axis=1)  # s per unit s at top speed
    return float(np.sum(np.diff(s) * 0.5 * (rate[1:] + rate[:-1])))


def solve(d, limits, passes, only=None, prev=None):
    """TOPP of every move (or those in `only`, the others from `prev`) at its own torque
    limit; (rows of the table, profile lines by move)."""
    lim_abs, vel = np.array(d["limit"]), np.array(d["velocity"])
    out, prof = [], []
    for m, mv in enumerate(d["moves"]):
        if only is not None and m not in only:
            out.append(prev[0][m])
            prof.append(prev[1][m])
            continue
        lines = []
        t, bind, pfl = 0.0, {}, 0.0
        for k, pc in enumerate(mv["pieces"]):
            rows = pc["rows"]
            x = None
            for _ in range(passes):
                s, x = topp_piece(rows, lim_abs, vel, limits[m], x)
            t += duration(s, x)
            pfl += path_speed_floor(rows, s, vel)
            for key, v in binding(rows, s, x, lim_abs, vel, limits[m]).items():
                bind[key] = bind.get(key, 0.0) + v
            lines.append("move %d piece %d" % (m, k))
            lines.extend("%.9g %.9g" % (a, b) for a, b in zip(s, x))
        top = sorted(bind.items(), key=lambda kv: -kv[1])
        btxt = ", ".join("%s %.0f%%" % (kk, 100 * v / t) for kk, v in top[:2]) or "-"
        out.append({"move": m, "step": mv["step"], "held": mv["held"], "scale": mv["scale"],
                    "planned_s": mv["planned_s"], "span_s": mv["span_s"], "floor_s": mv["floor_s"],
                    "path_floor_s": pfl, "topp_s": t, "solve_limit": limits[m],
                    "binding": top[0][0] if top else "-", "binding_text": btxt})
        prof.append("\n".join(lines))
    return out, prof


def check(probe, name, arm, bay, profiles):
    """topp_probe check: {move: (exact peak |tau|/limit, axis, peak speed ratio)}."""
    r = subprocess.run([probe, "check", name, arm, str(bay), profiles], check=True,
                       stdout=subprocess.PIPE, text=True).stdout
    peaks = {}
    for line in r.splitlines()[1:]:
        f = line.split()
        peaks[int(f[0])] = (float(f[13]), f[14], float(f[16]))
    return peaks


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dump")
    ap.add_argument("--limit", type=float, default=0.88)
    ap.add_argument("--passes", type=int, default=5)
    ap.add_argument("--profiles", required=True)
    ap.add_argument("--json")
    ap.add_argument("--probe", help="topp_probe, run from its runfiles directory: then each move "
                    "whose exact peak exceeds the limit is solved again at limit x limit / peak "
                    "(at most --rounds times), so that the profile holds the limit exactly")
    ap.add_argument("--name")
    ap.add_argument("--rounds", type=int, default=4)
    o = ap.parse_args()
    d = json.load(open(o.dump))
    limits = [o.limit] * len(d["moves"])
    out, prof = solve(d, limits, o.passes)
    first = sum(r["topp_s"] for r in out)
    peaks = {}
    for _ in range(o.rounds if o.probe else 0):
        with open(o.profiles, "w") as f:
            f.write("\n".join(prof) + "\n")
        peaks = check(o.probe, o.name, d["arm"], d["bay"], o.profiles)
        over = [m for m, p in peaks.items() if p[0] > o.limit + 1e-3]
        if not over:
            break
        for m in over:
            limits[m] *= o.limit / peaks[m][0]
        out, prof = solve(d, limits, o.passes, set(over), (out, prof))
    if o.probe:
        with open(o.profiles, "w") as f:
            f.write("\n".join(prof) + "\n")
        peaks = check(o.probe, o.name, d["arm"], d["bay"], o.profiles)
    print("%s bay %d, torque <= %.2f of each motor's limit" % (d["arm"], d["bay"], o.limit))
    print("%4s %4s %-7s %6s %9s %8s %8s %8s %7s %6s %6s  %s" % (
        "move", "step", "held", "scale", "planned_s", "floor_s", "pathfl_s", "topp_s", "gain_s",
        "solved", "exact", "binding (share of the TOPP time)"))
    for r in out:
        p = peaks.get(r["move"], (float("nan"), "-", float("nan")))
        r["exact_peak"], r["exact_axis"], r["speed_peak"] = p
        print("%4d %4d %-7s %6.2f %9.3f %8.3f %8.3f %8.3f %7.3f %6.3f %6.3f  %s" % (
            r["move"], r["step"], r["held"] or "-", r["scale"], r["planned_s"], r["floor_s"],
            r["path_floor_s"], r["topp_s"], r["planned_s"] - r["topp_s"], r["solve_limit"], p[0],
            r["binding_text"]))
    sp = sum(r["planned_s"] for r in out)
    st = sum(r["topp_s"] for r in out)
    print("sum %d moves: planned %.2f s (%.2f with the 0.3 s settles), polyline floor %.2f, "
          "path floor %.2f, TOPP %.2f (%.2f before the exact check), gain %.2f s (%.1f %%)" % (
              len(out), sp, sum(r["span_s"] for r in out), sum(r["floor_s"] for r in out),
              sum(r["path_floor_s"] for r in out), st, first, sp - st, 100 * (1 - st / sp)))
    if not o.probe:
        with open(o.profiles, "w") as f:
            f.write("\n".join(prof) + "\n")
    if o.json:
        json.dump({"arm": d["arm"], "limit": o.limit, "moves": out}, open(o.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
