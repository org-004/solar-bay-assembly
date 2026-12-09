"""A lighter rail arm for line M (task 390): load, reach, seconds and kilograms on paper.

  python3 -I docs/rover-cell-rail-arm/rail_arm.py            # every table of the README
  python3 -I docs/rover-cell-rail-arm/rail_arm.py --check docs/rover-cell-rail-arm/README.md

What it does, from the repository alone (no planner, no physics):

  * R2 poses: the rail arms' take and set poses of line M's committed plans (both bay sizes),
    put through the KR 20's forward kinematics read from models/kr20_r1810_2.xml, give the flange,
    the tool axis and the wrist centre relative to each arm's base.
  * R2 load: the 850 mm rail (5.12 kg, 0.288 kg m2 about its centre across, parts.md / run 289)
    under a gripper of mass m and length L (flange to grip face) as a box: mass, the load's centre
    from the flange (Lz), its inertia about its own centre (KUKA's rated inertia) and about the
    wrist axes A5 / A6 (the other makers' allowable moments and inertias). The largest gripper
    each arm allows, at today's 120 mm and at a short 80 mm gripper.
  * R2 reach: each arm's wrist centre against a two-link reach (shoulder offset a1 and height d1,
    then a2 and the forearm to the wrist), at today's bases and, if short, the base moved toward
    the tube (the magazine moving with it) and the base height that balances both points.
  * R3 seconds: every rail-arm motion segment of the plans, its planned time and its joint-speed
    bound sum_k max_j |dq_j| / v_j along its waypoints; a candidate's speed-scaled time is the
    planned time x its bound / the KR 20's, worst rail cycle against the stop's idle.
  * R3 kilograms: the rail arms' rows (arm, controller, pendant, cables, gripper), and skid a with
    its pedestals re-sized by docs/rover-cell-skids/skid.py's rule (run 381) with the candidate's
    mass, payload, reach and footprint in place of the KR 20's.

Basis of each figure: published (a maker's figure, URL in ARMS / GRIPPERS), derived (computed here),
ours (an estimate with its reasoning).
"""
import argparse
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAYOUT = "rover_cell_line_m"
PLANS = ("rover_cell_line_m", "rover_cell_line_m_m8")
G = 9.81

# --- the rail (parts.md; run 287 / 289) --------------------------------------------------------------
RAIL_KG = 5.12          # with strap, pins and bolt (run 287, published in parts.md: derived)
RAIL_J = 0.288          # kg m2 about its centre, across the rail (run 289, derived)
RAIL_C = 0.040          # m from the grip face (the hat's crown) down to the rail's centre (ours: hat 80 high)
IDLE = {"rail_arm_0": 7.47, "rail_arm_1": 9.14}  # s a stop (docs/rover-cell-line-m/README.md)

# --- grippers ------------------------------------------------------------------------------------------
# today's: run 289's ceiling for the KR 20 (10 kg, 120 mm, 150 x 120), the scorecard's 10 kg (ours).
GRIP_TODAY = dict(name="today's rail gripper (run 289's ceiling, ours)", kg=10.0, L=0.120, a=0.150, b=0.120)
# a light one: an electric parallel gripper with form-fit fingers under the hat's two flanges (ours,
# on the published body named in GRIPPERS); its length is the body plus fingers.
GRIPPERS = []   # filled below with published grippers

# --- arms ----------------------------------------------------------------------------------------------
# key: maker, model, mass kg, rated payload kg, limits, reach m, repeat mm, speeds deg/s, controller and kg,
# URL, and the geometry the reach check needs: a1 (shoulder ahead of A1), d1 (shoulder above the
# mounting face), a2 (upper arm), a3 (forearm offset), d4 (forearm to the wrist centre), d6 (wrist centre
# to the flange). Limits are what the maker publishes: either KUKA's rated load inertia about the load's
# centre with its payload diagram (j_cog, lz), or wrist moments (N m) and inertias (kg m2) about A5 / A6.
ARMS = []


def arm(**k):
    ARMS.append(k)
    return k


# --- forward kinematics of the KR 20 (models/kr20_r1810_2.xml) -----------------------------------------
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


def _qm(w, x, y, z):
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def kr20_chain():
    xml = open(os.path.join(REPO, "models", "kr20_r1810_2.xml")).read()
    chain = []
    for n in ["arm_link_%d" % i for i in range(1, 7)] + ["arm_flange"]:
        attrs = re.search(r'<body name="%s"([^>]*)>' % n, xml).group(1)
        pos = [float(v) for v in re.search(r'pos="([^"]*)"', attrs).group(1).split()] if "pos=" in attrs else [0.0] * 3
        rot = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        if "axisangle" in attrs:
            v = [float(t) for t in re.search(r'axisangle="([^"]*)"', attrs).group(1).split()]
            rot = _aa(v[:3], v[3])
        if "quat=" in attrs:
            rot = _qm(*[float(t) for t in re.search(r'quat="([^"]*)"', attrs).group(1).split()])
        chain.append((pos, rot))
    return chain


CHAIN = None


def fk(q):
    """Flange position, wrist centre (A5's origin) and tool axis, relative to the base, for KUKA angles."""
    global CHAIN
    CHAIN = CHAIN or kr20_chain()
    p, r, pts = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], []
    for i, (pos, rot) in enumerate(CHAIN):
        d = _mv(r, pos)
        p = [p[k] + d[k] for k in range(3)]
        r = _mm(r, rot)
        if i < 6:
            r = _mm(r, _aa([0, 0, 1], q[i]))
        pts.append(p)
    return pts[-1], pts[4], [r[0][2], r[1][2], r[2][2]]


def load_plans():
    lay = json.load(open(os.path.join(REPO, "rover_cell", "layouts", LAYOUT + ".json")))
    bases = {a["name"]: a["base_pos"] for a in lay["arms"] if a["name"].startswith("rail_arm")}
    plans = {p: json.load(open(os.path.join(REPO, "rover_cell", "plans", p + ".json"))) for p in PLANS}
    return lay, bases, plans


