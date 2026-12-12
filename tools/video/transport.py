#!/usr/bin/env python3
"""The working system on its trucks (task 338): the chosen cell stowed on its rollbacks, the reference
fleet of rovers on its rigs, and the whole system in a row, counted and drawn.

    tools/video/transport.sh                # remake the pictures and the record (one command)
    python3 -I tools/video/transport.py --figures   # print the counts from the tree (needs the
                                                    # record's stowed height), change nothing
    python3 -I tools/video/transport.py --check     # exit 1 when any truck at the tree is over a limit

What it reads: docs/transport/vehicles.json (trucks, trailers, skid, person, limits, loading rules, each
value published, derived or ours with its source), the chosen version of rover_cell/versions.json and its
scorecard (each platform's mass in transit), interfaces/rover_envelope.json (the rover's size, its mass
everything counted and its lashing eyes), site/reference_site.json (the reference fleet) and the
checker's transport rows of the chosen layout (the stowed height; `check_layout <layout> --checks
transport`, run by the full remake).

What it counts: since task 422 each platform goes on its own truck (the owner, 2026-12-09), a tandem
low-deck (LCG) rollback (run 413, `docs/transport/two-trucks/`), and is checked for its mass on the deck
against the 10,700 kg gate (bay/flat_rack.h), its drive tandem's load against 34,000 lb (23 CFR 658.17)
by run 413's statics with the platform's own centre of mass along the skid (from the mass rows,
rover_cell/mass/rows.csv, each row placed by the layout where it names an arm or an item; see `along`),
its stowed top on the 47.25 in deck against 13 ft 6 in and its width against 102 in. The winch pull to
load it is reported beside (not a road limit). Since task 434 the rovers go as run 429's way W2 (adopted,
C15): two in single file on a Horizon 40 ft full-tilt gooseneck behind a Ford F-450 DRW pickup, each rig
checked for C16's 50 mm along (between rovers, after both rovers' stop errors) and to the deck's ends and
sides, a person's reach from the ground to every lashing eye, the eyes' rating, the pickup's payload,
GCWR and gooseneck rating, the trailer's GVWR and axles, the rover's climb onto the tilted deck, and
height (`rover_rig`). A truck over any limit is not legal: `--check` and docs/transport/transport_test.py
fail. Each truck's margins are its limit less its figure (or its figure less a least limit); the
tightest is the least as a share of its limit.

What it draws (layout/view_dress.h, through //layout:viewer_layout --dress): the cell is the
layout's own stowed model (`--state stowed`: everything that travels, the arms at their stow
poses), each platform moved onto its trailer's deck; its flat-rack outline is replaced by run
325's skid drawn from dimensions. Tractors, trailers, skids, the rovers and the person are drawn
from the dimensions in the data files, not from any model of the repository.
"""

import json
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = "docs/transport/vehicles.json"
RECORD = "docs/transport/transport.json"
OUT_DIR = "docs/transport"
COMMAND = "tools/video/transport.sh"
ENVELOPE = "interfaces/rover_envelope.json"
SITE = "site/reference_site.json"
MASS_ROWS = "rover_cell/mass/rows.csv"
LB = 0.45359237  # kg a lb
IN = 0.0254  # m an inch
FT = 0.3048  # m a foot
TRUCK_PITCH_M = 4.2  # ours, drawing only: trucks parked side by side, centre to centre
PICTURE_W, PICTURE_H = 1440, 720  # rendered; written at WIDTH px
WIDTH = 1200
MAX_BYTES = 600_000


