#!/usr/bin/env python3
"""Task 421: which depth sensors meet each look's accuracy in direct sun (stdlib only).

    python3 -I docs/rover-cell-sensing-in-sun/sensing.py          # prints every table in README.md

Basis of each number is in README.md (published / derived / ours). The looks' non-camera terms
are 398's rows (branch org/398-find-how-much-of-each-tool, d93c9a9), the camera's own terms taken out.
"""
import math

# ---- light at the scene, klux -------------------------------------------------------------
SUN = 100.0          # direct sun, design (Zivid FAQ: 32-100+ klux; published)
UNDER_PART = 30.0    # scene in the shadow of the module or tube, lit by sunlit ground (ours: albedo 0.3 x 100)
SHADE = 17.0         # under a station canopy: clear-sky diffuse 150 W/m2 (ours) x 116 lm/W (NIST, derived)
HOOD = 3.0           # inside a skirt or hood round the look zone (ours)
NIGHT = 0.5          # night, the cell's own work lights (ours)
CONDITIONS = [("bare", None), ("canopy", SHADE), ("hood", HOOD), ("night", NIGHT)]

FEATURE_OFFSET = 50.0   # mm, feature off the image centre (398, ours)
EDGE_POINTS = 100       # edge points on the feature (398, ours)
PERIMETER = 40.0        # mm, a 7 x 13.5 slot or a 14 mm hole (derived from parts.md sizes)


def rss(xs):
    return math.sqrt(sum(x * x for x in xs))


# ---- looks: tolerance, non-camera terms (398), cross-talk, base share 25 % ("25 % stands", 398)
# each: name, tol, others (rnd+sys, RSS'd), xt, bases (count of bases at 25 %), z_m, scene klux, looks sharing
LOOKS = [
    dict(id="L1", name="rail tab into the tube's hole, across (rail arm, from above)", tol=0.93,
         others=[0.040, 0.203, 0.300, 0.050, 0.025, 0.035], xt=0.195, bases=1, z=0.50, scene=SUN, n=1,
         basis="parts.md tab play +/-0.93; 398's rail-arm rows without the camera's two"),
    dict(id="L2", name="module on its rails, along (rail look + KR 210 look)", tol=3.65,
         others=[1.000, 0.025, 0.000, 0.100, 0.040, 0.203, 0.300, 0.050, 0.025, 0.035,
                 0.060, 0.120, 0.200, 0.166, 0.000], xt=0.195 + 0.027, bases=2, z=0.50, scene=SUN, n=2,
         basis="parts.md +/-3.65 (292's slots); 398's joint rows without the camera's four"),
    dict(id="L3", name="rivet tip into its passage (rivet arm, from below)", tol=1.40,
         others=[0.020, 0.164, 0.210, 0.150, 0.100, 0.010, 0.000, 0.017, 0.023], xt=0.369, bases=1,
         z=0.35, scene=UNDER_PART, n=1, basis="381/398 capture +/-1.40; 398's rivet rows without the camera's two"),
    dict(id="L4", name="socket onto the strap's M8 nut (nut arm, from below)", tol=1.00,
         others=[0.020, 0.164, 0.210, 0.000, 0.023], xt=0.0, bases=1, z=0.35, scene=SUN, n=1,
         basis="344/398 +/-1.00; 398's nut rows without the camera's two"),
    dict(id="L5", name="module on its pallet (module arm's pick)", tol=10.0, others=[], xt=0.0, bases=0,
         z=1.00, scene=SUN, n=1, basis="ours: cups take +/-10 mm; the set look (L2) corrects the rest"),
    dict(id="L6", name="rover's stop (tube at the station)", tol=25.0, others=[], xt=0.0, bases=0,
         z=0.80, scene=SUN, n=1, basis="ours: the hole must land in the rail look's view; L1 then fixes it"),
]


def allowance(lk):
    """Camera term (+/- mm, 398's bound) each look may take: tolerance - cross-talk - bases, RSS'd."""
    room = lk["tol"] - lk["xt"] - 0.25 * lk["tol"] * lk["bases"]
    left = room * room - sum(x * x for x in lk["others"])
    if left <= 0:
        return 0.0
    return math.sqrt(left / lk["n"])


