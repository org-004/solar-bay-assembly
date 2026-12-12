"""The shade canopy over line K's rail and module stations (task 423): light, clearance, stowed
height, mass and wind, each figure with its basis.

    python3 -I docs/rover-cell-canopy/canopy.py            # every table of README.md (~1 min)
    python3 -I docs/rover-cell-canopy/canopy.py --check    # the same, exit 1 if README.md differs
                                                           # or a gate the README states fails

Standard library only. Frame: the layout's (origin on the ground under the middle of the pair,
+Y along the platforms and the tube, rack a on -X). Basis words: pub (published, source in
README's table), der (derived here), ours (an estimate with its reason in README).
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep  # noqa: E402

# ---------------------------------------------------------------- the cell (layout and library)
DECK_Z = 0.370  # pub-repo: bay/flat_rack.h kDeckHeight
PLAT_X = (0.9205, 3.3585)  # der: rack b spans x 0.9205..3.3585 (gap 1.841, width 2.438), a mirrored
PLAT_Y = 3.029  # der: 6.058 / 2
STOW_ENVELOPE = (
    2.896  # pub-repo: the checker's stow envelope height above the ground (skid underside)
)
TRUCK_TOP = 4.1148  # pub: 13 ft 6 in
LCG_DECK = 1.20015  # pub: Miller LCG deck 47.25 in (413)
ARMS_STOWED_TOP = 2.8736  # der: checker, line K, both racks (module_arm link 3), this run
BAY_TOP = 2.004  # der: module glass top at the set (cup centre of line K's plan)
BAY_HALF = 2.382 / 2  # pub: module length across the tube (parts.md)
C16, C16_WORK = 0.050, 0.015
MASS_GATE = 10700.0  # directive: kg a platform in transit
HEAVIEST_PLATFORM = 6900.0  # spec: heaviest designed platform ~6.9 t
RACK_MASS = {"a": 4209.0, "b": 3615.0}  # der: checker transport rows, line K (arms, tools, items)
SKID_MIN = 1000.0  # ours: lower bound of a skid's own steel (C3 runners + deck), for overturning
SITE_STOP = 12.0  # site: work stops above a 12 m/s gust at 10 m (411, site.md)
LAT = -35.1  # pub: Bomen / Wagga Wagga (site.md reference site)

# The looks the canopy must shade (421: PRO S on the rail and module looks; the rivet and nut looks
# from below take a 2D camera bare, the pallet and rover-stop looks stereo bare).
RAIL_Y = (0.856, 2.0)
MODULE_Y = (-0.86, -2.004)
LOOKS = [
    ("L1 rail %d" % i, (x, y, 1.93)) for i, y in enumerate(RAIL_Y) for x in (-0.425, 0.0, 0.425)
] + [
    ("L2 module %d" % i, (x, y + dy, 2.004))
    for i, y in enumerate(MODULE_Y)
    for x in (-BAY_HALF, -0.395, 0.395, BAY_HALF)
    for dy in (-0.567, 0.0, 0.567)
]

# ---------------------------------------------------------------- the canopy designs (ours)
# A design: roof underside height, roof footprint (each platform carries the half on its side of
# x = 0, the halves overlapping 0.3 m), the hem of each skirt, the bay passage in each end skirt,
# and each platform's masts (x, y). The arms' ceiling is the roof underside less C16.
DESIGNS = {
    "C1": {
        "what": "low roof over a ceiling: arms held below 3.40 m (re-plan + KUKA SafeOperation zone)",
        "roof_z": 3.45,
        "frame": 0.20,
        "x": 4.80,
        "y": (-4.60, 3.90),
        "hem": {"-x": 2.75, "+x": 2.75, "-y": 3.45, "+y": 2.40},
        "masts": {"a": [(-3.25, -1.45), (-3.25, 0.95)], "b": [(3.25, -2.95), (3.25, 2.95)]},
        "sweep": "clip",
    },
    "C2": {
        "what": "tall roof over line K's committed plan as it is (no ceiling)",
        "roof_z": 4.80,
        "frame": 0.25,
        "x": 6.00,
        "y": (-5.70, 4.40),
        "hem": {"-x": 3.20, "+x": 3.20, "-y": 4.80, "+y": 2.40},
        "masts": {"a": [(-3.25, -1.45), (-3.25, 0.95)], "b": [(3.25, -2.95), (3.25, 2.95)]},
        "sweep": "plan",
    },
}
PASSAGE_HALF = BAY_HALF + C16 + 0.10  # ours: bay passage in each end skirt, 0.10 m for sway
MAST_R = 0.10  # ours: a 200 mm telescoping steel box mast, half width

# ---------------------------------------------------------------- sun and light
DESIGN_SUN = 100.0  # 421: 100 klux direct sun at the zenith (design)
DIFFUSE = 17.4  # 421: 150 W/m2 diffuse x 116 lm/W, horizontal, clear sky
ALBEDO = 0.25  # ours: dry grass and soil 0.15-0.30
FABRIC_T = 0.0  # pub: Sioen Easyfluo T0119E blockout, 0 % light transmission (EN 410)
PROS_SHOWN = 80.0  # pub: Mech-Eye PRO S shown at 80 klux (421)
CANOPY_421 = 17.0  # 421: light under a skirted canopy


def dni_klux(elev_deg):
    """Direct normal illuminance: Meinel's clear-sky law on Kasten-Young's air mass, scaled to
    421's 100 klux at the zenith (der)."""
    h = math.radians(elev_deg)
    am = 1.0 / (math.sin(h) + 0.50572 * (elev_deg + 6.07995) ** -1.6364)
    am0 = 1.0 / (1.0 + 0.50572 * 96.07995**-1.6364)
    return DESIGN_SUN * 0.7 ** (am**0.678) / 0.7 ** (am0**0.678)


