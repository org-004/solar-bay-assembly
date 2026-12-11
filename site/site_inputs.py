"""site_inputs.py: what the site model reads from a tree (site/README.md, "Inputs").

The model holds no copy of another program's figures. At the tree it is given it reads:

  the cell      rover_cell/versions.json: the chosen version of direction rover-cell (the
                newest with status chosen, as kpi/rover_cell.py and ChosenLayout read it);
                its scores file (the bay of 9) and its m8 twin's (the bay of 8): cycle_s
                (seconds between bays back to back), one_bay_s (a rover's time in the cell,
                tube_in to bay_out) and failures_per_bay.
  placing       field_placement/records/mix_sweep.txt: for each bay type the sweep's median
                seconds a bay placed with the entry (stopped in the aisle to release), the
                median driven entry, and the share placed within every limit.
  where a bay   field_placement/records/row_drive/ (task 525): for each place in a row built out from its
  is placed     drive (PLACES: interior, onto the drive north and south of it, row end) and each bay type,
                the share of placements the rover finishes, from the `counted N of M` line of the default
                heading's record, picked by rule (row_drive_record): <place><modules>t.txt (neck first,
                heading toward, the default since task 464), else <place><modules>lt.txt (418's toward
                record of the 8, its grips mirrored to lead), else the same of the place's mirror (the
                drive's south side as its north, 418's draw for draw; the row end as an interior bay, 418's
                end9t as int9t draw for draw). The rest of each 100 a person finishes.
  the rover     interfaces/rover_envelope.json, by field name: speed_travel, accel_travel,
                turning_radius, length, width; and each bay's length from its 'bays'.
  the site      site/reference_site.json (this program's own data), or another site file given
                (read(tree, site=PATH), task 380: a second case such as site/sites/benban_16_2.json).
  hardware      site/cell_parts.csv (this program's own data): the cell's parts in series, each
                with its count, MTBF (source or ours), repair time with the spares on site;
                q = sum(count x MTTR / MTBF) is the hardware's downtime a working hour.

Standard library only. Raises InputError naming the file and what is missing.
"""

import json
import os
import re
import subprocess

DIRECTION = "rover-cell"
CELL_TYPES = {9: None, 8: "m8"}  # bay modules -> the version's key ("" = the version itself)
SWEEP = os.path.join("field_placement", "records", "mix_sweep.txt")
ROW_DRIVE = os.path.join("field_placement", "records", "row_drive")
# Task 525: the places in a row built out from its drive, each with its records' prefix and the place whose
# record stands in when it has none of its own (418: the south side of the drive places draw for draw as the
# north; the row's last bay as an interior one).
PLACES = {"interior": ("int", None), "drive_north": ("drn", None), "drive_south": ("drs", "drive_north"),
          "row_end": ("end", "interior")}
ENVELOPE = os.path.join("interfaces", "rover_envelope.json")
VERSIONS = os.path.join("rover_cell", "versions.json")
SITE = os.path.join("site", "reference_site.json")
PARTS = os.path.join("site", "cell_parts.csv")


class InputError(Exception):
    pass


def _load(tree, rel):
    path = os.path.join(tree, rel)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise InputError("%s: %s" % (rel, e))


def chosen_version(tree):
    vs = [v for v in _load(tree, VERSIONS).get("versions", [])
          if v.get("direction") == DIRECTION and v.get("status") == "chosen"]
    if not vs:
        raise InputError("%s: no chosen version of direction %s" % (VERSIONS, DIRECTION))
    return vs[-1]


def _named(items, name, where):
    for m in items or []:
        if m.get("name") == name and isinstance(m.get("value"), (int, float)):
            return float(m["value"])
    raise InputError("%s: no '%s'" % (where, name))


def cell(tree):
    """{modules: {cycle_s, one_bay_s, failures_per_bay, scores}} and the version id."""
    v = chosen_version(tree)
    out = {}
    for modules, key in CELL_TYPES.items():
        entry = v if key is None else v.get(key)
        if not isinstance(entry, dict) or not isinstance(entry.get("scores"), str):
            raise InputError("%s: version %s has no scores for the bay of %d" % (
                VERSIONS, v.get("id"), modules))
        card = _load(tree, entry["scores"])
        where = entry["scores"]
        out[modules] = {
            "cycle_s": _named(card.get("measures"), "cycle_s", where),
            "one_bay_s": _named(card.get("figures"), "one_bay_s", where),
            "failures_per_bay": _named(card.get("measures"), "failures_per_bay", where),
            "scores": where,
        }
    return v.get("id"), out


