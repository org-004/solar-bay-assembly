"""docs/img/bay_placement.gif: the baseline bay placement in a side view (run 119: with the latch; run 127: P2 to the neck's tip).

Input: the CSV that `placement_sweep --baseline --frames FILE` writes (the
bays' bodies, the joint's sites, the saddles and the portal in Y and Z every
40 ms of simulated time). Left: the whole row, the placed bay and the new bay
on its two cradles (squares), the piles' saddles, heights stretched. Right:
the joint, the bore's mouth over the neck, true scale. The portal's frame is
left out; the phase P1 to P9 and the time in the
title. Played at real time (25 frames a second).

    python3 placement_gif.py FRAMES.csv ../../docs/img/bay_placement.gif
"""
import csv
import sys

from common import plt, INK2, BLUE, ORANGE, VIOLET
from matplotlib.animation import FuncAnimation, PillowWriter

PHASES = {1: "P1 sense", 2: "P2 coarse", 3: "P3 settle", 4: "P4 verify", 5: "P5 fine",
          6: "P6 insert (force-controlled)", 7: "P7 lower and unload", 8: "P8 fasten",
          9: "P9 released"}
TUBE_R = 0.062


def read(path):
    with open(path) as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    return rows


def chain(r, names):
    return [r[n + "_y"] for n in names], [r[n + "_z"] for n in names]


def main(src, out):
    rows = read(src)
    placed = ["placed%d" % i for i in range(8)] + ["placed_end", "shoulder", "neck_tip"]
    new = ["end_face", "near3", "near2", "near1", "near0", "bay", "far0", "far1", "far2", "far3",
           "far_point"]
    fig, (ax, az) = plt.subplots(1, 2, figsize=(9.6, 4.0), gridspec_kw={"width_ratios": [2.2, 1]})
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.14, top=0.86, wspace=0.25)

    def draw(i):
        r = rows[i]
        for a in (ax, az):
            a.cla()
        for a in (ax, az):
            for s in ("saddle_a", "saddle_b"):
                y, z = r[s + "_y"], r[s + "_z"]
                a.plot([y - 0.12, y, y + 0.12], [z + 0.06, z - 0.09, z + 0.06], color=INK2, lw=2)
                a.plot([y, y], [z - 0.09, 0.0], color=INK2, lw=3)
            py, pz = chain(r, placed)
            a.plot(py, pz, color=BLUE, lw=3, solid_capstyle="butt", label="placed bay")
            ny, nz = chain(r, new)
            a.plot(ny, nz, color=ORANGE, lw=3, solid_capstyle="butt", label="new bay")
        # Cradles at hold_3 and hold_7 (the span's ends).
        for n in ("near0", "far0"):
            ax.plot(r[n + "_y"], r[n + "_z"], "s", color=VIOLET, ms=7)
        ax.set_xlim(-3.0, 13.0)
        ax.set_ylim(1.3, 2.2)
        ax.set_xlabel("along the row, m")
        ax.set_ylabel("height, m (stretched)")
        ax.legend(loc="upper left", ncol=2, fontsize=10)
        # The joint: the neck from shoulder to tip, the bore's walls from the face.
        sy, sz = r["shoulder_y"], r["shoulder_z"]
        ty, tz = r["neck_tip_y"], r["neck_tip_z"]
        for side in (-1, 1):
            az.plot([sy, ty], [sz + side * 0.0585, tz + side * 0.0585], color=BLUE, lw=2)
        ey, ez = r["end_face_y"], r["end_face_z"]
        ky, kz = r["near3_y"], r["near3_z"]
        dy, dz = ey - ky, ez - kz
        norm = (dy * dy + dz * dz) ** 0.5
        uy, uz = -dy / norm, -dz / norm  # into the bay
        for side in (-1, 1):
            az.plot([ey, ey + 0.16 * uy], [ez + side * TUBE_R, ez + 0.16 * uz + side * TUBE_R],
                    color=ORANGE, lw=2)
        az.plot([sy, sy], [sz - 0.08, sz + 0.08], color=BLUE, lw=3)
        az.set_xlim(sy - 0.05, sy + 0.35)
        az.set_ylim(sz - 0.2, sz + 0.2)
        az.set_aspect("equal")
        az.set_xlabel("the joint, m")
        fig.suptitle("Run 119 baseline, latch: %s   t = %.2f s" % (PHASES[int(r["phase"])], r["t"]),
                     fontsize=13)

    anim = FuncAnimation(fig, draw, frames=len(rows))
    anim.save(out, writer=PillowWriter(fps=25))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