def poses(bases, plans):
    """Every take / set work pose (and the ends of its approach and retreat legs) of each rail arm,
    relative to its base: dict kind -> list of (flange, wrist, tool, q)."""
    out = {"take": [], "set": []}
    for plan in plans.values():
        for a in plan["arms"]:
            if a["name"] not in bases:
                continue
            segs = a["segments"]
            kind = None
            for s in segs:
                if s["kind"] == "move":
                    kind = "take" if s["to"].startswith("rail_take") else "set" if s["to"].startswith("rail_set") else None
                if kind and s["kind"] in ("approach", "work", "retreat"):
                    for q in (s["path"][0], s["path"][-1]):
                        f, w, t = fk(q[:6])
                        out[kind].append((f, w, t, q[:6], a["name"]))
    return out


def need(pose_list):
    """The farthest the wrist centre and the flange sit from the base: radius from A1, height."""
    worst = None
    for f, w, t, q, name in pose_list:
        r = math.hypot(f[0], f[1])
        key = (r, f[2])
        if worst is None or r > worst["r"]:
            worst = dict(r=r, z=f[2], tool=t, name=name, q=q)
    return worst


# --- R2 load ---------------------------------------------------------------------------------------------
def load_of(g_kg, g_len, a=0.150, b=0.120):
    """Rail + gripper: mass, centre from the flange (Lz), inertia about the load's centre across the
    rail (KUKA's rated inertia), and about the flange axis (A6)."""
    m = RAIL_KG + g_kg
    zr, zg = g_len + RAIL_C, g_len / 2.0
    lz = (RAIL_KG * zr + g_kg * zg) / m
    j_g_across = g_kg * (b * b + g_len * g_len) / 12.0     # the gripper as a box (ours)
    j_g_axis = g_kg * (a * a + b * b) / 12.0
    j_cog = RAIL_J + j_g_across + RAIL_KG * (zr - lz) ** 2 + g_kg * (zg - lz) ** 2
    j_axis = RAIL_J + j_g_axis
    return dict(m=m, lz=lz, j_cog=j_cog, j_axis=j_axis)


def load_check(arm_, g_kg, g_len):
    """Each published limit's use (fraction) for this gripper; the largest of them binds."""
    ld = load_of(g_kg, g_len)
    use = {"payload": ld["m"] / arm_["payload"]}
    if arm_.get("j_cog"):
        use["inertia (about the load's centre)"] = ld["j_cog"] / arm_["j_cog"]
    if arm_.get("lz"):  # KUKA's payload diagram: (kg, Lz on the axis) curves; the lightest curve at or above the load
        curve = [c for c in arm_["lz"] if c[0] >= ld["m"] - 1e-9]
        use["Lz (payload diagram)"] = ld["lz"] / curve[0][1] if curve else 99.0
    d6 = arm_["d6"]
    if arm_.get("m5"):
        use["A5 moment"] = ld["m"] * G * (d6 + ld["lz"]) / arm_["m5"]
    if arm_.get("j5"):
        use["A5 inertia"] = (ld["j_cog"] + ld["m"] * (d6 + ld["lz"]) ** 2) / arm_["j5"]
    if arm_.get("j6"):
        use["A6 inertia"] = ld["j_axis"] / arm_["j6"]
    if arm_.get("ur"):  # UR: static torque of the load at wrist 1 (lever d5, tool down) against its peak
        use["wrist 1 torque (static, of peak)"] = (ld["m"] * G * arm_["ur"]["d5"]) / arm_["peak"][3]
    binds = max(use, key=use.get)
    return dict(use=use, binds=binds, worst=use[binds], ld=ld)


def max_gripper(arm_, g_len):
    """The heaviest gripper of length g_len the arm's published limits allow, kg (0.1 kg steps); -1 if
    the rail alone is too much."""
    best = -1.0
    for i in range(0, 401):
        kg = i * 0.1
        if load_check(arm_, kg, g_len)["worst"] <= 1.0 + 1e-9:
            best = kg
    return best


# --- R2 reach ---------------------------------------------------------------------------------------------
def wrist_of(flange, tool, d6):
    return [flange[k] - d6 * tool[k] for k in range(3)]


def reach_use(arm_, wrist):
    """Wrist centre distance from the shoulder over the arm's longest (a2 + forearm), and the height."""
    r = math.hypot(wrist[0], wrist[1]) - arm_["a1"]
    z = wrist[2] - arm_["d1"]
    l3 = math.hypot(arm_["a3"], arm_["d4"])
    return math.hypot(r, z) / (arm_["a2"] + l3)


def reach_case(arm_, take, set_, dx=0.0, dz=0.0):
    """Reach use at take and set when the base moves dx toward the tube (the magazine moves with it,
    so the take stays where it is relative to the base) and dz up."""
    wt = wrist_of(take["f"], take["t"], arm_["d6"])
    ws = wrist_of(set_["f"], set_["t"], arm_["d6"])
    wt = [wt[0], wt[1], wt[2] - dz]
    ws = [ws[0] - dx, ws[1], ws[2] - dz]
    return reach_use(arm_, wt), reach_use(arm_, ws)


REACH_MAX = 0.95  # of the stretched length: room off the elbow's singularity for the approach (ours)


def base_needed(arm_, take, set_):
    """Today's base (x -1.3, z 1.10): reach use; else the least move toward the tube and the base
    height (0.80-1.40 m) that bring both under REACH_MAX."""
    t0, s0 = reach_case(arm_, take, set_)
    if max(t0, s0) <= REACH_MAX:
        return dict(dx=0.0, dz=0.0, take=t0, set=s0, ok=True)
    best = None
    for ix in range(0, 61):
        dx = 0.01 * ix
        for iz in range(-30, 31):
            dz = 0.01 * iz
            t, s = reach_case(arm_, take, set_, dx, dz)
            if max(t, s) <= REACH_MAX:
                cand = (dx, abs(dz), dz, t, s)
                if best is None or cand[:2] < best[:2]:
                    best = cand
        if best is not None:
            break
    if best is None:
        return dict(dx=None, dz=None, take=t0, set=s0, ok=False)
    return dict(dx=best[0], dz=best[2], take=best[3], set=best[4], ok=False)


