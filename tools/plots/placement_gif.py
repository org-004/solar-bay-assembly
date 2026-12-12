"""docs/img/bay_placement_rover.gif: one bay placed by the rover beneath the modules (task 146), side view.

Input: the CSV that `placement_sweep --baseline --frames FILE` writes (the
bays' bodies, the joint's sites, the saddles and the rover in Y and Z every
40 ms of simulated time). Left: the row from the side, the placed bay, the new
bay on its two cradles (squares) and masts, the rover's body (its frame's
place and pitch; 5.20 m long, 0.20-0.85 m high, interfaces/rover_envelope.json),
the piles' saddles. Right: the joint, the plain end's mouth over the neck,
true scale. The clock starts at the hand-over pose of the entry (5.60 s
before it, replayed, not drawn); the phase and the time are in the title.
Played at real time (25 frames a second). Needs matplotlib (python3-matplotlib).

    python3 tools/plots/placement_gif.py FRAMES.csv docs/img/bay_placement_rover.gif
"""

import csv
import math
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

PHASES = {
    1: "P1 sense",
    2: "P2 align",
    3: "P3 settle",
    4: "P4 verify",
    5: "P5 fine",
    6: "P6 engage: drive in and seat",
    7: "P7 lower onto the saddles, unload",
    8: "P8 latch check",
    9: "P9 released",
}
INK, BLUE, ORANGE, VIOLET, GREY = "#333333", "#2a6fb0", "#d9822b", "#7b5ea7", "#888888"
BODY_LENGTH, BODY_LOW, BODY_HIGH, HOLD = 5.20, 0.20, 0.85, 2.288


def read(path):
    with open(path) as f:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]


def chain(r, names):
    return [r[n + "_y"] for n in names], [r[n + "_z"] for n in names]


def main(src, out):
    rows = read(src)
    placed = ["placed%d" % i for i in range(8)] + ["placed_end", "shoulder", "neck_tip"]
    new = [
        "end_face",
        "near3",
        "near2",
        "near1",
        "near0",
        "bay",
        "far0",
        "far1",
        "far2",
        "far3",
        "far_point",
    ]
    fig, (ax, az) = plt.subplots(1, 2, figsize=(9.6, 4.0), gridspec_kw={"width_ratios": [2.2, 1]})
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.14, top=0.86, wspace=0.25)

    def draw(i):
        r = rows[i]
        for a in (ax, az):
            a.cla()
            for s in ("saddle_a", "saddle_b"):
                y, z = r[s + "_y"], r[s + "_z"]
                a.plot([y - 0.12, y, y + 0.12], [z + 0.06, z - 0.09, z + 0.06], color=INK, lw=2)
                a.plot([y, y], [z - 0.09, 0.0], color=INK, lw=3)
            py, pz = chain(r, placed)
            a.plot(py, pz, color=BLUE, lw=3, solid_capstyle="butt", label="placed bay")
            ny, nz = chain(r, new)
            a.plot(ny, nz, color=ORANGE, lw=3, solid_capstyle="butt", label="new bay")
        # The rover: its body about its frame (at the ground under the bay's
        # centre), pitched; masts from the body's top to the cradles.
        cy, cz, p = r["rover_y"], r["rover_z"], r["rover_pitch"]
        c, s = math.cos(p), math.sin(p)
        corners = [
            (-BODY_LENGTH / 2, BODY_LOW),
            (BODY_LENGTH / 2, BODY_LOW),
            (BODY_LENGTH / 2, BODY_HIGH),
            (-BODY_LENGTH / 2, BODY_HIGH),
            (-BODY_LENGTH / 2, BODY_LOW),
        ]
        ax.plot(
            [cy + y * c - z * s for y, z in corners],
            [cz + y * s + z * c for y, z in corners],
            color=GREY,
            lw=2,
        )
        for side, n in ((-1, "near0"), (1, "far0")):
            y0, z0 = cy + side * HOLD * c - BODY_HIGH * s, cz + side * HOLD * s + BODY_HIGH * c
            ax.plot([y0, r[n + "_y"]], [z0, r[n + "_z"] - 0.062], color=VIOLET, lw=3)
            ax.plot(r[n + "_y"], r[n + "_z"] - 0.062, "s", color=VIOLET, ms=7)
        for wy in (-2.3, 2.3):
            ax.plot(cy + wy, 0.16, "o", color=INK, ms=9)
        ax.set_xlim(-3.0, 13.0)
        ax.set_ylim(0.0, 2.4)
        ax.set_xlabel("along the row, m")
        ax.set_ylabel("height, m")
        ax.legend(loc="upper right", fontsize=8, frameon=False)
        jy, jz = r["shoulder_y"], r["shoulder_z"]
        az.set_xlim(jy - 0.25, jy + 0.20)
        az.set_ylim(jz - 0.20, jz + 0.25)
        az.set_aspect("equal")
        az.set_xlabel("the joint, m")
        fig.suptitle(
            "%s   t = %.2f s from the hand-over (entry 5.60 s before)"
            % (PHASES.get(int(r["phase"]), ""), r["t"]),
            fontsize=11,
        )
        return []

    anim = FuncAnimation(fig, draw, frames=len(rows), blit=False)
    anim.save(out, writer=PillowWriter(fps=25), dpi=80)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
