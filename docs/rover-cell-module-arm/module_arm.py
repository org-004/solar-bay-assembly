#!/usr/bin/env python3
"""A smaller one-module arm for line K's module places (task 412): every figure on README.md.

    python3 -I docs/rover-cell-module-arm/module_arm.py                 # print every table
    python3 -I docs/rover-cell-module-arm/module_arm.py --check docs/rover-cell-module-arm/README.md

Pure Python, no numpy. Reads line K's layout and committed plans
(`rover_cell/layouts/rover_cell_line_k.json`, `rover_cell/plans/rover_cell_line_k{,_m8}.json`),
`models/arm.xml` (the KR 210's kinematics: the flange and tool axis of every take and set),
`rover_cell/mass/rows.csv`, `docs/rover-cell-skids/skid.py` (pedestal and skid rule, run 381's
allowables from K's own wrench data, pad 100 MN/m3) and
`docs/rover-cell-rivet-crosstalk/data/wrench_rover_cell_line_k*.csv.gz`.
Published figures are constants below with their URL; "ours" marks our own assumptions.
Helpers for loads, the KR 210's kinematics and skid.py are run 392's
(`docs/rover-cell-module-station/station.py` on `org/392-find-a-lighter-way-to-set`, 1fdb78c).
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
K = "rover_cell_line_k"
PLANS_K = (K, K + "_m8")
G = 9.81
MOD = dict(kg=32.4, a=2.382, b=1.134, t=0.030)   # module (parts.md; published)
GATE_S = 18.0          # s a module over the mix (program)
K_MIX_S = 15.58        # K's mix, s a module (docs/rover-cell-line-k/README.md, committed plans)
P8020 = 2.42 * 0.45359237 / 0.3048   # 80/20 1530 profile, 2.42 lb/ft (zoro, run 392)

# --- sources -----------------------------------------------------------------------------------------
KUKA_KR210 = "https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf"
KR_C5 = "https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf"
KUKA_QUANTEC = "https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-quantec"
KUKA_IONTEC = "https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-iontec"
KROSHU = "https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437)"
YAS_GP = "https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf"
YRC1000 = "https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249"
ROSI_MOTOMAN = "https://github.com/ros-industrial/motoman (noetic-devel)"
FANUC_R2000 = "https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-2000iC(E)-09a.pdf"
FANUC_R1000 = "https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-1000iA(E)-07b.pdf"
ROSI_FANUC = "https://github.com/ros-industrial/fanuc (noetic-devel)"
ABB_5710 = "https://carolinamotioncontrols.com/content/abb-robotics/IRB-5710/ABB-IRB-5710-Datasheet.pdf"
ABB_5720 = "https://carolinamotioncontrols.com/content/abb-robotics/IRB-5720/ABB-IRB-5720-Datasheet.pdf"
ABB_V250 = "https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf"
KAW = "https://kawasakirobotics.com/uploads/sites/2/2022/01/%s-C_F-E.pdf"
KAW_F0X = "https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf"
KHI_ROS = "https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only)"
COMAU = "https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf"
ST_TX2 = "https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-200-datasheet-EN.pdf"

# --- the candidates (R1) -------------------------------------------------------------------------------
# geo: (shoulder out, shoulder up, upper arm L2, forearm L3 = elbow to wrist centre, wrist centre to
# flange), m, from the arm's published model where one exists; None = ours (the KR 210's shoulder,
# its L2:L3 split over the published reach, 0.20 m to the flange).
# lim: published wrist limits, kind "kuka" (rated inertia about the load's centre), "jt" (moment N m
# and inertia kg m2 about A5 and A6), "wrist" (ABB: one wrist torque at a rated load and centre),
# "torque" (Comau: moments only) or "effort" (none published; the URDF's A5/A6 efforts shown).
ARMS = []


def arm(**k):
    k.setdefault("geo", None)
    k.setdefault("m5", None)
    k.setdefault("j5", None)
    k.setdefault("m6", None)
    k.setdefault("j6", None)
    k.setdefault("rated_j", None)
    k.setdefault("wrist", None)
    k.setdefault("eff", None)
    k.setdefault("cable", 40.0)
    k.setdefault("foot", 0.60)
    k.setdefault("plate", 0.030)
    k.setdefault("note", "")
    ARMS.append(k)
    return k


KR210 = arm(key="kr210", maker="KUKA", name="KR 210 R2700-2 (today)", mass=1077.0, payload=210.0, reach=2.701,
            v=(120, 115, 112, 179, 172, 220), rated_j=105.0, ctrl="KR C5 in a dualcab", ctrl_kg=92.0,
            geo=(0.330, 0.645, 1.150, math.hypot(1.220, 0.115), 0.215), foot=0.754, plate=0.040,
            eff=(1398.3, 781.6),
            limits="rated load inertia 105 kg m2 about the load's centre (KR QUANTEC prime spec, run 392)",
            route="yes: in the catalogue and physics (kroshu URDF masses/inertias + KUKA $robcor.dat of the KR 210 prime)",
            url=KUKA_KR210 + " ; " + KR_C5 + " ; " + KROSHU)
KR120 = arm(key="kr120", maker="KUKA", name="KR 120 R2700-2 (KR QUANTEC)", mass=1068.9, payload=120.0, reach=2.701,
            v=(117, 111, 119, 190, 180, 260), ctrl="KR C5 in a dualcab", ctrl_kg=92.0,
            geo=(0.330, 0.645, 1.150, math.hypot(1.220, 0.115), 0.1665 + 0.0485), foot=0.754, plate=0.040,
            eff=(1491.7, 908.4), limits="rated inertia not read; URDF efforts A5 1,492, A6 908 N m",
            route="yes: kroshu URDF kr120_r2700_2 with link masses, inertias, efforts",
            url=KUKA_QUANTEC + " ; " + KROSHU + " kuka_quantec_support (mass = link sum, speeds = URDF limits)")
KR150 = arm(key="kr150", maker="KUKA", name="KR 150 R3100-2 (KR QUANTEC)", mass=1105.5, payload=150.0, reach=3.100,
            v=(105, 107, 114, 190, 180, 260), ctrl="KR C5 in a dualcab", ctrl_kg=92.0,
            geo=(0.330, 0.645, 1.350, math.hypot(1.420, 0.115), 0.215), foot=0.754, plate=0.040,
            eff=(1460.6, 892.5), limits="rated inertia not read; URDF efforts A5 1,461, A6 893 N m",
            route="yes: kroshu URDF kr150_r3100_2 with link masses, inertias, efforts",
            url=KUKA_QUANTEC + " ; " + KROSHU + " kuka_quantec_support (mass = link sum, speeds = URDF limits)")
KR70 = arm(key="kr70", maker="KUKA", name="KR 70 R2100 (KR IONTEC)", mass=536.0, payload=70.0, reach=2.101,
           v=(180, 158, 160, 230, 230, 320), ctrl="KR C5", ctrl_kg=22.0, cable=25.0,
           geo=(0.175, 0.575, 0.890, math.hypot(1.035, 0.050), 0.149 + 0.036), eff=(583.0, 339.2),
           limits="rated 70 kg; load inertia not on the data sheet; URDF efforts A5 583, A6 339 N m",
           route="yes: kroshu URDF kr70_r2100 with link masses, inertias, efforts",
           url="https://robodk.com/robot/KUKA/KR-70-R2100 (536 kg; URDF links 529.9) ; " + KUKA_IONTEC + " ; " + KR_C5 + " ; " + KROSHU)
KR50 = arm(key="kr50", maker="KUKA", name="KR 50 R2500 (KR IONTEC)", mass=551.1, payload=50.0, reach=2.500,
           v=(175, 158, 175, 250, 250, 360), ctrl="KR C5", ctrl_kg=22.0, cable=25.0,
           geo=(0.175, 0.575, 1.290, math.hypot(1.035, 0.050), 0.149 + 0.036), eff=(483.5, 338.5),
           limits="rated 50 kg; URDF efforts A5 484, A6 339 N m",
           route="yes: kroshu URDF kr50_r2500 with link masses, inertias, efforts",
           url=KUKA_IONTEC + " ; " + KR_C5 + " ; " + KROSHU + " kuka_iontec_support (mass = link sum)")
GP50 = arm(key="gp50", maker="Yaskawa", name="GP50", mass=570.0, payload=50.0, reach=2.061, v=(180, 178, 178, 250, 250, 360),
           m5=216.0, j5=28.0, m6=147.0, j6=11.0, ctrl="YRC1000", ctrl_kg=70.0,
           geo=(0.145, 0.540, 0.870, math.hypot(1.025, 0.210), 0.175), eff=(794.0, 375.0),
           limits="R/B 216 N m / 28 kg m2, T 147 N m / 11 kg m2",
           route="no: ROS-I URDF kinematics and efforts, no link masses", url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN)
GP88 = arm(key="gp88", maker="Yaskawa", name="GP88", mass=630.0, payload=88.0, reach=2.236, v=(170, 140, 160, 230, 230, 350),
           m5=408.0, j5=30.0, m6=206.0, j6=11.0, ctrl="YRC1000", ctrl_kg=70.0,
           geo=(0.320, 0.540, 0.870, math.hypot(1.025, 0.210), 0.175), eff=(794.3, 375.1),
           limits="R/B 408 N m / 30 kg m2, T 206 N m / 11 kg m2",
           route="no: ROS-I URDF kinematics and efforts, no link masses", url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN)
GP110 = arm(key="gp110", maker="Yaskawa", name="GP110", mass=660.0, payload=110.0, reach=2.236, v=(140, 110, 130, 175, 175, 255),
            m5=721.0, j5=60.0, m6=294.0, j6=33.7, ctrl="YRC1000", ctrl_kg=70.0,
            geo=(0.320, 0.540, 0.870, math.hypot(1.020, 0.235), 0.200), eff=(1323.9, 823.8),
            limits="R/B 721 N m / 60 kg m2, T 294 N m / 33.7 kg m2",
            route="no: ROS-I URDF kinematics and efforts, no link masses", url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN)
GP180_120 = arm(key="gp180_120", maker="Yaskawa", name="GP180-120", mass=1090.0, payload=120.0, reach=3.058,
                v=(125, 115, 125, 182, 175, 265), m5=883.0, j5=79.0, m6=520.0, j6=40.0, ctrl="YRC1000", ctrl_kg=70.0,
                geo=(0.325, 0.650, 1.150, math.hypot(1.590, 0.300), 0.225), eff=(1863.3, 926.7),
                limits="R/B 883 N m / 79 kg m2, T 520 N m / 40 kg m2",
                route="no: ROS-I URDF kinematics and efforts, no link masses", url=YAS_GP + " ; " + YRC1000 + " ; " + ROSI_MOTOMAN)
R1000_100 = arm(key="r1000_100f", maker="FANUC", name="R-1000iA/100F", mass=665.0, payload=100.0, reach=2.230,
                v=(130, 110, 120, 170, 170, 250), m5=690.0, j5=57.0, m6=260.0, j6=32.0, ctrl="R-30iB Plus", ctrl_kg=None,
                geo=(0.320, 0.450, 0.870, math.hypot(1.015, 0.225), 0.175),
                limits="J4/J5 690 N m / 57 kg m2, J6 260 N m / 32 kg m2",
                route="no: ROS-I URDF of the /80F (same frame and reach) kinematics only; no motor data",
                url=FANUC_R1000 + " ; " + ROSI_FANUC + " fanuc_r1000ia_support (r1000ia80f)")
R1000_130 = arm(key="r1000_130f", maker="FANUC", name="R-1000iA/130F", mass=675.0, payload=130.0, reach=2.230,
                v=(130, 110, 120, 170, 170, 250), m5=800.0, j5=71.0, m6=360.0, j6=38.0, ctrl="R-30iB Plus", ctrl_kg=None,
                geo=(0.320, 0.450, 0.870, math.hypot(1.015, 0.225), 0.175),
                limits="J4/J5 800 N m / 71 kg m2, J6 360 N m / 38 kg m2",
                route="no: ROS-I URDF of the /80F (same frame) kinematics only; no motor data",
                url=FANUC_R1000 + " ; " + ROSI_FANUC + " fanuc_r1000ia_support (r1000ia80f)")
R2000_125L = arm(key="r2000_125l", maker="FANUC", name="R-2000iC/125L", mass=1115.0, payload=125.0, reach=3.100,
                 v=(130, 115, 125, 180, 180, 260), m5=710.0, j5=72.0, m6=355.0, j6=40.0, ctrl="R-30iB Plus", ctrl_kg=None,
                 geo=(0.312, 0.670, 1.075, math.hypot(1.730, 0.225), 0.215), foot=0.754, plate=0.040,
                 limits="J4/J5 710 N m / 72 kg m2, J6 355 N m / 40 kg m2",
                 route="no: ROS-I URDF kinematics only; no motor data", url=FANUC_R2000 + " ; " + ROSI_FANUC + " fanuc_r2000ic_support")
IRB5710_90 = arm(key="irb5710_90", maker="ABB", name="IRB 5710-90/2.7", mass=830.0, payload=90.0, reach=2.7,
                 v=(140, 125, 140, 300, 250, 360), wrist=(318.0, 90.0, 0.200), ctrl="OmniCore V250XT", ctrl_kg=80.0,
                 limits="wrist torque 318 N m (90 kg at 200 mm); load inertia not on the data sheet",
                 route="no: no URDF, no motor data", url=ABB_5710 + " ; " + ABB_V250)
IRB5710_70 = arm(key="irb5710_70", maker="ABB", name="IRB 5710-70/2.7 LID", mass=885.0, payload=70.0, reach=2.7,
                 v=(140, 125, 140, 300, 250, 360), wrist=(340.0, 70.0, 0.200), ctrl="OmniCore V250XT", ctrl_kg=80.0,
                 limits="wrist torque 340 N m (70 kg at 200 mm); load inertia not on the data sheet",
                 route="no: no URDF, no motor data", url=ABB_5710 + " ; " + ABB_V250)
IRB5720_125 = arm(key="irb5720_125", maker="ABB", name="IRB 5720-125/3.0", mass=985.0, payload=125.0, reach=3.0,
                  v=(110, 90, 110, 250, 200, 250), wrist=(573.0, 125.0, 0.300), ctrl="OmniCore V250XT", ctrl_kg=80.0,
                  foot=0.754, plate=0.040, limits="wrist torque 573 N m (125 kg at 300 mm); load inertia not on the data sheet",
                  route="no: no URDF, no motor data", url=ABB_5720 + " ; " + ABB_V250)
BX100L = arm(key="bx100l", maker="Kawasaki", name="BX100L", mass=890.0, payload=100.0, reach=2.597,
             v=(105, 130, 130, 200, 160, 300), m5=830.0, j5=85.0, m6=441.0, j6=45.0, ctrl="F02", ctrl_kg=25.0,
             foot=0.754, plate=0.040, limits="JT4/JT5 830 N m / 85 kg m2, JT6 441 N m / 45 kg m2",
             route="no: khi_robot has no BX model; no motor data", url=(KAW % "BX100L") + " ; " + KAW_F0X + " ; " + KHI_ROS)
BX165L = arm(key="bx165l", maker="Kawasaki", name="BX165L", mass=890.0, payload=165.0, reach=2.597,
             v=(120, 110, 130, 170, 170, 280), m5=952.0, j5=99.0, m6=491.0, j6=49.5, ctrl="F02", ctrl_kg=25.0,
             foot=0.754, plate=0.040, limits="JT4/JT5 952 N m / 99 kg m2, JT6 491 N m / 49.5 kg m2",
             route="no: khi_robot has no BX model; no motor data", url=(KAW % "BX165L") + " ; " + KAW_F0X + " ; " + KHI_ROS)
BX130X = arm(key="bx130x", maker="Kawasaki", name="BX130X", mass=920.0, payload=130.0, reach=2.991,
             v=(105, 90, 130, 200, 160, 300), m5=830.0, j5=85.0, m6=441.0, j6=45.0, ctrl="F02", ctrl_kg=25.0,
             foot=0.754, plate=0.040, limits="JT4/JT5 830 N m / 85 kg m2, JT6 441 N m / 45 kg m2",
             route="no: khi_robot has no BX model; no motor data", url=(KAW % "BX130X") + " ; " + KAW_F0X + " ; " + KHI_ROS)
NJ60 = arm(key="nj60", maker="Comau", name="NJ-60-2.2", mass=645.0, payload=60.0, reach=2.258, v=None,
           m5=221.0, m6=118.0, ctrl="C5G", ctrl_kg=None, limits="A4/A5 221 N m, A6 118 N m; inertia not in the catalogue",
           route="no: no URDF, no motor data", url=COMAU, note="speeds not read")
NJ110 = arm(key="nj110", maker="Comau", name="NJ-110-3.0", mass=1070.0, payload=110.0, reach=2.980,
            v=(110, 110, 110, 190, 190, 230), m5=638.0, m6=291.0, ctrl="C5G", ctrl_kg=None, foot=0.754, plate=0.040,
            limits="A4/A5 638 N m, A6 291 N m; inertia not in the catalogue", route="no: no URDF, no motor data", url=COMAU)
NJ130 = arm(key="nj130_26", maker="Comau", name="NJ-130-2.6", mass=1050.0, payload=130.0, reach=2.616,
            v=(110, 110, 110, 190, 190, 230), m5=638.0, m6=314.0, ctrl="C5G", ctrl_kg=None, foot=0.754, plate=0.040,
            limits="A4/A5 638 N m, A6 314 N m; inertia not in the catalogue", route="no: no URDF, no motor data", url=COMAU)
TX2 = arm(key="tx2_200", maker="Stäubli", name="TX2-200", mass=980.0, payload=170.0, reach=2.209,
          v=(160, 160, 165, 260, 360, 450), j5=50.0, j6=20.0, ctrl="CS9", ctrl_kg=None, foot=0.754, plate=0.040,
          limits="inertia A5 50, A6 20 kg m2 (run 392)", route="no: no URDF, no motor data", url=ST_TX2)

TODAY = dict(arm=1077.0, ctrl=92.0, pendant=1.1, cable=40.0, grip=36.0)   # rows.csv, line K, each module arm
PALLET_DEPTH = 1.15   # m across the stack: 36 modules x 30 mm on a pallet as wide as a module (ours)
D5_OURS = 0.20   # A5 to the flange where no model gives it (ours, run 392's)


# --- loads (run 392's method) ----------------------------------------------------------------------------
def box_inertia(m, size, pos):
    a, b, c = size
    x, y, z = pos
    return m, (x, y, z), (m * (b * b + c * c) / 12, m * (a * a + c * c) / 12, m * (a * a + b * b) / 12)


def load(tool_boxes, tool_kg, mods):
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


def k_layout():
    return json.load(open(os.path.join(REPO, "rover_cell", "layouts", K + ".json")))


MOD_Z = 0.315   # module centre from the flange (K's cups' face 0.299 + 0.015; run 392)


def loads():
    t = next(a for a in k_layout()["arms"] if a["name"] == "module_arm_a")["tools"][0]
    one = load(t["boxes"], t["mass_kg"], [(0.0, 0.0, MOD_Z)])
    items, kg = light_single()
    one_l = load(t["boxes"], kg, [(0.0, 0.0, MOD_Z)])
    alone = load([dict(size=(0.01, 0.01, 0.01), pos=(0, 0, MOD_Z))], 1e-9, [(0.0, 0.0, MOD_Z)])
    return one, one_l, alone, items, kg


def light_single():
    """Run 392's one-module light gripper (derived): one frame of 80/20 1530 (1.2 x 0.6 m with two
    cross bars: 4.8 m), cups and manifold 2.0 kg (ours), ISO 9409 adapter and standoff 3.0 kg (ours)."""
    items = [("frame, 4.8 m of 80/20 1530 at %.2f kg/m" % P8020, 4.8 * P8020, "derived"),
             ("cups, hoses, manifold", 2.0, "ours"), ("flange adapter and standoff", 3.0, "ours")]
    return items, sum(i[1] for i in items)


def foot_gap(a, dx):
    """Clear floor between the module arm's footprint and the KR 20 rivet arm's beneath the same
    module place (K: module arms at |x| 2.30, rivet arms at |x| 1.40, KR 20 foot 0.4305 m; footprints
    square, ours: KR 210 0.754, others as the rows' rule)."""
    return (2.30 - dx - a["foot"] / 2.0) - (1.40 + 0.4305 / 2.0)


def d5(a):
    return a["geo"][4] if a["geo"] else D5_OURS


def payload_at(a, ld):
    """The most the arm carries at this load's centre distance (its payload curve there), derived
    from its published wrist moment about A5 (lever: the load's Lz + A5 to the flange), capped at the
    rated payload. KUKA: from the URDF's A5 effort (no curve read). None: nothing to derive it from."""
    lever = ld["lz"] + d5(a)
    if a["wrist"]:
        t, m_r, lz_r = a["wrist"]
        d = t / (m_r * G) - lz_r          # ABB: A5-to-flange implied by the rated point (derived)
        return min(a["payload"], t / (G * (ld["lz"] + d))), "ABB wrist torque"
    if a["m5"]:
        return min(a["payload"], a["m5"] / (G * lever)), "A5 moment"
    if a["eff"] and a["maker"] == "KUKA":
        return min(a["payload"], a["eff"][0] / (G * lever)), "URDF A5 effort (not KUKA's diagram)"
    return None, ""


def check_arm(a, ld):
    """Share of each published limit the load uses; the largest binds."""
    out = {"payload": ld["kg"] / a["payload"]}
    lever = ld["lz"] + d5(a)
    if a["m5"]:
        out["A5 moment"] = ld["kg"] * G * lever / a["m5"]
    if a["wrist"]:
        t, m_r, lz_r = a["wrist"]
        out["wrist torque"] = ld["kg"] * G * (ld["lz"] + t / (m_r * G) - lz_r) / t
    if a["j6"]:
        out["A6 inertia"] = ld["iflange"][2] / a["j6"]
    if a["j5"]:
        out["A5 inertia"] = (max(ld["i"][0], ld["i"][1]) + ld["kg"] * lever ** 2) / a["j5"]
    if a["rated_j"]:
        out["rated inertia"] = max(ld["i"]) / a["rated_j"]
    k = max(out, key=out.get)
    return k, out[k], out


# --- kinematics: the KR 210 (models/arm.xml), as run 392 -----------------------------------------------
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
    """Every body origin relative to the base (base frame) for KUKA angles: [link1..link6, flange]."""
    p, r, pts = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], []
    for i, (pos, rot) in enumerate(chain()):
        d = _mv(r, pos)
        p = [p[k] + d[k] for k in range(3)]
        r = _mm(r, rot)
        if i < 6:
            r = _mm(r, _aa([0, 0, 1], q[i]))
        pts.append(p)
    return pts


