#!/usr/bin/env python3
"""The working system on its trucks (task 338): the chosen cell stowed on its tilt-bed trailer(s),
the reference fleet of rovers on flatbeds, and the whole system in a row, counted and drawn.

    tools/video/transport.sh                # remake the pictures and the record (one command)
    python3 -I tools/video/transport.py --figures   # print the counts from the tree (needs the
                                                    # record's stowed height), change nothing

What it reads: docs/transport/vehicles.json (trucks, trailers, skid, person, limits, each value
published, derived or ours with its source), the chosen version of rover_cell/versions.json and its
scorecard (each platform's mass in transit), interfaces/rover_envelope.json (the rover's size and
mass), site/reference_site.json (the reference fleet) and the checker's transport rows of the chosen
layout (the stowed height; `check_layout <layout> --checks transport`, run by the full remake).

What it counts: skids go on Landoll tilt-beds one after another while the lower deck's length, the
legal gross, height and width all hold; rovers go on flatbeds as many as the deck's length, width
and payload take. Each truck's margins are its limit less its figure; the tightest is the least as
a share of its limit.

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
SKID_GAP_M = 0.10      # ours: between two skids on one deck, for the chains
SKID_NOSE_M = 0.30     # ours: from the deck's front end to the first skid
TRUCK_PITCH_M = 4.2    # ours, drawing only: trucks parked side by side, centre to centre
PICTURE_W, PICTURE_H = 1440, 720   # rendered; written at WIDTH px
WIDTH = 1200
MAX_BYTES = 600_000


def load(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return json.load(f)


def val(d):
    return d["value"]


# ---------------------------------------------------------------- inputs from the tree

def chosen(root=ROOT):
    """The newest chosen version: (id, layout name, scorecard)."""
    reg = load("rover_cell/versions.json", root)
    vs = [v for v in reg["versions"] if v.get("status") == "chosen"]
    if not vs:
        raise SystemExit("no chosen version in rover_cell/versions.json")
    v = max(vs, key=lambda v: int(v["id"][1:]))
    layout = os.path.splitext(os.path.basename(v["layout"]["path"]))[0]
    return v["id"], layout, load(v["scores"], root)


def card_measure(card, name):
    for m in card["measures"]:
        if m["name"] == name:
            return m["value"]
    raise SystemExit("the scorecard has no measure %s" % name)


def envelope(root=ROOT):
    """The rover from the envelope: dimensions, and its mass with every addition the envelope
    lists at its heaviest (steering, drive, sensors, the suspension since task 355, the battery since task 362)."""
    f = {x["name"]: x["value"] for x in load(ENVELOPE, root)["fields"]}
    mass = (f["mass"] + f["steering_added_mass_max"] + f["drive_added_mass_max"] + f["sensors_mass"]
            + f["suspension_added_mass"] + f["battery_added_mass"])
    return {"length_m": f["length"], "width_m": f["width"], "height_m": f["height"],
            "clearance_m": f["ground_clearance"], "track_m": f["track"], "wheelbase_m": f["wheelbase"],
            "mast_y_m": f["mast_y_max"], "mass_kg": round(mass, 1)}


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
        out[k] = {"figure": round(fig, 4), "limit": round(lim, 4), "margin": round(lim - fig, 4), "unit": unit}
    t = min(out, key=lambda k: out[k]["margin"] / out[k]["limit"])
    return out, t


def cell_trucks(data, loads, stowed_top):
    """Skids on tilt-beds in order a, b: a skid joins the last truck while every limit holds."""
    lim, tb, tr, sk = data["limits"], data["tilt_bed"], data["tractor"], data["skid"]
    tare = val(tr["tare_kg"]) + val(tb["tare_kg"])

    def figures(skids):
        used = sum(val(sk["length_m"]) for _ in skids) + SKID_GAP_M * (len(skids) - 1)
        load_kg = sum(loads[s] for s in skids)
        top = val(tb["deck_height_m"]) + max(stowed_top[s] for s in skids)
        return {"gross": (tare + load_kg, val(lim["gross_kg"]), "kg"),
                "height": (top, val(lim["height_m"]), "m"),
                "width": (val(sk["width_m"]), val(lim["width_m"]), "m"),
                "deck length": (used, val(tb["lower_deck_m"]), "m")}

    def fits(skids):
        return all(f <= l for f, l, _ in figures(skids).values())

    groups = []
    for s in sorted(loads):
        if groups and fits(groups[-1] + [s]):
            groups[-1].append(s)
        else:
            groups.append([s])
    trucks = []
    for g in groups:
        m, t = margins(figures(g))
        trucks.append({"trailer": tb["name"], "skids": g, "load_kg": round(sum(loads[s] for s in g), 1),
                       "gross_kg": round(m["gross"]["figure"], 1), "height_m": m["height"]["figure"],
                       "legal": fits(g), "margins": m, "tightest": t})
    return trucks


def rover_trucks(data, rover, fleet, way):
    """Rovers on 53 ft flatbeds as `way` (today or proposed) packs them."""
    lim, fb = data["limits"], data["flatbed"]
    w = data["rovers"][way]
    width = val(w["body_width_m"]) if w.get("body_width_m") else rover["width_m"]
    gap = val(w["gap_along_m"])
    across = val(w["gap_across_m"]) if w.get("gap_across_m") else 0.0
    in_file = int((val(fb["length_m"]) + gap) // (rover["length_m"] + gap))
    abreast = max(1, int((val(lim["width_m"]) + across) // (width + across) + 1e-9))
    by_mass = int(val(fb["payload_kg"]) // rover["mass_kg"])
    per_load = min(in_file * abreast, by_mass)
    tare = val(lim["gross_kg"]) - val(fb["payload_kg"])   # tractor and trailer: the payload's complement
    trucks, left = [], fleet
    while left > 0:
        n = min(per_load, left)
        left -= n
        files = math.ceil(n / abreast)
        figs = {"gross": (tare + n * rover["mass_kg"], val(lim["gross_kg"]), "kg"),
                "height": (val(fb["deck_height_m"]) + rover["height_m"], val(lim["height_m"]), "m"),
                "width": (abreast * width + (abreast - 1) * across, val(lim["width_m"]), "m"),
                "deck length": (files * rover["length_m"] + (files - 1) * gap, val(fb["length_m"]), "m")}
        m, t = margins(figs)
        trucks.append({"trailer": fb["name"], "rovers": n, "abreast": abreast,
                       "load_kg": round(n * rover["mass_kg"], 1), "gross_kg": round(m["gross"]["figure"], 1),
                       "height_m": m["height"]["figure"], "legal": all(x["margin"] >= 0 for x in m.values()),
                       "margins": m, "tightest": t})
    return {"form": w["form"], "how": w["how"], "body_width_m": width, "in_file": in_file,
            "abreast": abreast, "by_mass": by_mass, "per_load": per_load, "trucks": trucks,
            "count": len(trucks)}


def figures(root, stowed_top):
    """Every figure of the record that the tree gives, the stowed height given."""
    data = load(DATA, root)
    vid, layout, card = chosen(root)
    loads = {"a": card_measure(card, "transit_load_a_kg"), "b": card_measure(card, "transit_load_b_kg")}
    rover = envelope(root)
    fleet = fleet_size(root)
    cell = cell_trucks(data, loads, stowed_top)
    today = rover_trucks(data, rover, fleet, "today")
    proposed = rover_trucks(data, rover, fleet, "proposed")
    return {"version": vid, "layout": layout,
            "cell": {"mass_kg": card_measure(card, "mass_in_transit_kg"), "loads_kg": loads,
                     "stowed_top_m": stowed_top, "trucks": cell, "count": len(cell)},
            "rover": rover, "fleet": fleet, "rovers_today": today, "rovers_proposed": proposed,
            "system_trucks": len(cell) + today["count"],
            "system_trucks_proposed": len(cell) + proposed["count"]}


# ---------------------------------------------------------------- drawing

def box(c, h, rgba, what=""):
    return {"type": "box", "pos": [round(x, 4) for x in c], "size": [round(x, 4) for x in h], "rgba": rgba,
            "what": what}


def wheel(x, y, r, w, rgba=(0.12, 0.12, 0.12, 1)):
    return {"type": "cylinder", "pos": [round(x, 4), round(y, 4), round(r, 4)], "size": [r, w / 2, 0],
            "axis": "x", "rgba": list(rgba), "what": "wheel"}


CAB = [0.85, 0.87, 0.9, 1]
CHASSIS = [0.18, 0.18, 0.2, 1]
DECK = [0.35, 0.33, 0.3, 1]
STEEL = [0.45, 0.47, 0.5, 1]
GRATING = [0.62, 0.64, 0.66, 1]
ROVER = [0.95, 0.75, 0.15, 1]
MAST = [0.3, 0.32, 0.36, 1]


def tractor(data, xc, y_nose):
    t = data["tractor"]
    L, H, r = val(t["length_m"]), val(t["cab_height_m"]), val(t["wheel_radius_m"])
    y0 = y_nose - val(t["fifth_wheel_overlap_m"])   # the tractor's rear
    y1 = y0 + L                                     # its front bumper
    g = [box((xc, (y0 + y1) / 2, 0.85), (0.5, L / 2, 0.15), CHASSIS, "tractor frame"),
         box((xc, y1 - 1.0, 1.35), (1.2, 1.0, 0.45), CAB, "tractor hood"),
         box((xc, y1 - 2.9, (H + 1.0) / 2), (1.24, 0.95, (H - 1.0) / 2), CAB, "tractor cab"),
         box((xc, y1 - 2.0, 0.35 + 1.0), (0.4, 0.05, 0.5), CHASSIS, "exhaust stack"),
         box((xc, y0 + 1.0, 1.12), (0.6, 0.6, 0.05), CHASSIS, "fifth wheel"),
         box((xc, y1 + 0.05, 0.75), (1.22, 0.08, 0.22), CHASSIS, "bumper")]
    for y in (y1 - 1.3, y0 + 1.6, y0 + 0.3):
        for s in (-1, 1):
            g.append(wheel(xc + s * 0.95, y, r, 0.55))
    return g


def tilt_bed(data, xc, y_nose):
    tb = data["tilt_bed"]
    L, low, dh = val(tb["length_m"]), val(tb["lower_deck_m"]), val(tb["deck_height_m"])
    W, uh, r = val(tb["width_m"]), val(tb["upper_deck_height_m"]), val(tb["wheel_radius_m"])
    neck = L - low
    g = [box((xc, y_nose - neck / 2, uh - 0.2), (W / 2, neck / 2, 0.2), DECK, "trailer neck"),
         box((xc, y_nose - neck - low / 2, dh - 0.06), (W / 2, low / 2, 0.06), DECK, "trailer lower deck"),
         box((xc, y_nose - neck - low / 2, dh - 0.25), (0.45, low / 2, 0.13), CHASSIS, "trailer main beams")]
    for y in (y_nose - L + 2.2, y_nose - L + 3.3):
        for s in (-1, 1):
            g.append(wheel(xc + s * 0.98, y, r, 0.5))
    return g + tractor(data, xc, y_nose)


def flatbed(data, xc, y_nose):
    fb = data["flatbed"]
    L, dh, W, r = val(fb["length_m"]), val(fb["deck_height_m"]), val(fb["width_m"]), val(fb["wheel_radius_m"])
    g = [box((xc, y_nose - L / 2, dh - 0.06), (W / 2, L / 2, 0.06), DECK, "flatbed deck"),
         box((xc, y_nose - L / 2, dh - 0.3), (0.45, L / 2, 0.18), CHASSIS, "flatbed main beams")]
    for y in (y_nose - L + 1.2, y_nose - L + 2.5):
        for s in (-1, 1):
            g.append(wheel(xc + s * 0.95, y, r, 0.55))
    return g + tractor(data, xc, y_nose)


def skid(data, xc, yc, z0):
    """Run 325's skid from its dimensions, its underside at z0."""
    s = data["skid"]
    L, W, deck = val(s["length_m"]), val(s["width_m"]), val(s["deck_m"])
    d, bf, off = val(s["runner_depth_m"]), val(s["runner_flange_m"]), val(s["runner_offset_m"])
    g = []
    for side in (-1, 1):
        g.append(box((xc + side * off, yc, z0 + d / 2), (bf / 2, L / 2, d / 2), STEEL, "skid runner W14x26"))
    for y in (yc - L / 2 + 0.1, yc + L / 2 - 0.1):
        g.append(box((xc, yc + (y - yc), z0 + d / 2), (W / 2, 0.1, d / 2), STEEL, "skid header"))
    for k in range(1, 5):
        y = yc - L / 2 + k * L / 5
        g.append(box((xc, y, z0 + d / 2), (W / 2, 0.065, d / 2 * 0.9), STEEL, "skid cross member"))
    g.append(box((xc, yc, z0 + deck - 0.0085), (W / 2, L / 2, 0.0085), GRATING, "skid deck grating"))
    return g


