#!/usr/bin/env python3
"""Time-optimal timing of a plan's moves on their own paths (task 238).

    python3 -I topp.py DUMP.json [--gate G] [--profiles OUT.json] [--table] [--json OUT.json]

DUMP.json is `topp_tool dump`'s output (README.md): per move of one arm, each part of
its path (cut at the corners the plan's trajectory stops at) on a grid of path position
s, with q'(s) and the coefficients of the inverse dynamics along it,
    tau_j(s) = a_j sdd + b_j sd^2 + d_j sd + c_j.
For each move this finds the least time along the same path, from rest to rest at each
part's ends, with every axis's |tau_j| <= G x limit_j (G: the gate limit of the arm's
model, 0.88 KR 210, 0.90 KR 20, 0.93 KR 10, unless --gate) and |q'_j sd| <= the
datasheet speed: TOPP-RA's two passes (Pham & Pham 2018) on the grid, x = sd^2 and
u = sdd constant in each interval, the constraints held at both ends of every interval
(TOPP-RA's interpolation scheme). The
damping term d sd = d sqrt(x) is not linear in x, so the controllable sets are found by
bisection on x rather than by linear programs; at a fixed x the constraints are linear
in u, as in TOPP-RA.

Per move it prints the plan's time (planned_s, the settle apart), the joint-speed floor
(task 237's reading: per leg between the path's waypoints, max_j |dq_j| / speed_j), the
time-optimal time, and the constraint that binds longest (the one nearest its limit, by
time). Standard library and numpy only.
"""

import argparse
import json
import math
import sys

import numpy as np

GATE = {"kr210_r2700_2": 0.88, "kr20_r1810_2": 0.90, "kr10_r1100_2": 0.93}
AXES = ["j1", "j2", "j3", "j4", "j5", "j6", "track"]


def u_range(A, B, D, C, L, x):
    """The interval of u = sdd that keeps every axis within +-L at x = sd^2."""
    r = B * x + D * math.sqrt(max(x, 0.0)) + C
    tiny = np.abs(A) <= 1e-9 * L
    if np.any(np.abs(r[tiny]) > L[tiny]):
        return math.inf, -math.inf
    a = np.where(tiny, 1.0, A)
    u1 = (-L - r) / a
    u2 = (L - r) / a
    lo = np.where(tiny, -math.inf, np.minimum(u1, u2))
    hi = np.where(tiny, math.inf, np.maximum(u1, u2))
    return float(lo.max()), float(hi.min())


def u_range_next(A, B, D, C, L, x, delta):
    """The interval of u that keeps every axis within +-L at the interval's end, where
    sd^2 = x + 2 delta u and sdd = u (TOPP-RA's interpolation scheme). The damping term
    D sqrt(x + 2 delta u) is solved by a few fixed-point steps (it is small)."""
    A2 = A + 2 * delta * B
    R2 = B * x + C
    tiny = np.abs(A2) <= 1e-9 * L
    a = np.where(tiny, 1.0, A2)
    sd = np.full(len(A), math.sqrt(max(x, 0.0)))
    s1, s2 = sd.copy(), sd.copy()
    for _ in range(4):
        u1 = (-L - R2 - D * s1) / a
        u2 = (L - R2 - D * s2) / a
        s1 = np.sqrt(np.maximum(0.0, x + 2 * delta * u1))
        s2 = np.sqrt(np.maximum(0.0, x + 2 * delta * u2))
    if np.any(np.abs(R2[tiny] + D[tiny] * sd[tiny]) > L[tiny]):
        return math.inf, -math.inf
    lo = np.where(tiny, -math.inf, np.minimum(u1, u2))
    hi = np.where(tiny, math.inf, np.maximum(u1, u2))
    return float(lo.max()), float(hi.min())


def u_both(A, B, D, C, L, i, x, delta):
    lo, hi = u_range(A[i], B[i], D[i], C[i], L, x)
    lo2, hi2 = u_range_next(A[i + 1], B[i + 1], D[i + 1], C[i + 1], L, x, delta)
    return max(lo, lo2), min(hi, hi2)


def topp_part(part, L, vmax):
    """The time-optimal x on the part's grid, its time, and per interval u."""
    s = np.array(part["s"])
    A = np.array(part["a"])
    B = np.array(part["b"])
    D = np.array(part["d"])
    C = np.array(part["c"])
    dq = np.array(part["dq"])
    n = len(s)
    with np.errstate(divide="ignore"):
        xvel = np.min(
            np.where(np.abs(dq) > 1e-12, (vmax / np.maximum(np.abs(dq), 1e-300)) ** 2, np.inf),
            axis=1,
        )
    hi = np.zeros(n)
    for i in range(n - 2, -1, -1):
        delta = s[i + 1] - s[i]

        def ok(x):
            lo, up = u_both(A, B, D, C, L, i, x, delta)
            if lo > up:
                return False
            return x + 2 * delta * lo <= hi[i + 1] + 1e-12 and x + 2 * delta * up >= -1e-12

        top = xvel[i]
        if ok(top):
            hi[i] = top
            continue
        if not ok(0.0):
            raise RuntimeError("rest is not controllable at s=%g" % s[i])
        a, b = 0.0, top
        for _ in range(60):
            m = 0.5 * (a + b)
            if ok(m):
                a = m
            else:
                b = m
            if b - a <= 1e-7 * max(1.0, b):
                break
        hi[i] = a
    x = np.zeros(n)
    u = np.zeros(n - 1)
    clipped = 0
    for i in range(n - 1):
        delta = s[i + 1] - s[i]
        lo, up = u_both(A, B, D, C, L, i, x[i], delta)
        ui = min(up, (hi[i + 1] - x[i]) / (2 * delta))
        if ui < lo - 1e-9:
            clipped += 1
            ui = lo
        u[i] = ui
        x[i + 1] = max(0.0, x[i] + 2 * delta * ui)
    x[-1] = 0.0 if hi[-1] == 0.0 else x[-1]
    sd = np.sqrt(x)
    dt = 2 * np.diff(s) / np.maximum(sd[:-1] + sd[1:], 1e-300)
    # What binds: per interval, the constraint nearest its limit at its start.
    tau = A[:-1] * u[:, None] + B[:-1] * x[:-1, None] + D[:-1] * sd[:-1, None] + C[:-1]
    tr = np.abs(tau) / L
    vr = np.abs(dq[:-1]) * sd[:-1, None] / vmax
    both = np.concatenate([tr, vr], axis=1)
    which = np.argmax(both, axis=1)
    bind = {}
    for k, t in zip(which, dt):
        key = ("torque " if k < 7 else "speed ") + AXES[k % 7]
        bind[key] = bind.get(key, 0.0) + t
    return x, float(dt.sum()), bind, clipped, float(np.max(both))