def plans():
    return {p: json.load(open(os.path.join(REPO, "rover_cell", "plans", p + ".json"))) for p in PLANS_K}


ARM_NAMES = ("module_arm_a", "module_arm_b")


def work_points(pl, lay):
    """Every take and set (start and end of approach, work, retreat): the flange and the unit vector
    from the KR 210's wrist centre to its flange, relative to the arm's base in its own frame
    (out along its yaw, up)."""
    out = {"take": [], "set": []}
    for plan in pl.values():
        for a in plan["arms"]:
            if a["name"] not in ARM_NAMES:
                continue
            kind = None
            for s in a["segments"]:
                if s["kind"] == "move":
                    to = s["to"]
                    kind = "take" if to.startswith("module_take") else "set" if to.startswith("module_set") else None
                if kind and s["kind"] in ("approach", "work", "retreat") and s.get("path"):
                    for q in (s["path"][0], s["path"][-1]):
                        pts = fk(q[:6])
                        fl, w = pts[6], pts[4]
                        ax = [(fl[i] - w[i]) / 0.215 for i in range(3)]
                        out[kind].append((fl, ax, a["name"]))
    return out


def wrist_of(a, fl, ax):
    """The candidate's wrist centre for the same flange pose: its own A5-to-flange distance back
    along the tool axis."""
    return [fl[i] - d5(a) * ax[i] for i in range(3)]