def placing(tree):
    """{modules: {placed_s, entry_s, success}} from the committed mix sweep."""
    path = os.path.join(tree, SWEEP)
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        raise InputError("%s: %s" % (SWEEP, e))
    out = {}
    for part in re.split(r"^== bay ", text, flags=re.M)[1:]:
        m = re.match(r"(\d+): sweep ==", part)
        if not m:
            continue
        modules = int(m.group(1))
        placed = re.search(r"^seconds per bay placed with the entry[^\n]*?median ([0-9.]+)", part, re.M)
        entry = re.search(r"^entry driven \(all draws\): seconds median ([0-9.]+)", part, re.M)
        ok = re.search(r"^counted \d+ of \d+: success ([0-9.]+) %", part, re.M)
        if not (placed and entry and ok):
            raise InputError("%s: bay %d lacks the placed, entry or success line" % (SWEEP, modules))
        out[modules] = {"placed_s": float(placed.group(1)), "entry_s": float(entry.group(1)),
                        "success": float(ok.group(1)) / 100.0}
    for modules in CELL_TYPES:
        if modules not in out:
            raise InputError("%s: no sweep of the bay of %d" % (SWEEP, modules))
    return out


def row_drive_record(tree, place, modules):
    """The record (relative to the tree) of a bay of `modules` at `place` with the default heading (PLACES):
    <prefix><modules>t.txt, else <prefix><modules>lt.txt, else the same of the place's stand-in. Each is
    checked to be a neck-first sweep (`--joint neck`) not heading away, on the reference tyres."""
    asked = place
    while place is not None:
        prefix, stand_in = PLACES[place]
        for name in ("%s%dt.txt" % (prefix, modules), "%s%dlt.txt" % (prefix, modules)):
            rel = os.path.join(ROW_DRIVE, name)
            if os.path.isfile(os.path.join(tree, rel)):
                return rel
        place = stand_in
    raise InputError("%s: no record of the bay of %d heading toward at %s or its stand-in" % (ROW_DRIVE, modules, asked))


def placing_rates(tree, rows=(9, 8)):
    """{place: {modules: {success, counted, of, record}}} (task 525): the share of placements at each place
    in a row that the rover finishes, from the `counted N of M` line of row_drive_record's file."""
    out = {}
    for place in PLACES:
        out[place] = {}
        for modules in sorted(set(rows), reverse=True):
            rel = row_drive_record(tree, place, modules)
            try:
                with open(os.path.join(tree, rel), encoding="utf-8") as f:
                    text = f.read()
            except OSError as e:
                raise InputError("%s: %s" % (rel, e))
            head = text.split("\n", 1)[0]
            if "--joint neck" not in head or "--heading away" in head or "--tyre-k" in head or "--tta-k" in head:
                raise InputError("%s: not the default heading's sweep (neck first, toward, 300 kN/m): %s" % (rel, head))
            m = re.search(r"^counted (\d+) of (\d+)", text, re.M)
            if not m or int(m.group(2)) <= 0:
                raise InputError("%s: no 'counted N of M' line" % rel)
            n, of = int(m.group(1)), int(m.group(2))
            out[place][modules] = {"success": n / float(of), "counted": n, "of": of, "record": rel}
    return out


def rover(tree):
    env = _load(tree, ENVELOPE)
    fields = {f.get("name"): f.get("value") for f in env.get("fields", [])}
    out = {}
    for name in ("speed_travel", "accel_travel", "turning_radius", "length", "width"):
        if not isinstance(fields.get(name), (int, float)):
            raise InputError("%s: field %s has no value" % (ENVELOPE, name))
        out[name] = float(fields[name])
    out["bay_length"] = {}
    for bay in env.get("bays", []):
        lengths = [f.get("value") for f in bay.get("fields", []) if f.get("name") == "length"]
        if lengths and isinstance(lengths[0], (int, float)):
            out["bay_length"][int(bay.get("modules"))] = float(lengths[0])
    for modules in CELL_TYPES:
        if modules not in out["bay_length"]:
            raise InputError("%s: no length of the bay of %d" % (ENVELOPE, modules))
    return out


