#!/usr/bin/env python3
"""A lighter module station for line N (task 392): every figure on README.md.

    python3 -I docs/rover-cell-module-station/station.py                 # print every table
    python3 -I docs/rover-cell-module-station/station.py --check docs/rover-cell-module-station/README.md

Pure Python, no numpy. Reads line N's layout and plans (and line K's, for two one-module arms),
`models/arm.xml` (the KR 210's kinematics), `rover_cell/mass/rows.csv` and
`docs/rover-cell-skids/skid.py` (the pedestal and skid rule, run 381's allowables, pad 100 MN/m3).
Published figures are constants below with their URL; "ours" marks our own assumptions.
Nothing here changes a layout, plan, row or the arm catalogue.
"""
import argparse
import copy
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
N = "rover_cell_line_n"
PLANS_N = (N, N + "_m8")
K = "rover_cell_line_k"
PLANS_K = (K, K + "_m8")
G = 9.81

# --- the parts -----------------------------------------------------------------------------------
MOD = dict(kg=32.4, a=2.382, b=1.134, t=0.030)   # module (parts.md, bay_hardware.h; published)
MOD_Z = 0.315          # module centre from the flange, both grippers (layout boxes: cups' face 0.299 + 0.015)
PITCH = 1.144          # pair: frames at tool y +-0.572 (line N layout, tool `pair`)
P8020 = 3.60           # kg/m, 80/20 1530 aluminium profile, 2.42 lb/ft (rows.csv, rail magazine row)
P8020_URL = "https://www.zoro.com/8020-framing-extrusion-t-slotted-15-series-1530-48/i/G6662862"

# --- the arms (published unless marked) ----------------------------------------------------------
KUKA_KR210 = "https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf"
KUKA_PRIME = ("supportwop.com/IntegrationRobot/content/2-Robots/Charges_élevées(80-300kg)/KR_Quantec/"
              "KR_Quantec_prime/English_Manual_KR_QUANTEC_prime_en.pdf (run 382 / line L README)")
KUKA_QUANTEC = "https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-quantec"
KROSHU = "https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0)"
KR_C5 = "https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf"
FANUC_RR = "https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-2000iC(E)-09a.pdf"
FANUC_410 = "https://www.fanucamerica.com/products/robot/m-410ic-185"
YAS_GP = "https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf"
YRC1000 = "https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 (70 kg max)"
ROSI_MOTOMAN = "https://github.com/ros-industrial/motoman (motoman_gp110_support, motoman_gp180_support)"
ABB_5720 = "https://carolinamotioncontrols.com/content/abb-robotics/IRB-5720/ABB-IRB-5720-Datasheet.pdf"
ABB_V250 = "https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf"
KAW_BX = "https://kawasakirobotics.com/uploads/sites/2/2022/01/BX200L-C_F-E.pdf"
KAW_F0X = "https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf"
KHI_ROS = "https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only)"
ST_TX2 = "https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-200-datasheet-EN.pdf"
COMAU = "https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf"

ARMS = []


def arm(**k):
    k.setdefault("j6", None)
    k.setdefault("j45", None)
    k.setdefault("rated_j", None)
    k.setdefault("shoulder", (0.33, 0.645))   # ours unless the arm's model gives it: the KR 210's
    ARMS.append(k)
    return k


KR210 = arm(key="kr210", maker="KUKA", name="KR 210 R2700-2 (today)", mass=1077.0, payload=210.0,
            reach=2.701, v=(120, 115, 112, 179, 172, 220), rated_j=105.0,
            limits="rated load inertia 105 kg m2 about the load's centre (KR 210 R2700 prime spec)",
            ctrl="KR C5 in a dualcab", ctrl_kg=92.0, cable=40.0, foot=0.754, plate=0.040,
            route="in the catalogue: kroshu URDF + $robcor.dat (physics.md)", adopt=True,
            url=KUKA_KR210 + " ; " + KUKA_PRIME + " ; KR C5: " + KR_C5, cls="a",
            note="controller 92 kg = dualcab 70 + controller 22 (rows.csv, derived, an upper bound)")
arm(key="kr120", maker="KUKA", name="KR 120 R2700-2 (KR QUANTEC-2, same frame)", mass=1068.9, payload=120.0,
    reach=2.701, v=(136, 130, 120, 292, 258, 284), limits="payload 120 kg < the pair; same castings as the KR 210",
    ctrl="KR C5 in a dualcab", ctrl_kg=92.0, cable=40.0, route="kroshu URDF (kr120_r2700_2)", adopt=False,
    url=KUKA_QUANTEC + " ; mass = sum of link masses in " + KROSHU, cls="a",
    note="mass is the URDF's link sum (the KR 210's sums to 1,077.4); speeds ours (not read)")
KR70 = arm(key="kr70", maker="KUKA", name="KR 70 R2100 (KR IONTEC)", mass=536.0, payload=70.0, reach=2.101,
           v=(180, 158, 160, 230, 230, 320), limits="rated 70 kg; load inertia not on the data sheet; "
           "URDF efforts A5 583, A6 339 N m", ctrl="KR C5", ctrl_kg=22.0, cable=25.0, foot=0.60, plate=0.030,
           shoulder=(0.175, 0.575), effort=(5528.9, 4629.9, 1783.3, 645.5, 583.0, 339.2),
           route="published: kroshu URDF kr70_r2100 with link masses, inertias and joint efforts (Apache-2.0)",
           adopt=True, url="https://robodk.com/robot/KUKA/KR-70-R2100 (536 kg, third-party; run 326 the same); KR C5 22 kg: " + KR_C5 + " ; " + KROSHU + " kuka_iontec_support (links sum 529.8 kg; "
           "velocities 180/158/160/230/230/320 deg/s)", cls="c")