def geo(a):
    if a["geo"]:
        return a["geo"]
    sx, sz = KR210["geo"][:2]
    tot = a["reach"] - sx
    share = KR210["geo"][2] / (KR210["geo"][2] + KR210["geo"][3])
    return (sx, sz, tot * share, tot * (1 - share), D5_OURS)


REACH_MAX = 0.95   # of the stretched arm, room off the elbow's singularity (ours, runs 390 and 392)
FOLD_MIN = 0.05    # m beyond the folded limit |L2 - L3| (ours)


def reach_use(a, w, dx=0.0, dz=0.0):
    """Wrist centre's distance from the shoulder over L2 + L3; base moved dx toward the tube, dz up
    (the arm's own frame: out = +x of the base after its yaw). Infinity if inside the fold limit."""
    sx, sz, l2, l3, _ = geo(a)
    # w is in the KR 210 base frame; the KR 210's base yaw points +x of that frame at... the tube is
    # at world x = 0: the base is moved along world x, which is along the base frame's y axis for
    # K's yaws (-90 on a, +90 on b), toward the tube = +y for a (yaw -90: base y = world +x).
    r = math.hypot(w[0], w[1] - dx) - sx
    d = math.hypot(r, w[2] - dz - sz)
    if d < abs(l2 - l3) + FOLD_MIN:
        return float("inf")
    return d / (l2 + l3)


