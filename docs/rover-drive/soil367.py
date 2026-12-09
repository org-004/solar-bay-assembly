"""Task 367: can the laden rover climb the field's design grades on the soils solar sites are built on?

python3 -I docs/rover-drive/soil367.py           (stdlib, < 1 s; run from the repository's root)
python3 -I docs/rover-drive/soil367.py --check   exit 0 only if 327's figures reproduce at 327's mass and
                                                 every figure the report quotes is what this prints

Model: Brixius (1987, ASAE 87-1622; ASABE D497), published, as run 327 used it
(docs/rover-drive/drive327.py), with three changes, each shown beside 327's form:
  - the mass is the envelope's (task 362): laden = drive_driven_wheel_load / (g cos 15 %), empty =
    laden less the 9-module bay's 410.3 kg (2,828.6 / 2,418.3 kg);
  - Brixius's motion resistance in full, 1/Bn + 0.04 + 0.5 s / sqrt(Bn) (327 dropped the slip term);
  - 15 % along *with* 5 % across (the design case, library field.md): each wheel's load from the
    slope, the start's acceleration and an assumed mass-centre height (ours), its own Bn, and the
    lateral force a wheel holds taken from its gross traction by a friction circle (ours).
Soils (cone index, the mean over 0-150 mm as ASABE S313 measures it): R1 of the report, sources there.
Basis marks: pub (published), der (derived here), ours (assumed by us).
"""
import json
import math
import os
import sys

G = 9.81
GRADE, CROSS = 0.15, 0.05          # field.md design case (pub: makers' tracker limits)
ACC = 1.0                          # m/s^2, envelope accel_travel (der, run 099)
SLIP = 0.20                        # 327's working slip (ours)
L, T = 4.6, 1.10                   # wheelbase, track (envelope, der run 140)
H_LADEN, H_EMPTY = 0.80, 0.55      # m, mass-centre height (ours: body 0.20-0.90 m, bay carried ~1.9 m)
TYRE = dict(b=0.165, d=0.58, defl=0.20)   # 327's 6.50-10 (b, d pub class; deflection ours)

with open(os.path.join("interfaces", "rover_envelope.json")) as f:
    DOC = json.load(f)
ENV = {x["name"]: x["value"] for x in DOC["fields"]}
BAY9 = 410.3                       # kg, the envelope's 9-module bay ("410.3 kg on 124 x 3.0")
assert "410.3 kg" in [b for b in DOC["bays"] if b["modules"] == 9][0]["what"]
M_LADEN = ENV["drive_driven_wheel_load"] / (G * math.cos(math.atan(GRADE)))
M_EMPTY = M_LADEN - BAY9

# R1's soils (MPa): what each stands for is in the report's R1 table
SOILS = [
    ("firm (dry or trafficked aisle)", 1.5),
    ("medium (wet, trafficked; 'sufficient')", 0.7),
    ("soft end of design (traffic limit)", 0.5),
    ("327's soft (below the traffic limit)", 0.3),
]
SOFT = 0.5


def brixius(ci_mpa, w, tyre, slip=SLIP, full=True):
    """Gross traction and motion resistance, each a fraction of the wheel load w (N)."""
    b, d, defl = tyre["b"], tyre["d"], tyre["defl"]
    bn = ci_mpa * 1e6 * b * d / w * (1 + 5 * defl) / (1 + 3 * b / d)
    gt = 0.88 * (1 - math.exp(-0.1 * bn)) * (1 - math.exp(-7.5 * slip)) + 0.04
    mr = 1 / bn + 0.04 + (0.5 * slip / math.sqrt(bn) if full else 0.0)
    return bn, gt, mr


def wheel_loads(m, along, across, acc, h, sign=1):
    """Normal loads of the 4 wheels (N) on a slope tan along / tan across, accelerating acc up it.
    sign=+1: climbing (load to the rear, downhill); the lateral transfer goes to the downhill side."""
    k = math.sqrt(1 + along ** 2 + across ** 2)
    n = m * G / k
    fx = m * G * along / k + m * acc          # along-slope force on the mass centre
    fy = m * G * across / k
    dx = fx * h / L / 2                       # per wheel, along
    dy = fy * h / T / 2                       # per wheel, across
    loads = []
    for ax in (-1, 1):          # -1 front (uphill when climbing), +1 rear
        for sd in (-1, 1):      # -1 uphill side, +1 downhill side
            loads.append(n / 4 + ax * dx + sd * dy)
    return n, m * G * along / k, fy, loads


