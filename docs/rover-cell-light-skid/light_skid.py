#!/usr/bin/env python3
"""How light a steel skid can be that still survives transport and setting (task 394).

Re-sizes the rover cell's two steel skids and their pedestals on line M's rows (the chosen line N
is scored on them) against every load case that sizes the skid, each with its source, keeping
run 344/381's stiffness allowables, run 386's pad (100 MN/m3) and the 25 % share as they are.
It imports run 325/344/381's model (docs/rover-cell-skids/skid.py, unchanged) and adds:

  * R1: the load cases (road transport, tie-downs, winch-off, kicker rollers, jacks, shims,
    pushes), each published / derived / ours, and what they do to 325's cases and its x1.5;
  * R2: what sets each skid item over 20 kg and its working ratio under its governing case;
  * R3: concepts C0 (today) .. C3, each skid re-sized by the same search over the runner offsets
    the kicker rollers take, now also over the runner's section (the deck drops with a shallower
    runner, the pedestals grow by as much, the members under an arm stay within the runner's
    depth), with each arm's changing tilt at its tool recomputed;
  * R4: the walkway, what it must cover and the lightest aluminium option;
  * R5/R6: the recommendation, its margins, and the bracket for line M's successor (UR20 rail arms).

  python3 -I docs/rover-cell-light-skid/light_skid.py
  python3 -I docs/rover-cell-light-skid/light_skid.py --check docs/rover-cell-light-skid/README.md

Basis: published (a maker's or a code's figure, with its URL), derived (computed here from
published inputs by the stated formula), ours (an estimate with its reasoning).
"""
import argparse
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location("skid325", os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"))
sk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sk)

LAYOUT = "rover_cell_line_m"   # line N is scored on M's rows and has no wrench data (task 394's Context)
G = sk.G
FY = sk.FY
OMEGA_B = 1.67                 # AISC 360-16 ASD, flexure; 0.6 Fy is 325's runner allowable
OMEGA_C = 1.67                 # AISC 360-16 ASD, compression

# --- sources -----------------------------------------------------------------------------------
U = dict(
    cfr102="https://www.law.cornell.edu/cfr/text/49/393.102",
    cfr106="https://www.law.cornell.edu/cfr/text/49/393.106",
    cfr108="https://www.law.cornell.edu/cfr/text/49/393.108",
    cfr110="https://www.law.cornell.edu/cfr/text/49/393.110",
    en12195="https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-e5c0ba0f-9ac1-4063-8bdb-f9cba3db67c7/c/vlkovsky_cargo_2020t15z5_09.pdf",
    landoll440="https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-Trailers-1025.pdf",
    kicker="https://landoll.com/wp-content/uploads/2023/10/Printable-400-KickerRoller-Landoll-Trailers-0223.pdf",
    kuka=sk.KUKA_URL,
    aisc="https://www.aisc.org/publications/steel-construction-manual-resources/16th-ed-steel-construction-manual/aisc-shapes-database-v16.0/",
    aisc360="https://www.aisc.org/globalassets/aisc/publications/standards/a360-16w-rev-june-2019.pdf",
    osha21="https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.21",
    osha28="https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28",
    osha29="https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.29",
    iso14122="https://www.iso.org/standard/61281.html",
    naamm="https://www.mcnichols.com/blog/bar-grating-load-tables-explained",
    md="https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating",
    enerpac="https://uk.rs-online.com/web/p/bottle-jacks/1808510",
)

# --- AISC v16 properties the new checks need (published): Zx in3, ry in, flange tf in -----------
PLASTIC = {"W14x22": (33.2, 1.04), "W14x26": (40.2, 1.08), "W12x14": (17.4, 0.753), "W12x19": (24.7, 0.822),
           "W10x12": (12.6, 0.785), "W10x15": (16.0, 0.810), "W8x10": (8.87, 0.841), "W8x13": (11.4, 0.843),
           "W6x9": (6.23, 0.905), "W6x12": (8.30, 0.918)}
AREA = {"W6x9": 2.68, "W8x10": 2.96, "W10x12": 3.54, "W12x26": 7.65}   # in2
RY_WEAK = {"W6x9": 0.905, "W8x10": 0.841, "W10x12": 0.785, "W12x26": 1.51}
WEB = {"W14x22": (0.230, 0.735), "W14x26": (0.255, 0.820), "W12x14": (0.200, 0.525), "W12x19": (0.235, 0.650),
       "W10x12": (0.190, 0.510), "W10x15": (0.230, 0.560), "W8x10": (0.170, 0.505), "W8x13": (0.230, 0.555),
       "W6x9": (0.170, 0.465), "W6x12": (0.230, 0.530)}   # tw, kdes in (AISC v16, published)
ROLLER_LB = 0.025   # m of bearing on a kicker roller (ours)


def web_ratio(sh, reaction):
    """A runner's web over a kicker roller, interior (AISC 360-16 J10.2, ASD 1.5): x DYN on the reaction."""
    tw, k = (v * 0.0254 for v in WEB[sh["name"]])
    return sk.DYN * reaction / (FY * tw * (5 * k + ROLLER_LB) / 1.5)


RUNNERS = ["W14x22", "W14x26", "W12x14", "W12x19", "W10x12", "W10x15", "W8x10", "W8x13", "W6x9", "W6x12"]
D_W14X22 = sk.shape("W14x22")["d"]


def runner_allow(sh, lb):
    """Allowable bending stress of a runner (Pa): 325's 0.6 Fy, capped by lateral-torsional buckling
    over the unbraced length lb (AISC 360-16 F2: Lp = 1.76 ry sqrt(E/Fy); between Lp and Lr linear
    from Mp to 0.7 Fy Sx; Lr taken as 2 Lp, below AISC's tabulated Lr of these shapes: a lower bound,
    ours; Cb = 1)."""
    zx, ry = PLASTIC[sh["name"]]
    zx *= 0.0254 ** 3
    ry *= 0.0254
    mp = FY * zx
    lp = 1.76 * ry * math.sqrt(sk.E / FY)
    lr = 2 * lp
    if lb <= lp:
        mn = mp
    else:
        mn = max(0.7 * FY * sh["S"], mp - (mp - 0.7 * FY * sh["S"]) * min(1.0, (lb - lp) / (lr - lp)))
    return min(sk.ALLOW, mn / OMEGA_B / sh["S"]), lp


def column_allow(name, length):
    """Allowable axial compression (N) of a W shape buckling about its weak axis (AISC 360-16 E3)."""
    a = AREA[name] * 0.0254 ** 2
    r = RY_WEAK[name] * 0.0254
    fe = math.pi ** 2 * sk.E / (length / r) ** 2
    fcr = 0.658 ** (FY / fe) * FY if FY / fe <= 2.25 else 0.877 * fe
    return fcr * a / OMEGA_C


