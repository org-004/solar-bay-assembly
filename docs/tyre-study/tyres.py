"""Task 497: stock catalogue tyres for the rover against the mud, and what each costs the rover and the cell.

From the repository's root (numpy and scipy; the clone needs run 370's, 365's, 352's and 360's commits fetched, as
docs/rover-field-speed/pothole379.py says):

  python3 -I docs/tyre-study/tyres.py rover              # R3: ride, drive, battery, mass for each tyre -> rover.json
                                                         # (~25 min on 4 cores; TYRES_CACHE=<file> keeps the ride runs)
  python3 -I docs/tyre-study/tyres.py mud MAIN DATA      # R2: 470's chain and the site model at MAIN -> mud.json
                                                         # (MAIN: a checkout of main; DATA: site/weather/weather.sh DATA)
  python3 -I docs/tyre-study/tyres.py cell CHECKER       # R4: the chosen line's checker on scratch envelopes -> cell.json
                                                         # (CHECKER: a copy of check_layout's runfiles _main, the binary
                                                         # at ../check_layout; ~3 min a call, one at a time)
  python3 -I docs/tyre-study/tyres.py transport MAIN     # R5: trucks (tools/video/transport.py) and the cell's lane
                                                         # -> transport.json (MAIN's envelope is restored after)
  python3 -I docs/tyre-study/tyres.py                    # prints every table from tyres.json and the recorded runs
  python3 -I docs/tyre-study/tyres.py --check            # exit 0 only if README.md holds every table printed

Nothing is modelled anew. The ride is run 370's model through task 379's pothole379.py with each wheel's radius, section,
unsprung mass, stiffness and peak load bound, as the trial (hauler-rover, docs/rover-hauler/hauler.py) ran the 12-16.5;
the drive and battery are task 362's sizing through task 379's envelope379.drive_at; the mud is task 470's chain
(docs/site-mud/mud_470.py on org/470-find-what-would-win-back) and the site model's run_case on main with mud_days at the
tyre's threshold; the cell is check_layout on the chosen line with the wheel figures of a scratch envelope.
Basis marks: pub, der, ours.
"""
import contextlib
import copy
import importlib.util
import io
import json
import math
import os
import pickle
import re
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "docs", "tyre-study")
G, IN, LB, PSI = 9.81, 0.0254, 0.45359237, 6894.757
CAT = json.load(open(os.path.join(HERE, "tyres.json")))
TYRES = CAT["tyres"]
TODAY = TYRES[0]["id"]
TRIAL = "ss_12165"
GATE = 2600.0                            # kg, one rover without its bay (the manager's gate)
BAY9 = 410.3                             # kg, the bay of 9 (envelope)
BEFORE = 2457.5                          # kg, mass_counted on main
GRADE_KG_BEFORE = 732.0                  # kg, the downhill wheel on 15 % at 2,867.8 kg laden (377, scaled as the trial)
SOFT, CHECK = 285 / 325, 350 / 325       # ours: the trial's stiffness spread about its design point
WB, TRACK, BODY_W, BODY_L = 4.60, 1.10, 1.29, 5.20
def chosen_line():
    """The chosen line: the rover_cell/versions/ file whose status is chosen (its name is the layout's)."""
    d = os.path.join(ROOT, "rover_cell", "versions")
    names = [f[:-5] for f in sorted(os.listdir(d)) if f.endswith(".json") and json.load(open(os.path.join(d, f))).get("status") == "chosen"]
    assert len(names) == 1, names
    return names[0]


LINE = chosen_line()
C16 = 0.050                              # m, the least clearance the checker asks (C16)


def jload(name):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else {}