def uses(a, wp, dx=0.0, dz=0.0, move_takes=True):
    """Largest reach use over takes and over sets; with move_takes False the takes stay where they
    are in the world (the pallet stays), else they move with the base (the pallet moves too, R5)."""
    res = {}
    for k in ("take", "set"):
        m = 0.0
        for fl, ax, _ in wp[k]:
            w = wrist_of(a, fl, ax)
            if k == "take" and move_takes:
                m = max(m, reach_use(a, w, 0.0, dz))
            else:
                m = max(m, reach_use(a, w, dx, dz))
        res[k] = m
    return res


def base_needed(a, wp, move_takes=False):
    """Least move toward the tube (2.5 cm steps, up to 1.0 m), then least height change (±0.6 m),
    that brings every take and set under REACH_MAX, or None."""
    for i in range(41):
        dx = 0.025 * i
        for j in sorted(range(-24, 25), key=abs):
            dz = 0.025 * j
            u = uses(a, wp, dx, dz, move_takes)
            if max(u.values()) <= REACH_MAX:
                return dx, dz
    return None


# --- seconds -------------------------------------------------------------------------------------------
def bound(path, v):
    t = 0.0
    for q0, q1 in zip(path, path[1:]):
        t += max(abs(q1[j] - q0[j]) / math.radians(v[j]) for j in range(6))
    return t


def cycles(plan):
    """Each module arm's cycles: from the end of one set to the end of the next, with the moves
    (move, approach, retreat with a path), the stop the set falls in and the arm's idle (waits that
    are not the hold after its set)."""
    steps = {s["number"]: s for s in plan["steps"]}
    tr = sorted([e for e in plan["events"] if e["kind"] == "transfer"], key=lambda e: e["t1"])
    out = []
    for a in plan["arms"]:
        if a["name"] not in ARM_NAMES:
            continue
        segs = a["segments"]
        cur, last_set_step = [], None
        for i, g in enumerate(segs):
            if not (cur and cur[0] is g):
                cur.append(g)
            st = steps.get(g["step"], {})
            if g["kind"] == "work" and st.get("what", "").startswith("set module "):
                # the hold: the wait right after the set, same step
                hold = segs[i + 1] if i + 1 < len(segs) and segs[i + 1]["kind"] == "wait" and \
                    segs[i + 1]["step"] == g["step"] else None
                bay = st.get("bay", 0)
                stop = max([e["to_stage"] for e in tr if e.get("bay", 0) == bay and e["t1"] <= g["t0"]] or [1])
                idle = sum(s["t1"] - s["t0"] for s in cur if s["kind"] == "wait" and s["step"] != last_set_step)
                out.append(dict(arm=a["name"], bay=bay, stop=stop, t_set=g["t0"], segs=list(cur),
                                idle=idle))
                cur = [hold] if hold else []   # the hold opens the next cycle; not idle
                last_set_step = g["step"]
    return out


def cycle_delta(c, a):
    scaled = floor = planned = 0.0
    for s in c["segs"]:
        if s is None or s["kind"] not in ("move", "approach", "retreat") or not s.get("path") or len(s["path"]) < 2:
            continue
        path = [q[:6] for q in s["path"]]
        t = s["t1"] - s["t0"]
        b0, b1 = bound(path, KR210["v"]), bound(path, a["v"])
        planned += t
        if b0 > 1e-9:
            scaled += t * (b1 / b0 - 1.0)
        floor += max(0.0, b1 - t)
    return planned, scaled, floor