def climb(ci, m=None, along=GRADE, across=CROSS, acc=ACC, h=H_LADEN, tyre=TYRE, full=True, slip=SLIP):
    """Ratio available / needed along the slope for the drive to start (acc) or climb (acc 0)."""
    m = M_LADEN if m is None else m
    n, f_grade, fy, loads = wheel_loads(m, along, across, acc, h)
    gt_x = mr = 0.0
    for w in loads:
        bn, gt, mrr = brixius(ci, w, tyre, slip, full)
        lat = fy * w / n                       # each wheel holds its share of the cross force
        gt_x += math.sqrt(max((gt * w) ** 2 - lat ** 2, 0.0))
        mr += mrr * w
    need = f_grade + mr + m * acc
    bn_mean = brixius(ci, n / 4, tyre, slip, full)[0]
    return dict(ratio=gt_x / need, avail=gt_x / n, need=need / n, bn=bn_mean, mr=mr / n)


def steepest(ci, acc=ACC, **kw):
    """Steepest along grade (tan) the rover starts on (ratio 1), with the 5 % across."""
    lo, hi = 0.0, 1.0
    if climb(ci, along=0.0, acc=acc, **kw)["ratio"] < 1:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if climb(ci, along=mid, acc=acc, **kw)["ratio"] >= 1 else (lo, mid)
    return lo


def brake(ci, m=None, along=GRADE, across=CROSS, dec=ACC, h=H_EMPTY, tyre=TYRE):
    """Empty rover going down: braking force the wheels can give (Brixius's gross traction at 20 %
    skid, assumed equal to driving: ours) against what stopping needs (grade + decel). The soil's
    motion resistance, which helps, is left out (ours, conservative: it acts only while rolling)."""
    m = M_EMPTY if m is None else m
    n, f_grade, fy, loads = wheel_loads(m, along, across, dec, h)   # decelerating downhill loads the front
    gt_x = 0.0
    for w in loads:
        gt = brixius(ci, w, tyre)[1]
        lat = fy * w / n
        gt_x += math.sqrt(max((gt * w) ** 2 - lat ** 2, 0.0))
    need = f_grade + m * dec
    return dict(ratio=gt_x / need, avail=gt_x / n, need=need / n)


def max_dec(ci, **kw):
    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if brake(ci, dec=mid, **kw)["ratio"] >= 1 else (lo, mid)
    return lo


# R3's options (each alone, at the soft end); tyre data are makers' (pub) unless marked
OPTIONS = [
    ("as is: 6.50-10, b 0.165, deflection 0.20 (327, ours)", dict(tyre=TYRE), 0.0,
     "-"),
    ("tyre as stiff as run 128's central 300 kN/m: deflection 0.14 (der)", dict(tyre=dict(TYRE, defl=0.14)), 0.0,
     "not a fix: what the start is if the tyres run hard"),
    ("full width allowed: 6.50-10 at b 0.179 (Camso 10PR)", dict(tyre=dict(TYRE, b=0.179)), 0.0,
     "uses the 180 mm cap's 5.5 mm a side (352)"),
    ("lower inflation: run 128's soil tyre, 150 kN/m: deflection 0.28 (der)", dict(tyre=dict(TYRE, defl=0.28)), 0.0,
     "tyre k 150 kN/m: locked corners 148 kN/m (rover-speed.md); ride is task 365's"),
    ("larger tyre: 6.00-16 8PR (BKT Commander: 175 x 750 mm)", dict(tyre=dict(TYRE, b=0.175, d=0.75)), 25.0,
     "+25 kg is ours; 707 kg a wheel vs 670 kg listed at 30 km/h; +27 % wheel torque (radius 0.357 m); "
     "wheel wells, steer sweep, transport fit unchecked"),
    ("start gently on soft ground: 0.3 m/s^2, not 1.0", dict(acc=0.3), 0.0,
     "a drive rule: ~2.3 s more per uphill start to 2 m/s (der), outside placed_s"),
    ("deflection 0.28 and start gently (0.3 m/s^2)", dict(acc=0.3, tyre=dict(TYRE, defl=0.28)), 0.0,
     "both of the above"),
    ("6.00-16 and deflection 0.25", dict(tyre=dict(TYRE, b=0.175, d=0.75, defl=0.25)), 25.0,
     "both hardware changes"),
]


