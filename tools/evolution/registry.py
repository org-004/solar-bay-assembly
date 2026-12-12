#!/usr/bin/env python3
"""The registry of versions: one file a version, numbered on main (task 452).

    python3 tools/evolution/registry.py add --layout NAME --title T --changed C --why W
            [--commit HASH|this] [--competed-with vNN|LAYOUT] [--direction ID]
                     # a branch registers a candidate: writes rover_cell/versions/NAME.json (no number)
    python3 tools/evolution/registry.py write        # the publish job: rover_cell/versions.json and the
                                                     # captioned recordings docs/evolution/vNN.gif
    python3 tools/evolution/registry.py check        # exit 1 unless both are the sources'
    python3 tools/evolution/registry.py list         # id (or "new N" before landing), status, layout

Sources, the only files a registration adds (nothing another branch's registration edits):
  rover_cell/versions/NAME.json   one a version, named by its layout; written by `add` (add.sh) with
                                  status "candidate" and no "id"; its status changes only by
                                  tools/evolution/promote.sh (candidate -> chosen, chosen -> superseded)
  rover_cell/versions/NAME.gif    its recording before landing, without a caption
  rover_cell/versions/directions.json   the registry's "about" and its directions
Derived on main by the publish job (tools/publish/README.md), never on a branch:
  rover_cell/versions.json        every version, oldest first, as every reader reads it
  docs/evolution/vNN.gif          the recording with its caption (pages.py caption), which carries vNN;
                                  rover_cell/versions/NAME.gif is then removed

A number is given once and never changes: a source that carries an "id" keeps it (v26-v59, migrated from
versions.json by task 452), a version rover_cell/versions.json already numbers keeps that number, and the rest
are numbered next, in the order main's first-parent history added their files (landing order; files added by one
commit in name order; files not yet on HEAD's history last). `write` refuses to change a given number.
A new version's "commit" of "this" becomes the short hash of the commit that landed its file, and its
"competed_with" may name a layout, written as that layout's number. Python 3 standard library only.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = "rover_cell/versions"
HEAD = SRC + "/directions.json"
OUT = "rover_cell/versions.json"
EVOLUTION = "docs/evolution"
STATUSES = ("chosen", "superseded", "candidate")
MAX_RECORDING = 2500000
BY_BASE = {
    "flat_rack": "one-40ft-flat-rack",
    "two_flat_racks": "two-20ft-flat-racks",
    "rover_lane": "rover-cell",
}


class Error(Exception):
    pass


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise Error("cannot read %s: %s" % (path, e))


def dumps(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sha256_of(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def layout_name(entry):
    return os.path.splitext(os.path.basename(entry["layout"]["path"]))[0]


def source_path(name):
    return "%s/%s.json" % (SRC, name)


def pending_recording(name):
    return "%s/%s.gif" % (SRC, name)


def recording_of(vid):
    return "%s/%s.gif" % (EVOLUTION, vid)


def sources(root):
    """[(path relative to root, entry)] of every version file, by name."""
    d = os.path.join(root, SRC)
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        rel = "%s/%s" % (SRC, f)
        if f.endswith(".json") and rel != HEAD:
            out.append((rel, load(os.path.join(root, rel))))
    return out


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def landing(root):
    """{path: (position, short hash)}: the first-parent commit of HEAD that added each version file, in order."""
    out = git(
        root,
        "log",
        "--first-parent",
        "--diff-merges=first-parent",
        "--reverse",
        "--diff-filter=A",
        "--name-only",
        "--format=@%h",
        "--",
        SRC,
    )
    order = {}
    commit = None
    for line in (out or "").splitlines():
        if line.startswith("@"):
            commit = line[1:]
        elif line.endswith(".json") and line not in order:
            order[line] = commit
    return {p: (i, c) for i, (p, c) in enumerate(order.items())}


def number(vid):
    m = re.fullmatch(r"v(\d+)", vid or "")
    if not m:
        raise Error("%r is not a version number (vNN)" % vid)
    return int(m.group(1))


def derive(root):
    """(registry as versions.json holds it, {source path: id}, [ids new here])."""
    head = load(os.path.join(root, HEAD))
    srcs = sources(root)
    out_path = os.path.join(root, OUT)
    given = {}  # layout path -> id, as versions.json numbers them now
    if os.path.isfile(out_path):
        for v in load(out_path).get("versions", []):
            if v.get("layout"):
                given[v["layout"]["path"]] = v["id"]
    ids, new = {}, []
    for rel, e in srcs:
        if e.get("id"):
            ids[rel] = e["id"]
        elif e.get("layout") and e["layout"]["path"] in given:
            ids[rel] = given[e["layout"]["path"]]
        else:
            new.append(rel)
    landed = landing(root) if any(not e.get("id") for _, e in srcs) else {}
    new.sort(key=lambda rel: (0,) + landed[rel] + (rel,) if rel in landed else (1, 0, "", rel))
    top = max([number(i) for i in ids.values()] + [0])
    for k, rel in enumerate(new):
        ids[rel] = "v%02d" % (top + 1 + k)
    seen = {}
    for rel, vid in ids.items():
        if vid in seen:
            raise Error("%s and %s both carry %s" % (seen[vid], rel, vid))
        seen[vid] = rel
    by_layout = {layout_name(e): ids[rel] for rel, e in srcs if e.get("layout")}
    versions = []
    for rel, e in srcs:
        vid = ids[rel]
        v = {"id": vid}
        for key, val in e.items():
            if key == "id":
                continue
            if key == "commit" and val == "this" and not e.get("id") and rel in landed:
                val = landed[rel][1]
            if key == "competed_with" and val in by_layout:
                val = by_layout[val]
            v[key] = val
            if key == "why" and "recording" not in e:
                v["recording"] = recording_of(vid)
        versions.append(v)
    versions.sort(key=lambda v: number(v["id"]))
    reg = {"about": head["about"], "directions": head["directions"], "versions": versions}
    if os.path.isfile(out_path):
        now = {
            v["id"]: (v.get("layout") or {}).get("path") for v in load(out_path).get("versions", [])
        }
        for vid, path in now.items():
            got = next((v for v in versions if v["id"] == vid), None)
            if got is None or (got.get("layout") or {}).get("path") != path:
                raise Error(
                    "%s is %s in %s; a given number never changes (the sources now give it %s)"
                    % (vid, path, OUT, (got or {}).get("layout", {}).get("path", "to nothing"))
                )
    return reg, ids, [ids[rel] for rel in new]


def faults(root, reg, ids):
    """What is wrong with the sources: statuses, files and sha256s of the new ones, recordings, chosen count."""
    out = []
    dirs = [d["id"] for d in reg["directions"]]
    chosen = {}
    srcs = dict(sources(root))
    for v in reg["versions"]:
        if v.get("status") not in STATUSES:
            out.append("%s has status %r" % (v["id"], v.get("status")))
        if v.get("direction") not in dirs:
            out.append("%s has direction %r" % (v["id"], v.get("direction")))
        if v.get("status") == "chosen":
            chosen.setdefault(v.get("direction"), []).append(v["id"])
        cw = v.get("competed_with")
        if cw and cw not in [x["id"] for x in reg["versions"]]:
            out.append(
                "%s competed with %s, which is no version nor a registered layout" % (v["id"], cw)
            )
    for d, vs in chosen.items():
        if len(vs) > 1:
            out.append("direction %s has %d chosen versions: %s" % (d, len(vs), ", ".join(vs)))
    for rel, e in srcs.items():
        vid, name = ids[rel], os.path.splitext(os.path.basename(rel))[0]
        if not e.get("layout") or layout_name(e) != name:
            out.append(
                "%s does not record rover_cell/layouts/%s.json (a version's file is named by its layout)"
                % (rel, name)
            )
            continue
        if e.get("id"):
            continue
        for key in ("layout", "plan"):
            p = os.path.join(root, e[key]["path"])
            if not os.path.isfile(p):
                out.append("%s: %s does not exist" % (rel, e[key]["path"]))
            elif "rehashed" not in e and sha256_of(p) != e[key]["sha256"]:
                out.append(
                    "%s: %s is not the file registered (a registered version never changes)"
                    % (rel, e[key]["path"])
                )
        if not os.path.isfile(os.path.join(root, e.get("scores", ""))):
            out.append("%s: its scorecard %s does not exist" % (rel, e.get("scores")))
        rec, pend = (
            os.path.join(root, recording_of(vid)),
            os.path.join(root, pending_recording(name)),
        )
        if not os.path.isfile(rec) and not os.path.isfile(pend):
            out.append(
                "%s has no recording: neither %s nor %s"
                % (rel, recording_of(vid), pending_recording(name))
            )
        for p in (rec, pend):
            if os.path.isfile(p) and os.path.getsize(p) > MAX_RECORDING:
                out.append("%s is larger than %d bytes" % (os.path.relpath(p, root), MAX_RECORDING))
    return out


def caption(root, vid, pending):
    """Burns pages.py caption's lines for vid into docs/evolution/vid.gif from pending (removed after)."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(os.path.dirname(here), "publish"))
    import films  # noqa: E402  (tools/publish/films.py: ffmpeg and DejaVu, installed on a GitHub runner)

    films.tools()
    p = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            os.path.join(here, "pages.py"),
            "caption",
            vid,
            "--root",
            root,
        ],
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        raise Error("pages.py caption %s: %s" % (vid, p.stderr.strip()))
    lines = p.stdout.splitlines()
    out = os.path.join(root, recording_of(vid))
    p = subprocess.run(
        [os.path.join(here, "caption.sh"), pending, out] + lines, capture_output=True, text=True
    )
    if p.returncode != 0:
        raise Error("caption.sh for %s: %s%s" % (vid, p.stdout, p.stderr))
    os.remove(pending)
    print("registry: %s captioned: %s (%d bytes)" % (vid, recording_of(vid), os.path.getsize(out)))