arm(key="r2000_210f", maker="FANUC", name="R-2000iC/210F", mass=1090.0, payload=210.0, reach=2.655,
    v=(120, 105, 110, 140, 140, 220), j6=82.0, j45=147.0, limits="J4/J5 1,360 N m / 147 kg m2, J6 735 N m / 82 kg m2",
    ctrl="R-30iB Plus", ctrl_kg=None, cable=40.0, route="none found: no maker URDF with inertias, no motor torques",
    adopt=False, url=FANUC_RR, cls="a")
arm(key="r2000_165f", maker="FANUC", name="R-2000iC/165F", mass=1090.0, payload=165.0, reach=2.655,
    v=(130, 115, 125, 180, 180, 260), j6=46.0, j45=89.0, limits="J4/J5 940 N m / 89 kg m2, J6 490 N m / 46 kg m2",
    ctrl="R-30iB Plus", ctrl_kg=None, cable=40.0, route="none found", adopt=False, url=FANUC_RR, cls="a")
arm(key="m410", maker="FANUC", name="M-410iC/185 (4-axis palletiser)", mass=1330.0, payload=185.0, reach=3.143,
    v=None, limits="4 axes: cannot tilt a module from the pallet's edge to flat", ctrl="R-30iB Plus", ctrl_kg=None,
    cable=40.0, route="none found", adopt=False, url=FANUC_410, cls="a", note="1,330 kg without its pedestal")
arm(key="gp180", maker="Yaskawa", name="GP180", mass=1020.0, payload=180.0, reach=2.702,
    v=(125, 115, 125, 182, 175, 265), j6=46.3, j45=90.0, limits="R 1,000 N m / 90 kg m2, T 618 N m / 46.3 kg m2",
    ctrl="YRC1000", ctrl_kg=70.0, cable=40.0, route="ROS-I URDF (kinematics only), no motor torques", adopt=False,
    url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN, cls="a")
GP110 = arm(key="gp110", maker="Yaskawa", name="GP110", mass=660.0, payload=110.0, reach=2.236,
            v=(140, 110, 130, 175, 175, 255), j6=33.7, j45=60.0, limits="R/B 721 N m / 60 kg m2, T 294 N m / 33.7 kg m2",
            ctrl="YRC1000", ctrl_kg=70.0, cable=40.0, foot=0.60, plate=0.030,
            route="ROS-I URDF (kinematics only), no motor torques", adopt=False,
            url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN, cls="c")
arm(key="gp88", maker="Yaskawa", name="GP88", mass=630.0, payload=88.0, reach=2.236, v=(170, 140, 160, 230, 230, 350),
    j6=11.0, j45=30.0, limits="R/B 408 N m / 30 kg m2, T 206 N m / 11 kg m2", ctrl="YRC1000", ctrl_kg=70.0, cable=40.0,
    route="none found", adopt=False, url=YAS_GP + " ; " + YRC1000, cls="c")
arm(key="irb5720", maker="ABB", name="IRB 5720-180/2.6", mass=990.0, payload=180.0, reach=2.6,
    v=(110, 90, 110, 200, 150, 210), limits="wrist torque 980 N m at 300 mm; load inertia not on the data sheet",
    ctrl="OmniCore V250XT", ctrl_kg=80.0, cable=40.0, foot=0.754, plate=0.040, route="none found", adopt=False,
    url=ABB_5720 + " ; " + ABB_V250, cls="a")
arm(key="irb5720_155", maker="ABB", name="IRB 5720-155/2.6 LID", mass=1050.0, payload=155.0, reach=2.6,
    v=(110, 90, 110, 250, 200, 250), limits="wrist torque 994 N m; load inertia not on the data sheet",
    ctrl="OmniCore V250XT", ctrl_kg=80.0, cable=40.0, route="none found", adopt=False, url=ABB_5720, cls="a")
BX = arm(key="bx200l", maker="Kawasaki", name="BX200L", mass=890.0, payload=200.0, reach=2.597,
         v=(105, 90, 100, 120, 120, 200), j6=154.9, j45=199.8,
         limits="JT4/JT5 1,334 N m / 199.8 kg m2, JT6 588 N m / 154.9 kg m2", ctrl="F02", ctrl_kg=25.0, cable=40.0,
         foot=0.754, plate=0.040, route="none: khi_robot has no BX model; Kawasaki publishes no motor torques",
         adopt=True, url=KAW_BX + " ; " + KAW_F0X + " ; " + KHI_ROS, cls="a",
         note="890 kg without options; F02 25 kg read from the F0x sheet's column (ours)")
arm(key="tx2_200", maker="Stäubli", name="TX2-200", mass=980.0, payload=170.0, reach=2.209,
    v=(160, 160, 165, 260, 360, 450), j6=20.0, j45=50.0, limits="inertia A5 50, A6 20 kg m2", ctrl="CS9",
    ctrl_kg=None, cable=40.0, route="none found", adopt=False, url=ST_TX2, cls="a")
arm(key="nj130", maker="Comau", name="NJ-130-2.0", mass=740.0, payload=130.0, reach=2.05,
    v=(155, 105, 150, 200, 190, 230), limits="A4/A5 638 N m, A6 314 N m; inertia not in the catalogue",
    ctrl="C5G", ctrl_kg=None, cable=40.0, route="none found", adopt=False, url=COMAU, cls="b")