def load(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return json.load(f)


def val(d):
    return d["value"]


# ---------------------------------------------------------------- inputs from the tree


def chosen(root=ROOT):
    """The chosen version: (id, layout name, scorecard). Task 452: its status is read from the version files
    (rover_cell/versions/<layout>.json, which tools/evolution/promote.sh flips and which promote.sh commits
    with this record), its number from rover_cell/versions.json, which the publish job writes after."""
    reg = load("rover_cell/versions.json", root)
    ids = {v["layout"]["path"]: v["id"] for v in reg["versions"] if v.get("layout")}
    src = os.path.join(root, "rover_cell", "versions")
    vs = (
        [
            load("rover_cell/versions/" + f, root)
            for f in sorted(os.listdir(src))
            if f.endswith(".json") and f != "directions.json"
        ]
        if os.path.isdir(src)
        else reg["versions"]
    )
    vs = [
        dict(v, id=v.get("id") or ids.get(v["layout"]["path"], "v0"))
        for v in vs
        if v.get("status") == "chosen"
    ]
    if not vs:
        raise SystemExit("no chosen version in rover_cell/versions/")
    v = max(vs, key=lambda v: int(v["id"][1:]))
    layout = os.path.splitext(os.path.basename(v["layout"]["path"]))[0]
    return v["id"], layout, load(v["scores"], root)


def card_measure(card, name):
    for m in card["measures"]:
        if m["name"] == name:
            return m["value"]
    raise SystemExit("the scorecard has no measure %s" % name)


def envelope(root=ROOT):
    """The rover from the envelope: dimensions, its lashing eyes (task 434) and its mass everything counted
    (`mass_counted`, which the envelope's test holds equal to mass and every addition: steering, drive,
    sensors, suspension, battery, the frame's masts, carriages and wheels, the eyes)."""
    f = {x["name"]: x["value"] for x in load(ENVELOPE, root)["fields"]}
    return {
        "length_m": f["length"],
        "width_m": f["width"],
        "height_m": f["height"],
        "clearance_m": f["ground_clearance"],
        "track_m": f["track"],
        "wheelbase_m": f["wheelbase"],
        "tyre_od_m": f["tyre_outside_diameter"],
        "steer_lock_rad": f["steering_lock"],
        "mast_y_m": f["mast_y_max"],
        "tube_axis_min_m": f["tube_axis_height_min"],
        "mass_kg": round(f["mass_counted"], 1),
        "drive_force_start_n": f["drive_force_start"],
        "rolling_resistance": f["drive_rolling_resistance"],
        "tie_downs": {
            "count": int(f["tie_down_count"]),
            "x_m": f["tie_down_x"],
            "y_m": f["tie_down_y"],
            "z_m": f["tie_down_z"],
            "protrusion_m": f["tie_down_protrusion"],
            "wll_n": f["tie_down_working_load_limit"],
            "added_mass_kg": f["tie_down_added_mass"],
        },
    }


def fleet_size(root=ROOT):
    """The owner's reference fleet, as the site model takes it."""
    return int(load(SITE, root)["operations"]["fleet"]["value"])


def lane_gap(root, layout):
    return float(load("rover_cell/layouts/%s.json" % layout, root)["rover_lane"]["width_m"])


# ---------------------------------------------------------------- counting


def margins(figures):
    """Each limit less its figure, and the tightest as a share of its limit."""
    out = {}
    for k, (fig, lim, unit) in figures.items():
        out[k] = {
            "figure": round(fig, 4),
            "limit": round(lim, 4),
            "margin": round(lim - fig, 4),
            "unit": unit,
        }
    t = min(out, key=lambda k: out[k]["margin"] / out[k]["limit"])
    return out, t


def layout_places(root, layout):
    """Where each arm, item and stock of the layout stands along the platforms (y, m: the layout's frame,
    +Y along the racks, both centred on y = 0) and what each arm weighs with its pedestal (for the skid's
    cross members under the arms)."""
    lay = load("rover_cell/layouts/%s.json" % layout, root)
    places = {}
    for a in lay.get("arms", []):
        places[a["name"]] = a["base_pos"][1]
    for it in lay.get("items", []):
        boxes = it.get("boxes") or []
        if boxes:
            places[it["name"]] = sum(b["pos"][1] for b in boxes) / len(boxes)
    return lay, places


def named(item):
    """The names a row's item gives in parentheses: 'rail arms (rail_arm_0/1)' -> rail_arm_0, rail_arm_1;
    '(rivet_arm_0a/1a)' -> rivet_arm_0a, rivet_arm_1a; '(rail_arm_0/rail_arm_1)' as written."""
    import re

    out = []
    for group in re.findall(r"\(([^()]*)\)", item):
        for g in group.replace(",", " ").split():
            parts = g.split("/")
            if not re.match(r"^[a-z]+(_[a-z]+)*_[0-9a-z]+$", parts[0]):
                continue
            stem = parts[0].rsplit("_", 1)[0]
            out.append(parts[0])
            out += [q if "_" in q else stem + "_" + q for q in parts[1:]]
    return out


def mass_rows(root, layout):
    """The rows of rover_cell/mass/rows.csv that the layout's scorecard counts (an 8-module twin <name>_m8
    takes <name>'s rows, as layout/cell_mass.h says)."""
    import csv

    base = layout[:-3] if layout.endswith("_m8") else layout
    with open(os.path.join(root, MASS_ROWS), encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if base in r["layouts"].split()]


def along(root, layout, half_length):
    """Each platform's centre of mass along the skid (task 422, R3): every mass row placed at a y with its
    basis. A row naming arms, items or presenters in parentheses stands at their mean y in the layout
    (basis "layout"); a pedestal row likewise by its arms; the skid's cross members under the arms at the
    platform's arms' mean y weighted by arm mass (ours: the rows do not say which pair is under which
    arm); the skid's other members and fittings, both ends alike, at its middle (derived: symmetric);
    a row naming the +Y or -Y end 0.3 m inside it (ours); anything else at the middle (ours: no place in
    the layout, as run 413 assumed for the whole platform)."""
    lay, places = layout_places(root, layout)
    arm_kg = {}
    for r in mass_rows(root, layout):
        if r["category"] == "arms":
            for n in named(r["item"]):
                arm_kg[n] = float(r["unit_kg"])
    out = {}
    for r in mass_rows(root, layout):
        kg = int(r["qty"]) * float(r["unit_kg"])
        item = r["item"]
        names = [n for n in named(item) if n in places]
        if names:
            y, basis = (
                sum(places[n] for n in names) / len(names),
                "layout: mean y of " + "/".join(names),
            )
        elif r["category"] == "skid" and "under arms" in item:
            arms = [a for a in lay["arms"] if a.get("rack") == r["platform"]]
            w = sum(arm_kg.get(a["name"], 1.0) for a in arms)
            y = sum(arm_kg.get(a["name"], 1.0) * a["base_pos"][1] for a in arms) / w
            basis = "ours: at the platform's arms, weighted by arm mass"
        elif r["category"] == "skid":
            y, basis = 0.0, "derived: a member or fitting symmetric about the skid's middle"
        elif "+Y end" in item or "-Y end" in item:
            y = (half_length - 0.3) * (1 if "+Y end" in item else -1)
            basis = "ours: 0.3 m inside the end the row names"
        else:
            y, basis = 0.0, "ours: mid-skid, no place in the layout"
        p = out.setdefault(r["platform"], {"kg": 0.0, "moment": 0.0, "placed_kg": 0.0, "rows": []})
        p["kg"] += kg
        p["moment"] += kg * y
        if not basis.startswith("ours"):
            p["placed_kg"] += kg
        p["rows"].append([item, round(kg, 3), round(y, 3), basis])
    res = {}
    for k, p in sorted(out.items()):
        res[k] = {
            "kg": round(p["kg"], 1),
            "com_m": round(p["moment"] / p["kg"], 4),
            "placed_kg": round(p["placed_kg"], 1),
            "assumed_kg": round(p["kg"] - p["placed_kg"], 1),
            "rows": p["rows"],
        }
    return res


def rollback_loads(rb, load_kg, behind_m):
    """Run 413's statics (two_trucks.py, RB26): the truck a beam on its steer axle and drive tandem, every
    mass at its place, x inches behind the front axle; the platform's centre of mass `behind_m` behind its
    skid's middle. Returns (steer lb, drive tandem lb, gross lb)."""
    fs = val(rb["chassis_front_share"])
    c0 = val(rb["cab_back_in"])
    wb = c0 + val(rb["ca_in"])
    deck_front = c0 + val(rb["headboard_gap_in"])
    deck_len = val(rb["deck_ft"]) * 12.0
    tare = [
        (val(rb["chassis_lb"]), (1 - fs) * wb),
        (val(rb["body_lb"]), deck_front + deck_len / 2.0),
        (val(rb["fluids_lb"]), val(rb["fluids_x_in"])),
    ]
    skid_in = SKID_LENGTH_M / IN
    p_lb = load_kg / LB
    x_p = deck_front + val(rb["skid_nose_in"]) + skid_in / 2.0 + behind_m / IN
    w = sum(m for m, _ in tare) + p_lb
    tandem = (sum(m * x for m, x in tare) + p_lb * x_p) / wb
    return w - tandem, tandem, w


SKID_LENGTH_M = 6.058  # the 20 ft footprint (bay/flat_rack.h), as vehicles.json's skid


def winch_pull_lb(rb, load_kg, mu):
    """The pull to drag a platform up the tilted deck on its runners: W (sin a + mu cos a)."""
    a = math.radians(val(rb["load_angle_deg"]))
    return load_kg / LB * (math.sin(a) + mu * math.cos(a))


def platform_truck(data, s, load_kg, com_m, stowed_top):
    """Platform s alone on its rollback: each limit, its figure and margin, and whether all hold. The skid
    may go on either end first (its padeyes are at both ends): the drive tandem is taken with the centre
    of mass on the rear side of the skid's middle by |com_m|, the worse way round."""
    lim, rb, sk = data["limits"], data["rollback"], data["skid"]
    behind = abs(com_m)
    steer, tandem, gross = rollback_loads(rb, load_kg, behind)
    _, tandem_fwd, _ = rollback_loads(rb, load_kg, -behind)
    deck_h = val(rb["deck_height_in"]) * IN
    top = deck_h + stowed_top
    figs = {
        "mass": (load_kg, val(lim["transit_gate_kg"]), "kg"),
        "drive tandem": (tandem, val(lim["drive_tandem_lb"]), "lb"),
        "height": (top, val(lim["height_m"]), "m"),
        "width": (val(sk["width_m"]), val(lim["width_m"]), "m"),
    }
    m, t = margins(figs)
    legal = all(x["margin"] >= 0 for x in m.values())
    winch = val(rb["winch_lb"])
    pull = winch_pull_lb(rb, load_kg, val(rb["mu_static"]))
    return {
        "trailer": rb["name"],
        "skids": [s],
        "load_kg": round(load_kg, 1),
        "com_m": com_m,
        "com_behind_m": round(behind, 4),
        "gross_kg": round(gross * LB, 1),
        "height_m": m["height"]["figure"],
        "steer_lb": round(steer, 1),
        "tandem_lb": round(tandem, 1),
        "tandem_lb_heavy_end_forward": round(tandem_fwd, 1),
        "deck_height_m": round(deck_h, 5),
        "legal": legal,
        "margins": m,
        "tightest": t,
        "winch": {
            "pull_lb": round(pull, 1),
            "winch_lb": winch,
            "margin_lb": round(winch - pull, 1),
            "mu": val(rb["mu_static"]),
            "angle_deg": val(rb["load_angle_deg"]),
            "pull_poly_lb": round(winch_pull_lb(rb, load_kg, val(rb["mu_poly"])), 1),
            "winch_option_lb": val(rb["winch_option_lb"]),
        },
    }


def cell_trucks(data, loads, stowed_top, com):
    """One platform a truck, a then b (the owner, 2026-12-09; task 422)."""
    return [platform_truck(data, s, loads[s], com[s], stowed_top[s]) for s in sorted(loads)]


G = 9.81
LBF = 4.4482216  # N a lbf


def limit_margins(figures):
    """Each figure against its limit: an upper limit ("max") leaves limit less figure, a lower one ("min")
    figure less limit; the tightest is the least margin as a share of its limit."""
    out = {}
    for k, (fig, lim, unit, kind) in figures.items():
        m = lim - fig if kind == "max" else fig - lim
        out[k] = {
            "figure": round(fig, 4),
            "limit": round(lim, 4),
            "margin": round(m, 4),
            "unit": unit,
            "kind": kind,
        }
    t = min(out, key=lambda k: out[k]["margin"] / abs(out[k]["limit"]))
    return out, t


def climb_deg(rover, grip):
    """The steepest deck the rover drives up unladen (run 429): by its drive's start force against its weight
    and rolling resistance, and by grip; the lesser."""
    w = rover["mass_kg"] * G
    crr = rover["rolling_resistance"]
    by_force = 0.0
    for i in range(4500):
        a = math.radians(i * 0.01)
        if w * (math.sin(a) + crr * math.cos(a)) <= rover["drive_force_start_n"]:
            by_force = i * 0.01
    by_grip = math.degrees(math.atan(grip - crr))
    return min(by_force, by_grip), by_force, by_grip


def most_in_file(deck_len, over, planned, stop):
    """How many rovers in single file a deck takes with its free length shared evenly by the n + 1 spaces, each
    end at least `planned` and each gap between two rovers at least `planned` + `stop` (both rovers' errors)."""
    n = 0
    while True:
        k = n + 1
        s = (deck_len - k * over) / (k + 1)
        if s < planned - 1e-9 or (k > 1 and s < planned + stop - 1e-9):
            return n
        n = k


RIG_BASIS = {
    "gap along": "C16 50 mm (the owner's); the stop error +-0.10 m (run 166) taken for both rovers",
    "deck end": "C16 50 mm; one rover's stop error +-0.10 m (run 166)",
    "deck side": "C16 50 mm; one rover's stop error +-0.10 m (run 166); the deck 102 in (pub, Horizon)",
    "tie-down reach in": "ours: run 429's reach rule, 0.70 m in from where a person stands; the eye on the body's side "
    "(the envelope's tie_down_x), the deck 102 in (pub)",
    "tie-down reach up": "ours: run 429's reach rule, 1.60 m up; the deck 38 in (pub, Horizon), the eye 0.35 m up "
    "(envelope tie_down_z, ours)",
    "tie-downs": "pub: 49 CFR 393.110(b), at least 3; 4 adopted from 393.130(c)",
    "eye rating": "pub: 3/8 in grade 70 chain 6,600 lb WLL (49 CFR 393.108) against the eye's 8,000 daN (RUD LRBS)",
    "pickup payload": "pub: Ford's 4,473 lb payload and 15 % pin; the crew 300 lb ours; the tare pub (Big Tex) + "
    "500 lb ours",
    "trailer GVWR": "pub: Horizon's 25,900 lb; the tare pub (Big Tex's heaviest 25GN) + 500 lb tilt gear, ours",
    "trailer axles": "pub: Horizon's 2 x 12,000 lb; 85 % of the loaded trailer on them (Ford's 15 % pin)",
    "gooseneck towing": "pub: Ford's 32,900 lb gooseneck rating",
    "GCWR": "pub: Ford's 43,500 lb",
    "climb": "ours: the tilted deck at most 15 deg (no maker publishes it); the climb derived from the envelope's "
    "drive_force_start and rolling resistance at the rover's mass (by grip, deck 0.5 ours, 22.8 deg)",
    "height": "pub: 13 ft 6 in (FHWA); the deck 38 in (pub)",
}


def rover_rig(data, rover, k):
    """One rig of run 429's way W2 with k rovers in single file: each limit, its figure and margin, and
    whether all hold. The deck's free length is shared evenly by the k + 1 spaces (ends and gaps); each rover
    stops within stop_error of its mark, so two rovers may close by twice it and a rover and a deck end or
    side by once; C16 must be left after that. A person on the ground reaches every lashing eye (the
    envelope's tie_down_*), no higher and no farther in than run 429's rule. The pickup's payload carries the
    crew and the pin's share of the loaded trailer; the trailer's GVWR, axles, the pickup's gooseneck rating
    and GCWR are its makers'. The rover must climb the tilted deck under its own power."""
    pu, gn, ld, lim = data["pickup"], data["gooseneck"], data["loading"], data["limits"]
    deck_len = val(gn["deck_ft"]) * FT
    deck_w = val(gn["width_in"]) * IN
    deck_h = val(gn["deck_height_in"]) * IN
    over_len = rover["wheelbase_m"] + rover["tyre_od_m"]  # over the wheels
    over_w = max(rover["width_m"], rover["track_m"] + val(ld["tyre_width_in_service_m"]))
    stop, c16 = val(ld["stop_error_m"]), val(ld["c16_m"])
    space = (deck_len - k * over_len) / (k + 1)
    side = (deck_w - over_w) / 2.0
    td = rover["tie_downs"]
    eye_in = deck_w / 2.0 - td["x_m"]
    eye_up = deck_h + td["z_m"]
    trailer_lb = val(gn["tare_lb"]) + val(gn["tilt_gear_lb"]) + k * rover["mass_kg"] / LB
    pin_lb = val(pu["pin_share"]) * trailer_lb
    truck_lb = val(pu["gvwr_lb"]) - val(pu["payload_lb"]) + val(pu["crew_lb"]) + pin_lb
    climb, by_force, by_grip = climb_deg(rover, val(ld["deck_grip"]))
    figs = {}
    if k > 1:
        figs["gap along"] = (space - 2 * stop, c16, "m", "min")
    figs["deck end"] = (space - stop, c16, "m", "min")
    figs["deck side"] = (side - stop, c16, "m", "min")
    figs["tie-down reach in"] = (eye_in, val(ld["reach_in_m"]), "m", "max")
    figs["tie-down reach up"] = (eye_up, val(ld["reach_up_m"]), "m", "max")
    figs["tie-downs"] = (td["count"], val(ld["tiedowns_min"]), "", "min")
    figs["eye rating"] = (val(ld["chain_wll_lb"]), td["wll_n"] / LBF, "lb", "max")
    figs["pickup payload"] = (val(pu["crew_lb"]) + pin_lb, val(pu["payload_lb"]), "lb", "max")
    figs["trailer GVWR"] = (trailer_lb, val(gn["gvwr_lb"]), "lb", "max")
    figs["trailer axles"] = (
        (1 - val(pu["pin_share"])) * trailer_lb,
        val(gn["axles_lb"]),
        "lb",
        "max",
    )
    figs["gooseneck towing"] = (trailer_lb, val(pu["gooseneck_max_lb"]), "lb", "max")
    figs["GCWR"] = (truck_lb + trailer_lb, val(pu["gcwr_lb"]), "lb", "max")
    figs["climb"] = (val(gn["tilt_max_deg"]), climb, "deg", "max")
    figs["height"] = (deck_h + rover["height_m"], val(lim["height_m"]), "m", "max")
    m, t = limit_margins(figs)
    for key in m:
        m[key]["basis"] = RIG_BASIS[key]
    return {
        "trailer": gn["name"],
        "truck": pu["name"],
        "rovers": k,
        "load_kg": round(k * rover["mass_kg"], 1),
        "trailer_lb": round(trailer_lb, 1),
        "pin_lb": round(pin_lb, 1),
        "space_m": round(space, 4),
        "side_m": round(side, 4),
        "over_length_m": round(over_len, 4),
        "over_width_m": round(over_w, 4),
        "eye_in_m": round(eye_in, 4),
        "eye_up_m": round(eye_up, 4),
        "climb_deg": {
            "limit": round(climb, 2),
            "by_force": round(by_force, 2),
            "by_grip": round(by_grip, 2),
        },
        "height_m": m["height"]["figure"],
        "legal": all(x["margin"] >= 0 for x in m.values()),
        "margins": m,
        "tightest": t,
    }


def rover_rigs(data, rover, fleet):
    """The fleet on run 429's way W2 (task 434): rovers_a_rig in single file on each full-tilt gooseneck behind
    a pickup, as many rigs as the fleet needs. A rig over any limit is not legal, and transport.py --check and
    docs/transport/transport_test.py fail."""
    ld, gn = data["loading"], data["gooseneck"]
    per = int(val(ld["rovers_a_rig"]))
    rigs, left = [], fleet
    while left > 0:
        k = min(per, left)
        left -= k
        rigs.append(rover_rig(data, rover, k))
    over_len = rover["wheelbase_m"] + rover["tyre_od_m"]
    most = most_in_file(
        val(gn["deck_ft"]) * FT, over_len, val(ld["planned_gap_m"]), val(ld["stop_error_m"])
    )
    minutes, people = val(ld["minutes_a_rig"]), int(val(ld["people_a_rig"]))
    return {
        "way": ld["way"],
        "how": ld["how"],
        "per_load": per,
        "most_the_deck_takes": most,
        "trucks": rigs,
        "count": len(rigs),
        "vehicles_a_rig": 2,
        "loading": {
            "minutes_a_rig": minutes,
            "people_a_rig": people,
            "person_hours": round(len(rigs) * minutes * people / 60.0, 2),
            "elapsed_h_one_crew": round(len(rigs) * minutes / 60.0, 2),
        },
    }


def figures(root, stowed_top):
    """Every figure of the record that the tree gives, the stowed height given."""
    data = load(DATA, root)
    vid, layout, card = chosen(root)
    loads = {
        "a": card_measure(card, "transit_load_a_kg"),
        "b": card_measure(card, "transit_load_b_kg"),
    }
    rover = envelope(root)
    fleet = fleet_size(root)
    centres = along(root, layout, val(data["skid"]["length_m"]) / 2.0)
    cell = cell_trucks(data, loads, stowed_top, {k: centres[k]["com_m"] for k in loads})
    rigs = rover_rigs(data, rover, fleet)
    return {
        "version": vid,
        "layout": layout,
        "cell": {
            "mass_kg": card_measure(card, "mass_in_transit_kg"),
            "loads_kg": loads,
            "stowed_top_m": stowed_top,
            "centre_of_mass": centres,
            "trucks": cell,
            "count": len(cell),
        },
        "rover": rover,
        "fleet": fleet,
        "rovers": rigs,
        "system_trucks": len(cell) + rigs["count"],
    }


def failures(fig):
    """Every truck of the record over a limit, in words; empty when all travel legally."""
    out = []
    for t in fig["cell"]["trucks"] + fig["rovers"]["trucks"]:
        if not t["legal"]:
            over = [
                "%s %s %s (limit %s)" % (k, m["figure"], m["unit"], m["limit"])
                for k, m in t["margins"].items()
                if m["margin"] < 0
            ]
            out.append(
                "%s, %s: %s"
                % (t["trailer"], t.get("skids") or "%d rovers" % t["rovers"], "; ".join(over))
            )
    return out


# ---------------------------------------------------------------- drawing


def box(c, h, rgba, what=""):
    return {
        "type": "box",
        "pos": [round(x, 4) for x in c],
        "size": [round(x, 4) for x in h],
        "rgba": rgba,
        "what": what,
    }


def wheel(x, y, r, w, rgba=(0.12, 0.12, 0.12, 1)):
    return {
        "type": "cylinder",
        "pos": [round(x, 4), round(y, 4), round(r, 4)],
        "size": [r, w / 2, 0],
        "axis": "x",
        "rgba": list(rgba),
        "what": "wheel",
    }


CAB = [0.85, 0.87, 0.9, 1]
CHASSIS = [0.18, 0.18, 0.2, 1]
DECK = [0.35, 0.33, 0.3, 1]
STEEL = [0.45, 0.47, 0.5, 1]
GRATING = [0.62, 0.64, 0.66, 1]
ROVER = [0.95, 0.75, 0.15, 1]
MAST = [0.3, 0.32, 0.36, 1]


def rollback(data, xc):
    """The tandem LCG rollback from its dimensions: the deck's front (headboard) at y = 0, its deck behind
    (-y), the cab ahead (+y); the front axle cab_back_in ahead of the cab's back, the drive tandem's
    centre ca_in behind it, its axles 52 in apart (run 413)."""
    rb = data["rollback"]
    dh, W = val(rb["deck_height_in"]) * IN, val(rb["width_in"]) * IN
    deck_len = val(rb["deck_ft"]) * 12.0 * IN
    gap, c0, ca = (
        val(rb["headboard_gap_in"]) * IN,
        val(rb["cab_back_in"]) * IN,
        val(rb["ca_in"]) * IN,
    )
    H, r = val(rb["cab_height_m"]), val(rb["wheel_radius_m"])
    front = gap + c0
    tandem = gap + c0 - (c0 + ca)
    nose = front + 1.0
    g = [
        box(
            (xc, (nose - deck_len) / 2, 0.85),
            (0.5, (nose + deck_len) / 2, 0.15),
            CHASSIS,
            "truck frame",
        ),
        box((xc, -deck_len / 2, dh - 0.08), (W / 2, deck_len / 2, 0.08), DECK, "rollback deck"),
        box(
            (xc, -deck_len / 2, dh - 0.25), (0.5, deck_len / 2, 0.09), CHASSIS, "rollback subframe"
        ),
        box((xc, -0.05, dh + 0.6), (W / 2, 0.05, 0.6), CHASSIS, "headboard"),
        box((xc, gap + 1.0, (H + 1.0) / 2), (1.22, 1.0, (H - 1.0) / 2), CAB, "truck cab"),
        box(
            (xc, gap + 2.0 + (nose - gap - 2.0) / 2, 1.4),
            (1.2, (nose - gap - 2.0) / 2, 0.4),
            CAB,
            "truck hood",
        ),
        box((xc, nose + 0.05, 0.75), (1.22, 0.08, 0.22), CHASSIS, "bumper"),
    ]
    for y in (front, tandem - 0.66, tandem + 0.66):
        for s in (-1, 1):
            g.append(wheel(xc + s * 0.95, y, r, 0.55))
    return g


def skid(data, xc, yc, z0):
    """Run 325's skid from its dimensions, its underside at z0."""
    s = data["skid"]
    L, W, deck = val(s["length_m"]), val(s["width_m"]), val(s["deck_m"])
    d, bf, off = val(s["runner_depth_m"]), val(s["runner_flange_m"]), val(s["runner_offset_m"])
    g = []
    for side in (-1, 1):
        g.append(
            box(
                (xc + side * off, yc, z0 + d / 2),
                (bf / 2, L / 2, d / 2),
                STEEL,
                "skid runner W14x26",
            )
        )
    for y in (yc - L / 2 + 0.1, yc + L / 2 - 0.1):
        g.append(box((xc, yc + (y - yc), z0 + d / 2), (W / 2, 0.1, d / 2), STEEL, "skid header"))
    for k in range(1, 5):
        y = yc - L / 2 + k * L / 5
        g.append(box((xc, y, z0 + d / 2), (W / 2, 0.065, d / 2 * 0.9), STEEL, "skid cross member"))
    g.append(
        box((xc, yc, z0 + deck - 0.0085), (W / 2, L / 2, 0.0085), GRATING, "skid deck grating")
    )
    return g


def pickup_rig(data, xc):
    """A rover rig from its dimensions: the gooseneck's deck front at y = 0 and its deck behind (-y), its
    neck ahead over the pickup's box, the pickup's rear axle under the hitch."""
    pu, gn = data["pickup"], data["gooseneck"]
    L, dh, W = val(gn["deck_ft"]) * FT, val(gn["deck_height_in"]) * IN, val(gn["width_in"]) * IN
    neck, r = val(gn["neck_m"]), val(gn["wheel_radius_m"])
    hitch = val(pu["hitch_ahead_m"])
    g = [
        box((xc, -L / 2, dh - 0.06), (W / 2, L / 2, 0.06), DECK, "gooseneck tilt deck"),
        box((xc, -L / 2, dh - 0.24), (0.45, L / 2, 0.12), CHASSIS, "gooseneck main beams"),
        box((xc, neck / 2, dh + 0.55), (0.55, neck / 2, 0.12), CHASSIS, "gooseneck neck"),
        box((xc, 0.05, dh + 0.3), (W / 2, 0.05, 0.3), CHASSIS, "gooseneck front"),
        box((xc, hitch, dh + 0.25), (0.12, 0.12, 0.3), CHASSIS, "gooseneck coupler"),
    ]
    for y in (-L + 1.6, -L + 2.6):
        for s in (-1, 1):
            g.append(wheel(xc + s * 0.95, y, r, 0.5))
    PL, wb, H, PW, pr = (
        val(pu["length_m"]),
        val(pu["wheelbase_m"]),
        val(pu["cab_height_m"]),
        val(pu["width_m"]),
        val(pu["wheel_radius_m"]),
    )
    rear_axle = hitch
    front_axle = rear_axle + wb
    y0 = rear_axle - (PL - wb) / 2.0 - 0.15  # its rear bumper
    y1 = y0 + PL  # its front bumper
    g += [
        box((xc, (y0 + y1) / 2, 0.62), (0.45, PL / 2, 0.12), CHASSIS, "pickup frame"),
        box(
            (xc, (y0 + rear_axle + 1.3) / 2, 0.98),
            (PW / 2, (rear_axle + 1.3 - y0) / 2, 0.25),
            CAB,
            "pickup box",
        ),
        box(
            (xc, front_axle - 0.75, (H + 0.75) / 2), (0.99, 1.05, (H - 0.75) / 2), CAB, "pickup cab"
        ),
        box(
            (xc, (front_axle + 0.3 + y1) / 2, 1.1),
            (0.99, (y1 - front_axle - 0.3) / 2, 0.3),
            CAB,
            "pickup hood",
        ),
        box((xc, y1, 0.6), (1.0, 0.06, 0.18), CHASSIS, "bumper"),
    ]
    for y, s_list in ((front_axle, (-0.85, 0.85)), (rear_axle, (-0.95, -0.65, 0.65, 0.95))):
        for s in s_list:
            g.append(wheel(xc + s, y, pr, 0.28))
    return g


def rover_dress(data, rover, x, y, z):
    """A rover with the rover's look (viewer/rover_look.h, task 432), drawn by the viewer from the
    envelope's dimensions: its centre on the deck at (x, y, z), masts down."""
    ld = data["loading"]
    return {
        "pos": [round(x, 4), round(y, 4), round(z, 4)],
        "width": rover["width_m"],
        "length": rover["length_m"],
        "body_bottom": rover["clearance_m"],
        "body_top": val(ld["rover_body_top_m"]),
        "track": rover["track_m"],
        "wheelbase": rover["wheelbase_m"],
        "steer_lock": rover["steer_lock_rad"],
        "mast_y": [-rover["mast_y_m"], rover["mast_y_m"]],
        "tube_axis": rover["tube_axis_min_m"],
        "tube_radius": val(ld["tube_radius_m"]),
        "what": "rover, masts down",
    }


def rovers_on_rigs(data, fig, x0):
    """The rigs side by side from x0, each with its rovers in file, as the record spaces them."""
    dh = val(data["gooseneck"]["deck_height_in"]) * IN
    over = fig["rover"]["wheelbase_m"] + fig["rover"]["tyre_od_m"]
    geoms, rovers = [], []
    for i, t in enumerate(fig["rovers"]["trucks"]):
        xc = x0 + i * TRUCK_PITCH_M
        geoms += pickup_rig(data, xc)
        for k in range(t["rovers"]):
            yc = -(t["space_m"] + over / 2.0) - k * (over + t["space_m"])
            rovers.append(rover_dress(data, fig["rover"], xc, yc, dh))
    return geoms, rovers


def person(data, x, y):
    """A person standing, drawn for scale: capsules and a head."""
    H = val(data["person"]["height_m"])
    k = H / 1.75
    c = [0.2, 0.3, 0.55, 1]
    skin = [0.85, 0.7, 0.55, 1]
    hi = [1.0, 0.55, 0.1, 1]
    g = []
    for s in (-1, 1):
        g.append(
            {
                "type": "capsule",
                "pos": [x + s * 0.1 * k, y, 0.45 * k],
                "size": [0.07 * k, 0.38 * k, 0],
                "rgba": c,
                "what": "person",
            }
        )
        g.append(
            {
                "type": "capsule",
                "pos": [x + s * 0.25 * k, y, 1.12 * k],
                "size": [0.05 * k, 0.27 * k, 0],
                "rgba": hi,
                "what": "person",
            }
        )
    g.append(
        {
            "type": "capsule",
            "pos": [x, y, 1.18 * k],
            "size": [0.17 * k, 0.22 * k, 0],
            "rgba": hi,
            "what": "person",
        }
    )
    g.append(
        {
            "type": "sphere",
            "pos": [x, y, 1.64 * k],
            "size": [0.11 * k, 0, 0],
            "rgba": skin,
            "what": "person",
        }
    )
    return g


def rack_centre_x(root, layout):
    """The platforms' centres across the lane in the layout's frame (bay/flat_rack.h:
    gap / 2 + width / 2 either side)."""
    return lane_gap(root, layout) / 2 + 2.438 / 2


def cell_on_trucks(root, data, fig, x0=0.0):
    """Dressing parts for the cell's trucks: geoms and the platform moves, one platform a rollback, its
    skid's front end at the headboard and the layout's +Y end toward the cab."""
    layout = fig["layout"]
    rx = rack_centre_x(root, layout)
    rb, sk = data["rollback"], data["skid"]
    dh = val(rb["deck_height_in"]) * IN
    geoms, moves = [], []
    for i, t in enumerate(fig["cell"]["trucks"]):
        xc = x0 + i * TRUCK_PITCH_M
        geoms += rollback(data, xc)
        for s in t["skids"]:
            yc = -val(rb["skid_nose_in"]) * IN - val(sk["length_m"]) / 2
            geoms += skid(data, xc, yc, dh)
            # The layout's platform s: centre (-rx, 0) for a, (+rx, 0) for b (no b_shift on a lane).
            ox = xc + (rx if s == "a" else -rx)
            moves.append(
                {
                    "x_min": -50.0 if s == "a" else 0.0,
                    "x_max": 0.0 if s == "a" else 50.0,
                    "offset": [round(ox, 4), round(yc, 4), round(dh, 4)],
                }
            )
    return geoms, moves


PICTURES = {
    "cell": "the chosen cell stowed on its trucks, one platform a tandem LCG rollback",
    "working": "the same cell set down and working, from the same camera",
    "fleet": "the reference fleet on its rigs: two rovers in file on each full-tilt gooseneck behind a pickup (W2)",
    "system": "the whole working system on the road: the platforms' 2 rollbacks and the rovers' rigs, a person for scale",
}


def dressings(root, data, fig):
    """Each picture: its dressing, the viewer's state arguments and its camera."""
    out = {}
    hide = ["two_flat_racks_frame"]
    n_cell = fig["cell"]["count"]
    # 1. The cell on its trucks: a person beside the first skid, right side.
    g, moves = cell_on_trucks(root, data, fig)
    g += person(data, -2.1, -3.0)
    span = (n_cell - 1) * TRUCK_PITCH_M
    out["cell"] = {
        "dress": {"hide_bodies": hide, "moves": moves, "geoms": g},
        "state": ["--state", "stowed"],
        "camera": {
            "lookat": [span / 2, -2.0, 1.6],
            "distance": 14.0 + 1.5 * span,
            "azimuth": 300.0,
            "elevation": -18.0,
        },
    }
    # 2. Working, from the same camera about the cell's own centre: the plan at an instant.
    rx = rack_centre_x(root, fig["layout"])
    c = out["cell"]["camera"]
    out["working"] = {
        "dress": {"geoms": person(data, rx + 1.2 + 1.0, 0.6)},
        "state": ["--play", "--from-time", str(data.get("working_time_s", 130.0))],
        "camera": {
            "lookat": [0.0, -1.3, c["lookat"][2]],
            "distance": c["distance"],
            "azimuth": c["azimuth"],
            "elevation": c["elevation"],
        },
    }
    # 3. The fleet on its rigs (W2, task 434): side by side, the model hidden.
    n = fig["rovers"]["count"]
    g, rv = rovers_on_rigs(data, fig, 0.0)
    g += person(data, (n - 1) * TRUCK_PITCH_M + 2.2, -4.0)
    span = (n - 1) * TRUCK_PITCH_M
    out["fleet"] = {
        "dress": {"hide_model": True, "geoms": g, "rovers": rv},
        "state": ["--state", "stowed"],
        "camera": {
            "lookat": [span / 2, -4.5, 1.2],
            "distance": 18.0 + 0.9 * span,
            "azimuth": 225.0,
            "elevation": -16.0,
        },
    }
    # 4. The whole system: the rovers' rigs, then the cell's rollbacks nearest the camera, a person beside.
    g, moves = cell_on_trucks(root, data, fig, n * TRUCK_PITCH_M)
    g2, rv = rovers_on_rigs(data, fig, 0.0)
    g += g2
    n_all = n_cell + n
    span = (n_all - 1) * TRUCK_PITCH_M
    g += person(data, span + 2.1, -5.0)
    out["system"] = {
        "dress": {"hide_bodies": hide, "moves": moves, "geoms": g, "rovers": rv},
        "state": ["--state", "stowed"],
        "camera": {
            "lookat": [span / 2, -4.5, 1.4],
            "distance": 16.0 + 0.55 * span,
            "azimuth": 240.0,
            "elevation": -20.0,
        },
    }
    for k, p in out.items():
        cam = data.get("cameras", {}).get(k)
        if cam:
            p["camera"].update(cam)
    return out


DRAWN = {
    "cell": "the cell (arms, pedestals, stocks, items) is the layout's own stowed model as the checker's "
    "transport rows build it, each platform moved onto its own rollback's deck; the skids (run 325's), "
    "the rollbacks and the person are drawn from dimensions",
    "working": "the layout and its committed plan at that instant (arms, platforms, rover, bay), as the "
    "viewer plays it; the person is drawn",
    "fleet": "the rovers with the rover's look (viewer/rover_look.h, task 432) at the envelope's dimensions, masts "
    "down, as the record spaces them on the deck; the goosenecks, pickups and the person from the data file",
    "system": "the cell as in its own picture (the layout's stowed model), the rovers as in the fleet's, the rest "
    "drawn from dimensions",
}


# ---------------------------------------------------------------- running


def run(cmd, **kw):
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-2000:] + r.stderr[-2000:])
        raise SystemExit("failed: %s" % " ".join(cmd))
    return r.stdout