def sun_dir(elev_deg, az_deg):
    """Unit vector toward the sun; azimuth from +Y (the cell's bay-entry end) clockwise to +X."""
    e, a = math.radians(elev_deg), math.radians(az_deg)
    return (math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e))


def site_suns(lat=LAT, min_elev=15.0):
    """Sun positions at the site with elevation >= min_elev, over the year (declination steps of
    ~2 deg, hour angle 1 deg). Orientation rule (ours): the tube runs north-south with the bay-exit
    end (-Y) toward the pole; at a southern site +Y is north."""
    out = []
    phi = math.radians(lat)
    for k in range(25):
        d = math.radians(-23.44 + 46.88 * k / 24)
        for hdeg in range(-180, 181):
            H = math.radians(hdeg)
            se = math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.cos(H)
            e = math.degrees(math.asin(max(-1, min(1, se))))
            if e < min_elev - 1e-9:
                continue
            az = math.degrees(
                math.atan2(
                    -math.sin(H) * math.cos(d),
                    math.cos(phi) * math.sin(d) - math.sin(phi) * math.cos(d) * math.cos(H),
                )
            )
            north = az  # azimuth from north, clockwise (east positive)
            pole_end_is_minus_y = lat < 0  # southern site: -Y faces south, +Y north
            az_cell = north if pole_end_is_minus_y else north + 180.0
            out.append((e, az_cell % 360.0))
        cosH = (math.sin(math.radians(min_elev)) - math.sin(phi) * math.sin(d)) / (
            math.cos(phi) * math.cos(d)
        )
        if abs(cosH) <= 1:  # the sun exactly at min_elev, morning and evening
            for H in (-math.acos(cosH), math.acos(cosH)):
                az = math.degrees(
                    math.atan2(
                        -math.sin(H) * math.cos(d),
                        math.cos(phi) * math.sin(d) - math.sin(phi) * math.cos(d) * math.cos(H),
                    )
                )
                out.append((min_elev, (az if lat < 0 else az + 180.0) % 360.0))
    return out


def noon_suns(lat=LAT):
    """Noon at both solstices: (elevation, azimuth in the cell frame)."""
    out = []
    for d in (-23.44, 23.44):
        e = 90.0 - abs(lat - d)
        toward_equator = 0.0 if lat < 0 else 180.0
        out.append((e, toward_equator if lat - d < 0 else (toward_equator + 180) % 360))
    return out


def hem_at(design, side, s):
    """Hem height of a skirt at along-edge coordinate s (x for the y-ends)."""
    h = design["hem"][side]
    if side in ("-y", "+y") and abs(s) <= PASSAGE_HALF:
        return max(h, BAY_TOP + C16 + 0.10)
    return h


def exits(design, p, d):
    """What a ray from p along d meets first: 'roof', 'skirt' or 'open' (sky)."""
    X, (y0, y1), zr = design["x"], design["y"], design["roof_z"]
    if d[2] <= 0:
        return "ground"
    t_roof = (zr - p[2]) / d[2]
    ts = []
    if d[0] > 1e-12:
        ts.append(((X - p[0]) / d[0], "+x"))
    if d[0] < -1e-12:
        ts.append(((-X - p[0]) / d[0], "-x"))
    if d[1] > 1e-12:
        ts.append(((y1 - p[1]) / d[1], "+y"))
    if d[1] < -1e-12:
        ts.append(((y0 - p[1]) / d[1], "-y"))
    t_side, side = min(ts) if ts else (1e9, None)
    if t_roof <= t_side:
        return "roof"
    q = [p[i] + d[i] * t_side for i in range(3)]
    s = q[1] if side in ("-x", "+x") else q[0]
    return "skirt" if q[2] >= hem_at(design, side, s) else "open"