def do_write(root):
    reg, ids, new = derive(root)
    bad = faults(root, reg, ids)
    if bad:
        raise Error("the sources are not a registry: " + "; ".join(bad))
    write_text(os.path.join(root, OUT), dumps(reg))
    print(
        "registry: %s written, %d versions%s"
        % (OUT, len(reg["versions"]), " (new: %s)" % ", ".join(new) if new else "")
    )
    for rel, e in sources(root):
        if e.get("layout"):
            pend = os.path.join(root, pending_recording(layout_name(e)))
            if os.path.isfile(pend) and not os.path.isfile(
                os.path.join(root, recording_of(ids[rel]))
            ):
                caption(root, ids[rel], pend)
    return 0


def do_check(root):
    reg, ids, _ = derive(root)
    bad = faults(root, reg, ids)
    out = os.path.join(root, OUT)
    if not os.path.isfile(out) or open(out, encoding="utf-8").read() != dumps(reg):
        bad.append(
            "%s is not the sources' (python3 tools/evolution/registry.py write, on main: the publish job)"
            % OUT
        )
    for rel, e in sources(root):
        if e.get("layout") and os.path.isfile(
            os.path.join(root, pending_recording(layout_name(e)))
        ):
            bad.append(
                "%s is not captioned into %s yet"
                % (pending_recording(layout_name(e)), recording_of(ids[rel]))
            )
    for b in bad:
        print("registry: " + b)
    if not bad:
        print("registry: up to date, %d versions" % len(reg["versions"]))
    return 1 if bad else 0