def rover_geoms(data, rover, xc, yc, z0, width):
    """Today's or a proposed rover from the envelope's dimensions, masts down, its centre at (xc, yc)."""
    rv = data["rovers"]
    L, cl, top = rover["length_m"], rover["clearance_m"], val(rv["body_top_m"])
    r, tr, wb, my, h = val(rv["wheel_radius_m"]), rover["track_m"], rover["wheelbase_m"], rover["mast_y_m"], rover["height_m"]
    g = [box((xc, yc, z0 + (cl + top) / 2), (width / 2, L / 2, (top - cl) / 2), ROVER, "rover body")]
    for y in (-my, my):
        g.append(box((xc, yc + y, z0 + (top + h - 0.05) / 2), (0.12, 0.12, (h - 0.05 - top) / 2 + 0.02), MAST,
                     "mast, lowered"))
        g.append(box((xc, yc + y, z0 + h - 0.025), (0.2, 0.15, 0.025), MAST, "cradle"))
    for y in (-wb / 2, wb / 2):
        for s in (-1, 1):
            g.append(wheel(xc + s * tr / 2, yc + y, r, 0.165))
            g[-1]["pos"][2] = round(z0 + r, 4)
    return g


def person(data, x, y):
    """A person standing, drawn for scale: capsules and a head."""
    H = val(data["person"]["height_m"])
    k = H / 1.75
    c = [0.2, 0.3, 0.55, 1]
    skin = [0.85, 0.7, 0.55, 1]
    hi = [1.0, 0.55, 0.1, 1]
    g = []
    for s in (-1, 1):
        g.append({"type": "capsule", "pos": [x + s * 0.1 * k, y, 0.45 * k], "size": [0.07 * k, 0.38 * k, 0],
                  "rgba": c, "what": "person"})
        g.append({"type": "capsule", "pos": [x + s * 0.25 * k, y, 1.12 * k], "size": [0.05 * k, 0.27 * k, 0],
                  "rgba": hi, "what": "person"})
    g.append({"type": "capsule", "pos": [x, y, 1.18 * k], "size": [0.17 * k, 0.22 * k, 0], "rgba": hi,
              "what": "person"})
    g.append({"type": "sphere", "pos": [x, y, 1.64 * k], "size": [0.11 * k, 0, 0], "rgba": skin, "what": "person"})
    return g