def stowed_top_from_checker(layout):
    """Each platform's stowed top above the skid's underside: the transport rows' envelope height
    less its top margin."""
    out = run(
        [
            "bazel",
            "run",
            "--config=opt",
            "--config=agent",
            "//layout:check_layout",
            "--",
            layout,
            "--checks",
            "transport",
        ]
    )
    import re

    tops = {}
    for line in out.splitlines():
        m = re.match(
            r"transport,rack (a|b) envelope,.*x ([0-9.]+) m from the ground:.*top ([0-9.]+) ", line
        )
        if m:
            tops[m.group(1)] = round(float(m.group(2)) - float(m.group(3)), 4)
    if set(tops) != {"a", "b"}:
        raise SystemExit("no envelope rows for both racks in the checker's output")
    return tops


def commit():
    head = run(["git", "rev-parse", "--short=7", "HEAD"]).strip()
    dirty = run(
        [
            "git",
            "status",
            "--porcelain",
            "--untracked-files=no",
            "--",
            ".",
            ":!docs/transport",
            ":!README.md",
        ]
    ).strip()
    return head + ("+" if dirty else "")


def render(name, layout, pic, tmp):
    dress = os.path.join(tmp, "dress_%s.json" % name)
    with open(dress, "w") as f:
        json.dump(pic["dress"], f)
    raw = os.path.join(tmp, "shot_%s.png" % name)
    c = pic["camera"]
    run(
        [
            "tools/video/shot_viewer.sh",
            "//layout:viewer_layout",
            raw,
            "%dx%d" % (PICTURE_W, PICTURE_H),
            layout,
        ]
        + pic["state"]
        + [
            "--dress",
            dress,
            "--lookat",
            ",".join("%g" % x for x in c["lookat"]),
            "--distance",
            "%g" % c["distance"],
            "--azimuth",
            "%g" % c["azimuth"],
            "--elevation",
            "%g" % c["elevation"],
            "--no-overlay",
            "--quit-at",
            "0",
        ]
    )
    out = os.path.join(OUT_DIR, "%s.png" % name)
    run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            raw,
            "-vf",
            "scale=%d:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];"
            "[b][p]paletteuse=dither=bayer:bayer_scale=4" % WIDTH,
            os.path.join(ROOT, out),
        ]
    )
    size = os.path.getsize(os.path.join(ROOT, out))
    if size > MAX_BYTES:
        raise SystemExit("%s is %d bytes, over %d" % (out, size, MAX_BYTES))
    return {
        "path": out,
        "bytes": size,
        "width": WIDTH,
        "camera": c,
        "what": PICTURES[name],
        "drawn": DRAWN[name],
    }