def jsave(name, obj):
    with open(os.path.join(HERE, name), "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.write("\n")


# ---------------------------------------------------------------- the catalogue: loads, stiffness, wheel (pub / der)
def loads_kg(t):
    """{pressure in the table's unit: kg} of the row that holds 7.2 km/h."""
    if "loads" in t:
        return {float(p): float(v) for p, v in t["loads"].items()}
    return {float(p): v * LB for p, v in t["loads_lb"].items()}


def load_at(t, p):
    L = sorted(loads_kg(t).items())
    for (p0, v0), (p1, v1) in zip(L, L[1:]):
        if p0 <= p <= p1:
            return v0 + (v1 - v0) * (p - p0) / (p1 - p0)
    return dict(L)[p]


def pressure_for(t, need_kg):
    """The lowest pressure the table lists whose load carries need_kg; None if none does."""
    for p, v in sorted(loads_kg(t).items()):
        if v >= need_kg and p >= t.get("p_min", 0.0):
            return p
    return None


def section_h(t):
    return (t["od_mm"] - t["rim_d_in"] * 25.4) / 2e3


def rim_fit():
    pts = [(4.0 * 16.0, 10.0), (9.0 * 15.3, 14.2), (9.75 * 16.5, 17.3)]   # T377, BH_RIM_9153, SPX
    n = len(pts); sx = sum(x for x, _ in pts); sy = sum(y for _, y in pts)
    sxx = sum(x * x for x, _ in pts); sxy = sum(x * y for x, y in pts)
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return (sy - b * sx) / n, b


RIM_A, RIM_B = rim_fit()


def rim_kg(t):
    return t["rim_kg"] if t.get("rim_kg") is not None else round(RIM_A + RIM_B * t["rim_w_in"] * t["rim_d_in"], 1)


def wheel_kg(t):
    if t["id"] == TODAY:
        return 25.0                       # the envelope's 25 kg a wheel (tyre 12.0 + rim 10.0 + 3.0, task 379)
    return round(t["tyre_kg"] + rim_kg(t) + 3.0, 2)   # + 3.0 kg hub adaptor, bolts, valve (ours, as tasks 379 and the trial)


def defl_ratios_ref():
    """Each tyre's deflection over its section height at its published static loaded radius (der)."""
    out = {}
    for t in TYRES:
        if t.get("slr_mm"):
            out[t["id"]] = (t["od_mm"] / 2 - t["slr_mm"]) / 1e3 / section_h(t)
    return out


def k_at(t, p):
    """Vertical stiffness kN/m at pressure p (der): the secant at the published static loaded radius and its load,
    scaled to p by the table's own load ratio (a load table holds the deflection), as tasks 377 and the trial did."""
    if t.get("slr_mm"):
        k_ref = t["slr_kg"] * G / ((t["od_mm"] / 2 - t["slr_mm"]) / 1e3)
        return k_ref * load_at(t, p) / load_at(t, float(t["slr_p"])) / 1e3
    # no loaded radius published (the turf tyre): the median of the others' deflection ratios at their own rows,
    # at the 40 km/h driving load of the table's highest pressure (der, stated)
    r = sorted(defl_ratios_ref().values())[len(defl_ratios_ref()) // 2]
    p_top = max(float(x) for x in t["load40"])
    k_ref = t["load40"][f"{p_top:g}"] * G / (r * section_h(t))
    return k_ref * load_at(t, p) / load_at(t, p_top) / 1e3


def ks(t, p):
    if "k_kN_m" in t:
        return tuple(t["k_kN_m"])
    k = k_at(t, p)
    return (int(round(k * SOFT)), int(round(k)), int(round(k * CHECK)))


def peak_kg(t, p):
    if t["id"] == TODAY:
        return 1288.0                     # task 379 (ISO 7867-2's 0 km/h bound, 230 % of the A8 rating; run 377)
    if "load40" in t:
        return t["peak_factor"] * t["load40"][f"{p:g}"]
    if t["unit"] == "psi":                # Titan: the stationary allowance over the table's load at this pressure
        return t["peak_factor"] * load_at(t, p)
    return t["peak_factor"] * t["slr_kg"] * load_at(t, p) / load_at(t, float(t["slr_p"]))   # 230 % of the A8 load


def r_roll(t):
    if t["id"] == TODAY:
        return 0.349                      # the envelope's tyre_rolling_radius (task 379: 2,194 mm / 2 pi, rounded)
    return round(t["rc_mm"] / 1e3 / (2 * math.pi), 4)


def size_of(t):
    od = t["od_mm"] / 1e3
    if t["id"] == TODAY:
        return dict(width=BODY_W, length=BODY_L, raise_m=0.0, clear=0.20, mi_width=0.18)   # the envelope's figures
    return dict(width=round(max(BODY_W, TRACK + t["width_mm"] / 1e3), 3), length=round(max(BODY_L, WB + od), 3),
                raise_m=round((od - 0.728) / 2, 4), clear=round(0.20 + (od - 0.728) / 2, 4), mi_width=t["width_mm"] / 1e3)


# ---------------------------------------------------------------- R3: the rover
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    argv, sys.argv = sys.argv, sys.argv[:1]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return m


def stage_rover():
    Q = _load(os.path.join(ROOT, "docs", "rover-field-speed", "pothole379.py"), "pothole379")
    E = _load(os.path.join(ROOT, "docs", "rover-drive", "envelope379.py"), "envelope379")
    L = E.L
    from multiprocessing import Pool
    F0, Z0 = 1.25, 0.25                  # the strut as it is (task 379)
    HALF0, STEP_MM = Q.STROKE_HALF, 5

    def drive(t, stroke_kg, tag):
        dm = E.DM + 4 * (wheel_kg(t) - 25.0) + stroke_kg
        N = E.drive_at(r_roll(t), dm, f"envelope362_at_{tag}")
        mu = wheel_kg(t) + N.BILL["gear"] + N.D.PMS_KG + 5.0
        fields = {k: N.rounded(k, v) for k, v in N.FIELDS.items()}
        susp = round(L.SUSP_BEFORE + L.MASS_B + stroke_kg, 1)
        frame = round(310.0 + 4 * (wheel_kg(t) - 25.0), 1)
        counted = round(1500.0 + 91.0 + fields["drive_added_mass_max"] + 3.642 + susp + fields["battery_added_mass"]
                        + frame + 12.5, 1)
        return dict(N=N, m_ride=N.M_ROVER, mu=mu, fields=fields, susp=susp, frame=frame, counted=counted)

    def tyre_damp(k):
        return 0.14 + (0.10 - 0.14) * (min(max(k, 150), 300) - 150) / 150   # run 128's, as task 379 (0.10 above 300)

    plan = {}
    for t in TYRES:
        d0 = drive(t, 0.0, t["id"] + "_0")
        need = GRADE_KG_BEFORE * (d0["counted"] + BAY9) / (BEFORE + BAY9)
        p = pressure_for(t, need)
        if p is None:
            plan[t["id"]] = dict(d0=d0, p=None, need=need)
            continue
        K = ks(t, p)
        for k in K:
            Q.S.TYRES.setdefault(k, tyre_damp(k))
        Q.VARIANTS[t["id"]] = dict(r_wheel=t["od_mm"] / 2e3, m=d0["m_ride"], mu=d0["mu"], section=section_h(t),
                                   peak_kg=peak_kg(t, p), label=t["name"])
        plan[t["id"]] = dict(d0=d0, p=p, need=need, K=K)
    cache = os.environ.get("TYRES_CACHE")
    res = pickle.load(open(cache, "rb")) if cache and os.path.exists(cache) else {}
    jobs = {j for i, x in plan.items() if x["p"] is not None for k in x["K"] for j in Q.cfg_jobs(i, F0, Z0, k)}
    todo = sorted(jobs - set(res), key=repr)
    if todo:
        with Pool(min(int(os.environ.get("TYRES_WORKERS", "4")), os.cpu_count() or 1)) as pool:
            for n, (a, r) in enumerate(pool.imap_unordered(Q.job, todo, chunksize=1), 1):
                res[a] = r
                if n % 100 == 0 or n == len(todo):
                    print(f"tyres: {n} / {len(todo)} ride runs", file=sys.stderr, flush=True)
                    if cache:
                        pickle.dump(res, open(cache, "wb"))
    out = {}
    for t in TYRES:
        x = plan[t["id"]]
        if x["p"] is None:
            out[t["id"]] = dict(pressure=None, need_kg=round(x["need"], 1), counted=x["d0"]["counted"],
                                why=f"no pressure in the table carries {x['need']:.0f} kg")
            continue
        ev = {k: Q.evaluate(res, t["id"], F0, Z0, k) for k in x["K"]}
        worst = max(e["total"] for e in ev.values())
        half = max(HALF0, math.ceil(worst * 1e3 / STEP_MM) * STEP_MM / 1e3)
        add_mm = round((half - HALF0) * 1e3)
        stroke_kg = add_mm * Q.KG_PER_MM_HALF
        d1 = drive(t, stroke_kg, t["id"])
        m_gap = d1["m_ride"] - x["d0"]["m_ride"]   # the ride ran at the mass before the stroke's (small unless the stroke grows far)
        holds = {k: (not e["bad_long"] and e["total"] <= half + 1e-9) for k, e in ev.items()}
        other = sorted({b for e in ev.values() for b in e["bad_long"] if b != "stroke"})
        N, B, Sn = d1["N"], d1["N"].BILL, d1["N"].S_NEW
        p = x["p"]
        laden = d1["counted"] + BAY9
        k_d = x["K"][1]
        defl = laden * G / 4 / (k_d * 1e3)
        rows = []
        for k, e in ev.items():
            r = e["r"]
            rows.append(dict(k=k, holds_100=not e["bad"], hold_v=Q.fmt_hold(e["hold"]), wmin_kN=round(r["wmin"] / 1e3, 2),
                             peak_kg=round(r["wmax"] / G), tube_MPa=round(r["sig"] / 1e6, 1),
                             travel_mm=round(r["travel"] * 1e3, 1), lean_mm=round(e["lean"] * 1e3, 1),
                             total_mm=round(e["total"] * 1e3, 1), tyre_defl_mm=round(r["tyre_defl"] * 1e3),
                             rim_mm=round(Q.P.RIM_HIT * section_h(t) * 1e3), bad=e["bad"], bad_long=e["bad_long"]))
        out[t["id"]] = dict(
            pressure=p, unit=t["unit"], need_kg=round(GRADE_KG_BEFORE * laden / (BEFORE + BAY9), 1),
            load_kg=round(load_at(t, p), 1), pressure_ok=load_at(t, p) >= GRADE_KG_BEFORE * laden / (BEFORE + BAY9),
            k=list(x["K"]), peak_bound_kg=round(peak_kg(t, p)), ride=rows, worst_mm=round(worst * 1e3, 1),
            half_mm=round(half * 1e3), add_mm=add_mm, stroke_kg=round(stroke_kg, 2), holds=all(holds.values()) and not other,
            other_limits=other, wheel_kg=wheel_kg(t), rim_kg=rim_kg(t), r_roll=r_roll(t),
            start_N=round(Sn["start"], 1), torque_Nm=round(Sn["torque"], 1), ratio=round(B["ratio"], 1),
            motor_cont=round(B["t_m_cont"], 1), motor_peak=round(B["t_m_peak"], 1), motor_fits=bool(B["ok"]),
            p_peak=round(B["p_peak"]), p_cont=round(B["p_cont"]), drive_kg=d1["fields"]["drive_added_mass_max"],
            battery_kg=d1["fields"]["battery_added_mass"], cells_parallel=int(N.FIELDS["battery_cells_parallel"]),
            susp_kg=d1["susp"], frame_kg=d1["frame"], counted=d1["counted"], margin=round(GATE - d1["counted"], 1),
            unsprung=round(d1["mu"], 1), m_ride=round(x["d0"]["m_ride"], 1), m_gap=round(m_gap, 1),
            defl_mm=round(defl * 1e3, 1), defl_ratio=round(defl / section_h(t), 3),
            drive_power_peak=d1["fields"]["drive_power_peak"])
    jsave("rover.json", out)
    print(json.dumps({i: (o.get("counted"), o.get("half_mm"), o.get("holds")) for i, o in out.items()}))


# ---------------------------------------------------------------- R2: the mud (task 470's chain, main's site model)
def stage_mud(main, data):
    rov = jload("rover.json")
    sys.path.insert(0, os.path.join(main, "site"))
    with contextlib.redirect_stdout(io.StringIO()):
        import site_inputs
        import site_run
    wpy = os.path.join(main, "site", "weather", "weather.py")
    g = {"__file__": wpy, "__name__": "wp"}
    argv, sys.argv = sys.argv, [wpy, os.path.join(data, "hours.json")]
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(wpy).read(), wpy, "exec"), g)
    sys.argv = argv
    rows, win, stopped = g["rows"], g["win"], g["stopped"]
    ww = [r for r in rows if r["work"]]
    base = win["reference"]["share"]
    vals = [(r["sm"], stopped(r)) for r in ww]

    def share(thr):
        return sum(1 for v, s in vals if v > thr and not s) / len(vals) / (1 - base)
    M = dict(wp=0.151, fc=0.347, sat=0.439)

    def to_model(th, wp, fc, sat):
        if th <= fc:
            return M["wp"] + (th - wp) / (fc - wp) * (M["fc"] - M["wp"])
        return M["fc"] + (min(th, sat) - fc) / (sat - fc) * (M["sat"] - M["fc"])

    def mc_limit(psi, c1=15.506, c2=3.530):
        return math.exp((c1 - math.log(psi)) / c2)
    pts = {}
    for line in open(os.path.join(HERE, "slga_bomen.txt")):
        a = line.split()
        if a[0].split("_")[1] != "ev":
            continue
        pts.setdefault(a[0][5:8], {})[a[1]] = [float(v) for v in a[2:]]

    def lay(k, i):
        return (pts[k]["000_005"][i] + pts[k]["005_015"][i]) / 2
    PTS = [(lay("bdw", i), lay("l15", i) / 100, lay("dul", i) / 100) for i in range(9)]

    def equiv(target):
        lo_, hi_ = 0.15, 0.50
        while hi_ - lo_ > 1e-5:
            m = (lo_ + hi_) / 2
            (lo_, hi_) = (m, hi_) if share(m) > target else (lo_, m)
        return (lo_ + hi_) / 2

    def chain(psi):
        mc = mc_limit(psi)
        thr = [to_model(mc / 100 * bd, ll, dul, 1 - bd / 2.65) for bd, ll, dul in PTS]
        s = sum(share(x) for x in thr) / 9
        t_ = round(equiv(s), 3)
        return mc, t_, share(t_)

    def weight_factor(X):
        if X < 2.0:
            return 0.553 * X
        if X <= 13.5:
            return 0.033 * X + 1.050
        if X <= 20.0:
            return 0.142 * X - 0.420
        return 0.278 * X - 3.115

    def mi_wheeled(mass, width, od, clear, power, n_tyres=4, n_axles=2):
        W = mass * 2.20462262
        kips = W / 1000
        w_in = width * 39.3700787
        cpf = W / (w_in * (od * 39.3700787 / 2) * n_tyres)
        ef = 1.00 if power / 745.7 / (W / 2000) >= 10 else 1.05
        return (cpf * weight_factor(kips / n_axles) / ((10 + w_in) / 100) + kips / n_tyres - clear * 39.3700787 / 10) * ef

    def vci50(mi):
        return 25.2 + 0.454 * mi if mi > 40 else 28.23 + 0.43 * mi - 92.67 / (mi + 3.67)
    inp0 = site_inputs.read(main)
    env = {f["name"]: f["value"] for f in json.load(open(os.path.join(main, "interfaces", "rover_envelope.json")))["fields"]}
    D0 = env["tyre_deflection_ratio"]
    cache = jload("mud.json")
    out = {}
    base_main = site_run.run_case(inp0)["modules_per_day"]
    for t in TYRES:
        r = rov[t["id"]]
        if r.get("pressure") is None:
            out[t["id"]] = dict(why=r.get("why"))
            continue
        sz = size_of(t)
        laden = r["counted"] + BAY9
        if t["id"] == TODAY:
            laden, power, ratio = env["mass_counted"] + BAY9, env["drive_power_peak"], D0
        else:
            power, ratio = r["drive_power_peak"], r["defl_ratio"]
        mi = mi_wheeled(laden, sz["mi_width"], t["od_mm"] / 1e3, sz["clear"], power)
        v_mi = vci50(mi)
        v = v_mi * (D0 / ratio) ** 0.5    # 470's pressure term (ANAMOB eq. 7b, required RCI ~ (h / delta)^0.5)
        mc, thr, loss = chain(v)
        key = f"{t['id']}|{thr}|{sz['length']}|{sz['width']}"
        if cache.get(t["id"], {}).get("key") == key:
            mpd = cache[t["id"]]["modules_a_day"]
        else:
            inp = copy.deepcopy(inp0)
            inp["rover"]["length"], inp["rover"]["width"] = sz["length"], sz["width"]
            mpd = site_run.run_case(inp, overrides={"mud_days": loss})["modules_per_day"]
        out[t["id"]] = dict(key=key, laden=round(laden, 1), mi=round(mi, 1), vci50_mi=round(v_mi, 1),
                            defl_ratio=ratio, vci50=round(v, 1), mc=round(mc, 2), threshold=thr, loss=round(loss, 4),
                            length=sz["length"], width=sz["width"], modules_a_day=round(mpd, 1))
        if t["id"] != TODAY:   # R8: the body kept at today's height (axles raised in the body): clearance 0.20 m
            mi8 = mi_wheeled(laden, sz["mi_width"], t["od_mm"] / 1e3, 0.20, power)
            v8 = vci50(mi8) * (D0 / ratio) ** 0.5
            _, thr8, loss8 = chain(v8)
            k8 = f"{key}|kept|{thr8}"
            if cache.get(t["id"], {}).get("kept", {}).get("key") == k8:
                mpd8 = cache[t["id"]]["kept"]["modules_a_day"]
            elif thr8 == thr:
                mpd8 = mpd
            else:
                inp = copy.deepcopy(inp0)
                inp["rover"]["length"], inp["rover"]["width"] = sz["length"], sz["width"]
                mpd8 = site_run.run_case(inp, overrides={"mud_days": loss8})["modules_per_day"]
            out[t["id"]]["kept"] = dict(key=k8, mi=round(mi8, 1), vci50=round(v8, 1), threshold=thr8, loss=round(loss8, 4),
                                        modules_a_day=round(mpd8, 1))
        print(t["id"], out[t["id"]], file=sys.stderr, flush=True)
    out["_main"] = dict(modules_a_day=round(base_main, 1), mud_days=inp0["operations"]["mud_days"]["value"]
                        if isinstance(inp0.get("operations", {}).get("mud_days"), dict) else None, D0=D0)
    jsave("mud.json", out)


