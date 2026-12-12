#!/usr/bin/env python3
"""Writes the bound file of a line of fixed stations (rover_cell/bound/line_bound.h,
bound.md "A line of fixed stations", run 291) from the layout and its committed plan.
Standard library only; run from the repository's root.

  python3 -I rover_cell/bound/line_terms.py rover_cell/layouts/rover_cell_line_f.json \
      rover_cell/plans/rover_cell_line_f.json > rover_cell/bound/rover_cell_line_f.json

Every value carries its basis. What is read from where:
  - stops: the layout's staging (one stage a stop); exchange: the plan's events (tube_in,
    clamp = the first stop's align, the least transfer = the index, bay_out);
  - kinds: process_s of the layout's work rows plus the line's additions
    (layout/layout_line.h: the hold-down on rail_set and strap_bolt, the rivet sets and the
    heads' drop on module_set; with rivet_arms one rivet's work on module_set, the arms' own
    rows otherwise left out; with fasten_at_seat, layout/layout_seat.h, that rivet's work
    starts with the set's, so only what it lasts beyond the set is added), checked against
    the plan's least work segment of the kind;
    legs from the layout's approaches;
  - arms: each arm's set kind and parts (its work rows), whether it takes its part (a
    rail_take or module_take row), leg_time_optimal; its motion as layout_terms.py has it
    (tool_speed = sum of datasheet joint speed x lever, to_full_speed_s from the plan) and
    stock_bay_m, the least distance from its stock (the rail magazine's pick point, or each
    place of the pallet whose points are its takes) to its set points at every stop, less
    the legs at both ends and half a module's thickness (a lower distance, never higher).
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_terms as lt  # noqa: E402  (same directory: levers, speeds, bay_points, rng)


def val(v, basis):
    return {"value": v, "basis": basis}


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    layout = json.load(open(argv[1]))
    plan = json.load(open(argv[2]))
    name = layout["name"]
    line = layout["line"]
    tube = layout["tube"]
    approaches = {a["kind"]: a for a in layout["approaches"]}
    fig = plan["figures"]
    bays = plan["bays"]
    events0 = [e for e in plan["events"] if e.get("bay", 0) == 0]

    def event(kind):
        e = next(e for e in events0 if e["kind"] == kind)
        return round(e["t1"] - e["t0"], 6)

    transfers = [round(e["t1"] - e["t0"], 6) for e in plan["events"] if e["kind"] == "transfer"]
    last_out = max(e["t1"] for e in plan["events"] if e["kind"] == "bay_out")

    # The line's additions to the work rows' process seconds (layout/layout_line.h).
    hold = line.get("hold_down_s", 0.0)  # Absent under rails_held (run 303).
    extra = {
        "rail_set": (hold, "+ line.hold_down_s %.3f" % hold),
        "strap_bolt": (hold, "+ line.hold_down_s %.3f" % hold),
    }
    pair = any("pair" in t for a in layout["arms"] for t in a.get("tools", []))  # Run 331.
    held = line.get("rivet_arms", False)  # Run 304: arms set the rivets; the module is held.
    if held and line.get("fasten_at_seat", False):
        rivet = min(w["process_s"] for w in layout["work"] if w["kind"] == "rivet")
        over = max(
            0.0, rivet - min(w["process_s"] for w in layout["work"] if w["kind"] == "module_set")
        )
        extra["module_set"] = (
            over,
            "+ %.3f, what one rivet's work %.3f lasts beyond the set's "
            "(line.rivet_arms with line.fasten_at_seat: the module arm holds "
            "the module until its rivets' work ends, each from the seat on)" % (over, rivet),
        )
    elif held:
        rivet = min(w["process_s"] for w in layout["work"] if w["kind"] == "rivet")
        extra["module_set"] = (
            rivet,
            "+ one rivet's work %.3f (line.rivet_arms: the module "
            "arm holds the module until its rivets' work ends, each after "
            "the set's work)" % rivet,
        )
    else:
        rivets = (
            math.ceil(line["rivets_a_module"] / line["rivet_heads"]) * line["rivet_set_s"]
            + line["heads_clear_s"]
        )
        extra["module_set"] = (
            rivets,
            "+ ceil(rivets_a_module / rivet_heads) x rivet_set_s + heads_clear_s = %.3f" % rivets,
        )
    works = {}
    for a in plan["arms"]:
        steps = {s["number"]: s for s in plan["steps"]}
        segs = a["segments"]
        for i, g in enumerate(segs):
            if g["kind"] == "work":
                what = " ".join(steps[g["step"]]["what"].split()[:2])
                t1 = g["t1"]
                # Under rivet_arms a module set's work and its hold (the wait after it).
                if (
                    held
                    and what == "set module"
                    and i + 1 < len(segs)
                    and segs[i + 1]["kind"] == "wait"
                    and segs[i + 1]["step"] == g["step"]
                ):
                    t1 = segs[i + 1]["t1"]
                works.setdefault(what, []).append(t1 - g["t0"])
    word = {
        "rail_take": "take rail",
        "module_take": "take module",
        "rail_set": "set rail",
        "module_set": "set module",
        "strap_bolt": "bolt rail",
    }
    kinds = {}
    for k in ("rail_take", "rail_set", "strap_bolt", "module_take", "module_set"):
        rows = [w for w in layout["work"] if w["kind"] == k]
        base = min(w["process_s"] for w in rows)
        add, why = extra.get(k, (0.0, ""))
        process = round(base + add, 6)
        if k == "module_set" and pair:  # Run 331: one visit sets a stop's two modules.
            process = round((base + add) / 2.0, 6)
            why += (
                ", halved: a two-module gripper sets a stop's two modules in one visit (task 331)"
            )
        planned = min(works.get(word[k], [math.inf]))
        if planned + 1e-6 < process:
            raise SystemExit("%s: the plan's least work %.6f is under %.6f" % (k, planned, process))
        ap = approaches[k]
        kinds[k] = {
            "process_s": val(
                process,
                "layout: work[kind=%s].process_s %.3f %s (the plan's least "
                "work segment of a %s: %.3f)" % (k, base, why, word[k], planned),
            ),
            "approach_m": val(ap["approach_m"], "layout: approaches[kind=%s].approach_m" % k),
            "retreat_m": val(ap["retreat_m"], "layout: approaches[kind=%s].retreat_m" % k),
        }

    def world(p, offset):
        return (tube["axis_x"] + p[0], tube["plain_end_y"] + offset + p[1], tube["axis_z"] + p[2])

    stages = layout["staging"]["stages"]
    stops = []
    for st in stages:
        rails = lt.rng(st["rails"]) if st["rails"] != "" else []
        modules = lt.rng(st["modules"]) if st["modules"] != "" else []
        stops.append(
            {
                "name": st["name"],
                "rails": val(rails, "layout: staging.stages[%s].rails" % st["name"]),
                "modules": val(modules, "layout: staging.stages[%s].modules" % st["name"]),
            }
        )

    def set_points(kind, parts):
        out = []
        for st in stages:
            rails = lt.rng(st["rails"]) if st["rails"] != "" else []
            modules = lt.rng(st["modules"]) if st["modules"] != "" else []
            mine = [x for x in (modules if kind == "module_set" else rails) if x in parts]
            if kind == "module_set":
                pts = lt.bay_points(kind, [], mine)
            else:
                pts = lt.bay_points(kind, mine, [])
            out += [world(p, st["tube_offset_m"]) for p in pts]
        return out

    arms = []
    for arm in layout["arms"]:
        rows = [w for w in layout["work"] if w["arm"] == arm["name"]]
        if rows and all(w["kind"] == "rivet" for w in rows):
            continue  # A rivet arm (run 304): its work is in its module's set's process_s.
        sets = [w for w in rows if w["kind"] in ("rail_set", "strap_bolt", "module_set")]
        takes = [w for w in rows if w["kind"] in ("rail_take", "module_take")]
        if len(sets) != 1 or len(takes) > 1:
            raise SystemExit(
                "arm %s: one set kind and at most one take, found %s"
                % (arm["name"], [w["kind"] for w in rows])
            )
        kind, parts = sets[0]["kind"], lt.rng(sets[0]["points"])
        tool = next(t for t in arm["tools"] if t["name"] == arm["first_tool"])
        lv, sp = lt.levers(arm["model"], tool["length"]), lt.speeds(arm["model"])
        speed = sum(math.radians(s) * r for s, r in zip(sp, lv))
        entry = {
            "name": arm["name"],
            "sets": kind,
            "parts": val(parts, "layout: work[arm=%s, kind=%s].points" % (arm["name"], kind)),
            "leg_time_optimal": val(
                arm.get("leg_time_optimal", 0),
                "layout: arms[%s].leg_time_optimal (legs floored bang-bang when > 0)" % arm["name"],
            ),
        }
        least, why = 0.0, "the arm takes nothing"
        if takes:
            take = takes[0]["kind"]
            entry["takes"] = take
            stock = []
            if take == "rail_take":
                stock = [tuple(s["pick_pos"]) for s in layout["stocks"] if s["part"] == "rail"]
                where = "the rail magazine's pick point"
                slack = 0.0
            else:
                mine = set(lt.rng(takes[0]["points"]))
                for p in layout["pallets"]:
                    if not mine & set(lt.rng(p["points"])):
                        continue
                    yaw = math.radians(p["yaw_deg"])
                    for j in range(p["modules"]):
                        ly = (j - (p["modules"] - 1) / 2.0) * p["pitch"]
                        stock.append(
                            (
                                p["pos"][0] - ly * math.sin(yaw),
                                p["pos"][1] + ly * math.cos(yaw),
                                p["base_height"] + lt.MODULE_WIDTH / 2,
                            )
                        )
                where = "every place of its pallet (module centre, less half its thickness)"
                slack = lt.MODULE_THICK / 2
            legs = min(
                approaches[take]["retreat_m"] + approaches[kind]["approach_m"],
                approaches[kind]["retreat_m"] + approaches[take]["approach_m"],
            )
            least = min(math.dist(a, b) for a in stock for b in set_points(kind, parts))
            least = max(0.0, least - slack - legs)
            why = (
                "line_terms.py: least distance from %s to the arm's %s points at every stop, less %.3f m of legs"
                % (
                    where,
                    kind,
                    legs,
                )
            )
        entry["motion"] = {
            "tool_speed_m_s": val(
                round(speed, 4),
                "layout_terms.py's rule: %s (%s), the sum of "
                "datasheet joint speed x lever, levers %s m, speeds %s deg/s"
                % (arm["name"], arm["model"], [round(x, 4) for x in lv], sp),
            ),
            "to_full_speed_s": val(fig.get("to_full_speed_s", 0.3), "plan.figures.to_full_speed_s"),
            "stock_bay_m": val(round(least, 4), why),
        }
        arms.append(entry)

    out = {
        "name": name,
        "form": "line",
        "about": "The line's lower bound (rover_cell/bound/line_bound.h, bound.md 'A line of fixed "
        "stations', run 291), written by line_terms.py from %s and its plan." % name,
        "reference_cycle_s": val(
            round(last_out / bays, 6), "plan: the last bay_out's end / %d bays (cycle_s)" % bays
        ),
        "bay": {
            "bays": val(bays, "plan: bays"),
            "modules": val(
                sum(len(s["modules"]["value"]) for s in stops),
                "layout: staging, the modules of every stop",
            ),
        },
        "time_model": {
            k: val(fig[k], "plan.figures.%s" % k)
            for k in ("settle_s", "leg_speed", "leg_accel", "retreat_speed", "retreat_accel")
        },
        "exchange": {
            "tube_in_s": val(event("tube_in"), "plan: bay 0's tube_in event"),
            "align_s": val(
                event("clamp"), "plan: bay 0's clamp event (the rover's align at the first stop)"
            ),
            "index_s": val(
                min(transfers),
                "plan: the least of the %d transfer events (the "
                "rover's drive over line.pitch_m x pitches_a_stop plus "
                "index_settle_s)" % len(transfers),
            ),
            "bay_out_s": val(event("bay_out"), "plan: bay 0's bay_out event"),
        },
        "kinds": kinds,
        "arms": arms,
        "stops": stops,
    }
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
