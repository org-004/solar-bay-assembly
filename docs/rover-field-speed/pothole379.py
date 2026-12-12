"""Task 379: does the Trelleborg 180/90-16 AF302 (a real, drive-rated 16 in implement tyre, 205-235 kN/m at
2.2 bar) keep the laden rover at 2.0 m/s on run 365's design profile with run 370's strut, and if not, what is the
lightest change that does?

python3 -I docs/rover-field-speed/pothole379.py           # prints every table (~6 min on 8 cores)
python3 -I docs/rover-field-speed/pothole379.py --check   # exit 0 only if README379.md holds every table printed
                                                          # and the 370 model reproduces run 370's 150 kN/m row

Run from the repository's root in a clone that has run 370's commit (branch org/370-rover-pothole-speed, 658d05e),
run 365's (org/365-aisle-roughness, 7e751fd) and run 352's (org/352-find-whether-the-laden, bae361f) fetched.
Run 370's pothole370.py is taken from git at 658d05e and runs unchanged (it loads 365's and 352's models itself);
this script only sets its inputs. Two wheel models:
  "370":   run 370's model as it is: 6.50-10 wheel of radius 0.295 m, unsprung 67.8 kg a corner, rover 2,418.3 kg,
           section height 169 mm, tyre peak <= 2 x 1,500 kg; only the tyre stiffness changes.
  "AF302": the 180/90-16 AF302 on its 4.00E x 16 rim: rigid-wheel radius 0.364 m (OD 728 mm, pub), section
           height 160.8 mm (der: (728 - 406.4) / 2), the drive re-sized for its 0.349 m rolling radius
           (envelope379.py: gear 32.1 kg a wheel, so unsprung 74.4 kg a corner, rover 2,445.1 kg), and the tyre
           peak bound 1,288 kg (ISO 7867-2 Table 1's 0 km/h bound, 230 % of the A8 rating, by analogy; run 377).
Basis marks as in the envelope: pub, der, ours.
"""

import importlib.util
import math
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "docs", "rover-field-speed")
C370 = "658d05e"
G = 9.81


