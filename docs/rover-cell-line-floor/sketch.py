#!/usr/bin/env python3
"""The recommended line (F) to scale, as SVG: a plan of the two platforms with the rovers at
an index, and a section at module place 0. Written by `line_floor.py --svg line.svg`.

Places in Y (along the lane, + downstream) follow line_floor.py: rail places at Y_r and
Y_r - pitch, module places at Y_r + 1.5 and 2.5 pitches. Figures marked (ours) are sizes
assumed for the sketch; everything else is from library/parts.md, rover.md and the v45
layout (lane 1.841 m, tube axis 1.85 m, platforms 6.058 x 2.438 m, deck 0.370 m).
"""

# Figures of the sketch, each with its source tag (published, derived or ours):
LANE_HALF = 1.841 / 2  # derived: run 166's lane, v45 layout rover_lane.width_m
PLAT_W, PLAT_L, DECK = 2.438, 6.058, 0.370  # published: the 20 ft flat rack (parts.md)
AXIS_Z = 1.85  # derived: v45 layout tube.axis_z
KR210_REACH, KR20_REACH = 2.701, 1.813  # published: KUKA datasheets (mechanisms-and-fastening.md)
MOD_W, MOD_L = 1.134, 2.382  # published: module (parts.md)
BODY_L, BODY_W = 5.20, 1.40  # derived: run 140's rover body (rover.md)
HOLDS = (3.020, 7.596)  # derived: masts at hold_3 / hold_7 from the plain end, 9 modules (rover.md)
TUBE_9 = 10.616  # published: section as shipped (parts.md)
# ours (sketch only): KR 210 base 0.90 x 0.90 at X = +/-2.0 m, A2 0.645 m above it and 0.33 m
# out (arm model, arm/arm_test.cc), wrist 0.45 m above the module at the set; KR 20 bases
# 0.50 m at X = -1.55; magazines 0.6 x 0.9 m; nutrunners 0.4 m; rivet units 1.24 x 0.53 m on
# the platforms' inner edges, beams at Z 1.62-1.70 m to X = +/-0.17 m; mast 0.24 m across.