def rack_centre_x(root, layout):
    """The platforms' centres across the lane in the layout's frame (bay/flat_rack.h:
    gap / 2 + width / 2 either side)."""
    return lane_gap(root, layout) / 2 + 2.438 / 2


def cell_on_trucks(root, data, fig, x0=0.0):
    """Dressing parts for the cell's trucks: geoms, the platform moves, and the first truck's
    centre and length."""
    layout = fig["layout"]
    rx = rack_centre_x(root, layout)
    tb, sk = data["tilt_bed"], data["skid"]
    L, low, dh = val(tb["length_m"]), val(tb["lower_deck_m"]), val(tb["deck_height_m"])
    geoms, moves = [], []
    for i, t in enumerate(fig["cell"]["trucks"]):
        xc = x0 + i * TRUCK_PITCH_M
        geoms += tilt_bed(data, xc, 0.0)
        y = -(L - low) - SKID_NOSE_M
        for s in t["skids"]:
            yc = y - val(sk["length_m"]) / 2
            geoms += skid(data, xc, yc, dh)
            # The layout's platform s: centre (-rx, 0) for a, (+rx, 0) for b (no b_shift on a lane).
            ox = xc + (rx if s == "a" else -rx)
            moves.append({"x_min": -50.0 if s == "a" else 0.0, "x_max": 0.0 if s == "a" else 50.0,
                          "offset": [round(ox, 4), round(yc, 4), round(dh, 4)]})
            y -= val(sk["length_m"]) + SKID_GAP_M
    return geoms, moves