def stop_bracket(ca, cb, a, key):
    """Seconds a stop gains, bracketed: upper = both arms' added motion in series on the chain,
    lower = only what exceeds each arm's own idle in its cycle (the larger of the two). A quicker
    arm: [all saved, nothing saved]."""
    da = cycle_delta(ca, a)[key] if ca else 0.0
    db = cycle_delta(cb, a)[key] if cb else 0.0
    ia = ca["idle"] if ca else 0.0
    ib = cb["idle"] if cb else 0.0
    if da + db >= 0:
        return max(0.0, da - ia, db - ib), max(0.0, da) + max(0.0, db)
    return da + db, 0.0


def seconds(pl, a):
    """Over both plans (3 bays of 9, 3 of 8): the steady stop's bracket (bay 2, stop 4 at 9) and the
    mix's, s a module, speed-scaled (index 1) and speed floor (index 2)."""
    res = {}
    modules = 0
    lo = {1: 0.0, 2: 0.0}
    hi = {1: 0.0, 2: 0.0}
    steady = None
    for name, plan in pl.items():
        lay = json.load(open(os.path.join(REPO, "rover_cell", "layouts", plan["layout"] + ".json")))
        modules += plan["bays"] * lay.get("bay_modules", 9)
        cs = cycles(plan)
        keys = sorted({(c["bay"], c["stop"]) for c in cs})
        for k in keys:
            ca = next((c for c in cs if c["arm"] == "module_arm_a" and (c["bay"], c["stop"]) == k), None)
            cb = next((c for c in cs if c["arm"] == "module_arm_b" and (c["bay"], c["stop"]) == k), None)
            for idx in (1, 2):
                l, h = stop_bracket(ca, cb, a, idx)
                lo[idx] += l
                hi[idx] += h
            if name == K and k == STEADY:
                steady = dict(a=ca, b=cb, scaled=stop_bracket(ca, cb, a, 1), floor=stop_bracket(ca, cb, a, 2),
                              da=cycle_delta(ca, a), db=cycle_delta(cb, a))
    res["mix_scaled"] = (lo[1] / modules, hi[1] / modules)
    res["mix_floor"] = (lo[2] / modules, hi[2] / modules)
    res["steady"] = steady
    res["modules"] = modules
    return res


STEADY = (2, 4)   # bay 2, the stop after the 4th transfer: K's README's steady stop (331.13-356.59 s)


# --- torque-scaled seconds: KUKA's published dynamics (kroshu URDFs, vendored in data/) -------------
DATA = os.path.join(HERE, "data")
URDF = {"kr210": "kr210_r2700_2", "kr120": "kr120_r2700_2", "kr150": "kr150_r3100_2", "kr70": "kr70_r2100"}
TORQUE_SHARE = 0.87   # K's module arms time their moves at 0.87 of each motor's torque (layout: move_torque_limit)


def _num(v):
    m = re.match(r"\$\{radians\(([-\d.eE]+)\)\}", v)
    return math.radians(float(m.group(1))) if m else float(v)


def _rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr]]


def _tr(a):
    return [[a[j][i] for j in range(3)] for i in range(3)]


def urdf_model(key):
    """Links' mass, centre and inertia (in the link frame) and the six joints (origin, effort) of a
    kroshu URDF; the KR 210's efforts are the repository's (models/arm.xml forcerange)."""
    x = open(os.path.join(DATA, URDF[key] + "_macro.xacro")).read()
    links = {}
    for name, body in re.findall(r'<link name="\$\{prefix\}(\w+)">(.*?)</link>', x, re.S):
        inert = re.search(r"<inertial>(.*?)</inertial>", body, re.S)
        if not inert:
            continue
        t = inert.group(1)
        I = dict(re.findall(r'(i[xyz]{2})="([^"]+)"', t))
        o = re.search(r'<origin rpy="([^"]+)" xyz="([^"]+)"', t)
        links[name] = dict(m=float(re.search(r'<mass value="([^"]+)"', t).group(1)),
                           rot=_rpy(*[_num(v) for v in o.group(1).split()]), c=[_num(v) for v in o.group(2).split()],
                           I=[[float(I["ixx"]), float(I["ixy"]), float(I["ixz"])], [float(I["ixy"]), float(I["iyy"]), float(I["iyz"])],
                              [float(I["ixz"]), float(I["iyz"]), float(I["izz"])]])
    joints = []
    for n, body in re.findall(r'<joint name="\$\{prefix\}(joint_\d)" type="revolute">(.*?)</joint>', x, re.S):
        o = re.search(r'<origin rpy="([^"]+)" xyz="([^"]+)"', body)
        lim = dict(re.findall(r'(\w+)="([^"]+)"', re.search(r"<limit[^>]*>", body).group(0)))
        joints.append(dict(rot=_rpy(*[_num(v) for v in o.group(1).split()]), p=[_num(v) for v in o.group(2).split()],
                           eff=_num(lim["effort"]), child=re.search(r'<child link="\$\{prefix\}(\w+)"', body).group(1)))
    fl = re.search(r'type="fixed">\s*<child link="\$\{prefix\}flange"/>\s*<origin rpy="[^"]+" xyz="([^"]+)"', x)
    flange = [_num(v) for v in fl.group(1).split()] if fl else [0.0, 0.0, -0.0485]
    if key == "kr210":
        fr = [float(v) for v in re.findall(r'forcerange="-?([\d.]+) ', open(os.path.join(REPO, "models", "arm.xml")).read())]
        for j, e in zip(joints, fr):
            j["eff"] = e
    return links, joints, flange


def torque_floors(key, ld, q):
    """Per joint: the inertia about its axis of everything beyond it (links + the load on the tool
    axis) and the torque left after gravity at TORQUE_SHARE, at pose q (rad, URDF zero)."""
    links, joints, flange = urdf_model(key)
    p, R = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    frames = []
    for j, qj in zip(joints, q):
        d = _mv(R, j["p"])
        p = [p[i] + d[i] for i in range(3)]
        R = _mm(_mm(R, j["rot"]), _aa([0, 0, 1], qj))
        frames.append((list(p), R, j))
    bodies = []
    for (pj, Rj, j) in frames:
        lk = links[j["child"]]
        c = [pj[i] + _mv(Rj, lk["c"])[i] for i in range(3)]
        Rc = _mm(Rj, lk["rot"])
        bodies.append((lk["m"], c, _mm(_mm(Rc, lk["I"]), _tr(Rc))))
    p6, R6, _ = frames[5]
    ax = [R6[i][2] for i in range(3)]
    fo = _mv(R6, flange)
    sgn = 1.0 if sum(fo[i] * ax[i] for i in range(3)) >= 0 else -1.0
    c = [p6[i] + fo[i] + sgn * ld["lz"] * ax[i] for i in range(3)]
    it = (ld["i"][0] + ld["i"][1]) / 2.0
    Il = [[it * ((i == k) - ax[i] * ax[k]) + ld["i"][2] * ax[i] * ax[k] for k in range(3)] for i in range(3)]
    load_body = (ld["kg"], c, Il)
    out = []
    for n, (pj, Rj, j) in enumerate(frames):
        z = [Rj[i][2] for i in range(3)]
        inertia = grav = 0.0
        for m, cb, Ib in bodies[n:] + [load_body]:
            r = [cb[i] - pj[i] for i in range(3)]
            rz = sum(r[i] * z[i] for i in range(3))
            perp2 = sum(v * v for v in r) - rz * rz
            inertia += sum(z[i] * Ib[i][k] * z[k] for i in range(3) for k in range(3)) + m * perp2
            # gravity torque about the axis: (r x m g) . z, g = -z_world
            fx, fy, fz = 0.0, 0.0, -m * G
            tq = [r[1] * fz - r[2] * fy, r[2] * fx - r[0] * fz, r[0] * fy - r[1] * fx]
            grav += sum(tq[i] * z[i] for i in range(3))
        out.append(dict(I=inertia, grav=abs(grav), eff=j["eff"], free=max(1e-6, TORQUE_SHARE * j["eff"] - abs(grav))))
    return out