def main(argv):
    if "--figures" in argv:
        rec = load(RECORD)
        print(json.dumps(figures(ROOT, rec["cell"]["stowed_top_m"]), indent=1))
        return 0
    if (
        "--check" in argv
    ):  # every truck legal at the tree (the record's stowed height): exit 1 if not
        fig = figures(ROOT, load(RECORD)["cell"]["stowed_top_m"])
        bad = failures(fig)
        rv = fig["rovers"]
        r0 = rv["trucks"][0]
        print(
            "rovers: %d on %d rigs of %d (%s), the deck takes %d; tightest %s; cell: %d rollbacks; system %d vehicles"
            % (
                fig["fleet"],
                rv["count"],
                rv["per_load"],
                rv["way"],
                rv["most_the_deck_takes"],
                r0["tightest"],
                fig["cell"]["count"],
                fig["system_trucks"],
            )
        )
        for k in sorted(
            r0["margins"], key=lambda k: r0["margins"][k]["margin"] / abs(r0["margins"][k]["limit"])
        )[:4]:
            m = r0["margins"][k]
            print(
                "  %s: %s of %s %s, margin %s"
                % (k, m["figure"], m["limit"], m["unit"], m["margin"])
            )
        for b in bad:
            print("NOT LEGAL: " + b)
        print("transport --check: %s" % ("FAILED" if bad else "ok"))
        return 1 if bad else 0
    if "--sheet" in argv:  # contact sheets: tools/video/transport.py --sheet NAME az,el,dist ...
        return sheet(argv[argv.index("--sheet") + 1 :])
    vid, layout, _ = chosen()
    tops = stowed_top_from_checker(layout)
    fig = figures(ROOT, tops)
    data = load(DATA)
    tmp = os.environ.get("V", os.path.expanduser("~/video"))
    os.makedirs(tmp, exist_ok=True)
    pics = dressings(ROOT, data, fig)
    rec = {
        "about": "Written by %s (tools/video/transport.py); README's transport section is written from it "
        "by tools/evolution/pages.py. Masses from the chosen version's scorecard, the rover from %s, "
        "the fleet from %s, trucks from %s." % (COMMAND, ENVELOPE, SITE, DATA),
        "command": COMMAND,
        "commit": commit(),
    }
    rec.update(fig)
    rec["limits"] = {k: val(v) for k, v in data["limits"].items()}
    rec["pictures"] = {}
    for name, pic in pics.items():
        rec["pictures"][name] = render(name, layout, pic, tmp)
        if name == "working":
            rec["pictures"][name]["at_s"] = float(pic["state"][-1])
        print("%s: %d bytes" % (rec["pictures"][name]["path"], rec["pictures"][name]["bytes"]))
    with open(os.path.join(ROOT, RECORD), "w") as f:
        f.write(json.dumps(rec, indent=1) + "\n")
    print(
        "%s: the cell on %d truck(s), the fleet of %d on %d rigs, the system on %d"
        % (RECORD, fig["cell"]["count"], fig["fleet"], fig["rovers"]["count"], fig["system_trucks"])
    )
    bad = failures(fig)
    for b in bad:
        print("NOT LEGAL: " + b)
    return 1 if bad else 0