# --- R1: the load cases ------------------------------------------------------------------------
WINCH_LB = 20000.0          # Landoll 440/455 sheet 2025: 20,000 lb winch, 30,000 lb planetary option
WINCH_N = WINCH_LB * 4.448
PADEYE_FACTOR = 2.0         # 325's x2 on the winch line for padeyes (ours)
BRIDLE_DEG = 30.0           # each bridle leg off the winch line (ours: a 2-leg bridle to the runners' padeyes)
LOAD_ANGLE = 6.5            # deg, Landoll 440 (published)
MU_GRAVEL = 0.6             # steel runner dragged on gravel (ours)
MU_ROLLER = 0.05            # on the kicker rollers (ours)
ROLLER_N = 10000 * 4.448    # Landoll kicker roller, each (published)
JACK_KN = 10 * 9.81         # Enerpac GBJ010S, 10 t, 131 mm closed, 62 mm stroke, 5.0 kg (published, RS)
JACK_KG, JACK_CLOSED = 5.0, 0.131
CHAIN_WLL_LB = 6600.0       # 3/8 in grade 70 chain (49 CFR 393.108 table, published)
ACC = dict(fwd=0.8, rear=0.5, lat=0.5, up=0.2)   # 49 CFR 393.102 (a)(1), (b) (published); EN 12195-1 the same, 0.6 tipping
CG_STOWED = {"kr210_r2700_2": 0.60, "kr20_r1810_2": 0.40, "kr10_r1100_2": 0.25, "ur20": 0.30}  # m over the base (ours)
PSF100 = 100 * 47.88        # Pa, NAAMM's walkway load (published)


def transit_ratio(arm, ped_kg, deck):
    """0.8 g forward on a stowed arm and its pedestal: the moment at the deck against the mount's
    strength case (321's 1.5 M(k max) within Fy)."""
    ld = sk.loads(arm["model"])
    h = arm["z"] - deck
    m = ACC["fwd"] * G * (sk.ARMS[arm["model"]]["mass"] * (h + CG_STOWED[arm["model"]]) + ped_kg * h / 2)
    return m, m / (sk.GAMMA * ld["mk"][1])


# --- concepts ----------------------------------------------------------------------------------
FIT_TODAY = [("winch/tow padeyes, both ends of each runner (89 kN winch line, x2)", 15.0, 4, "ours (325): 20,000 lb winch line x2"),
             ("runner nose plates (sled ends, 30 deg)", 12.0, 4, "ours (325)"),
             ("levelling screw jacks: M42 screw, welded nut block, 300 mm foot", 20.0, 6, "ours (325)"),
             ("push-screw lugs for trimming (M36 screw against a stop)", 8.0, 4, "ours (325)"),
             ("transport tie-down rings", 3.0, 8, "ours (325)"),
             ("edge angle L3x3x1/4, both long sides", 7.29 * 6.058, 2, "derived: AISC 4.9 lb/ft x 6.058 m")]
FOOT_KG = 0.30 * 0.30 * 0.012 * 7850   # a jack's foot plate on gravel (derived: 0.30 m square, 12 mm)
FIT_LIGHT = [FIT_TODAY[0], FIT_TODAY[1],
             ("bottle jacks Enerpac GBJ010S 10 t (131 mm closed) with 0.30 m foot plates, a removable set of 6 shared by both skids (half here)",
              JACK_KG + FOOT_KG, 3, "published %.1f kg (RS 180-8510) + derived plate %.1f kg" % (JACK_KG, FOOT_KG)),
             ("jacking lugs welded to the runners", 3.0, 6, "ours"),
             FIT_TODAY[3],
             ("transport tie-down rings (4: 49 CFR 393.110 needs 3 for 19.9 ft)", 3.0, 4, "ours a ring; count published"),
             ("edge angle L2x2x3/16, both long sides", 3.63 * 6.058, 2, "derived: AISC 2.44 lb/ft x 6.058 m")]
GRATINGS = {  # name, kg/m2, bar I (m4) per bar, bar depth m, pitch m, basis
    "rect": ("aluminium 19-4 swaged 1-1/4 x 3/16 in", 3.20 * 4.8824),
    "ibar": ("aluminium 19-4 swaged I-bar 1-1/4 x 1/4 in (19AI4)", 2.38 * 4.8824),
    "ibar1": ("aluminium 19-4 swaged I-bar 1 x 1/4 in (19AI4)", 2.00 * 4.8824),
}


def bar_props(key):
    """One bearing bar: (I m4, depth m). Rectangular bar exact; an I-bar's I is bounded below by a
    rectangle of its area (its area from Metals Depot's weight less the rectangular grating's cross
    bars: derived; a maker's load table would give more)."""
    if key == "rect":
        t, h = 0.1875 * 0.0254, 1.25 * 0.0254
        return t * h ** 3 / 12, h
    h = (1.25 if key == "ibar" else 1.00) * 0.0254
    cross = 3.20 - 2.77                      # lb/ft2 of cross bars (skid.py's derived 2.77 of bars)
    lbft2 = (2.38 if key == "ibar" else 2.00) - cross
    area = lbft2 / (12 / 1.1875) / (12 * 0.0975) * 0.0254 ** 2
    return area * h * h / 12, h


def grating_span(key, limit=0.25 * 0.0254):
    """The longest span (0.05 m steps, at most 1.2 m: 325) at which a bar deflects within NAAMM's
    1/4 in under 100 psf (6063-T6, E 69 GPa); with its deflection and stress."""
    i, h = bar_props(key)
    w = PSF100 * 1.1875 * 0.0254
    best = None
    for n in range(24, 10, -1):
        s = n * 0.05
        d = 5 * w * s ** 4 / (384 * 69e9 * i)
        if d <= limit:
            best = (s, d, w * s * s / 8 / (i / (h / 2)))
            break
    return best


CONCEPTS = [
    dict(key="C0", what="today: 325's skid at 381's sizes (W14 runners, deck 0.37 m, W12x26 headers, 325's fittings, rectangular-bar grating)",
         runners=["W14x22", "W14x26"], header="W12x26", fit=FIT_TODAY, grating="rect", allow_ltb=False),
    dict(key="C1", what="C0 with sourced fittings: W6x9 headers (bridle strut, pushes at runner ends), 4 tie-down rings, removable bottle jacks, L2x2 edge angles",
         runners=["W14x22", "W14x26"], header="W6x9", fit=FIT_LIGHT, grating="rect", allow_ltb=True),
    dict(key="C2", what="C1 with the lightest aluminium grating that meets NAAMM's 1/4 in at 100 psf: I-bar 19AI4 1 x 1/4 in, spans <= 1.0 m",
         runners=["W14x22", "W14x26"], header="W6x9", fit=FIT_LIGHT, grating="ibar1", allow_ltb=True),
    dict(key="C3", what="C2 with the runner's section free (W6-W14): the deck drops with the runner, pedestals grow by as much, members within the runner's depth",
         runners=RUNNERS, header="W6x9", fit=FIT_LIGHT, grating="ibar1", allow_ltb=True),
]
def riser_kg(rack, drop):
    """Risers keeping deck-standing items at their heights (ours): a presenter's 0.3 m plate 6 mm
    (4.2 kg) on four SHS 40x3 legs (3.4 kg/m); a's rail magazine counts as two."""
    one = 0.30 * 0.30 * 0.006 * 7850 + 4 * 3.4 * drop
    return one * (4 if rack == "a" else 2)