def rovers_on_trucks(data, fig, way, x0):
    rv = fig["rovers_%s" % way]
    fb = data["flatbed"]
    dh = val(fb["deck_height_m"])
    gap = val(data["rovers"][way]["gap_along_m"])
    across = val(data["rovers"][way]["gap_across_m"]) if data["rovers"][way].get("gap_across_m") else 0.0
    w = rv["body_width_m"]
    geoms = []
    for i, t in enumerate(rv["trucks"]):
        xc = x0 + i * TRUCK_PITCH_M
        geoms += flatbed(data, xc, 0.0)
        for k in range(t["rovers"]):
            f, a = divmod(k, t["abreast"])
            x = xc + (a - (t["abreast"] - 1) / 2) * (w + across)
            yc = -0.15 - fig["rover"]["length_m"] / 2 - f * (fig["rover"]["length_m"] + gap)
            geoms += rover_geoms(data, fig["rover"], x, yc, dh, w)
    return geoms


PICTURES = {
    "cell": "the chosen cell stowed on its truck(s)",
    "working": "the same cell set down and working, from the same camera",
    "fleet": "the reference fleet on its trucks, today's rover",
    "fleet_proposed": "the fleet on its trucks with the rover 328 proposes (proposed)",
    "system": "the whole working system on the road",
}