def floor_s(path, vmax):
    """Task 237's joint-speed floor: per leg between waypoints, max_j |dq_j| / speed_j."""
    p = np.array(path)
    return float(np.sum(np.max(np.abs(np.diff(p, axis=0)) / vmax, axis=1)))


def solve(dump, gate=None):
    limit_frac = gate if gate is not None else GATE[dump["model"]]
    vmax = np.array(dump["vmax"])
    rows, profiles = [], []
    for mv in dump["moves"]:
        L = limit_frac * np.array(mv["limit"])
        total, bind, clipped, worst = 0.0, {}, 0, 0.0
        parts = []
        for part in mv["parts"]:
            x, t, b, c, w = topp_part(part, L, vmax)
            total += t
            clipped += c
            worst = max(worst, w)
            for k, v in b.items():
                bind[k] = bind.get(k, 0.0) + v
            parts.append({"s": part["s"], "x": x.tolist()})
        top = max(bind.items(), key=lambda kv: kv[1]) if bind else ("-", 0.0)
        plan_axis = int(np.argmax(mv["plan_peak"]))
        rows.append(
            {
                "step": mv["step"],
                "bay": mv["bay"],
                "t0": mv["t0"],
                "held": mv["held"] or "-",
                "from": mv["from"],
                "to": mv["to"],
                "planned_s": mv["planned_s"],
                "settled_s": mv["t1"] - mv["t0"],
                "speed_scale": mv["speed_scale"],
                "plan_peak": max(mv["plan_peak"]),
                "plan_axis": AXES[plan_axis],
                "floor_s": floor_s(mv["path"], vmax),
                "topp_s": total,
                "binding": top[0],
                "binding_share": top[1] / total if total > 0 else 0.0,
                "torque_share": sum(v for k, v in bind.items() if k.startswith("torque")) / total
                if total > 0
                else 0.0,
                "parts": len(mv["parts"]),
                "clipped": clipped,
                "worst_grid_ratio": worst,
            }
        )
        if mv["bay"] == 0:
            profiles.append({"step": mv["step"], "t0": mv["t0"], "parts": parts})
    return rows, profiles, limit_frac


def table(dump, rows, limit_frac, out):
    """Bay 0's moves."""
    rows = [r for r in rows if r["bay"] == 0]
    w = out.write
    w(
        "%s (%s), bay 0, gate %.2f of every motor's limit, datasheet speeds\n\n"
        % (dump["arm"], dump["model"], limit_frac)
    )
    w(
        "| step | held | from -> to | scale | plan peak | planned s | floor s | TOPP s | gain s | binds (share of TOPP time) |\n"
    )
    w("|---|---|---|---|---|---|---|---|---|---|\n")
    for r in rows:
        w(
            "| %d | %s | %s -> %s | %.2f | %.3f %s | %.3f | %.3f | %.3f | %.3f | %s (%.0f%%) |\n"
            % (
                r["step"],
                r["held"],
                r["from"],
                r["to"],
                r["speed_scale"],
                r["plan_peak"],
                r["plan_axis"],
                r["planned_s"],
                r["floor_s"],
                r["topp_s"],
                r["planned_s"] - r["topp_s"],
                r["binding"],
                100 * r["binding_share"],
            )
        )
    P = sum(r["planned_s"] for r in rows)
    S = sum(r["settled_s"] for r in rows)
    F = sum(r["floor_s"] for r in rows)
    T = sum(r["topp_s"] for r in rows)
    w(
        "\nsum over %d moves: planned %.2f s (%.2f with settle), joint-speed floor %.2f s, "
        "time-optimal %.2f s, gain %.2f s (%.1f%%); time-optimal / floor %.2f\n"
        % (len(rows), P, S, F, T, P - T, 100 * (P - T) / P if P else 0.0, T / F if F else 0.0)
    )
    clipped = sum(r["clipped"] for r in rows)
    if clipped:
        w("grid points where the forward pass left the feasible u: %d\n" % clipped)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--gate", type=float)
    ap.add_argument("--profiles")
    ap.add_argument("--json")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    with open(a.dump) as f:
        dump = json.load(f)
    rows, profiles, frac = solve(dump, a.gate)
    if a.profiles:
        with open(a.profiles, "w") as f:
            json.dump({"arm": dump["arm"], "gate": frac, "moves": profiles}, f)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(
                {"arm": dump["arm"], "model": dump["model"], "gate": frac, "rows": rows},
                f,
                indent=1,
            )
    table(dump, rows, frac, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