# ---- candidates --------------------------------------------------------------------------
# kind: tri (triangulation: noise ~ z^2), tof (noise ~ z), 2d (no depth; Z from known geometry)
# sz: depth noise 1 sigma at zref, no ambient (mm); p: lateral point spacing at zref (mm)
# emax: ambient (klux) at which the maker shows points WITH the test condition stated; None = passive
# claim: maker's figure without test condition (not used to decide); true_mm: trueness term (+/-)
CANDS = [
    dict(id="A0", name="Zivid 2+ M60 (assumed so far)", kind="tri", z=(0.30, 1.10), zref=0.60, sz=0.05,
         p=0.24, emax=3.0, claim=None, true_mm=0.10, fill_bare=1.0, kg=1.0, usd=None),
    dict(id="A1", name="Mech-Eye PRO S (blue LED SL)", kind="tri", z=(0.50, 1.00), zref=1.00, sz=0.05,
         p=0.385, emax=80.0, claim=">20 klux (brochure, no condition)", true_mm=0.10, fill_bare=1.0,
         kg=1.6, usd=10350),
    dict(id="A2", name="Photoneo PhoXi S Gen3 (laser SL, ALS)", kind="tri", z=(0.384, 0.52), zref=0.442,
         sz=0.03, p=0.16, emax=None, claim="100 klux, no condition", true_mm=0.10, fill_bare=1.0,
         kg=0.9, usd=None, active=True),
    dict(id="A3", name="Photoneo PhoXi M Gen3 (laser SL, ALS)", kind="tri", z=(0.458, 1.118), zref=0.655,
         sz=0.03, p=0.23, emax=None, claim="100 klux, no condition", true_mm=0.10, fill_bare=1.0,
         kg=0.95, usd=None, active=True),
    dict(id="A4", name="Mech-Eye LSR L (laser SL)", kind="tri", z=(1.20, 3.00), zref=3.00, sz=0.5,
         p=1.46, emax=100.0, claim=">30 klux (brochure)", true_mm=0.30, fill_bare=0.7, kg=None, usd=None),
    dict(id="B1", name="Keyence LJ-X8400 (laser line, scanned)", kind="tri", z=(0.32, 0.44), zref=0.38,
         sz=0.32, p=0.066, emax=10.0, claim=None, true_mm=0.10, fill_bare=1.0, kg=None, usd=None),
    dict(id="C1", name="Stereolabs ZED X Mini 4 mm (passive stereo)", kind="tri", z=(0.15, 6.0), zref=1.0,
         sz=1.0 / (1144 * 0.05) * 0.1, p=1.0 / 1144 * 1000, emax=None, claim=None, true_mm=0.20,
         fill_bare=0.3, kg=None, usd=600),
    dict(id="C2", name="Orbbec Gemini 335L (active+passive stereo)", kind="tri", z=(0.26, 3.0), zref=2.0,
         sz=16.0, p=2.0 / 640 * 1000, emax=None, claim="100 klux, no condition", true_mm=0.50,
         fill_bare=0.3, kg=None, usd=None),
    dict(id="D1", name="Basler blaze-101 (ToF 940 nm)", kind="tof", z=(0.30, 1.50), zref=1.0, sz=1.0,
         p=1.0 * 2 * math.tan(math.radians(33.5)) / 640 * 1000, emax=60.0, claim=None, true_mm=5.0,
         fill_bare=1.0, kg=0.69, usd=None),
    dict(id="D2", name="SICK Visionary-T Mini (ToF)", kind="tof", z=(0.5, 16.0), zref=1.0, sz=0.8,
         p=1000 * math.radians(0.14), emax=50.0, claim=None, true_mm=5.0, fill_bare=1.0, kg=None, usd=None),
    dict(id="E1", name="IDS uEye FA 5 MP + 12 mm lens (2D, known geometry)", kind="2d", z=(0.15, 3.0),
         zref=0.35, sz=0.0, p=0.35 * 3.45 / 12, emax=None, claim=None, true_mm=0.10, fill_bare=1.0,
         kg=0.3, usd=None),
]
Z_KNOWN = 2.0      # mm: a 2D look's distance error, from the rail look or the part's drawing (ours)
OFFSET_2D = 10.0   # mm: a 2D look servoes the feature to within 10 mm of the image centre (ours)


def sun_factor(e, emax):
    """Noise multiplier at ambient e for an active sensor rated to emax (fit to Basler's published
    ToF points: x<2 at 0.39 of the limit, x7 at the limit; assumed for other active sensors: ours)."""
    return 1.0 + 6.0 * (e / emax) ** 2


