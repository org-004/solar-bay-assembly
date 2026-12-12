#!/usr/bin/env python3
"""Task 196 R2: a layout and its _m8 variant are one cell.

For each pair (a 9-module layout, its committed _m8 variant):
  1. the variant is exactly what make_m8.py makes of the 9-module file;
  2. walking both files, every place they differ is one the bay's count
     decides, and each such difference is the count's: stage rails and
     modules, hole/rail/module points and stops only lose parts, the order is
     the 9-module order without module 8 (stage by stage), the grips move one
     hold toward the plain end, and the free text that names them. Anything
     else (stations, arms, tools, stocks, positions, margins, process times,
     speeds, legs, the rover's figures and paths) must be equal;
  3. the check of 2 itself fails on a copy of the variant with one station
     moved by 0.1 m, with a process time changed, and with a leg's speed changed.
And in rover_cell/versions.json (task 197 R1): the chosen rover-cell version
carries its 8-module type ("m8"), held as the pairs of PAIRS are (listed there or not,
task 452) and gripping the 9-module bay's holds (task 464), and every recorded m8
layout and plan file has the sha256 its version records.
Exit 0 when all hold.
"""

import copy
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_m8  # noqa: E402

PAIRS = [
    ("rover_cell_v8", "rover_cell_v8_m8"),
    ("rover_cell_v8_ta", "rover_cell_v8_ta_m8"),
    ("rover_cell_v11", "rover_cell_v11_m8"),
    ("rover_cell_v12", "rover_cell_v12_m8"),
    ("rover_cell_v13", "rover_cell_v13_m8"),
    ("rover_cell_v14", "rover_cell_v14_m8"),
    ("rover_cell_v15", "rover_cell_v15_m8"),
    ("rover_cell_v15_legs", "rover_cell_v15_legs_m8"),
    ("rover_cell_v16_legs", "rover_cell_v16_legs_m8"),
    ("rover_cell_v17_legs", "rover_cell_v17_legs_m8"),
    ("rover_cell_line_f", "rover_cell_line_f_m8"),
    ("rover_cell_line_g", "rover_cell_line_g_m8"),
    ("rover_cell_line_h", "rover_cell_line_h_m8"),
    ("rover_cell_line_i", "rover_cell_line_i_m8"),
    ("rover_cell_line_j", "rover_cell_line_j_m8"),
    ("rover_cell_line_k", "rover_cell_line_k_m8"),
    ("rover_cell_line_l", "rover_cell_line_l_m8"),
    ("rover_cell_line_m", "rover_cell_line_m_m8"),
    ("rover_cell_line_n", "rover_cell_line_n_m8"),
    ("rover_cell_line_o", "rover_cell_line_o_m8"),
    ("rover_cell_line_p", "rover_cell_line_p_m8"),
    ("rover_cell_line_q", "rover_cell_line_q_m8"),
    ("rover_cell_line_q_saxm", "rover_cell_line_q_saxm_m8"),
    ("rover_cell_line_q_dock", "rover_cell_line_q_dock_m8"),
    ("rover_cell_line_q_shaded", "rover_cell_line_q_shaded_m8"),
    (
        "rover_cell_line_q_shaded_dock_seat_rails_hover",
        "rover_cell_line_q_shaded_dock_seat_rails_hover_m8",
    ),
    (
        "rover_cell_line_q_shaded_dock_seat_rails_hover_held",
        "rover_cell_line_q_shaded_dock_seat_rails_hover_held_m8",
    ),
    ("rover_cell_line_q_strap", "rover_cell_line_q_strap_m8"),
]
LAYOUTS = os.environ.get("LAYOUT_DIR", "rover_cell/layouts")
VERSIONS = os.environ.get("VERSIONS_JSON", "rover_cell/versions.json")
# Task 464: the registry's sources (task 452, one file a version), which a branch edits and versions.json
# follows on main; the sha256s are read from them where they exist, so that a version rehashed on a branch
# (its "rehashed" list) is held to its new files before the publish job rewrites versions.json.
SOURCES = os.environ.get("VERSIONS_SOURCES", "rover_cell/versions")