# --- R3 seconds -----------------------------------------------------------------------------------------------
def motion(plans, names):
    """Per rail cycle (move to a take .. move back to wait): planned motion time and its joint-speed
    bound with each arm's speeds (a dict key -> speeds)."""
    cycles = []
    for pname, plan in plans.items():
        for a in plan["arms"]:
            if not a["name"].startswith("rail_arm"):
                continue
            cur = None
            for s in a["segments"]:
                if s["kind"] == "move" and s["to"].startswith("rail_take"):
                    cur = dict(plan=pname, arm=a["name"], to=s["to"], planned=0.0, bound={k: 0.0 for k in names},
                               p_set=0.0, b_set={k: 0.0 for k in names})
                    cycles.append(cur)
                if s["kind"] == "move":
                    on_chain = s["to"].startswith("rail_set")
                if cur is None or s["kind"] not in ("move", "approach", "retreat"):
                    continue
                cur["planned"] += s["t1"] - s["t0"]
                chain = on_chain and s["kind"] in ("move", "approach")
                if chain:
                    cur["p_set"] += s["t1"] - s["t0"]
                path = [q[:6] for q in s["path"]]
                for key, v in names.items():
                    b = 0.0
                    for q0, q1 in zip(path, path[1:]):
                        b += max(abs(q1[j] - q0[j]) / math.radians(v[j]) for j in range(6))
                    cur["bound"][key] += b
                    if chain:
                        cur["b_set"][key] += b
    return cycles


def seg_bound(s, v):
    path = [q[:6] for q in s["path"]]
    return sum(max(abs(q1[j] - q0[j]) / math.radians(v[j]) for j in range(6)) for q0, q1 in zip(path, path[1:]))


def chain_delay(plans, v, v0, floor=False):
    """What slower rail-arm moves do to the stop, from the plans' own sequence: walking each rail arm's
    segments, every motion segment adds planned x (its bound with speeds v / with the KR 20's v0 - 1);
    a wait for the tube (not a hold for a bolt) absorbs up to its length; what is left at a set's work
    delays that rail's strap bolt, and the stage lengthens by what exceeds the bolt's slack to the
    tube's next move (or the bay's release). floor: a segment adds only what its bound with v exceeds
    its planned time (the arm as quick as the KR 20 wherever its speeds allow). Returns the plans' total lengthening, s, and the modules."""
    total, modules, worst = 0.0, 0, 0.0
    for plan in plans.values():
        stage_ends = sorted(e["t0"] for e in plan["events"] if e["kind"] in ("transfer", "release"))
        bolt_end = {}
        for st in plan["steps"]:
            if st["what"].startswith("bolt rail"):
                bolt_end[(st["bay"], st["what"])] = st["end"]
        per_stage = {}
        for a in plan["arms"]:
            if not a["name"].startswith("rail_arm"):
                continue
            acc, rail = 0.0, None
            for sg in a["segments"]:
                if sg["kind"] == "wait":
                    if not sg["reason"].startswith("for step"):
                        acc = max(0.0, acc - (sg["t1"] - sg["t0"]))
                    continue
                if sg["kind"] == "move" and sg["to"].startswith("rail_set"):
                    rail = sg["to"].split()[1]
                if sg["kind"] in ("move", "approach", "retreat"):
                    b0 = seg_bound(sg, v0)
                    dt = sg["t1"] - sg["t0"]
                    if floor:
                        acc += max(0.0, seg_bound(sg, v) - dt)
                    elif b0 > 1e-9:
                        acc += dt * (seg_bound(sg, v) / b0 - 1.0)
                if sg["kind"] == "work" and rail is not None and sg["t0"] > 0:
                    # the set's work: find its bolt and the stage end after it
                    bays = [k for k in bolt_end if k[1] == "bolt rail " + rail]
                    end = min((bolt_end[k] for k in bays if bolt_end[k] >= sg["t0"]), default=None)
                    if end is not None:
                        nxt = min((t for t in stage_ends if t >= end - 1e-6), default=end)
                        late = max(0.0, acc - (nxt - end))
                        per_stage[nxt] = max(per_stage.get(nxt, 0.0), late)
                        worst = max(worst, late)
                    rail = None
        total += sum(per_stage.values())
        modules += plan["bays"] * json.load(open(os.path.join(REPO, "rover_cell", "layouts", plan["layout"] + ".json"))).get("bay_modules", 9)
    return total, modules, worst


