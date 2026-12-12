#!/usr/bin/env python3
"""The close-ups of a registered version (task 494): a rail held at its place while its strap is tightened from
below, and a module set on its rails and riveted from below, each from the committed plan at its own speed.

Nothing here is chosen per layout. The framing rule:

  event   the middle bay of the plan (bay 1 of 3). The rails and modules are set at fixed stations; of each kind,
          the station farthest along the line from the middle of the cell's arms (the line's end, so nothing
          stands between it and the camera), and of the parts set there in that bay the middle one: its
          "set rail K" or "set module K" step and the steps that fasten it ("bolt rail K", "rivet K/*").
  window  from the first move of the setting arm in its set step (its wait for the index left out) less
          LEAD_S, to the end of the last fastening step (or of the set, if later) plus TAIL_S.
  camera  looks at the tube's axis (the layout's tube.axis_x, axis_z) at the station: the mean y of the bases of
          the arms that set and fasten the part. It stands on the side of the tube away from the setting arm's
          base and outward along the line, AZ_OFF_DEG off the line's cross direction, at the kind's distance and
          elevation (CAMERA).
  shade   every body of the layout's canopy (layout/layout_model.cc: canopy_<part>, canopy_ceiling) is hidden
          in the scene with viewer_layout --dress (layout/view_dress.h): the cell is assumed shaded by the site
          (the owner, 2026-12-10), and no shade structure is drawn in a close-up.

A layout or plan it cannot frame (no such steps, arms or tube) is refused with what is missing.

  python3 -I tools/video/closeups.py frame [VERSION|LAYOUT] [--dress FILE]   the framing as JSON (default: chosen)
  python3 -I tools/video/closeups.py record FRAME.json COMMIT SECONDS...     writes docs/closeups/closeups.json
  python3 -I tools/video/closeups.py check                                   the record against the tree

tools/video/closeups.sh records both GIFs and the record; tools/evolution/pages.py shows them in the README while
the record names the chosen version and its plan's sha256 (docs/closeups/closeups_test.py holds that).
"""

import hashlib
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RECORD = "docs/closeups/closeups.json"
GIFS = {"rail": "docs/closeups/rail.gif", "module": "docs/closeups/module.gif"}
LIMIT_BYTES = 4_000_000
MIN_FPS = 20.0
MIN_WIDTH = 720
FPS = 25  # a GIF's delays are in hundredths of a second: 25 a second is exact (4 cs)
LEAD_S, TAIL_S = 0.5, 1.0
AZ_OFF_DEG = 25.0
# Per kind: distance (m), elevation (deg, negative looks down), height of the look-at point over the tube's axis.
CAMERA = {"rail": (2.3, -12.0, 0.05), "module": (3.2, 3.0, -0.05)}
KINDS = {"rail": ("set rail ", "bolt rail "), "module": ("set module ", "rivet ")}


class Refused(Exception):
    pass