# ---------------------------------------------------------------- R4: the cell
def run_checker(ckdir, od, width):
    env = json.load(open(os.path.join(ROOT, "interfaces", "rover_envelope.json")))
    for f in env["fields"]:
        if f["name"] == "tyre_outside_diameter":
            f["value"] = od
        if f["name"] == "tyre_section_width_max":
            f["value"] = width
    d = tempfile.mkdtemp(prefix="tyre_env_")
    path = os.path.join(d, "rover_envelope.json")
    json.dump(env, open(path, "w"))
    rep = os.path.join(d, "report.json")
    subprocess.run([os.path.join(ckdir, "..", "check_layout"), LINE, "--report-out", rep], cwd=ckdir,
                   env=dict(os.environ, ENVELOPE_PATH=path), capture_output=True, text=True)
    rows = json.load(open(rep))["report"]["rows"]
    bad = [r for r in rows if not r.get("pass", True)]
    return dict(line=LINE, od=od, width=width, rows=len(rows), failed=len(bad),
                fails=[dict(check=r["check"], item=r["item"], arm=r["arm"], figure=round(r["figure"], 4), unit=r["unit"],
                            limit=r["limit"], what=r["detail"].split(";")[0][:160]) for r in bad])


def stage_cell(ckdir):
    out = jload("cell.json")
    todo = [(t["id"], t["od_mm"] / 1e3, t["width_mm"] / 1e3) for t in TYRES]
    todo[0] = (TODAY, 0.728, 0.18)                          # main's envelope as it is
    todo.append(("trial_envelope", 0.853, 0.300))           # the trial's envelope figures
    for i, od, w in todo:
        if i in out and out[i]["od"] == od and out[i]["width"] == w and out[i].get("line") == LINE:
            continue
        out[i] = run_checker(ckdir, od, w)
        print(i, out[i]["failed"], "failed of", out[i]["rows"], file=sys.stderr, flush=True)
        jsave("cell.json", out)
    # the largest diameter (at today's width) and width (at today's diameter) that pass unchanged: bisection, 5 mm
    for axis in ("od", "width"):
        key = f"_largest_{axis}"
        if key in out and out[key].get("line") == LINE:
            continue
        lo, hi = (0.728, 0.853) if axis == "od" else (0.18, 0.40)
        tried = []
        while hi - lo > 0.005 + 1e-9:
            mid = round((lo + hi) / 2, 4)
            r = run_checker(ckdir, mid if axis == "od" else 0.728, mid if axis == "width" else 0.18)
            tried.append((mid, r["failed"]))
            print(axis, mid, r["failed"], file=sys.stderr, flush=True)
            lo, hi = (mid, hi) if r["failed"] == 0 else (lo, mid)
        out[key] = dict(line=LINE, passes=lo, fails=hi, tried=tried)
        jsave("cell.json", out)