_PEDS = {}


def peds_at(model, base_z, deck):
    key = (model, base_z, round(deck, 4))
    if key not in _PEDS:
        sk.DECK_Z = deck
        sk._PEDS.clear()
        _PEDS[key] = sk.pedestals(model, base_z)
        sk.DECK_Z = 0.37
        sk._PEDS.clear()
    return _PEDS[key]


def arm_mount(arm, r_in, r_out, c_pad, deck, max_depth):
    """skid.py's arm_mount (381's allowables) with the deck and the members' depth as given."""
    cls = arm["cls"]
    mk_max = sk.loads(arm["model"])["mk"][1]
    al = sk.allowable(cls, c_pad)
    best = None
    for p in peds_at(arm["model"], arm["z"], deck):
        c_tool = (sk.SHARE * cls["tol"] - p["dh"]) / al["reach"] / al["dm"]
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


def design(layout, rack, r_in, r_out, rsh, cfg, arm_models=None, load_delta=0.0):
    """One skid with runner rsh at the given offsets, or None. skid.py's design() with the runner,
    the deck, the header, the fittings, the grating and the LTB check as the concept has them."""
    deck = 0.37 - max(0.0, D_W14X22 - rsh["d"])
    max_depth = rsh["d"] + 1e-9
    gkey = cfg["grating"]
    span = grating_span(gkey)[0] if gkey != "rect" else sk.GRATING_SPAN
    arms = sk.arms_on(layout, rack)
    if arm_models:
        for a in arms:
            for pre, model in arm_models.items():
                if a["name"].startswith(pre):
                    a["model"] = model
                    a["cls"] = dict(a["cls"], model=model)
    items = sk.point_items(layout, rack)
    c_pad = sk.pad_compliance(r_in, r_out, sk.shape("W14x26")["bf"])  # shim packs 0.128 m wide (386's strip)
    for a in arms:
        a["mount"] = arm_mount(a, r_in, r_out, c_pad, deck, max_depth)
        if a["mount"] is None:
            return None
        a["kg"] = sk.ARMS[a["model"]]["mass"] + a["mount"]["ped"]["kg"]
    conc = sum(a["kg"] for a in arms) + sum(i["kg"] for i in items)
    load = sk.rows_load(LAYOUT, rack) + load_delta + sum(a["mount"]["ped"]["kg"] for a in arms)
    per = sk.runner_loads(arms + items, load - conc, r_in, r_out)
    members = []
    for a in arms:
        m = a["mount"]
        s = m["ped"]["side"] - 0.10
        for j in range(m["pairs"]):
            for y in (a["y"] - s / 2 - 0.3 * j, a["y"] + s / 2 + 0.3 * j):
                members.append({"y": y, "sh": m["sh"], "why": a["name"]})
    for end in (-sk.L_SKID / 2 + 0.1, sk.L_SKID / 2 - 0.1):
        members.append({"y": end, "sh": sk.shape(cfg["header"]), "why": "end header"})
    members.sort(key=lambda m: m["y"])
    merged = []
    for m in members:
        if merged and abs(m["y"] - merged[-1]["y"]) < 0.10:
            if m["sh"]["kg_m"] > merged[-1]["sh"]["kg_m"]:
                merged[-1]["sh"] = m["sh"]
            merged[-1]["why"] += ", " + m["why"]
            continue
        merged.append(dict(m))
    light = next(s for s in sk.SHAPES if s["d"] <= max_depth)
    filled = []
    for m in merged:
        if filled:
            gap = m["y"] - filled[-1]["y"]
            k = math.ceil(gap / span - 1e-9) - 1
            for _ in range(k):
                filled.append({"y": filled[-1]["y"] + gap / (k + 1), "sh": light, "why": "grating support"})
                gap = m["y"] - filled[-1]["y"]
        filled.append(m)
    lb = max(filled[i + 1]["y"] - filled[i]["y"] for i in range(len(filled) - 1))
    (stress, case), defl = sk.runner_check(per, rsh)
    allow, lp = runner_allow(rsh, lb) if cfg["allow_ltb"] else (sk.ALLOW, None)
    if stress > allow or defl > sk.L_SKID / sk.DEFL:
        return None
    rows = [("runners %s, 2 x 6.058 m" % rsh["name"], 2 * sk.L_SKID * rsh["kg_m"], "runners")]
    by = {}
    for m in filled:
        kind = m["why"] if m["why"] in ("grating support", "end header") else "arm"
        by.setdefault((m["sh"]["name"], kind), [0, 0.0, m["sh"]["kg_m"]])
        by[(m["sh"]["name"], kind)][0] += 1
        by[(m["sh"]["name"], kind)][1] += sk.W_SKID * m["sh"]["kg_m"]
    for (sname, kind), (cnt, kg, _) in sorted(by.items(), key=lambda kv: (-kv[1][2], kv[0])):
        label = {"arm": "cross members under arms", "end header": "end headers", "grating support": "grating supports"}[kind]
        rows.append(("%s %s, %d x 2.438 m" % (label, sname, cnt), kg, kind))
    frame = sum(kg for _, kg, _ in rows)
    rows.append(("stiffeners, cap plates, welds (5 % of members)", frame * sk.WELD_ALLOW, "welds"))
    area = sk.L_SKID * sk.W_SKID - sum(a["mount"]["ped"]["side"] ** 2 for a in arms)
    g = GRATINGS[gkey]
    rows.append(("walkway grating %s, %.1f m2" % (g[0], area), area * g[1], "grating"))
    for fname, kg, cnt, _ in cfg["fit"]:
        rows.append(("%s, %d" % (fname, cnt), kg * cnt, "fitting"))
    if deck < 0.37 - 1e-6:
        rows.append(("risers for deck-standing presenters (and a's rail magazine), %.0f mm" % ((0.37 - deck) * 1000), riser_kg(rack, 0.37 - deck), "riser"))
    total = sum(kg for _, kg, _ in rows)
    return dict(arms=arms, items=items, runner=(rsh, stress, case, defl), allow=allow, lp=lp, lb=lb, rows=rows,
                total=total, peds=sum(a["mount"]["ped"]["kg"] for a in arms), load=load, r_in=r_in, r_out=r_out,
                c_pad=c_pad, deck=deck, per=per, span=span, header=cfg["header"], rack=rack, area=area)