NORMALS = {"up": (0, 0, 1), "+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}
_DIRS = []


def _dirs(n=24):
    if not _DIRS:
        for i in range(n * 2):  # elevation bands over the full sphere
            el = -math.pi / 2 + (i + 0.5) * math.pi / (2 * n)
            m = max(4, int(round(4 * n * math.cos(el))))
            for j in range(m):
                az = (j + 0.5) * 2 * math.pi / m
                w = math.cos(el) * (math.pi / (2 * n)) * (2 * math.pi / m)
                _DIRS.append(
                    ((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)), w)
                )
    return _DIRS


def light_at(design, p, sun, normal):
    """Illuminance (klux) on a surface at p with the given normal: direct + sky + ground (der)."""
    e, az = sun
    s = sun_dir(e, az)
    En = dni_klux(e)
    cos_i = sum(s[i] * normal[i] for i in range(3))
    direct = 0.0
    if cos_i > 0:
        hit = exits(design, p, s)
        direct = En * cos_i * (1.0 if hit == "open" else FABRIC_T if hit == "roof" else 0.0)
    L_sky = DIFFUSE / math.pi
    sunlit_ground = ALBEDO * (En * math.sin(math.radians(e)) + DIFFUSE) / math.pi
    shaded_ground = (
        ALBEDO * 0.3 * DIFFUSE / math.pi
    )  # ours: ground under the roof sees ~30 % of sky
    X, (y0, y1) = design["x"], design["y"]
    tot = 0.0
    for d, w in _dirs():
        c = sum(d[i] * normal[i] for i in range(3))
        if c <= 0:
            continue
        if d[2] > 0:
            if exits(design, p, d) == "open":
                tot += L_sky * c * w
        else:
            t = -p[2] / d[2]
            g = (p[0] + d[0] * t, p[1] + d[1] * t)
            # a downward ray leaves through the skirts' openings only below the hems: treat every
            # downward ray as reaching the ground (conservative), sunlit outside the roof's footprint
            inside = abs(g[0]) <= X and y0 <= g[1] <= y1
            tot += (shaded_ground if inside else sunlit_ground) * c * w
    return direct, direct + tot


def light_table(design, suns):
    """Worst look and surface for each sun: (sun, look, surface, direct, total)."""
    rows = []
    for sun in suns:
        worst = None
        for name, p in LOOKS:
            for nn, n in NORMALS.items():
                d, t = light_at(design, p, sun, n)
                if worst is None or t > worst[4]:
                    worst = (sun, name, nn, d, t)
        rows.append(worst)
    return rows


def direct_hits(design, suns):
    """Count of (sun, look) pairs where the sun's beam reaches the look point."""
    hits = 0
    for sun in suns:
        s = sun_dir(*sun)
        for name, p in LOOKS:
            if exits(design, p, s) == "open":
                hits += 1
    return hits


def hem_needed(design, suns):
    """Per skirt: the highest hem that keeps every look out of direct sun for these suns (der)."""
    need = {}
    X, (y0, y1), zr = design["x"], design["y"], design["roof_z"]
    for sun in suns:
        s = sun_dir(*sun)
        for name, p in LOOKS:
            t_roof = (zr - p[2]) / s[2]
            for side, t in (
                ("+x", (X - p[0]) / s[0] if s[0] > 1e-12 else None),
                ("-x", (-X - p[0]) / s[0] if s[0] < -1e-12 else None),
                ("+y", (y1 - p[1]) / s[1] if s[1] > 1e-12 else None),
                ("-y", (y0 - p[1]) / s[1] if s[1] < -1e-12 else None),
            ):
                if t is None or t >= t_roof:
                    continue
                q = [p[i] + s[i] * t for i in range(3)]
                other = q[1] if side in ("-x", "+x") else q[0]
                inside = (abs(other) <= X) if side in ("-y", "+y") else (y0 <= other <= y1)
                if inside:
                    need[side] = min(need.get(side, zr), q[2])
    return need


