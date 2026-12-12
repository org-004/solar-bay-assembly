"""The Hauler: the rover's look (the owner, 2026-12-10). A drawing: nothing here is checked, planned or simulated."""

import math
import os
import sys

import numpy as np

import kit
from kit import W, Frame, Rx, Ry, Rz, Scene

TRACK, WB, MAST_Y, LOCK = 1.10, 4.60, 2.288, math.radians(35)
TYRE = os.environ.get("HAULER_TYRE", "today")

COMMON = {
    "tyre": ((0.075, 0.075, 0.08), 0.12, 0.15),
    "lug": ((0.055, 0.055, 0.06), 0.08, 0.1),
    "rimdark": ((0.05, 0.05, 0.055), 0.2, 0.3),
    "bolt": ((0.62, 0.63, 0.65), 0.7, 0.8),
    "steel": ((0.66, 0.68, 0.70), 0.6, 0.7),
    "rail": ((0.74, 0.75, 0.76), 0.5, 0.6),
    "alu": ((0.80, 0.81, 0.83), 0.6, 0.7),
    "glass": ((0.045, 0.07, 0.16), 0.9, 0.95),
    "cellline": ((0.55, 0.60, 0.70), 0.3, 0.3),
    "lens": ((0.02, 0.02, 0.03), 0.9, 0.9),
    "person": ((0.93, 0.47, 0.10), 0.1, 0.1),
    "persondark": ((0.15, 0.17, 0.22), 0.1, 0.1),
    "skin": ((0.80, 0.62, 0.50), 0.1, 0.1),
    "pile": ((0.60, 0.62, 0.64), 0.5, 0.6),
}


def palette(sc, body, body2, frame, mastc, accent, rim, hub, cradle=(0.13, 0.13, 0.15)):
    for k, (rgb, sp, sh) in COMMON.items():
        sc.mat(k, rgb, sp, sh)
    sc.mat("body", body, 0.45, 0.55)
    sc.mat("body2", body2, 0.4, 0.5)
    sc.mat("frame", frame, 0.35, 0.45)
    sc.mat("mast", mastc, 0.5, 0.6)
    sc.mat("accent", accent, 0.45, 0.55)
    sc.mat("rim", rim, 0.6, 0.7)
    sc.mat("hub", hub, 0.5, 0.6)
    sc.mat("cradle", cradle, 0.3, 0.4)
    sc.mat("lamp", (1.0, 0.98, 0.90), 0.2, 0.2, emission=0.9)
    sc.mat("beacon", (1.0, 0.62, 0.05), 0.6, 0.8, emission=0.55)


def reach(R, Wd):
    across = R * math.sin(LOCK) + Wd / 2 * math.cos(LOCK)
    return across, math.hypot(R, Wd / 2)


def octo(hw, z0, z1, ch):
    return [
        (-hw + ch, z0),
        (hw - ch, z0),
        (hw, z0 + ch),
        (hw, z1 - ch),
        (hw - ch, z1),
        (-hw + ch, z1),
        (-hw, z1 - ch),
        (-hw, z0 + ch),
    ]


def wheels4(sc, R, Wd, steer=0.0, skid=False, **kw):
    for a in (-1, 1):
        for b in (-1, 1):
            st = steer * b * 1.0
            fr = Frame(Rz(st), (a * TRACK / 2, b * WB / 2, R))
            if a < 0:
                fr = Frame(Rz(st) @ Rz(math.pi), (a * TRACK / 2, b * WB / 2, R))
            if skid:
                kit.wheel_skid(sc, fr, R, Wd, kw["rim_r"])
            else:
                kit.wheel(sc, fr, R, Wd, **kw)