# ---------------------------------------------------------------- R5: the trailers and the lane
def stage_transport(main):
    """tools/video/transport.py --figures at MAIN with the envelope's size, height and mass set to each tyre's (the
    file is restored after); the chosen line's lane against width + 2 x (0.10 + 0.0125 + 0.015) (the envelope's rule)."""
    rov = jload("rover.json")
    envp = os.path.join(main, "interfaces", "rover_envelope.json")
    orig = open(envp).read()
    lane = json.load(open(os.path.join(main, "rover_cell", "layouts", LINE + ".json")))["rover_lane"]
    out = {"_lane": dict(width_m=lane["width_m"], width_lo_m=lane["width_lo_m"])}
    try:
        for t in TYRES:
            r = rov.get(t["id"], {})
            if r.get("pressure") is None:
                continue
            sz = size_of(t)
            env = json.loads(orig)
            if t["id"] != TODAY:
                val = dict(length=sz["length"], width=sz["width"], height=round(0.85 + sz["raise_m"], 4),
                           ground_clearance=sz["clear"], tyre_outside_diameter=t["od_mm"] / 1e3,
                           tube_axis_height_min=round(0.912 + sz["raise_m"], 4), mass_counted=r["counted"],
                           drive_force_start=round(r["start_N"]))
                for f in env["fields"]:
                    if f["name"] in val:
                        f["value"] = val[f["name"]]
            with open(envp, "w") as fh:
                json.dump(env, fh, indent=1)
            fig = json.loads(subprocess.run([sys.executable, "-I", "tools/video/transport.py", "--figures"], cwd=main,
                                            capture_output=True, text=True, check=True).stdout)
            rv = fig["rovers"]
            m = rv["trucks"][0]["margins"]
            tight = sorted(m, key=lambda k: m[k]["margin"] / abs(m[k]["limit"]))[:3]
            tight += [k for k in ("deck side", "gap along", "deck end") if k not in tight]
            out[t["id"]] = dict(rigs=rv["count"], per_load=rv["per_load"], way=rv["way"],
                                tight={k: [m[k]["figure"], m[k]["limit"], m[k]["unit"]] for k in tight},
                                lane_need=round(sz["width"] + 2 * (0.10 + 0.0125 + 0.015), 3))
            print(t["id"], out[t["id"]], file=sys.stderr)
    finally:
        with open(envp, "w") as fh:
            fh.write(orig)
    jsave("transport.json", out)