# Paths (dotted, list indices as [i]) where the two files may differ.
TEXT = [
    r"name",
    r"title",
    r"summary",
    r"order\.note",
    r"rover\.does",
    r"staging\.why",
    r"staging\.stages\[\d+\]\.(note|held_by)",
]
COUNT = [
    r"bay_modules",
    r"order\.modules(\[\d+\])?",
    r"rover\.grips(\[\d+\])?",
    r"rover\.angle_pin_hold",
    r"staging\.stages\[\d+\]\.(rails|modules)",
    r"work\[\d+\]\.points",
    r"arms\[\d+\]\.stops\.[a-z_]+(\[\d+\])?",
]
ALLOWED = re.compile("^(" + "|".join(TEXT + COUNT) + ")$")


def diffs(a, b, path=""):
    """Leaf paths where a and b differ (a key on one side only is a difference)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = k if not path else path + "." + k
            if k not in a or k not in b:
                out.append(p)
            else:
                out.extend(diffs(a[k], b[k], p))
        return out
    if isinstance(a, list) and isinstance(b, list):
        out = []
        for i in range(max(len(a), len(b))):
            p = "%s[%d]" % (path, i)
            if i >= len(a) or i >= len(b):
                out.append(p)
            else:
                out.extend(diffs(a[i], b[i], p))
        return out
    return [] if a == b else [path]


def faults(l9, l8):
    """What makes l8 more than l9 with a bay of 8 modules; empty when nothing."""
    line = "line" in l9
    # A line (run 284): each arm takes from its own pallet in the bay's order
    # of takes, so a bay of 8 deals the pallets' points anew (make_m8.py).
    out = [
        "%s differs" % p
        for p in diffs(l9, l8)
        if not ALLOWED.match(p) and not (line and re.match(r"pallets\[\d+\]\.points$", p))
    ]
    if l8.get("bay_modules") != 8:
        out.append("bay_modules is %r, not 8" % l8.get("bay_modules"))
    pp = make_m8.parse_points
    for i, (w9, w8) in enumerate(zip(l9["work"], l8["work"])):
        if w9["points"] != w8["points"]:
            if line and w9["kind"] == "module_take":
                pallets = [set(pp(p.get("points", ""))) for p in l8["pallets"]]
                if set(pp(w8["points"])) not in pallets:
                    out.append("work[%d] (module_take) points are not one pallet's" % i)
                continue
            if w9["kind"] in make_m8.HOLE_KINDS:
                lim = 32
            elif w9["kind"] in make_m8.RAIL_KINDS:
                lim = 9
            elif w9["kind"] in make_m8.MODULE_KINDS:
                lim = 8
            else:
                out.append("work[%d] (%s) points changed" % (i, w9["kind"]))
                continue
            if pp(w8["points"]) != [p for p in pp(w9["points"]) if p < lim]:
                out.append(
                    "work[%d] (%s) points are not the 9-module ones less the bay's last"
                    % (i, w9["kind"])
                )
    for i, (a9, a8) in enumerate(zip(l9["arms"], l8["arms"])):
        s9, s8 = a9.get("stops", {}), a8.get("stops", {})
        if set(s9) != set(s8):
            out.append("arms[%d] stop kinds changed" % i)
            continue
        for k in s9:
            if s9[k] != s8[k] and not (len(s8[k]) == len(s9[k]) - 1 and s8[k] == s9[k][:-1]):
                out.append("arms[%d].stops.%s is not the 9-module list less its last" % (i, k))
    st9, st8 = l9["staging"]["stages"], l8["staging"]["stages"]
    for i, (s9, s8) in enumerate(zip(st9, st8)):
        if pp(s8["rails"]) != [r for r in pp(s9["rails"]) if r < 9]:
            out.append("stage %d rails are not the 9-module ones less rail 9" % i)
        if pp(s8["modules"]) != [m for m in pp(s9["modules"]) if m < 8]:
            out.append("stage %d modules are not the 9-module ones less module 8" % i)
    if "order" in l9:
        o9, o8 = l9["order"]["modules"], l8["order"]["modules"]
        for s in st8:
            mods = set(pp(s["modules"]))
            if sorted(m for m in o8 if m in mods) != sorted(mods):
                out.append("the order does not set stage %s's modules" % s["name"])
        # Stage by stage, in the 9-module order of stages.
        flat = [m for s in st8 for m in o8 if m in set(pp(s["modules"]))]
        if flat != o8 or sorted(o8) != sorted(m for m in o9 if m != 8):
            out.append("the order is not the 9-module order's modules, stage by stage")
    r9, r8 = l9["rover"], l8["rover"]
    same = r8["grips"] == r9["grips"] and r8["angle_pin_hold"] == r9["angle_pin_hold"]
    legacy = (
        r8["grips"] == [k - 1 for k in r9["grips"]]
        and r8["angle_pin_hold"] == r9["angle_pin_hold"] - 1
    )
    if not same and not legacy:
        out.append(
            "the rover's grips are neither the 9-module bay's (task 464) nor one hold nearer the plain end"
        )
    return out


def entries():
    """The registry's versions, each as its source file holds it where one exists (task 452: a promotion
    or a rehash reaches versions.json on main after landing); a source versions.json has not numbered yet
    is named by its file."""
    with open(VERSIONS) as f:
        versions = json.load(f)["versions"]
    if not os.path.isdir(SOURCES):
        return versions
    by_layout = {}
    for f in sorted(os.listdir(SOURCES)):
        if f.endswith(".json") and f != "directions.json":
            with open(os.path.join(SOURCES, f)) as fh:
                e = json.load(fh)
            if e.get("layout"):
                by_layout[e["layout"]["path"]] = dict(e, id=os.path.splitext(f)[0])
    out = []
    for v in versions:
        path = (v.get("layout") or {}).get("path")
        out.append(dict(by_layout.pop(path), id=v["id"]) if path in by_layout else v)
    return out + list(by_layout.values())


def chosen_version():
    chosen = [
        v for v in entries() if v.get("direction") == "rover-cell" and v.get("status") == "chosen"
    ]
    return chosen[-1] if chosen else None


def registry_faults():
    """Task 197 R1 on the registry: the chosen rover-cell version carries both types."""
    import hashlib

    out = []
    v = chosen_version()
    if v is not None:
        if not isinstance(v.get("m8"), dict):
            out.append('the chosen version %s carries no 8-module type ("m8")' % v["id"])
        else:
            with open(v["layout"]["path"]) as f9, open(v["m8"]["layout"]["path"]) as f8:
                if json.load(f9)["rover"]["grips"] != json.load(f8)["rover"]["grips"]:
                    out.append(
                        "the chosen version %s's twin does not grip the 9-module bay's holds (task 464)"
                        % v["id"]
                    )
    for v in entries():
        for key in ("layout", "plan"):
            rec = (v.get("m8") or {}).get(key)
            if rec is None:
                continue
            with open(rec["path"], "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != rec["sha256"]:
                    out.append(
                        "%s's m8 %s %s changed since it was registered"
                        % (v["id"], key, rec["path"])
                    )
    return out


def chosen_pair():
    """Task 452: the chosen rover-cell version's pair, held as PAIRS' are without being listed there, so a
    promotion (tools/evolution/promote.sh) needs no edit here."""
    v = chosen_version()
    name = lambda e: os.path.splitext(os.path.basename(e["layout"]["path"]))[0]
    return [(name(v), name(v["m8"]))] if v is not None and isinstance(v.get("m8"), dict) else []


def main():
    fails = registry_faults()
    pairs = PAIRS + [p for p in chosen_pair() if p not in PAIRS]
    for n9, n8 in pairs:
        with open(os.path.join(LAYOUTS, n9 + ".json")) as f:
            l9 = json.load(f)
        with open(os.path.join(LAYOUTS, n8 + ".json")) as f:
            l8 = json.load(f)
        if make_m8.make_m8(l9) != l8 and make_m8.make_m8(l9, legacy=True) != l8:
            fails.append("%s is not make_m8.py's output for %s" % (n8, n9))
        fails.extend("%s: %s" % (n8, x) for x in faults(l9, l8))
        # The test's own teeth: each tamper must be found.
        tampers = []
        t = copy.deepcopy(l8)
        t["arms"][0]["base_pos"][1] += 0.1
        tampers.append(("a station moved by 0.1 m", t))
        t = copy.deepcopy(l8)
        t["work"][0]["process_s"] += 1.0
        tampers.append(("a process time changed", t))
        t = copy.deepcopy(l8)
        t["approach_legs"]["speed"] = 0.5
        tampers.append(("a leg's speed changed", t))
        t = copy.deepcopy(l8)
        if "rail_set" in t["arms"][0].get("stops", {}):
            t["arms"][0]["stops"]["rail_set"][0] += 0.2
            tampers.append(("a stop moved", t))
        else:  # A line's arms stand fixed (run 284): its index is the stop.
            t["line"]["pitch_m"] += 0.1
            tampers.append(("the line's index changed", t))
        for what, t in tampers:
            if not faults(l9, t):
                fails.append("%s: the check misses %s" % (n8, what))
    for x in fails:
        print("FAIL", x)
    print("%d pair(s), %d fault(s)" % (len(pairs), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