def camera_term(c, z_m, e):
    """(+/- mm camera term at distance z and ambient e, note) or (None, reason)."""
    z = z_m * 1000.0
    lo, hi = c["z"]
    if not (lo - 1e-9 <= z_m <= hi + 1e-9):
        return None, "out of range"
    active = c["kind"] != "2d" and (c["emax"] is not None or c.get("active"))
    if c["emax"] is None and c.get("active"):
        if e > 3.0:
            return None, "claim only"
        f, fill = 1.0, 1.0
    elif c["emax"] is not None:
        if e > c["emax"]:
            return None, "no points"
        f = sun_factor(e, c["emax"])
        fill = 1.0 if e <= 0.5 * c["emax"] else 0.5          # ours: half the edge points near the limit
    else:
        f, fill = 1.0, (c["fill_bare"] if e > HOOD else 1.0)  # passive: glare and bare glass (ours)
    scale = (z_m / c["zref"]) ** 2 if c["kind"] == "tri" else z_m / c["zref"]
    sz = c["sz"] * scale * f
    p = c["p"] * z_m / c["zref"]
    n = min(EDGE_POINTS, PERIMETER / p) * fill
    if n < 8:
        return None, "too coarse"
    fit = math.sqrt(p * p + sz * sz) / math.sqrt(n / 4.0)
    terms = [c["true_mm"] * (FEATURE_OFFSET / 50.0), fit]
    if c["kind"] == "2d":
        terms.append(OFFSET_2D * Z_KNOWN / z)
    del active
    return rss(terms), ""


def first_condition(c, lk, allow):
    for label, e in CONDITIONS:
        light = lk["scene"] if e is None else min(e, lk["scene"])
        t, why = camera_term(c, lk["z"], light)
        if t is not None and t <= allow:
            return label, t
        if why in ("out of range", "too coarse"):
            return why, None
    return "no", None


def main():
    print("<!-- allow -->")
    print("| Look | Tolerance ±mm | Non-camera RSS | Cross-talk | Bases at 25 % | Camera may take ±mm | Scene in sun klux |")
    print("|---|---|---|---|---|---|---|")
    allows = {}
    for lk in LOOKS:
        a = allowance(lk)
        allows[lk["id"]] = a
        print(f"| {lk['id']} {lk['name']} | {lk['tol']:.2f} | {rss(lk['others']):.3f} | {lk['xt']:.3f} | "
              f"{0.25 * lk['tol'] * lk['bases']:.3f} | {a:.3f} | {lk['scene']:.0f} |")
    print()
    print("<!-- matrix -->")
    print("| Candidate | " + " | ".join(lk["id"] for lk in LOOKS) + " |")
    print("|---|" + "---|" * len(LOOKS))
    for c in CANDS:
        cells = []
        for lk in LOOKS:
            label, t = first_condition(c, lk, allows[lk["id"]])
            cells.append(f"{label} {t:.2f}" if t is not None else label)
        print(f"| {c['id']} {c['name']} | " + " | ".join(cells) + " |")
    print()
    print("<!-- terms -->")
    print("| Candidate | Look | z m | Light klux | Camera term ±mm |")
    print("|---|---|---|---|---|")
    for cid, lid, e in [("A0", "L1", HOOD), ("A0", "L1", SHADE), ("A1", "L1", SHADE), ("A1", "L1", 40.0),
                        ("A1", "L1", 80.0), ("A1", "L1", SUN), ("A1", "L2", SHADE),
                        ("E1", "L3", UNDER_PART), ("E1", "L4", SUN), ("E1", "L1", SUN), ("A1", "L5", SHADE)]:
        c = next(x for x in CANDS if x["id"] == cid)
        lk = next(x for x in LOOKS if x["id"] == lid)
        t, why = camera_term(c, lk["z"], min(e, lk["scene"]))
        print(f"| {cid} | {lid} | {lk['z']:.2f} | {min(e, lk['scene']):.0f} | "
              f"{(f'{t:.3f}' if t is not None else why)} |")


    print()
    print("<!-- row -->")
    print("| Look | Sensor | Light klux (canopy / worst within rating) | Camera term ±mm | sigma mm (normal, term/3) | Allowance ±mm | Used |")
    print("|---|---|---|---|---|---|---|")
    for lid, cid, lo, hi in [("L1", "A1", SHADE, 80.0), ("L2", "A1", SHADE, 80.0), ("L3", "E1", SHADE, UNDER_PART),
                             ("L4", "E1", SHADE, SUN), ("L5", "C1", SHADE, SUN), ("L6", "C1", SHADE, SUN)]:
        c = next(x for x in CANDS if x["id"] == cid)
        lk = next(x for x in LOOKS if x["id"] == lid)
        t0, _ = camera_term(c, lk["z"], lo)
        t1, _ = camera_term(c, lk["z"], hi)
        a = allows[lid]
        print(f"| {lid} | {cid} | {lo:.0f} / {hi:.0f} | {t0:.3f} / {t1:.3f} | {t0 / 3:.3f} / {t1 / 3:.3f} | "
              f"{a:.3f} | {100 * t1 / a:.0f} % |")
    print()
    print("<!-- sens -->")
    for lid, tol in [("L3", 4.0), ("L2", 1.40), ("L1", 2.61)]:
        lk = dict(next(x for x in LOOKS if x["id"] == lid), tol=tol)
        print(f"- {lid} at ±{tol:.2f}: camera may take ±{allowance(lk):.3f} mm")


if __name__ == "__main__":
    main()