# ---------------------------------------------------------------- clearance (paper check)
def clearances(design, sw):
    """Least margin to C16 of roof, skirts and masts against the arms' swept points (der)."""
    X, (y0, y1), zr = design["x"], design["y"], design["roof_z"]
    out = {}
    mode = design["sweep"]
    ceiling = zr - C16
    roof_m, skirt_m, mast_m = 9.0, 9.0, 9.0
    roof_w = skirt_w = mast_w = ""
    for name, d in sw.items():
        pts = d["poses"] if mode == "poses" else d["points"]
        for p, r, what in pts:
            x, y, z = p
            if mode == "clip" and z + r > ceiling:
                z = ceiling - r  # re-planned under the ceiling, same plan-view place (ours)
            # roof underside over the footprint
            if abs(x) <= X + r and y0 - r <= y <= y1 + r:
                m = zr - (z + r)
                if m < roof_m:
                    roof_m, roof_w = m, name
            # skirts: vertical planes |x| = X, y = y0, y = y1 from the hem up to the roof
            for side, dist, s in (
                ("-x", x + X, y),
                ("+x", X - x, y),
                ("-y", y - y0, x),
                ("+y", y1 - y, x),
            ):
                if z + r < hem_at(design, side, s):
                    continue
                along_ok = (y0 - r <= y <= y1 + r) if side in ("-x", "+x") else (abs(x) <= X + r)
                if along_ok:
                    m = abs(dist) - r
                    if m < skirt_m:
                        skirt_m, skirt_w = m, "%s %s" % (name, side)
            for rack, masts in design["masts"].items():
                for mx, my in masts:
                    if z - r < zr:
                        m = math.hypot(x - mx, y - my) - r - MAST_R
                        if m < mast_m:
                            mast_m, mast_w = m, "%s mast (%.2f, %.2f)" % (name, mx, my)
    # the bay leaving through the end skirts' passage, and its overhang under the side skirts
    passage = min(hem_at(design, "-y", 0.0), hem_at(design, "+y", 0.0)) - BAY_TOP
    out["roof"] = (roof_m, roof_w)
    out["skirt"] = (skirt_m, skirt_w)
    out["mast"] = (mast_m, mast_w)
    out["bay passage"] = (passage, "bay top %.3f m under the end skirts' passage" % BAY_TOP)
    return out


def sweep_with_poses():
    """The as-planned sweep and the end poses of every planned joint path (work, wait, take,
    set, stow) for the ceiling design."""
    sw = sweep.sweep(steps_per_edge=8)
    import json

    plan = json.load(open(os.path.join(sweep.ROOT, "rover_cell/plans/%s.json" % sweep.LAYOUT)))
    lay = json.load(open(os.path.join(sweep.ROOT, "rover_cell/layouts/%s.json" % sweep.LAYOUT)))
    arms = {a["name"]: a for a in lay["arms"]}
    for pa in plan["arms"]:
        arm = arms[pa["name"]]
        chain = sweep.load_chain(arm["model"])
        r = sweep.LINK_RADIUS[arm["model"]]
        pts = []
        for seg in pa["segments"]:
            path = seg.get("path") or []
            for q in path[:1] + path[-1:]:
                fr, rot = sweep.fk(chain, arm["base_pos"], arm["base_rpy_deg"][2], q)
                pts += [(p, r, "link") for p in sweep.capsule_points(fr[1:])]
                pts += [
                    (p, 0.0, seg["held"])
                    for p in sweep.held_points(fr[-1], rot, seg.get("held", ""))
                ]
        sw[pa["name"]]["poses"] = pts
    return sw


# ---------------------------------------------------------------- stowing, mass, wind
STOW = {  # ours: the stowed band along the platform's outer edge, heights above the skid underside
    "mast nest (2 or 3 stages, 250 mm outer box)": 2.55,
    "spine box truss, 0.25 m deep, on the nests": 2.80,
    "awning cassettes, folded arms and end rollers beside the spine (not on it)": 2.80,
    "weather covers and fixings": 2.85,
}
SPINE_X = 3.25  # ours: spine and mast centreline, 0.11 m in from the platform's outer edge
BAND = (
    3.3585 - 0.65,
    3.3585,
)  # ours: the band's x extent (from the outer edge inward), each platform


def stow_rows(sw):
    top = max(STOW.values())
    # least distance from the stowed stack (a 0.30 m wide band at the spine, 2.30 m up to its top)
    # to the stowed arms' capsules
    least = 9.0
    for name, d in sw.items():
        for p, r in d["stow"]:
            if p[2] + r < 2.30:
                continue
            m = BAND[0] - abs(p[0]) - r
            least = min(least, m)
    return top, least


def stages(design):
    """Mast stages: the stroke from the nest (2.55 m) to the roof underside, 1.2 m a stage (ours)."""
    return 2 if design["roof_z"] - STOW["mast nest (2 or 3 stages, 250 mm outer box)"] <= 1.2 else 3