def best(layout, rack, cfg, **kw):
    out = None
    steps = [round(sk.RUNNER_RANGE[0] + 0.02 * i, 2) for i in range(10)]
    for rname in cfg["runners"]:
        rsh = sk.shape(rname)
        for r_in in steps:
            for r_out in steps:
                d = design(layout, rack, r_in, r_out, rsh, cfg, **kw)
                if d is not None and (out is None or d["total"] + d["peds"] < out["total"] + out["peds"] - 1e-6):
                    out = d
    return out


# --- tables --------------------------------------------------------------------------------------

def kind_of(label, kind):
    if kind != "fitting":
        return kind
    for k in ("padeye", "nose", "jack", "push", "tie-down", "edge angle"):
        if k in label:
            return {"padeye": "padeyes", "nose": "noses", "jack": "jacks", "push": "push lugs",
                    "tie-down": "tie-downs", "edge angle": "edge angles"}[k]
    return "fitting"


ITEM_ORDER = ["runners", "end header", "arm", "grating support", "welds", "grating", "padeyes", "noses", "jacks",
              "push lugs", "tie-downs", "edge angles", "riser"]
ITEM_NAME = {"runners": "runners", "end header": "end headers", "arm": "cross members under arms",
             "grating support": "grating supports", "welds": "stiffeners, cap plates, welds", "grating": "walkway grating",
             "padeyes": "winch/tow padeyes", "noses": "runner nose plates", "jacks": "jacks (and lugs)",
             "push lugs": "push-screw lugs", "tie-downs": "tie-down rings", "edge angles": "edge angles", "riser": "risers"}


def by_kind(d):
    out = {}
    for label, kg, kind in d["rows"]:
        k = kind_of(label, kind)
        out[k] = out.get(k, 0.0) + kg
    return out


def label_of(d, k):
    labs = [lab for lab, _, kind in d["rows"] if kind_of(lab, kind) == k]
    return "; ".join(labs) if labs else "-"


def md_cases(ref, rec):
    """R1: every load case that sizes the skid, with its source and what it does to 325's."""
    a0 = ref["a"]
    wa = sum(by_kind(a0).values()) + a0["peds"] + sk.rows_load(LAYOUT, "a")
    w_n = wa * G
    pull_off = w_n * (math.sin(math.radians(LOAD_ANGLE)) + MU_GRAVEL * math.cos(math.radians(LOAD_ANGLE)))
    pull_roll = w_n * (math.sin(math.radians(LOAD_ANGLE)) + MU_ROLLER)
    strut = PADEYE_FACTOR * WINCH_N / 2 * math.tan(math.radians(BRIDLE_DEG))
    span_h = rec["a"]["r_in"] + rec["a"]["r_out"]
    cap_h = column_allow("W6x9", span_h)
    agg = 4 * CHAIN_WLL_LB / 2 * 4.448
    worst_tr = max(transit_ratio(arm, arm["mount"]["ped"]["kg"], rec[k]["deck"])[1] for k in "ab" for arm in rec[k]["arms"])
    worst_arm = max(((transit_ratio(arm, arm["mount"]["ped"]["kg"], rec[k]["deck"]), arm["name"]) for k in "ab" for arm in rec[k]["arms"]),
                    key=lambda t: t[0][1])
    rolls = max(roller_reaction(rec[k]) for k in "ab")
    jack = max(jack_load(rec[k]) for k in "ab")
    push = w_n * MU_GRAVEL / 2
    rows = [
        ("road: forward / rearward / lateral on the cargo", "0.8 / 0.5 / 0.5 g (breaking strength), 0.435 / 0.5 / 0.25 g (WLL); EN 12195-1 0.8 / 0.5 / 0.5 (0.6 tipping)",
         "published: [49 CFR 393.102](%s) (a)(1)-(2); [EN 12195-1 via Vlkovsky 2020](%s)" % (U["cfr102"], U["en12195"]),
         "stowed arms on their mounts (C3's heights): worst %s, %.2f kN m at the deck = %.2f of the mount's strength case 1.5 M(k max), itself <= 0.12 of Fy (CG stowed ours)" % (worst_arm[1], worst_arm[0][0] / 1e3, worst_tr),
         "new to 325; confirms the mounts are set by the arms' e-stop case, not transit"),
        ("road: vertical", "1.0 g down (EN 12195-1); securement down-force >= 20 %% of the weight (393.102(b))",
         "published (as above)", "skid rides on the trailer's deck (kicker rollers lowered), runners bearing their length: below the handling cases", "confirms; 325 had none"),
        ("tie-downs", "aggregate WLL >= 0.5 W; 3 tiedowns for a 19.9 ft article not blocked forward; 3/8 in G70 chain WLL 6,600 lb",
         "published: [393.106(d)](%s), [393.110(b)](%s), [393.108](%s)" % (U["cfr106"], U["cfr110"], U["cfr108"]),
         "4 rings, chains cargo-to-vehicle count half: %.1f kN aggregate WLL against %.1f kN = %.2f" % (agg / 1e3, 0.5 * w_n / 1e3, 0.5 * w_n / agg),
         "loosens 325's 8 rings to 4"),
        ("winch line", "Landoll 440 winch %d lb (%.0f kN); padeyes x%.0f" % (WINCH_LB, WINCH_N / 1e3, PADEYE_FACTOR),
         "published: [Landoll 440/455 sheet](%s); x2 ours (325)" % U["landoll440"],
         "pull to drag loaded skid a up %.1f deg on gravel (mu %.1f, ours) %.1f kN, on the rollers (mu %.2f, ours) %.1f kN: the winch's rating governs" % (
             LOAD_ANGLE, MU_GRAVEL, pull_off / 1e3, MU_ROLLER, pull_roll / 1e3),
         "confirms 325's padeyes"),
        ("bridle strut (end header)", "2-leg bridle, legs %.0f deg off the line, x%.0f line: %.1f kN compression" % (BRIDLE_DEG, PADEYE_FACTOR, strut / 1e3),
         "derived: T/2 tan(a); angle ours",
         "W6x9 header over %.2f m, weak axis: allowable %.0f kN (AISC 360-16 E3) = %.2f" % (span_h, cap_h / 1e3, strut / cap_h),
         "loosens 325's 'winch line and pushes': pushes go to runner ends only (procedure)"),
        ("kicker rollers", "8 rollers 10,000 lb each, 53-83 in on a 102 in trailer, 2.5 in rise",
         "published: [Landoll 400 kicker roller](%s)" % U["kicker"],
         "worst roller (one a runner a row, rows 3 m apart, ours; C3): %.1f kN of %.1f = %.2f; the web over it in the runner table" % (rolls / 1e3, ROLLER_N / 1e3, rolls / ROLLER_N),
         "confirms 325's roller case; rows 3 m apart stay ours"),
        ("handling: ends / rollers 3 m apart / one end + third point", "x%.1f on the static load; 0.6 Fy; L/%d" % (sk.DYN, sk.DEFL),
         "ours (325); 0.6 Fy is AISC ASD's 1/1.67 of Mp less shape factor; L/300 weak provenance (325)",
         "runners: see the runner table; lateral-torsional buckling now checked (AISC 360-16 F2, Lb = the widest member gap)",
         "kept (no published factor for a skid winched off a tilt deck); x1.0 / x2.0 give the same skids: L/300 and the members' depth set the runners, not the factor"),
        ("setting on jacks", "6 jacks, 3 a runner (ends and mid): the mid jack takes 0.625 of a runner",
         "derived: continuous beam on 3 supports; Enerpac GBJ010S 10 t ([RS](%s)) published" % U["enerpac"],
         "worst jack %.1f kN of %.1f = %.2f; the runner on two end jacks is the 'ends' case" % (jack / 1e3, JACK_KN, jack / 1e3 / JACK_KN),
         "confirms 325's 'ends' case bounds it"),
        ("pushing to the window", "push screws at runner ends against driven posts: mu W / 2 a lug",
         "ours (mu %.1f on gravel)" % MU_GRAVEL, "%.1f kN a lug on loaded skid a" % (push / 1e3), "new; carried by the runner in its axis"),
        ("operation on shims", "arms' F(v), F(h), M(k) normal / e-stop; 7 shim packs 0.30 m a runner; pad 100 MN/m3",
         "published: [KUKA](%s) 4.7.4; 386's pad; 1.5 M(k max) within Fy ours (321)" % U["kuka"],
         "the stiffness allowables bind (arms table); runner bending between packs <= 1 m negligible",
         "confirms 344/381's mount sizing"),
        ("lifting", "none: no crane (the owner)", "the owner (library)", "no lifting points; padeyes are winch points only", "confirms"),
        ("walkway", "100 psf, deflection <= 1/4 in; covers >= 2 x intended load",
         "published: [NAAMM via McNichols](%s); [OSHA 1910.29(e)](%s)" % (U["naamm"], U["osha29"]), "grating table (R4)", "confirms 325's 1.2 m spans"),
    ]
    out = ["<!-- cases -->", "| Case | Factor or figure | Basis | What it sizes here (working ratio) | 325's cases and x1.5 |", "|---|---|---|---|---|"]
    out += ["| %s |" % " | ".join(r) for r in rows]
    return out