def write(path, params):
    p = params["pitch_m"]["value"]
    end = params["rail_end_m"]["value"]
    yr = 2.044  # rail place 0; the platforms span Y 0 .. 6.058
    rails = [yr, yr - p]
    mods = [yr + 1.5 * p, yr + 2.5 * p]
    out = []
    w, h = 1300, 1290
    out.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'font-family="sans-serif" font-size="11">' % (w, h)
    )
    out.append('<rect width="100%" height="100%" fill="white"/>')

    # ---- plan: 1 px = 20 mm; Y to the right, X up
    s, y0, x0 = 50.0, 10.0, 290.0  # px/m, Y = -9.8 m at px 0 ... ; X = 0 at px x0

    def P(y, x):
        return ((y + 9.8) * s + y0, x0 - x * s)

    def rect(y1, x1, y2, x2, fill, stroke="black", dash=None, op=1.0):
        (a, b), (c, d) = P(min(y1, y2), max(x1, x2)), P(max(y1, y2), min(x1, x2))
        out.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" '
            'fill-opacity="%.2f" stroke="%s"%s/>'
            % (a, b, c - a, d - b, fill, op, stroke, ' stroke-dasharray="5,4"' if dash else "")
        )

    def text(y, x, t, anchor="start", size=11):
        a, b = P(y, x)
        out.append(
            '<text x="%.1f" y="%.1f" text-anchor="%s" font-size="%d">%s</text>'
            % (a, b, anchor, size, t)
        )

    def circle(y, x, r, stroke, dash=True, fill="none"):
        a, b = P(y, x)
        out.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s"%s/>'
            % (a, b, r * s, fill, stroke, ' stroke-dasharray="6,4"' if dash else "")
        )

    out.append(
        '<text x="10" y="18" font-size="14" font-weight="bold">Line F, plan to scale '
        "(1 px = 20 mm): two rails and two modules a stop, index two pitches (2.288 m)"
        "</text>"
    )
    # platforms
    for sgn, name in ((1, "platform b"), (-1, "platform a")):
        rect(0, sgn * LANE_HALF, PLAT_L, sgn * (LANE_HALF + PLAT_W), "#eeeeee")
        text(PLAT_L - 0.1, sgn * (LANE_HALF + PLAT_W) - (0.15 if sgn > 0 else -0.35), name, "end")
    # rovers and tubes: leader at its last stop (offset 10 pitches), follower at stop 0
    for off, label in ((10, "leader, bay b, last stop"), (0, "follower, bay b+1, stop 0")):
        lead = yr + off * p + end
        rect(lead - TUBE_9, -0.062, lead, 0.062, "#999999")
        mid = lead - (HOLDS[0] + HOLDS[1]) / 2
        rect(
            mid - BODY_L / 2,
            -BODY_W / 2,
            mid + BODY_L / 2,
            BODY_W / 2,
            "#ffd27f",
            dash=True,
            op=0.35,
        )
        for hy in HOLDS:
            rect(lead - hy - 0.15, -0.12, lead - hy + 0.15, 0.12, "#cc7a00")
        for i in range(10):
            ry = lead - end - i * p
            rect(ry - 0.05, -0.23, ry + 0.05, 0.23, "#4a7bd0")
        for m in range(9):
            if off == 10:
                c = lead - end - (m + 0.5) * p
                rect(c - MOD_W / 2, -MOD_L / 2, c + MOD_W / 2, MOD_L / 2, "#3a3", op=0.18)
        text(mid, -0.95, "rover: " + label + " (body 5.20 x 1.40, masts orange)", "middle")
    text(yr + 10 * p + end - TUBE_9 - 0.05, 0.25, "gap 0.824 m (needs 0.462)", "end", 10)
    # rail station: holders (arch), rail arms on platform a, magazines, nutrunners on b
    rect(
        rails[1] - 0.35,
        -LANE_HALF - 0.1,
        rails[0] + 0.35,
        LANE_HALF + 0.1,
        "none",
        "#a00",
        dash=True,
    )
    text(-0.1, 1.5, "hold-down arch (ours, dashed red) over both rail places", "end", 10)
    for j, ry in enumerate(rails):
        rect(ry - 0.25, -1.30, ry + 0.25, -1.80, "#7fb3ff")
        circle(ry, -1.55, KR20_REACH, "#4a7bd0")
        rect(ry - 0.30, -2.30, ry + 0.30, -3.20, "#cfe0ff")
        text(ry, -2.75, "rails %d" % j, "middle", 9)
        rect(ry - 0.20, 1.00, ry + 0.20, 1.40, "#ffb3b3")
        text(ry, 1.55, "nut %d" % j, "middle", 9)
    text(
        rails[1] - 0.3,
        -3.45,
        "rail arms (KR 20 class) + magazines; strap nutrunners below (KR 10 class, from +X)",
        "start",
        10,
    )
    # module station: KR 210s, pallets, rivet units
    for j, (my, sgn) in enumerate(((mods[0], -1), (mods[1], 1))):
        bx = sgn * 2.0
        rect(my - 0.45, bx - 0.45, my + 0.45, bx + 0.45, "#9be59b")
        circle(my, bx, KR210_REACH, "#2a2")
        text(my, bx, "KR 210 %d" % j, "middle", 10)
        px = sgn * (LANE_HALF + PLAT_W + 0.15)
        rect(my - MOD_L / 2, px, my + MOD_L / 2, px + sgn * 1.2, "#d9f2d9")
        text(my, px + sgn * 0.65, "pallet %d (36 on edge)" % j, "middle", 10)
        for side in (-1, 1):  # a 2-head unit from each platform at this place
            rect(my - 0.62, side * 0.92, my + 0.62, side * 1.45, "#f2c0f2")
            for dy in (-0.548, 0.548):
                rect(my + dy - 0.03, side * 0.17, my + dy + 0.03, side * 0.95, "#b0b")
                circle(my + dy, side * 0.20, 0.03, "#b0b", dash=False, fill="#b0b")
        rect(my - MOD_W / 2, -MOD_L / 2, my + MOD_W / 2, MOD_L / 2, "none", "#080", dash=True)
        text(my, 1.25 if j == 0 else -1.35, "module place %d" % j, "middle", 10)
    text(
        mods[0] - 0.6,
        3.75,
        "rivet units (magenta): two 2-head units a module place, one "
        "from each platform, heads at X = +/-0.200 m, rows 1.096 m apart",
        "start",
        10,
    )
    # Y ticks
    for t in range(-9, 15):
        a, b = P(t, -5.0)
        out.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="black"/>'
            % (a, b, a, b + (8 if t % 5 == 0 else 4))
        )
        if t % 5 == 0:
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle">%d m</text>' % (a, b + 20, t))
    text(-9.6, -4.4, "flow (+Y) &#8594;  feeder side &#8592; | &#8594; field side", "start", 11)

    # ---- section at module place 0, 1 px = 6 mm (z up)
    s2, cx, cz = 1 / 0.006, 650.0, 1250.0

    def Q(x, z):
        return (cx + x * s2, cz - z * s2)

    def r2(x1, z1, x2, z2, fill, stroke="black", dash=False):
        (a, b), (c, d) = Q(min(x1, x2), max(z1, z2)), Q(max(x1, x2), min(z1, z2))
        out.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s"%s/>'
            % (a, b, c - a, d - b, fill, stroke, ' stroke-dasharray="5,4"' if dash else "")
        )

    def t2(x, z, t, anchor="start"):
        a, b = Q(x, z)
        out.append('<text x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (a, b, anchor, t))

    out.append(
        '<text x="10" y="750" font-size="14" font-weight="bold">Section at module place 0, '
        "looking downstream (1 px = 6 mm)</text>"
    )
    out.append('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="black"/>' % (cz, w, cz))
    for sgn in (-1, 1):
        r2(sgn * LANE_HALF, 0, sgn * (LANE_HALF + PLAT_W), DECK, "#eeeeee")
    r2(-0.70, 0.20, 0.70, 0.90, "#ffd27f")
    t2(0, 0.45, "rover body 1.40 wide, top 0.90", "middle")
    r2(-0.12, 0.90, 0.12, AXIS_Z - 0.062, "none", "#cc7a00", dash=True)
    t2(0.14, 1.10, "mast (ours 0.24 wide), passes in an index")
    a, b = Q(0, AXIS_Z)
    out.append(
        '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#999" stroke="black"/>' % (a, b, 0.062 * s2)
    )
    r2(-0.23, AXIS_Z + 0.062 - 0.02, 0.23, AXIS_Z + 0.062 + 0.08, "#4a7bd0")
    r2(-MOD_L / 2, AXIS_Z + 0.142, MOD_L / 2, AXIS_Z + 0.172, "#3a3")
    t2(
        0,
        AXIS_Z + 0.20,
        "module 2.382 across, on the rail's top (rail 0.46 across, hat 0.08 deep)",
        "middle",
    )
    for sgn in (-1, 1):
        r2(sgn * 0.92, 1.62, sgn * 0.17, 1.70, "#f2c0f2")
        r2(sgn * 0.23, 1.70, sgn * 0.17, AXIS_Z + 0.06, "#b0b")
        r2(sgn * (LANE_HALF + 0.05), DECK, sgn * 0.92, 1.70, "#f2c0f2")
    t2(-0.9, 1.52, "rivet unit, head at X = -0.200 inside the hat", "start")
    bx, bz = -2.0, DECK + 0.645
    wx, wz = 0.0, AXIS_Z + 0.172 + 0.45
    a, b = Q(bx, DECK)
    c, d = Q(bx, bz)
    out.append(
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#9be59b" stroke="black"/>'
        % (a - 0.45 * s2, d, 0.9 * s2, b - d)
    )
    e, f = Q(wx, wz)
    out.append(
        '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2a2" stroke-width="3"/>'
        % (c, d, e, f)
    )
    dist = ((wx - bx - 0.33) ** 2 + (wz - bz) ** 2) ** 0.5
    t2(
        -2.2,
        2.75,
        "KR 210 0: A2 to wrist over the set %.2f m (limit 2.375 m: 1.150 + 1.225, the arm model)"
        % dist,
    )
    t2(1.0, 0.55, "platform b deck 0.370")
    out.append("</svg>")
    with open(path, "w") as fh:
        fh.write("\n".join(out) + "\n")
    print("wrote %s; KR 210 A2-to-wrist at the set %.2f m" % (path, dist))