def _load370():
    d = tempfile.mkdtemp(prefix="pothole379_")
    tar = subprocess.run(
        ["git", "archive", C370, "docs/rover-field-speed/pothole370.py"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", d], input=tar, check=True)
    spec = importlib.util.spec_from_file_location(
        "pothole370", os.path.join(d, "docs", "rover-field-speed", "pothole370.py")
    )
    m = importlib.util.module_from_spec(spec)
    sys.modules["pothole370"] = m  # multiprocessing pickles by module name
    spec.loader.exec_module(m)
    return m


P = _load370()
R, S = P.R, P.S

# ---------------------------------------------------------------- inputs
F0, Z0, RATIO = 1.25, 0.2, 1 / 3  # der (370, decided; envelope 374): the strut as it is
K_ALL = (
    150,
    205,
    215,
    235,
    300,
)  # kN/m: 370's 150 and 300 rows, and the AF302 at 2.0-2.2 bar (der, 377)
K_DESIGN, K_CHECK = (
    215,
    235,
)  # the AF302 at its design pressure 2.2 bar (der, 377) and the stiff check
for _k in K_ALL:  # tyre damping: run 128's 0.14 at 150 and 0.10 at 300, linear between (der)
    S.TYRES.setdefault(_k, 0.14 + (0.10 - 0.14) * (_k - 150) / 150)
M_AF302 = 2445.08  # der (envelope379.py: 360's drive re-converged at r 0.349 m, +0.4 kg 374)
MU_AF302 = (
    25.0 + 32.08 + 12.3 + 5.0
)  # der: wheel 25 (ours, unchanged: tyre 12.0 pub + rim 10.0 pub + 3.0 ours)
# + gear 32.08 (envelope379.py) + PMS 120 12.3 (pub) + slider 5 (ours)
VARIANTS = {
    "370": dict(
        r_wheel=0.295,
        m=2418.3,
        mu=67.8,
        section=(0.592 - 10 * 0.0254) / 2,
        peak_kg=2 * 1500.0,
        label="370's model (6.50-10 wheel, r 0.295 m, unsprung 67.8 kg)",
    ),
    "AF302": dict(
        r_wheel=0.728 / 2,
        m=M_AF302,
        mu=MU_AF302,
        section=(0.728 - 16 * 0.0254) / 2,
        peak_kg=1288.0,
        label="AF302 wheel (r 0.364 m, unsprung 74.4 kg, rover 2,445.1 kg)",
    ),
}
# R2's search on the AF302 (ours: around 370's point; lower frequency leans more on the cross slope)
POINTS_R2 = [
    (1.25, 0.2),
    (1.25, 0.25),
    (1.25, 0.3),
    (1.15, 0.2),
    (1.15, 0.25),
    (1.1, 0.2),
    (1.0, 0.2),
]
STROKE_HALF = P.STROKE_HALF  # 0.100 m (ours, 352)
KG_PER_MM_HALF = (
    4 * 3.0 / 50.0
)  # ours (370): 300 mm stroke +12 kg a rover for +50 mm of half-stroke
WORKERS = int(os.environ.get("POTHOLE379_WORKERS", "8"))


def setv(name):
    """Point run 370's (365's, 352's) module globals at one wheel model."""
    v = VARIANTS[name]
    S.R_WHEEL = v["r_wheel"]
    S.MU_CORNER = R.MU_CORNER = v["mu"]
    S.M_ROVER_2MS = R.M_ROVER = v["m"]
    R.WHEEL_LOAD = (v["m"] + S.bay(9).mass) * G / 4
    S.TYRE_PEAK_FACTOR, S.TYRE_RATED = 1.0, v["peak_kg"] * G
    P.SECTION_H = v["section"]


# ---------------------------------------------------------------- jobs
def job(a):
    var, f, z, ratio, k, n, kind, seed, v = a
    setv(var)
    x, zl, zr = R.paths(kind, seed, k, False)  # rigid wheel (365's and 370's convention)
    return a, P.respond((R.M_ROVER, k * 1e3, S.susp_args(f, z)), n, x, zl, zr, v, ratio)


def cfg_jobs(var, f, z, k):
    j = []
    for n in (9, 8):
        j += [(var, f, z, RATIO, k, n, R.D, s, P.V2) for s in range(P.SEEDS)]
        j += [(var, f, z, RATIO, k, n, P.DPOT, 0, v) for v in P.STEP_V]
    return j


def configs():
    c = [("370", F0, Z0, k) for k in K_ALL] + [("AF302", F0, Z0, k) for k in K_ALL]
    c += [
        ("AF302", f, z, k) for f, z in POINTS_R2 if (f, z) != (F0, Z0) for k in (K_DESIGN, K_CHECK)
    ]
    return c


def compute(have=None, save=None):
    res = dict(have or {})
    todo = sorted(
        {j for c in configs() for j in cfg_jobs(*c)} - set(res), key=lambda a: (a[6] != R.D, -a[8])
    )
    if todo:
        with Pool(min(WORKERS, os.cpu_count() or 1)) as p:
            for i, (a, r) in enumerate(p.imap_unordered(job, todo, chunksize=1), 1):
                res[a] = r
                if i % 100 == 0 or i == len(todo):
                    print(f"pothole379: {i} / {len(todo)} runs", file=sys.stderr, flush=True)
                    if save:
                        save(res)
    return res


# ---------------------------------------------------------------- evaluation
def lean(var, f, k):
    setv(var)
    return P.lean_mm(f, k)


def evaluate(res, var, f, z, k, bays=(9, 8)):
    """Worst over the bays named of class D upper at 2.0 m/s and the 100 mm one-track pothole at every speed to
    2.0; travel counted with the 5 % cross slope's lean (370's sensitivity, now the rule: task 374)."""
    setv(var)
    rand = P.agg(
        [res[(var, f, z, RATIO, k, n, R.D, s, P.V2)] for n in bays for s in range(P.SEEDS)]
    )
    pots = {v: P.agg([res[(var, f, z, RATIO, k, n, P.DPOT, 0, v)] for n in bays]) for v in P.STEP_V}
    ln = lean(var, f, k)
    worst = P.agg([rand] + list(pots.values()))
    half_needed = worst["travel"] + ln

    def bad(r, half):
        b = [x for x in P.fails(r, 10.0)]  # every 352/370 limit but the stroke
        if r["travel"] + ln > half + 1e-9:
            b.append("stroke")
        return b

    hold = 0.0
    for v in P.STEP_V:
        if bad(pots[v], STROKE_HALF):
            break
        hold = v
    if hold >= P.V2 and bad(rand, STROKE_HALF):
        hold = None
    return dict(
        r=worst,
        lean=ln,
        total=half_needed,
        bad=bad(worst, STROKE_HALF),
        hold=hold,
        bad_long=bad(worst, max(STROKE_HALF, half_needed)),
    )


def fmt_hold(h):
    return "< 2 (random)" if h is None else f"{h:g}"


def md(header, rows):
    return P.md(header, rows)


def t_r1(res):
    rows = []
    for var in ("370", "AF302"):
        v = VARIANTS[var]
        for k in K_ALL:
            for n in (9, 8):
                e = evaluate(res, var, F0, Z0, k, (n,))
                r = e["r"]
                rows.append(
                    (
                        var,
                        k,
                        n,
                        "**yes**" if not e["bad"] else "no",
                        fmt_hold(e["hold"]),
                        f"{r['wmin'] / 1e3:.2f}",
                        f"{r['wmax'] / 1e3:.2f} ({r['wmax'] / G:,.0f} kg) / {v['peak_kg']:,.0f} kg",
                        f"{r['sig'] / 1e6:.1f}",
                        f"{r['travel'] * 1e3:.1f} + {e['lean'] * 1e3:.1f} = **{e['total'] * 1e3:.1f}**",
                        f"{r['tyre_defl'] * 1e3:.0f} / {P.RIM_HIT * v['section'] * 1e3:.0f}",
                        ", ".join(e["bad"]) or "-",
                    )
                )
    return md(
        (
            "model",
            "tyre kN/m",
            "bay",
            "holds 2.0 (half-stroke 100 mm)",
            "speed that holds m/s",
            "least wheel load kN (>= 0)",
            "peak tyre force kN (kg) / bound",
            "tube MPa (174)",
            "travel mm: dynamic + lean = of 100",
            "tyre defl. mm / rim (0.75 section)",
            "binding",
        ),
        rows,
    )


def r2_rows(res):
    out = []
    for f, z in POINTS_R2:
        for k in (K_DESIGN, K_CHECK):
            e = evaluate(res, "AF302", f, z, k)
            half = max(STROKE_HALF, math.ceil(e["total"] * 1e3) / 1e3)
            mm = round((half - STROKE_HALF) * 1e3)
            setv("AF302")
            gas = P.gas_l(f) + S.A_PL * half * 1e3
            out.append(
                dict(f=f, z=z, k=k, e=e, half=half, mm=mm, kg=mm * KG_PER_MM_HALF + 0.0, gas=gas)
            )
    return out


def t_r2(rows):
    tab = []
    for x in rows:
        e, r = x["e"], x["e"]["r"]
        tab.append(
            (
                f"{x['f']:g} Hz, {x['z']:g}, 1:3",
                x["k"],
                "**yes**" if not e["bad"] else "no",
                "**yes**" if not e["bad_long"] else "no",
                fmt_hold(e["hold"]),
                f"{r['wmin'] / 1e3:.2f}",
                f"{r['wmax'] / G:,.0f}",
                f"{r['sig'] / 1e6:.1f}",
                f"{r['travel'] * 1e3:.1f} + {e['lean'] * 1e3:.1f} = {e['total'] * 1e3:.1f}",
                f"+{x['mm']} mm, +{x['kg']:.2f} kg" if x["mm"] else "0",
                f"{x['gas']:.3f} / 0.75",
                ", ".join(e["bad"]) or "-",
            )
        )
    return md(
        (
            "AF302, both bays",
            "tyre kN/m",
            "holds at 100 mm half-stroke",
            "holds with the half-stroke at the travel",
            "speed that holds m/s (100 mm)",
            "least wheel load kN",
            "peak tyre kg (1,288)",
            "tube MPa (174)",
            "travel mm: dynamic + lean",
            "half-stroke added, mass a rover",
            "gas l at static + half stroke / accumulator",
            "binding at 100 mm",
        ),
        tab,
    )


def choose(rows):
    """R2: the lightest change that holds at both 215 and 235 kN/m: the strut as it is, else a longer stroke at
    370's point, else a retuned point (with the stroke it needs); ties go to 370's point, then more wheel-load margin."""
    by = {}
    for x in rows:
        by.setdefault((x["f"], x["z"]), []).append(x)
    cand = []
    for (f, z), xs in by.items():
        if all(not x["e"]["bad_long"] for x in xs) and all(x["gas"] <= P.ACC_L for x in xs):
            mm = max(x["mm"] for x in xs)
            cand.append(
                (
                    mm * KG_PER_MM_HALF,
                    (f, z) != (F0, Z0),
                    -min(x["e"]["r"]["wmin"] for x in xs),
                    f,
                    z,
                    mm,
                    xs,
                )
            )
    if not cand:
        return None
    cand.sort(key=lambda c: c[:3])
    kg, _, _, f, z, mm, xs = cand[0]
    return dict(f=f, z=z, mm=mm, kg=kg, rows=xs)


def t_choice(best):
    if not best:
        return "- R2: nothing in the search holds 2.0 m/s within +12.4 kg; the fallback (300 mm stroke, rated tyre) stands"
    d = [x for x in best["rows"] if x["k"] == K_DESIGN][0]
    c = [x for x in best["rows"] if x["k"] == K_CHECK][0]
    half = STROKE_HALF + best["mm"] / 1e3
    lines = [
        f"R2: {best['f']:g} Hz, zeta {best['z']:g}, rebound : compression 1:3, half-stroke {half * 1e3:.0f} mm "
        f"(+{best['mm']} mm, stroke {2 * half * 1e3:.0f} mm), +{best['kg']:.2f} kg a rover for the stroke",
        f"at {K_DESIGN} kN/m (design, 2.2 bar): travel {d['e']['total'] * 1e3:.1f} of {half * 1e3:.0f} mm, least wheel "
        f"load {d['e']['r']['wmin'] / 1e3:.2f} kN, peak tyre {d['e']['r']['wmax'] / G:,.0f} of 1,288 kg, tube "
        f"{d['e']['r']['sig'] / 1e6:.1f} of 174 MPa",
        f"at {K_CHECK} kN/m (check): travel {c['e']['total'] * 1e3:.1f} of {half * 1e3:.0f} mm, least wheel load "
        f"{c['e']['r']['wmin'] / 1e3:.2f} kN, peak tyre {c['e']['r']['wmax'] / G:,.0f} of 1,288 kg, tube "
        f"{c['e']['r']['sig'] / 1e6:.1f} of 174 MPa",
        f"gas at static load + half stroke {max(d['gas'], c['gas']):.3f} of the 0.75 l HYDAC SBO210-0.75 (pub, 352)",
    ]
    return "\n".join("- " + x for x in lines)


def t_tight(best):
    rows = []
    half = STROKE_HALF + best["mm"] / 1e3
    for x in best["rows"]:
        r, e = x["e"]["r"], x["e"]
        lim = [
            (
                (half - e["total"]) / half,
                f"travel {e['total'] * 1e3:.1f} of {half * 1e3:.0f} mm half-stroke",
            ),
            (
                r["wmin"] / R.WHEEL_LOAD,
                f"least wheel load {r['wmin'] / 1e3:.2f} kN (static {R.WHEEL_LOAD / 1e3:.2f})",
            ),
            ((1288 * G - r["wmax"]) / (1288 * G), f"peak tyre {r['wmax'] / G:,.0f} of 1,288 kg"),
            ((S.SIG_ALLOW - r["sig"]) / S.SIG_ALLOW, f"tube {r['sig'] / 1e6:.1f} of 174 MPa"),
            (
                (S.BOLT_ALLOW - r["bolt"]) / S.BOLT_ALLOW,
                f"lockbolt {r['bolt']:.0f} of {S.BOLT_ALLOW:.0f} N",
            ),
            (
                (S.GRIP_DOWN_MAX - r["grip_hi"]) / S.GRIP_DOWN_MAX,
                f"grip {r['grip_hi'] / 1e3:.2f} of 5.0 kN",
            ),
            (
                (P.RIM_HIT * VARIANTS["AF302"]["section"] - r["tyre_defl"])
                / (P.RIM_HIT * VARIANTS["AF302"]["section"]),
                f"tyre deflection {r['tyre_defl'] * 1e3:.0f} of {P.RIM_HIT * VARIANTS['AF302']['section'] * 1e3:.0f} mm",
            ),
        ]
        lim.sort()
        rows += [(x["k"], m[1], f"{100 * m[0]:+.1f} %") for m in lim[:3]]
    return md(
        ("tyre kN/m", "three tightest margins at R2's choice, both bays", "margin of its limit"),
        rows,
    )


def reproduces_370(res):
    """The 370 model at 150 kN/m against README370's rows (abc0.33, 1.25 Hz 0.2, 150 rigid): wheel min and travel."""
    doc = subprocess.run(
        ["git", "show", f"{C370}:docs/rover-field-speed/README370.md"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    ok, lines = True, []
    for line in doc.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if (
            len(c) == 15
            and c[0] == "abc0.33"
            and c[2] == "1.25 Hz, 0.2, reb/comp 1:3"
            and c[3] == "150 rigid"
        ):
            e = evaluate(res, "370", F0, Z0, 150, (int(c[1]),))
            got = (
                f"{e['r']['wmin'] / 1e3:.2f}",
                f"{e['r']['sig'] / 1e6:.1f}",
                f"{e['r']['travel'] * 1e3:.0f}",
            )
            want = (c[8], c[7], c[12].split("/")[0].strip())
            ok &= got == want
            lines.append(
                f"bay {c[1]}: 370 printed wheel min / tube / travel {' / '.join(want)}; here {' / '.join(got)}"
            )
    return ok and len(lines) == 2, lines


def tables(res):
    out = [("r1", t_r1(res))]
    rows = r2_rows(res)
    out.append(("r2", t_r2(rows)))
    best = choose(rows)
    out.append(("choice", t_choice(best)))
    if best:
        out.append(("tight", t_tight(best)))
    ok, lines = reproduces_370(res)
    out.append(
        (
            "checks",
            "\n".join(
                "- " + x
                for x in lines + [f"370's printed figures reproduced: {'yes' if ok else 'NO'}"]
            ),
        )
    )
    return out, best, ok


def main():
    cache = os.environ.get("POTHOLE379_CACHE")
    res = {}
    if cache and os.path.exists(cache):
        import pickle

        with open(cache, "rb") as fh:
            res = pickle.load(fh)

    def save(r):
        if cache:
            import pickle

            with open(cache + ".tmp", "wb") as fh:
                pickle.dump(r, fh)
            os.replace(cache + ".tmp", cache)

    res = compute(res, save)
    parts, best, ok = tables(res)
    print("\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts))
    if "--check" in sys.argv:
        with open(os.path.join(HERE, "README379.md")) as fh:
            doc = fh.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        if not ok:
            bad.append("370 not reproduced")
        print(
            "\ncheck:", "README379.md holds every table" if not bad else "DIFFER: " + ", ".join(bad)
        )
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