def roller_reaction(d):
    """Largest single runner reaction (N, unfactored) on two roller rows 3 m apart."""
    worst = 0.0
    sh = d["runner"][0]
    for lds in d["per"].values():
        allp = [(x, f) for x, f in lds] + [((i + 0.5) * sk.L_SKID / 24, sh["kg_m"] * G * sk.L_SKID / 24) for i in range(24)]
        s0, s1 = sk.CASES["rollers 3 m apart"]
        tot = sum(f for _, f in allp)
        r1 = sum(f * (x - s0) for x, f in allp) / (s1 - s0)
        worst = max(worst, r1, tot - r1)
    return worst


def jack_load(d):
    sh = d["runner"][0]
    return max(0.625 * (sum(f for _, f in lds) + sh["kg_m"] * G * sk.L_SKID) for lds in d["per"].values())


def stiff_ratio(d, arm):
    m, p = arm["mount"], arm["mount"]["ped"]
    ld = sk.loads(arm["model"])
    dm = arm["cls"].get("dm") or ld["mk"][0] - ld["ms"]
    tool = dm * (d["c_pad"] + p["c"] + m["c_mem"]) * sk.ARMS[arm["model"]]["reach"] + p["dh"]
    return tool, sk.SHARE * arm["cls"]["tol"]


def strength_ratio(d, arm):
    m = arm["mount"]
    _, mom, _ = sk.mount_unit(arm["x"], m["ped"]["side"], d["r_in"], d["r_out"])
    mk = sk.loads(arm["model"])["mk"][1]
    return sk.GAMMA * mk * mom / m["pairs"] / m["sh"]["S"] / FY


def arm_span(c0):
    r = [stiff_ratio(c0[k], arm) for k in "ab" for arm in c0[k]["arms"]]
    r = [t / s for t, s in r]
    return min(r), max(r)


def md_items(c0):
    """R2: what sets each item over 20 kg (C0, today) and its working ratio."""
    a, b = c0["a"], c0["b"]
    ka, kb = by_kind(a), by_kind(b)
    out = ["<!-- items -->", "| Item (today) | Skid a kg | Skid b kg | What sets its mass | Governing case | Working ratio | Basis of the kg |", "|---|---|---|---|---|---|---|"]
    sta, stb = a["runner"][1], b["runner"][1]
    span_h = a["r_in"] + a["r_out"]
    strut = PADEYE_FACTOR * WINCH_N / 2 * math.tan(math.radians(BRIDLE_DEG))
    gs = grating_span("rect")
    rows = [
        ("runners", "the deck height (325: W14 keeps the grating at 0.37 m); W14x22 is AISC's lightest W14",
         "handling 'ends' x1.5", "stress a %.2f / b %.2f of 0.6 Fy; deflection a %.2f / b %.2f of L/300" % (
             sta / sk.ALLOW, stb / sk.ALLOW, a["runner"][3] / (sk.L_SKID / sk.DEFL), b["runner"][3] / (sk.L_SKID / sk.DEFL)),
         "derived: AISC v16 kg/m x 2 x 6.058 m"),
        ("end header", "nothing derived (325: 'the winch line and pushes')", "bridle strut x2 line (derived here)",
         "W12x26: %.2f of its weak-axis allowable" % (strut / (column_allow("W12x26", span_h))), "derived: AISC v16 x 2 x 2.438 m"),
        ("arm", "the stiffness allowables (344/381)", "an arm's changing tilt at its tool", "%.2f-%.2f of the share at the tool (pedestals' rows)" % arm_span(c0), "derived: skid.py's search"),
        ("grating support", "the grating's span 1.2 m (325, ours) and AISC's lightest W", "100 psf on the grating",
         "the grating at %.2f of NAAMM's 1/4 in" % (gs[1] / (0.25 * 0.0254)), "derived: AISC v16 x 2.438 m"),
        ("welds", "nothing derived: 5 % of the members (ours)", "-", "-", "ours"),
        ("grating", "what the walkway must cover (R4) x the grating's kg/m2", "100 psf, 1/4 in", "%.2f of NAAMM's deflection" % (gs[1] / (0.25 * 0.0254)),
         "published 3.20 lb/ft2 ([Metals Depot](%s)) x derived area" % U["md"]),
        ("padeyes", "the winch line's rating x2 (325, ours)", "winch line 20,000 lb", "nothing derived on the plate's 15 kg", "ours"),
        ("noses", "nothing derived (sled ends)", "riding up the tail", "-", "ours"),
        ("jacks", "nothing derived (325's M42 with a 300 mm foot)", "setting on 6 jacks", "worst jack %.1f kN on an M42 8.8 screw (0.6 x 640 MPa x 1,121 mm2 = 430 kN): %.2f" % (jack_load(a) / 1e3, jack_load(a) / 430e3), "ours"),
        ("push lugs", "nothing derived", "pushing to the window", "-", "ours"),
        ("tie-downs", "nothing derived (325: 8 rings)", "49 CFR 393.110: 3 needed", "8 rings for 3 tiedowns", "ours"),
        ("edge angles", "nothing derived (325's fitting)", "-", "-", "derived: AISC 4.9 lb/ft x 6.058 m"),
    ]
    for k, sets, case, ratio, basis in rows:
        va, vb = ka.get(k, 0.0), kb.get(k, 0.0)
        if max(va, vb) <= 20.0:
            continue
        out.append("| %s | %.1f | %.1f | %s | %s | %s | %s |" % (ITEM_NAME[k], va, vb, sets, case, ratio, basis))
    for k in "ab":
        for g in sk._pedestal_groups(c0[k]["arms"]):
            arm, names, n = g
            t, s = stiff_ratio(c0[k], arm)
            out.append("| pedestal %s (%s) | %s | %s | the stiffness allowable (381) | the arm's changing tilt | %.3f of %.3f mm (%.2f); strength %.2f | derived: 321's SHS rule (skid.py) |" % (
                arm["cls"]["key"], "/".join(names), "%d" % (n * arm["mount"]["ped"]["kg"]) if k == "a" else "-",
                "%d" % (n * arm["mount"]["ped"]["kg"]) if k == "b" else "-", t * 1e3, s * 1e3, t / s, arm["mount"]["ped"]["sigma"] / sk.FY_PED))
    return out


