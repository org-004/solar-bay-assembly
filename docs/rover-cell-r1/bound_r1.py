#!/usr/bin/env python3
"""R4: the floor of cycle_s for the re-based cell (run 163). Standard library + the repo's tools.

    python3 -I docs/rover-cell-r1/bound_r1.py [--no-run]

1. The stage terms: layout_terms.py on rover_cell_r1.json (v4's plan for transfer_s and
   to_full_speed_s; the r1 layout is not planned) into a copy of rover_cell_v4.json; for 8 and
   10 modules, v4_m8 / v4_m10's bay counts and stages with r1's stations (run 141's files).
2. The exchange, from interfaces/rover_envelope.json's cell speeds (3.0 m/s, 2.0 m/s^2) and field
   speeds (1.0 m/s, 1.0 m/s^2, library rover-speed.md), the layout's grip/align times and paths:
   (a) one rover that returns: it carries the bay out of the cell, to the field, places it and
       comes back empty to the feeder, D metres of field each way;
   (b) a second rover follows in as the first leaves (drive-through: tube in at +Y while the
       finished bay leaves at -Y, both on the same 5.75 m profile, 0.854 m apart).
3. Writes rover_cell/bound/rover_cell_r1{,_m8,_m10}_{one,two}.json and runs cycle_bound on each.
"""

import copy
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B = os.path.join(ROOT, "rover_cell", "bound")


def env():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        return {x["name"]: x["value"] for x in json.load(f)["fields"]}


def drive(d, v, a):
    """DriveSeconds of layout/layout_rover.h: d/v + v/a, or 2 sqrt(d/a) short of v."""
    if d <= 0:
        return 0.0
    return d / v + v / a if d >= v * v / a else 2 * math.sqrt(d / a)


E = env()
VC, AC = E["speed_cell"], E["accel_cell"]
VF, AF = E["speed_travel"], E["accel_travel"]
GRIP, ALIGN = 5.0, 5.0  # rover figures grip_close_s, align_s (ours, as v4)
PATH = 5.75  # tube_in / bay_out paths of the layout (v4's)
BAY = 10.616  # bay length (bay/; library parts)
PLAIN_STAGE1, OFFSET_STAGE3 = -2.474, -5.72
# Field work of one placement (library rover.md, runs 119, 161):
ENTRY = 6.54  # 90 deg/s design steering, serial (161/162)
PLACE = 4.359  # placement fastened before release (119)
EXIT = 7.16  # exit at 30 deg/s (161; 5.28 s at 180 deg/s)
FIELD_WORK = ENTRY + PLACE + EXIT


def exchange(case, D=0.0):
    t_path = drive(PATH, VC, AC)
    first_in = GRIP + t_path + ALIGN
    last_out = t_path  # no release in the cell: the rover keeps the bay
    if case == "two":
        between = t_path + ALIGN  # the next rover's 5.75 m in, as the bay goes out
        basis = (
            "second rover follows in: release 0 (the rover keeps the bay and leaves for the "
            "field) + the next rover, its tube gripped at the feeder while the bay was built, "
            "drives %.2f m in (%.3f s at %.1f m/s, %.1f m/s^2) while the bay drives %.2f m out "
            "on the same profile, gap %.3f m held + align %.1f s"
            % (PATH, t_path, VC, AC, PATH, gap_two(), ALIGN)
        )
    else:
        back = (PLAIN_STAGE1 + PATH) - (PLAIN_STAGE1 + OFFSET_STAGE3 - PATH)  # drop-off to feeder
        t_field = 2 * drive(D, VF, AF) + FIELD_WORK
        between = t_path + t_field + drive(back, VC, AC) + GRIP + t_path + ALIGN
        basis = (
            "one rover returns: bay out %.2f m (%.3f s) + field %.0f m each way at %.1f m/s, "
            "%.1f m/s^2 (2 x %.3f s) + entry %.2f + placement %.3f + exit %.2f s + back "
            "through the lane to the feeder %.2f m (%.3f s) + grip %.1f + tube in %.3f + "
            "align %.1f"
            % (
                PATH,
                t_path,
                D,
                VF,
                AF,
                drive(D, VF, AF),
                ENTRY,
                PLACE,
                EXIT,
                back,
                drive(back, VC, AC),
                GRIP,
                t_path,
                ALIGN,
            )
        )
    return {
        "first_in_s": {
            "value": round(first_in, 6),
            "basis": "derived (run 163): grip %.1f + tube in %.2f m %.3f s + align %.1f"
            % (GRIP, PATH, t_path, ALIGN),
        },
        "between_s": {"value": round(between, 6), "basis": "derived (run 163): " + basis},
        "last_out_s": {
            "value": round(last_out, 6),
            "basis": "derived (run 163): bay out %.2f m, %.3f s; no release in the cell"
            % (PATH, t_path),
        },
    }


def gap_two():
    """Gap between the leaving bay's +Y end and the arriving tube's plain end, held on equal profiles."""
    bay_end = PLAIN_STAGE1 + OFFSET_STAGE3 + BAY
    tube_plain = PLAIN_STAGE1 + PATH
    return tube_plain - bay_end