def parse_sweep(path):
    """A placement_sweep --mix --sweep printout: per bay within, median and p95 release seconds, the entry's median,
    the limits passed and the worst net axial joint force."""
    if not os.path.exists(path):
        return None
    txt = open(path).read()
    out = {}
    for m in re.finditer(r"measure sweep bay (\d+) draws (\d+) seed \d+ counted (\d+) within (\d+) median_s ([\d.]+) p95_s ([\d.]+)", txt):
        out[m.group(1)] = dict(draws=int(m.group(2)), within=int(m.group(4)), median_s=float(m.group(5)), p95_s=float(m.group(6)))
    ent = re.findall(r"entry driven \(all draws\): seconds median ([\d.]+) p95 ([\d.]+) max ([\d.]+)", txt)
    over = re.findall(r"over its limit in (\d+) of (\d+) draws: ([^\n]*)", txt)
    ax = [int(x) for x in re.findall(r"net axial joint force \(N\)\s+(\d+)", txt)]
    for i, b in enumerate(("9", "8")):
        if b in out and i < len(ent):
            out[b]["entry_median_s"] = float(ent[i][0])
    out["over"] = [f"{a} of {b}: {c.strip()}" for a, b, c in over]
    site = re.search(r"site index ([\d.]+) \(place -?[\d.]+, ([^),]*)", txt)
    out["table"] = f"{site.group(1)} ({site.group(2).replace('sensed: the model at ', '')})" if site else ""
    out["axial_max_N"] = ax
    return out