def load(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return json.load(f)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def version_files(root=ROOT):
    src = os.path.join(root, "rover_cell", "versions")
    return [
        load("rover_cell/versions/" + f, root)
        for f in sorted(os.listdir(src))
        if f.endswith(".json") and f != "directions.json"
    ]


def chosen(root=ROOT):
    """The chosen version of the rover cell: (id, version file entry). Its status is read from the version files
    (which tools/evolution/promote.sh flips), its number from rover_cell/versions.json (the publish job's),
    as tools/video/transport.py does."""
    ids = {
        v["layout"]["path"]: v["id"]
        for v in load("rover_cell/versions.json", root)["versions"]
        if v.get("layout")
    }
    vs = [
        v
        for v in version_files(root)
        if v.get("status") == "chosen" and v.get("direction") == "rover-cell"
    ]
    if not vs:
        raise Refused("no chosen rover-cell version in rover_cell/versions/")
    vs = [dict(v, id=v.get("id") or ids.get(v["layout"]["path"], "v0")) for v in vs]
    v = max(vs, key=lambda v: int(v["id"][1:]))
    return v["id"], v


def resolve(what, root=ROOT):
    """A version id (vNN) or a layout name -> (id, version file entry); none: the chosen version."""
    if not what:
        return chosen(root)
    reg = load("rover_cell/versions.json", root)["versions"]
    path = None
    if what.startswith("v") and what[1:].isdigit():
        hit = [v for v in reg if v["id"] == what]
        if not hit:
            raise Refused("no version %s in rover_cell/versions.json" % what)
        path = hit[0]["layout"]["path"]
    else:
        path = "rover_cell/layouts/%s.json" % what
    name = os.path.splitext(os.path.basename(path))[0]
    src = "rover_cell/versions/%s.json" % name
    if not os.path.isfile(os.path.join(root, src)):
        raise Refused("%s is not a registered version (no %s)" % (what, src))
    entry = load(src, root)
    vid = next((v["id"] for v in reg if v.get("layout", {}).get("path") == path), None)
    if vid is None:
        raise Refused(
            "%s has no number in rover_cell/versions.json yet (the publish job numbers it on main)"
            % name
        )
    return vid, entry


def station_of(layout, arms):
    bases = {a["name"]: a for a in layout.get("arms", [])}
    missing = [a for a in arms if a not in bases]
    if missing:
        raise Refused("the layout has no arm %s" % ", ".join(missing))
    return sum(bases[a]["base_pos"][1] for a in arms) / len(arms)


def event(kind, layout, plan):
    """The kind's event in the middle bay: dict with the part's index, its set step, its fastening steps, arms."""
    set_prefix, fasten_prefix = KINDS[kind]
    bays = int(plan.get("bays") or 0)
    if bays < 1:
        raise Refused("the plan has no bays")
    bay = bays // 2
    steps = [s for s in plan.get("steps", []) if s.get("bay") == bay]
    sets = {}
    for s in steps:
        if s["what"].startswith(set_prefix) and s["what"][len(set_prefix) :].isdigit():
            sets[int(s["what"][len(set_prefix) :])] = s
    if not sets:
        raise Refused("the plan has no '%sK' step in bay %d" % (set_prefix, bay))

    def fasteners(k):
        if kind == "rail":
            return [s for s in steps if s["what"] == "%s%d" % (fasten_prefix, k)]
        return [s for s in steps if s["what"].startswith("%s%d/" % (fasten_prefix, k))]

    all_arms = [a["name"] for a in layout.get("arms", [])]
    if not all_arms:
        raise Refused("the layout has no arms")
    centre = station_of(layout, all_arms)
    by_station = {}
    for k, s in sets.items():
        f = fasteners(k)
        if not f:
            raise Refused(
                "the plan has no step fastening %s%d in bay %d ('%s%d%s')"
                % (set_prefix, k, bay, fasten_prefix, k, "" if kind == "rail" else "/...")
            )
        arms = [s["arm"]] + sorted({x["arm"] for x in f})
        y = round(station_of(layout, arms), 3)
        by_station.setdefault(y, []).append((k, s, f, arms))
    y = max(by_station, key=lambda y: (abs(y - centre), y))
    parts = sorted(by_station[y], key=lambda e: e[1]["start"])
    k, s, f, arms = parts[(len(parts) - 1) // 2]
    return {
        "bay": bay,
        "index": k,
        "set": s,
        "fasten": f,
        "arms": arms,
        "station_y": y,
        "centre_y": centre,
    }


def window(e, plan):
    setter = next((a for a in plan.get("arms", []) if a["name"] == e["set"]["arm"]), None)
    if setter is None:
        raise Refused("the plan has no segments of %s" % e["set"]["arm"])
    moves = [
        g["t0"]
        for g in setter["segments"]
        if g.get("step") == e["set"]["number"] and g["kind"] != "wait"
    ]
    t0 = min(moves) if moves else e["set"]["start"]
    t1 = max([e["set"]["end"]] + [x["end"] for x in e["fasten"]])
    return round(max(0.0, t0 - LEAD_S), 2), round(t1 + TAIL_S, 2)


def camera(kind, e, layout):
    import math

    tube = layout.get("tube") or {}
    if "axis_x" not in tube or "axis_z" not in tube:
        raise Refused("the layout has no tube.axis_x and tube.axis_z to look at")
    setter = next(a for a in layout["arms"] if a["name"] == e["set"]["arm"])
    side = (
        -1.0 if setter["base_pos"][0] > tube["axis_x"] else 1.0
    )  # the camera's x side: away from the setter
    out = 1.0 if e["station_y"] >= e["centre_y"] else -1.0  # outward along the line
    # MuJoCo's free camera looks along (cos az, sin az) and stands behind its look-at point: to stand at
    # (side, out) it looks toward (-side, -out).
    cross = 180.0 if side > 0 else 0.0
    az = cross + (AZ_OFF_DEG if side * out > 0 else -AZ_OFF_DEG)
    dist, el, dz = CAMERA[kind]
    look = (tube["axis_x"], e["station_y"], tube["axis_z"] + dz)
    return [
        "--lookat",
        "%g,%g,%g" % look,
        "--distance",
        "%g" % dist,
        "--azimuth",
        "%g" % (az % 360.0),
        "--elevation",
        "%g" % el,
    ]


def shade_bodies(layout):
    """The model bodies of the layout's shade structure (layout/layout_model.cc)."""
    c = layout.get("canopy")
    if not c:
        return []
    return ["canopy_" + p["name"] for p in c.get("parts", [])] + ["canopy_ceiling"]


def words(kind, e):
    """What the film shows, in the plan's own terms (its arms and steps), and what the viewer does not draw."""
    f = e["fasten"]
    by = " and ".join(sorted({x["arm"] for x in f}))
    if kind == "rail":
        return {
            "shows": "%s sets it with its tab in its hole and holds it while %s tightens its strap from below"
            % (e["set"]["arm"], by),
            "not_drawn": "the strap's closing is not drawn",
        }
    held = [x for x in f if x["start"] < e["set"]["end"]]
    shows = "%s sets it on its rails and holds it while %s set%s %s from below" % (
        e["set"]["arm"],
        by,
        "" if " and " in by else "s",
        "its first %d rivets" % len(held) if len(held) < len(f) else "its %d rivets" % len(f),
    )
    if len(held) < len(f):
        shows += ", then lets go and the other %d are set" % (len(f) - len(held))
    return {"shows": shows, "not_drawn": "a rivet's setting is not drawn"}


def frame(what, root=ROOT):
    vid, entry = resolve(what, root)
    lay_rel, plan_rel = entry["layout"]["path"], entry["plan"]["path"]
    for rel, sha in ((lay_rel, entry["layout"]["sha256"]), (plan_rel, entry["plan"]["sha256"])):
        if not os.path.isfile(os.path.join(root, rel)):
            raise Refused("%s of %s does not exist" % (rel, vid))
        if sha256_of(os.path.join(root, rel)) != sha:
            raise Refused("%s is not the file %s records (sha256)" % (rel, vid))
    layout, plan = load(lay_rel, root), load(plan_rel, root)
    name = os.path.splitext(os.path.basename(lay_rel))[0]
    out = {
        "version": vid,
        "layout": name,
        "plan": plan_rel,
        "plan_sha256": entry["plan"]["sha256"],
        "hidden": shade_bodies(layout),
        "films": {},
    }
    for kind in ("rail", "module"):
        e = event(kind, layout, plan)
        t0, t1 = window(e, plan)
        out["films"][kind] = dict(
            words(kind, e),
            gif=GIFS[kind],
            bay=e["bay"],
            index=e["index"],
            arms=e["arms"],
            from_s=t0,
            to_s=t1,
            camera=camera(kind, e, layout),
            frames_a_second=FPS,
        )
    return out


def write_record(fr, commit, root=ROOT):
    """The record of the GIFs closeups.sh has just written from framing `fr`."""
    doc = {
        "about": "The README's close-ups of the chosen version (task 494): written by tools/video/closeups.sh "
        "(run by tools/evolution/promote.sh); tools/evolution/pages.py shows them under the cell's "
        "recording while version and plan_sha256 are the chosen version's.",
        "version": fr["version"],
        "layout": fr["layout"],
        "plan": fr["plan"],
        "plan_sha256": fr["plan_sha256"],
        "recorded_at": commit,
        "hidden_bodies": fr["hidden"],
        "command": "tools/video/closeups.sh %s" % fr["version"],
        "films": {},
    }
    for kind, f in fr["films"].items():
        g = gif_facts(os.path.join(root, f["gif"]))
        doc["films"][kind] = dict(
            f,
            bytes=g["bytes"],
            width=g["width"],
            height=g["height"],
            frames=g["frames"],
            seconds=g["seconds"],
            frames_a_second_shown=g["fps"],
            played="the committed plan played back at real time (viewer_layout --play, not physics)",
        )
    with open(os.path.join(root, RECORD), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    return doc


def gif_facts(path):
    """Bytes, width, height, frames, seconds and frames a second of a GIF, read from its blocks."""
    with open(path, "rb") as f:
        b = f.read()
    if b[:6] not in (b"GIF87a", b"GIF89a"):
        raise Refused("%s is not a GIF" % path)
    w, h, flags = struct.unpack("<HHB", b[6:11])
    i = 13 + (3 * 2 ** ((flags & 7) + 1) if flags & 0x80 else 0)
    frames, cs = 0, 0

    def skip_sub(i):
        while b[i]:
            i += b[i] + 1
        return i + 1

    while i < len(b) and b[i] != 0x3B:
        if b[i] == 0x21:
            if b[i + 1] == 0xF9:
                cs += struct.unpack("<H", b[i + 4 : i + 6])[0]
            i = skip_sub(i + 2)
        elif b[i] == 0x2C:
            frames += 1
            fl = b[i + 9]
            i += 10 + (3 * 2 ** ((fl & 7) + 1) if fl & 0x80 else 0)
            i = skip_sub(i + 1)
        else:
            raise Refused("%s: an unknown block at byte %d" % (path, i))
    secs = cs / 100.0
    return {
        "bytes": len(b),
        "width": w,
        "height": h,
        "frames": frames,
        "seconds": secs,
        "fps": round(frames / secs, 3) if secs else 0.0,
    }


def check(root=ROOT):
    """What is wrong with the tree's record (a list; empty: none): of the chosen version and its plan, both GIFs
    present, at least MIN_WIDTH wide and MIN_FPS a second, under LIMIT_BYTES."""
    bad = []
    if not os.path.isfile(os.path.join(root, RECORD)):
        return ["%s does not exist (tools/video/closeups.sh)" % RECORD]
    r = load(RECORD, root)
    vid, entry = chosen(root)
    if r.get("version") != vid or r.get("plan_sha256") != entry["plan"]["sha256"]:
        bad.append(
            "%s is of %s (plan %s), not of the chosen %s (plan %s): run tools/video/closeups.sh"
            % (
                RECORD,
                r.get("version"),
                (r.get("plan_sha256") or "")[:12],
                vid,
                entry["plan"]["sha256"][:12],
            )
        )
    for kind, rel in GIFS.items():
        f = (r.get("films") or {}).get(kind)
        if not f or f.get("gif") != rel:
            bad.append("%s has no %s film at %s" % (RECORD, kind, rel))
            continue
        if not os.path.isfile(os.path.join(root, rel)):
            bad.append("%s does not exist" % rel)
            continue
        g = gif_facts(os.path.join(root, rel))
        if g["bytes"] >= LIMIT_BYTES:
            bad.append("%s is %d bytes, not under %d" % (rel, g["bytes"], LIMIT_BYTES))
        if g["width"] < MIN_WIDTH:
            bad.append("%s is %d px wide, under %d" % (rel, g["width"], MIN_WIDTH))
        if g["fps"] < MIN_FPS:
            bad.append("%s shows %.2f frames a second, under %g" % (rel, g["fps"], MIN_FPS))
        if g["bytes"] != f.get("bytes"):
            bad.append("%s is %d bytes, its record says %s" % (rel, g["bytes"], f.get("bytes")))
    return bad


def main(argv):
    if not argv or argv[0] not in ("frame", "record", "check"):
        print(__doc__.strip().split("\n\n")[-2], file=sys.stderr)
        return 2
    try:
        if argv[0] == "frame":
            args = argv[1:]
            dress = None
            if "--dress" in args:
                j = args.index("--dress")
                dress = args[j + 1]
                args = args[:j] + args[j + 2 :]
            fr = frame(args[0] if args else "")
            if dress:
                with open(dress, "w", encoding="utf-8") as f:
                    json.dump(
                        {
                            "about": "closeups.py: the layout's shade structure, not drawn",
                            "hide_bodies": fr["hidden"],
                        },
                        f,
                    )
            print(json.dumps(fr, indent=1))
        elif argv[0] == "record":
            with open(argv[1], encoding="utf-8") as f:
                fr = json.load(f)
            doc = write_record(fr, argv[2])
            for kind, f in sorted(doc["films"].items()):
                print(
                    "closeups: %s %s: %d bytes, %d px, %d frames, %.2f s, %.2f a second"
                    % (
                        doc["version"],
                        f["gif"],
                        f["bytes"],
                        f["width"],
                        f["frames"],
                        f["seconds"],
                        f["frames_a_second_shown"],
                    )
                )
        else:
            bad = check()
            for b in bad:
                print("closeups: " + b)
            if bad:
                return 1
            print("closeups: ok")
    except Refused as e:
        print("closeups: refused: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
