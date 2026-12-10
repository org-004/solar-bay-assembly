#!/usr/bin/env python3
"""Task 461: the same draws at 0.05 ms and at 0.1 ms, compared (standard library only).

usage: python3 -I compare_steps.py DIR_OR_FILES... [--margin-factor F] [--band-without CASE:K ...]

Reads placement_sweep's outputs named <case>_dt<step>_f<first>.txt (run_pairs.sh), each with one
'D461|...' line a draw (the local patch, local_patch.diff) and a final 'CPU|user=..' line, and prints:
  R1  per case: draws, within every gate and limit at each step, every draw whose verdict differs
      (what fails, the phase of the peak, the value against the limit at both steps), CPU-s at each step;
  R2  per gated quantity: the paired difference (0.1 ms - 0.05 ms) over draws that pass every gate at
      both steps: mean, 99th percentile and max of |d|, and the band (largest |d|, with its draw);
  R3  the screen: run at 0.1 ms, re-run at 0.05 ms every draw that faults at 0.1 ms or comes within
      F x band of any limit; its fault count against 0.05 ms's, the share re-run and the CPU ratio.
"""
import math
import os
import re
import sys
from collections import defaultdict

NAME = re.compile(r"^(?P<case>.+)_dt(?P<step>[0-9.]+)_f(?P<first>\d+)\.txt$")
STEPS = ("0.05", "0.1")


def parse_file(path):
    draws, cpu = {}, 0.0
    with open(path) as f:
        for line in f:
            if line.startswith("D461|"):
                d = {"limits": {}}
                for part in line.rstrip("\n").split("|")[1:]:
                    k, _, v = part.partition("=")
                    if "/" in v and k not in ("gate",) and re.match(r"^[-0-9.e+inf]+/[-0-9.e+]+$", v):
                        val, lim = v.split("/")
                        d["limits"][k] = (float(val), float(lim))
                    else:
                        d[k] = v
                d["draw"] = int(d["draw"])
                draws[d["draw"]] = d
            elif line.startswith("CPU|"):
                kv = dict(p.split("=") for p in line.strip().split("|")[1:])
                cpu = float(kv["user"]) + float(kv["sys"])
    return draws, cpu