def mass_rows(design):
    """Per platform, kg (ours unless marked): structure sized by hand for the wind case of
    wind_rows; areas der from the footprint."""
    X, (y0, y1), zr = design["x"], design["y"], design["roof_z"]
    half_roof = X * (y1 - y0) + 0.3 * (y1 - y0) / 2  # der: half footprint + half the overlap
    top = zr + design["frame"]
    skirt = (y1 - y0) * (top - design["hem"]["-x"]) + sum(
        X * (top - design["hem"][e]) for e in ("-y", "+y") if design["hem"][e] < zr
    )  # its side + half of each end
    rows = [
        ("fabric, roof (blockout PVC-polyester 0.80 kg/m2, pub)", half_roof * 0.80),
        ("fabric, skirts (same, 0.80 kg/m2) incl. hems and pockets x1.15", skirt * 0.80 * 1.15),
        (
            "roller tubes and motors for skirts and roof (12 kg/m of edge, ours)",
            12.0 * ((y1 - y0) + X),
        ),
        (
            "folding arms (lateral-arm awning class), aluminium 150 x 75 x 4 box, 1.5 m pitch, 5.0 kg/m (ours)",
            5.0 * X * ((y1 - y0) / 1.5 + 1) + 5.0 * 2 * (y1 - y0),
        ),
        ("spine truss along Y, aluminium, 25 kg/m incl. telescoping ends (ours)", 25.0 * (y1 - y0)),
        (
            "two telescoping steel masts, %d stages 250/200%s mm box, 8 mm wall, 2.4 m each, +10 %% (der, 7850 kg/m3)"
            % (stages(design), "/160" if stages(design) == 3 else ""),
            2 * sum(2.4 * 4 * b * 0.008 for b in (0.25, 0.20, 0.16)[: stages(design)]) * 7850 * 1.1,
        ),
        ("mast base frames into the skid runners, braces, pins (ours)", 150.0),
        ("two hydraulic cylinders, power pack, hoses, controls (ours; site power)", 140.0),
    ]
    return rows, sum(m for _, m in rows), half_roof, skirt


RHO = 1.25  # pub: EN 1991-1-4 4.5(1) note 2
CF_UPLIFT = -1.3  # pub: EN 1991-1-4 Table 7.6, 0 deg, blockage 1 (skirts down)
CF_DOWN = 0.2  # pub: same, maximum all blockage
CF_SKIRT = 1.80  # pub: EN 1991-1-4 7.4.3 (7.7), signboard
ECC = 0.2  # pub: EN 1991-1-4 Figure 7.16, centre of force d/4 .. d/2: e = +-0.2 d (taken)
GUST_TO_MEAN = 1.0  # ours: the site's stop is a gust; pressures here use that gust directly
SF_OT = 1.5  # ours: safety factor on overturning (common practice for temporary works)


def wind_rows(design, gust, rack="b"):
    """One platform's half canopy in a gust (m/s): forces and overturning about the skid's outer
    edge, against the platform's own weight (der). Rack b is the lighter."""
    X, (y0, y1), zr = design["x"], design["y"], design["roof_z"]
    q = 0.5 * RHO * gust**2 / 1000.0  # kN/m2
    L = y1 - y0
    half = X * L
    uplift = q * abs(CF_UPLIFT) * half  # kN
    hs = zr + design["frame"] - design["hem"]["-x"]  # skirt depth, sides
    side_area = L * hs + 0.25 * L  # skirt + roof edge, m2
    end_area = X * (zr + design["frame"] - design["hem"]["+y"])
    F_side = q * CF_SKIRT * side_area  # wind across the cell (along X)
    F_end = q * CF_SKIRT * end_area  # wind along the cell (along Y)
    z_side = (zr + design["frame"] + design["hem"]["-x"]) / 2
    # overturning across X about the platform's outer edge (x = -3.3585 for a): uplift resultant
    # at the half roof's centre shifted 0.2 d outward
    edge = -PLAT_X[1]
    xc = -X / 2 - ECC * X
    W = (RACK_MASS[rack] + SKID_MIN) * 9.81 / 1000.0  # kN
    x_cg = -(PLAT_X[0] + PLAT_X[1]) / 2  # ours: mid-width
    M_res = W * (x_cg - edge)
    M_ot = (
        F_side * z_side + uplift * (edge - xc)
        if xc < edge
        else F_side * z_side - uplift * (xc - edge)
    )
    # lifting the whole platform: uplift against weight
    # the masts: uplift resultant (shifted 0.2 d) and side force, shared by the two masts
    e_mast = abs(xc - (-SPINE_X - 0.08))
    M_mast = (uplift * e_mast + F_side * (zr + design["frame"])) / 2.0
    W250 = (0.25**4 - 0.234**4) / (6 * 0.25)  # der: 250 x 8 box, m3
    W200 = (0.20**4 - 0.184**4) / (6 * 0.20)
    sigma = M_mast / W200 / 1000.0  # MPa in the inner stage (der, bending)
    arm_len = max(SPINE_X + 0.15, X - SPINE_X)  # the longer folding arm, m
    w_arm = q * abs(CF_UPLIFT) * 1.5  # kN/m on one arm (1.5 m pitch)
    I_arm = (0.075 * 0.15**3 - 0.067 * 0.142**3) / 12  # der: 150 x 75 x 4 box
    sig_arm = w_arm * arm_len**2 / 2 / (I_arm / 0.075) / 1000.0
    return {
        "sig_arm": sig_arm,
        "M_mast": M_mast,
        "sigma": sigma,
        "q": q,
        "uplift": uplift,
        "F_side": F_side,
        "F_end": F_end,
        "M_ot": M_ot,
        "M_res": M_res,
        "W": W,
        "ratio": M_ot / M_res,
        "z_side": z_side,
        "side_area": side_area,
        "half": half,
    }


