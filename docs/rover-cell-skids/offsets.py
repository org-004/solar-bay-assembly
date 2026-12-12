#!/usr/bin/env python3
"""Line J with platform b set down off its place: the checker's pose rows (task 325, R3).

Writes copies of rover_cell_line_j.json, each in its own directory under --out, with every
rack-"b" arm and item moved rigidly as platform b would be: across (x), along (y), height (z),
heading (about z), tilt across (about the platform's long axis, y) and tilt along (about x),
about the centre of b's deck top. Runs check_layout --checks reach,clearance,approach on each
and prints, per offset, the rows that fail and the first of them. The lane row is analytic
(layout/layout_rover_rows.cc's formula with platform b's inner edge moved).

Platform b's own deck and side rails are geoms the checker places from the lane width; a layout
copy cannot move them. rack_pose.patch (a probe, never for main) makes check_layout move them
by SBA_B_POSE, which this script sets; without the patch, rows of b's arms against b's own rack
members are wrong for height and tilt and are flagged "a rack member". Item boxes keep their
axes (a 1.0 m box turned 1 deg is off 9 mm at a corner).

  git apply docs/rover-cell-skids/rack_pose.patch
  bazel build --config=agent //layout:check_layout
  mkdir -p /tmp/probe && cp -rL bazel-bin/layout/check_layout bazel-bin/layout/check_layout.runfiles /tmp/probe/
  git apply -R docs/rover-cell-skids/rack_pose.patch
  python3 -I docs/rover-cell-skids/offsets.py --checker /tmp/probe/check_layout \
      --runfiles /tmp/probe/check_layout.runfiles/_main --edges    # the grid and each way's edge
"""

import argparse
import csv
import io
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAYOUT = os.path.join(REPO, "rover_cell", "layouts", "rover_cell_line_j.json")
RUNFILES = os.path.join(REPO, "bazel-bin", "layout", "check_layout.runfiles", "_main")
CHECKER = os.path.join(REPO, "bazel-bin", "layout", "check_layout")
NAME = "rover_cell_line_j"

# Platform b: inner long side at width_m / 2, 2.438 m wide, deck top 0.37 m (parts.md).
RACK_W, RACK_L, DECK_Z = 2.438, 6.058, 0.37

AXES = {  # name: (unit, kind index), kind: 0..2 translation x, y, z; 3..5 rotation z, y, x
    "across": ("mm", 0),
    "along": ("mm", 1),
    "height": ("mm", 2),
    "heading": ("deg", 3),
    "tilt across": ("deg", 4),
    "tilt along": ("deg", 5),
}
GRID = {"mm": [10, 25, 50, 100], "deg": [0.25, 0.5, 1.0]}


def rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    if axis == "z":
        return [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    if axis == "y":
        return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def app(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def rpy_matrix(rpy_deg):  # layout/layout_model.cc Rpy: Rz(yaw) Ry(pitch) Rx(roll)
    r, p, y = (math.radians(v) for v in rpy_deg)
    return mul(rot("z", y), mul(rot("y", p), rot("x", r)))


def matrix_rpy(m):
    pitch = math.asin(max(-1.0, min(1.0, -m[2][0])))
    roll = math.atan2(m[2][1], m[2][2])
    yaw = math.atan2(m[1][0], m[0][0])
    return [round(math.degrees(v), 6) for v in (roll, pitch, yaw)]


def moved(layout, axis, value):
    """The layout with platform b moved by value (mm or deg) along one axis."""
    v = [0.0] * 6
    v[AXES[axis][1]] = value / 1000.0 if AXES[axis][1] < 3 else value
    return moved_pose(layout, v)


def moved_pose(layout, v):
    """Platform b moved by v = [dx, dy, dz m, heading, tilt across, tilt along deg]:
    turned by Rz(heading) Ry(tilt across) Rx(tilt along) about its deck top's centre, then
    shifted (the order rack_pose.patch uses)."""
    d = json.loads(json.dumps(layout))
    t = list(v[:3])
    r = mul(
        rot("z", math.radians(v[3])),
        mul(rot("y", math.radians(v[4])), rot("x", math.radians(v[5]))),
    )
    half = d["rover_lane"]["width_m"] / 2.0
    pivot = [half + RACK_W / 2.0, 0.0, DECK_Z]

    def point(p):
        q = app(r, [p[i] - pivot[i] for i in range(3)])
        return [round(pivot[i] + q[i] + t[i], 6) for i in range(3)]

    for a in d["arms"]:
        if a.get("rack") != "b" or a.get("lane_floor"):
            continue
        a["base_pos"] = point(a["base_pos"])
        a["base_rpy_deg"] = matrix_rpy(mul(r, rpy_matrix(a["base_rpy_deg"])))
        if "track" in a:
            a["track"]["beam"]["pos"] = point(a["track"]["beam"]["pos"])
    for group in ("items", "stocks"):
        for it in d.get(group, []):
            if it.get("rack") != "b" or it.get("lane_floor"):
                continue
            for b in it.get("boxes", []):
                b["pos"] = point(b["pos"])
            if "pick_pos" in it:
                it["pick_pos"] = point(it["pick_pos"])
    # The module pallet's dock beside b (x > 0) is pinned to b's skid: it moves with b.
    for p in d.get("pallets", []):
        if p["pos"][0] > 0:
            q = point([p["pos"][0], p["pos"][1], DECK_Z])
            p["pos"] = [q[0], q[1], round(p["pos"][2] + q[2] - DECK_Z, 6)]
            p["yaw_deg"] = round(p["yaw_deg"] + v[3], 6)
    return d


def lane_row(layout, axis, value):
    """Least gap rover to platforms, m, as layout_rover_rows.cc's 'lane, heading' row,
    with b's inner edge at its worst end moved by the offset."""
    f = layout["rover"]["figures"]
    lane = layout["rover_lane"]
    h = math.radians(f["heading_error_deg"]["value"])
    turned = f["width_m"]["value"] * math.cos(h) + f["length_m"]["value"] * math.sin(h)
    half = turned / 2.0 + f["position_error_across_m"]["value"]
    axis_x = layout["tube"]["axis_x"]
    edge_b = lane["width_m"] / 2.0  # b's inner side where it stands, not the layout's band
    kind = AXES[axis][1]
    if kind == 0:
        edge_b += min(0.0, value / 1000.0)
    elif kind == 3:
        edge_b -= abs(math.sin(math.radians(value))) * RACK_L / 2.0
    side_a = (axis_x - half) + lane["width_m"] / 2.0
    side_b = edge_b - (axis_x + half)
    return min(side_a, side_b)


def pose_env(axis, value):
    v = [0.0] * 6
    kind = AXES[axis][1]
    v[kind] = value / 1000.0 if kind < 3 else value
    return " ".join("%.9g" % x for x in v)


def run(layout, workdir, checker, runfiles, pose="0 0 0 0 0 0"):
    os.makedirs(workdir, exist_ok=True)
    with open(os.path.join(workdir, NAME + ".json"), "w") as f:
        json.dump(layout, f, indent=1)
    env = dict(os.environ, LAYOUT_DIR=workdir, SBA_B_POSE=pose)
    out = subprocess.run(
        [checker, NAME, "--checks", "reach,clearance,approach"],
        cwd=runfiles,
        env=env,
        capture_output=True,
        text=True,
    )
    rows = [
        r
        for r in csv.DictReader(
            io.StringIO("\n".join(l for l in out.stdout.splitlines() if not l.startswith("#")))
        )
    ]
    if not rows:
        sys.exit("check_layout gave no rows: " + out.stderr[-500:])
    return rows


def why(row):
    det = row["detail"]
    if row["check"] == "reach":
        return "reach: " + (det.split(";")[0] if row["figure"] else det)
    obst = det.split(" (")[0].split(" at ")[0]
    return row["check"] + ": " + obst


def summary(rows, nominal_fail):
    fails = [
        r
        for r in rows
        if r["result"] != "pass" and (r["check"], r["item"], r["arm"]) not in nominal_fail
    ]
    if not fails:
        return 0, ""
    worst = fails[0]
    deck = any("flat_rack" in r["detail"] or "two_flat_racks" in r["detail"] for r in fails)
    text = "%s `%s` (%s %s %s against %s)" % (
        worst["check"],
        worst["item"],
        worst["arm"],
        worst["figure"],
        worst["unit"],
        worst["limit"],
    )
    return len(fails), text + "; " + why(worst) + ("; a rack member among them" if deck else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default=LAYOUT)
    ap.add_argument("--checker", default=CHECKER)
    ap.add_argument("--runfiles", default=RUNFILES)
    ap.add_argument("--out", default=None, help="directory for the copies (default: a temp dir)")
    ap.add_argument("--edges", action="store_true", help="also bisect the first failing offset")
    ap.add_argument("--only", default=None, help="one axis")
    ap.add_argument("--no-grid", action="store_true", help="skip the grid (with --edges)")
    ap.add_argument(
        "--corners",
        action="store_true",
        help="only the recommended window's corners, all offsets at once",
    )
    ap.add_argument("--window", default=WINDOW, help="inner,along,height mm,tilt deg")
    a = ap.parse_args()
    base = json.load(open(a.layout))
    global NAME
    NAME = base.get("name", NAME)  # the copies keep the layout's own name (task 368: any line)
    out = a.out or tempfile.mkdtemp(prefix="skid_offsets_")
    nominal = run(base, os.path.join(out, "nominal"), a.checker, a.runfiles)
    nominal_fail = {(r["check"], r["item"], r["arm"]) for r in nominal if r["result"] != "pass"}
    print(
        "nominal: %d rows, %d fail; lane row %.4f m (limit 0.050)"
        % (len(nominal), len(nominal_fail), lane_row(base, "across", 0))
    )
    print()
    if a.corners:
        corners(base, out, a, nominal_fail)
        return
    print(
        "| Offset of b | Value | Pose rows failing | First failing row; why | Lane m (>= 0.050) |"
    )
    print("|---|---|---|---|---|")
    n = 0
    axes = [a.only] if a.only else list(AXES)
    for axis in [] if a.no_grid else axes:
        unit = AXES[axis][0]
        for sign in (-1, 1):
            for v in GRID[unit]:
                val = sign * v
                n += 1
                rows = run(
                    moved(base, axis, val),
                    os.path.join(out, "v%02d" % n),
                    a.checker,
                    a.runfiles,
                    pose_env(axis, val),
                )
                k, text = summary(rows, nominal_fail)
                lane = lane_row(base, axis, val)
                print(
                    "| %s | %+g %s | %d | %s | %.4f%s |"
                    % (
                        axis,
                        val,
                        unit,
                        k,
                        text or "none",
                        lane,
                        "" if lane >= 0.05 - 1e-12 else " FAIL",
                    )
                )
                sys.stdout.flush()
    if a.edges:
        print()
        print("| Offset of b | Direction | Last passing | First failing | First failing row |")
        print("|---|---|---|---|---|")
        for axis in axes:
            unit = AXES[axis][0]
            step = 1.0 if unit == "mm" else 0.01
            hi_lim = 300.0 if unit == "mm" else 3.0
            for sign in (-1, 1):
                lo, hi = 0.0, None
                probe = step
                text = ""
                while lo < hi_lim:  # double until a fail, the last probe at hi_lim
                    probe = min(probe, hi_lim)
                    n += 1
                    k, t = summary(
                        run(
                            moved(base, axis, sign * probe),
                            os.path.join(out, "e%03d" % n),
                            a.checker,
                            a.runfiles,
                            pose_env(axis, sign * probe),
                        ),
                        nominal_fail,
                    )
                    if k:
                        hi, text = probe, t
                        break
                    lo, probe = probe, probe * 2
                if hi is None:
                    print(
                        "| %s | %s | >= %g %s | none to %g %s | |"
                        % (axis, "+-"[sign < 0], lo, unit, hi_lim, unit)
                    )
                    continue
                while hi - lo > step * 1.01:
                    mid = round((lo + hi) / 2.0 / step) * step
                    if mid <= lo or mid >= hi:
                        break
                    n += 1
                    k, t = summary(
                        run(
                            moved(base, axis, sign * mid),
                            os.path.join(out, "e%03d" % n),
                            a.checker,
                            a.runfiles,
                            pose_env(axis, sign * mid),
                        ),
                        nominal_fail,
                    )
                    if k:
                        hi, text = mid, t
                    else:
                        lo = mid
                print(
                    "| %s | %s | %g %s | %g %s | %s |"
                    % (axis, "+-"[sign < 0], lo, unit, hi, unit, text)
                )
                sys.stdout.flush()


# The recommended window (README, R4), --window "inner,along,height,tilt": b's inner side 0 to
# +inner mm outward of nominal at both ends (so heading within +/-asin(inner / 6.058 m)),
# along +/-along mm, b's deck within +/-height mm of a's, each tilt within +/-tilt deg.
WINDOW = "100,50,20,0.25"


def window_plan(spec):
    inner, along, height, tilt = (float(x) for x in spec.split(","))
    i = inner / 1000.0
    h = math.degrees(math.asin(i / RACK_L))
    return ([(0.0, 0.0), (i, 0.0), (i / 2, h), (i / 2, -h)], along / 1000.0, height / 1000.0, tilt)


def corners(base, out, a, nominal_fail):
    import itertools

    n = worst = 0
    fails = []
    plan, al, hz, tt = window_plan(a.window)
    print(
        "window %s: inner side 0..+%s mm at both ends, along, height, tilt +/-"
        % (a.window, a.window.split(",")[0])
    )
    for (dx, hdg), dy, dz, ta, tl in itertools.product(
        plan, (-al, al), (-hz, hz), (-tt, tt), (-tt, tt)
    ):
        v = [dx, dy, dz, hdg, ta, tl]
        n += 1
        rows = run(
            moved_pose(base, v),
            os.path.join(out, "c%02d" % n),
            a.checker,
            a.runfiles,
            " ".join("%.9g" % x for x in v),
        )
        k, text = summary(rows, nominal_fail)
        if k:
            fails.append((v, k, text))
    print("corners of the window: %d combinations, %d with failing pose rows" % (n, len(fails)))
    for v, k, text in fails:
        print("  %s: %d rows; %s" % (" ".join("%+.3f" % x for x in v), k, text))


if __name__ == "__main__":
    main()