def parse_draw(path):
    txt = open(path).read()
    f9 = re.search(r"net axial joint force max (\d+) N \(limit (\d+)\) in ([\w.]+)", txt)
    site = re.search(r"sensed roll ([\d.]+) Hz zeta [\d.]+, pitch ([\d.]+) Hz[^:]*: site index ([\d.]+) \(place [\d.]+, ([^)]*)\)", txt)
    sh = re.search(r"shaper across \(Hz\)\s+([\d.]+)", txt)
    return dict(force=int(f9.group(1)), limit=int(f9.group(2)), phase=f9.group(3), roll=site.group(1), pitch=site.group(2),
                index=site.group(3), table=site.group(4).split(",")[0], across=sh.group(1))


R5_IDS = ("aw305_260_16", "aw305_340_16")
R5_MORE = [("aw305_260_16", "aw305_260_16_k140", ", the scene's tyre at 140 kN/m"),
           ("aw305_260_16_p16", "aw305_260_16_p16_k170", ", the scene's tyre at 170 kN/m"),
           ("aw305_340_16", "aw305_340_16_k307", ", the scene's tyre at 307 kN/m"),
           ("aw305_260_16", "aw305_260_16_kept", ", R8: body at today's height"),
           ("af302_180", "af302_180_k215", ", control: the scene's tyre at today's 215 kN/m")]
R6_RUNS = (("main", "main's envelope"), ("trial", "the trial's envelope"), ("cradles_only", "main + the trial's cradles' range"),
           ("body_only", "main + the trial's body box (length, width, height, clearance)"), ("length_only", "main + length 5.453 m"),
           ("width_only", "main + width 1.40 m"), ("height_only", "main + height and clearance +62.5 mm"),
           ("length_height", "main + length and height (no width)"))


# ---------------------------------------------------------------- the tables
def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def fmt_p(t, p):
    return "-" if p is None else (f"{p:g} psi ({p * PSI / 1e5:.2f} bar)" if t["unit"] == "psi" else f"{p:g} bar")