# --- R3 kilograms -----------------------------------------------------------------------------------------------
def skid_module():
    spec = importlib.util.spec_from_file_location("skid", os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rows_kg(arm_, grip_kg):
    """One rail arm's own rows (the scorecard's form): arm, controller, pendant, cables, gripper."""
    return dict(arm=arm_["mass"], controller=arm_["ctrl_kg"], pendant=arm_["pendant_kg"],
                cables=arm_["cable_kg"], gripper=grip_kg)


def skid_a(sk, lay, arm_=None, delta_rows=0.0, dz=0.0):
    """Skid a + its pedestals by skid.py's rule (381's allowables, pad 100), with the rail arms as arm_."""
    lay = json.loads(json.dumps(lay))
    sk.adopt_381(LAYOUT)
    for c in sk.CLASSES:
        models = {x["model"] for x in lay["arms"] if x["name"].startswith(c["prefix"])}
        if len(models) == 1:
            c["model"] = models.pop()
    old_rows_load = sk.rows_load
    if arm_ is not None:
        key = "cand_" + arm_["key"]
        sk.ARMS[key] = dict(mass=arm_["mass"], payload=arm_["payload_max"], reach=arm_["reach"],
                            foot=arm_["foot"], plate=0.020)
        for a in lay["arms"]:
            if a["name"].startswith("rail_arm"):
                a["model"] = key
                a["base_pos"] = [a["base_pos"][0], a["base_pos"][1], a["base_pos"][2] + dz]
        sk.rows_load = lambda name, rack: old_rows_load(name, rack) + (delta_rows if rack == "a" else 0.0)
    sk._PEDS.clear()
    try:
        d = sk.best_design(lay, LAYOUT, "a")
    finally:
        sk.rows_load = old_rows_load
        for c in sk.CLASSES:
            if c["key"] == "rail":
                c["model"] = "kr20_r1810_2"
    return d


# --- the arms' published data ---------------------------------------------------------------------------------
KUKA_KR20 = "https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf"
KUKA_NANO_DS = "https://www.hellopro.fr//documentation/pdf_prod/6/1/5/2821779_82fba2226a95fb2fe5f1ed94fd13754a_8992516.pdf"
KUKA_NANO_BR = "https://making.com/wp-content/uploads/2024/09/KUKA_6208_brochure.pdf"
KUKA_KR10 = "https://hci.rwth-aachen.de/files/200311-KUKA-KR-10-R1100-2-Industrial-Robot-Specs-0000290003_EN.pdf"
KRC5 = "https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf"
KRC5M = "https://icdn.tradew.com/file/201606/1569362/pdf/7410931.pdf"
FANUC_CAT = "https://www.fanuc.com/fin/id/product/catalog/RM-10iD(E)-04.pdf"
FANUC_M10 = "https://www.fanucamerica.com/products/robot/m-10-12-14d"
FANUC_M20 = "https://www.fanucamerica.com/products/robots/series/m-20/m-20id-25"
FANUC_MINI = "https://www.fanuc.eu/eu-en/accessory/controller/r-30ib-mini-plus"
YAS_GP12 = "https://www.motoman.com/getmedia/1d6a21d4-3984-46d7-9159-eb08fedb2ac3/GP12.pdf.aspx"
YAS_GP25 = "https://www.motoman.com/getmedia/ee9262e6-e35f-4efd-b071-163c2cae822b/GP25.pdf.aspx"
YAS_GP7 = "https://www.motoman.com/getmedia/1a40ce78-99c3-4e43-bbce-b9318263f464/GP7_GP8.pdf.aspx"
YAS_MICRO = "https://www.yaskawaindia.in/admin/uploads/products/Datasheet_YRC1000micro.pdf"
ABB_1300 = "https://search.abb.com/library/Download.aspx?DocumentID=3HAC070393-001&LanguageCode=en&DocumentPartId=&Action=Launch"
ABB_C30 = "https://search.abb.com/library/Download.aspx?DocumentID=3HAC065034-001&LanguageCode=en&DocumentPartId=&Action=Launch"
ST_TX2 = "https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-90-6-axis-product-data-sheet-EN.pdf"
ST_LEAF = "https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-robot-range-product-leaflet-EN.pdf"
KAWA_10 = "https://kawasakirobotics.com/uploads/sites/2/2022/01/specifications_robots_small-medium-payload-robots_rs_rs010n_en_01_2021.pdf"
KAWA_13 = "https://kawasakirobotics.com/uploads/sites/2/2022/01/specifications_robots_small-medium-payload-robots_rs_rs013n_zh-cn_01_2021.pdf"
UR20_DS = "https://www.universal-robots.com/manuals/latest/en/datasheets/ur20/"
UR15_DS = "https://www.universal-robots.com/manuals/latest/en/datasheets/ur15/"
UR10_DS = "https://www.universal-robots.com/manuals/latest/en/datasheets/ur10e/"
UR_TQ = "https://www.universal-robots.com/articles/ur/robot-care-maintenance/max-joint-torques-ur20/"
UR_DESC = "https://github.com/UniversalRobots/Universal_Robots_ROS2_Description (config/<arm>/joint_limits.yaml, default_kinematics.yaml, physical_parameters.yaml)"

# Geometry for the reach check: a1/d1/a2/a3/d4/d6 of the KR 20 from models/kr20_r1810_2.xml; the URs'
# from UR's published DH (default_kinematics.yaml); for the others "gen": d1 0.45, a1 0.15 (ours, the
# class's usual shoulder) and the rest of the published reach as one straight arm, d6 0.10 (ours;
# ABB's 0.0985 is published in its A5 formula).


def gen(reach, d6=0.10):
    return dict(a1=0.15, d1=0.45, a2=(reach - 0.15) * 0.5, a3=0.0, d4=(reach - 0.15) * 0.5, d6=d6, geo="ours")


arm(key="kr20", maker="KUKA", model="KR 20 R1810-2 (today)", mass=255.0, payload=20.0, payload_max=23.9,
    limits="rated load inertia 0.36 kg m2 (P KUKA Spez KR CYBERTECH-2, run 289)", j_cog=0.36, lz=[(16.0, 0.259), (20.0, 0.178)],
    reach=1.813, repeat="±0.04", speeds=[200, 175, 190, 430, 430, 630], ctrl="KR C5", ctrl_kg=22.0, pendant_kg=1.1,
    cable_kg=15.0, url=KUKA_KR20 + " ; " + KRC5, model_route="in the catalogue: URDF (kroshu) + $robcor.dat of KR 16 x1.407",
    foot=0.4305, a1=0.16, d1=0.52, a2=0.78, a3=0.15, d4=0.86, d6=0.153, geo="models/kr20_r1810_2.xml")
arm(key="kr10_1440", maker="KUKA", model="KR 10 R1440-2 (KR CYBERTECH nano)", mass=153.0, payload=10.0, payload_max=14.3,
    limits="rated payload 10 kg (max 14.3); load inertia not on the data sheet", reach=1.44, repeat="±0.04",
    speeds=[220, 210, 270, 381, 311, 472], ctrl="KR C5 (or KR C5 micro)", ctrl_kg=22.0, pendant_kg=1.1, cable_kg=15.0,
    url=KUKA_NANO_DS + " ; " + KUKA_NANO_BR, model_route="no URDF in kroshu/kuka_robot_descriptions; no $robcor.dat published",
    foot=0.32, **gen(1.44))
arm(key="kr10_1100", maker="KUKA", model="KR 10 R1100-2 (KR AGILUS, our nut arm)", mass=55.0, payload=5.0, payload_max=11.1,
    limits="rated 5 kg; payload curves 6-10.5 kg read by run 332 (10 kg at Lz 0.111 on axis)",
    lz=[(6.0, 0.245), (7.0, 0.196), (8.0, 0.155), (9.0, 0.133), (10.0, 0.111), (10.5, 0.074)],
    reach=1.101, repeat="±0.02", speeds=[300, 225, 330, 360, 360, 433], ctrl="KR C5 micro", ctrl_kg=9.8, pendant_kg=1.1,
    cable_kg=8.0, url=KUKA_KR10 + " ; " + KRC5M, model_route="in the catalogue (URDF + $robcor.dat of KR 10 sixx)",
    foot=0.208, **gen(1.101))
arm(key="m10id12", maker="FANUC", model="M-10iD/12", mass=145.0, payload=12.0, payload_max=12.0,
    limits="J5 26 N m / 0.90 kg m2, J6 11 N m / 0.30 kg m2", m5=26.0, j5=0.90, j6=0.30,
    reach=1.441, repeat="±0.02", speeds=[260, 240, 260, 430, 450, 720], ctrl="R-30iB Mini Plus", ctrl_kg=19.0,
    pendant_kg=1.1, cable_kg=15.0, url=FANUC_M10 + " ; " + FANUC_CAT + " ; " + FANUC_MINI,
    model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.30, **gen(1.441))
arm(key="m20id25", maker="FANUC", model="M-20iD/25", mass=250.0, payload=25.0, payload_max=25.0,
    limits="J5 52 N m / 2.4 kg m2, J6 32 N m / 1.2 kg m2", m5=52.0, j5=2.4, j6=1.2, reach=1.831, repeat="±0.02",
    speeds=[210, 210, 265, 420, 420, 720], ctrl="R-30iB Plus (mass not read)", ctrl_kg=None, pendant_kg=1.1, cable_kg=15.0,
    url=FANUC_M20, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.40, **gen(1.831))
arm(key="gp12", maker="Yaskawa", model="GP12", mass=150.0, payload=12.0, payload_max=12.0,
    limits="T 22 N m / 0.65 kg m2, B (J5) 22 / 0.65, T (J6) 9.8 N m / 0.17 kg m2", m5=22.0, j5=0.65, j6=0.17,
    reach=1.44, repeat="±0.02", speeds=[260, 230, 260, 470, 470, 700], ctrl="YRC1000micro", ctrl_kg=10.5,
    pendant_kg=1.1, cable_kg=15.0, url=YAS_GP12 + " ; " + YAS_MICRO, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only",
    foot=0.30, **gen(1.44))
arm(key="gp25", maker="Yaskawa", model="GP25", mass=250.0, payload=25.0, payload_max=25.0,
    limits="J5 52 N m / 2.3 kg m2, J6 32 N m / 1.2 kg m2", m5=52.0, j5=2.3, j6=1.2, reach=1.73, repeat="±0.02",
    speeds=[210, 210, 265, 420, 420, 885], ctrl="YRC1000micro", ctrl_kg=10.5, pendant_kg=1.1, cable_kg=15.0,
    url=YAS_GP25, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.40, **gen(1.73))
arm(key="gp7", maker="Yaskawa", model="GP7", mass=34.0, payload=7.0, payload_max=7.0,
    limits="J5 17 N m / 0.5 kg m2, J6 10 N m / 0.2 kg m2", m5=17.0, j5=0.5, j6=0.2, reach=0.927, repeat="±0.01",
    speeds=[375, 315, 410, 550, 550, 1000], ctrl="YRC1000micro", ctrl_kg=10.5, pendant_kg=1.1, cable_kg=8.0,
    url=YAS_GP7, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.20, **gen(0.927))
arm(key="irb1300", maker="ABB", model="IRB 1300-12/1.4", mass=79.0, payload=12.0, payload_max=12.0,
    limits="A5 23.5 N m / Ja5 0.62 kg m2, A6 9 N m / Ja6 0.20 kg m2 (reference; RobotLoad decides)", m5=23.5, j5=0.62,
    j6=0.20, reach=1.40, repeat="RP 0.04", speeds=[280, 180, 250, 500, 415, 720], ctrl="OmniCore C30", ctrl_kg=25.0,
    pendant_kg=1.1, cable_kg=15.0, url=ABB_1300 + " ; " + ABB_C30, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only",
    foot=0.25, **gen(1.40, d6=0.0985))
arm(key="tx2_90xl", maker="Stäubli", model="TX2-90XL", mass=119.0, payload=7.0, payload_max=7.0,
    limits="J5 1.0 kg m2, J6 0.15 kg m2 (moments not read)", j5=1.0, j6=0.15, reach=1.45, repeat="±0.02",
    speeds=[330, 350, 410, 540, 475, 760], ctrl="CS9 MP (our reading)", ctrl_kg=44.0, pendant_kg=1.3, cable_kg=15.0,
    url=ST_TX2 + " ; " + ST_LEAF, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.30, **gen(1.45))
arm(key="tx2_90l", maker="Stäubli", model="TX2-90L", mass=117.0, payload=12.0, payload_max=12.0,
    limits="J5 1.25 kg m2, J6 0.20 kg m2 (moments not read)", j5=1.25, j6=0.20, reach=1.20, repeat="±0.02",
    speeds=[345, 340, 420, 540, 475, 760], ctrl="CS9 MP (our reading)", ctrl_kg=44.0, pendant_kg=1.3, cable_kg=15.0,
    url=ST_TX2 + " ; " + ST_LEAF, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.30, **gen(1.20))
arm(key="rs010n", maker="Kawasaki", model="RS010N", mass=150.0, payload=10.0, payload_max=10.0,
    limits="JT5 22 N m / 0.7 kg m2, JT6 10 N m / 0.2 kg m2", m5=22.0, j5=0.7, j6=0.2, reach=1.45, repeat="±0.03",
    speeds=[250, 250, 215, 365, 380, 700], ctrl="F60 (mass not read)", ctrl_kg=None, pendant_kg=1.1, cable_kg=15.0,
    url=KAWA_10, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.30, **gen(1.45))
arm(key="rs013n", maker="Kawasaki", model="RS013N", mass=170.0, payload=13.0, payload_max=13.0,
    limits="JT5 26 N m / 0.9 kg m2, JT6 10 N m / 0.3 kg m2", m5=26.0, j5=0.9, j6=0.3, reach=1.46, repeat="±0.03",
    speeds=[265, 250, 265, 475, 475, 730], ctrl="F60 (mass not read)", ctrl_kg=None, pendant_kg=1.1, cable_kg=15.0,
    url=KAWA_13, model_route="no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only", foot=0.30, **gen(1.46))
arm(key="ur10e", maker="Universal Robots", model="UR10e", mass=33.3, payload=12.5, payload_max=12.5,
    limits="payload vs CoG chart (not read); peak torques 330/330/150/54/54/54 N m", reach=1.30, repeat="±0.05",
    speeds=[120, 120, 180, 180, 180, 180], ctrl="UR control box", ctrl_kg=12.0, pendant_kg=1.8, cable_kg=15.0,
    url=UR10_DS + " ; " + UR_DESC, model_route="published: DH, link masses and CoMs, peak torques (UR article; ur_description)",
    foot=0.19, peak=[330, 330, 150, 54, 54, 54], ur=dict(d1=0.1807, a2=0.6127, a3=0.57155, d4=0.17415, d5=0.11985, d6=0.11655),
    a1=0.0, d1=0.1807, a2=0.6127, a3=0.0, d4=0.57155, d6=0.11655, geo="UR DH (published)")
arm(key="ur15", maker="Universal Robots", model="UR15", mass=40.7, payload=17.5, payload_max=17.5,
    limits="17.5 kg with boundary conditions; peak torques 433/433/204/70/70/70 N m (ur_description)", reach=1.30,
    repeat="±0.05", speeds=[180, 180, 240, 300, 300, 300], ctrl="UR control box", ctrl_kg=12.0, pendant_kg=1.8, cable_kg=15.0,
    url=UR15_DS + " ; " + UR_DESC, model_route="ur_description: DH, link masses, effort limits (not in UR's torque article)",
    foot=0.19, peak=[433, 433, 204, 70, 70, 70], ur=dict(d1=0.2186, a2=0.6475, a3=0.5164, d4=0.1824, d5=0.1361, d6=0.1434),
    a1=0.0, d1=0.2186, a2=0.6475, a3=0.0, d4=0.5164, d6=0.1434, geo="UR DH (published)")
arm(key="ur20", maker="Universal Robots", model="UR20", mass=64.0, payload=20.0, payload_max=25.0,
    limits="20 kg (25 with boundary conditions); peak torques 738/738/433/107/107/107 N m (UR article, sizes 5/5/4/2.5)",
    reach=1.75, repeat="±0.1", speeds=[120, 120, 150, 210, 210, 210], ctrl="UR control box", ctrl_kg=12.0,
    pendant_kg=1.8, cable_kg=15.0, url=UR20_DS + " ; " + UR_TQ + " ; " + UR_DESC,
    model_route="published: DH, link masses, CoMs and inertias (UR DH article; ur_description, BSD-3), peak torques (UR article)",
    foot=0.245, peak=[738, 738, 433, 107, 107, 107], ur=dict(d1=0.2363, a2=0.862, a3=0.7287, d4=0.201, d5=0.1593, d6=0.1543),
    a1=0.0, d1=0.2363, a2=0.862, a3=0.0, d4=0.7287, d6=0.1543, geo="UR DH (published)")

LIGHT_GRIP = dict(kg=1.5, L=0.150, a=0.10, b=0.06, what="Robotiq Hand-E 1.0 kg (published, 7 kg payload, 20-185 N; "
                  "https://robotiq.com/products/hand-e-adaptive-robot-gripper) + form-fit fingers and adapter 0.5 kg "
                  "(ours); 150 mm flange to grip face and 100 x 60 mm (ours)")


def ur_wrist(arm_, f, t):
    """UR, tool down: wrist 1's point is d6 above the flange, d5 inward, d4 to the side (UR's DH)."""
    u = arm_["ur"]
    r = math.hypot(f[0], f[1])
    rho = math.sqrt(max(r * r - u["d4"] ** 2, 0.0)) - u["d5"]
    return rho, f[2] + u["d6"]


def reach_use2(arm_, f, t, dx=0.0, dz=0.0):
    f = [f[0] - dx, f[1], f[2] - dz]
    if arm_.get("ur"):
        rho, z = ur_wrist(arm_, f, t)
        return math.hypot(rho, z - arm_["ur"]["d1"]) / (arm_["ur"]["a2"] + arm_["ur"]["a3"])
    return reach_use(arm_, wrist_of(f, t, arm_["d6"]))


def base_for(arm_, take, set_):
    """Reach use at today's base; else the base height change (±0.60 m, then up to 0.30 m toward the
    tube with the magazine following) that brings both under REACH_MAX, least change first."""
    def uses(dx, dz):
        return reach_use2(arm_, take["f"], take["t"], 0.0, dz), reach_use2(arm_, set_["f"], set_["t"], dx, dz)
    t0, s0 = uses(0.0, 0.0)
    if max(t0, s0) <= REACH_MAX:
        return dict(dx=0.0, dz=0.0, take=t0, set=s0, ok=True)
    for ix in range(0, 31):
        dx = 0.01 * ix
        found = None
        for iz in sorted(range(-60, 61), key=abs):
            t, s = uses(dx, 0.01 * iz)
            if max(t, s) <= REACH_MAX:
                found = dict(dx=dx, dz=0.01 * iz, take=t, set=s, ok=False)
                break
        if found:
            return found
    return dict(dx=None, dz=None, take=t0, set=s0, ok=False)


def ur_static(arm_, f, t, ld):
    """UR: static joint torques (shoulder, elbow, wrist 1) at a tool-down pose from UR's published link
    masses and centres (ur_description physical_parameters, UR20 only), elbow up, against peak."""
    u = arm_["ur"]
    rho, zw = ur_wrist(arm_, f, t)
    x, z = rho, zw - u["d1"]
    l1, l2 = u["a2"], u["a3"]
    c3 = (x * x + z * z - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q3 = -math.acos(max(-1.0, min(1.0, c3)))           # elbow up
    q2 = math.atan2(z, x) - math.atan2(l2 * math.sin(q3), l1 + l2 * math.cos(q3))
    ex = l1 * math.cos(q2)
    # UR20 masses and centres (physical_parameters.yaml): upper arm 29.632 at 0.5226 from the shoulder
    # along the arm, forearm 7.879 at 0.3234 from the elbow, wrists 1-3 7.106 at wrist 1, load at d5 beyond.
    m_ua, m_fa, m_w = 29.632, 7.879, 3.054 + 3.126 + 0.926
    xua = 0.5226 * math.cos(q2)
    xfa = ex + 0.3234 * (x - ex) / l2
    xl = x + u["d5"]
    shoulder = G * (m_ua * xua + m_fa * xfa + m_w * x + ld["m"] * xl)
    elbow = G * (m_fa * (xfa - ex) + m_w * (x - ex) + ld["m"] * (xl - ex))
    wrist1 = G * (ld["m"] * u["d5"] + 3.126 * u["d5"] * 0.5)
    pk = arm_["peak"]
    return dict(shoulder=shoulder / pk[1], elbow=elbow / pk[2], wrist1=wrist1 / pk[3])


# --- the report ---------------------------------------------------------------------------------------------------------
def fmt(v, f="%.1f"):
    return "—" if v is None else f % v


def tables():
    lay, bases, plans = load_plans()
    ps = poses(bases, plans)
    take, set_ = need(ps["take"]), need(ps["set"])
    take = dict(f=[take["r"], 0.0, take["z"]], t=[0.0, 0.0, -1.0], r=take["r"], z=take["z"])
    set_ = dict(f=[set_["r"], 0.0, set_["z"]], t=[0.0, 0.0, -1.0], r=set_["r"], z=set_["z"])
    out = []
    out += ["<!-- poses -->",
            "| Point (both rail arms, both bay sizes) | Flange from the base: out, up (m) | Tool axis |",
            "|---|---|---|",
            "| take (magazine), farthest | %.3f, %.3f | straight down |" % (take["r"], take["z"]),
            "| set (on the tube), farthest | %.3f, %.3f | straight down |" % (set_["r"], set_["z"]), ""]
    # R1
    out += ["<!-- r1 -->",
            "| Maker | Arm | Mass kg | Payload kg (max) | Wrist limits as published | Reach m | Repeat. mm | Speeds A1-A6 °/s | Controller, kg | Model / torques | Source |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in ARMS:
        out.append("| %s | %s | %.1f | %.1f (%.1f) | %s | %.3f | %s | %s | %s, %s | %s | %s |" % (
            a["maker"], a["model"], a["mass"], a["payload"], a["payload_max"], a["limits"], a["reach"], a["repeat"],
            "/".join("%d" % v for v in a["speeds"]), a["ctrl"].strip(), fmt(a["ctrl_kg"]), a["model_route"], a["url"]))
    # R2
    out += ["", "<!-- r2 -->",
            "| Arm | Today's gripper (10 kg, 120 mm): binds, use | Largest gripper at 120 mm, kg | Light gripper (1.5 kg, 150 mm): binds, use | Reach use at today's base, take / set | Base needed (toward tube, height change) m |",
            "|---|---|---|---|---|---|"]
    r2 = {}
    for a in ARMS:
        c0 = load_check(a, GRIP_TODAY["kg"], GRIP_TODAY["L"])
        c1 = load_check(a, LIGHT_GRIP["kg"], LIGHT_GRIP["L"])
        mg = max_gripper(a, GRIP_TODAY["L"])
        b = base_for(a, take, set_)
        r2[a["key"]] = dict(c0=c0, c1=c1, mg=mg, b=b)
        base = "today's (x -1.30, z 1.10)" if b["ok"] else ("none within 0.30 m / ±0.60 m" if b["dx"] is None else
                                                            "%+.2f, %+.2f" % (b["dx"], b["dz"]))
        out.append("| %s | %s %.2f | %s | %s %.2f | %.2f / %.2f | %s |" % (
            a["model"], c0["binds"], c0["worst"], "rail alone too much" if mg < 0 else "%.1f" % mg,
            c1["binds"], c1["worst"], b["take"], b["set"], base))
    # R3 seconds
    speeds = {a["key"]: a["speeds"] for a in ARMS}
    cyc = motion(plans, speeds)
    out += ["", "<!-- r3s -->",
            "| Arm | Speed bound a cycle, mean / worst s | Speed-scaled motion a cycle, worst s | Added a stop, worst s | Of it between the clamp and the set, worst s | Least idle left a stop, s (today 7.47) |",
            "|---|---|---|---|---|---|"]
    r3s = {}
    for a in ARMS:
        k = a["key"]
        mean_b = sum(c["bound"][k] for c in cyc) / len(cyc)
        worst_b = max(c["bound"][k] for c in cyc)
        scaled = [c["planned"] * c["bound"][k] / c["bound"]["kr20"] for c in cyc]
        added = max(sc - c["planned"] for sc, c in zip(scaled, cyc))
        idle = min(IDLE[c["arm"]] - (sc - c["planned"]) for sc, c in zip(scaled, cyc))
        on_set = max(c["p_set"] * (c["b_set"][k] / c["b_set"]["kr20"] - 1.0) for c in cyc)
        r3s[k] = dict(added=added, left=idle, on_set=on_set)
        out.append("| %s | %.2f / %.2f | %.2f | %+.2f | %+.2f | %.2f |" % (a["model"], mean_b, worst_b, max(scaled), added, on_set, idle))
    out += ["", "<!-- chain -->",
            "| Arm | Stops lengthened over the mix (3 bays of 9 + 3 of 8), s | Worst stage, s | **Added a module, s, speed-scaled** (gate margin 0.61) | Added a module, s, speed floor only |",
            "|---|---|---|---|---|"]
    for a in ARMS:
        if a["key"] not in ("kr20", "ur20", "ur15", "ur10e", "m10id12", "kr10_1440", "rs013n"):
            continue
        tot, mods, worst = chain_delay(plans, a["speeds"], ARMS[0]["speeds"])
        lo, _, _ = chain_delay(plans, a["speeds"], ARMS[0]["speeds"], floor=True)
        r3s[a["key"]]["module"] = tot / mods
        out.append("| %s | %+.2f | %+.2f | **%+.3f** | %+.3f |" % (a["model"], tot, worst, tot / mods, lo / mods))
    planned = [c["planned"] for c in cyc]
    out += ["", "Rail cycles in the plans: %d; planned motion a cycle %.2f s mean, %.2f worst (KR 20)." % (
        len(cyc), sum(planned) / len(planned), max(planned))]
    # R3 kilograms
    sk = skid_module()
    d0 = skid_a(sk, lay)
    base_rows = rows_kg(ARMS[0], GRIP_TODAY["kg"])
    out += ["", "<!-- r3kg -->",
            "| Arm (two rail arms) | Arm | Controller | Pendant | Cables | Gripper | Rows, two | Skid a + pedestals | **Saved in transit, kg** |",
            "|---|---|---|---|---|---|---|---|---|"]
    r3kg = {}
    for a in ARMS:
        if a["ctrl_kg"] is None or a["key"] in ("kr10_1100", "gp7"):
            continue
        mg = r2[a["key"]]["mg"]
        if mg >= GRIP_TODAY["kg"]:
            g = GRIP_TODAY["kg"]
        elif r2[a["key"]]["c1"]["worst"] <= 1.0:
            g = LIGHT_GRIP["kg"]
        else:
            continue  # carries no rail with any gripper we can name
        rows = rows_kg(a, g)
        two = 2 * sum(rows.values())
        delta = two - 2 * sum(base_rows.values())
        dz = r2[a["key"]]["b"]["dz"] or 0.0
        if r2[a["key"]]["b"]["dx"] is None:
            continue
        d = skid_a(sk, lay, a, delta, dz) if a["key"] != "kr20" else d0
        sa = d["total"] + d["peds"]
        saved = 2 * sum(base_rows.values()) - two + (d0["total"] + d0["peds"]) - sa
        r3kg[a["key"]] = dict(two=two, skid=sa, saved=saved, d=d, dz=dz)
        out.append("| %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | **%.1f** |" % (
            a["model"], rows["arm"], rows["controller"], rows["pendant"], rows["cables"], rows["gripper"], two, sa, saved))
    # pedestals of the rail arms
    out += ["", "<!-- peds -->", "| Arm | Base height, m | Rail-arm pedestal each, kg (skid.py's rule) | Skid a steel, kg |", "|---|---|---|---|"]
    for k, v in r3kg.items():
        a = next(x for x in ARMS if x["key"] == k)
        out.append("| %s | %.2f | %.0f | %.1f |" % (a["model"], 1.10 + v["dz"], rail_ped(sk, lay, a, v["dz"]), v["d"]["total"]))
    # UR20 static torques
    u = next(a for a in ARMS if a["key"] == "ur20")
    ld = load_of(GRIP_TODAY["kg"], GRIP_TODAY["L"])
    st = ur_static(u, set_["f"], set_["t"], ld)
    stt = ur_static(u, take["f"], take["t"], ld)
    out += ["", "<!-- ur20 -->",
            "UR20 static torque of peak (today's 10 kg gripper, rail held): set shoulder %.2f, elbow %.2f, wrist 1 %.2f; take shoulder %.2f, elbow %.2f, wrist 1 %.2f. A6 with the rail: %.3f kg m2, %.0f rad/s2 at 107 N m." % (
                st["shoulder"], st["elbow"], st["wrist1"], stt["shoulder"], stt["elbow"], stt["wrist1"], ld["j_axis"], 107.0 / ld["j_axis"])]
    lt = load_of(GRIP_TODAY["kg"], GRIP_TODAY["L"])
    out += ["", "<!-- load -->", "Rail + today's gripper: %.2f kg, Lz %.3f m, %.3f kg m2 about its centre (run 289: 0.351), %.3f about the flange axis; rail alone %.3f." % (
        lt["m"], lt["lz"], lt["j_cog"], lt["j_axis"], RAIL_J)]
    return "\n".join(out), dict(r2=r2, r3s=r3s, r3kg=r3kg)


def _lay_with(lay, key):
    lay = json.loads(json.dumps(lay))
    if key != "kr20":
        for a in lay["arms"]:
            if a["name"].startswith("rail_arm"):
                a["model"] = "cand_" + key
    return lay


def rail_ped(sk, lay, a, dz=0.0):
    """The rail arm's pedestal of skid a's design (kg each)."""
    if a["key"] != "kr20":
        sk.ARMS["cand_" + a["key"]] = dict(mass=a["mass"], payload=a["payload_max"], reach=a["reach"], foot=a["foot"], plate=0.020)
    arms = sk.arms_on(_lay_with(lay, a["key"]), "a")
    ra = next(x for x in arms if x["name"].startswith("rail_arm"))
    ra["z"] = round(ra["z"] + dz, 2)
    bf = sk.shape("W14x26")["bf"]
    best = None
    for r_in in [round(sk.RUNNER_RANGE[0] + 0.02 * i, 2) for i in range(10)]:
        for r_out in [round(sk.RUNNER_RANGE[0] + 0.02 * i, 2) for i in range(10)]:
            m = sk.arm_mount(ra, r_in, r_out, sk.pad_compliance(r_in, r_out, bf), False)
            if m and (best is None or m["ped"]["kg"] < best):
                best = m["ped"]["kg"]
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None, help="README whose tables must match")
    a = ap.parse_args()
    text, _ = tables()
    if a.check:
        readme = open(a.check).read()
        missing = [b for b in text.split("\n\n") if b.strip() and b.strip() not in readme]
        if missing:
            print(text)
            sys.exit("README differs from rail_arm.py: %d of %d blocks" % (len(missing), len(text.split("\n\n"))))
        print("README tables: match")
        return
    print(text)


if __name__ == "__main__":
    main()