def sheet(args):
    """Contact sheet: one picture at several cameras, tiled 3 wide, for choosing the camera."""
    name, cams = args[0], args[1:]
    vid, layout, _ = chosen()
    rec = load(RECORD)
    fig = figures(ROOT, rec["cell"]["stowed_top_m"])
    pic = dressings(ROOT, load(DATA), fig)[name]
    tmp = os.environ.get("V", os.path.expanduser("~/video"))
    tiles = []
    for i, c in enumerate(cams):
        az, el, dist = (float(x) for x in c.split(","))
        p = dict(pic, camera=dict(pic["camera"], azimuth=az, elevation=el, distance=dist))
        dress = os.path.join(tmp, "sheet_dress.json")
        with open(dress, "w") as f:
            json.dump(p["dress"], f)
        out = os.path.join(tmp, "sheet_%d.png" % i)
        cam = p["camera"]
        run(
            ["tools/video/shot_viewer.sh", "//layout:viewer_layout", out, "720x360", layout]
            + p["state"]
            + [
                "--dress",
                dress,
                "--lookat",
                ",".join("%g" % x for x in cam["lookat"]),
                "--distance",
                "%g" % dist,
                "--azimuth",
                "%g" % az,
                "--elevation",
                "%g" % el,
                "--caption",
                "az %g el %g d %g" % (az, el, dist),
                "--font-scale",
                "100",
                "--no-overlay",
                "--quit-at",
                "0",
            ]
        )
        tiles.append(out)
    while len(tiles) % 3:
        tiles.append(tiles[-1])
    rows = len(tiles) // 3
    inputs = sum((["-i", t] for t in tiles), [])
    flt = "".join("[%d]" % i for i in range(len(tiles))) + "xstack=inputs=%d:layout=%s" % (
        len(tiles),
        "|".join("%d_%d" % (720 * (i % 3), 360 * (i // 3)) for i in range(len(tiles))),
    )
    out = os.path.join(tmp, "sheet_%s.jpg" % name)
    run(
        ["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", flt, "-q:v", "4", out]
    )
    print(out, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