def load(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            files += [os.path.join(a, n) for n in sorted(os.listdir(a))]
        else:
            files.append(a)
    data = defaultdict(lambda: defaultdict(dict))  # case -> step -> draw -> record
    cpu = defaultdict(float)  # (case, step) -> CPU-s
    nfiles = defaultdict(int)
    for path in files:
        m = NAME.match(os.path.basename(path))
        if not m:
            continue
        draws, c = parse_file(path)
        data[m["case"]][m["step"]].update(draws)
        cpu[(m["case"], m["step"])] += c
        nfiles[(m["case"], m["step"])] += 1
    return data, cpu


def far_z(d):
    """The far cradle's Z force (Z6 for the 8, Z7 for the 9), whichever key it carries."""
    for k, v in d["limits"].items():
        if k.startswith("cradle Z") and k.endswith("force (N)") and k not in ("cradle Z2 force (N)", "cradle Z3 force (N)"):
            return v
    return None


def near_z(d):
    for k in ("cradle Z2 force (N)", "cradle Z3 force (N)"):
        if k in d["limits"]:
            return d["limits"][k]
    return None


def least_c16(d):
    v = min(float(d["c16_pile_mm"]), float(d["c16_placed_mm"]))
    return None if v > 1e6 else v


# Gated quantities of R2: name -> (getter of (value, limit), sense, unit). sense +1: value must stay
# under the limit; -1: over it (C16's least clearance, 50 mm); 0: reported only (time to place).
def lim(key):
    return lambda d: d["limits"].get(key)


QUANTITIES = [
    ("Z6/Z7 far cradle Z force", far_z, +1, "N"),
    ("Z2/Z3 near cradle Z force", near_z, +1, "N"),
    ("net axial joint force (P7.1/P7.2 peak)", lim("net axial joint force (N)"), +1, "N"),
    ("C16 least clearance in the entry", lambda d: (least_c16(d), 50.0) if least_c16(d) is not None else None, -1, "mm"),
    ("time to place (arrival to release)", lambda d: (float(d["placed_s"]), None), 0, "s"),
]


# The drive's servo is capped at its limit in the scene (placement_model.cc, forcerange kDriveForce;
# entry_drive.cc kDriveForce - 1): it sits at the cap by design and can never pass it, so the screen
# leaves it out (it would re-run every draw).
CAPPED = ("drive force (N)",)


def generic_rows(d):
    """Every other limit row (by its name) for the screen: forces, strokes, drive, roll, swivel."""
    out = {}
    for k, (v, l) in d["limits"].items():
        if k.startswith("C16") or k in CAPPED:
            continue  # C16 judged in mm through least_c16; CAPPED cannot pass its limit
        out[k] = (v, l)
    return out


def phase_of(d, key):
    stage = None
    if key == "net axial joint force (N)":
        stage = int(d["axial_stage"])
    else:
        order = ["X near", "X far", "Z near", "Z far", "drive", "roll"]
        names = [k for k in d["limits"] if k.startswith("cradle X") and k.endswith("force (N)")]
        names += [k for k in d["limits"] if k.startswith("cradle Z") and k.endswith("force (N)")]
        names += ["drive force (N)", "roll bearing torque (N m)"]
        if key in names:
            stage = int(d["stages"].split(",")[names.index(key)])
    return "" if stage is None else f"P{stage // 10}.{stage % 10}"


def why(d):
    """What a draw fails: its gate, or every limit past (value / limit, phase)."""
    if d["counts"] != "1":
        return f"gate '{d['gate']}'"
    bad = []
    for k, (v, l) in d["limits"].items():
        if v > l:
            p = phase_of(d, k)
            bad.append(f"{k} {v:.6g}/{l:.6g}" + (f" {p}" if p else ""))
    return "; ".join(bad) or "?"


def quantile(xs, q):
    if not xs:
        return float("nan")
    s = sorted(xs)
    pos = q * (len(s) - 1)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def main(argv):
    factors = [1.0, 1.5, 2.0]
    if "--margin-factor" in argv:
        i = argv.index("--margin-factor")
        factors = [float(argv[i + 1])]
        argv = argv[:i] + argv[i + 2:]
    without = set()
    while "--band-without" in argv:  # CASE:K, a draw left out of the screen's bands (the screen's bands built without it)
        i = argv.index("--band-without")
        without.add(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    data, cpu = load(argv or ["."])
    cases = sorted(c for c in data if data[c]["0.05"] and data[c]["0.1"])
    print("R1: verdicts per case (within = every gate and every limit; seed 1)")
    print(f"{'case':24} {'draws':>5} {'within 0.05':>11} {'within 0.1':>10} {'differ':>6} {'CPU-s 0.05':>10} {'CPU-s 0.1':>9} {'ratio':>6}")
    tot = defaultdict(float)
    flips = []
    groups = defaultdict(lambda: defaultdict(float))
    for c in cases:
        a, b = data[c]["0.05"], data[c]["0.1"]
        keys = sorted(set(a) & set(b))
        wa = sum(a[k]["within"] == "1" for k in keys)
        wb = sum(b[k]["within"] == "1" for k in keys)
        diff = [k for k in keys if a[k]["within"] != b[k]["within"]]
        for k in diff:
            flips.append((c, k, a[k], b[k]))
        ca, cb = cpu[(c, "0.05")], cpu[(c, "0.1")]
        print(f"{c:24} {len(keys):5d} {wa:11d} {wb:10d} {len(diff):6d} {ca:10.0f} {cb:9.0f} {cb / ca if ca else float('nan'):6.3f}")
        g = c.split("_")[0]
        for key, val in (("draws", len(keys)), ("wa", wa), ("wb", wb), ("diff", len(diff)), ("ca", ca), ("cb", cb)):
            groups[g][key] += val
            tot[key] += val
    print(f"{'(by population)':24}")
    for g, t in sorted(groups.items()):
        print(f"{g:24} {int(t['draws']):5d} {int(t['wa']):11d} {int(t['wb']):10d} {int(t['diff']):6d} {t['ca']:10.0f} {t['cb']:9.0f} {t['cb'] / t['ca']:6.3f}")
    r1 = {k: sum(t[k] for g, t in groups.items() if g != "first") for k in ("draws", "wa", "wb", "diff", "ca", "cb")}
    if r1["ca"]:
        print(f"{'R1 (all but first)':24} {int(r1['draws']):5d} {int(r1['wa']):11d} {int(r1['wb']):10d} {int(r1['diff']):6d} {r1['ca']:10.0f} {r1['cb']:9.0f} {r1['cb'] / r1['ca']:6.3f}")
    print(f"{'all':24} {int(tot['draws']):5d} {int(tot['wa']):11d} {int(tot['wb']):10d} {int(tot['diff']):6d} {tot['ca']:10.0f} {tot['cb']:9.0f} {tot['cb'] / tot['ca']:6.3f}")
    print()
    print("R1: every draw whose verdict differs (0.05 ms -> 0.1 ms)")
    for c, k, da, db in flips:
        print(f"  {c} d{k}: 0.05 {'within' if da['within'] == '1' else 'FAULT'} ({why(da) if da['within'] != '1' else 'ok'})"
              f" -> 0.1 {'within' if db['within'] == '1' else 'FAULT'} ({why(db) if db['within'] != '1' else 'ok'})")
        for k2, (vb, lb) in db["limits"].items():
            va = da["limits"].get(k2, (float("nan"),))[0]
            if (vb > lb) != (va > lb):
                print(f"      {k2}: {va:.6g} -> {vb:.6g} (limit {lb:.6g}, {phase_of(da, k2)} / {phase_of(db, k2)})")
    if not flips:
        print("  none")
    print()

    # R2: paired differences over draws within every gate at both steps.
    print("R2: paired difference d = 0.1 ms - 0.05 ms, draws passing every gate at both steps")
    print(f"{'quantity':42} {'n':>4} {'mean d':>9} {'p99 |d|':>9} {'max |d|':>9} {'unit':4}  band: largest |d| at")
    bands = {}
    pairs = []
    for c in cases:
        a, b = data[c]["0.05"], data[c]["0.1"]
        for k in sorted(set(a) & set(b)):
            if a[k]["counts"] == "1" and b[k]["counts"] == "1":
                pairs.append((c, k, a[k], b[k]))
    for name, get, sense, unit in QUANTITIES:
        ds = []
        for c, k, da, db in pairs:
            va, vb = get(da), get(db)
            if va is None or vb is None:
                continue
            ds.append((vb[0] - va[0], c, k, va[0], vb[0]))
        if not ds:
            continue
        absd = [abs(x[0]) for x in ds]
        top = max(ds, key=lambda x: abs(x[0]))
        bands[name] = top[0]
        print(f"{name:42} {len(ds):4d} {sum(x[0] for x in ds) / len(ds):+9.4g} {quantile(absd, 0.99):9.4g} {max(absd):9.4g} {unit:4}"
              f"  {top[1]} d{top[2]} ({top[3]:.6g} -> {top[4]:.6g})")
    # Every other limit row, for the screen.
    row_band = {}
    for c, k, da, db in pairs:
        if f"{c}:{k}" in without:
            continue
        ra, rb = generic_rows(da), generic_rows(db)
        for key in ra:
            if key in rb:
                dd = abs(rb[key][0] - ra[key][0])
                if key not in row_band or dd > row_band[key][0]:
                    row_band[key] = (dd, f"{c} d{k}")
    c16 = []
    for c, k, da, db in pairs:
        if f"{c}:{k}" in without:
            continue
        la, lb = least_c16(da), least_c16(db)
        if la is not None and lb is not None:
            c16.append(abs(lb - la))
    c16_band = max(c16) if c16 else 0.0
    print("every limit row (band = largest |d| over the same draws; margin = limit - largest value at 0.1 ms):")
    for key, (dd, at) in sorted(row_band.items()):
        have = [p for p in pairs if key in p[3]["limits"]]
        lmt = have[0][3]["limits"][key][1]
        top = max(p[3]["limits"][key][0] for p in have)
        print(f"  {key:44} band {dd:10.4g} at {at:30} limit {lmt:8.4g}  largest at 0.1 ms {top:10.4g}")
    print()

    # R3: the screen.
    cpu_draw = {}
    for c in cases:
        for s in STEPS:
            n = len(data[c][s])
            cpu_draw[(c, s)] = cpu[(c, s)] / n if n else 0.0
    def screen(f, sel, label):
        rerun = same = fa = fs = fb = n = 0
        cost_screen = cost_a = 0.0
        missed = []
        trig = defaultdict(int)
        for c in [c for c in cases if sel(c)]:
            a, b = data[c]["0.05"], data[c]["0.1"]
            for k in sorted(set(a) & set(b)):
                da, db = a[k], b[k]
                n += 1
                near = db["within"] != "1"
                if near:
                    trig["a fault at 0.1 ms"] += 1
                for key, (v, l) in generic_rows(db).items():
                    if key in row_band and v > l - f * row_band[key][0]:
                        near = True
                        trig[key] += 1
                lb = least_c16(db)
                if lb is not None and lb < 50.0 + f * c16_band:
                    near = True
                    trig["C16 least (mm)"] += 1
                cost_screen += cpu_draw[(c, "0.1")]
                cost_a += cpu_draw[(c, "0.05")]
                verdict = db["within"]
                if near:
                    rerun += 1
                    cost_screen += cpu_draw[(c, "0.05")]
                    verdict = da["within"]
                fa += da["within"] != "1"
                fb += db["within"] != "1"
                fs += verdict != "1"
                if verdict != da["within"]:
                    missed.append(f"{c} d{k}")
        if not n:
            return
        print(f"R3 screen ({label}) at {f:g} x band: draws {n}, faults at 0.05 ms {fa}, at 0.1 ms alone {fb}, screened {fs}; "
              f"re-run {rerun} ({100.0 * rerun / n:.1f} %); CPU screened / 0.05 ms {cost_screen / cost_a:.3f}; "
              f"verdicts the screen gets wrong: {len(missed)} {' '.join(missed)}")
        print("    re-run because (a draw may have several): " + ", ".join(f"{k} {v}" for k, v in sorted(trig.items(), key=lambda x: -x[1])))
    if without:
        print("the screen's bands are built without " + " ".join(sorted(without)) + ": "
              + ", ".join(f"{k} {v[0]:.4g}" for k, v in sorted(row_band.items()) if "force" in k or "torque" in k))
    for f in factors:
        screen(f, lambda c: not c.startswith("first"), "R1's populations")
    for f in factors:
        screen(f, lambda c: c.startswith("first"), "R4, the first bay")
    control(data)
    return 0


def control(data):
    """Any other step beside 0.05 ms (0.025 ms, the control): how far the same draws move at a finer step."""
    for c in sorted(data):
        for s in sorted(data[c]):
            if s in STEPS or not data[c]["0.05"]:
                continue
            a, b = data[c]["0.05"], data[c][s]
            keys = sorted(set(a) & set(b))
            differ = [k for k in keys if a[k]["within"] != b[k]["within"]]
            print(f"\ncontrol {c}: {s} ms against 0.05 ms, {len(keys)} draws; within {sum(a[k]['within'] == '1' for k in keys)}"
                  f" / {sum(b[k]['within'] == '1' for k in keys)}; verdicts differ {len(differ)} " + " ".join(f"d{k}" for k in differ))
            t = data[c].get("0.1", {})
            both = [k for k in keys if k in t]
            if both:
                d01 = [k for k in both if t[k]["within"] != b[k]["within"]]
                print(f"  against 0.1 ms: verdicts differ {len(d01)} " + " ".join(f"d{k}" for k in d01))
                for k in sorted(set(differ) | set(d01) | {k for k in both if t[k]["within"] != a[k]["within"]}):
                    v = lambda d: "within" if d["within"] == "1" else "FAULT " + why(d)
                    print(f"    d{k}: {s} {v(b[k])} | 0.05 {v(a[k])} | 0.1 {v(t[k])}")
            for name, get, sense, unit in QUANTITIES:
                ds = []
                for k in keys:
                    if a[k]["counts"] == "1" and b[k]["counts"] == "1" and get(a[k]) and get(b[k]):
                        ds.append((get(b[k])[0] - get(a[k])[0], k, get(a[k])[0], get(b[k])[0]))
                if ds:
                    absd = [abs(x[0]) for x in ds]
                    top = max(ds, key=lambda x: abs(x[0]))
                    print(f"  {name:42} {len(ds):4d} mean {sum(x[0] for x in ds) / len(ds):+9.4g} p99 |d| {quantile(absd, 0.99):9.4g}"
                          f" max |d| {max(absd):9.4g} {unit:3} d{top[1]} ({top[2]:.6g} -> {top[3]:.6g})")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