def run_bound(path):
    out = subprocess.run(
        [
            "bazel",
            "run",
            "--config=agent",
            "--ui_event_filters=-info,-stderr",
            "--noshow_progress",
            "//rover_cell/bound:cycle_bound",
            "--",
            os.path.relpath(path, ROOT),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    txt = out.stdout
    get = lambda pat: float(re.search(pat, txt).group(1))
    stages = re.search(r"^stages\s+([\d.]+)\s+([\d.]+)\s+(.*)$", txt, re.M)
    return {
        "bound": get(r"bound_s ([\d.]+)"),
        "binding": re.search(r"binding (\S+)", txt).group(1),
        "share": get(r"\) / 3 = ([\d.]+) s"),
        "window": float(stages.group(1)),
        "steady": get(r"steady interval \(bays -> infinity\) ([\d.]+)"),
        "stages": stages.group(3),
        "text": txt,
    }


def main(argv):
    run = "--no-run" not in argv
    terms = os.path.join(B, "rover_cell_r1_terms.json")
    base = json.load(open(os.path.join(B, "rover_cell_v4.json")))
    base["name"] = "rover_cell_r1"
    json.dump(base, open(terms, "w"), indent=1)
    subprocess.run(
        [
            sys.executable,
            "-I",
            os.path.join(B, "layout_terms.py"),
            terms,
            os.path.join(ROOT, "rover_cell/layouts/rover_cell_r1.json"),
            os.path.join(ROOT, "rover_cell/plans/rover_cell_v4.json"),
            "--write",
        ],
        check=True,
        capture_output=True,
    )
    r1 = json.load(open(terms))
    os.remove(terms)
    print("exchange (s): first_in / between / last_out")
    for case in ("two", "one"):
        x = exchange(case)
        print(
            "  %s: %.3f / %.3f / %.3f"
            % (case, x["first_in_s"]["value"], x["between_s"]["value"], x["last_out_s"]["value"])
        )
    print(
        "  (b) gap between the leaving bay and the arriving tube: %.3f m (C16 0.05 m)" % gap_two()
    )
    results = {}
    for m, src in ((9, None), (8, "rover_cell_v4_m8.json"), (10, "rover_cell_v4_m10.json")):
        p = copy.deepcopy(r1)
        if src:
            v = json.load(open(os.path.join(B, src)))
            p["bay"] = v["bay"]
            p["staging"]["stages"] = v["staging"]["stages"]
            p["stations"]["rail_arm"]["motion"]["stock_bay_m"] = v["stations"]["rail_arm"][
                "motion"
            ]["stock_bay_m"]
            p["reference_cycle_s"] = v["reference_cycle_s"]
        for case in ("two", "one"):
            q = copy.deepcopy(p)
            q["name"] = "rover_cell_r1%s_%s" % ("" if m == 9 else "_m%d" % m, case)
            q["about"] = (
                "rover_cell_r1 (run 163): v4's bound file with the stations, stages and moves "
                "of layouts/rover_cell_r1.json by layout_terms.py (v4's plan for transfer_s), "
                "%d modules (run 141's stages for 8 and 10), and the exchange of the rover "
                "beneath the modules, case %s, by docs/rover-cell-r1/bound_r1.py."
                % (
                    m,
                    "(b) a second rover follows in"
                    if case == "two"
                    else "(a) one rover returns, D = 0 m of field each way",
                )
            )
            q["exchange"] = exchange(case)
            path = os.path.join(B, q["name"] + ".json")
            with open(path, "w") as f:
                json.dump(q, f, indent=1)
                f.write("\n")
            if run:
                results[(m, case)] = run_bound(path)
    if not run:
        return 0
    print("\nmodules case   bound_s  binding  exchange_share  window  steady_interval")
    for (m, case), r in sorted(results.items()):
        print(
            "%7d %-5s %9.3f  %-7s %8.3f %12.3f %10.3f"
            % (m, case, r["bound"], r["binding"], r["share"], r["window"], r["steady"])
        )
    print("\nstage terms at 9 modules:", results[(9, "two")]["stages"])
    print(
        "\n(a) one rover that returns, by field distance D each way (cycle_s floor over 3 bays / steady interval):"
    )
    for m in (8, 9, 10):
        w = results[(m, "one")]["window"]
        row = []
        for D in (0, 10, 25, 50, 100):
            x = exchange("one", D)
            c = (
                x["first_in_s"]["value"] + x["last_out_s"]["value"] + 2 * x["between_s"]["value"]
            ) / 3 + w
            row.append("D %3d m: %.2f / %.2f" % (D, c, x["between_s"]["value"] + w))
        print("  %d modules: " % m + "; ".join(row))
    for name in ("rover_cell_r1_two", "rover_cell_r1_one"):
        out = subprocess.run(
            [
                "bazel",
                "run",
                "--config=agent",
                "--ui_event_filters=-info,-stderr",
                "--noshow_progress",
                "//rover_cell/bound:cycle_bound",
                "--",
                "rover_cell/bound/%s.json" % name,
                "--levers",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        ).stdout
        print("\nlevers on %s (cycle_bound --levers):" % name)
        print(out[out.index("# levers") :].rstrip() if "# levers" in out else out[-800:])
    print(
        "  each metre of D adds %.3f s to cycle_s (3 bays) and %.3f s to the steady interval"
        % (2 * 2 / VF / 3, 2 / VF)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