arm(key="pal180", maker="Comau", name="PAL-180-3.1 (4-axis palletiser)", mass=1213.0, payload=180.0, reach=3.1,
    v=None, limits="4 axes", ctrl="C5G", ctrl_kg=None, cable=40.0, route="none found", adopt=False, url=COMAU, cls="a")
arm(key="nj220", maker="Comau", name="NJ-220-2.7", mass=1220.0, payload=220.0, reach=2.701,
    v=(100, 90, 110, 130, 130, 195), limits="A4/A5 1,230 N m, A6 712 N m; inertia not in the catalogue", ctrl="C5G",
    ctrl_kg=None, cable=40.0, route="none found", adopt=False, url=COMAU, cls="a")

TODAY = dict(arm=1077.0, ped=645.0, ctrl=92.0, pendant=1.1, cable=40.0, grip=90.0)   # rows.csv, line N


# --- loads ------------------------------------------------------------------------------------------
def box_inertia(m, size, pos):
    a, b, c = size
    x, y, z = pos
    return m, (x, y, z), (m * (b * b + c * c) / 12, m * (a * a + c * c) / 12, m * (a * a + b * b) / 12)


def load(tool_boxes, tool_kg, mods):
    """Mass, Lz and Ix, Iy, Iz about the load's centre (and about the flange's axes) of a gripper of
    uniform density over its boxes holding modules at the given tool positions (line L's method)."""
    vol = sum(b["size"][0] * b["size"][1] * b["size"][2] for b in tool_boxes)
    parts = [box_inertia(tool_kg * b["size"][0] * b["size"][1] * b["size"][2] / vol, b["size"], b["pos"])
             for b in tool_boxes]
    parts += [box_inertia(MOD["kg"], (MOD["a"], MOD["b"], MOD["t"]), p) for p in mods]
    m = sum(p[0] for p in parts)
    c = [sum(p[0] * p[1][i] for p in parts) / m for i in range(3)]
    ic = [0.0, 0.0, 0.0]
    for pm, (x, y, z), (ix, iy, iz) in parts:
        dx, dy, dz = x - c[0], y - c[1], z - c[2]
        ic[0] += ix + pm * (dy * dy + dz * dz)
        ic[1] += iy + pm * (dx * dx + dz * dz)
        ic[2] += iz + pm * (dx * dx + dy * dy)
    return dict(kg=m, lz=c[2], i=ic, iflange=(ic[0] + m * c[2] ** 2, ic[1] + m * c[2] ** 2, ic[2]))


def pair_boxes(lay):
    t = next(a for a in lay["arms"] if a["name"] == "module_arm")["tools"][0]
    return t["boxes"], t["mass_kg"]


def single_boxes():
    lay = json.load(open(os.path.join(REPO, "rover_cell", "layouts", K + ".json")))
    t = next(a for a in lay["arms"] if a["name"] == "module_arm_a")["tools"][0]
    return t["boxes"], t["mass_kg"]


def light_pair():
    """A lighter two-module gripper (derived): two frames of 80/20 1530 (1.2 x 0.6 m with two
    cross bars: 4.8 m each), cups and manifold 2.0 kg a frame (ours), a twin-1530 beam 1.444 m, a
    40 mm spreading slide 4.0 kg (ours) and an ISO 9409 adapter and standoff 5.0 kg (ours)."""
    items = [("frames, 2 x 4.8 m of 80/20 1530 at %.2f kg/m" % P8020, 2 * 4.8 * P8020, "derived"),
             ("cups, hoses, manifold, 2 frames", 2 * 2.0, "ours"),
             ("beam, 2 x 1.444 m of 80/20 1530", 2 * 1.444 * P8020, "derived"),
             ("spreading slide, 40 mm", 4.0, "ours"),
             ("flange adapter and standoff", 5.0, "ours")]
    return items, sum(i[1] for i in items)


def light_single():
    items = [("frame, 4.8 m of 80/20 1530", 4.8 * P8020, "derived"), ("cups, hoses, manifold", 2.0, "ours"),
             ("flange adapter and standoff", 3.0, "ours")]
    return items, sum(i[1] for i in items)


def check_arm(a, ld, d6=0.20):
    """Shares of each published limit the load uses; the largest names what binds. FANUC, Yaskawa,
    Kawasaki, Stäubli: inertia about A6 (the flange axis) and about A5, d6 behind the flange (ours:
    0.20 m); KUKA: rated inertia about the load's centre (largest axis). None = not published."""
    out = {"payload": ld["kg"] / a["payload"]}
    if a["j6"]:
        out["A6 inertia"] = ld["iflange"][2] / a["j6"]
    if a["j45"]:
        i5 = max(ld["i"][0], ld["i"][1]) + ld["kg"] * (ld["lz"] + d6) ** 2
        out["A5 inertia"] = i5 / a["j45"]
    if a["rated_j"]:
        out["rated inertia"] = max(ld["i"]) / a["rated_j"]
    k = max(out, key=out.get)
    return k, out[k], out