def _frames(key, q):
    links, joints, flange = urdf_model(key)
    p, R, fr = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], []
    for j, qj in zip(joints, q):
        d = _mv(R, j["p"])
        p = [p[i] + d[i] for i in range(3)]
        R = _mm(_mm(R, j["rot"]), _aa([0, 0, 1], qj))
        fr.append((list(p), R))
    return fr


_POSES = {}


def set_pose(key, r, z):
    """The arm's joint angles (URDF zero) that put its flange at radius r, height z from its base
    with the tool straight down, elbow up: a grid search on A2/A3, then A5 (ours)."""
    k = (key, round(r, 3), round(z, 3))
    if k in _POSES:
        return _POSES[k]
    d5_ = next(a for a in ARMS if a["key"] == key)["geo"][4]
    wt = (r, z + d5_)

    def err(q2, q3):
        w = _frames(key, (0.0, q2, q3, 0.0, 0.0, 0.0))[4][0]
        return math.hypot(math.hypot(w[0], w[1]) - wt[0], w[2] - wt[1]), w

    best = None
    for step, span, c in ((math.radians(3), math.pi, (0.0, 0.0)), (math.radians(0.3), math.radians(4), None),
                          (math.radians(0.03), math.radians(0.4), None)):
        centre = c if c is not None else best[1:3]
        n = int(span / step)
        cands = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                q2, q3 = centre[0] + i * step, centre[1] + j * step
                e, w = err(q2, q3)
                if w[0] < 0:
                    continue
                el = _frames(key, (0.0, q2, q3, 0.0, 0.0, 0.0))[2][0][2] if e < 0.05 else -9
                cands.append((e - 1e-3 * el if e < 0.05 else e, q2, q3))
        best = min(cands)
    q2, q3 = best[1], best[2]
    q5 = min((abs(_frames(key, (0.0, q2, q3, 0.0, math.radians(t), 0.0))[5][1][2][2] + 1.0), math.radians(t))
             for t in range(-125, 126))[1]
    _POSES[k] = (0.0, q2, q3, 0.0, q5, 0.0)
    return _POSES[k]


SET_R, SET_Z = 2.300, 1.18   # K's set flange from its base (points line: 2.300 m out, 1.104-1.254 m up; mid, ours)


def torque_seconds(pl, a, ld_c, ld_k, move=(0.0, 0.0)):
    """Torque-scaled added seconds: each planned move's time x the ratio of the two arms' bang-bang
    floors max_j 2 sqrt(|dq_j| I_j / free torque_j), each arm at its own pose for K's set (from its
    base, moved by `move`), tool down (ours); KUKA arms with a URDF only."""
    fk_ = torque_floors("kr210", ld_k, set_pose("kr210", SET_R, SET_Z))
    fc_ = torque_floors(a["key"], ld_c, set_pose(a["key"], SET_R - move[0], SET_Z - move[1]))
    res = {}
    for name, plan in pl.items():
        for c in cycles(plan):
            d = 0.0
            for s in c["segs"]:
                if s is None or s["kind"] not in ("move", "approach", "retreat") or not s.get("path") or len(s["path"]) < 2:
                    continue
                dq = [sum(abs(q1[j] - q0[j]) for q0, q1 in zip(s["path"], s["path"][1:])) for j in range(6)]
                tk = max(2 * math.sqrt(dq[j] * fk_[j]["I"] / fk_[j]["free"]) for j in range(6))
                tc = max(2 * math.sqrt(dq[j] * fc_[j]["I"] / fc_[j]["free"]) for j in range(6))
                if tk > 1e-9:
                    d += (s["t1"] - s["t0"]) * (tc / tk - 1.0)
            res[(name, c["bay"], c["stop"], c["arm"])] = (d, c["idle"])
    return res, fk_, fc_