def fmt_pct(x):
    return "%.1f %%" % (100 * x)


def tables():
    out = []
    p = out.append
    p("masses (envelope, task 362): laden %.1f kg = drive_driven_wheel_load %.0f N / (g cos 15 %%); empty %.1f kg"
      % (M_LADEN, ENV["drive_driven_wheel_load"], M_EMPTY))
    p("")
    p("R2: the laden rover (%.1f kg) on 15 %% along with 5 %% across; Brixius at 20 %% slip; mass centre %.2f m (ours)"
      % (M_LADEN, H_LADEN))
    p("| soil | CI MPa | Bn | gross traction | start needs (1 m/s^2) | start ratio | steady climb needs | climb ratio | 327's form: start / climb |")
    p("|---|---|---|---|---|---|---|---|---|")
    for name, ci in SOILS:
        s = climb(ci)
        c = climb(ci, acc=0.0)
        s0 = climb(ci, across=0.0, h=0.0, full=False)
        c0 = climb(ci, across=0.0, h=0.0, full=False, acc=0.0)
        p("| %s | %.1f | %.1f | %.3f | %.3f | **%.2fx** | %.3f | **%.2fx** | %.2fx / %.2fx |"
          % (name, ci, s["bn"], s["avail"], s["need"], s["ratio"], c["need"], c["ratio"], s0["ratio"], c0["ratio"]))
    p("")
    p("steepest along grade the laden rover starts on, with 5 % across (bisection on the ratio = 1)")
    p("| soil | CI MPa | at 1 m/s^2 (327's start) | at 0.3 m/s^2 | creeping (0 m/s^2, steady climb) |")
    p("|---|---|---|---|---|")
    for name, ci in SOILS:
        p("| %s | %.1f | %s | %s | %s |" % (name, ci, fmt_pct(steepest(ci)), fmt_pct(steepest(ci, acc=0.3)),
                                        fmt_pct(steepest(ci, acc=0.0))))
    p("")
    p("R3: options at the soft end of the design range (CI %.1f MPa), laden, 15 %% along + 5 %% across" % SOFT)
    p("| option | added mass | start ratio (1 m/s^2 unless the option says) | climb ratio | steepest start | what else it changes |")
    p("|---|---|---|---|---|---|")
    for name, kw, kg, note in OPTIONS:
        acc = kw.get("acc", ACC)
        tk = {k: v for k, v in kw.items() if k != "acc"}
        s = climb(SOFT, acc=acc, **tk)
        c = climb(SOFT, acc=0.0, **tk)
        p("| %s | %+.0f kg | %.2fx | %.2fx | %s | %s |"
          % (name, kg, s["ratio"], c["ratio"], fmt_pct(steepest(SOFT, acc=acc, **tk)), note))
    p("")
    p("R4: the empty rover (%.1f kg) going down 15 %% with 5 %% across, braking at 20 %% skid (mass centre %.2f m, ours)"
      % (M_EMPTY, H_EMPTY))
    p("| soil | CI MPa | stop at 1 m/s^2: needs | brakes give | ratio | hold still: ratio | greatest deceleration |")
    p("|---|---|---|---|---|---|---|")
    for name, ci in SOILS:
        b = brake(ci)
        b0 = brake(ci, dec=0.0)
        p("| %s | %.1f | %.3f | %.3f | **%.2fx** | %.2fx | %.2f m/s^2 |"
          % (name, ci, b["need"], b["avail"], b["ratio"], b0["ratio"], max_dec(ci)))
    p("")
    p("sensitivity at the soft end (%.1f MPa), laden start ratio on 15 %% + 5 %%:" % SOFT)
    p("- mass centre 0 / 0.80 / 1.20 m: %.3f / %.3f / %.3f" % tuple(climb(SOFT, h=h)["ratio"] for h in (0.0, 0.8, 1.2)))
    p("- slip 0.15 / 0.20 / 0.30: %.3f / %.3f / %.3f" % tuple(climb(SOFT, slip=s)["ratio"] for s in (0.15, 0.2, 0.3)))
    p("- no cross slope: %.3f; 327's resistance (no slip term): %.3f"
      % (climb(SOFT, across=0.0)["ratio"], climb(SOFT, full=False)["ratio"]))
    p("- cone index that gives a start ratio of 1.00 as is: %.2f MPa; with 6.00-16 + deflection 0.25: %.2f MPa"
      % (ci_for_ratio(1.0), ci_for_ratio(1.0, tyre=OPTIONS[7][1]["tyre"])))
    w = M_LADEN * G * math.cos(math.atan(GRADE)) / 4
    sec_h = (TYRE["d"] - 0.254) / 2           # 6.50-10 section height on a 10 in rim (der)
    defs = [(k, w / (k * 1e3) / sec_h) for k in (150, 300, 500)]
    p("- deflection the published tyre k gives (run 128: 150 / 300 / 500 kN/m) at %.0f N a wheel: %s"
      % (w, " / ".join("%.2f" % x for _, x in defs)))
    p("  start ratio at those deflections: %s (327's 0.20: %.3f)"
      % (" / ".join("%.3f" % climb(SOFT, tyre=dict(TYRE, defl=x))["ratio"] for _, x in defs), climb(SOFT)["ratio"]))
    p("- laden on 0 %% along + 5 %% across at 0.3 MPa: creep ratio %.3f (it cannot move)"
      % climb(0.3, along=0.0, acc=0.0)["ratio"])
    b = brake(SOFT, m=M_LADEN, h=H_LADEN)
    p("- laden (not empty) going down 15 %% + 5 %% at %.1f MPa: stop at 1 m/s^2 %.2fx, greatest deceleration %.2f m/s^2"
      % (SOFT, b["ratio"], max_dec(SOFT, m=M_LADEN, h=H_LADEN)))
    return out