def cell_hardware(tree):
    """{q, rate_h, parts}: the cell's hardware downtime a working hour (sum of count x MTTR / MTBF
    over its parts in series), its failures a working hour, and the parts (site/cell_parts.csv)."""
    import csv
    path = os.path.join(tree, PARTS)
    try:
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError as e:
        raise InputError("%s: %s" % (PARTS, e))
    q = rate = 0.0
    for r in rows:
        try:
            n, mtbf, mttr = int(r["qty"]), float(r["mtbf_h"]), float(r["mttr_h"])
        except (KeyError, TypeError, ValueError):
            raise InputError("%s: row '%s' lacks qty, mtbf_h or mttr_h" % (PARTS, r.get("part")))
        if r.get("mtbf_basis") not in ("source", "ours") or (r["mtbf_basis"] == "source" and not r.get("mtbf_source")):
            raise InputError("%s: row '%s' has no basis (source with its source, or ours)" % (PARTS, r.get("part")))
        q += n * mttr / mtbf
        rate += n / mtbf
    if not rows:
        raise InputError("%s: no parts" % PARTS)
    return {"q": q, "rate_h": rate, "parts": len(rows)}


def value(d, *keys):
    for k in keys:
        d = d[k]
    return d["value"] if isinstance(d, dict) and "value" in d else d


def site(tree, rel=SITE):
    return _load(tree, rel)


def site_rel(tree, path):
    """A site file given on the command line, as the path the model reads it at (relative to the tree when
    inside it). None: the reference."""
    if path is None:
        return SITE
    full = os.path.abspath(path)
    if not os.path.exists(full) and not os.path.isabs(path):
        full = os.path.join(os.path.abspath(tree), path)
    rel = os.path.relpath(full, os.path.abspath(tree))
    return full if rel.startswith("..") else rel


def use_window(data, name):
    """Task 380: the site data with its working window NAME (operations.hours_a_day.windows, each with its
    'hours' worked a day) as its hours: hours_a_day, window_h, work_starts_h and move_in_stop set from it, and
    the case named. The data are copied, not changed."""
    import copy
    data = copy.deepcopy(data)
    ops = data["operations"]
    wins = ops["hours_a_day"].get("windows", {})
    if name not in wins or "hours" not in wins[name]:
        raise InputError("site file: no working window '%s' with its hours (windows: %s)" % (
            name, ", ".join(sorted(wins))))
    w = wins[name]
    ops["hours_a_day"]["value"] = value(w, "hours")
    ops["hours_a_day"]["window_h"] = max(s[1] - s[0] for s in w["days"] if s)
    ops["work_starts_h"]["value"] = w["work_starts_h"]
    ops["move_in_stop"]["value"] = w["move_in_stop"]
    data["window"] = name
    return data


def commit_of(tree, files):
    """The tree's commit (7 characters), "+changes" when a file the model reads or its own code
    differs from it; "unknown" outside a git checkout (as under Bazel)."""
    def git(*args):
        return subprocess.run(["git", "-C", tree] + list(args), capture_output=True, text=True, check=False)
    try:
        top = git("rev-parse", "--show-toplevel")
    except OSError:   # no git
        return "unknown"
    if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != os.path.realpath(tree):
        return "unknown"
    head = git("rev-parse", "--short=7", "HEAD").stdout.strip() or "unknown"
    changed = git("status", "--porcelain", "--untracked-files=no", "--", *files, "site/*.py").stdout.strip()
    return head + ("+changes" if changed else "")


def read(tree, site_file=None, window=None):
    """Everything the model reads, with where each came from. site_file: another site than the reference
    (task 380); window: one of its working windows (use_window), default the file's own hours."""
    vid, c = cell(tree)
    rel = site_rel(tree, site_file)
    data = site(tree, rel)
    if window is None and rel != SITE:
        window = data["operations"]["hours_a_day"].get("default_window")
    if window is not None:
        data = use_window(data, window)
    rates = placing_rates(tree, value(data["layout"], "row_bays"))
    records = sorted({x["record"] for per in rates.values() for x in per.values()})
    out = {"tree": os.path.abspath(tree), "version": vid, "cell": c, "placing": placing(tree), "rates": rates,
           "rover": rover(tree), "site": data, "hardware": cell_hardware(tree),
           "files": [VERSIONS] + [c[m]["scores"] for m in sorted(c)] + [SWEEP] + records + [ENVELOPE, rel, PARTS]}
    out["commit"] = commit_of(tree, out["files"])
    return out