def dressings(root, data, fig):
    """Each picture: its dressing, the viewer's state arguments and its camera."""
    out = {}
    hide = ["two_flat_racks_frame"]
    L = val(data["tilt_bed"]["length_m"])
    n_cell = fig["cell"]["count"]
    # 1. The cell on its truck(s): a person beside the first skid, right side.
    g, moves = cell_on_trucks(root, data, fig)
    g += person(data, 2.1, -6.6)
    span = (n_cell - 1) * TRUCK_PITCH_M
    out["cell"] = {"dress": {"hide_bodies": hide, "moves": moves, "geoms": g},
                   "state": ["--state", "stowed"],
                   "camera": {"lookat": [span / 2, -6.0, 1.9], "distance": 17.0 + 2 * span,
                              "azimuth": 205.0, "elevation": -8.0}}
    # 2. Working, from the same camera about the cell's own centre: the plan at an instant.
    rx = rack_centre_x(root, fig["layout"])
    c = out["cell"]["camera"]
    out["working"] = {"dress": {"geoms": person(data, rx + 1.2 + 1.0, 0.6)},
                      "state": ["--play", "--from-time", str(data.get("working_time_s", 130.0))],
                      "camera": {"lookat": [0.0, -1.3, c["lookat"][2]], "distance": c["distance"],
                                 "azimuth": c["azimuth"], "elevation": c["elevation"]}}
    # 3. The fleet today and proposed: flatbeds side by side, the model hidden.
    for way, key in (("today", "fleet"), ("proposed", "fleet_proposed")):
        n = fig["rovers_%s" % way]["count"]
        g = rovers_on_trucks(data, fig, way, 0.0)
        g += person(data, (n - 1) * TRUCK_PITCH_M + 2.2, -4.0)
        span = (n - 1) * TRUCK_PITCH_M
        out[key] = {"dress": {"hide_model": True, "geoms": g}, "state": ["--state", "stowed"],
                    "camera": {"lookat": [span / 2, -6.5, 1.4], "distance": 20.0 + 0.8 * span,
                               "azimuth": 225.0, "elevation": -16.0}}
    # 4. The whole system: the cell's trucks, then the rovers', side by side.
    # The rovers' trucks first, the cell's nearest the camera.
    n_r = fig["rovers_today"]["count"]
    g, moves = cell_on_trucks(root, data, fig, n_r * TRUCK_PITCH_M)
    g += rovers_on_trucks(data, fig, "today", 0.0)
    n = n_cell + n_r
    span = (n - 1) * TRUCK_PITCH_M
    g += person(data, span + 2.1, -6.6)
    out["system"] = {"dress": {"hide_bodies": hide, "moves": moves, "geoms": g},
                     "state": ["--state", "stowed"],
                     "camera": {"lookat": [span / 2, -6.5, 1.6], "distance": 16.0 + 0.85 * span,
                                "azimuth": 225.0, "elevation": -14.0}}
    for k, p in out.items():
        cam = data.get("cameras", {}).get(k)
        if cam:
            p["camera"].update(cam)
    return out