def ci_for_ratio(r, **kw):
    lo, hi = 0.05, 5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if climb(mid, **kw)["ratio"] >= r else (mid, hi)
    return hi


def check(lines):
    bad = []
    # 327's own figures at 327's 2,440 kg, 327's form (no cross slope, equal loads, no slip term)
    for ci, want in ((1.5, 2.03), (0.7, 1.39), (0.3, 0.66)):
        got = climb(ci, m=2440.0, across=0.0, h=0.0, full=False)["ratio"]
        if abs(got - want) > 0.005:
            bad.append("327 at %.1f MPa: %.3f != %.2f" % (ci, got, want))
    # task 362's at 2,828.6 kg (envelope362_output.txt: medium x1.25, soft 0.288 of 0.515)
    s = climb(0.7, across=0.0, h=0.0, full=False)
    if abs(s["ratio"] - 1.25) > 0.005:
        bad.append("362 medium %.3f != 1.25" % s["ratio"])
    s = climb(0.3, across=0.0, h=0.0, full=False)
    if abs(s["avail"] - 0.288) > 0.0005 or abs(s["need"] - 0.515) > 0.0005:
        bad.append("362 soft %.3f of %.3f != 0.515 of 0.288" % (s["need"], s["avail"]))
    if abs(M_LADEN - 2828.6) > 0.1 or abs(M_EMPTY - 2418.3) > 0.1:
        bad.append("masses %.1f / %.1f" % (M_LADEN, M_EMPTY))
    # the figures the report quotes
    for line, want in EXPECT:
        if line not in lines:
            bad.append("missing: " + want)
    return bad


EXPECT = []  # filled from the committed output below (soil367_output.txt) by --check


if __name__ == "__main__":
    lines = tables()
    print("\n".join(lines))
    if "--check" in sys.argv:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "soil367_output.txt")) as f:
            kept = [x.rstrip("\n") for x in f if x.startswith("|") or x.startswith("- ") or x.startswith("  ") or x.startswith("masses")]
        EXPECT[:] = [(x, x) for x in kept]
        bad = check(lines)
        print("check:", "327 and 362 reproduce; output matches soil367_output.txt" if not bad else "FAIL: " + "; ".join(bad))
        sys.exit(1 if bad else 0)
