"""Masts for the Hauler, 2026-12-10 (the owner chose the telescoping tower and kept the clamp from below). Concept drawings: nothing here is checked or simulated."""

import math
import os
import sys

import numpy as np

import kit
import concepts
from kit import W, Frame, Rx, Ry, Rz, Scene

MAST_Y = concepts.MAST_Y
TUBE_R = 0.062
MIN_TUBE = (
    0.975 if concepts.TYRE == "skid" else 0.912
)  # the lowest tube axis: the envelope's 0.912 on today's tyre
BASE = 0.30 if concepts.TYRE == "skid" else 0.24  # the mast's foot, inside the axle head
SEAT = 1.40 + 0.104 + TUBE_R


def head(sc, fr, tube_z, drop=0.0, jaws_open=False):
    """Side-shift slide and the clamp from below (the envelope's: a rest pad and two fingers that squeeze the
    tube's sides; nothing passes over the tube). Returns the height of the mast's top plate."""
    zc = tube_z - drop  # where the clamp would hold a tube's axis
    under = zc - TUBE_R - 0.012
    top = under - 0.085
    sc.box(fr, (0.34, 0.07, 0.026), (0, 0, top + 0.026), "frame")  # slide across
    for y in (-0.045, 0.045):
        sc.box(fr, (0.34, 0.014, 0.008), (0, y, top + 0.058), "bolt")
    sc.box(
        fr, (0.14, 0.15, 0.014), (0, 0, top + 0.078), "cradle"
    )  # the gripper's body, 0.30 m long
    sc.box(
        fr, (0.030, 0.14, 0.0035), (0, 0, zc - TUBE_R - 0.0035), "tyre"
    )  # rest pad under the tube
    sc.box(fr, (0.045, 0.035, 0.03), (0, -0.185, top + 0.070), "frame")  # its drive
    off = 0.030 if jaws_open else 0.0
    z0, z1 = top + 0.092, zc + 0.045
    for s in (-1, 1):
        x = s * (TUBE_R + 0.019 + off)
        sc.box(
            fr, (0.035, 0.15, 0.007), (s * (TUBE_R + 0.040 + off), 0, z0 + 0.007), "accent"
        )  # finger's foot
        sc.box(fr, (0.011, 0.15, (z1 - z0) / 2), (x, 0, (z0 + z1) / 2), "accent")  # finger
        for y in (-0.10, 0.10):  # ribs
            sc.box(
                fr,
                (0.022, 0.006, (z1 - z0) / 2 - 0.012),
                (x + s * 0.026, y, (z0 + z1) / 2 - 0.012),
                "accent",
            )
        for phi_deg in (-27, 27):  # V pads
            phi = math.radians(phi_deg)
            r = TUBE_R + 0.004
            qx, qz = r * math.cos(phi) + off, r * math.sin(phi)
            ang = phi if s > 0 else math.pi - phi
            sc.box(fr, (0.004, 0.14, 0.016), (s * qx, 0, zc + qz), "tyre", Ry(-ang))
    return top


def tower(n):
    def draw(sc, fr, hi, tube_z, drop=0.0, jaws_open=False):
        top = head(sc, fr, tube_z, drop, jaws_open)
        fixed_top = MIN_TUBE - TUBE_R - 0.097 - 0.004
        halves = [0.125, 0.105, 0.086, 0.068][:n] if n > 2 else [0.115, 0.09]
        tops = [fixed_top + (top - fixed_top) * k / (n - 1) for k in range(n)]
        for k, (hw, t) in enumerate(zip(halves, tops)):
            bot = BASE if k == 0 else max(BASE, tops[k - 1] - (fixed_top - BASE) + 0.02)
            if t - bot > 0.01:
                sc.box(fr, (hw, hw, (t - bot) / 2), (0, 0, (t + bot) / 2), "mast")
            sc.box(fr, (hw + 0.011, hw + 0.011, 0.016), (0, 0, t - 0.016), "frame")

    return draw


OPTIONS = {"tower4": tower(4)}


def scene(
    option, tube_z, bay=True, piles=None, drop=0.0, jaws_open=False, dx=0.0, steer=0.0, person=False
):
    sc = Scene()
    draw = OPTIONS[option]

    def mast_fn(s, hi, tz):
        for b in (-1, 1):
            draw(s, Frame(None, (0, b * MAST_Y, 0)), hi, tz, drop, jaws_open)

    sc.begin((dx, 0, 0))
    concepts.hauler(sc, tube_z, mast_fn=mast_fn, steer=steer)
    sc.end()
    sc.mat("mast2", (0.26, 0.27, 0.30), 0.5, 0.6)
    sc.mat("pad", (0.80, 0.62, 0.10), 0.2, 0.2)
    sc.mat("chain", (0.05, 0.05, 0.05), 0.3, 0.3)
    if bay:
        kit.bay(sc, W, tube_z)
    if piles:
        for y in (-3.95, 3.95):
            kit.pile(sc, Frame(None, (0, y, 0)), piles)
    if person:
        kit.person(sc, Frame(None, (1.55, -2.8, 0)))
    return sc


CLOSE = ((0.05, -2.25, 1.12), 4.4, 124.0, -5.0, (1200, 900), 30)
REL = ((0.05, -2.75, 1.30), 3.7, 109.0, -2.0, (1200, 800), 30)
SHOTS = {
    # the Hauler itself
    "hauler_hero": (dict(option="tower4", tube_z=1.62, piles=1.40), concepts.VIEWS["hero"]),
    "hauler_bare": (
        dict(option="tower4", tube_z=MIN_TUBE + 0.1, bay=False),
        concepts.VIEWS["bare"],
    ),
    "hauler_front": (dict(option="tower4", tube_z=1.25, person=True), concepts.VIEWS["front"]),
    # the mast raised with a bay and lowered without
    "tower4_up": (dict(option="tower4", tube_z=1.62, piles=1.40), CLOSE),
    "tower4_low": (dict(option="tower4", tube_z=MIN_TUBE, bay=False), CLOSE),
    "wheel": (
        dict(option="tower4", tube_z=MIN_TUBE + 0.1, bay=False),
        ((0.70, -2.30, 0.46), 2.9, 146.0, -5.0, (1200, 900), 30),
    ),
    # letting go
    "rel1": (dict(option="tower4", tube_z=SEAT + 0.18, piles=1.40), REL),
    "rel2": (dict(option="tower4", tube_z=SEAT, piles=1.40), REL),
    "rel3": (dict(option="tower4", tube_z=SEAT, piles=1.40, jaws_open=True), REL),
    "rel4": (
        dict(
            option="tower4", tube_z=SEAT, piles=1.40, jaws_open=True, drop=0.30, dx=0.50, steer=0.5
        ),
        REL,
    ),
}


def render(name):
    import mujoco
    from PIL import Image

    kw, (lookat, dist, az, el, (w, h), fovy) = SHOTS[name]
    xml = scene(**kw).xml(w * 2, h * 2, fovy)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    r = mujoco.Renderer(m, h * 2, w * 2)
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = lookat
    cam.distance, cam.azimuth, cam.elevation = dist, az, el
    r.update_scene(d, cam)
    Image.fromarray(r.render()).resize((w, h), Image.LANCZOS).save("out/%s.jpg" % name, quality=90)
    print("out/%s.jpg" % name, m.ngeom)


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    for n in sys.argv[1].split(",") if len(sys.argv) > 1 else SHOTS:
        render(n)
