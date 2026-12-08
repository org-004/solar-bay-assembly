"""Pedestal steel mass derived from each arm's foundation loads (run 321).

Published inputs: arm mass, payload, reach and footprint (KUKA data sheets) and the
foundation loads of the KR 210 R3300-2 K (KUKA MA KR QUANTEC-2 K+P V6, 26.01.2024,
section 4.7.4). KUKA's foundation loads for the KR 20 R1810-2 and KR 10 R1100-2 were not
found; they are scaled from the KR 210's by the rule in `loads()` (ours).

The pedestal (ours): a square hollow section (S355) from the platform's deck to the arm's
base, a top plate one footprint plus 0.10 m square and a base plate the column plus 0.30 m
(bolts to the deck), four gussets. The lightest standard section is taken that meets both
  strength:  1.5 (Mk_max + Fh_max h) / W + 1.5 Fv_max / A <= 355 MPa
  stiffness: (Mk_max h + Fh_max h^2 / 2) / (E I) <= 0.1 mrad at the arm's base
(0.1 mrad moves the KR 210's flange 0.27 mm at full reach: under the tools' 2 mm float).
"""
G, E, FY, STEEL = 9.81, 210e9, 355e6, 7850.0
GAMMA, THETA_MAX, DECK_Z = 1.5, 1e-4, 0.37

# KR 210 R3300-2 K, published: 1266 kg, 210 kg, 3.3 m; F(v max) 25,700 N, F(h max)
# 19,900 N, M(k max) 44,300 N m.
REF = dict(mass=1266.0, payload=210.0, reach=3.3, fv=25700.0, fh=19900.0, mk=44300.0)

ARMS = {
    # key: mass kg, max payload kg, reach m, footprint m, plate thickness m (ours)
    "kr210_r2700_2": dict(mass=1077.0, payload=275.0, reach=2.701, foot=(0.754, 0.754), plate=0.040),
    "kr20_r1810_2": dict(mass=255.0, payload=23.9, reach=1.813, foot=(0.4305, 0.370), plate=0.025),
    "kr10_r1100_2": dict(mass=55.0, payload=11.1, reach=1.101, foot=(0.208, 0.208), plate=0.020),
}


def _lever(m, p, r):
    """Gravity moment of the arm stretched out (its mass at a quarter reach) and its load."""
    return (m * r / 4.0 + p * r) * G


def loads(key):
    """(Fv, Fh, Mk) maxima. KR 210 R2700-2: the R3300-2 K's published values (the heavier,
    longer arm of the same family: an upper bound). Others: scaled by the R3300-2 K's ratios
    of its loads to its static lever and weight (ours)."""
    a = ARMS[key]
    if key == "kr210_r2700_2":
        return REF["fv"], REF["fh"], REF["mk"]
    w_ref = (REF["mass"] + REF["payload"]) * G
    k_mk = REF["mk"] / _lever(REF["mass"], REF["payload"], REF["reach"])
    w = (a["mass"] + a["payload"]) * G
    return REF["fv"] / w_ref * w, REF["fh"] / w_ref * w, k_mk * _lever(a["mass"], a["payload"], a["reach"])


SHS_B = [0.10, 0.12, 0.14, 0.15, 0.16, 0.18, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]
SHS_T = [0.005, 0.006, 0.008, 0.010, 0.0125, 0.016, 0.020]


def pedestal(key, base_z):
    """Return a dict: column b, t, h and the masses of column, plates, gussets, total."""
    a = ARMS[key]
    fv, fh, mk = loads(key)
    tp = a["plate"]
    top = max(a["foot"]) + 0.10
    h = base_z - DECK_Z - 2 * tp
    best = None
    for b in SHS_B:
        if b > top:
            continue
        for t in SHS_T:
            if t > b / 10 or t < b / 35:  # S355 wall slenderness, ours
                continue
            i = b ** 4 - (b - 2 * t) ** 4
            i /= 12.0
            area = b * b - (b - 2 * t) ** 2
            w = 2 * i / b
            sigma = GAMMA * (mk + fh * max(h, 0)) / w + GAMMA * fv / area
            theta = (mk * max(h, 0) + fh * max(h, 0) ** 2 / 2) / (E * i)
            if sigma > FY or theta > THETA_MAX:
                continue
            m_col = STEEL * area * max(h, 0)
            if best is None or m_col < best[0]:
                best = (m_col, b, t, sigma, theta)
    m_col, b, t, sigma, theta = best
    base = max(b + 0.30, top)
    m_top = STEEL * top * top * tp
    m_base = STEEL * base * base * tp
    m_gus = 4 * STEEL * 0.5 * 0.15 * 0.25 * tp
    total = m_col + m_top + m_base + m_gus
    return dict(key=key, base_z=base_z, fv=fv, fh=fh, mk=mk, h=h, b=b, t=t, sigma=sigma,
                theta=theta, m_col=m_col, m_top=m_top, m_base=m_base, m_gus=m_gus,
                total=total, kg=5 * round(total / 5))