# --- kilograms and moments: skid.py ----------------------------------------------------------------------
def skid_module():
    spec = importlib.util.spec_from_file_location("skid", os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def skids(sk, lay, delta, model_arms, dm_scale=1.0):
    """Skids a and b and every pedestal by skid.py on K (381's allowables from K's own wrench data,
    pad 100), the module arms replaced by model_arms [(name, rack, base, arm)], rows changed by
    delta {rack: kg}; dm_scale scales the KR 210's planned moment change for the new arm."""
    lay = copy.deepcopy(lay)
    for c in sk.CLASSES:
        if c["key"] == "module":
            c.pop("dm", None)
            c["model"] = "kr210_r2700_2"
    sk.adopt_381(K)
    module = next(c for c in sk.CLASSES if c["key"] == "module")
    module["dm"] = module["dm"] * dm_scale
    if model_arms is not None:
        for name, rack, base, a in model_arms:
            key = "cand_" + a["key"]
            sk.ARMS[key] = dict(mass=a["mass"], payload=a["payload"], reach=a["reach"], foot=a["foot"], plate=a["plate"])
            x = next(x for x in lay["arms"] if x["name"] == name)
            x.update(model=key, base_pos=list(base))
    old = sk.rows_load
    sk.rows_load = lambda name, rack: old(name, rack) + delta.get(rack, 0.0)
    sk._PEDS.clear()
    try:
        out = {r: sk.best_design(lay, K, r) for r in ("a", "b")}
    finally:
        sk.rows_load = old
    return out


def static_ratio(sk, a, load_kg):
    """Our scale on the moment the arm puts into the skid: 321's lever rule (arm at a quarter reach,
    load at reach), against the KR 210 with K's load."""
    return sk.static_moment(a["mass"], load_kg, a["reach"]) / sk.static_moment(KR210["mass"], 68.4, KR210["reach"])


# --- stowed height --------------------------------------------------------------------------------------
STOW_A2, STOW_A3 = -140.0, 150.0   # K's stow pose (layout: stow_joints_deg [.., -140, 150, ..])


def fold_top(a):
    """The elbow's centre above the base in K's stow pose (A2 -140: the upper arm 40 deg above the
    horizontal, leaning back; A3 150 folds the forearm forward and slightly down, under the elbow),
    for the arm's own shoulder height and L2 (KUKA's angle convention applied to every arm, ours)."""
    sx, sz, l2, l3, _ = geo(a)
    return sz + l2 * math.sin(math.radians(-STOW_A2))


def kr210_fold_fk():
    q = [math.radians(v) for v in (180, STOW_A2, STOW_A3, 0, 15, 0)]
    pts = fk(q)
    return max(p[2] for p in pts[:6])


# --- tables ------------------------------------------------------------------------------------------
def f(x, n=1):
    return "—" if x is None else ("%.*f" % (n, x))


def tables():
    out = []
    lay = k_layout()
    one, one_l, alone, gitems, gkg = loads()
    pl = plans()
    wp = work_points(pl, lay)

    out.append("<!-- loads -->")
    out.append("| Load | kg | Lz m | Ix, Iy, Iz about its centre, kg m2 | Iz about the flange axis |")
    out.append("|---|---|---|---|---|")
    for name, ld in (("one module, K's 36 kg gripper", one), ("one module, light gripper %.1f kg (run 392)" % gkg, one_l),
                     ("the module alone", alone)):
        out.append("| %s | %s | %s | %s | %s |" % (name, f(ld["kg"]), f(ld["lz"], 3), ", ".join(f(v) for v in ld["i"]), f(ld["iflange"][2])))
    out.append("")

    out.append("<!-- r1 -->")
    out.append("| Maker | Arm | Arm kg | Payload kg | Reach m | Speeds A1-A6 deg/s | Wrist limits as published | Payload at Lz 0.283 m (derived; basis) | K's gripper: binds, share | Light gripper: binds, share | Controller, kg | URDF with masses + motor torques | Source |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    passing = []
    for a in ARMS:
        pa, basis = payload_at(a, one)
        k1, s1, _ = check_arm(a, one)
        k2, s2, _ = check_arm(a, one_l)
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s %s | %s %s | %s, %s | %s | %s |" % (
            a["maker"], a["name"], f(a["mass"]), f(a["payload"]), f(a["reach"], 3),
            "/".join(str(v) for v in a["v"]) if a["v"] else "not read", a["limits"],
            (f(pa) + "; " + basis) if pa else "no moment published", k1, f(s1, 2), k2, f(s2, 2),
            a["ctrl"], f(a["ctrl_kg"]) if a["ctrl_kg"] else "not read", a["route"], a["url"]))
        a["_share"] = (s1, s2, k1, k2)
        if a is not KR210 and min(s1, s2) <= 1.0:
            passing.append(a)
    out.append("")

    # R2 reach
    out.append("<!-- reach -->")
    out.append("| Arm | Model of its geometry | Reach use at K's bases, take / set (limit 0.95) | Base needed, pallets where they are: toward the tube, height m | Base needed, pallets moved with the base (R5) |")
    out.append("|---|---|---|---|---|")
    reach = {}
    for a in [KR210] + passing:
        u = uses(a, wp, move_takes=False)
        n0 = base_needed(a, wp, move_takes=False)
        n1 = base_needed(a, wp, move_takes=True)
        reach[a["key"]] = (u, n0, n1)
        src = "published URDF" if a["geo"] else "ours: the KR 210's shoulder, its L2:L3 over the published reach"
        if a is KR210:
            src = "models/arm.xml (the repository's) = kroshu URDF"

        def fmt(n):
            if n is None:
                return "none within 1.0 m / ±0.6 m"
            return "today's" if n == (0.0, 0.0) else "%+.3f, %+.3f" % n
        out.append("| %s | %s | %s / %s | %s | %s |" % (a["name"], src, f(u["take"], 2), f(u["set"], 2), fmt(n0), fmt(n1)))
    out.append("")
    tk = [(math.hypot(fl[0], fl[1]), fl[2]) for fl, _, _ in wp["take"]]
    st = [(math.hypot(fl[0], fl[1]), fl[2]) for fl, _, _ in wp["set"]]
    out.append("<!-- points -->")
    out.append("K's takes and sets (both arms, both plans; %d and %d poses): flange radius from the base axis %.3f-%.3f m at %.3f-%.3f m "
               "above the base (takes), %.3f-%.3f m at %.3f-%.3f m (sets)." % (
                   len(tk), len(st), min(r for r, _ in tk), max(r for r, _ in tk), min(z for _, z in tk), max(z for _, z in tk),
                   min(r for r, _ in st), max(r for r, _ in st), min(z for _, z in st), max(z for _, z in st)))
    out.append("")

    # R5: shorter arms with the pallets moved in with the base
    out.append("<!-- r5 -->")
    out.append("| Arm | Pallets and base moved toward the tube by, m | Least height change of the base that reaches every take and set, m | Reach use take / set there | Its foot's edge to the rivet arm's below it, m (ours; KR 210 today %.3f) |" % foot_gap(KR210, 0.0))
    out.append("|---|---|---|---|---|")
    r5 = {}
    for a in [x for x in passing if x["reach"] < 2.5]:
        for i in range(0, 6):
            dx = 0.1 * i
            best = None
            for j in sorted(range(-24, 25), key=abs):
                dz = 0.025 * j
                u = uses(a, wp, dx, dz, True)
                if max(u.values()) <= REACH_MAX:
                    best = (dz, u)
                    break
            r5[(a["key"], round(dx, 1))] = best
            out.append("| %s | %.1f | %s | %s | %.3f |" % (a["name"], dx, "%+.3f" % best[0] if best else "none within ±0.6",
                                                   "%.2f / %.2f" % (best[1]["take"], best[1]["set"]) if best else "—", foot_gap(a, dx)))
    out.append("")
    out.append("<!-- pallet -->")
    edge = 1.841 / 2 + 2.438
    inner = 4.45 - PALLET_DEPTH / 2
    out.append("K's pallets stand at |x| 4.45 m; with a %.2f m deep pallet (ours) their inner face is at %.3f m, %.3f m outside the "
               "platform's edge (%.3f m: lane 1.841 m, skid 2.438 m), so they may come in by up to %.3f m and keep 50 mm (C16)." % (
                   PALLET_DEPTH, inner, inner - edge, edge, inner - edge - 0.05))
    out.append("")
    out.append("<!-- stow70 -->")
    m70 = reach["kr70"][2]
    out.append("KR 70 R2100 on the base R2 needs (%+.3f m up): elbow %.2f m above today's base height in K's stow pose (A2 -140), "
               "%.2f m with A2 at -170 (its range ends at -175): the KR 210's is %.2f m (its highest joint %.2f m)." % (
                   m70[1], fold_top(KR70) + m70[1], KR70["geo"][1] + KR70["geo"][2] * math.sin(math.radians(10.0)) + m70[1],
                   fold_top(KR210), kr210_fold_fk()))
    out.append("")
    out.append("<!-- kr70 -->")
    for nm, ld in (("K's 36 kg gripper", one), ("light gripper", one_l)):
        m5 = ld["kg"] * G * (ld["lz"] + KR70["geo"][4])
        out.append("KR 70 R2100, one module + %s: %.1f kg = %.2f of 70; A5 static %.0f N m = %.2f of its 583 N m effort; "
                   "A6 %.1f kg m2 about the flange axis: %.0f rad/s2 at 339 N m (KR 210: %.0f rad/s2 at 782 N m with K's load)." % (
                       nm, ld["kg"], ld["kg"] / 70.0, m5, m5 / 583.0, ld["iflange"][2], 339.2 / ld["iflange"][2],
                       781.6 / one["iflange"][2]))
    out.append("")

    # R2 seconds
    out.append("<!-- seconds -->")
    out.append("| Arm | Steady stop: planned moves a / b, s | Added a / b, speed-scaled, s | Idle a / b, s | **Steady stop, speed-scaled bracket, s** | Steady stop, speed floor, s | **Mix, speed-scaled, s a module** | Mix, speed floor, s a module |")
    out.append("|---|---|---|---|---|---|---|---|")
    secs = {}
    for a in [KR210] + [x for x in passing if x["v"]]:
        s = seconds(pl, a)
        st_ = s["steady"]
        secs[a["key"]] = s
        out.append("| %s | %s / %s | %s / %s | %s / %s | **%+.2f to %+.2f** | %+.2f to %+.2f | **%+.3f to %+.3f** | %+.3f to %+.3f |" % (
            a["name"], f(st_["da"][0], 2), f(st_["db"][0], 2), f(st_["da"][1], 2), f(st_["db"][1], 2),
            f(st_["a"]["idle"], 2), f(st_["b"]["idle"], 2), st_["scaled"][0], st_["scaled"][1], st_["floor"][0], st_["floor"][1],
            s["mix_scaled"][0], s["mix_scaled"][1], s["mix_floor"][0], s["mix_floor"][1]))
    out.append("")
    out.append("<!-- torque -->")
    out.append("| Arm, load | Per joint A1-A6 at its pose for K's set, base as R2 (ours): inertia beyond it kg m2 / gravity N m / torque limit N m | **Steady stop, torque-scaled bracket, s** | **Mix, torque-scaled, s a module** |")
    out.append("|---|---|---|---|")
    tq = {}
    for a, ld, lname in [(x, one, "K's gripper") for x in [KR210] + passing if x["key"] in URDF] + \
            [(KR70, one_l, "light gripper"), (KR210, one_l, "light gripper")]:
        n_ = reach.get(a["key"])
        mv = (n_[1] if n_ and n_[1] is not None else (n_[2] if n_ else None)) or (0.0, 0.0)
        res, fk_, fc_ = torque_seconds(pl, a, ld, one, mv)
        lo = hi = 0.0
        st_lo = st_hi = 0.0
        for (name, bay, stop, arm_), (d, idle) in res.items():
            if arm_ != "module_arm_a":
                continue
            db, ib = res.get((name, bay, stop, "module_arm_b"), (0.0, 0.0))
            if d + db >= 0:
                l, h = max(0.0, d - idle, db - ib), max(0.0, d) + max(0.0, db)
            else:
                l, h = d + db, 0.0
            lo += l
            hi += h
            if name == K and (bay, stop) == STEADY:
                st_lo, st_hi = l, h
        tq[(a["key"], lname)] = (lo / secs["kr210"]["modules"], hi / secs["kr210"]["modules"], st_lo, st_hi)
        out.append("| %s, %s | %s | **%+.2f to %+.2f** | **%+.3f to %+.3f** |" % (
            a["name"], lname, "; ".join("%.0f / %.0f / %.0f" % (x["I"], x["grav"], x["eff"]) for x in fc_),
            st_lo, st_hi, lo / secs["kr210"]["modules"], hi / secs["kr210"]["modules"]))
    out.append("")
    out.append("<!-- gate -->")
    out.append("K's mix %.2f s a module leaves %.2f s under the %.1f s gate over %d modules (3 bays of 9 and 3 of 8)." % (
        K_MIX_S, GATE_S - K_MIX_S, GATE_S, secs["kr210"]["modules"]))
    out.append("")

    # R3: kilograms, pedestal, moment, cross-talk, stowed height
    sk = skid_module()
    base = skids(sk, lay, {}, None)

    def mod_peds(d):
        return {x["name"]: x["mount"]["ped"]["kg"] for r in ("a", "b") for x in d[r]["arms"] if x["name"].startswith("module_arm")}

    def rest(d):
        return {r: d[r]["total"] + d[r]["peds"] for r in ("a", "b")}

    mp0 = mod_peds(base)
    rest0 = rest(base)
    dm = next(c for c in sk.CLASSES if c["key"] == "module")["dm"]
    out.append("<!-- check -->")
    out.append("skid.py on line K today (K's own wrench data, 381's allowables, pad 100): module pedestals %s kg "
               "(rows.csv 780, 344's rule); skid a %.1f kg, skid b %.1f kg; the KR 210's look-to-set moment change %.2f kN m." % (
                   " / ".join("%.0f" % mp0[n] for n in ARM_NAMES), base["a"]["total"], base["b"]["total"], dm / 1e3))
    out.append("")
    lay_a = {x["name"]: x for x in lay["arms"]}
    out.append("<!-- r3 -->")
    out.append("| Arm (K's 36 kg gripper unless named) | Base: toward the tube, height m | Arm + controller + pendant + cables, kg a platform | Module pedestal kg (skid.py), KR 210's moment / scaled | Skid and other pedestals, change kg | **Each platform, change kg** | Moment into the skid at the set, x KR 210 (ours) | Rivet-tool cross-talk, mm (KR 210 0.28) | Elbow in K's stow pose above today's base height, m (KR 210 %.2f; its highest joint %.2f by models/arm.xml) |" % (fold_top(KR210), kr210_fold_fk()))
    out.append("|---|---|---|---|---|---|---|---|---|")
    r3 = {}
    today_arm = TODAY["arm"] + TODAY["ctrl"] + TODAY["pendant"] + TODAY["cable"]
    for a, grip_kg, ld, label in [(x, 36.0, one, x["name"]) for x in passing] + \
            [(x, gkg, one_l, x["name"] + " + light gripper") for x in passing if x["_share"][0] > 0.9] + \
            [(KR210, gkg, one_l, "KR 210 + light gripper")]:
        n = reach.get(a["key"], (None, (0.0, 0.0), (0.0, 0.0)))
        move = n[1] if n[1] is not None else n[2]
        if move is None:
            move = (0.0, 0.0)
        ctrl = a["ctrl_kg"] if a["ctrl_kg"] is not None else 70.0
        armrow = a["mass"] + ctrl + 1.1 + a["cable"]
        drow = armrow - today_arm + (grip_kg - TODAY["grip"])
        res = []
        sc = static_ratio(sk, a, ld["kg"])
        for scale in (1.0, sc):
            models = []
            for nm in ARM_NAMES:
                b = lay_a[nm]["base_pos"]
                sgn = 1.0 if b[0] < 0 else -1.0
                models.append((nm, lay_a[nm]["rack"], (b[0] + sgn * move[0], b[1], b[2] + move[1]), a))
            d = skids(sk, lay, {"a": drow, "b": drow}, models, scale)
            mp = mod_peds(d)
            rs = rest(d)
            other = {r: rs[r] - rest0[r] - (mp["module_arm_" + r] - mp0["module_arm_" + r]) for r in ("a", "b")}
            res.append((mp, other, {r: drow + (mp["module_arm_" + r] - mp0["module_arm_" + r]) + other[r] for r in ("a", "b")}))
        ped = "%.0f / %.0f" % (max(res[0][0].values()), max(res[1][0].values()))
        oth = "%+.1f / %+.1f" % (max(res[0][1].values()), max(res[1][1].values()))
        tot = "**%+.0f to %+.0f**" % (max(res[0][2].values()), max(res[1][2].values()))
        r3[label] = (res, sc, drow, move)
        out.append("| %s | %+.3f, %+.3f | %s | %s | %s | %s | %.2f | %.2f | %.2f (%+.2f) |" % (
            label, move[0], move[1], f(armrow), ped, oth, tot, sc, 0.28 * sc, fold_top(a) + move[1], fold_top(a) + move[1] - fold_top(KR210)))
    out.append("")
    return out, dict(one=one, one_l=one_l, reach=reach, secs=secs, r3=r3, passing=passing, tq=tq)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", metavar="README")
    args = ap.parse_args()
    out, _ = tables()
    if args.check:
        text = open(args.check).read()
        missing = [ln for ln in out if ln.strip() and ln not in text]
        for ln in missing:
            print("missing from %s: %s" % (args.check, ln))
        print("check: %d lines, %d missing" % (len([l for l in out if l.strip()]), len(missing)))
        return 1 if missing else 0
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