def tables():
    rov, mud, cell = jload("rover.json"), jload("mud.json"), jload("cell.json")
    src = CAT["sources"]
    out = []
    # R1
    rows = []
    for t in TYRES:
        L = sorted(loads_kg(t).items())
        rows.append((t["name"], t["kind"], f"{t['od_mm']:.0f}", f"{t['width_mm']:.0f}",
                     f"{t['tyre_kg']:.1f} ({src[t['tyre_kg_src']]['basis']})" if t["id"] != TODAY else "12.0 (pub, 377)",
                     f"{t['rim']}, {rim_kg(t):.1f} ({src[t['rim_kg_src']]['basis'] if t.get('rim_kg') is not None else 'ours, fit'})",
                     f"{L[0][1]:,.0f} at {L[0][0]:g} to {L[-1][1]:,.0f} at {L[-1][0]:g} {t['unit']}",
                     t["speed"], t["tread"], f"{t['source']} p. {t['page']}"))
    out.append(("r1_sources", md(("sheet", "what", "link", "basis"),
                                 [(k, v["what"], v["url"], v["basis"]) for k, v in src.items()])))
    out.append(("r1_quotes", md(("tyre", "the line read (PDF page)"),
                                [(t["name"], f"{t['quote']} (p. {t['page']})") for t in TYRES])))
    out.append(("r1", md(("tyre", "kind", "OD mm", "width mm", "tyre kg", "wheel, kg", "load kg (lowest to highest pressure)",
                          "load row holds to", "tread", "sheet"), rows)))
    # R2 + R3 summary per tyre
    rows = []
    base = mud.get(TODAY, {}).get("modules_a_day")
    for t in TYRES:
        r, m = rov.get(t["id"], {}), mud.get(t["id"], {})
        if r.get("pressure") is None:
            rows.append((t["name"], "-", r.get("why", "not run"), "", "", "", "", "", ""))
            continue
        rows.append((t["name"], f"{fmt_p(t, r['pressure'])}: {r['load_kg']:,.0f} kg for {r['need_kg']:,.0f}",
                     " / ".join(str(k) for k in r["k"]), f"{r['defl_ratio']:.3f}" if t["id"] != TODAY else "0.203 (envelope)",
                     f"{m.get('mi', 0):.1f}", f"{m.get('vci50_mi', 0):.1f} -> {m.get('vci50', 0):.1f}",
                     f"{m.get('threshold', 0):.3f} ({100 * m.get('loss', 0):.2f} %)", f"{m.get('modules_a_day', 0):.1f}",
                     f"{m.get('modules_a_day', 0) - base:+.1f} ({100 * (m.get('modules_a_day', 0) / base - 1):+.1f} %)" if base else ""))
    out.append(("r2", md(("tyre", "running pressure (load for the downhill wheel on 15 %)", "stiffness kN/m soft / design / check (der)",
                          "laden deflection / section", "MI", "VCI50 psi: by MI -> with the pressure term", "mud threshold (hours lost)",
                          "modules a day (site model)", "against today"), rows)))
    rows = []
    for t in TYRES:
        r = rov.get(t["id"], {})
        if r.get("pressure") is None:
            continue
        worst = max(r["ride"], key=lambda x: x["total_mm"])
        rows.append((t["name"], f"{r['wheel_kg']:.1f}", f"{r['unsprung']:.1f}",
                     ("**yes**" if r["holds"] else "no") + (f" ({', '.join(r['other_limits'])})" if r["other_limits"] else ""),
                     f"{worst['total_mm']:.1f} -> {r['half_mm']} (+{r['add_mm']}, +{r['stroke_kg']:.1f} kg)",
                     f"{min(x['wmin_kN'] for x in r['ride']):.2f}", f"{max(x['peak_kg'] for x in r['ride']):,} / {r['peak_bound_kg']:,}",
                     f"{max(x['tube_MPa'] for x in r['ride']):.1f}",
                     f"{r['torque_Nm']:.0f} N m, {r['ratio']:.1f}:1, {'fits' if r['motor_fits'] else 'DOES NOT FIT'}",
                     f"{r['drive_kg']:.1f}", f"{r['battery_kg']:.1f} ({r['cells_parallel']}p)", f"**{r['counted']:,.1f}** ({r['margin']:+.1f})"))
    out.append(("r3", md(("tyre", "wheel kg", "unsprung a corner kg", "holds 2.0 m/s (design ground + pothole)",
                          "strut travel worst mm -> half-stroke mm", "least wheel load kN", "peak tyre kg / bound", "tube MPa (174)",
                          "drive: wheel torque, gear, motor", "drive kg", "battery kg", "mass_counted kg (to 2,600)"), rows)))
    # R4
    rows = []
    for t in TYRES:
        c = cell.get(t["id"])
        if not c:
            continue
        rows.append((t["name"], f"{c['od'] * 1e3:.0f} x {c['width'] * 1e3:.0f}", "**passes**" if c["failed"] == 0 else f"fails {c['failed']} of {c['rows']}",
                     cell_where(c)))
    if "trial_envelope" in cell:
        c = cell["trial_envelope"]
        rows.append(("the trial's envelope (12-16.5, 853 x 300)", "853 x 300", "**passes**" if c["failed"] == 0 else f"fails {c['failed']} of {c['rows']}", cell_where(c)))
    out.append(("r4", md(("tyre", "wheel box OD x width mm", f"the chosen line's checker ({LINE})", "where it fails (arm, station: least clearance, to move)"), rows)))
    lim = []
    for axis, lab in (("od", "diameter (at 180 mm wide)"), ("width", "width (at 728 mm diameter)")):
        x = cell.get(f"_largest_{axis}")
        if x:
            lim.append(f"- largest {lab} that passes unchanged: {x['passes'] * 1e3:.0f} mm (fails at {x['fails'] * 1e3:.0f} mm)")
    out.append(("r4_limits", "\n".join(lim) or "- not run"))
    # R5
    rec = parse_sweep(os.path.join(ROOT, "field_placement", "records", "mix_sweep.txt"))
    tr = jload("transport.json")
    rows = []
    lane = tr.get("_lane", {})
    for i, f_, lab in [(TODAY, None, " (main's record)")] + [(i, i, "") for i in R5_IDS] + R5_MORE:
        t = [x for x in TYRES if x["id"] == i][0]
        sw_ = rec if f_ is None and i == TODAY else parse_sweep(os.path.join(HERE, "sweeps", f"r5_{f_}.txt"))
        sz, x = size_of(t), tr.get(i, {})
        if not sw_ or "9" not in sw_:
            rows.append((t["name"] + lab, "not run", "", "", "", "", ""))
            continue
        tt = x.get("tight", {})
        rows.append((t["name"] + lab,
                     f"{sw_['9']['within']} / {sw_['8']['within']} of {sw_['9']['draws']}",
                     f"{sw_['9']['median_s']:.3f} / {sw_['8']['median_s']:.3f} (p95 {sw_['9']['p95_s']:.3f} / {sw_['8']['p95_s']:.3f})",
                     f"{sw_['9'].get('entry_median_s', 0):.3f} / {sw_['8'].get('entry_median_s', 0):.3f}",
                     ("; ".join(sw_["over"]) or "-") + f"; site index {sw_['table']}",
                     f"{sz['width']:.3f} x {sz['length']:.3f} m; lane needs {x.get('lane_need', 0):.3f} of {lane.get('width_lo_m', 0):.3f} m",
                     f"{x.get('rigs')} rigs of {x.get('per_load')} ({x.get('way')}); deck side {tt.get('deck side', [0])[0] * 1e3:.0f} mm, "
                     f"gap along {tt.get('gap along', [0])[0] * 1e3:.0f} mm (50), climb {tt.get('climb', [0, 0])[0]:.1f} of {tt.get('climb', [0, 0])[1]:.2f} deg"
                     if x else ""))
    out.append(("r5", md(("tyre", "bays within every limit, 9 / 8", "release s median 9 / 8", "entry s median 9 / 8", "limits left; the shapers' table",
                          "size over the tyres; the chosen line's lane", "trailers (tools/video/transport.py)"), rows)))
    # R6
    rows = []
    for v, lab in R6_RUNS:
        pth = os.path.join(HERE, "sweeps", f"r6_draw62_{v}.txt")
        if not os.path.exists(pth):
            continue
        d = parse_draw(pth)
        rows.append((lab, f"{d['roll']} / {d['pitch']}", f"{d['index']} ({d['table']})", d["across"],
                     f"**{d['force']:,}** in {d['phase']}" if d["force"] > d["limit"] else f"{d['force']:,} in {d['phase']}"))
    out.append(("r6", md(("draw 62, --mix --seed 1 --draw 62", "first release: sensed roll / pitch Hz (unladen)",
                          "site index (the table the shapers take)", "the 9's across shaper Hz", "the 9's net axial joint force N (1,500)"), rows)))
    # R7
    rows = []
    for t in TYRES:
        r, m, c = rov.get(t["id"], {}), mud.get(t["id"], {}), cell.get(t["id"], {})
        if r.get("pressure") is None:
            rows.append((t["name"], "-", "-", "cannot carry the rover", "", "", ""))
            continue
        breaks = []
        if not r["holds"]:
            breaks.append("ride: " + (", ".join(r["other_limits"]) or "stroke"))
        elif r["add_mm"]:
            breaks.append(f"strut +{r['add_mm']} mm")
        if r["margin"] < 0:
            breaks.append(f"over the 2,600 kg gate by {-r['margin']:.1f} kg")
        if c.get("failed"):
            breaks.append(f"cell checker: {c['failed']} rows")
        x = jload("transport.json").get(t["id"], {})
        if x and x["lane_need"] > jload("transport.json")["_lane"]["width_lo_m"]:
            breaks.append("the cell's lane")
        if x and x["rigs"] != 5:
            breaks.append(f"{x['rigs']} trailer rigs")
        for lab, pth in own_k_runs(t["id"]):
            sw_ = parse_sweep(pth)
            if sw_ and "9" in sw_ and sw_["9"]["within"] + sw_["8"]["within"] < 200:
                breaks.append(f"placement at its own {lab[1:]} kN/m: {sw_['9']['within'] + sw_['8']['within']} of 200 bays within")
        rows.append((t["name"], fmt_p(t, r["pressure"]), f"{m.get('modules_a_day', 0) - base:+.1f} ({100 * (m.get('modules_a_day', 0) / base - 1):+.1f} %)" if base else "",
                     f"{r['margin']:+.1f}", "; ".join(breaks) or "**nothing**",
                     r5_summary(t["id"]),
                     f"{m['kept']['modules_a_day'] - base:+.1f}" if m.get("kept") else "-"))
    out.append(("r7", md(("tyre", "pressure", "modules a day gained", "rover margin kg (2,600)", "what breaks", "placement (R5)",
                          "R8: gained with the body at today's height"), rows)))
    return out


