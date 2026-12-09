#!/usr/bin/env python3
"""How much of each tool's tolerance the platform's own tilt may take (task 398).

Run 344 let the base's changing tilt take 25 % of every tolerance an arm serves (ours). This script
replaces that figure with an error budget per tolerance (R1): every term that uses the tolerance
between the camera's look and the end of the set, each with a value and a basis. From it, the
share the base's own changing tilt may take under worst-case, root-sum-square and the combination
recommended here (R2), and C3 (run 394's lighter skid, on rover_cell_line_m, as 394 scored it)
re-sized at those shares, each class's share on its own arms (R3).

  python3 -I docs/rover-cell-error-budget/budget.py
  python3 -I docs/rover-cell-error-budget/budget.py --check docs/rover-cell-error-budget/README.md
  python3 -I docs/rover-cell-error-budget/budget.py --no-crosstalk     # skip 349's tool (~60 s)

It imports run 394's light_skid.py (and through it skid.py), both unchanged; the per-class share is
applied by this file's own copies of light_skid's arm_mount() and stiff_ratio().
Basis: published (a maker's figure, with its URL), derived (computed here by the stated formula),
ours (an estimate, with its reason).
"""
import argparse
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location(
    "light_skid394", os.path.join(REPO, "docs", "rover-cell-light-skid", "light_skid.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)
sk = ls.sk
LAYOUT = ls.LAYOUT

# --- sources ---------------------------------------------------------------------------------------
URL = dict(
    kr10="https://robodk.com/robot/KUKA/KR-10-R1100-2",
    kr20="https://www.scribd.com/document/607962989/0000321012-EN",
    kr210="https://encycam.com/component-library/kuka-kr_210_r2700-2",
    ur20="https://www.universal-robots.com/manuals/EN/DataSheets/UR20-1750_techsheet_pdf_online/UR20-1750_techsheet_en.pdf",
    zivid="https://www.zivid.com/zivid-2-plus-m60",
    he="https://support.zivid.com/camera/support/unsatisfactory-hand-eye-calibration-results-far-distance.html",
    schunk="https://schunk.com/us/en/p/000000000000324940",
    jinko="https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf",
)

# --- published inputs ------------------------------------------------------------------------------
REPEAT = {"kr10_r1100_2": (0.02, "kr10", "KUKA KR 10 R1100-2: pose repeatability ±0.02 mm (ISO 9283)"),
          "kr20_r1810_2": (0.04, "kr20", "KUKA KR 20 R1810-2 data sheet: ±0.04 mm (ISO 9283)"),
          "kr210_r2700_2": (0.06, "kr210", "KUKA KR 210 R2700-2: ±0.06 mm (ISO 9283; KUKA's figure as listed)"),
          "ur20": (0.10, "ur20", "UR20 tech sheet: pose repeatability ±0.1 mm (ISO 9283)")}
TRUENESS = 0.002       # Zivid 2+ M60: dimension trueness > 99.8 % (published)
SPATIAL = 0.24         # mm, Zivid 2+ M60 spatial resolution at 60 cm (published)
HE_T, HE_R, HE_N = 0.270, 0.056, 14   # Zivid's good hand-eye dataset: mean residuals mm, deg, poses (published)
FLOAT_REPEAT = 0.01    # mm, SCHUNK AGE-F-XY-063-1 repeat accuracy (published)
SPACING_TOL = 2.0      # mm, the module's hole rows 1,096 ± 2 along the tube (Jinko, parts.md, published)
SPACING = 1.096        # m
ALPHA_AL = 23.1e-6     # 1/K, aluminium (handbook value)
FALLBACK = 3.65        # mm, the joint along the tube with 292's 7.1 x 13.5 rail slots (parts.md: 7.3 mm window)

# --- ours ------------------------------------------------------------------------------------------
LOOK = {"rivet": 0.35, "nut": 0.35, "rail": 0.50, "module": 0.20}   # m: look standoff / move to the set
ACC = 0.0006           # the arm's error over a straight move, a share of the move (ours, see README)
OFFSET = 50.0          # mm, how far off the image centre the look leaves the feature (ours)
REL = 30.0             # mm, module flange edge to the rail's feature in one image (ours)
N_EDGE = 100           # edge points a centre is fitted to (ours: a 7 x 9 slot's 32 mm edge at 0.24 mm)
DT_CAL = 5.0           # K, the tool chain's change since hand-eye calibration over a shift (ours)
CHAIN = {"rivet": 0.20, "nut": 0.20, "rail": 0.30}   # m, aluminium between camera and tool point (ours)
DT_MODULE = 2.0        # K, the rail station's error in the module frames' temperature (ours)
K_CUPS = 100.0         # N/mm, four vacuum cups' lateral stiffness (ours; Schmalz publishes none)
K_ARM = {"kr10_r1100_2": 1000.0, "kr20_r1810_2": 2000.0, "ur20": 1000.0}  # N/mm at the tool (ours)
F_FEED = 50.0          # N, the nutrunner's feed along the tube on the held rail (ours)


def handeye(d):
    """mm at the target: the hand-eye solution's standard error (mean residual / sqrt(poses)), its
    translation plus its rotation times the standoff (derived from Zivid's published dataset)."""
    return HE_T / math.sqrt(HE_N) + math.radians(HE_R) / math.sqrt(HE_N) * d * 1e3


def fit():
    """mm: a feature's centre fitted to N edge points, each within one spatial resolution step."""
    return SPATIAL / math.sqrt(N_EDGE / 4.0)


def rivet_push():
    return sk.rivet_capture()["f_lat"]


def T(name, value, basis, kind, who=""):
    """A budget row: kind sys (systematic, same at a hole every bay), rnd (random), xt (cross-talk),
    base (the base's own changing tilt, solved for)."""
    return dict(name=name, v=value, basis=basis, kind=kind, who=who)


def arm_terms(cls, model, who):
    """Rows common to an arm that looks with its own wrist camera, then moves to the set."""
    rep, src, what = REPEAT[model]
    d = LOOK[cls]
    he = handeye(d)
    return [
        T("arm pose repeatability", rep, "published: %s (%s)" % (what, URL[src]), "rnd", who),
        T("hand-eye calibration (camera to flange)", he,
          "derived: Zivid's good dataset, mean residuals %.3f mm and %.3f° over %d poses (%s): %.3f/√%d + %.3f°/√%d × %.2f m standoff (ours)" % (
              HE_T, HE_R, HE_N, URL["he"], HE_T, HE_N, HE_R, HE_N, d), "sys", who),
        T("arm's error over the look-to-set move", ACC * d * 1e3,
          "ours: %.2f %% of a %.2f m straight move; the maker publishes repeatability only, an uncalibrated arm's absolute error is ~0.5-1 mm over its envelope" % (ACC * 100, d), "sys", who),
        T("camera trueness at the feature", TRUENESS * OFFSET,
          "derived: (1 - 99.8 %%) × %.0f mm off the image centre (trueness: %s; offset ours)" % (OFFSET, URL["zivid"]), "sys", who),
        T("camera's fit of the feature's centre", fit(),
          "derived: %.2f mm resolution (%s) / √(%d/4) edge points a side (count ours)" % (SPATIAL, URL["zivid"], N_EDGE), "rnd", who),
    ]


def thermal(cls, who):
    L = CHAIN[cls]
    return T("thermal: camera-to-tool chain since calibration", ALPHA_AL * L * DT_CAL * 1e3,
             "derived: 23.1e-6/K × %.2f m aluminium × %.0f K (length and ΔT ours; over the look-to-set seconds ≈ 0)" % (L, DT_CAL), "sys", who)


def budgets(xt, model_of, rail_model=None):
    """{key: dict(tol, rows, bases)}: every tolerance a base serves on line M. xt: cross-talk mm per class."""
    rail_model = rail_model or model_of["rail"]
    cap = sk.rivet_capture()
    out = {}
    # 1. the rivet's tip into the passage (381: ±1.40, the float's capture)
    m = model_of["rivet"]
    rows = arm_terms("rivet", m, "rivet arm") + [
        T("rivet in the nose (body in the nose bore, pin in the jaws)", 0.15,
          "ours: Huck publishes no runout for nose 99-3305; a 6.6 mm body in its bore", "rnd", "rivet arm"),
        T("slot edges against the seen passage (frame and rail slots)", 0.10,
          "ours: punched/laser-cut edges and the frame slot seen through the rail's", "rnd", "parts"),
        T("float's return to centre", FLOAT_REPEAT, "published: SCHUNK AGE-F-XY-063-1 repeat accuracy ±0.01 mm (%s)" % URL["schunk"], "rnd", "rivet arm"),
        T("float's friction", 0.0, "ours: its 12 N spring preload (published) re-centres it; SCHUNK publishes no friction; any rest is in its repeat accuracy", "rnd", "rivet arm"),
        T("arm compliance under the tip's side force", rivet_push() / K_ARM[m],
          "derived: %.1f N (381: the float's spring at the capture) / %.0f N/mm (arm at the tool, ours)" % (rivet_push(), K_ARM[m]), "rnd", "rivet arm"),
        thermal("rivet", "rivet arm"),
        T("cross-talk: the KR 210 moving during the insertion", xt["rivet"],
          "derived: 349's crosstalk.py on C3's skids at 25 %, 100 MN/m³", "xt", "base"),
        T("the base's own changing tilt", None, "solved for: what is left", "base", "base")]
    out["rivet"] = dict(tol=cap["allow"] * 1e3, rows=rows, classes=["rivet"],
                        what="rivet's tip into the slots' least passage, ±%.2f mm (381: the float's capture)" % (cap["allow"] * 1e3))
    # 2. the module-to-rail joint along the tube (287/381: ±1.40, rail set and module set both use it)
    def joint(rail_m):
        rows = [T("module's hole rows 1,096 ± 2, split between its two joints", SPACING_TOL / 2.0,
                  "published: Jinko EAGLE G7B drawing, 1,096 ± 2 (bay/sources.md S18, %s); /2 derived: the module centred on its two rails" % URL["jinko"], "rnd", "parts"),
                T("module's spacing at the day's temperature", ALPHA_AL * SPACING / 2.0 * DT_MODULE * 1e3,
                  "derived: 23.1e-6/K × 1.096 m / 2 × %.0f K (ours: the rail station scales its pitch to the frames' temperature; at ±20 K unscaled 0.25 mm)" % DT_MODULE, "sys", "parts"),
                T("tube hole pitch beyond the tab's play", 0.0,
                  "ours: the tab's ±0.93 mm play in its Ø14 hole (parts.md, derived) takes a predrilled pitch error within it", "rnd", "parts"),
                T("rail slot against the rail's gripped faces", 0.10, "ours: our part, laser-cut", "rnd", "parts")]
        rows += arm_terms("rail", rail_m, "rail arm")
        rows += [T("rail in its gripper", 0.05, "ours: the jaws centre the rail along the tube", "rnd", "rail arm"),
                 T("arm compliance under the nutrunner's feed", F_FEED / K_ARM[rail_m],
                   "derived: %.0f N feed / %.0f N/mm (both ours)" % (F_FEED, K_ARM[rail_m]), "rnd", "rail arm"),
                 thermal("rail", "rail arm"),
                 T("cross-talk on the rail arm: the KR 210 moving during the hold", xt["rail"],
                   "derived: 349's crosstalk.py on C3's skids at 25 %, 100 MN/m³", "xt", "base"),
                 T("the rail arm's base: own changing tilt", None, "solved for", "base", "rail")]
        rep, src, what = REPEAT["kr210_r2700_2"]
        rows += [T("arm pose repeatability", rep, "published: %s (%s)" % (what, URL[src]), "rnd", "KR 210"),
                 T("arm's error over the approach leg", ACC * LOOK["module"] * 1e3,
                   "ours: %.2f %% of a %.2f m approach; the look sees flange and rail in one image, so hand-eye and the arm's absolute error cancel (ours)" % (ACC * 100, LOOK["module"]), "sys", "KR 210"),
                 T("camera trueness between flange and rail", TRUENESS * REL,
                   "derived: (1 - 99.8 %%) × %.0f mm flange to rail feature (%s; distance ours)" % (REL, URL["zivid"]), "sys", "KR 210"),
                 T("camera's fit of flange and rail edges", fit() * math.sqrt(2),
                   "derived: two fits as above, √2 × %.3f" % fit(), "rnd", "KR 210"),
                 T("module hole against its flange's seen edge", 0.20, "ours: Jinko publishes the rows' spacing only", "rnd", "parts"),
                 T("gripper compliance under the tack rivet's side force", rivet_push() / K_CUPS,
                   "derived: %.1f N (381) / %.0f N/mm cups (ours)" % (rivet_push(), K_CUPS), "rnd", "KR 210"),
                 T("thermal over the stop (KR 210 chain)", 0.0,
                   "ours: the look sees module and rail together; the chain's drift between look and set (seconds) ≈ 0", "sys", "KR 210"),
                 T("cross-talk on the KR 210: the small arms moving", xt["module"],
                   "derived: the KR 20/KR 10's changing moment (344's scaled rule) × C3's pad compliance × 2.701 m reach", "xt", "base"),
                 T("the KR 210's base: own changing tilt", None, "solved for", "base", "module")]
        return rows
    out["joint"] = dict(tol=sk.SET_TOL * 1e3, rows=joint(rail_model), classes=["rail", "module"],
                        what="module's frame slot over the rail's along the tube, ±1.40 mm (287's slots; rail set and module set share it)")
    out["joint_ur20"] = dict(tol=sk.SET_TOL * 1e3, rows=joint("ur20"), classes=["rail", "module"],
                             what="the same joint with UR20 rail arms (run 391)")
    # 3. the nut (344: ±1.00, ours)
    m = model_of["nut"]
    rows = arm_terms("nut", m, "nut arm") + [
        T("nut on its bolt (seen by the look)", 0.0, "ours: the camera sees the nut itself", "rnd", "parts"),
        thermal("nut", "nut arm"),
        T("cross-talk on the nut arms", xt["nut"], "derived: 349's crosstalk.py on C3 (381: 0.00 mm)", "xt", "base"),
        T("the base's own changing tilt", None, "solved for", "base", "nut")]
    out["nut"] = dict(tol=1.00, rows=rows, classes=["nut"], what="socket onto the strap's M8 nut, ±1.00 mm (344, ours)")
    return out


def shares(b):
    """The base room per method, mm, split equally between the bases a tolerance has."""
    tol = b["tol"]
    o = [r["v"] for r in b["rows"] if r["kind"] in ("sys", "rnd")]
    x = sum(r["v"] for r in b["rows"] if r["kind"] == "xt")
    lin, rss = sum(o), math.sqrt(sum(v * v for v in o))
    n = len(b["classes"])
    wc = (tol - lin - x) / n
    left = tol * tol - rss * rss - x * x
    rs = math.sqrt(left / n) if left > 0 else -math.sqrt(-left / n)
    hy = (tol - rss - x) / n
    return dict(lin=lin, rss=rss, xt=x, wc=wc, rs=rs, hy=hy, tol=tol)


# --- R3: C3 at per-class shares --------------------------------------------------------------------
SHARES = {}


def share_of(cls):
    return SHARES.get(cls["key"], sk.SHARE)


def arm_mount(arm, r_in, r_out, c_pad, deck, max_depth):
    """light_skid.arm_mount with the arm's class's own share."""
    cls = arm["cls"]
    mk_max = sk.loads(arm["model"])["mk"][1]
    al = sk.allowable(cls, c_pad)
    best = None
    for p in ls.peds_at(arm["model"], arm["z"], deck):
        c_tool = (share_of(cls) * cls["tol"] - p["dh"]) / al["reach"] / al["dm"]
        c_mem = c_tool - c_pad - p["c"]
        if c_mem <= 0:
            continue
        mb = sk.members_for(arm["x"], p["side"], mk_max, c_mem, r_in, r_out, max_depth)
        if mb is None:
            continue
        kg = p["total"] + 2 * mb[1] * sk.W_SKID * mb[0]["kg_m"]
        if best is None or kg < best[0]:
            best = (kg, p, mb[0], mb[1])
    if best is None:
        return None
    _, p, sh, pairs = best
    rot, _, vert = sk.mount_unit(arm["x"], p["side"], r_in, r_out)
    return dict(ped=p, sh=sh, pairs=pairs, c_mem=rot / (sk.E * sh["I"]) / pairs, vert=vert / (sk.E * sh["I"]) / pairs)


def stiff_ratio(d, arm):
    tool, _ = _stiff(d, arm)
    return tool, share_of(arm["cls"]) * arm["cls"]["tol"]


_stiff = ls.stiff_ratio
ls.arm_mount = arm_mount
ls.stiff_ratio = stiff_ratio
C3 = next(c for c in ls.CONCEPTS if c["key"] == "C3")


def c3(layout, shares_):
    SHARES.clear()
    SHARES.update(shares_)
    r = {k: ls.best(layout, k, C3) for k in "ab"}
    if any(r[k] is None for k in "ab"):
        return None, None
    return r, sum(r[k]["total"] + r[k]["peds"] for k in "ab")


def own_at_tool(r, key):
    return max((stiff_ratio(r[k], a)[0] * 1e3 for k in "ab" for a in r[k]["arms"] if a["cls"]["key"] == key), default=0.0)


def xt_of(layout, r, crosstalk):
    """Cross-talk mm per class on skids r: 349's tool at 100 MN/m³ (rivet, rail, nut); the KR 210's from
    the small arms' changing moments through the pad (derived)."""
    out = {"rivet": 0.0, "rail": 0.0, "nut": 0.0}
    if crosstalk:
        masses = {k: r[k]["total"] + r[k]["peds"] + sk.rows_load(LAYOUT, k) for k in "ab"}
        x = sk.crosstalk(LAYOUT, r, masses, pads=(100,))
        for c in out:
            if (c, 100) in x:
                out[c] = x[(c, 100)][0] * 1e3
    else:
        out.update(rivet=0.37, rail=0.20, nut=0.0)   # C3 at 25 % (394's margins table)
    small = [a for a in r["a"]["arms"] if a["cls"]["key"] in ("rail", "rivet")]
    dm = max(sk.loads(a["model"])["mk"][0] - sk.loads(a["model"])["ms"] for a in small)
    out["module"] = dm * r["a"]["c_pad"] * sk.ARMS["kr210_r2700_2"]["reach"] * 1e3
    return out


# --- markdown --------------------------------------------------------------------------------------
def md_budget(key, b):
    s = shares(b)
    out = ["<!-- budget-%s -->" % key, "| Term | Who | Value ±mm | Kind | Basis |", "|---|---|---|---|---|"]
    for r in b["rows"]:
        if r["kind"] == "base":
            out.append("| **%s** | %s | (solved) | base | %s |" % (r["name"], r["who"], r["basis"]))
        else:
            out.append("| %s | %s | %.3f | %s | %s |" % (r["name"], r["who"], r["v"], r["kind"], r["basis"]))
    out.append("| tolerance | | ±%.2f | | sum of the others %.3f, their RSS %.3f, cross-talk %.3f |" % (s["tol"], s["lin"], s["rss"], s["xt"]))
    return out


def md_shares(bs):
    out = ["<!-- shares -->",
           "| Tolerance | Class(es) | ±mm | Others: sum / RSS | Cross-talk | Base room each, mm: worst-case / RSS / recommended (base + cross-talk linear, others RSS) | Share: worst-case / RSS / recommended | Largest term (mm) |",
           "|---|---|---|---|---|---|---|---|"]
    for key, b in bs.items():
        s = shares(b)
        big = max((r for r in b["rows"] if r["kind"] != "base"), key=lambda r: r["v"])
        out.append("| %s | %s | %.2f | %.3f / %.3f | %.3f | %.3f / %.3f / %.3f | %.1f %% / %.1f %% / %.1f %% | %s (%.3f, %s) |" % (
            key, " + ".join(b["classes"]), s["tol"], s["lin"], s["rss"], s["xt"], s["wc"], s["rs"], s["hy"],
            100 * s["wc"] / s["tol"], 100 * s["rs"] / s["tol"], 100 * s["hy"] / s["tol"], big["name"], big["v"], big["basis"].split(":")[0]))
    return out


def md_sens(bs):
    """The recommended method's base room each (mm) with every 'ours' row scaled, and the joint at 292's slot."""
    out = ["<!-- sens -->", "| Case | rivet | joint (each base) | nut |", "|---|---|---|---|"]
    for f in (0.0, 0.5, 1.0, 2.0):
        row = []
        for key in ("rivet", "joint", "nut"):
            b = dict(bs[key], rows=[dict(r, v=r["v"] * f) if r["basis"].startswith("ours") else r for r in bs[key]["rows"]])
            row.append("%.3f mm (%.0f %%)" % (shares(b)["hy"], 100 * shares(b)["hy"] / b["tol"]))
        out.append("| every 'ours' row x%.1f | %s |" % (f, " | ".join(row)))
    b = dict(bs["joint"], rows=[r for r in bs["joint"]["rows"] if not r["name"].startswith("module's hole rows")])
    out.append("| joint with the module's spacing term at 0 | - | %.3f mm (%.0f %%) | - |" % (shares(b)["hy"], 100 * shares(b)["hy"] / 1.40))
    b = dict(bs["joint"], tol=FALLBACK)
    out.append("| joint at 292's fallback slots (±%.2f mm) | - | %.3f mm (%.0f %% of 1.40) | - |" % (FALLBACK, shares(b)["hy"], 100 * shares(b)["hy"] / 1.40))
    need = shares(bs["joint"])["rss"] + shares(bs["joint"])["xt"] + 2 * 0.25 * 1.40
    out.append("| joint tolerance that closes with 25 %% (0.35 mm) at each base | - | ±%.2f mm needed | - |" % need)
    return out


def basis_count(bs):
    n = {"published": 0, "derived": 0, "ours": 0, "solved": 0}
    for key in ("rivet", "joint", "nut"):
        for r in bs[key]["rows"]:
            n[r["basis"].split(":")[0].split(" ")[0]] += 1
    return n


def fmt(x):
    return "no skid meets" if x is None else format(x, ",.1f")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None, help="README whose tables must match")
    ap.add_argument("--no-crosstalk", action="store_true", help="skip 349's cross-talk runs (~60 s)")
    a = ap.parse_args()
    layout = json.load(open(os.path.join(REPO, "rover_cell", "layouts", LAYOUT + ".json")))
    ls._LAYOUT = layout
    sk.adopt_381(LAYOUT)
    for c in sk.CLASSES:
        models = {x["model"] for x in layout["arms"] if x["name"].startswith(c["prefix"])}
        if len(models) == 1:
            c["model"] = models.pop()
    model_of = {c["key"]: c["model"] for c in sk.CLASSES}
    cross = not a.no_crosstalk

    r25, m25 = c3(layout, {})
    xt25 = xt_of(layout, r25, cross)
    bs = budgets(xt25, model_of)
    sh = {key: shares(b) for key, b in bs.items()}
    tol = {c["key"]: c["tol"] * 1e3 for c in sk.CLASSES}

    def per_class(method):
        d = {}
        for key in ("rivet", "joint", "nut"):
            for c in bs[key]["classes"]:
                d[c] = max(sh[key][method], 0.0) / tol[c]
        return d
    wc, rs, hy = per_class("wc"), per_class("rs"), per_class("hy")
    # Recommended: the budget's own combination, rounded down to 5 %, where the tolerance closes with
    # the base at >= 5 %; where it does not (R6), the class keeps 25 % until its tolerance is fixed.
    rec, held = {}, []
    for c, v in hy.items():
        if v >= 0.05:
            rec[c] = math.floor(v * 20 + 1e-9) / 20.0
        else:
            rec[c] = 0.25
            held.append(c)
    fb = dict(bs["joint"], tol=FALLBACK)
    fbs = dict(rec, rail=math.floor(shares(fb)["hy"] / 1.40 * 20 + 1e-9) / 20.0)
    fbs["module"] = fbs["rail"]
    runs = [("25 % every class (394)", {c: 0.25 for c in tol}), ("worst-case", wc), ("RSS", rs),
            ("budget's own (recommended method, unrounded)", hy),
            ("recommended, the joint at 292's fallback slots", fbs), ("**recommended**", rec)]
    masses = []
    rec_r = None
    for label, s in runs:
        r, m = c3(layout, s)
        masses.append((label, s, m))
        if label == "**recommended**":
            rec_r = r
    out = md_shares(bs)
    out += ["", "<!-- masses -->",
            "| Shares | rivet | rail | module | nut | C3 skids + pedestals kg | vs 25 % |", "|---|---|---|---|---|---|---|"]
    for label, s, m in masses:
        out.append("| %s | %s | %s |" % (label, " | ".join("%.1f %%" % (100 * s.get(c, 0.25)) for c in ("rivet", "rail", "module", "nut")),
                                         fmt(m) + (" | %+.1f" % (m - m25) if m is not None else " | -")))
    # margins at the recommended shares, and the budgets' closure with the cross-talk on that skid
    xtr = xt_of(layout, rec_r, cross)
    marg = []
    for k in "ab":
        for arm in rec_r[k]["arms"]:
            t, s = stiff_ratio(rec_r[k], arm)
            marg.append((1 - t / s, "%s arms' own changing tilt at the tool (skid %s), share %.0f %%" % (arm["cls"]["key"], k, 100 * share_of(arm["cls"])),
                         "%.3f mm" % (t * 1e3), "%.3f mm" % (s * 1e3)))
        rsh, st, case, defl = rec_r[k]["runner"]
        marg.append((1 - st / rec_r[k]["allow"], "skid %s's runner %s, '%s'" % (k, rsh["name"], case), "%.0f MPa" % (st / 1e6), "%.0f MPa" % (rec_r[k]["allow"] / 1e6)))
        marg.append((1 - defl / (sk.L_SKID / sk.DEFL), "skid %s's runner deflection on its ends" % k, "%.1f mm" % (defl * 1e3), "%.1f mm" % (sk.L_SKID / sk.DEFL * 1e3)))
    bsr = budgets(xtr, model_of)
    for key in ("rivet", "joint", "nut"):
        s = shares(bsr[key])
        own = sum(own_at_tool(rec_r, c) for c in bsr[key]["classes"])
        used = own + s["xt"] + s["rss"]
        marg.append((1 - used / s["tol"], "%s budget closed (own %.3f + cross-talk %.3f + others' RSS %.3f)" % (key, own, s["xt"], s["rss"]),
                     "%.3f mm" % used, "%.2f mm" % s["tol"]))
    seen, rows = set(), []
    for f, what, v, lim in sorted(marg):
        if (what, v) in seen:
            continue
        seen.add((what, v))
        rows.append("| %s | %s | %s | %.3f |" % (what, v, lim, f))
    out += ["", "<!-- margins -->", "| Margin at the recommended shares | Value | Limit | Fraction left |", "|---|---|---|---|"] + rows[:6]
    blocks = [md_budget(k, b) for k, b in bs.items()] + [out, md_sens(bs)]
    text = "\n\n".join("\n".join(b) for b in blocks)
    n = basis_count(bs)
    summary = ["C3 at 25 %% every class: %s kg (394: 3,503.4)" % fmt(m25),
               "recommended shares: %s; held at 25 %% (tolerance does not close, R6): %s" % (
                   ", ".join("%s %.0f %%" % (c, 100 * v) for c, v in sorted(rec.items())), ", ".join(held) or "none"),
               "C3 at the recommended shares: %s kg (%+.1f)" % (fmt(masses[-1][2]), masses[-1][2] - m25),
               "rows by basis (rivet, joint, nut tables): published %d, derived %d, ours %d, solved %d" % (
                   n["published"], n["derived"], n["ours"], n["solved"])]
    if abs(m25 - 3503.4) > 0.05:
        summary.append("C3 AT 25 % DOES NOT REPRODUCE 394's 3,503.4 kg")
    if a.check:
        readme = open(a.check).read()
        missing = [blk for blk in text.split("\n\n") if blk.strip() and blk.strip() not in readme]
        print("\n".join(summary))
        if missing or abs(m25 - 3503.4) > 0.05:
            print(text)
            sys.exit("README tables differ from budget.py: %d of %d blocks" % (len(missing), len(text.split("\n\n"))))
        print("README tables: match (%d blocks)" % len(text.split("\n\n")))
        return
    print(text)
    print()
    print("\n".join(summary))


if __name__ == "__main__":
    main()
