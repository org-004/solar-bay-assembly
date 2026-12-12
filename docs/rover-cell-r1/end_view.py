#!/usr/bin/env python3
"""R7: an end view of rover_cell_r1 at hold_3, looking along -Y, from the layout file and the
envelope (run 163). Standard library only:  python3 -I docs/rover-cell-r1/end_view.py

Drawn at 0.1 m a character across and 0.1 m a line up. Beams, carriages and arm bases are the
layout's boxes; the arms' links are not drawn (their wait poses fold along the tracks).
Bay section from interfaces/rover_envelope.md's heights (module underside axis + 0.124 m,
top + 0.154 m, strap ears axis - 0.095 m) and bay/ (2.382 m across).
"""

import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
L = json.load(open(os.path.join(ROOT, "rover_cell/layouts/rover_cell_r1.json")))
E = {
    f["name"]: f["value"]
    for f in json.load(open(os.path.join(ROOT, "interfaces/rover_envelope.json")))["fields"]
}
X0, X1, Z1, S = -3.4, 3.4, 2.6, 0.1
W, H = int(round((X1 - X0) / S)) + 1, int(round(Z1 / S)) + 1
grid = [[" "] * W for _ in range(H)]


def box(x0, x1, z0, z1, ch):
    for i in range(W):
        x = X0 + i * S
        if x0 - 1e-9 <= x <= x1 + 1e-9:
            for j in range(H):
                z = j * S
                if z0 - 1e-9 <= z <= z1 + 1e-9:
                    grid[j][i] = ch


half = L["rover_lane"]["width_m"] / 2
DECK = 0.37
box(-half - 2.438, -half, DECK - 0.1, DECK, "=")  # platform a deck (its line at 0.3)
box(half, half + 2.438, DECK - 0.1, DECK, "=")  # platform b deck
box(-half - 2.438, -half - 2.438, 0, DECK - 0.11, "|")
box(-half, -half, 0, DECK - 0.11, "|")
box(half, half, 0, DECK - 0.11, "|")
box(half + 2.438, half + 2.438, 0, DECK - 0.11, "|")
for a in L["arms"]:
    b = a["track"]["beam"]
    x, sx = b["pos"][0], b["size"][0] / 2
    z, sz = b["pos"][2], b["size"][2] / 2
    ch = {
        "module_arm": "R",
        "module_arm_a": "M",
        "pin_arm_a": "P",
        "pin_arm_b": "P",
        "bolt_arm": "B",
    }[a["name"]]
    box(x - sx, x + sx, z - sz, z + sz, ch)
    box(
        a["base_pos"][0] - 0.1,
        a["base_pos"][0] + 0.1,
        a["base_pos"][2],
        a["base_pos"][2] + 0.1,
        ch.lower(),
    )
for it in L["items"]:
    if it["name"] == "pin_lane":
        bx = it["boxes"][0]
        box(bx["pos"][0] - 0.05, bx["pos"][0] + 0.05, bx["pos"][2] - 0.05, bx["pos"][2] + 0.05, "l")
w2 = E["width"] / 2
box(-w2, w2, E["ground_clearance"], 0.70, "#")  # body
for s in (-1, 1):
    box(s * E["track"] / 2 - 0.1, s * E["track"] / 2 + 0.1, 0, 0.2, "o")
    box(s * (w2 + 0.1), s * (w2 + 0.1), 0, 0.7, ":")  # position error across
ax = L["tube"]["axis_z"]
box(-0.08, 0.08, 0.7, ax - 0.1, "I")  # mast
box(-1.191, 1.191, ax + 0.124, ax + 0.154, "_")  # modules
box(-0.05, 0.05, ax - 0.05, ax + 0.05, "O")  # tube
print(
    "End view of rover_cell_r1 at hold_3 (x across, -3.4 .. 3.4 m; z up, 0 .. 2.6 m; 0.1 m a character)"
)
for j in range(H - 1, -1, -1):
    print("%4.1f %s" % (j * S, "".join(grid[j]).rstrip()))
print(
    "     "
    + "".join("|" if abs((X0 + i * S) - round(X0 + i * S)) < 1e-6 else " " for i in range(W))
    + "   (| every metre, x = -3 .. 3)"
)
print(
    "R/M module arms' beams (platform b / a), r/m their bases; P pin arms' beams, p bases; B bolt arm's beam, b base;"
)
print(
    "l pin lane; # rover body %.2f m wide, o wheels (track %.2f), : position error +-0.10, I mast, O tube at %.2f, _ modules %.3f m across;"
    % (E["width"], E["track"], ax, 2.382)
)
print(
    "= platforms' decks at 0.37 m, lane %.3f m between their long sides."
    % L["rover_lane"]["width_m"]
)