DRAWN = {
    "cell": "the cell (arms, pedestals, stocks, items) is the layout's own stowed model as the checker's "
            "transport rows build it, moved onto the deck; the skids (run 325's), the trailer, the tractor and "
            "the person are drawn from dimensions",
    "working": "the layout and its committed plan at that instant (arms, platforms, rover, bay), as the "
               "viewer plays it; the person is drawn",
    "fleet": "everything is drawn from dimensions: the rovers from the envelope (body, wheels, masts down), "
             "the trailers, tractors and the person from the data file",
    "fleet_proposed": "as the fleet picture, the rover's body 1.29 m wide (proposed by run 328)",
    "system": "the cell as in its own picture (the layout's stowed model), the rest drawn from dimensions",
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
    out = run(["bazel", "run", "--config=opt", "--config=agent", "//layout:check_layout", "--", layout,
               "--checks", "transport"])
    import re
    tops = {}
    for line in out.splitlines():
        m = re.match(r"transport,rack (a|b) envelope,.*x ([0-9.]+) m from the ground:.*top ([0-9.]+) ", line)
        if m:
            tops[m.group(1)] = round(float(m.group(2)) - float(m.group(3)), 4)
    if set(tops) != {"a", "b"}:
        raise SystemExit("no envelope rows for both racks in the checker's output")
    return tops


def commit():
    head = run(["git", "rev-parse", "--short=7", "HEAD"]).strip()
    dirty = run(["git", "status", "--porcelain", "--untracked-files=no", "--", ".", ":!docs/transport",
                 ":!README.md"]).strip()
    return head + ("+" if dirty else "")


def render(name, layout, pic, tmp):
    dress = os.path.join(tmp, "dress_%s.json" % name)
    with open(dress, "w") as f:
        json.dump(pic["dress"], f)
    raw = os.path.join(tmp, "shot_%s.png" % name)
    c = pic["camera"]
    run(["tools/video/shot_viewer.sh", "//layout:viewer_layout", raw, "%dx%d" % (PICTURE_W, PICTURE_H), layout]
        + pic["state"] + ["--dress", dress, "--lookat", ",".join("%g" % x for x in c["lookat"]),
                          "--distance", "%g" % c["distance"], "--azimuth", "%g" % c["azimuth"],
                          "--elevation", "%g" % c["elevation"], "--no-overlay", "--quit-at", "0"])
    out = os.path.join(OUT_DIR, "%s.png" % name)
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf",
         "scale=%d:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];"
         "[b][p]paletteuse=dither=bayer:bayer_scale=4" % WIDTH, os.path.join(ROOT, out)])
    size = os.path.getsize(os.path.join(ROOT, out))
    if size > MAX_BYTES:
        raise SystemExit("%s is %d bytes, over %d" % (out, size, MAX_BYTES))
    return {"path": out, "bytes": size, "width": WIDTH, "camera": c, "what": PICTURES[name],
            "drawn": DRAWN[name]}


def main(argv):
    if "--figures" in argv:
        rec = load(RECORD)
        print(json.dumps(figures(ROOT, rec["cell"]["stowed_top_m"]), indent=1))
        return 0
    if "--sheet" in argv:   # contact sheets: tools/video/transport.py --sheet NAME az,el,dist ...
        return sheet(argv[argv.index("--sheet") + 1:])
    vid, layout, _ = chosen()
    tops = stowed_top_from_checker(layout)
    fig = figures(ROOT, tops)
    data = load(DATA)
    tmp = os.environ.get("V", os.path.expanduser("~/video"))
    os.makedirs(tmp, exist_ok=True)
    pics = dressings(ROOT, data, fig)
    rec = {"about": "Written by %s (tools/video/transport.py); README's transport section is written from it "
                    "by tools/evolution/pages.py. Masses from the chosen version's scorecard, the rover from %s, "
                    "the fleet from %s, trucks from %s." % (COMMAND, ENVELOPE, SITE, DATA),
           "command": COMMAND, "commit": commit()}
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
    print("%s: the cell on %d truck(s), the fleet of %d on %d, the system on %d" % (
        RECORD, fig["cell"]["count"], fig["fleet"], fig["rovers_today"]["count"], fig["system_trucks"]))
    return 0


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
        run(["tools/video/shot_viewer.sh", "//layout:viewer_layout", out, "720x360", layout] + p["state"] +
            ["--dress", dress, "--lookat", ",".join("%g" % x for x in cam["lookat"]), "--distance", "%g" % dist,
             "--azimuth", "%g" % az, "--elevation", "%g" % el, "--caption", "az %g el %g d %g" % (az, el, dist),
             "--font-scale", "100", "--no-overlay", "--quit-at", "0"])
        tiles.append(out)
    while len(tiles) % 3:
        tiles.append(tiles[-1])
    rows = len(tiles) // 3
    inputs = sum((["-i", t] for t in tiles), [])
    flt = "".join("[%d]" % i for i in range(len(tiles))) + "xstack=inputs=%d:layout=%s" % (
        len(tiles), "|".join("%d_%d" % (720 * (i % 3), 360 * (i // 3)) for i in range(len(tiles))))
    out = os.path.join(tmp, "sheet_%s.jpg" % name)
    run(["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", flt, "-q:v", "4", out])
    print(out, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
