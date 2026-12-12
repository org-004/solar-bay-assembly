#!/usr/bin/env python3
"""Draws line G (rover_cell/layouts/rover_cell_line_g.json) from above, to scale,
into docs/rover-cell-line-g/line_g.svg (task 290; line F's picture, task 284,
with the 850 mm rails, the 0.95 m magazine and each module arm's swing).

The cell's Y (along the lane) runs left to right, its X (across) top to bottom;
1 m is 50 px. Drawn from the layout file alone: the two platforms (20 ft flat
racks, 2.438 x 6.058 m, the lane between them), every item's boxes, the
pallets, the rail magazine, each arm's base and its reach (dashed: KR 210
R2700 2.70 m, KR 20 R1810 1.81 m, KR 10 R1100 1.10 m), and two tubes back to
back: the leader at its last stop (stage 6) and the next one at its first.

  python3 -I docs/rover-cell-line-g/picture.py
"""

import json
import os

S = 50.0  # px a metre
Y0, Y1, X0, X1 = -13.0, 13.0, -5.2, 5.2
W, H = (Y1 - Y0) * S, (X1 - X0) * S + 60
REACH = {"kr210_r2700_2": 2.70, "kr20_r1810_2": 1.81, "kr10_r1100_2": 1.10}
COLOUR = {"kr210_r2700_2": "#c0392b", "kr20_r1810_2": "#2471a3", "kr10_r1100_2": "#229954"}


def px(y, x):
    return (y - Y0) * S, (x - X0) * S


def rect(cx, cy, sx, sy, fill, stroke="#333", op=1.0, dash=""):
    """A box of centre (x=cx, y=cy) and size (sx across, sy along) in the cell's frame."""
    u, v = px(cy - sy / 2, cx - sx / 2)
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return (
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="%.2f" '
        'stroke="%s" stroke-width="1"%s/>' % (u, v, sy * S, sx * S, fill, op, stroke, d)
    )


def text(x, y, s, size=11, colour="#111", anchor="middle"):
    u, v = px(y, x)
    return (
        '<text x="%.1f" y="%.1f" font-family="sans-serif" font-size="%d" fill="%s" text-anchor="%s">%s</text>'
        % (
            u,
            v,
            size,
            colour,
            anchor,
            s,
        )
    )


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(os.path.dirname(here))
    with open(os.path.join(root, "rover_cell", "layouts", "rover_cell_line_g.json")) as f:
        L = json.load(f)
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (W, H),
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" '
        'orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c0392b"/></marker></defs>',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    lane = L["rover_lane"]["width_m"]
    for side in (-1, 1):  # The two platforms, 20 ft flat racks, centred on Y = 0.
        out.append(rect(side * (lane / 2 + 2.438 / 2), 0.0, 2.438, 6.058, "#e5e7e9"))
    out.append(text(-(lane / 2 + 2.438 / 2), -2.7, "platform a", 12, "#555"))
    out.append(text(lane / 2 + 2.438 / 2, -2.7, "platform b", 12, "#555"))
    # The tubes: the rails' places y_k = 0.856 + 1.144 k at stage 1; a stop moves the tube -2.288 m.
    tube = L["tube"]
    stages = L["staging"]["stages"]
    n_rails = 10
    y_lo, y_hi = tube["plain_end_y"], 0.856 + 1.144 * (n_rails - 1) + 0.16
    for off, colour, label in (
        (stages[-1]["tube_offset_m"], "#f5cba7", "leader, stop 6"),
        (0.0, "#fae5d3", "next tube, stop 1 (back to back)"),
    ):
        out.append(rect(0.0, (y_lo + y_hi) / 2 + off, 1.144, y_hi - y_lo, colour, "#a04000", 0.9))
        for k in range(n_rails):
            yk = 0.856 + 1.144 * k + off
            u0, v0 = px(yk, -L["line"]["rail"]["length_m"] / 2)
            u1, v1 = px(yk, L["line"]["rail"]["length_m"] / 2)
            out.append(
                '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a04000" stroke-width="2"/>'
                % (u0, v0, u1, v1)
            )
        out.append(text(0.0, (y_lo + y_hi) / 2 + off, label, 11, "#6e2c00"))
    for it in L["items"]:
        fill = "#aab7b8" if it["name"].startswith("pedestal") else "#d6eaf8"
        if it["name"].startswith("rivet"):
            fill = "#f9e79f"
        if it["name"].startswith("hold_down"):
            fill = "#d2b4de"
        for b in it["boxes"]:
            out.append(
                rect(b["pos"][0], b["pos"][1], b["size"][0], b["size"][1], fill, "#555", 0.8)
            )
    for p in L["pallets"]:
        out.append(rect(p["pos"][0], p["pos"][1], 1.2, 1.2, "#abebc6", "#196f3d", 0.8))
        out.append(
            text(p["pos"][0], p["pos"][1] + 0.7, "pallet (36 modules)", 10, "#196f3d", "start")
        )
    for s in L["stocks"]:
        x, y = s["pick_pos"][0], s["pick_pos"][1]
        out.append(rect(x, y, 0.95, 0.5, "#fdebd0", "#935116"))
        out.append(text(x - 0.25, y, "rails", 10, "#935116"))
    for a in L["arms"]:
        x, y = a["base_pos"][0], a["base_pos"][1]
        u, v = px(y, x)
        r = REACH.get(a["model"], 1.0) * S
        c = COLOUR.get(a["model"], "#000")
        out.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" '
            'stroke-dasharray="6 4" stroke-width="1"/>' % (u, v, r, c)
        )
        out.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (u, v, c))
        below = a["name"].endswith("_1")
        out.append(text(x + (0.4 if below else -0.25), y, a["name"], 10, c))
        if a["model"] == "kr210_r2700_2":  # The side it turns its module through.
            dy = -1.0 if a["base_rpy_deg"][2] < 0 else 1.0
            u1, v1 = px(y + 1.6 * dy, x)
            out.append(
                '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" '
                'marker-end="url(#arrow)"/>' % (u, v, u1, v1, c)
            )
    # Scale bar and legend.
    u0, v0 = px(-12.5, 4.8)
    out.append(
        '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3"/>'
        % (u0, v0, u0 + 2 * S, v0)
    )
    out.append(
        '<text x="%.1f" y="%.1f" font-family="sans-serif" font-size="11">2 m</text>'
        % (u0 + 2 * S + 6, v0 + 4)
    )
    out.append(
        '<text x="10" y="%d" font-family="sans-serif" font-size="12">Line G (task 290) '
        "from above, to scale: Y along the lane left to right, X across. Dashed: reach "
        "(red KR 210, blue KR 20, green KR 10). Yellow: rivet units; purple: hold-downs; "
        "grey: pedestals; arrows: the side each module arm turns through.</text>" % (H - 30)
    )
    out.append(
        '<text x="10" y="%d" font-family="sans-serif" font-size="12">The tube indexes '
        "2.288 m (two pitches) toward -Y at each of 6 stops; rails 850 mm across the tube "
        "(rivets at the 790 span); module_arm_b sets place 0, module_arm_a place 1.</text>"
        % (H - 12)
    )
    out.append("</svg>")
    with open(os.path.join(here, "line_g.svg"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("wrote", os.path.join("docs", "rover-cell-line-g", "line_g.svg"))


if __name__ == "__main__":
    main()