ARM_ALLOW = 140.0  # ours: 6061-T6 (yield 240 MPa, pub) / 1.7
MAST_ALLOW = 150.0  # ours: S355 box, bending allowable after 1.5 on load and pin/sleeve losses


def gust_limit(design, sf=SF_OT):
    """The highest gust both platforms stand (overturning x sf) and the masts carry (der)."""
    lo, hi = 1.0, 60.0
    for _ in range(60):
        mid = (lo + hi) / 2
        ws = [wind_rows(design, mid, r) for r in ("a", "b")]
        if (
            max(w["ratio"] for w in ws) * sf <= 1.0
            and max(w["sigma"] for w in ws) * 1.5 <= MAST_ALLOW
            and max(w["sig_arm"] for w in ws) * 1.5 <= ARM_ALLOW
        ):
            lo = mid
        else:
            hi = mid
    return lo


def low15(lat=LAT):
    """The sun at 15 deg, morning and evening, at both solstices (cell frame)."""
    out = []
    phi = math.radians(lat)
    for lab, d in (
        ("summer", -23.44 if lat < 0 else 23.44),
        ("winter", 23.44 if lat < 0 else -23.44),
    ):
        dd = math.radians(d)
        cosH = (math.sin(math.radians(15.0)) - math.sin(phi) * math.sin(dd)) / (
            math.cos(phi) * math.cos(dd)
        )
        H = math.acos(cosH)
        for part, hh in (("am", -H), ("pm", H)):
            az = math.degrees(
                math.atan2(
                    -math.sin(hh) * math.cos(dd),
                    math.cos(phi) * math.sin(dd) - math.sin(phi) * math.cos(dd) * math.cos(hh),
                )
            )
            out.append(
                ("15°, %s %s" % (lab, part), (15.0, (az if lat < 0 else az + 180.0) % 360.0))
            )
    return out


