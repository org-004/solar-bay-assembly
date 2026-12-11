#!/usr/bin/env python3
"""R5 of task 520: can a finish rivet's capture push move a module its arm still holds?

The bound physics/grip_limit.h computes, by brute force: the least wet friction a held module's 16 SAXM 100
cups (4 x 4 at 0.297 x 0.112 m pitch, 412 N each, the layout's tool) need for an in-plane push P at a rivet
hole, over every rigid slip of the plate (translation: P / sum c; rotation about q: |M_q| / sum c |r - q|).
The need of a sum of loads is at most the sum of their needs (a maximum of linear forms over the same
slips), so the push adds at most this figure to the count's worst need on the held line.
Every cup's force is cut to (1 - peel) of 412 N, peel the worst on any cup over this count's 153 takes (0.3289; task 500 had 0.254 at 12 m/s),
the whole push is taken in the glass's plane (it is along the rivet, normal to the frame), and the hole
anywhere within +/-0.6 m across and +/-1.2 m along the cup grid's centre (the module is 2.278 x 1.134 m), and at
the holes themselves (+/-0.395 m from the module's middle along its rail, +/-0.567 m to its rails).

  python3 -I docs/rover-cell-strap-held/capture_push.py   (stdlib only)
"""
import itertools
import math

PUSH_N, PUSH_MAX_N = 12.5, 25.0     # published 12.5 N about 0-25 N (task 500's README)
CUP_N, PEEL = 412.0, 0.329
cups = [((i - 1.5) * 0.297, (j - 1.5) * 0.112) for i in range(4) for j in range(4)]
cap = [CUP_N * (1 - PEEL)] * len(cups)
total = sum(cap)


def need(fx, fy, px, py):
    best = math.hypot(fx, fy) / total
    for qx10, qy10 in itertools.product(range(-40, 41), range(-40, 41)):
        qx, qy = qx10 * 0.05, qy10 * 0.05
        m = (px - qx) * fy - (py - qy) * fx
        work = sum(c * math.hypot(x - qx, y - qy) for (x, y), c in zip(cups, cap))
        best = max(best, abs(m) / work)
    return best


worst = (0.0, None)
for px, py in itertools.product((-1.2, -0.8, -0.395, 0.0, 0.395, 0.8, 1.2), (-0.6, -0.3, 0.0, 0.3, 0.6)):
    for ang in range(0, 360, 15):
        fx, fy = PUSH_MAX_N * math.cos(math.radians(ang)), PUSH_MAX_N * math.sin(math.radians(ang))
        n = need(fx, fy, px, py)
        if n > worst[0]:
            worst = (n, (px, py, ang))
holes = (0.0, None)
for px, py in itertools.product((-0.395, 0.395, -0.567, 0.567), (-0.395, 0.395, -0.567, 0.567)):
    for ang in range(0, 360, 15):
        n = need(PUSH_MAX_N * math.cos(math.radians(ang)), PUSH_MAX_N * math.sin(math.radians(ang)), px, py)
        if n > holes[0]:
            holes = (n, (px, py, ang))
print("cups' sum %.0f N (16 x 412 x (1 - %.3f))" % (total, PEEL))
print("worst added need for %.1f N in plane: %.4f at hole (%.3f, %.3f) m, push at %d deg" % ((PUSH_MAX_N,) + (worst[0],) + worst[1]))
print("at the rivet holes (+/-0.395 m along the rail, +/-0.567 m to the rails, either way round): %.4f at (%.3f, %.3f), %d deg"
      % ((holes[0],) + holes[1]))
print("at %.1f N: %.4f" % (PUSH_N, worst[0] * PUSH_N / PUSH_MAX_N))
for base in (0.153, 0.170):
    print("count's worst need %.3f + %.4f = %.4f against wet glass 0.20: margin %.4f" % (base, worst[0], base + worst[0], 0.20 - base - worst[0]))