def own_k_runs(i):
    return [(f[len(f"r5_{i}_"):-4], os.path.join(HERE, "sweeps", f)) for f in sorted(os.listdir(os.path.join(HERE, "sweeps")))
            if re.fullmatch(rf"r5_{i}_k\d+\.txt", f)]


def r5_summary(i):
    runs = [(None, os.path.join(ROOT, "field_placement", "records", "mix_sweep.txt") if i == TODAY else
             os.path.join(HERE, "sweeps", f"r5_{i}.txt"))] + own_k_runs(i)
    out = []
    for lab, pth in runs:
        sw_ = parse_sweep(pth)
        if sw_ and "9" in sw_:
            out.append(f"{sw_['9']['within']} + {sw_['8']['within']} of 200 within, release {sw_['9']['median_s']:.2f} / "
                       f"{sw_['8']['median_s']:.2f} s" + (f" (scene's tyre {lab[1:]} kN/m)" if lab else " (scene's tyre 300)"))
    return "; ".join(out) or "-"


def cell_where(c):
    if not c.get("failed"):
        return "-"
    by = {}
    for f in c["fails"]:
        if f["unit"] != "m":
            continue
        m = re.search(r"([a-z]+_arm_[0-9a-z]+)_arm_link_(\d+)", f["what"])
        k = (f["arm"] or (m.group(1) if m else "-"), f"link {m.group(2)}" if m else f["check"])
        by.setdefault(k, []).append(f)
    parts, n_other = [], sum(len(v) for k, v in by.items() if k[0] == "-")
    by = {k: v for k, v in by.items() if k[0] != "-"}
    for (arm, chk), fs in sorted(by.items(), key=lambda kv: min(f["figure"] - f["limit"] for f in kv[1])):
        w = min(fs, key=lambda f: f["figure"] - f["limit"])
        st = sorted({m for f in fs for m in re.findall(r"stage \d+", f["item"])})
        parts.append(f"{arm} {chk} ({len(fs)} rows{', ' + ', '.join(st) if st else ''}): least {w['figure'] * 1e3:+.1f} mm, "
                     f"to move {(w['limit'] - w['figure']) * 1e3:.1f} mm")
    if n_other:
        parts.append(f"and {n_other} rows of the rover's place, gap and ways checks at the same least clearance")
    return "; ".join(parts) or "see cell.json"


def main():
    a = sys.argv[1:]
    if a and a[0] == "rover":
        return stage_rover()
    if a and a[0] == "mud":
        return stage_mud(os.path.abspath(a[1]), os.path.abspath(a[2]))
    if a and a[0] == "transport":
        return stage_transport(os.path.abspath(a[1]))
    if a and a[0] == "cell":
        return stage_cell(os.path.abspath(a[1]))
    out = tables()
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in out)
    print(text)
    if "--check" in a:
        doc = open(os.path.join(HERE, "README.md")).read()
        bad = [k for k, v in out if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        print("\ncheck:", "README.md holds every table" if not bad else "DIFFER: " + ", ".join(bad))
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