def md_concepts(res, base_total):
    out = ["<!-- concepts -->", "| Concept | What changes | Runner, deck m | Skid a + pedestals kg | Skid b + pedestals kg | Both kg | Change kg | Basis |", "|---|---|---|---|---|---|---|---|"]
    for c in CONCEPTS:
        r = res[c["key"]]
        t = sum(r[k]["total"] + r[k]["peds"] for k in "ab")
        out.append("| %s | %s | %s / %s, %.3f | %.1f | %.1f | %.1f | %+.1f | derived (this script; items' bases in the item table) |" % (
            c["key"], c["what"], r["a"]["runner"][0]["name"], r["b"]["runner"][0]["name"], r["a"]["deck"],
            r["a"]["total"] + r["a"]["peds"], r["b"]["total"] + r["b"]["peds"], t, t - base_total))
    return out


def md_runner(res, tag, keys):
    out = ["<!-- runner%s -->" % tag, "| Concept, skid | Runner | Runners at m | Deck m | Unbraced m (Lp) | Worst stress MPa (x%.1f), case | Allowable MPa | Ratio | Deflection mm (L/300 = %.1f) | Web at a roller (J10.2) | Jack under a lug: room mm | Basis |" % (sk.DYN, sk.L_SKID / sk.DEFL * 1e3), "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in keys:
        for k in "ab":
            d = res[key][k]
            sh, st, case, defl = d["runner"]
            out.append("| %s, %s | %s (%.1f kg/m) | -%.2f, +%.2f | %.3f | %.2f (%s) | %.0f, %s | %.0f | %.2f | %.1f | %.2f | %s | derived: AISC v16, AISC 360-16 F2 (Lr = 2 Lp ours), J10.2 (25 mm on a roller ours); x%.1f ours |" % (
                key, k, sh["name"], sh["kg_m"], d["r_in"], d["r_out"], d["deck"], d["lb"], "%.2f" % d["lp"] if d["lp"] else "not checked",
                st / 1e6, case, d["allow"] / 1e6, st / d["allow"], defl * 1e3, web_ratio(sh, roller_reaction(d)),
                "%.0f (GBJ010S 131 + 12 plate)" % ((sh["d"] - JACK_CLOSED - 0.012) * 1e3), sk.DYN))
    return out


def md_arms(d2, tag):
    out = ["<!-- arms%s -->" % tag, "| Skid | Arm | Pedestal kg (column, height m) | Members | Changing tilt mrad: pad + steel | At the tool mm / share mm (ratio) | Strength (1.5 M(k max)): members, pedestal | Basis of the kg |", "|---|---|---|---|---|---|---|---|"]
    for k in "ab":
        d = d2[k]
        for arm in d["arms"]:
            m, p = arm["mount"], arm["mount"]["ped"]
            ld = sk.loads(arm["model"])
            dm = arm["cls"].get("dm") or ld["mk"][0] - ld["ms"]
            t, s = stiff_ratio(d, arm)
            out.append("| %s | %s | %d (SHS %.0fx%.1f, %.2f) | %s%s | %.4f + %.4f | %.3f / %.3f (%.3f) | %.2f, %.2f | derived: 321's SHS rule, AISC v16 members |" % (
                k, arm["name"], p["kg"], p["b"] * 1e3, p["t"] * 1e3, p["h"], "%d pairs " % m["pairs"] if m["pairs"] > 1 else "",
                m["sh"]["name"], dm * d["c_pad"] * 1e3, dm * (p["c"] + m["c_mem"]) * 1e3, t * 1e3, s * 1e3, t / s,
                strength_ratio(d, arm), p["sigma"] / sk.FY_PED))
    return out


def item_basis(k, cfg):
    if k in ("runners", "end header", "arm", "grating support"):
        return "derived: AISC v16 kg/m x length"
    if k == "grating":
        return "published %s lb/ft2 ([Metals Depot](%s)) x derived area" % ({"rect": "3.20", "ibar": "2.38", "ibar1": "2.00"}[cfg["grating"]], U["md"])
    if k == "edge angles":
        return "derived: AISC kg/m x 6.058 m"
    if k == "jacks" and cfg["fit"] is FIT_LIGHT:
        return "published 6.4 kg a jack; plate derived; lugs ours"
    return "ours"


def md_peritem(res, before, after):
    b0, b1 = res[before], res[after]
    cfg = next(c for c in CONCEPTS if c["key"] == after)
    out = ["<!-- peritem -->", "| Item | %s a kg | %s a kg | %s b kg | %s b kg | Change kg | %s's item | Basis (%s) |" % (before, after, before, after, after, after), "|---|---|---|---|---|---|---|---|"]
    tot = 0.0
    for k in ITEM_ORDER:
        va0, va1 = by_kind(b0["a"]).get(k, 0.0), by_kind(b1["a"]).get(k, 0.0)
        vb0, vb1 = by_kind(b0["b"]).get(k, 0.0), by_kind(b1["b"]).get(k, 0.0)
        if not any((va0, va1, vb0, vb1)):
            continue
        ch = va1 + vb1 - va0 - vb0
        tot += ch
        out.append("| %s | %.1f | %.1f | %.1f | %.1f | %+.1f | %s | %s |" % (ITEM_NAME[k], va0, va1, vb0, vb1, ch, label_of(b1["a"], k) if k in by_kind(b1["a"]) else label_of(b1["b"], k), item_basis(k, cfg)))
    for k in "ab":
        p0, p1 = b0[k]["peds"], b1[k]["peds"]
        out.append("| pedestals %s | %s | %s | %s | %s | %+.0f | heights +%.0f mm | derived: 321's SHS rule |" % (
            k, "%.0f" % p0 if k == "a" else "-", "%.0f" % p1 if k == "a" else "-", "%.0f" % p0 if k == "b" else "-", "%.0f" % p1 if k == "b" else "-",
            p1 - p0, (0.37 - b1[k]["deck"]) * 1000))
        tot += p1 - p0
    t0 = sum(b0[k]["total"] + b0[k]["peds"] for k in "ab")
    t1 = sum(b1[k]["total"] + b1[k]["peds"] for k in "ab")
    out.append("| **skids + pedestals** | **%.1f** | **%.1f** | **%.1f** | **%.1f** | **%+.1f** | both %.1f -> %.1f | derived (this script) |" % (
        b0["a"]["total"] + b0["a"]["peds"], b1["a"]["total"] + b1["a"]["peds"], b0["b"]["total"] + b0["b"]["peds"],
        b1["b"]["total"] + b1["b"]["peds"], tot, t0, t1))
    return out


def md_walkway():
    out = ["<!-- walkway -->", "| Requirement | Figure | Basis |", "|---|---|---|",
           "| a hole is a gap >= 2 in (5 cm) in a walking-working surface | the frame's open bays between members (<= 1.2 m x 2.4 m, 0.25-0.35 m deep) are holes | published: [OSHA 1910.21](%s) |" % U["osha21"],
           "| a hole < 4 ft above a lower level: covers or guardrails against tripping or stepping into it | the whole deck a person can step onto from the bed, less pedestal plates | published: [OSHA 1910.28(b)(3)(ii)](%s) |" % U["osha28"],
           "| a cover carries 2 x its intended load; secured | grating at 100 psf within 1/4 in, clipped down | published: [1910.29(e)](%s); [NAAMM](%s) |" % (U["osha29"], U["naamm"]),
           "| walkway clear width | 800 mm (600 for occasional use; 500 for < 2 m runs) | published: [ISO 14122-2:2016](%s) (as summarised by BSI/iTeh; text not read) |" % U["iso14122"],
           "| the owner | heavy robotics on a steel skid, never a wood deck; 344: the deck carries feeders, cabinets and stands and reaches every arm's base | library (cell-mass-and-transport) |",
           "| **what it must cover** | **the deck less pedestal plates: open bays anywhere on it are holes a person can step into from the bed; an 800 mm strip alone leaves holes beside it** | derived from the rows above |"]
    return out


def md_gratings(c0, c2):
    out = ["<!-- gratings -->", "| Grating (both skids' deck less plates) | kg/m2 | Span m (NAAMM 1/4 in at 100 psf) | Deflection mm, stress MPa | Grating kg | Supports kg | Grating + supports kg | Basis |", "|---|---|---|---|---|---|---|---|"]
    for key in ("rect", "ibar", "ibar1"):
        s, dfl, st = grating_span(key)
        cfg = dict(CONCEPTS[2], grating=key)
        tot_g = tot_s = 0.0
        for k in "ab":
            d = best_at(c2[k], cfg)
            kb = by_kind(d)
            tot_g += kb["grating"]
            tot_s += kb.get("grating support", 0.0) * (1 + sk.WELD_ALLOW)
        out.append("| %s | %.2f | %.2f | %.1f, %.0f | %.1f | %.1f | %.1f | published lb/ft2 ([Metals Depot](%s)); span derived (bar I %s) |" % (
            GRATINGS[key][0], GRATINGS[key][1], s, dfl * 1e3, st / 1e6, tot_g, tot_s, tot_g + tot_s, U["md"],
            "exact" if key == "rect" else "bounded below by its area as a rectangle"))
    return out


_LAYOUT = None


def best_at(d, cfg):
    """The same skid (runner, offsets) with another concept's grating."""
    return design(_LAYOUT, d["rack"], d["r_in"], d["r_out"], d["runner"][0], cfg)


def md_elsewhere(res, c0k, rk):
    r, c = res[rk], res[c0k]
    tr = json.load(open(os.path.join(REPO, "docs", "transport", "transport.json")))["cell"]
    height = tr["trucks"][0]["margins"]["height"]
    drop = (0.37 - r["a"]["deck"]) * 1000
    wa = {k: r[k]["total"] + r[k]["peds"] + sk.rows_load(LAYOUT, k) + (r[k]["rows"] and 0) for k in "ab"}
    out = ["<!-- elsewhere -->", "| What | %s | %s | Basis |" % (c0k, rk), "|---|---|---|---|",
           "| deck top of skid a above the bed m | 0.370 | %.3f | derived: 0.37 less the runner's depth below W14x22's |" % r["a"]["deck"],
           "| pedestal heights (base z less deck) | as today | a +%.0f mm, b +%.0f mm; arm bases unchanged in z | derived |" % (drop, (0.37 - r["b"]["deck"]) * 1000),
           "| deck top of skid b above the bed m | 0.370 | %.3f | derived (as above) |" % r["b"]["deck"],
           "| stowed top on the Landoll 440B-53 m (limit 4.115) | %.3f | %.3f: arms' bases keep their heights above the skid's underside | derived (docs/transport/transport.json) |" % (height["figure"], height["figure"]),
           "| deck-standing items (presenters, stowed gripper, magazine) | on the deck | presenters and magazine on risers of the drop (counted); the stowed gripper sits lower | ours |",
           "| rover lane | 1.841 m | unchanged: same 2.438 m footprint, same offsets from the lane | derived |",
           "| kicker rollers: runner centres 0.77-0.95 m, flange on a 15 in roller | a -%.2f/+%.2f, b -%.2f/+%.2f; %.1f in | a -%.2f/+%.2f, b -%.2f/+%.2f; %.1f in | published range (Landoll) |" % (
               c["a"]["r_in"], c["a"]["r_out"], c["b"]["r_in"], c["b"]["r_out"], c["a"]["runner"][0]["bf"] / 0.0254,
               r["a"]["r_in"], r["a"]["r_out"], r["b"]["r_in"], r["b"]["r_out"], r["a"]["runner"][0]["bf"] / 0.0254),
           "| loaded skids a / b kg (one truck: each <= 9,696) | %.1f / %.1f | %.1f / %.1f | derived: rows less skid + this skid |" % (
               c["a"]["total"] + c["a"]["peds"] + sk.rows_load(LAYOUT, "a"), c["b"]["total"] + c["b"]["peds"] + sk.rows_load(LAYOUT, "b"), wa["a"], wa["b"])]
    return out


def md_margins(res, rk, xt):
    r = res[rk]
    m = []
    for k in "ab":
        for arm in r[k]["arms"]:
            t, s = stiff_ratio(r[k], arm)
            m.append((s - t, "%.3f mm" % (t * 1e3), "%.3f mm" % (s * 1e3), "%s arms' changing tilt at the tool (skid %s; 381's allowable)" % (arm["cls"]["key"], k)))
        sh, st, case, defl = r[k]["runner"]
        m.append((1 - st / r[k]["allow"], "%.0f MPa" % (st / 1e6), "%.0f MPa" % (r[k]["allow"] / 1e6), "skid %s's runner %s, '%s' x%.1f (as a fraction of its allowable)" % (k, sh["name"], case, sk.DYN)))
        m.append((1 - defl / (sk.L_SKID / sk.DEFL), "%.1f mm" % (defl * 1e3), "%.1f mm" % (sk.L_SKID / sk.DEFL * 1e3), "skid %s's runner deflection on its ends (as a fraction)" % k))
    def frac(t):
        v, lim = float(t[1].split()[0]), float(t[2].split()[0])
        return 1 - v / lim
    m.sort(key=frac)
    out = ["<!-- margins -->", "| Margin | Value | Limit | Fraction left | Basis |", "|---|---|---|---|---|"]
    seen = set()
    n = 0
    for t in m:
        key = (t[1], t[2], t[3])
        if key in seen:
            continue
        seen.add(key)
        out.append("| %s | %s | %s | %.3f | derived (this script) |" % (t[3], t[1], t[2], frac(t)))
        n += 1
        if n == 5:
            break
    if xt:
        for cls in ("rivet", "rail"):
            o = xt.get((cls, 100))
            if o:
                allow = next(c["tol"] for c in sk.CLASSES if c["key"] == cls)
                own = max(stiff_ratio(r[k], arm)[0] for k in "ab" for arm in r[k]["arms"] if arm["cls"]["key"] == cls)
                out.append("| cross-talk, %s arms at 100 MN/m3 (349's tool on these runners and masses) | own %.3f + %.2f mm | ±%.2f mm | %.3f | derived (crosstalk.py) |" % (
                    cls, own * 1e3, o[0] * 1e3, allow * 1e3, 1 - (own + o[0]) / allow))
    return out


def md_dyn(layout, cfg_key):
    out = ["<!-- dyn -->", "| Handling factor (325: x1.5, ours) | Runners a / b | Skids + pedestals kg | Basis |", "|---|---|---|---|"]
    keep = sk.DYN
    for f in (1.0, 1.5, 2.0):
        sk.DYN = f
        cfg = next(c for c in CONCEPTS if c["key"] == cfg_key)
        r = {k: best(layout, k, cfg) for k in "ab"}
        out.append("| x%.1f | %s / %s | %.1f | derived; factor ours |" % (f, r["a"]["runner"][0]["name"], r["b"]["runner"][0]["name"], sum(r[k]["total"] + r[k]["peds"] for k in "ab")))
    sk.DYN = keep
    return out


# R6: line M's successor with UR20 rail arms (run 390: 64 kg each; UR's published mass, payload, reach).
sk.ARMS["ur20"] = dict(mass=64.0, payload=20.0, reach=1.75, foot=0.245, plate=0.020)


def md_r6(layout, res, rk):
    out = ["<!-- r6 -->", "| Line | Concept | Skid a + pedestals kg | Skid b + pedestals kg | Both kg | Saving kg | Basis |", "|---|---|---|---|---|---|---|"]
    delta = -2 * (255.0 - 64.0)
    tot = {}
    for key in ("C0", rk):
        cfg = next(c for c in CONCEPTS if c["key"] == key)
        r = {"a": best(layout, "a", cfg, arm_models={"rail_arm": "ur20"}, load_delta=delta), "b": best(layout, "b", cfg)}
        tot[key] = sum(r[k]["total"] + r[k]["peds"] for k in "ab")
        out.append("| M with UR20 rail arms (2 x 64 kg) | %s | %.1f | %.1f | %.1f | %s | derived; UR20 loads scaled by 321's rule (ours), rows' KR 20 mass swapped |" % (
            key, r["a"]["total"] + r["a"]["peds"], r["b"]["total"] + r["b"]["peds"], tot[key], "-" if key == "C0" else "%.1f" % (tot["C0"] - tot[key])))
    return out


def main():
    global _LAYOUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None, help="README whose tables must match")
    ap.add_argument("--no-crosstalk", action="store_true", help="skip 349's cross-talk run (~30 s)")
    a = ap.parse_args()
    layout = json.load(open(os.path.join(REPO, "rover_cell", "layouts", LAYOUT + ".json")))
    _LAYOUT = layout
    sk.adopt_381(LAYOUT)
    for c in sk.CLASSES:
        models = {x["model"] for x in layout["arms"] if x["name"].startswith(c["prefix"])}
        if len(models) == 1:
            c["model"] = models.pop()
    ref = {k: sk.best_design(layout, LAYOUT, k) for k in "ab"}
    ref_total = sum(ref[k]["total"] + ref[k]["peds"] for k in "ab")
    res = {c["key"]: {k: best(layout, k, c) for k in "ab"} for c in CONCEPTS}
    base_total = sum(res["C0"][k]["total"] + res["C0"][k]["peds"] for k in "ab")
    rk = "C3"
    rec = res[rk]
    masses = {k: rec[k]["total"] + rec[k]["peds"] + sk.rows_load(LAYOUT, k) for k in "ab"}
    xt = None if a.no_crosstalk else sk.crosstalk(LAYOUT, rec, masses, pads=(100,))
    blocks = [md_cases(ref, rec), md_items(res["C0"]), md_concepts(res, base_total), md_runner(res, "", ["C0", "C3"]),
              md_arms(rec, ""), md_peritem(res, "C0", rk), md_elsewhere(res, "C0", rk), md_walkway(), md_gratings(res["C0"], res["C2"]),
              md_margins(res, rk, xt), md_dyn(layout, rk), md_r6(layout, res, rk)]
    text = "\n\n".join("\n".join(b) for b in blocks)
    rec_total = sum(rec[k]["total"] + rec[k]["peds"] for k in "ab")
    summary = ["skid.py (main) on %s: skids + pedestals %.1f kg; C0 here %.1f kg (must match)" % (LAYOUT, ref_total, base_total),
               "recommended %s: %.1f kg, saving %.1f kg on the chosen line (scored on M's rows); the lever's bar is 300 kg" % (rk, rec_total, base_total - rec_total)]
    if abs(ref_total - base_total) > 0.05:
        summary.append("C0 DOES NOT REPRODUCE skid.py")
    if a.check:
        readme = open(a.check).read()
        missing = [blk for blk in text.split("\n\n") if blk.strip() and blk.strip() not in readme]
        print("\n".join(summary))
        if missing or abs(ref_total - base_total) > 0.05:
            print(text)
            sys.exit("README tables differ from light_skid.py: %d of %d blocks" % (len(missing), len(text.split("\n\n"))))
        print("README tables: match (%d blocks)" % len(text.split("\n\n")))
        return
    print(text)
    print()
    print("\n".join(summary))


if __name__ == "__main__":
    main()