def arms(sc, R, Wd, neck, z_lo, z_hi, y_spread=0.17, strut_to=None, strut_mat="accent", arm_r=0.02):
    """Double wishbones and a strut at each corner (schematic)."""
    xk = TRACK / 2 - 0.42 * Wd - 0.035
    for a in (-1, 1):
        for b in (-1, 1):
            y = b * WB / 2
            for z_in, z_out in ((z_lo, max(0.16, R - 0.13)), (z_hi, R + 0.11)):
                for dy in (-y_spread, y_spread):
                    sc.cap(W, arm_r, (a * neck, y + dy, z_in), (a * xk, y, z_out), "frame")
            sc.box(W, (0.03, 0.05, 0.16), (a * (xk + 0.005), y, R), "frame")
            top = strut_to if strut_to else (neck - 0.01, 0.0, z_hi + 0.2)
            kit.strut(
                sc,
                W,
                (a * (xk - 0.07), y + b * 0.0, max(0.2, R - 0.10)),
                (a * top[0], y + b * top[1], top[2]),
                strut_mat,
            )


def masts(sc, base_z, tube_z):
    for b in (-1, 1):
        kit.mast(sc, Frame(None, (0, b * MAST_Y, 0)), base_z, tube_z)


def hauler(sc, tube_z, mast_fn=None, steer=0.0):
    """The Hauler: a backbone with the batteries slung either side, open between pods and wheels. On today's tyre
    (the envelope's 180/90-16: 728 mm tall, 180 mm wide; the owner, 2026-12-10, "keep the same tire") unless
    HAULER_TYRE=skid, the 12-16.5 skid-steer tyre the trial of 2026-12-10 was drawn on (853 x 300 mm)."""
    # the film's construction yellow (viewer/rover_look.cc, kBody) on a black frame
    palette(
        sc,
        (0.95, 0.68, 0.12),
        (0.15, 0.155, 0.17),
        (0.09, 0.095, 0.105),
        (0.17, 0.18, 0.20),
        (0.52, 0.54, 0.57),
        (0.40, 0.41, 0.43),
        (0.95, 0.68, 0.12),
    )
    skid = TYRE == "skid"
    R, Wd, lo, hi, dy, rim_r = (
        (0.4265, 0.30, 0.2625, 0.7625, 0.0, 0.2095)
        if skid
        else (0.364, 0.18, 0.20, 0.70, -0.08, 0.2032)
    )
    ra, rl = reach(R, Wd)
    neck, mid = TRACK / 2 - ra - 0.03, WB / 2 - rl - 0.04
    sp = neck
    sc.mat("wheelpaint", (0.93, 0.69, 0.10), 0.35, 0.4)
    sc.mat("tyre", (0.085, 0.085, 0.09), 0.10, 0.12)
    sc.mat("lug", (0.125, 0.125, 0.13), 0.10, 0.12)
    END = 2.58 + dy  # the backbone ends inside the tyres: nothing reaches past WB/2 + R = 2.7265 m
    sc.prism(
        W, [(-END, octo(sp, lo + 0.13, hi, 0.05)), (END, octo(sp, lo + 0.13, hi, 0.05))], "body"
    )
    # saddle pods: batteries and electronics either side of the backbone
    for a in (-1, 1):
        x0, x1 = a * (sp + 0.035), a * 0.645
        xm, hwp = (x0 + x1) / 2, abs(x1 - x0) / 2
        v = []
        for hx, hy, z0, z1 in (
            (hwp, 1.02, lo + 0.06, hi - 0.13),
            (hwp - 0.05, 1.12, lo + 0.10, hi - 0.17),
            (hwp - 0.06, 0.98, lo, hi - 0.07),
        ):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for z in (z0, z1):
                        v.append((xm + sx * hx, sy * hy, z))
        sc.hull(W, v, "body")
        sc.box(W, (0.005, 0.80, 0.10), (x1 + a * 0.002, 0, (lo + hi) / 2 - 0.03), "body2")
        for y in (-0.6, -0.2, 0.2, 0.6):
            sc.box(W, (0.009, 0.014, 0.10), (x1 + a * 0.004, y, (lo + hi) / 2 - 0.03), "frame")
        for y in (-0.8, 0.0, 0.8):
            sc.cyl(
                W, 0.03, (a * (sp - 0.01), y, lo + 0.2875), (x0 + a * 0.02, y, lo + 0.2875), "frame"
            )
        # space-frame tubes from the pod's ends to the axle heads
        for b in (-1, 1):
            sc.cap(
                W,
                0.022,
                (a * 0.50, b * 1.10, hi - 0.16),
                (a * (sp - 0.01), b * (mid + 0.02), hi - 0.05),
                "frame",
            )
            sc.cap(
                W,
                0.022,
                (a * 0.50, b * 1.10, lo + 0.10),
                (a * (sp - 0.01), b * (mid + 0.02), lo + 0.20),
                "frame",
            )
            sc.cap(
                W,
                0.018,
                (a * 0.50, b * 1.10, lo + 0.10),
                (a * (sp - 0.01), b * (mid + 0.02), hi - 0.05),
                "frame",
            )
    sc.prism(
        W,
        [
            (
                -1.5,
                [
                    (-sp * 0.8, lo + 0.118),
                    (sp * 0.8, lo + 0.118),
                    (sp * 0.8, lo + 0.135),
                    (-sp * 0.8, lo + 0.135),
                ],
            ),
            (
                1.5,
                [
                    (-sp * 0.8, lo + 0.118),
                    (sp * 0.8, lo + 0.118),
                    (sp * 0.8, lo + 0.135),
                    (-sp * 0.8, lo + 0.135),
                ],
            ),
        ],
        "frame",
    )
    for b in (-1, 1):
        # axle heads: a deeper block under each mast, raked skid at the end
        sc.prism(
            W,
            [
                (b * (WB / 2 - 0.24), octo(sp + 0.012, lo + 0.03, hi + 0.012, 0.05)),
                (b * (WB / 2 + 0.24), octo(sp + 0.012, lo + 0.03, hi + 0.012, 0.05)),
            ],
            "body2",
        )
        # a blunt nose cap with the lights set into its face; no nudge bar (the owner, 2026-12-10)
        sc.prism(
            W,
            [
                (b * END, octo(sp, lo + 0.13, hi, 0.05)),
                (b * (2.68 + dy), octo(sp * 0.78, lo + 0.27, hi - 0.03, 0.03)),
            ],
            "body2",
        )
        sc.prism(
            W,
            [
                (
                    b * (2.46 + dy),
                    [(-sp, lo + 0.10), (sp, lo + 0.10), (sp, lo + 0.13), (-sp, lo + 0.13)],
                ),
                (
                    b * (2.685 + dy),
                    [
                        (-sp * 0.8, lo + 0.25),
                        (sp * 0.8, lo + 0.25),
                        (sp * 0.8, lo + 0.28),
                        (-sp * 0.8, lo + 0.28),
                    ],
                ),
            ],
            "frame",
        )
        kit.lightbar(sc, W, 0.095, (0, b * (2.692 + dy), lo + 0.3575), b)
        kit.sensor_head(sc, W, (0, b * (2.60 + dy), hi + 0.045), b)
        for a in (-1, 1):
            # lashing eyes stand on the axle heads, outboard of the masts
            kit.tie_eye(sc, W, (a * 0.095, b * (2.50 + dy), hi + 0.012 + 0.022), across=True)
    kit.beacon(sc, W, (0.0, MAST_Y - 0.36, hi + 0.012))
    if skid:
        wheels4(sc, R, Wd, steer=steer, skid=True, rim_r=rim_r)
    else:
        wheels4(sc, R, Wd, steer=steer, rim_r=rim_r, rim="wheelpaint", hubcap="wheelpaint")
    arms(sc, R, Wd, sp, lo + 0.12, hi - 0.12, strut_to=(sp, 0.0, hi), arm_r=0.024)
    (mast_fn or masts)(sc, hi, tube_z)
    return dict(length=5.45 if skid else 5.33)


VIEWS = {  # lookat, distance, azimuth, elevation, (w, h), fovy
    "hero": ((0.0, -1.45, 0.86), 8.3, 117.0, -5.0, (1600, 800), 24),
    "bare": ((0.0, -0.1, 0.36), 8.3, 128.0, -22.0, (1600, 800), 24),
    "front": ((0.25, 0.0, 0.92), 17.0, 90.0, -2.0, (640, 520), 11),
    "side": ((0.0, 0.0, 0.85), 26.0, 0.0, -3.0, (1800, 520), 12),
}