# --- kinematics: the KR 210 (models/arm.xml) ------------------------------------------------------
def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mv(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _aa(ax, ang):
    x, y, z = ax
    c, s = math.cos(ang), math.sin(ang)
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
            [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


_CHAIN = []


def chain():
    if not _CHAIN:
        xml = open(os.path.join(REPO, "models", "arm.xml")).read()
        for n in ["arm_link_%d" % i for i in range(1, 7)] + ["arm_flange"]:
            attrs = re.search(r'<body name="%s"([^>]*)>' % n, xml).group(1)
            pos = [float(v) for v in re.search(r'pos="([^"]*)"', attrs).group(1).split()] if "pos=" in attrs else [0.0] * 3
            rot = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
            if "axisangle" in attrs:
                v = [float(t) for t in re.search(r'axisangle="([^"]*)"', attrs).group(1).split()]
                rot = _aa(v[:3], v[3])
            _CHAIN.append((pos, rot))
    return _CHAIN


def fk(q):
    """Flange and wrist centre (A5's origin) relative to the base, base frame, for KUKA angles."""
    p, r, pts = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], []
    for i, (pos, rot) in enumerate(chain()):
        d = _mv(r, pos)
        p = [p[k] + d[k] for k in range(3)]
        r = _mm(r, rot)
        if i < 6:
            r = _mm(r, _aa([0, 0, 1], q[i]))
        pts.append(p)
    return pts[-1], pts[4]


def plans(names):
    return {p: json.load(open(os.path.join(REPO, "rover_cell", "plans", p + ".json"))) for p in names}


def work_points(pl, arm_names, lay):
    """The wrist centres of every take and set (approach end, work, retreat start) per arm, in the
    world: (world point, arm's base)."""
    bases = {a["name"]: (a["base_pos"], math.radians(a["base_rpy_deg"][2])) for a in lay["arms"]}
    out = {"take": [], "set": []}
    for plan in pl.values():
        for a in plan["arms"]:
            if a["name"] not in arm_names:
                continue
            (bx, by, bz), yaw = bases[a["name"]]
            kind = None
            for s in a["segments"]:
                if s["kind"] == "move":
                    to = s["to"]
                    kind = "take" if to.startswith("module_take") else "set" if to.startswith("module_set") else None
                if kind and s["kind"] in ("approach", "work", "retreat") and s.get("path"):
                    for q in (s["path"][0], s["path"][-1]):
                        _, w = fk(q[:6])
                        c, sn = math.cos(yaw), math.sin(yaw)
                        out[kind].append(((bx + c * w[0] - sn * w[1], by + sn * w[0] + c * w[1], bz + w[2]), (bx, by, bz)))
    return out


def rel(p, base, dx=0.0, dz=0.0):
    """p relative to the base moved dx toward the tube (x = 0) and dz up."""
    sgn = 1.0 if base[0] < 0 else -1.0
    return (p[0] - base[0] - sgn * dx, p[1] - base[1], p[2] - base[2] - dz)


def base_needed(a, wp):
    """The least move toward the tube, then the least height change, that brings every take and
    set under REACH_MAX (2.5 cm steps), or None within 1.0 m / +-0.6 m."""
    for i in range(41):
        dx = 0.025 * i
        for j in sorted(range(-24, 25), key=abs):
            dz = 0.025 * j
            if all(reach_use(a, rel(p, b, dx, dz)) <= REACH_MAX for k in ("take", "set") for p, b in wp[k]):
                return dx, dz
    return None


def reach_use(a, w):
    """Wrist centre's distance from the shoulder over the stretched arm (published reach less the
    shoulder's offset; KR 210 and KR 70 from their models, others the KR 210's offsets, ours)."""
    sx, sz = a["shoulder"]
    r = math.hypot(w[0], w[1]) - sx
    return math.hypot(r, w[2] - sz) / (a["reach"] - sx)


REACH_MAX = 0.95   # of the stretched arm, room off the elbow's singularity (ours, run 390's)


# --- seconds ------------------------------------------------------------------------------------------
def segments(pl, arm_names):
    out = []
    for pname, plan in pl.items():
        for a in plan["arms"]:
            if a["name"] in arm_names:
                for s in a["segments"]:
                    out.append((pname, a["name"], s))
    return out


def bound(path, v):
    t = 0.0
    for q0, q1 in zip(path, path[1:]):
        t += max(abs(q1[j] - q0[j]) / math.radians(v[j]) for j in range(6))
    return t


def stop_figures(pl, arm_names):
    """Busy (non-wait, non-hold) seconds a stop, hold seconds, stops and modules over the plans."""
    stops = sum(1 for _, _, s in segments(pl, arm_names) if s["kind"] == "move" and s["to"].startswith("module_set"))
    busy = hold = 0.0
    for _, _, s in segments(pl, arm_names):
        d = s["t1"] - s["t0"]
        if s["kind"] == "wait":
            continue
        if s["kind"] == "hold":
            hold += d
        else:
            busy += d
    modules = 0
    for plan in pl.values():
        lay = json.load(open(os.path.join(REPO, "rover_cell", "layouts", plan["layout"] + ".json")))
        modules += plan["bays"] * lay.get("bay_modules", 9)
    return dict(stops=stops, busy=busy, hold=hold, modules=modules)


def speed_seconds(pl, arm_names, a):
    """Added module-arm seconds over the plans, two ways: speed-scaled (each move's planned time x
    the candidate's speed bound over the KR 210's: as torque-bound as the KR 210) and speed floor
    (only where the candidate's speed bound exceeds the planned time)."""
    scaled = floor = planned = bk = bc = 0.0
    n = 0
    for _, _, s in segments(pl, arm_names):
        if s["kind"] not in ("move", "approach", "retreat") or not s.get("path") or len(s["path"]) < 2:
            continue
        path = [q[:6] for q in s["path"]]
        t = s["t1"] - s["t0"]
        b0, b1 = bound(path, KR210["v"]), bound(path, a["v"])
        planned += t
        bk += b0
        bc += b1
        n += 1
        if b0 > 1e-9:
            scaled += t * (b1 / b0 - 1.0)
        floor += max(0.0, b1 - t)
    return dict(planned=planned, scaled=scaled, floor=floor, moves=n, bound_kr210=bk, bound=bc)


# --- kilograms: skid.py's rule ------------------------------------------------------------------------------
def skid_module():
    spec = importlib.util.spec_from_file_location("skid", os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def station_rows(a, n_arms, grip_kg):
    """The module station's own rows (the scorecard's form), kg: arm, controller, pendant, cables, gripper."""
    return dict(arm=n_arms * a["mass"], ctrl=n_arms * a["ctrl_kg"], pendant=n_arms * 1.1,
                cable=n_arms * a["cable"], grip=grip_kg)


def skids(sk, lay, delta, model_arms, dm_scale=1.0):
    """Skids a and b and their pedestals by skid.py (381's allowables from M's plans, pad 100), with
    the module arms replaced by model_arms [(name, rack, base, arm)] and the rows changed by delta
    {rack: kg}. dm_scale scales the KR 210's planned moment change for the new arm."""
    lay = copy.deepcopy(lay)
    for c in sk.CLASSES:
        if c["key"] == "module":
            c.pop("dm", None)
            c["model"] = "kr210_r2700_2"
    sk.adopt_381("rover_cell_line_m")   # N has no wrench data; its rows are M's (manager, turn 444)
    module = next(c for c in sk.CLASSES if c["key"] == "module")
    module["dm"] = module["dm"] * dm_scale
    if model_arms is not None:
        lay["arms"] = [x for x in lay["arms"] if not x["name"].startswith("module_arm")]
        for name, rack, base, a in model_arms:
            key = "cand_" + a["key"]
            sk.ARMS[key] = dict(mass=a["mass"], payload=a["payload"], reach=a["reach"], foot=a["foot"], plate=a["plate"])
            lay["arms"].append(dict(name=name, rack=rack, model=key, base_pos=list(base), base_rpy_deg=[0, 0, 0]))
    old = sk.rows_load
    sk.rows_load = lambda name, rack: old(name, rack) + delta.get(rack, 0.0)
    sk._PEDS.clear()
    try:
        out = {r: sk.best_design(lay, N, r) for r in ("a", "b")}
    finally:
        sk.rows_load = old
    return out


def dm_ratio(sk, a, payload_kg):
    """Our lower bound on the new arm's moment change: the KR 210's, scaled by the static moment
    (arm at a quarter reach + the load at reach, 321's lever rule) of each with today's load."""
    return sk.static_moment(a["mass"], payload_kg, a["reach"]) / sk.static_moment(1077.0, 154.8, 2.701)


# --- (d) a purpose-built portal, bounded on paper ---------------------------------------------------------
STEEL = 7850.0


def rhs(b, h, t):
    return STEEL * (2 * (b + h) * t - 4 * t * t)


def portal():
    """A travelling portal over the rover lane (ours throughout unless marked): a beam across the lane
    from over the pallets (x -4.6) to past the tube (x +1.0), two telescoping legs on runways on
    skids a and b travelling along y (pallets 0 and 1 and the set 2.5-3.0 m apart), a carriage with
    a telescoping Z, a tilt (B, the module from on-edge to flat) and a turn (C)."""
    items = [
        ("beam, RHS 250x150x8, 5.6 m", 5.6 * rhs(0.25, 0.15, 0.008), "derived"),
        ("legs, 2 x (RHS 200x200x8 2.4 m + RHS 180x180x8 2.4 m), telescoping", 2 * 2.4 * (rhs(0.2, 0.2, 0.008) + rhs(0.18, 0.18, 0.008)), "derived"),
        ("runways on skids a and b, 2 x 4.0 m at 25 kg/m", 2 * 4.0 * 25.0, "ours"),
        ("leg trucks with y drives, 2 x 80 kg", 160.0, "ours"),
        ("x carriage and telescoping Z, 1.8 m stroke", 180.0, "ours"),
        ("tilt (B) and turn (C) heads, 2 x 40 kg", 80.0, "ours"),
        ("servo drive cabinet, 6 axes (as today's KR C5 dualcab)", 92.0, "ours"),
        ("energy chains and cables", 60.0, "ours"),
        ("leg erection screw jacks, 2 x 30 kg", 60.0, "ours"),
    ]
    steel = sum(i[1] for i in items[:2])
    items.append(("stiffeners, plates, welds (5 % of the steel, skid.py's rule)", 0.05 * steel, "ours"))
    _, g = light_pair()
    items.append(("light two-module gripper (R1 b)", g, "derived"))
    # beam: the moving 300 kg (pair 123 kg + carriage, Z, heads) at mid-span and at the overhang
    b, h, t = 0.15, 0.25, 0.008
    i_beam = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12.0
    p = 300.0 * G
    span, over = 4.2, 1.4
    mid = p * span ** 3 / (48 * 200e9 * i_beam)
    tip = p * over ** 2 * (span + over) / (3 * 200e9 * i_beam)
    return items, sum(i[1] for i in items), dict(mid_mm=mid * 1e3, tip_mm=tip * 1e3)


TRAILER_DECK = 37 * 0.0254    # Landoll 440 loaded deck height (cell-mass-and-transport.md, published)
SKID_DECK = 0.37              # the skid's deck above its underside (325, derived)
ROAD = 4.115                  # 13 ft 6 in


# --- report -----------------------------------------------------------------------------------------------
def f(x, n=1):
    return ("%%.%df" % n) % x


def tables():
    out = []
    lay_n = json.load(open(os.path.join(REPO, "rover_cell", "layouts", N + ".json")))
    boxes, gkg = pair_boxes(lay_n)
    sboxes, skg = single_boxes()
    half = PITCH / 2
    pair = load(boxes, gkg, [(0, -half, MOD_Z), (0, half, MOD_Z)])
    lp_items, lp_kg = light_pair()
    pair_l = load(boxes, lp_kg, [(0, -half, MOD_Z), (0, half, MOD_Z)])
    one = load(sboxes, skg, [(0, 0, MOD_Z)])
    ls_items, ls_kg = light_single()
    one_l = load(sboxes, ls_kg, [(0, 0, MOD_Z)])
    mods = load(boxes, 1e-9, [(0, -half, MOD_Z), (0, half, MOD_Z)])

    out.append("<!-- loads -->")
    out.append("| Load | kg | Lz m | Ix, Iy, Iz about its centre, kg m2 | Iz about the flange axis |")
    out.append("|---|---|---|---|---|")
    for name, ld in (("pair, today's 90 kg gripper (line N)", pair), ("pair, light gripper %.1f kg (R1 b)" % lp_kg, pair_l),
                     ("two modules alone", mods), ("one module, K's 36 kg gripper", one),
                     ("one module, light gripper %.1f kg" % ls_kg, one_l)):
        out.append("| %s | %s | %s | %s | %s |" % (name, f(ld["kg"]), f(ld["lz"], 3), ", ".join(f(v) for v in ld["i"]), f(ld["iflange"][2])))
    out.append("")
    out.append("<!-- grippers -->")
    out.append("| Light gripper part | kg | basis |")
    out.append("|---|---|---|")
    for nm, kg, b in lp_items:
        out.append("| pair: %s | %s | %s |" % (nm, f(kg), b))
    for nm, kg, b in ls_items:
        out.append("| one module: %s | %s | %s |" % (nm, f(kg), b))
    out.append("")

    # R1 (a)-(c): every arm against the load it would carry
    out.append("<!-- r1 -->")
    out.append("| Maker | Arm | Arm kg | Payload kg | Reach m | Speeds A1-A6 deg/s | Wrist limits as published | Controller, kg | Load it would carry | Binds: share | URDF / motor torques | Source |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        ld, what = (pair, "pair, 90 kg gripper") if a["cls"] == "a" else (pair_l, "pair, light gripper") if a["cls"] == "b" else (one, "one module, 36 kg gripper")
        k, v, allv = check_arm(a, ld)
        if a["cls"] == "a" and v > 1.0:
            k2, v2, _ = check_arm(a, pair_l)
            bind = "%s %.2f (light gripper: %s %.2f)" % (k, v, k2, v2)
        else:
            bind = "%s %.2f" % (k, v)
        spd = "/".join(str(x) for x in a["v"]) if a["v"] else "not read"
        ck = "%s, %s" % (a["ctrl"], f(a["ctrl_kg"]) if a["ctrl_kg"] else "not read")
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            a["maker"], a["name"], f(a["mass"]), f(a["payload"]), f(a["reach"], 3), spd, a["limits"], ck, what, bind,
            a["route"], a["url"] + ("; " + a["note"] if a.get("note") else "")))
    out.append("")

    # R2 reach: N's module arm, K's two module arms
    pl_n = plans(PLANS_N)
    lay_k = json.load(open(os.path.join(REPO, "rover_cell", "layouts", K + ".json")))
    pl_k = plans(PLANS_K)
    wp_n = work_points(pl_n, {"module_arm"}, lay_n)
    wp_k = work_points(pl_k, {"module_arm_a", "module_arm_b"}, lay_k)
    out.append("<!-- reach -->")
    out.append("| Station (plans) | Farthest take: wrist radius, height from the base m | Farthest set | Arm | Reach use take / set (limit %.2f) | Base needed: toward the tube, height change m |" % REACH_MAX)
    out.append("|---|---|---|---|---|---|")
    reach = {}
    for st, wp, arms_ in (("N: module_arm at (-2.30, -1.432, 1.20)", wp_n, [KR210, BX] + [a for a in ARMS if a["key"] in ("irb5720", "gp180")]),
                          ("K: module_arm_a/b at (-2.30, -2.004) / (2.30, -0.86), 1.20", wp_k, [KR210, KR70, GP110])):
        far = {}
        for kind in ("take", "set"):
            r = [rel(p, b) for p, b in wp[kind]]
            q = max(r, key=lambda v: math.hypot(v[0], v[1]))
            far[kind] = "%s, %s" % (f(math.hypot(q[0], q[1]), 3), f(q[2], 3))
        for a in arms_:
            use = [max(reach_use(a, rel(p, b)) for p, b in wp[kind]) for kind in ("take", "set")]
            need = base_needed(a, wp)
            reach[(st[0], a["key"])] = (use, need)
            nd = "today's" if need == (0.0, 0.0) else ("none within 1.0 m / ±0.6 m" if need is None else "+%.3f, %+.3f" % need)
            out.append("| %s | %s | %s | %s | %.2f / %.2f | %s |" % (st, far["take"], far["set"], a["name"], use[0], use[1], nd))
    out.append("")

    # R2 seconds
    fig_n = stop_figures(pl_n, {"module_arm"})
    fig_k = {nm: stop_figures(pl_k, {nm}) for nm in ("module_arm_a", "module_arm_b")}
    out.append("<!-- seconds -->")
    out.append("| Arm (plans) | Planned moves and legs, s | Speed bound KR 210 / arm, s | Speed-scaled added s | a stop | **a module, over the mix** | Speed floor added, s a module | Busy a stop after, s |")
    out.append("|---|---|---|---|---|---|---|---|")
    secs = {}
    for a in [KR210, BX] + [x for x in ARMS if x["key"] in ("irb5720", "gp180", "r2000_210f")]:
        sp = speed_seconds(pl_n, {"module_arm"}, a)
        per_mod = sp["scaled"] / fig_n["modules"]
        secs[a["key"]] = (per_mod, sp["floor"] / fig_n["modules"])
        out.append("| %s (N) | %s | %s / %s | %s | %s | **%s** | %s | %s |" % (
            a["name"], f(sp["planned"]), f(sp["bound_kr210"]), f(sp["bound"]), f(sp["scaled"], 2), f(sp["scaled"] / fig_n["stops"], 2),
            f(per_mod, 3), f(sp["floor"] / fig_n["modules"], 3), f((fig_n["busy"] + sp["scaled"]) / fig_n["stops"], 2)))
    for a in (KR210, KR70, GP110):
        worst = 0.0
        for nm in ("module_arm_a", "module_arm_b"):
            sp = speed_seconds(pl_k, {nm}, a)
            bz = (fig_k[nm]["busy"] + sp["scaled"]) / fig_k[nm]["stops"]
            worst = max(worst, bz)
            out.append("| %s (K, %s) | %s | %s / %s | %s | %s | — | %s | %s |" % (
                a["name"], nm, f(sp["planned"]), f(sp["bound_kr210"]), f(sp["bound"]), f(sp["scaled"], 2),
                f(sp["scaled"] / fig_k[nm]["stops"], 2), f(sp["floor"] / fig_k[nm]["modules"], 3), f(bz, 2)))
        secs[a["key"] + "_k"] = worst
    out.append("")
    lo, hi = [1e9] * 6, [-1e9] * 6
    for _, _, sg in segments(pl_n, {"module_arm"}):
        for q in sg.get("path") or []:
            for j in range(6):
                lo[j], hi[j] = min(lo[j], math.degrees(q[j])), max(hi[j], math.degrees(q[j]))
    out.append("<!-- ranges -->")
    out.append("Joint angles N's module arm uses (KUKA's zero), deg: " + ", ".join("A%d %.0f..%.0f (span %.0f)" % (j + 1, lo[j], hi[j], hi[j] - lo[j]) for j in range(6)) +
               ". BX200L ranges (Kawasaki's zero): JT1 ±160, JT2 +76/-60, JT3 +90/-75, JT4 ±210, JT5 ±125, JT6 ±210.")
    out.append("")
    out.append("<!-- stopfigs -->")
    out.append("N (both plans, 3 bays each): %d stops, %d modules; module arm busy %.2f s a stop on average (moves, legs, takes, sets "
               "and the hold for the tacks; waits excluded). K: module_arm_a %.2f / module_arm_b %.2f s a stop over %d / %d stops." % (
                   fig_n["stops"], fig_n["modules"], fig_n["busy"] / fig_n["stops"],
                   fig_k["module_arm_a"]["busy"] / fig_k["module_arm_a"]["stops"], fig_k["module_arm_b"]["busy"] / fig_k["module_arm_b"]["stops"],
                   fig_k["module_arm_a"]["stops"], fig_k["module_arm_b"]["stops"]))
    out.append("")

    # KR 70 static wrist torques with one module (kroshu efforts)
    out.append("<!-- kr70 -->")
    for nm, ld in (("K's 36 kg gripper", one), ("light gripper", one_l)):
        m5 = ld["kg"] * G * (ld["lz"] + 0.149 + 0.036)   # A5 to the flange 0.149 + 0.036 m (kroshu kr70_r2100)
        out.append("KR 70 R2100, one module + %s: %.1f kg = %.2f of 70; A5 static %.0f N m = %.2f of its 583 N m effort; "
                   "A6 %.1f kg m2 about the flange axis: %.0f rad/s2 at 339 N m." % (nm, ld["kg"], ld["kg"] / 70.0, m5, m5 / 583.0,
                                                                                    ld["iflange"][2], 339.2 / ld["iflange"][2]))
    out.append("")

    # R2 kilograms: everything skid.py sizes (both skids, every pedestal) and the station's rows
    sk = skid_module()
    base_n = skids(sk, lay_n, {}, None)

    def mod_peds(d):
        return sum(x["mount"]["ped"]["kg"] for r in ("a", "b") for x in d[r]["arms"] if x["name"].startswith("module_arm"))

    def whole(d):
        return sum(d[r]["total"] + d[r]["peds"] for r in ("a", "b"))

    today_mped = mod_peds(base_n)
    out.append("<!-- check -->")
    out.append("skid.py on line N today (M's wrench data): module_arm pedestal %.0f kg (rows.csv 645), skid a %.1f kg, skid b %.1f kg, "
               "all pedestals %.0f kg." % (today_mped, base_n["a"]["total"], base_n["b"]["total"], base_n["a"]["peds"] + base_n["b"]["peds"]))
    out.append("")
    rows_today = sum(TODAY[k] for k in ("arm", "ctrl", "pendant", "cable", "grip"))
    n_base = (-2.3, -1.432, 1.2)
    irb = next(x for x in ARMS if x["key"] == "irb5720")
    ka = next(x for x in lay_k["arms"] if x["name"] == "module_arm_a")["base_pos"]
    kb = next(x for x in lay_k["arms"] if x["name"] == "module_arm_b")["base_pos"]
    need70 = reach[("K", "kr70")][1] or (0.0, 0.0)
    ka70 = (ka[0] + need70[0], ka[1], ka[2] + need70[1])
    kb70 = (kb[0] - need70[0], kb[1], kb[2] + need70[1])
    cases = [  # label, arm, arms, gripper kg, load kg for dm's scale, [(name, rack, base, arm)], extra rows kg
        ("KR 210 + light pair gripper (b)", KR210, 1, lp_kg, pair_l["kg"], [("module_arm", "a", n_base, KR210)], 0.0),
        ("Kawasaki BX200L, today's gripper (a)", BX, 1, 90.0, pair["kg"], [("module_arm", "a", n_base, BX)], 0.0),
        ("Kawasaki BX200L + light pair gripper (a+b)", BX, 1, lp_kg, pair_l["kg"], [("module_arm", "a", n_base, BX)], 0.0),
        ("ABB IRB 5720-180/2.6, today's gripper (a)", irb, 1, 90.0, pair["kg"], [("module_arm", "a", n_base, irb)], 0.0),
        ("two KR 70 R2100 at K's bases (reach not met), light grippers (c)", KR70, 2, 2 * ls_kg, one_l["kg"],
         [("module_arm_a", "a", ka70, KR70), ("module_arm_b", "b", kb70, KR70)], 3.0),
        ("two KR 70 R2100 at K's bases (reach not met), K's 36 kg grippers (c)", KR70, 2, 72.0, one["kg"],
         [("module_arm_a", "a", ka70, KR70), ("module_arm_b", "b", kb70, KR70)], 3.0),
        ("two Yaskawa GP110 at K's bases, K's 36 kg grippers (c)", GP110, 2, 72.0, one["kg"],
         [("module_arm_a", "a", ka, GP110), ("module_arm_b", "b", kb, GP110)], 3.0),
    ]
    out.append("<!-- kg -->")
    out.append("| Station | Arms | Controllers + pendants | Cables | Gripper(s) | Station rows | Module pedestal(s), skid.py | Skids a + b and other pedestals, change | **Saved in transit, kg** |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    out.append("| line N today: KR 210 R2700-2, KR C5 dualcab, 90 kg pair gripper | %s | %s | %s | %s | %s | %s | 0.0 | **0.0** |" % (
        f(TODAY["arm"]), f(TODAY["ctrl"] + TODAY["pendant"]), f(TODAY["cable"]), f(TODAY["grip"]), f(rows_today), f(today_mped)))
    saved = {}
    for label, a, n_arms, grip, load_kg, model_arms, extra in cases:
        r = station_rows(a, n_arms, grip)
        rows = sum(r.values()) + extra   # extra: the second arm's camera and mount (rows' 3.0 kg)
        res = []
        for sc in (1.0, dm_ratio(sk, a, load_kg)):
            one_arm = a["mass"] + a["ctrl_kg"] + 1.1 + a["cable"]
            today_arm = TODAY["arm"] + TODAY["ctrl"] + TODAY["pendant"] + TODAY["cable"]
            delta = {"a": one_arm - today_arm,
                     "b": (grip - TODAY["grip"]) + ((one_arm + extra) if n_arms == 2 else 0.0)}
            d = skids(sk, lay_n, delta, model_arms, sc)
            mp = mod_peds(d)
            other = whole(d) - mp - (whole(base_n) - today_mped)
            res.append((mp, other, (rows_today + today_mped) - (rows + mp + other), sc))
        saved[label] = res
        out.append("| %s | %s | %s | %s | %s | %s | %s / %s | %s / %s | **%s / %s** |" % (
            label, f(r["arm"]), f(r["ctrl"] + r["pendant"]), f(r["cable"]), f(r["grip"]), f(rows),
            f(res[0][0]), f(res[1][0]), f(res[0][1]), f(res[1][1]), f(res[0][2]), f(res[1][2])))
    out.append("")
    out.append("<!-- dm -->")
    out.append("Each pair of figures: the arm's moment change from look to set as the KR 210's (5.07 kN m class, from M's plans: an upper "
               "bound) / scaled by its static moment (ours, a lower bound): " +
               "; ".join("%s x%.2f" % (lb.split(",")[0].split(" (")[0], v[1][3]) for lb, v in saved.items()) + ".")
    out.append("")
    today_station = rows_today + today_mped

    # (d)
    items, total, defl = portal()
    out.append("<!-- portal -->")
    out.append("| Portal part | kg | basis |")
    out.append("|---|---|---|")
    for nm, kg, b in items:
        out.append("| %s | %s | %s |" % (nm, f(kg), b))
    out.append("| **total** (range ±30 %%, ours: %s-%s) | **%s** | against today's station %s: saves %s (%s to %s) before skid changes |" % (
        f(0.7 * total, 0), f(1.3 * total, 0), f(total), f(today_station), f(today_station - total),
        f(today_station - 1.3 * total, 0), f(today_station - 0.7 * total, 0)))
    out.append("")
    stow_top = TRAILER_DECK + SKID_DECK + 2.4 + 0.25
    out.append("<!-- stow -->")
    out.append("Portal beam deflection under 300 kg: %.1f mm at mid-span (4.2 m), %.1f mm at the 1.4 m overhang over the pallets. "
               "Stowed: legs telescoped to 2.4 m, beam (0.25 m) laid along the 6.058 m skid on its legs' outer stage: top %.3f m on the trailer, "
               "%.3f m under %.3f m." % (defl["mid_mm"], defl["tip_mm"], stow_top, ROAD - stow_top, ROAD))
    out.append("")
    return out, dict(saved=saved, secs=secs, reach=reach, pair=pair, fig_n=fig_n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", help="README to compare every printed line against")
    args = ap.parse_args()
    lines, _ = tables()
    print("\n".join(lines))
    if args.check:
        text = open(args.check).read()
        missing = [ln for ln in lines if ln.strip() and ln not in text]
        for ln in missing:
            print("NOT IN README: " + ln[:160], file=sys.stderr)
        sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
