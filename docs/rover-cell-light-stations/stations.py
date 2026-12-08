#!/usr/bin/env python3
"""The lightest stations that keep the line under 18 s a module (task 326): candidates' mass in
transit and derived seconds a module over the mix, from run 321's rows, run 325's skid steel and
line J's committed plans.

  python3 -I docs/rover-cell-light-stations/stations.py            # every table, markdown
  python3 -I docs/rover-cell-light-stations/stations.py --check docs/rover-cell-light-stations/README.md
  python3 -I docs/rover-cell-light-stations/stations.py --stops C6 # one candidate's stops

Run from the repository's root (it reads rover_cell/plans/rover_cell_line_j{,_m8}.json,
rover_cell/layouts/rover_cell_line_j.json, docs/rover-cell-mass/rows.csv and imports
docs/rover-cell-skids/skid.py and docs/rover-cell-mass/pedestal.py).

Mass: line J's rows (321) less the generator (site power), the flat racks, W10 skids and
sub-frames replaced by run 325's skids (a 3,204.6 / b 2,932.6 kg); a candidate removes and adds
rows the same way (one row an item, its basis), and its skid steel is J's skid less the mount
steel of each removed arm plus that of each added arm, by 325's rule (skid.py's member_for at
the arm's place, the grating supports it displaces, + 5 %).

Seconds: line J's committed plans re-timed stop by stop. Each stop's departure is the latest
retreat of its visits (J's rule, `line_bound.h`); the rail station's end in each stop is J's
as planned; the module and rivet stations' ends are recomputed from J's planned segments with
the candidate's changes (see `derive`); the bay timeline follows J's line rules (back to back,
tube in + align at the leader's last stop, first index once the leader is out).
"""
import argparse
import csv
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SKID = _load("skid", os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"))
PED = _load("pedestal", os.path.join(REPO, "docs", "rover-cell-mass", "pedestal.py"))
ROWS = os.path.join(REPO, "docs", "rover-cell-mass", "rows.csv")
PLANS = {9: os.path.join(REPO, "rover_cell", "plans", "rover_cell_line_j.json"),
         8: os.path.join(REPO, "rover_cell", "plans", "rover_cell_line_j_m8.json")}
LAYOUT = os.path.join(REPO, "rover_cell", "layouts", "rover_cell_line_j.json")

SKID_J = {"a": 3204.6, "b": 2932.6}     # run 325, skid.py (README "mass")
GATE, TARGET = 18.0, 17.0               # s a module: the gate; the task's 1 s margin under it
TRUCK_PAIR, TRUCK_SKID = 19392.0, 9696.0  # 325 R6: both loaded skids on one Landoll 440-53'

# --- published figures added here (sources in README "Sources") --------------------------------
# Yaskawa MOTOMAN-GP88 (GP series catalogue, Yaskawa): 88 kg, 2,236 mm, 630 kg; S/L/U
# 170/140/160 deg/s; B-axis moment 408 N m. YRC1000 controller 85 kg max.
GP88 = dict(mass=630.0, payload=88.0, reach=2.236, foot=(0.65, 0.65), plate=0.040)  # foot: ours
YRC1000_KG = 85.0
# pedestal.py's arm table gains the GP88 (its loads by 321's scaling rule, ours) and the rule
# runs for any base height.
PED.ARMS["gp88"] = GP88
SKID.ARM["gp88"] = (GP88["mass"],) + tuple(PED.loads("gp88"))
LOW_Z = 0.41                            # m: an arm on the skid: deck 0.37 + a 40 mm adapter plate
CENTRE_X = SKID.CENTRE_X                # m: platform b's skid centre line |x| (325)


def pedestal(model, z):
    """(kg, plate side m): 321's pedestal rule at base height z (a plate only when z is low)."""
    a = PED.ARMS[model]
    if z <= LOW_Z + 1e-9:
        # On the skid: no column, the arm bolts to one adapter plate on the cross members
        # (pedestal.py's top plate: foot + 0.10 m square, the arm's plate thickness).
        top = max(a["foot"]) + 0.10
        return round(PED.STEEL * top * top * a["plate"], 1), top
    if (model, round(z, 2)) in SKID.PEDESTAL:          # 325's table: 321's pedestals, column + 0.30
        kg, col = SKID.PEDESTAL[(model, round(z, 2))]
        return kg, col + 0.30
    p = PED.pedestal(model, z)
    side = max(p["b"] + 0.30, max(a["foot"]) + 0.10)
    return float(p["kg"]), side


def mount_steel(model, z, absx):
    """Extra skid steel for one arm at |x| absx (325's mount_cost rule at any place)."""
    _, side = pedestal(model, z)
    mk = SKID.ARM[model][3]
    x = absx - CENTRE_X
    sh, pairs = SKID.member_for(x, side, mk, SKID.MAX_DEPTH)
    light = SKID.lightest(SKID.MAX_DEPTH)
    n = 2 * pairs
    covered = side - 0.10 + 0.6 * (pairs - 1)
    displaced = min(n, 1 + int(covered / SKID.GRATING_SPAN))
    extra = SKID.W_SKID * (n * sh["kg_m"] - displaced * light["kg_m"]) * (1 + SKID.WELD_ALLOW)
    return extra, "%s%s" % ("%d pairs " % pairs if pairs > 1 else "", sh["name"])


# --- mass -----------------------------------------------------------------------------------------

def j_rows():
    out = []
    for r in csv.DictReader(open(ROWS)):
        if "J" not in r["lines"] or "generator" in r["item"]:
            continue
        if r["category"] in ("platform", "skids"):
            continue  # replaced by 325's skid, below
        out.append(dict(platform=r["platform"], category=r["category"], item=r["item"],
                        qty=float(r["qty"]), kg=float(r["unit_kg"]), basis=r["basis"]))
    return out


def row(p, cat, item, qty, kg, basis):
    return dict(platform=p, category=cat, item=item, qty=float(qty), kg=float(kg), basis=basis)


def j_arms():
    lay = json.load(open(LAYOUT))
    return [dict(name=a["name"], model=a["model"], rack=a["rack"], x=abs(a["base_pos"][0]),
                 y=a["base_pos"][1], z=round(a["base_pos"][2], 2)) for a in lay["arms"]]


def arm_rows(p, model, z, n, who, ctrl="c4"):
    """Rows of n arms of a model on platform p, as 321 counts them (arm, pedestal, controller,
    pendant, cable, camera)."""
    if model == "kr20_r1810_2":
        a = [("arms", "KUKA KR 20 R1810-2", 255.0, "published"),
             ("controllers", "KR C4 smallsize-2 cabinet", 60.0, "published"),
             ("cabling", "arm-to-cabinet cables (motor, data)", 15.0, "ours")]
    elif model == "kr10_r1100_2":
        a = [("arms", "KUKA KR 10 R1100-2", 55.0, "published"),
             ("controllers", "KR C4 compact cabinet", 33.0, "published"),
             ("cabling", "arm-to-cabinet cables (motor, data)", 8.0, "ours")]
    elif model == "kr210_r2700_2":
        a = [("arms", "KUKA KR 210 R2700-2", 1077.0, "published"),
             ("controllers", "KR C4 cabinet", 150.0, "published"),
             ("cabling", "arm-to-cabinet cables (motor, data)", 40.0, "ours")]
    elif model == "gp88":
        a = [("arms", "Yaskawa MOTOMAN-GP88", GP88["mass"], "published"),
             ("controllers", "Yaskawa YRC1000 controller", YRC1000_KG, "published"),
             ("cabling", "arm-to-controller cables (motor, data)", 40.0, "ours")]
    ped_kg, _ = pedestal(model, z)
    pb = "derived"
    out = [row(p, c, "%s: %s" % (it, who), n, kg, b) for c, it, kg, b in a]
    out.append(row(p, "pedestals", "%s at base %.2f m: %s" % (
        "pedestal" if z > LOW_Z else "adapter plate on the skid (no pedestal)", z, who), n, ped_kg, pb))
    out.append(row(p, "controllers", "teach pendant: %s" % who, n, 1.1, "published"))
    out.append(row(p, "sensors", "3D camera (Zivid 2+ M60 class): %s" % who, n, 1.0, "published"))
    out.append(row(p, "sensors", "camera mount and cable: %s" % who, n, 2.0, "ours"))
    return out


def rivet_rows(p, n, who):
    return [row(p, "tools", "rivet gun GAV HF + mount: %s" % who, n, 8.0, "ours"),
            row(p, "feeders", "Gesipa GAV HF supply unit (one a gun): %s" % who, n, 270.0, "published"),
            row(p, "cabling", "rivet feed and hydraulic hose package: %s" % who, n, 12.0, "ours")]


# Rivet station of four arms (319's line K form): one arm a platform under each module place,
# each setting the two holes of its side of every module there, tack then finish.
K4 = {"kr20_r1810_2": [("a", 1.50, 0.45, "rivet_arm_0a"), ("b", 1.40, 0.45, "rivet_arm_0b"),
                       ("a", 1.40, 0.45, "rivet_arm_1a"), ("b", 1.40, 0.45, "rivet_arm_1b")],
      "kr10_r1100_2": [("a", 1.08, 0.90, "rivet_arm_0a"), ("b", 1.08, 0.90, "rivet_arm_0b"),
                       ("a", 1.08, 0.90, "rivet_arm_1a"), ("b", 1.08, 0.90, "rivet_arm_1b")]}

# The candidates. module: list of (platform, model, |x|, base z, name); gripper: kg each and
# what; rivet: model of the four rivet arms; time: the derivation's parameters (see derive).
CANDIDATES = [
    dict(id="J", ref=True, name="line J as chosen (v51): two KR 210 on pedestals, eight KR 20 rivet arms",
         rivet="J8", module=None, time=dict(form="J")),
    dict(id="C1", base="J", name="J's module and rail stations, four KR 20 rivet arms (319's line K form)",
         rivet="kr20_r1810_2", module=None, time=dict(form="K4")),
    dict(id="C2", base="C1", name="C1 with four KR 10 rivet arms (319's smaller-arm screen)",
         rivet="kr10_r1100_2", module=None, time=dict(form="K4")),
    dict(id="C3", base="C2", name="C2 with both KR 210 off their pedestals, on the skid near the lane",
         rivet="kr10_r1100_2",
         module=[("a", "kr210_r2700_2", 1.85, 0.41, "module_arm_a"), ("b", "kr210_r2700_2", 1.80, 0.41, "module_arm_b")],
         gripper=[("a", 36.0, "module vacuum gripper (module_arm_a)", "ours"),
                  ("b", 36.0, "module vacuum gripper (module_arm_b)", "ours")],
         time=dict(form="K4")),
    dict(id="C4", base="C2", name="C2 with two Yaskawa GP88 module arms on pedestals",
         rivet="kr10_r1100_2",
         module=[("a", "gp88", 1.90, 1.20, "module_arm_a"), ("b", "gp88", 1.90, 1.20, "module_arm_b")],
         gripper=[("a", 36.0, "module vacuum gripper (module_arm_a)", "ours"),
                  ("b", 36.0, "module vacuum gripper (module_arm_b)", "ours")],
         time=dict(form="K4", f_load=1.25, f_free=1.0)),
    dict(id="C5", base="C2", name="C2 with one KR 210 (J's pedestal and place) setting both modules at once with a two-module gripper",
         rivet="kr10_r1100_2",
         module=[("a", "kr210_r2700_2", 2.30, 1.20, "module_arm_a")],
         gripper=[("a", 90.0, "two-module vacuum gripper with a spreading axis (module_arm_a)", "ours")],
         drop_dock_b=True, time=dict(form="K4", one_arm=True, f_load=1.30, f_free=1.0)),
    dict(id="C6", base="C5", name="C5 with its KR 210 off the pedestal, on the skid near the lane",
         rivet="kr10_r1100_2",
         module=[("a", "kr210_r2700_2", 1.85, 0.41, "module_arm_a")],
         gripper=[("a", 90.0, "two-module vacuum gripper with a spreading axis (module_arm_a)", "ours")],
         drop_dock_b=True, time=dict(form="K4", one_arm=True, f_load=1.30, f_free=1.0)),
]


def candidate_mass(c):
    """(rows, skid steel a/b, removed/added arms' mount steel lines)."""
    rows = j_rows()
    skid = dict(SKID_J)
    notes = []
    arms = j_arms()
    removed, added = [], []
    if c["rivet"] != "J8":
        rows = [r for r in rows if not ("rivet arm" in r["item"] or "rivet gun" in r["item"]
                                        or "rivet_feed" in r["item"] or "rivet feed" in r["item"])]
        removed += [a for a in arms if a["name"].startswith("rivet_arm")]
        for p, x, z, nm in K4[c["rivet"]]:
            rows += arm_rows(p, c["rivet"], z, 1, nm)
            rows += rivet_rows(p, 1, nm)
            added.append(dict(name=nm, model=c["rivet"], rack=p, x=x, z=z))
    if c.get("module"):
        rows = [r for r in rows if not ("module_arm" in r["item"] or "module gripper" in r["item"])]
        removed += [a for a in arms if a["name"].startswith("module_arm")]
        for p, model, x, z, nm in c["module"]:
            rows += arm_rows(p, model, z, 1, nm)
            added.append(dict(name=nm, model=model, rack=p, x=x, z=z))
        for p, kg, what, b in c["gripper"]:
            rows.append(row(p, "tools", what, 1, kg, b))
        for p in sorted({m[0] for m in c["module"]}):
            rows.append(row(p, "power", "vacuum pump for the module gripper on %s" % p, 1, 25.0, "ours"))
    if c.get("drop_dock_b"):
        rows = [r for r in rows if "pallet 1" not in r["item"]]
    for a in removed:
        kg, mem = mount_steel(a["model"], a["z"], a["x"])
        skid[a["rack"]] -= kg
        notes.append((a["rack"], "-", a["name"], a["model"], a["x"], a["z"], mem, -kg))
    for a in added:
        kg, mem = mount_steel(a["model"], a["z"], a["x"])
        skid[a["rack"]] += kg
        notes.append((a["rack"], "+", a["name"], a["model"], a["x"], a["z"], mem, kg))
    return rows, skid, notes


def totals(c):
    rows, skid, notes = candidate_mass(c)
    per = {"a": skid["a"], "b": skid["b"]}
    for r in rows:
        per[r["platform"]] += r["qty"] * r["kg"]
    ours = sum(r["qty"] * r["kg"] for r in rows if r["basis"] == "ours")
    return dict(a=per["a"], b=per["b"], cell=per["a"] + per["b"], ours=ours, rows=rows,
                skid=skid, notes=notes)


# --- time ------------------------------------------------------------------------------------------

def segs_of(plan):
    steps = {s["number"]: s for s in plan["steps"]}
    return steps, {a["name"]: a["segments"] for a in plan["arms"]}


def j_timeline(plan):
    """Line J's plan, stop by stop: start S, departure D, the index into it, and every arm's
    segments of the stop."""
    ev = plan["events"]
    bays = []
    for b in range(plan["bays"]):
        tr = sorted([e for e in ev if e["kind"] == "transfer" and e["bay"] == b], key=lambda e: e["t0"])
        tin = next(e for e in ev if e["kind"] == "tube_in" and e["bay"] == b)
        clamp = next(e for e in ev if e["kind"] == "clamp" and e["bay"] == b)
        rel = next(e for e in ev if e["kind"] == "release" and e["bay"] == b)
        out = next(e for e in ev if e["kind"] == "bay_out" and e["bay"] == b)
        stops = [dict(stage=1, S=clamp["t1"], index=0.0)]
        for e in tr:
            stops[-1]["D"] = e["t0"]
            stops.append(dict(stage=e["to_stage"], S=e["t1"], index=e["t1"] - e["t0"]))
        stops[-1]["D"] = rel["t0"]
        bays.append(dict(tube_in=tin, clamp=clamp, release=rel, out=out, stops=stops))
    return bays


ACTIVE = ("approach", "work", "retreat")


def stop_parts(plan, bay, stop):
    """Within one stop of one bay: each arm's last retreat end (relative to S) and the module
    arms' set segments."""
    steps, arms = segs_of(plan)
    S, D = stop["S"], stop["D"]
    ends, sets = {}, {}
    for name, segs in arms.items():
        last = None
        for i, g in enumerate(segs):
            st = steps.get(g["step"], {})
            if st.get("bay", -1) != bay and not st.get("what", "").startswith("back"):
                continue
            if g["kind"] == "retreat" and S - 1e-6 <= g["t1"] <= D + 1e-6:
                last = g["t1"] - S
            if name.startswith("module_arm") and g["kind"] == "work" and st.get("what", "").startswith("set module") \
                    and S - 1e-6 <= g["t0"] <= D + 1e-6:
                mv = segs[i - 2]; ap = segs[i - 1]
                hold = segs[i + 1]["t1"] - segs[i + 1]["t0"] if segs[i + 1]["kind"] == "wait" else 0.0
                rt = segs[i + 2] if hold else segs[i + 1]
                # back to the pallet and the take before this set: from the previous set's retreat
                prev_end, free, take = None, 0.0, 0.0
                for h in reversed(segs[:i - 2]):
                    sh = steps.get(h["step"], {}).get("what", "")
                    if h["kind"] == "retreat" and sh.startswith("set module"):
                        prev_end = h["t1"]
                        break
                    if h["kind"] == "move":
                        free += h["t1"] - h["t0"]
                    elif h["kind"] in ACTIVE:
                        take += h["t1"] - h["t0"]
                sets[name] = dict(pre=mv["t0"] - S, move=mv["t1"] - mv["t0"], appr=ap["t1"] - ap["t0"],
                                  work=g["t1"] - g["t0"], hold=hold, ret=rt["t1"] - rt["t0"],
                                  free=free, take=take,
                                  prev=(prev_end - S) if prev_end is not None else None,
                                  module=int(st["what"].split()[2]))
        if last is not None:
            ends[name] = last
    if len(sets) == 2:
        ws = sorted(sets.values(), key=lambda s: s["pre"] + s["move"] + s["appr"])
        ws[0]["gap"] = 0.0
        ws[1]["gap"] = (ws[1]["pre"] + ws[1]["move"] + ws[1]["appr"]) - (ws[0]["pre"] + ws[0]["move"] + ws[0]["appr"] + ws[0]["work"])
    else:
        for v in sets.values():
            v["gap"] = 0.0
    return ends, sets


def rivet_terms(plans):
    """J's planned rivet visits: the move from the wait to the approach (most), the approach
    and the retreat (means)."""
    mv, ap, rt = [], [], []
    for plan in plans.values():
        steps, arms = segs_of(plan)
        for name, segs in arms.items():
            if not name.startswith("rivet_arm"):
                continue
            for i, g in enumerate(segs):
                if g["kind"] == "work":
                    mv.append(segs[i - 2]["t1"] - segs[i - 2]["t0"])
                    ap.append(segs[i - 1]["t1"] - segs[i - 1]["t0"])
                    rt.append(segs[i + 1]["t1"] - segs[i + 1]["t0"])
    return dict(move_max=max(mv), move_mean=sum(mv) / len(mv), appr=sum(ap) / len(ap),
                ret=sum(rt) / len(rt), n=len(mv))


RIVET_S = 3.0          # the rivet's work (J's, ours: 310's sourced 3.0 s set)
HOLE_TO_HOLE_S = 1.80  # ours: a rivet arm's move between its two holes, 1.096 m apart along the
                       # tube, taken as a KR 20 rail arm's planned magazine-to-set move (1.79 s)


def derive(c, plans, terms, f_load=None, detail=None, tack_max=False):
    """Seconds a bay (last bay_out / 3) at 9 and 8 and s a module over the mix, for candidate c.

    Per stop (J's stops, J's index times): departure = max(rail station's planned end, module
    arms' ends, rivet arms' ends) + J's residual (departure less its latest retreat).
    Module arm of a stop: its set move starts at max(J's planned start, ready), ready = its last
    release (this candidate's) + J's back-to-pallet move and take times (x f_free for moves;
    + one more take when it carries two modules); the set move x f_load; approach, set work as
    J; hold: J's (form J) or the tack (form K4): the rivet arm's move from its wait (J's most)
    + approach + rivet; then J's retreat.
    Rivet arms (K4): after the tack, retreat, the move to the second hole, approach, rivet,
    retreat; the stop cannot depart before.
    """
    t = c["time"]
    fl = f_load if f_load is not None else t.get("f_load", 1.0)
    ff = t.get("f_free", 1.0)
    one = t.get("one_arm", False)
    tack = terms["move_max" if tack_max else "move_mean"] + terms["appr"] + RIVET_S
    finish = terms["ret"] + HOLE_TO_HOLE_S + terms["appr"] + RIVET_S + terms["ret"]
    out = {}
    for n, plan in plans.items():
        bays = j_timeline(plan)
        prev_stage6_start = None
        prev_out_end = None
        rel_last = {}      # arm -> release end (absolute, candidate time)
        T = 0.0
        for b, bay in enumerate(bays):
            stops = bay["stops"]
            # tube in at the leader's last stop (back to back), align, then stage 1
            t_in = 0.0 if prev_stage6_start is None else prev_stage6_start
            S = t_in + (bay["tube_in"]["t1"] - bay["tube_in"]["t0"]) + (bay["clamp"]["t1"] - bay["clamp"]["t0"])
            for k, st in enumerate(stops):
                if k > 0:
                    S = dep + st["index"]
                    if st["stage"] == stops[-1]["stage"]:
                        prev_stage6_start_next = S
                ends, sets = stop_parts(plan, b, st)
                rail = max([v for a, v in ends.items() if a.startswith(("rail_arm", "nut_arm"))] or [0.0])
                if k == 0:
                    rail = max([v for a, v in ends.items() if a.startswith(("rail_arm", "nut_arm"))] or [0.0])
                    resid = (st["D"] - st["S"]) - rail
                    dep = S + rail + max(resid, 0.0)
                    if prev_out_end is not None:
                        dep = max(dep, prev_out_end)
                    continue
                latest_j = max(ends.values())
                resid = max((st["D"] - st["S"]) - latest_j, 0.0)
                cand = [rail]
                if t["form"] == "J":
                    cand += [v for a, v in ends.items() if a.startswith(("module_arm", "rivet_arm"))]
                    for a in sets:
                        rel_last[a] = None
                else:
                    use = sets
                    if one and sets:
                        # one arm sets the stop's modules together: it may start as early as
                        # J's earlier set (no second place to wait for), on the longer move
                        key = "module_arm_a" if "module_arm_a" in sets else "module_arm_b"
                        v = dict(sets[key], mods=len(sets), gap=0.0)
                        v["pre"] = min(x["pre"] for x in sets.values())
                        for k in ("move", "appr", "work", "ret"):
                            v[k] = max(x[k] for x in sets.values())
                        use = {"module_arm_a": v}
                    order = sorted(use, key=lambda a: use[a]["pre"] + use[a]["move"] + use[a]["appr"])
                    first_end = None
                    for a in order:
                        s = use[a]
                        mods = s.get("mods", 1)
                        if a in rel_last and rel_last[a] is not None:
                            prev = rel_last[a] - S
                        else:
                            prev = s["prev"] if s["prev"] is not None else -1e9
                        take = s["take"] * mods
                        free = s["free"] * ff * (1 + 0.18 * (mods - 1))  # a second take's short move (ours)
                        ready = prev + free + take
                        if first_end is None:
                            start = max(s["pre"], ready)
                        else:
                            # C16: the second place's module comes down only after the first's set
                            # work (J's planned gap between them kept)
                            start = max(ready, first_end + s["gap"] - s["appr"] - s["move"] * fl)
                        set_end = start + s["move"] * fl + s["appr"] + s["work"]
                        if first_end is None:
                            first_end = set_end
                        release = set_end + tack
                        arm_end = release + s["ret"]
                        riv_end = release + finish
                        cand += [arm_end, riv_end]
                        rel_last[a] = S + arm_end
                        if detail is not None:
                            detail.append((n, b, st["stage"], a, mods, s["pre"], ready, start, set_end,
                                           arm_end, riv_end, rail))
                dur = max(cand) + resid
                dep = S + dur
                if detail is not None and t["form"] == "J":
                    detail.append((n, b, st["stage"], "J", 0, 0, 0, 0, 0, dur, 0, rail))
            prev_stage6_start = prev_stage6_start_next
            rel_ev = dep
            out_start = rel_ev + (bay["out"]["t0"] - bay["release"]["t0"])
            prev_out_end = out_start + (bay["out"]["t1"] - bay["out"]["t0"])
            T = prev_out_end
        out[n] = T / len(bays)
    mix = (out[9] * 3 + out[8] * 3) / (3 * 9 + 3 * 8)
    return dict(at9=out[9], at8=out[8], mix=mix)


def break_even(c, plans, terms, target=TARGET):
    lo, hi = 0.5, 4.0
    if derive(c, plans, terms, f_load=hi)["mix"] < target:
        return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if derive(c, plans, terms, f_load=mid)["mix"] < target:
            lo = mid
        else:
            hi = mid
    return lo


# --- complexity ----------------------------------------------------------------------------------

def complexity(c, rows):
    arms = models = 0
    ms = set()
    for r in rows:
        if r["category"] == "arms":
            arms += int(r["qty"])
            ms.add(r["item"].split(":")[0])
    axes = 6 * arms + sum(1 for r in rows if "spreading axis" in r["item"])
    feeders = int(sum(r["qty"] for r in rows if r["category"] == "feeders"))
    return arms, axes, len(ms), feeders


# --- stowage: the arms' stowed poses by forward kinematics of the repository's models -----------

import math
import xml.etree.ElementTree as ET

ARM_XML = {"kr210_r2700_2": "models/arm.xml", "kr20_r1810_2": "models/kr20_r1810_2.xml",
           "kr10_r1100_2": "models/kr10_r1100_2.xml"}
LINK_R = {"kr210_r2700_2": 0.30, "kr20_r1810_2": 0.18, "kr10_r1100_2": 0.10}  # ours: link half-width


def _qmul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


def _qrot(q, v):
    w, x, y, z = q
    p = _qmul(_qmul(q, (0.0,) + tuple(v)), (w, -x, -y, -z))
    return p[1:]


def _aa(axis, ang):
    n = math.sqrt(sum(c * c for c in axis))
    s = math.sin(ang / 2) / n
    return (math.cos(ang / 2), axis[0] * s, axis[1] * s, axis[2] * s)


def stow_points(model, joints_deg, yaw_deg=0.0):
    """Points (base frame, z up from the base plate) of each body origin of the arm at the pose."""
    root = ET.parse(ARM_XML[model]).getroot()
    body = next(b for b in root.iter("body") if b.get("name") == "arm_base")
    q = _aa((0, 0, 1), math.radians(yaw_deg))
    p = (0.0, 0.0, 0.0)
    pts = [p]
    j = 0
    while True:
        kids = [b for b in body if b.tag == "body"]
        if not kids:
            break
        body = kids[0]
        pos = [float(x) for x in (body.get("pos") or "0 0 0").split()]
        p = tuple(a + b for a, b in zip(p, _qrot(q, pos)))
        if body.get("quat"):
            q = _qmul(q, tuple(float(x) for x in body.get("quat").split()))
        if body.get("axisangle"):
            v = [float(x) for x in body.get("axisangle").split()]
            q = _qmul(q, _aa(v[:3], v[3]))
        jt = body.find("joint")
        if jt is not None and j < len(joints_deg):
            ax = [float(x) for x in (jt.get("axis") or "0 0 1").split()]
            q = _qmul(q, _aa(ax, math.radians(joints_deg[j])))
            j += 1
        pts.append(p)
    return pts


def stow_box(model, joints_deg, base_z):
    pts = stow_points(model, joints_deg)
    r = LINK_R[model]
    xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
    return dict(origins=base_z + max(zs), top=base_z + max(zs) + r, dx=(min(xs) - r, max(xs) + r), dy=(min(ys) - r, max(ys) + r))


# --- output -----------------------------------------------------------------------------------------

def tables():
    plans = {n: json.load(open(p)) for n, p in PLANS.items()}
    terms = rivet_terms(plans)
    out = {}
    res = {}
    for c in CANDIDATES:
        m = totals(c)
        d = derive(c, plans, terms)
        be = None if c.get("ref") else break_even(c, plans, terms)
        res[c["id"]] = (c, m, d, be)
    j = res["J"][1]["cell"]
    L = ["| Id | Stations | Mass in transit kg | vs J kg | Skid a / b with load kg | One truck (pair ≤ 19,392, a skid ≤ 9,696) | At 9 / at 8 s a bay | **s a module (mix)** | Loaded-move factor used / at 17.0 s | Arms / driven axes / models / rivet feeders | kg on `ours` |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for cid, (c, m, d, be) in res.items():
        a, x, mo, fe = complexity(c, m["rows"])
        one = "yes" if m["cell"] <= TRUCK_PAIR and m["a"] <= TRUCK_SKID and m["b"] <= TRUCK_SKID else "no"
        fl = c["time"].get("f_load", 1.0)
        L.append("| %s | %s | %.0f | %+.0f | %.0f / %.0f | %s | %.2f / %.2f | **%.2f** | %s | %d / %d / %d / %d | %.0f |" % (
            cid, c["name"], m["cell"], m["cell"] - j, m["a"], m["b"], one, d["at9"], d["at8"], d["mix"],
            "-" if c.get("ref") else "%.2f / %s" % (fl, "%.2f" % be if be else "> 4"), a, x, mo, fe, m["ours"]))
    out["candidates"] = "\n".join(L)
    # mount steel lines
    L = ["| Id (from) | Skid | Arm | Model | abs x m | base z m | Members | Steel kg |", "|---|---|---|---|---|---|---|---|"]
    for cid, (c, m, d, be) in res.items():
        if c.get("ref"):
            continue
        prev = set(res[c["base"]][1]["notes"]) if c["base"] != "J" else set()
        for (p, sgn, nm, model, x, z, mem, kg) in sorted(prev - set(m["notes"])):
            L.append("| %s (%s) | %s | %s's %s %s withdrawn | %s | %.2f | %.2f | %s | %+.1f |" % (
                cid, c["base"], p, c["base"], sgn, nm, model, x, z, mem, -kg))
        for (p, sgn, nm, model, x, z, mem, kg) in m["notes"]:
            if (p, sgn, nm, model, x, z, mem, kg) in prev:
                continue
            L.append("| %s (%s) | %s | %s %s | %s | %.2f | %.2f | %s | %+.1f |" % (cid, c["base"], p, sgn, nm, model, x, z, mem, kg))
        L.append("| %s | | **skid steel a / b** | | | | | **%.1f / %.1f** |" % (cid, m["skid"]["a"], m["skid"]["b"]))
    out["steel"] = "\n".join(L)
    # changed rows per candidate (against J)
    L = ["| Id (from) | Platform | Item | Qty | kg each | Basis | Change kg |", "|---|---|---|---|---|---|---|"]
    for cid, (c, m, d, be) in res.items():
        if c.get("ref"):
            continue
        jrows = {(r["platform"], r["item"]): r for r in res[c["base"]][1]["rows"]}
        crow = {(r["platform"], r["item"]): r for r in m["rows"]}
        cid = "%s (%s)" % (cid, c["base"])
        gone = [jrows[k] for k in sorted(set(jrows) - set(crow))]
        new = [crow[k] for k in sorted(set(crow) - set(jrows))]
        # an item renamed but unchanged (same platform, category, count and mass) is not listed
        sig = lambda r: (r["platform"], r["category"], r["qty"], r["kg"], r["basis"])
        pairs = {}
        for r in gone:
            pairs.setdefault(sig(r), [[], []])[0].append(r)
        for r in new:
            pairs.setdefault(sig(r), [[], []])[1].append(r)
        gone, keep = [], []
        for g, n_ in pairs.values():
            k = min(len(g), len(n_))
            gone += g[k:]
            keep += n_[k:]
        gone.sort(key=lambda r: (r["platform"], r["item"]))
        new_keys = sorted((r["platform"], r["item"]) for r in keep)
        for r in gone:
            L.append("| %s | %s | − %s | %g | %.1f | %s | %+.1f |" % (cid, r["platform"], r["item"], r["qty"], r["kg"], r["basis"], -r["qty"] * r["kg"]))
        for k in new_keys:
            r = crow[k]
            L.append("| %s | %s | + %s | %g | %.1f | %s | %+.1f |" % (cid, r["platform"], r["item"], r["qty"], r["kg"], r["basis"], r["qty"] * r["kg"]))
    out["rows"] = "\n".join(L)
    # time terms
    L = ["| Term | Value | Basis |", "|---|---|---|",
         "| rivet arm's move from its wait to the approach: mean (used) / most of %d planned | %.2f / %.2f s | J's plans |" % (terms["n"], terms["move_mean"], terms["move_max"]),
         "| rivet approach / retreat (means) | %.2f / %.2f s | J's plans |" % (terms["appr"], terms["ret"]),
         "| rivet set | %.1f s | J's process time (ours; 310) |" % RIVET_S,
         "| move between a rivet arm's two holes | %.2f s | ours: a KR 20 rail arm's planned 1.79 s set move |" % HOLE_TO_HOLE_S,
         "| tack = hold of the module arm (K4) | %.2f s | the mean move + approach + rivet |" % (terms["move_mean"] + terms["appr"] + RIVET_S),
         "| finish after the tack (K4) | %.2f s | retreat + hole-to-hole + approach + rivet + retreat |" % (
             terms["ret"] + HOLE_TO_HOLE_S + terms["appr"] + RIVET_S + terms["ret"])]
    out["terms"] = "\n".join(L)
    # sensitivity on the loaded-move factor
    fs = [1.0, 1.15, 1.3, 1.5]
    L = ["| Id | " + " | ".join("f_load %.2f" % f for f in fs) + " | used, with the most tack move (%.2f s) |" % terms["move_max"],
         "|---" * (len(fs) + 2) + "|"]
    for cid, (c, m, d, be) in res.items():
        if c.get("ref"):
            continue
        L.append("| %s | %s | %.2f |" % (cid, " | ".join("%.2f" % derive(c, plans, terms, f_load=f)["mix"] for f in fs),
                                        derive(c, plans, terms, tack_max=True)["mix"]))
    out["sensitivity"] = "\n".join(L)
    # stowed arms: J's checked stow poses (layout) and 319's for the four rivet arms
    lay = json.load(open(LAYOUT))
    stw = {a["name"]: a["stow_joints_deg"] for a in lay["arms"]}
    cases = [("KR 210 on its 1.20 m pedestal (J; C1, C2, C5)", "kr210_r2700_2", stw["module_arm_b"], 1.20),
             ("KR 210 on the skid, 0.41 m (C3, C6)", "kr210_r2700_2", stw["module_arm_b"], LOW_Z),
             ("KR 20 rail arm, 1.10 m (all)", "kr20_r1810_2", stw["rail_arm_0"], 1.10),
             ("KR 10 nut arm, 0.85 m (all)", "kr10_r1100_2", stw["nut_arm_0"], 0.85),
             ("KR 20 rivet arm, 0.45 m, 319's stow (C1)", "kr20_r1810_2", [90, -150, 120, 0, 0, 0], 0.45),
             ("KR 10 rivet arm, 0.90 m, 319's stow (C2-C6)", "kr10_r1100_2", [90, -150, 140, 0, 60, 0], 0.90)]
    L = ["| Arm, base height | Stow joints deg | Highest joint origin above ground m / + link half-width (ours) (envelope 2.896) | Extent from the base axis with half-width, x / y m |",
         "|---|---|---|---|"]
    for what, model, jd, z in cases:
        bx = stow_box(model, jd, z)
        L.append("| %s | %s | %.2f / %.2f | %+.2f..%+.2f / %+.2f..%+.2f |" % (what, jd, bx["origins"], bx["top"], bx["dx"][0], bx["dx"][1], bx["dy"][0], bx["dy"][1]))
    out["stow"] = "\n".join(L)
    return out, res, plans, terms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None)
    ap.add_argument("--stops", default=None, help="a candidate id: its stops, bay by bay")
    a = ap.parse_args()
    os.chdir(REPO)
    out, res, plans, terms = tables()
    if a.stops:
        c = res[a.stops][0]
        det = []
        derive(c, plans, terms, detail=det)
        print("| at | bay | stop | arm | modules | J's set move start | ready | start | set end | arm end | rivets end | rail end |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in det:
            print("| %d | %d | %d | %s | %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f |" % r)
        return 0
    text = "".join("<!-- %s -->\n%s\n\n" % (k, v) for k, v in out.items())
    if a.check:
        readme = open(a.check).read()
        bad = [k for k, v in out.items() if "<!-- %s -->\n%s\n" % (k, v) not in readme]
        for cid, (c, m, d, be) in res.items():
            print("%s %.0f kg %.2f s a module" % (cid, m["cell"], d["mix"]))
        if bad:
            print("README tables differ: %s" % ", ".join(bad))
            return 1
        print("README tables: match")
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