# ---------------------------------------------------------------- tables
def tables():
    sw = sweep_with_poses()
    suns = site_suns()
    noon = noon_suns()
    low = [s for s in suns if abs(s[0] - 15.0) < 0.6]
    out = []
    out.append("<!-- canopy tables: written by canopy.py -->")
    # sweep summary
    out.append(
        "\n**Swept tops of line K's arms** (der: FK of the committed plan, 3 bays; link capsules ours)\n"
    )
    out.append("| Arm | Top, planned paths m | Top, end poses only m | x range m | y range m |")
    out.append("|---|---|---|---|---|")
    for name, d in sw.items():
        P, Q = d["points"], d["poses"]
        out.append(
            "| %s | %.3f | %.3f | %.2f .. %.2f | %.2f .. %.2f |"
            % (
                name,
                max(p[2] + r for p, r, _ in P),
                max(p[2] + r for p, r, _ in Q),
                min(p[0] for p, _, _ in P),
                max(p[0] for p, _, _ in P),
                min(p[1] for p, _, _ in P),
                max(p[1] for p, _, _ in P),
            )
        )
    # designs
    out.append("\n**The designs** (ours)\n")
    out.append(
        "| Design | What | Roof underside m | Footprint x .. m | y m | Hem sides / ends m | Bay passage hem m |"
    )
    out.append("|---|---|---|---|---|---|---|")
    for k, D in DESIGNS.items():
        out.append(
            "| %s | %s | %.2f | ±%.2f | %.2f .. %.2f | %.2f / %.2f | %.3f over |x| ≤ %.2f |"
            % (
                k,
                D["what"],
                D["roof_z"],
                D["x"],
                D["y"][0],
                D["y"][1],
                D["hem"]["-x"],
                D["hem"]["-y"],
                hem_at(D, "-y", 0.0),
                PASSAGE_HALF,
            )
        )
    # light
    out.append(
        "\n**Light at the looks** (der; worst look and surface; direct beam counted where it reaches)\n"
    )
    out.append(
        "| Design | Sun | Elev deg | Az deg (cell) | Direct normal klux | Worst look | Surface | Direct klux | Total klux | vs PRO S 80 | vs 421's 17 (its estimate) |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    gates = {}
    for k, D in DESIGNS.items():
        cases = [("noon, summer", noon[0]), ("noon, winter", noon[1])] + low15()
        for lab, sun in cases:
            r = light_table(D, [sun])[0]
            out.append(
                "| %s | %s | %.1f | %.0f | %.1f | %s | %s | %.1f | %.1f | %s | %s |"
                % (
                    k,
                    lab,
                    sun[0],
                    sun[1],
                    dni_klux(sun[0]),
                    r[1],
                    r[2],
                    r[3],
                    r[4],
                    "under" if r[4] < PROS_SHOWN else "OVER",
                    "under" if r[4] <= CANOPY_421 else "over",
                )
            )
        hits = direct_hits(D, suns)
        need = hem_needed(D, suns)
        gates[k] = {"hits": hits, "need": need, "n": len(suns)}
    out.append(
        "\n**Direct sun on any look, all sun positions ≥ 15° over the year at the site** (der)\n"
    )
    out.append(
        "| Design | Sun positions | Look-sun pairs in direct sun | Highest hem that shades every look -x / +x / -y / +y m | Hem margin m (least) |"
    )
    out.append("|---|---|---|---|---|")
    for k, D in DESIGNS.items():
        g = gates[k]
        need = g["need"]
        margins = [need[s] - D["hem"][s] for s in need]
        g["hem_margin"] = min(margins) if margins else 9.0
        out.append(
            "| %s | %d | %d | %s | %.3f |"
            % (
                k,
                g["n"],
                g["hits"],
                " / ".join("%.2f" % need.get(s, D["roof_z"]) for s in ("-x", "+x", "-y", "+y")),
                g["hem_margin"],
            )
        )
    # any azimuth: a sun at 15 deg from every direction (orientation rule dropped)
    out.append(
        "\n**Sensitivity: the cell set down in any orientation** (sun at 15°, 30°, 45° from every 5° of azimuth; der)\n"
    )
    out.append(
        "| Design | Look-sun pairs in direct sun | Highest hem that shades every look -x / +x / -y / +y m |"
    )
    out.append("|---|---|---|")
    anyaz = [(e, a) for e in (15.0, 30.0, 45.0) for a in range(0, 360, 5)]
    for k, D in DESIGNS.items():
        need = hem_needed(D, anyaz)
        out.append(
            "| %s | %d of %d | %s |"
            % (
                k,
                direct_hits(D, anyaz),
                len(anyaz) * len(LOOKS),
                " / ".join("%.2f" % need.get(s, D["roof_z"]) for s in ("-x", "+x", "-y", "+y")),
            )
        )
    # clearance
    out.append(
        "\n**Clearance to C16 (50 mm)** (der: least distance from each canopy part to a swept arm capsule or held part; C16 needs ≥ 0.050 m)\n"
    )
    out.append("| Design | Against | Roof underside m | Skirts m | Masts m | Bay passage m |")
    out.append("|---|---|---|---|---|---|")
    for k, D in DESIGNS.items():
        c = clearances(D, sw)
        if (
            D["sweep"] == "clip"
        ):  # the roof is the ceiling: its margin is the end poses' (re-plan keeps C16)
            c["roof"] = clearances(dict(D, sweep="poses"), sw)["roof"]
        gates[k]["clear"] = c
        out.append(
            "| %s | %s | %.3f (%s) | %.3f (%s) | %.3f (%s) | %.3f |"
            % (
                k,
                {
                    "poses": "end poses",
                    "clip": "committed plan, held under the ceiling (re-plan)",
                    "plan": "committed plan",
                }[D["sweep"]],
                c["roof"][0],
                c["roof"][1],
                c["skirt"][0],
                c["skirt"][1],
                c["mast"][0],
                c["mast"][1],
                c["bay passage"][0],
            )
        )
    c = clearances(dict(DESIGNS["C1"], sweep="poses"), sw)
    out.append(
        "| C1 | end poses of every planned path (take, set, wait, stow) | %.3f (%s) | %.3f (%s) | %.3f (%s) | %.3f |"
        % (
            c["roof"][0],
            c["roof"][1],
            c["skirt"][0],
            c["skirt"][1],
            c["mast"][0],
            c["mast"][1],
            c["bay passage"][0],
        )
    )
    gates["C1"]["clear_poses"] = c
    # C1 against the committed plan, to show what the ceiling costs
    c = clearances(dict(DESIGNS["C1"], sweep="plan"), sw)
    out.append(
        "| C1 | committed plan (no re-plan) | %.3f (%s) | %.3f (%s) | %.3f (%s) | %.3f |"
        % (
            c["roof"][0],
            c["roof"][1],
            c["skirt"][0],
            c["skirt"][1],
            c["mast"][0],
            c["mast"][1],
            c["bay passage"][0],
        )
    )
    gates["C1"]["clear_plan"] = c
    # stowing
    top, least = stow_rows(sw)
    out.append("\n**Stowed, each platform** (ours: the band along the outer edge; der: margins)\n")
    out.append("| Item | Top above skid underside m |")
    out.append("|---|---|")
    for k, v in STOW.items():
        out.append("| %s | %.3f |" % (k, v))
    out.append("| arms stowed (checker, line K) | %.4f |" % ARMS_STOWED_TOP)
    out.append(
        "\nStowed top %.3f m: %.3f m under the checker's 2.896 m envelope; on the LCG deck %.3f m, "
        "%.3f m under 4.1148 (the arms' own top leaves %.3f). Least gap from the stowed stack to a "
        "stowed arm: %.3f m."
        % (
            top,
            STOW_ENVELOPE - top,
            LCG_DECK + max(top, ARMS_STOWED_TOP),
            TRUCK_TOP - LCG_DECK - max(top, ARMS_STOWED_TOP),
            TRUCK_TOP - LCG_DECK - ARMS_STOWED_TOP,
            least,
        )
    )
    gates["stow"] = (top, least)
    # mass
    out.append("\n**Mass a platform** (basis in each row)\n")
    for k, D in DESIGNS.items():
        rows, tot, half, sk = mass_rows(D)
        out.append("\n%s: half roof %.1f m², skirts %.1f m² a platform\n" % (k, half, sk))
        out.append("| Item | kg |")
        out.append("|---|---|")
        for n, m in rows:
            out.append("| %s | %.0f |" % (n, m))
        out.append("| **total** | **%.0f** |" % tot)
        out.append(
            "| heaviest platform 6,900 + canopy against 10,700 | %.0f (margin %.0f) |"
            % (HEAVIEST_PLATFORM + tot, MASS_GATE - HEAVIEST_PLATFORM - tot)
        )
        gates[k]["mass"] = tot
    # wind
    out.append(
        "\n**Wind on platform b's half canopy, the lighter platform** (der from EN 1991-1-4 coefficients; "
        "platform b %.0f kg of arms, tools and items + %.0f kg skid, ours; a: %.0f kg)\n"
        % (RACK_MASS["b"], SKID_MIN, RACK_MASS["a"])
    )
    out.append(
        "| Design | Gust m/s | q kN/m² | Uplift kN | Side force kN | Overturning kN m | Restoring kN m | Ratio | x 1.5 | Mast moment kN m | Mast stress MPa | Arm stress MPa |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k, D in DESIGNS.items():
        for g in (SITE_STOP, 15.0, 20.0, 25.0):
            w = wind_rows(D, g, "b")
            out.append(
                "| %s | %.1f | %.3f | %.1f | %.1f | %.1f | %.1f | %.2f | %.2f | %.1f | %.0f | %.0f |"
                % (
                    k,
                    g,
                    w["q"],
                    w["uplift"],
                    w["F_side"],
                    w["M_ot"],
                    w["M_res"],
                    w["ratio"],
                    w["ratio"] * SF_OT,
                    w["M_mast"],
                    w["sigma"],
                    w["sig_arm"],
                )
            )
        gl = gust_limit(D)
        gates[k]["gust_limit"] = gl
        out.append(
            "| %s | **stands to %.1f** (overturning x 1.5, steel x 1.5; aluminium arms 6061-T6 at %.0f MPa allowable) | | | | | | | | | | |"
            % (k, gl, ARM_ALLOW)
        )
    return "\n".join(out) + "\n", gates


def verdict(gates):
    """Pass/fail of the four together for each design (light, clearance, stowed, wind)."""
    lines = []
    top, least = gates["stow"]
    for k, D in DESIGNS.items():
        g = gates[k]
        light_ok = g["hits"] == 0
        c = g["clear"]
        clear_ok = min(c["roof"][0], c["skirt"][0], c["mast"][0], c["bay passage"][0]) >= C16
        stow_ok = top <= STOW_ENVELOPE and least >= C16
        wind_ok = g["gust_limit"] >= SITE_STOP
        mass_ok = HEAVIEST_PLATFORM + g["mass"] <= MASS_GATE
        lines.append(
            "%s: light %s (hem margin %.3f m), clearance %s (least %.3f m), stowed %s (%.3f m under "
            "2.896), wind %s (strike at %.1f m/s gust vs %.1f), mass %s"
            % (
                k,
                "pass" if light_ok else "FAIL",
                g["hem_margin"],
                "pass" if clear_ok else "FAIL",
                min(c["roof"][0], c["skirt"][0], c["mast"][0], c["bay passage"][0]),
                "pass" if stow_ok else "FAIL",
                STOW_ENVELOPE - top,
                "pass" if wind_ok else "FAIL",
                g["gust_limit"],
                SITE_STOP,
                "pass" if mass_ok else "FAIL",
            )
        )
    return lines


def main():
    text, gates = tables()
    v = verdict(gates)
    text += "\n**Verdict** (der)\n\n" + "\n".join("- " + s for s in v) + "\n"
    if "--check" in sys.argv:
        readme = open(os.path.join(HERE, "README.md")).read()
        if text not in readme:
            print("README.md does not hold canopy.py's tables: run without --check and paste")
            sys.exit(1)
        print("README.md holds canopy.py's tables")
        print("\n".join(v))
        return 1 if "FAIL" in v[0] else 0  # C1, the recommended design, must pass all four
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