def do_list(root):
    reg, ids, new = derive(root)
    for v in reg["versions"]:
        print(
            "%s\t%s\t%s%s"
            % (
                v["id"],
                v["status"],
                layout_name(v) if v.get("layout") else "-",
                "\t(not on main yet: numbered when it lands)" if v["id"] in new else "",
            )
        )
    return 0


def git_date(root, commit):
    if commit == "this":
        return datetime.date.today().isoformat()
    out = git(root, "log", "-1", "--format=%ad", "--date=short", commit)
    if not out:
        raise Error("cannot read the date of commit %s" % commit)
    return out.strip()


def do_add(a, root):
    if a.layout == "directions":
        raise Error("a layout cannot be named directions")
    lpath, ppath, spath = (
        "rover_cell/%s/%s.json" % (d, a.layout) for d in ("layouts", "plans", "scores")
    )
    for rel in (lpath, ppath, spath):
        if not os.path.exists(os.path.join(root, rel)):
            raise Error(
                "%s does not exist (a version needs the layout, its plan and its scores)" % rel
            )
    dst = os.path.join(root, source_path(a.layout))
    if os.path.exists(dst):
        raise Error("%s exists: %s is registered" % (source_path(a.layout), a.layout))
    lsha, psha = sha256_of(os.path.join(root, lpath)), sha256_of(os.path.join(root, ppath))
    for rel, v in sources(root):
        for key, sha in (("layout", lsha), ("plan", psha)):
            if (v.get(key) or {}).get("sha256") == sha:
                raise Error(
                    "the %s file is already registered with the same sha256 in %s" % (key, rel)
                )
    head = load(os.path.join(root, HEAD))
    direction = a.direction
    if not direction:
        base = load(os.path.join(root, lpath)).get("base")
        if base not in BY_BASE:
            raise Error(
                "cannot tell the direction of %s (base %r): pass --direction" % (lpath, base)
            )
        direction = BY_BASE[base]
    if direction not in [d["id"] for d in head["directions"]]:
        raise Error("unknown direction %s" % direction)
    if a.competed_with:
        names = {os.path.splitext(os.path.basename(rel))[0] for rel, _ in sources(root)}
        known = set()
        if os.path.isfile(os.path.join(root, OUT)):
            known = {v["id"] for v in load(os.path.join(root, OUT))["versions"]}
        if a.competed_with not in names | known:
            raise Error(
                "--competed-with %s is no version on main nor a registered layout" % a.competed_with
            )
    entry = {
        "date": git_date(root, a.commit),
        "commit": a.commit,
        "title": a.title,
        "direction": direction,
        "status": "candidate",
        "changed": a.changed,
        "why": a.why,
    }
    if a.competed_with:
        entry["competed_with"] = a.competed_with
    entry["layout"] = {"path": lpath, "sha256": lsha}
    entry["plan"] = {"path": ppath, "sha256": psha}
    entry["scores"] = spath
    write_text(dst, dumps(entry))
    print(
        "registry: %s written (a candidate, numbered when it lands on main)" % source_path(a.layout)
    )
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("command", choices=("add", "write", "check", "list"))
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--layout")
    ap.add_argument("--title")
    ap.add_argument("--changed")
    ap.add_argument("--why")
    ap.add_argument("--commit", default="this")
    ap.add_argument("--competed-with", dest="competed_with")
    ap.add_argument("--direction")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    try:
        if a.command == "add":
            for k in ("layout", "title", "changed", "why"):
                if not getattr(a, k):
                    raise Error("add needs --%s" % k)
            return do_add(a, root)
        return {"write": do_write, "check": do_check, "list": do_list}[a.command](root)
    except Error as e:
        print("registry: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
