#!/usr/bin/env python3
"""site_figures.py (task 399): the figure tables of site/README.md, written from the site model's committed
outputs in docs/site-figures/ (each the stdout of one command at a named commit), never typed by hand.

  python3 site/site_figures.py --run [NAME ...]   # rerun the commands at the tree (all: about 60-75 min), then --write
                                                  # (task 472: NAME us reruns the US case, site_case.py, about 4 min;
                                                  # task 478: NAME start the start years, site_start_years.py, 20 s;
                                                  # us-start the US case's, about 40 s;
                                                  # task 482: land the reference's land, site_land.py, under 1 s)
  python3 site/site_figures.py --write            # rewrite the README's marked blocks from the committed outputs
  python3 site/site_figures.py --check            # exit 1 when a block or an output is stale (tools/check.sh)

The outputs (SOURCES): site_run.py (the reference case), site_sensitivity.py --reset, --move, --weather,
--levers and --losses (task 408), site_run.py --reset 2.0 and 5.0, site_run.py --sweep and site_sensitivity.py (each assumption of ours halved
and doubled, task 403); inputs.json is what the model read (the
cell, the placing, the rover, table A2's losses). manifest.json records, for each, its command, the commit
it ran at and a fingerprint of everything the model reads (site_inputs.read at the tree, the model's code,
the weather tables). --check fails when an output's fingerprint is not the tree's (a move of the cell, the
reset, the window ...: rerun --run, machine time only) or when a README block differs from what the
committed outputs give. //site:figures_test checks the blocks against the committed outputs without
running the model (under 1 s). The Benban table is read from docs/site-benban/benban_cases.json
(site_windows.py --json, written by tools/video/site_film_second.sh and by --run benban); since task 404 it
carries the commit and a fingerprint of what the cases read (site_fingerprint: the model's code, every window's
inputs, the Benban site file and its weather), and --check fails when that is not the tree's.

Task 403: the prose that repeats these figures is written the same way, each in its own marked block: the crew's
modules a paid person-hour against the published bar ("The crew"), the Benban comparison with Bomen ("A second
case"), and the assumptions table halved and doubled ("Assumptions of ours"). No sentence of site/README.md outside
"History of the figure" and the dated studies should carry a figure that a run gives and no block writes.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join("docs", "site-figures")
README = os.path.join("site", "README.md")
BENBAN = os.path.join("docs", "site-benban", "benban_cases.json")
# Task 404: the Benban cases are an output like the others: `--run benban` reruns them by this command, and
# benban_cases.json carries the commit and a fingerprint of what they read (site_fingerprint), which --check compares.
BENBAN_CMD = ["site/site_windows.py", "--json", "docs/site-benban/benban_cases.json"]
# Task 472: the US case (Fifth Standard Solar, California) is an output the same way: `--run us` reruns it by this
# command (site_case.py: each window with its mud and the mud's edges), and its JSON carries the commit and a
# fingerprint of what it read (site_fingerprint with site_case.py's code), which --check compares.
US = os.path.join("docs", "site-us", "fifth_standard_cases.json")
US_SITE = os.path.join("site", "sites", "fifth_standard.json")
US_CMD = [
    "site/site_case.py",
    "--site",
    "site/sites/fifth_standard.json",
    "--json",
    "docs/site-us/fifth_standard_cases.json",
]
CASE_CODE = ("site/site_case.py",)
# Task 478: each start year's days by start month (site_start_years.py: the reference case's working hours banked
# as each year's weather allows, weather/day_hours.csv), an output the same way: `--run start` writes the figures
# and their SVG figure into docs/site-figures/ with the commit and a fingerprint (fingerprint() with the command's
# code and day_hours.csv), which --check compares; the README's "start years" blocks are written from them.
START = os.path.join(OUT, "start_years.json")
START_SVG = os.path.join(OUT, "start_years.svg")
START_CMD = [
    "site/site_start_years.py",
    "--json",
    START.replace(os.sep, "/"),
    "--svg",
    START_SVG.replace(os.sep, "/"),
]
START_CODE = ("site/site_start_years.py", "site/weather/day_hours.csv")
# Task 478, R4: the same for the US case (its default window, the permit by daylight), beside the US cases.
US_START = os.path.join("docs", "site-us", "fifth_standard_start_years.json")
US_START_SVG = os.path.join("docs", "site-us", "fifth_standard_start_years.svg")
US_START_CMD = [
    "site/site_start_years.py",
    "--site",
    "site/sites/fifth_standard.json",
    "--json",
    US_START.replace(os.sep, "/"),
    "--svg",
    US_START_SVG.replace(os.sep, "/"),
]


# Task 482: the reference's land against Bomen as built (site_land.py, under 1 s), written on main by the publish job.
LAND = os.path.join(OUT, "land.json")
LAND_CMD = ["site/site_land.py", "--json", LAND.replace(os.sep, "/")]
LAND_CODE = ("site/site_land.py", "docs/site-layout/bomen_as_built.json")


def start_code(tree, site_file):
    """What a second case's start years read beyond site_fingerprint's: their command, site_case.py and the day file."""
    rel = site_file if not os.path.isabs(site_file) else os.path.relpath(site_file, tree)
    return (
        "site/site_start_years.py",
        "site/site_case.py",
        rel[: -len(".json")] + ".day_hours.csv",
    )


# name: (output file, command after python3). Run one after another (site_run.py --sweep uses up to 6 processes).
SOURCES = (
    ("run", "site_run.txt", ["site/site_run.py"]),
    ("reset", "reset.txt", ["site/site_sensitivity.py", "--reset"]),
    ("reset_2.0", "reset_2.0.txt", ["site/site_run.py", "--reset", "2.0"]),
    ("reset_5.0", "reset_5.0.txt", ["site/site_run.py", "--reset", "5.0"]),
    ("move", "move.txt", ["site/site_sensitivity.py", "--move"]),
    ("weather", "weather.txt", ["site/site_sensitivity.py", "--weather"]),
    ("levers", "levers.txt", ["site/site_sensitivity.py", "--levers"]),
    ("sweep", "sweep.txt", ["site/site_run.py", "--sweep"]),
    (
        "assumptions",
        "assumptions.txt",
        ["site/site_sensitivity.py"],
    ),  # task 403: 25-43 min on 4 cores
    ("losses", "losses.txt", ["site/site_sensitivity.py", "--losses"]),  # task 408: about 3 min
)
FILE = {n: f for n, f, _ in SOURCES}
CMD = {n: "python3 " + " ".join(c) for n, _, c in SOURCES}
# What the model reads beyond site_inputs.read: its own code and the weather tables.
MODEL_FILES = tuple(
    "site/%s.py" % m
    for m in (
        "site_inputs",
        "site_model",
        "site_geometry",
        "site_traffic",
        "site_clock",
        "site_weather",
        "site_crew",
        "site_run",
        "site_sensitivity",
    )
) + ("site/weather/tables.md", "site/weather/start_month.csv")


def begin(name):
    return (
        "<!-- site_figures.py --write: begin %s (from docs/site-figures/; do not edit) -->" % name
    )


def end(name):
    return "<!-- site_figures.py --write: end %s -->" % name


def th(x):
    return "{:,}".format(int(round(float(x))))


# ---------------------------------------------------------------- the model's side (--run, --check)


def model(tree):
    sys.path.insert(0, os.path.join(tree, "site"))
    import site_inputs
    import site_weather

    return site_inputs, site_weather


def fingerprint(tree, files=(), data=None):
    """A hash of everything the site model reads at the tree: what site_inputs.read returns (but where and
    at which commit), the model's code and the weather tables. Task 440: files, further files (relative to the
    tree) a caller's model reads, hashed byte for byte after those; data, further JSON data it reads. With
    neither, the hash of the outputs in docs/site-figures/, with their commands (SOURCES, task 453)."""
    site_inputs, _ = model(tree)
    inp = site_inputs.read(tree)
    inp = {k: v for k, v in inp.items() if k not in ("tree", "commit")}
    h = hashlib.sha256(json.dumps(inp, sort_keys=True, default=str).encode())
    for rel in MODEL_FILES + tuple(files):
        with open(os.path.join(tree, rel), "rb") as f:
            h.update(rel.encode() + b"\0" + f.read())
    if not files and data is None:
        # Task 453: site-figures' own outputs are its commands' (SOURCES): a changed command reruns its output.
        data = {"sources": SOURCES}
    if data is not None:
        h.update(b"data\0" + json.dumps(data, sort_keys=True, default=str).encode())
    return h.hexdigest()[:16], site_inputs.commit_of(tree, inp["files"] + list(files))


# Task 440: a --check step whose model takes a minute (site_cell_window.py, site_cost.py) keeps beside its
# committed output a stamp: the fingerprint of its inputs when --write ran and a hash of the output it wrote.
# Its --check passes without running the model when both are still the tree's, and runs it as before otherwise
# (or with --full).


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def stamp_stale(stamp_path, fp, output):
    """Why the stamp at stamp_path does not vouch for output (the committed output's text) at the inputs'
    fingerprint fp; None when it does."""
    if not os.path.isfile(stamp_path):
        return "no stamp %s" % stamp_path
    with open(stamp_path) as f:
        st = json.load(f)
    if st.get("fingerprint") != fp:
        return "the inputs' fingerprint is %s, the stamp's %s (written at %s)" % (
            fp,
            st.get("fingerprint"),
            st.get("commit"),
        )
    if st.get("output") != text_hash(output):
        return "the committed output is not the one the stamp's run wrote"
    return None


def write_stamp(stamp_path, command, fp, commit, output):
    with open(stamp_path, "w") as f:
        json.dump(
            {"command": command, "commit": commit, "fingerprint": fp, "output": text_hash(output)},
            f,
            indent=1,
        )
        f.write("\n")


def site_fingerprint(tree, site_file, code=("site/site_windows.py",)):
    """Task 404: a hash of everything a second site's cases (site_windows.py) read at the tree: what site_inputs.read
    returns for each of the site file's working windows (but where and at which commit), the model's code with
    site_windows.py, the site file and its weather table (<site>.weather.md), byte for byte (task 472: code is the cases' own
    command, site_windows.py for Benban's, site_case.py for the US case's). The reference's
    fingerprint does not cover the site file or its weather. Returns (fingerprint, commit)."""
    site_inputs, _ = model(tree)
    rel = site_inputs.site_rel(tree, site_file)
    path = rel if os.path.isabs(rel) else os.path.join(tree, rel)
    wpath = path[: -len(".json")] + ".weather.md"
    h = hashlib.sha256()
    files = []
    for name in sorted(site_inputs.site(tree, rel)["operations"]["hours_a_day"]["windows"]):
        inp = site_inputs.read(tree, site_file, name)
        files = inp["files"]
        inp = {k: v for k, v in inp.items() if k not in ("tree", "commit")}
        h.update(name.encode() + b"\0" + json.dumps(inp, sort_keys=True, default=str).encode())
    for f in MODEL_FILES + tuple(code):
        with open(os.path.join(tree, f), "rb") as fh:
            h.update(f.encode() + b"\0" + fh.read())
    for f in (path, wpath):
        with open(f, "rb") as fh:
            h.update(os.path.basename(f).encode() + b"\0" + fh.read())
    return h.hexdigest()[:16], site_inputs.commit_of(tree, files + [os.path.relpath(wpath, tree)])


def inputs_snapshot(tree):
    """What the model read, for the README's inputs table and the weather table's month columns."""
    site_inputs, site_weather = model(tree)
    inp = site_inputs.read(tree)
    ops = inp["site"]["operations"]
    lost = site_weather.lost(tree)
    weather = {}
    for s in site_weather.SETS:
        months = {m: lost[s][m] for m in site_weather.MONTHS}
        worst, best = max(months, key=months.get), min(months, key=months.get)
        weather[s] = {
            "year": site_weather.limits(tree)[s],
            "worst": [worst, months[worst]],
            "best": [best, months[best]],
        }
    r = inp["rover"]
    return {
        "version": inp["version"],
        "cell": {
            str(k): {f: v[f] for f in ("cycle_s", "one_bay_s", "failures_per_bay")}
            for k, v in inp["cell"].items()
        },
        "placing": {
            str(k): {f: v[f] for f in ("placed_s", "entry_s")} for k, v in inp["placing"].items()
        },
        "rover": {
            "speed_travel": r["speed_travel"],
            "accel_travel": r["accel_travel"],
            "turning_radius": r["turning_radius"],
            "length": r["length"],
            "width": r["width"],
            "bay_length": {str(k): v for k, v in r["bay_length"].items()},
        },
        "window_h": ops["hours_a_day"]["window_h"],
        "reset_min": ops["cell_reset_min"]["value"],
        "weather_lost": weather,
    }


def run(tree, names):
    out = os.path.join(tree, OUT)
    os.makedirs(out, exist_ok=True)
    mpath = os.path.join(out, "manifest.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else {"outputs": {}}
    fp, commit = fingerprint(tree)
    for name, fname, cmd in SOURCES:
        if names and name not in names:
            continue
        t0 = time.time()
        print("site_figures.py: %s ..." % CMD[name], file=sys.stderr, flush=True)
        p = subprocess.run([sys.executable, "-B"] + cmd, cwd=tree, capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit("site_figures.py: %s failed:\n%s" % (CMD[name], p.stderr[-2000:]))
        with open(os.path.join(out, fname), "w", newline="\n") as f:
            f.write(p.stdout)
        man["outputs"][name] = {
            "file": fname,
            "command": CMD[name],
            "commit": commit,
            "fingerprint": fp,
            "seconds": int(round(time.time() - t0)),
        }
        save(mpath, man)  # after each output: a stopped run keeps what it finished
    if not names or "inputs" in names:
        with open(os.path.join(out, "inputs.json"), "w", newline="\n") as f:
            json.dump(inputs_snapshot(tree), f, indent=1, sort_keys=True)
            f.write("\n")
        man["outputs"]["inputs"] = {
            "file": "inputs.json",
            "command": "site_inputs.read and site_weather (A2)",
            "commit": commit,
            "fingerprint": fp,
            "seconds": 0,
        }
    save(mpath, man)
    if not names or "benban" in names:
        print("site_figures.py: python3 %s ..." % " ".join(BENBAN_CMD), file=sys.stderr, flush=True)
        p = subprocess.run(
            [sys.executable, "-B"] + BENBAN_CMD, cwd=tree, capture_output=True, text=True
        )
        if p.returncode != 0:
            sys.exit(
                "site_figures.py: python3 %s failed:\n%s" % (" ".join(BENBAN_CMD), p.stderr[-2000:])
            )
    if not names or "us" in names:
        os.makedirs(os.path.join(tree, os.path.dirname(US)), exist_ok=True)
        print("site_figures.py: python3 %s ..." % " ".join(US_CMD), file=sys.stderr, flush=True)
        p = subprocess.run(
            [sys.executable, "-B"] + US_CMD, cwd=tree, capture_output=True, text=True
        )
        if p.returncode != 0:
            sys.exit(
                "site_figures.py: python3 %s failed:\n%s" % (" ".join(US_CMD), p.stderr[-2000:])
            )
    for name, cmd in (("start", START_CMD), ("us-start", US_START_CMD), ("land", LAND_CMD)):
        if not names or name in names:
            os.makedirs(os.path.join(tree, os.path.dirname(cmd[-1])), exist_ok=True)
            print("site_figures.py: python3 %s ..." % " ".join(cmd), file=sys.stderr, flush=True)
            p = subprocess.run(
                [sys.executable, "-B"] + cmd, cwd=tree, capture_output=True, text=True
            )
            if p.returncode != 0:
                sys.exit(
                    "site_figures.py: python3 %s failed:\n%s" % (" ".join(cmd), p.stderr[-2000:])
                )


def benban_stale(tree, cs):
    """Task 404: why the committed Benban cases are not the tree's (None when they are)."""
    if cs is None:
        return None
    if "fingerprint" not in cs:
        return "%s carries no fingerprint (site_figures.py --run benban)" % BENBAN.replace(
            os.sep, "/"
        )
    fp, _ = site_fingerprint(tree, cs["site_file"])
    if cs["fingerprint"] != fp:
        return (
            "%s was run at other inputs than the tree's (ran at %s, fingerprint %s, the tree's %s; site_figures.py "
            "--run benban)"
            % (BENBAN.replace(os.sep, "/"), cs.get("commit", "?"), cs["fingerprint"], fp)
        )
    return None


def us_stale(tree, cs):
    """Task 472: why the committed US cases are not the tree's (None when they are)."""
    if cs is None:
        return None
    if "fingerprint" not in cs:
        return "%s carries no fingerprint (site_figures.py --run us)" % US.replace(os.sep, "/")
    fp, _ = site_fingerprint(tree, cs["site_file"], code=CASE_CODE)
    if cs["fingerprint"] != fp:
        return (
            "%s was run at other inputs than the tree's (ran at %s, fingerprint %s, the tree's %s; site_figures.py "
            "--run us)" % (US.replace(os.sep, "/"), cs.get("commit", "?"), cs["fingerprint"], fp)
        )
    return None


def start_stale(tree, d, missing=False, us=False):
    """Task 478: why the committed start years (us: the US case's) are not the tree's (None when they are).
    missing: whether their absence is a reason (the publish job's: it writes them on main) or not (--check, as the
    US case's)."""
    path, svg, name = (US_START, US_START_SVG, "us-start") if us else (START, START_SVG, "start")
    if d is None:
        return (
            "%s is missing (site_figures.py --run %s)" % (path.replace(os.sep, "/"), name)
            if missing
            else None
        )
    if us:
        fp, _ = site_fingerprint(tree, d["site_file"], code=start_code(tree, d["site_file"]))
    else:
        fp, _ = fingerprint(tree, START_CODE)
    if d.get("fingerprint") != fp or not os.path.exists(os.path.join(tree, svg)):
        return (
            "%s was run at other inputs than the tree's (ran at %s, fingerprint %s, the tree's %s; site_figures.py "
            "--run %s)"
            % (path.replace(os.sep, "/"), d.get("commit", "?"), d.get("fingerprint"), fp, name)
        )
    return None


def land_stale(tree, d, missing=False):
    """Task 482: why the committed land figures are not the tree's (None when they are). missing: whether their
    absence is a reason (the publish job's: it writes them on main) or not (--check on the branch that adds them)."""
    if d is None:
        return (
            "%s is missing (site_figures.py --run land)" % LAND.replace(os.sep, "/")
            if missing
            else None
        )
    fp, _ = fingerprint(tree, LAND_CODE)
    if d.get("fingerprint") != fp:
        return (
            "%s was run at other inputs than the tree's (ran at %s, fingerprint %s, the tree's %s; site_figures.py "
            "--run land)"
            % (LAND.replace(os.sep, "/"), d.get("commit", "?"), d.get("fingerprint"), fp)
        )
    return None


def save(path, man):
    with open(path, "w", newline="\n") as f:
        json.dump(man, f, indent=1, sort_keys=True)
        f.write("\n")


# ---------------------------------------------------------------- reading the committed outputs


def load(tree):
    d = os.path.join(tree, OUT)
    got = {
        "manifest": json.load(open(os.path.join(d, "manifest.json"))),
        "inputs": json.load(open(os.path.join(d, "inputs.json"))),
    }
    for name, fname, _ in SOURCES:
        got[name] = open(os.path.join(d, fname)).read()
    bp = os.path.join(tree, BENBAN)
    got["benban"] = json.load(open(bp)) if os.path.exists(bp) else None
    up = os.path.join(tree, US)
    got["us"] = json.load(open(up)) if os.path.exists(up) else None
    sp = os.path.join(tree, START)
    got["start"] = json.load(open(sp)) if os.path.exists(sp) else None
    sp = os.path.join(tree, US_START)
    got["us start"] = json.load(open(sp)) if os.path.exists(sp) else None
    sp = os.path.join(tree, LAND)
    got["land"] = json.load(open(sp)) if os.path.exists(sp) else None
    return got


def one(pattern, text, what):
    m = re.search(pattern, text, re.M)
    if not m:
        raise ValueError("site_figures.py: no %s in the committed output" % what)
    return m


def run_figures(text):
    """The figures the tables take from a site_run.py output."""
    g = {}
    g["modules"] = int(one(r"^modules placed a day [^:]*: (\d+)", text, "modules a day").group(1))
    m = one(
        r"^uptime: the cell's ([\d.]+), derived .* each cleared in ([\d.]+) min .*each rover's ([\d.]+)",
        text,
        "uptime",
    )
    g["uptime"], g["reset"], g["rover_uptime"] = m.group(1), float(m.group(2)), m.group(3)
    g["days"] = one(r"^days to build: the site ([\d.]+)", text, "days").group(1)
    m = one(
        r"^case: fleet (\d+), field speed ([\d.]+) m/s, uptime [\d.]+, ([\d.]+) h a day",
        text,
        "case",
    )
    g["fleet"], g["speed"], g["hours"] = int(m.group(1)), m.group(2), m.group(3)
    g["version"] = one(r"^inputs at [^:]*: cell (v\d+)", text, "cell version").group(1)
    return g


def caption(got, name, what):
    o = got["manifest"]["outputs"][name]
    r = run_figures(got["run"])
    return (
        "`%s` at `%s` (%s; cell %s, fleet %d at %s m/s, %s h worked a day, the cell's reset %g min, its uptime "
        "%s):"
        % (
            o["command"],
            o["commit"],
            what,
            r["version"],
            r["fleet"],
            r["speed"],
            r["hours"],
            r["reset"],
            r["uptime"],
        )
    )


def code(text):
    return ["```", text.rstrip("\n"), "```"]


# ---------------------------------------------------------------- the blocks


def block_inputs(got):
    i = got["inputs"]
    c, p, r = i["cell"], i["placing"], i["rover"]
    rows = [
        (
            "The cell's cycle a bay (seconds between bays back to back)",
            "`rover_cell/versions.json`: the newest `chosen` of direction "
            "`rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s`",
            "%.2f s (9), %.2f s (8)" % (c["9"]["cycle_s"], c["8"]["cycle_s"]),
        ),
        (
            "A rover's time in the cell (tube in to bay out)",
            "the same scores files: figure `one_bay_s`",
            "%.2f s (9), %.2f s (8)" % (c["9"]["one_bay_s"], c["8"]["one_bay_s"]),
        ),
        (
            "The cell's faults a bay",
            "the same: measure `failures_per_bay`",
            "%.4f (9), %.4f (8)" % (c["9"]["failures_per_bay"], c["8"]["failures_per_bay"]),
        ),
        (
            "Placing a bay, stopped in the aisle to release",
            '`field_placement/records/mix_sweep.txt`: each type\'s sweep median "with the entry"',
            "%.3f s (9), %.3f s (8)" % (p["9"]["placed_s"], p["8"]["placed_s"]),
        ),
        (
            "The rover's entry (and, mirrored, its exit)",
            'the same: "entry driven" median',
            "%.3f s (9), %.3f s (8)" % (p["9"]["entry_s"], p["8"]["entry_s"]),
        ),
        (
            "Field speed, acceleration",
            "`interfaces/rover_envelope.json` fields `speed_travel`, `accel_travel`",
            "%.1f m/s, %.1f m/s²" % (r["speed_travel"], r["accel_travel"]),
        ),
        (
            "Turning radius, body, bay lengths",
            "the same: `turning_radius`, `length`, `width`, `bays[].length`",
            "%g m; %.2f x %.2f m; %.3f / %.3f m"
            % (
                r["turning_radius"],
                r["length"],
                r["width"],
                r["bay_length"]["9"],
                r["bay_length"]["8"],
            ),
        ),
    ]
    o = got["manifest"]["outputs"]["inputs"]
    out = ["| What | From | At `%s` (%s) |" % (o["commit"], i["version"]), "|---|---|---|"]
    out += ["| %s | %s | %s |" % row for row in rows]
    return out


def block_run(got):
    return [
        caption(
            got,
            "run",
            "the reference case: the window, the weather's year average, the derived uptime, "
            "no work outside the window",
        ),
        "",
    ] + code(got["run"])


def block_move(got):
    lines = re.findall(
        r"^move (\w+)\s+([\d.]+) h .*: +(\d+) modules a day \(([+-][\d.]+) %\), (.*)$",
        got["move"],
        re.M,
    )
    out = [
        caption(
            got,
            "move",
            "the derived move and its low and high cases, each step at its low or high time, "
            "the move rule chosen again",
        ),
        "",
    ] + code(got["move"])
    rules = sorted({l[4] for l in lines})
    if rules == ["never moved"]:
        out += [
            "",
            "The best rule never moves the cell at %s, so neither the move's time (%s to %s h) nor the rule "
            "that keeps its steps inside the window moves the figure: **%s** in each case."
            % (run_figures(got["run"])["version"], lines[1][1], lines[2][1], th(lines[0][2])),
        ]
    return out


def block_sweep(got):
    r = run_figures(got["run"])
    return [
        caption(
            got,
            "sweep",
            "every case the reference's but the rule, the uptime, the fleet and the field speed; "
            '"never" and "max200" at uptime 1.0 only for the reference fleet and speed, '
            '"max200" with plain moves',
        ),
        "",
        "The uptime column is the cell's: %s is the derived (a %g-min reset, the rovers at their own %s), 1.000 sets "
        "the cell and each rover to 1.0. Columns: modules the rovers set a day, MW a day, days for the site and for "
        "1 GW, working systems for 1 GW in 90 days, the cell's and the rovers' idle shares, the cell's waits for the "
        "fleet, its moves, its faults and deliveries (%% of the working time), the longest laden drive, and what "
        "limits the day:" % (r["uptime"], r["reset"], r["rover_uptime"]),
        "",
    ] + code(got["sweep"])


def block_levers(got):
    t = got["levers"]
    ref = int(one(r"^reference: (\d+) modules a day", t, "levers' reference").group(1))
    rows = dict(
        (k.strip(), (int(v), p))
        for k, v, p in re.findall(r"^(\S.*?)\s+(\d+) \(([+-][\d.]+) %\)$", t, re.M)
    )
    best = max(rows.items(), key=lambda kv: abs(float(kv[1][1])))
    out = [
        caption(
            got,
            "levers",
            "the inputs of the other programs, moved one at a time, the best move rule chosen again",
        ),
        "",
    ] + code(t)
    if "rover-cell: cycle a bay -10 %" in rows and "rover-cell: failures a bay -20 %" in rows:
        out += [
            "",
            "Against the reference's %s: the cell's cycle -10 %% gives %s (%s %%), its failures a bay -20 %% %s "
            '(%s %%); the largest move of all is "%s", %s (%s %%).'
            % (
                th(ref),
                th(rows["rover-cell: cycle a bay -10 %"][0]),
                rows["rover-cell: cycle a bay -10 %"][1],
                th(rows["rover-cell: failures a bay -20 %"][0]),
                rows["rover-cell: failures a bay -20 %"][1],
                best[0],
                th(best[1][0]),
                best[1][1],
            ),
        ]
    return out


LIMITS = {
    "stricter": ("10 m/s", "over 0.2 mm/h", "the hour and the next", "35 degC"),
    "proposed": ("12 m/s", "over 1 mm/h", "the hour and the next", "35 degC"),
    "looser": ("15 m/s", "none", "the hour only", "40 degC"),
}


def block_limits(got):
    w = got["inputs"]["weather_lost"]
    wh = got["inputs"]["window_h"]
    rows = {
        m.group(1): m
        for m in re.finditer(
            r"^weather (\w+)\s+([\d.]+) h a day \(([\d.]+) lost to the weather\): +(\d+) modules a day \(([+-][\d.]+) %\), "
            r"site ([\d.]+) days",
            got["weather"],
            re.M,
        )
    }
    out = [
        caption(
            got,
            "weather",
            "each limit set's hours, table A2's year at the reference window; the best move rule "
            "chosen again; the change against the proposed limits",
        ),
        "",
        "| Limit set | Gust at 10 m | Rain | Thunder | Heat | Hours lost a day of the %g h window (worst month / best) "
        "| Hours a day after the weather (the model works them less the mud days) | Modules a day | Site, days |"
        % wh,
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in ("stricter", "proposed", "looser"):
        m, l = rows[s], w[s]
        cells = (
            [s if s != "proposed" else "proposed (the reference)"]
            + list(LIMITS[s])
            + [
                "%.2f (%.2f %s / %.2f %s)"
                % (l["year"], l["worst"][1], l["worst"][0], l["best"][1], l["best"][0]),
                m.group(2),
                th(m.group(4)) + ("" if s == "proposed" else " (%s %%)" % m.group(5)),
                m.group(6),
            ]
        )
        if s == "proposed":
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    return out


WINDOWS = {
    "reference": (
        "07:00-18:00 every day, public holidays off (the reference)",
        "Goulburn River's approvals (S20)",
    ),
    "consent": (
        "Mon-Fri 07:00-18:00, Sat 08:00-13:00, public holidays off: the consent as written",
        "Bomen SSD 8835 Sch 3 C10 (S19)",
    ),
    "night": (
        "**If night work were approved:** 06:00-02:00 every day (the old 20 h window, ours; its move steps "
        "in the stop)",
        "none in NSW (task 373)",
    ),
}


def block_windows(got):
    out = [
        caption(
            got,
            "weather",
            "each working window of `reference_site.json` with its own hours from table A4, its "
            "clock and its move rule",
        ),
        "",
        "| Window | Basis | Hours a week | Hours a calendar day | Lost to the weather | Hours a day after the weather "
        "(the model works them less the reference's mud days) | Modules "
        "the rovers set a day | Site, days |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for m in re.finditer(
        r"^window (\w+)\s+([\d.]+) h a day \(([\d.]+) h a week, ([\d.]+) h a calendar day, ([\d.]+) % lost "
        r"to the weather\): +(\d+) modules a day \(([+-][\d.]+) %\), site ([\d.]+) days -- (.*)$",
        got["weather"],
        re.M,
    ):
        name = m.group(1)
        label, basis = WINDOWS.get(name, (m.group(9), ""))
        cells = [
            label,
            basis,
            m.group(3),
            m.group(4),
            "%s %%" % m.group(5),
            m.group(2),
            th(m.group(6)) + ("" if name == "reference" else " (%s %%)" % m.group(7)),
            m.group(8),
        ]
        if name == "reference":
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    return out


def block_land(got):
    """Task 482: the reference's land against Bomen as built, from docs/site-figures/land.json (site_land.py)."""
    d = got["land"]
    r, u, b = d["reference"], d["every_corridor_at_the_cell"], d["bomen"]
    ha = lambda m2: "%.1f ha" % (m2 / 1e4)
    ws = r["widths_m"]
    runs = []
    for w in ws:
        if runs and runs[-1][0] == w:
            runs[-1][1] += 1
        else:
            runs.append([w, 1])
    wtext = " / ".join("%g%s" % (w, " x%d" % n if n > 1 else "") for w, n in runs)
    out = [
        "`%s` at `%s` (fingerprint `%s`): the land of the reference's layout as `site_geometry.py` lays it out, "
        "against Bomen Solar Farm as built, **derived from Bomen's Work As Executed drawing** (%s; measured by task "
        "479's `docs/site-layout/land_479.py` into `docs/site-layout/bomen_as_built.json`). Land counted the same "
        "way at both: a row's land its length x the pitch, corridor land the row-end gaps x the pitch, road land "
        "the spacing between tracker lines beyond a pitch."
        % (d["command"], d["commit"], d["fingerprint"], b["drawing"]),
        "",
        "| | The reference (corridors %s m, south to north) | Every corridor %g m (the reference before task 482) "
        "| Bomen as built |" % (wtext, max(u["widths_m"])),
        "|---|---|---|---|",
        "| Fence | %s | %s | %s |" % (ha(r["fence_m2"]), ha(u["fence_m2"]), ha(b["fence_m2"])),
        "| Row land | %s | %s | %s |" % (ha(r["rows_m2"]), ha(u["rows_m2"]), ha(b["rows_m2"])),
        "| Row-end corridors | %s | %s | %s |"
        % (ha(r["corridors_m2"]), ha(u["corridors_m2"]), ha(b["corridors_m2"])),
        "| North-south roads | %s | %s | %s |"
        % (ha(r["roads_m2"]), ha(u["roads_m2"]), ha(b["roads_m2"])),
        "| Corridors and roads | **%s, %.1f %% of the row land** | %s, %.1f %% | %s, %.1f %% |"
        % (
            ha(r["corridors_m2"] + r["roads_m2"]),
            100 * r["share"],
            ha(u["corridors_m2"] + u["roads_m2"]),
            100 * u["share"],
            ha(b["corridors_m2"] + b["roads_m2"]),
            100 * b["share"],
        ),
        "| Extra land against Bomen as built | **%s** (%.1f %% of the fence; %.1f MWdc at a fixed fence) | %s (%.1f %%; "
        "%.1f MWdc) | |"
        % (
            ha(r["extra_m2"]),
            100 * r["extra_of_fence"],
            r["mwdc_lost"],
            ha(u["extra_m2"]),
            100 * u["extra_of_fence"],
            u["mwdc_lost"],
        ),
        "",
        "The extra land is the corridor and road land beyond Bomen's %.1f %% of the row land: what the layout adds "
        "at a fixed capacity (at a fixed fence, the MWdc rows on it would hold). With all %s of Bomen's 4 m access "
        "track counted as corridor or road (%.1f %%, an upper bound) the reference's extra is %s."
        % (
            100 * b["share"],
            ha(b["track_inside_fence_m2"]),
            100 * b["share_with_track"],
            ha(r["extra_with_track_m2"]),
        ),
    ]
    return out


def block_start(got):
    m = one(
        r"^start month \(proposed limits; (\d+) working hours, ([\d.]+) days at the year's ([\d.]+) h\): (.*)$",
        got["weather"],
        "start month",
    )
    need, days, hours = m.group(1), float(m.group(2)), m.group(3)
    months = [(a, float(b)) for a, b in re.findall(r"(\w{3}) ([\d.]+)", m.group(4))]
    out = [
        caption(
            got,
            "weather",
            "days to build the site from the 1st of each month at the proposed limits, banking "
            "the reference case's %s working hours (%.1f days at %s h) as each start's weather and "
            "public holidays allow, from `weather/start_month.csv`" % (th(need), days, hours),
        ),
        "",
        "| Start (1st of) | Days to build the site | Against the year average (%.1f) |" % days,
        "|---|---|---|",
    ]
    for mo, d in months:
        out.append("| %s | %.1f | %+.1f (%+.0f %%) |" % (mo, d, d - days, 100 * (d - days) / days))
    lo, hi = min(months, key=lambda x: x[1]), max(months, key=lambda x: x[1])
    out += [
        "",
        "The quickest start is %s, %.1f days; the slowest %s, %.1f: the start month moves the build by %+.0f %% "
        "to %+.0f %% of the year average."
        % (lo[0], lo[1], hi[0], hi[1], 100 * (lo[1] - days) / days, 100 * (hi[1] - days) / days),
    ]
    return out


def fdate(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return "%d %s %d" % (d, MONTH_NAMES[m - 1], y)


NUMBERS = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
MONTH_NAMES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def block_start_years(got, key="start"):
    """Task 478: the figure and the table of each start year's days, from docs/site-figures/start_years.json (key
    "us start": the US case's, docs/site-us/fifth_standard_start_years.json)."""
    d = got[key]
    y0, y1 = d["years"]
    us = key == "us start"
    out = [
        "![Simulated: days to build %s by the month it starts, each weather year %d-%d (the median "
        "a point, the years' range a bar, the year average a line)](../%s)"
        % (
            "the US case, a second case, not the reference," if us else "the reference site",
            y0,
            y1,
            (US_START_SVG if us else START_SVG).replace(os.sep, "/"),
        ),
        "",
    ]
    if us:
        out += ['**A second case, not the reference.** %s ("A US case" below.)' % d["label"], ""]
        ref = got.get("start")
        if ref:
            span = lambda x, k: (
                min(m[k] if k == "median" else m[k][0] for m in x["months"]),
                max(m[k] if k == "median" else m[k][0] for m in x["months"]),
            )
            out += [
                "In a typical year it takes %d-%d days by start month (the reference's %d-%d), and %d-%d across "
                "the years and months (the reference's %d-%d): its mud takes %.0f %% of the hours worked."
                % (
                    span(d, "median")
                    + span(ref, "median")
                    + (
                        span(d, "shortest")[0],
                        span(d, "longest")[1],
                        span(ref, "shortest")[0],
                        span(ref, "longest")[1],
                        100 * d["mud"],
                    )
                ),
                "",
            ]
    out += [
        "`%s` at `%s` (fingerprint `%s`; a simulation, the figure above and this table): the days to build the site "
        "from the 1st of each month in each weather year %d-%d, each start banking %s %s working "
        "hours (%.1f days at the year's %.2f h, cell %s, %s modules a day) as that year's own weather, mud and public "
        "holidays allow (`%s`); the median, shortest and longest of the %d years, and the day a "
        "start on the 1st of the month in %d finishes in the median year:"
        % (
            d["command"],
            d["commit"],
            d["fingerprint"],
            y0,
            y1,
            "the US case's (its permit by daylight, the mud at its mid threshold)"
            if us
            else "the reference case's",
            th(d["need_h"]),
            d["days"],
            d["hours_a_day"],
            d["version"],
            th(d["modules_per_day"]),
            os.path.relpath(d["day_file"], "site").replace(os.sep, "/"),
            y1 - y0 + 1,
            d["plan_year"],
        ),
        "",
        "| Start (1st of) | Median year, days | Shortest (start year) | Longest (start year) | Finish in the median "
        "year, a start in %d |" % d["plan_year"],
        "|---|---|---|---|---|",
    ]
    for m in d["months"]:
        out.append(
            "| %s | **%d** | %d (%d) | %d (%d) | %s |"
            % (
                m["month"],
                m["median"],
                m["shortest"][0],
                m["shortest"][1],
                m["longest"][0],
                m["longest"][1],
                fdate(m["finish"]),
            )
        )
    if d.get("bank_days") is not None:  # task 481 (a start years run before it has none)
        out += [
            "",
            "The banks count the award's breaks as the model does (worked hours of the window; covered, they "
            "lengthen the cell's stops, so their cost is in the modules a day): over %d-%d `%s` averages %.3f h a "
            "calendar day against the model's %.2f h, and banked at that average the %s hours take %.1f days, the "
            "model's %.1f (%+.1f %%)."
            % (
                d["bank_years"][0],
                d["bank_years"][1],
                os.path.relpath(d["day_file"], "site").replace(os.sep, "/"),
                d["bank_h_a_day"],
                d["hours_a_day"],
                th(d["need_h"]),
                d["bank_days"],
                d["days"],
                100 * (d["bank_days"] - d["days"]) / d["days"],
            ),
        ]
    return out


def block_start_years_prose(got):
    """Task 478: what a builder takes from the start years, each figure from start_years.json."""
    d = got["start"]
    ms = d["months"]
    quick = min(ms, key=lambda m: (m["median"], m["longest"][0]))
    slow = max(ms, key=lambda m: m["median"])
    wet = max(ms, key=lambda m: m["longest"][0])
    dry = min(ms, key=lambda m: m["shortest"][0])
    sure = min(ms, key=lambda m: (m["longest"][0], m["median"]))
    full = dict(
        zip(
            MONTH_NAMES,
            (
                "January",
                "February",
                "March",
                "April",
                "May",
                "June",
                "July",
                "August",
                "September",
                "October",
                "November",
                "December",
            ),
        )
    )
    an = lambda m: ("an " if full[m["month"]][0] in "AEIOU" else "a ") + full[m["month"]]
    out = [
        "In a typical year (the median of the %s weather years) the reference site takes **%d days** from %s start and **%d** "
        "from %s start, against the model's year average of %.1f. The weather year moves it more than the month "
        "does: the slowest start took **%d days** (%s %d, a wet year's mud holding the rovers off the ground) and "
        "the quickest **%d** (%s %d)."
        % (
            NUMBERS.get(d["years"][1] - d["years"][0] + 1, "years"),
            quick["median"],
            an(quick),
            slow["median"],
            an(slow),
            d["days"],
            wet["longest"][0],
            wet["month"],
            wet["longest"][1],
            dry["shortest"][0],
            dry["month"],
            dry["shortest"][1],
        )
    ]
    if sure is quick:
        out[0] += (
            " A builder with a date to keep should plan on the longest year, not the median: %s start, at most "
            "**%d days** in these years, is both the quickest and the surest."
            % (an(sure), sure["longest"][0])
        )
    else:
        out[0] += (
            " A builder with a date to keep should plan on the longest year, not the median: %s start, at most "
            "**%d days** in these years, is the surest, while %s start, the quickest in a typical year, took "
            "%d in %d."
            % (an(sure), sure["longest"][0], an(quick), quick["longest"][0], quick["longest"][1])
        )
    return out


RESETS = {
    1.0: "An attendant at the cell, few escalations",
    2.0: "An attendant at the cell, 2 min",
    3.46: "Study 395's low: the technician at the cell, response and time away at their low",
    3.6: "Before task 375: an attendant, 20 % escalated, no try billed",
    4.08: "Reference: an attendant tries first, 26 % escalated to the technician based at the cell (2 + 0.26 x 8.0 min)",
    4.5: "Study 395's high: the technician at the cell, response and time away at their high",
    4.6: "Before task 400 (the former reference): the technician roaming the site (2 + 0.26 x 10 min)",
    5.0: "A person resets it (357's middle case, ours)",
    10.0: "No attendant: a roaming technician",
}


def block_reset(got):
    rows = []
    for m in re.finditer(
        r"^reset +([\d.]+) min \((.*?)\): the cell's uptime ([\d.]+), +(\d+) modules a day "
        r"\(([+-][\d.]+) %\), site ([\d.]+) days",
        got["reset"],
        re.M,
    ):
        rows.append(
            (float(m.group(1)), m.group(2), m.group(3), int(m.group(4)), m.group(6), m.group(5))
        )
    ref, nsens = rows[0], len(rows)
    for name in ("reset_2.0", "reset_5.0"):
        r = run_figures(got[name])
        rows.append(
            (
                r["reset"],
                "",
                r["uptime"],
                r["modules"],
                r["days"],
                "%+.1f" % (100.0 * (r["modules"] - ref[3]) / ref[3]),
            )
        )
    out = [
        "`%s` (%s) and `%s` / `%s` at `%s`, the reference case otherwise (cell %s, fleet %d at %s m/s, %s h), "
        "the best move rule chosen again:"
        % (
            CMD["reset"],
            ", ".join("%g" % r[0] for r in rows[:nsens]),
            CMD["reset_2.0"],
            CMD["reset_5.0"].split()[-1],
            got["manifest"]["outputs"]["reset"]["commit"],
            run_figures(got["run"])["version"],
            run_figures(got["run"])["fleet"],
            run_figures(got["run"])["speed"],
            run_figures(got["run"])["hours"],
        ),
        "",
        "| Who clears a stop | Reset | The cell's uptime | Modules the rovers set a day | Days for the site |",
        "|---|---|---|---|---|",
    ]
    for mins, name, up, mod, days, pct in sorted(rows):
        cells = [
            RESETS.get(mins, name),
            ("%.1f min" if round(mins, 1) == mins else "%.2f min") % mins,
            up,
            th(mod) + ("" if mins == ref[0] else " (%s %%)" % pct),
            days,
        ]
        if mins == ref[0]:
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    below = [r for r in rows if r[0] < ref[0]]
    above = [r for r in rows if r[0] > ref[0]]
    if below and above:
        lo, hi = max(below), min(above)
        out += [
            "",
            "Each minute a stop takes costs about %s modules a day (%.0f %%) near the reference (%g to %g min)."
            % (
                th((lo[3] - hi[3]) / (hi[0] - lo[0])),
                100.0 * (lo[3] - hi[3]) / (hi[0] - lo[0]) / ref[3],
                lo[0],
                hi[0],
            ),
        ]
    return out


LOSS_NAMES = {
    "all three": "**All three (the reference)**",
    "none": "None of the three",
    "mud days": "Mud days",
    "breaks": "The award's breaks",
    "ramp": "The first weeks",
}


def block_losses(got):
    """Task 408: the figure at each loss's low and high, without it, and the uncovered breaks' case."""
    rows = []
    for m in re.finditer(
        r"^loss (.+?) +\| (.*?) \| mud ([\d.]+) %, ([\d.]+) h a day, stop \+([\d.]+) min, breaks ([\d.]+) % "
        r"of the hours, ramp ([\d.]+) days: +(\d+) modules a day \(([+-][\d.]+) %\), site ([\d.]+) days",
        got["losses"],
        re.M,
    ):
        rows.append(m.groups())
    if not rows or rows[0][0] != "all three":
        raise ValueError("site_figures.py: no losses in the committed output")
    ref = int(rows[0][7])
    out = [
        "`%s` at `%s`, the reference case otherwise (cell %s, fleet %d at %s m/s), the best move rule chosen "
        "again; each loss moved alone:"
        % (
            CMD["losses"],
            got["manifest"]["outputs"]["losses"]["commit"],
            run_figures(got["run"])["version"],
            run_figures(got["run"])["fleet"],
            run_figures(got["run"])["speed"],
        ),
        "",
        "| Loss | Case | Mud days, share of the hours worked | Hours worked a day | A stop's minutes added by the breaks "
        "| The breaks' share of the hours | Days lost to the first weeks | Modules the rovers set a day | Against the "
        "reference | Days for the site |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for loss, case, mud, hours, stop, brk, ramp, mod, pct, days in rows:
        cells = [
            LOSS_NAMES.get(loss, loss),
            case,
            mud + " %",
            hours,
            stop,
            brk + " %",
            ramp,
            th(mod),
            "" if loss == "all three" else pct + " %",
            days,
        ]
        if loss == "all three":
            cells = ["**%s**" % c if not c.startswith("**") and c else c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    none = [r for r in rows if r[0] == "none"]
    if none:
        out += [
            "",
            "Together the three take %s modules a day (%.1f %%) from the figure without them (%s)."
            % (
                th(int(none[0][7]) - ref),
                100.0 * (int(none[0][7]) - ref) / int(none[0][7]),
                th(none[0][7]),
            ),
        ]
    return out


BENBAN_NAMES = {
    "daylight": "Daylight (the reference's hours)",
    "night": "**Night**",
    "06-02": "06:00-02:00",
}


def block_benban(got):
    cs = got["benban"]
    by = {c["name"]: c for c in cs["cases"]}
    c0 = cs["cases"][0]
    out = [
        "`%s` at `%s` (cell %s, fleet %d, reset %g min), from `%s`:"
        % (
            cs.get("command", "python3 site/site_windows.py"),
            c0["commit"],
            c0["version"],
            c0["fleet"],
            c0["reset"],
            BENBAN.replace(os.sep, "/"),
        ),
        "",
        "| Case at Benban 16-2 | Window | Window h a day | Lost to the weather a day (heat / gust) | Hours worked a day "
        "| Modules a day | Days for the site |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in cs["cases"]:
        w = c["weather"]
        lost = sum(w["lost_h"].values())
        out.append(
            "| %s | %s | %g | %.2f (%.2f / %.2f), %.1f %% | %.2f | **%s** | %.1f |"
            % (
                BENBAN_NAMES.get(c["name"], c["name"]),
                c["label"].split(" (")[0].split(": ", 1)[-1],
                w["open_h"],
                lost,
                w["lost_h"]["heat"],
                w["lost_h"]["gust"],
                100 * w["lost_share"],
                c["hours"],
                th(c["modules_per_day"]),
                c["days"],
            )
        )
    if "night" in by and "daylight" in by:
        n, d = by["night"], by["daylight"]
        dm = n["modules_per_day"] - d["modules_per_day"]
        out += [
            "",
            "Night against daylight at the same site: **%s%s modules a day (%+.0f %%)**, from %+.2f h worked a "
            "day."
            % (
                "+" if dm >= 0 else "-",
                th(abs(dm)),
                100.0 * dm / d["modules_per_day"],
                n["hours"] - d["hours"],
            ),
        ]
    return out


US_NAMES = {
    "permit": "**The permit by daylight**",
    "reference-hours": "The reference's hours (a comparison)",
}


def block_us(got):
    """Task 472: the US case's table, from docs/site-us/fifth_standard_cases.json (site_case.py)."""
    cs = got["us"]
    c0 = cs["cases"][0]
    out = [
        "`%s` at `%s` (cell %s, fleet %d, reset %g min; %s modules, %.1f MWdc), from `%s`:"
        % (
            cs.get("command", "python3 site/site_case.py"),
            c0["commit"],
            c0["version"],
            c0["fleet"],
            c0["reset"],
            th(c0["modules"]),
            c0["mw"],
            US.replace(os.sep, "/"),
        ),
        "",
        "| Case at Fifth Standard | Window h a day | Lost to the weather a day (heat / gust / rain) | Hours after the "
        "weather | Mud, share of the hours worked (low-high) | Hours worked a day | Modules a day (at the mud's edges) "
        "| Days for the site |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in cs["cases"]:
        w = c["weather"]
        out.append(
            "| %s | %.2f | %.2f (%.2f / %.2f / %.2f), %.1f %% | %.2f | %.2f %% (%.2f-%.2f) | %.2f | **%s** (%s-%s) "
            "| %.1f (%.1f-%.1f) |"
            % (
                US_NAMES.get(c["name"], c["name"]),
                w["open_h"],
                sum(w["lost_h"].values()),
                w["lost_h"]["heat"],
                w["lost_h"]["gust"],
                w["lost_h"]["rain"],
                100 * w["lost_share"],
                c["hours_weather"],
                100 * c["mud"]["mid"],
                100 * c["mud"]["low"],
                100 * c["mud"]["high"],
                c["hours"]["mid"],
                th(c["modules_per_day"]["mid"]),
                th(c["modules_per_day"]["high"]),
                th(c["modules_per_day"]["low"]),
                c["days"]["mid"],
                c["days"]["low"],
                c["days"]["high"],
            )
        )
    out += [
        "",
        "Mud: an hour is lost when ERA5-Land's 0-7 cm soil moisture is over **%.3f m3/m3** (low loss %.3f, high "
        "loss %.3f), the threshold of the site's own topsoil by the reference's chain (`sites/fifth_standard.weather.md`, "
        "table B5)." % (c0["threshold"]["mid"], c0["threshold"]["low"], c0["threshold"]["high"]),
    ]
    return out


def block_us_prose(got):
    """Task 472: the US case against the reference, each figure from the committed outputs."""
    c = got["us"]["cases"][0]
    r = run_figures(got["run"])
    o = got["manifest"]["outputs"]["run"]
    m = one(
        r"^losses \(task 408\): mud \(soil moisture over the rover's threshold, task 467\) ([\d.]+) % of the hours "
        r"worked \(([\d.]+) -> ",
        got["run"],
        "the reference's mud",
    )
    ref_mud, ref_hw = float(m.group(1)), float(m.group(2))
    ref_modules = int(
        one(r"^site: .*?; (\d+) modules of ", got["run"], "the reference's modules").group(1)
    )
    mod = c["modules_per_day"]["mid"]
    rate_us, rate_ref = mod / c["hours"]["mid"], r["modules"] / float(r["hours"])
    return [
        "From `%s` (above) and the reference's `%s` at `%s`: the US case by its permit's daylight places **%s modules "
        "a day** (%s-%s at the mud's edges) against the reference's %s at Bomen, **%+.0f %%**, from %.2f h worked a "
        "day against %s. Mud takes **%.2f %%** of the hours worked here against %.2f %% at Bomen (%s), and the "
        "weather leaves %.2f h a day against %.2f. Modules an hour worked: %.0f here, %.0f at Bomen; the site has %s "
        "modules against Bomen's %s and takes %.1f days against %s."
        % (
            US.replace(os.sep, "/"),
            o["command"],
            o["commit"],
            th(mod),
            th(c["modules_per_day"]["high"]),
            th(c["modules_per_day"]["low"]),
            th(r["modules"]),
            100.0 * (mod / r["modules"] - 1),
            c["hours"]["mid"],
            r["hours"],
            100 * c["mud"]["mid"],
            ref_mud,
            "less" if 100 * c["mud"]["mid"] < ref_mud else "more",
            c["hours_weather"],
            ref_hw,
            rate_us,
            rate_ref,
            th(c["modules"]),
            th(ref_modules),
            c["days"]["mid"],
            r["days"],
        )
    ]


# ---------------------------------------------------------------- task 403: the prose that repeats the figures


def crew_figures(text):
    """The crew's lines of a site_run.py output."""
    g = {}
    m = one(r"^person-hours a day \(paid\): .*? over ([\d.]+) paid h a day", text, "paid hours")
    g["paid_h"] = float(m.group(1))
    m = one(
        r"^modules a person-hour \(simulated\): the system's own work ([\d.]+) .*everything the site gets from the "
        r"system ([\d.]+) ",
        text,
        "modules a person-hour",
    )
    g["system"], g["site"] = m.group(1), m.group(2)
    m = one(
        r"^crew cases low / reference / high .*: people a shift, the system's (\d+) / (\d+) / (\d+), the site's "
        r"(\d+) / (\d+) / (\d+); modules a person-hour \(simulated\), the system's ([\d.]+) / ([\d.]+) / ([\d.]+), the "
        r"site's ([\d.]+) / ([\d.]+) / ([\d.]+)",
        text,
        "crew cases",
    )
    g["people_system"], g["people_site"] = m.group(1, 2, 3), m.group(4, 5, 6)
    g["rate_system"], g["rate_site"] = m.group(7, 8, 9), m.group(10, 11, 12)
    m = one(
        r"^the published bar .*: by hand ([\d.]+)-([\d.]+) modules a person-hour; robot-assisted crews ([\d.]+) "
        r"\((\w+)\) and ([\d.]+) \((\w+)\)",
        text,
        "the published bar",
    )
    g["hand"] = (m.group(1), m.group(2))
    g["robots"] = ((m.group(3), m.group(4)), (m.group(5), m.group(6)))
    return g


def against(x, lo, hi, inside="inside"):
    x, lo, hi = float(x), float(lo), float(hi)
    return "below" if x < lo else ("above" if x > hi else inside)


def block_crew(got):
    r, c = run_figures(got["run"]), crew_figures(got["run"])
    o = got["manifest"]["outputs"]["run"]
    hand, (r1, r2) = c["hand"], c["robots"]
    lo_s, hi_s = sorted(c["rate_site"][::2], key=float)
    return [
        "**At this commit** (`%s` at `%s`: paid over the %g h window, cell %s, the cell's reset %g min, %s a day): "
        "the system's own work gives **%s** modules a paid person-hour, **%s** the robot-assisted crews' claimed %s "
        "(%s) and %s (%s), %s the %s-%s by hand; the low crew (%s a shift) gives %s, the high (%s) %s. Over everyone, "
        "**%s** (%s-%s), %s the %s-%s by hand."
        % (
            o["command"],
            o["commit"],
            c["paid_h"],
            r["version"],
            r["reset"],
            th(r["modules"]),
            c["system"],
            against(c["system"], r1[0], r2[0], "between"),
            r1[0],
            r1[1],
            r2[0],
            r2[1],
            against(c["system"], hand[0], hand[1]),
            hand[0],
            hand[1],
            c["people_system"][0],
            c["rate_system"][0],
            c["people_system"][2],
            c["rate_system"][2],
            c["site"],
            lo_s,
            hi_s,
            against(c["site"], hand[0], hand[1]),
            hand[0],
            hand[1],
        )
    ]


def block_benban_prose(got):
    by = {c["name"]: c for c in got["benban"]["cases"]}
    r = run_figures(got["run"])
    n, d, e = by["night"], by["daylight"], by["06-02"]
    win = n["label"].split(": ", 1)[-1].split(" ")[0]
    closed = "-".join(reversed(win.split("-")))
    heat = lambda c: c["weather"]["lost_h"]["heat"]
    gains = (n["modules_per_day"] / d["modules_per_day"]) > (
        n["weather"]["open_h"] / d["weather"]["open_h"]
    )
    rate_b, rate_r = d["modules_per_day"] / d["hours"], r["modules"] / float(r["hours"])
    same = round(rate_b) == round(rate_r)
    out = [
        "From `%s` (above) and the reference's `%s` at `%s`: the night window gains %s than its hours (%s for "
        "%g h open a day against %g): it leaves out %s, the hottest hours, and loses %s to heat (%.2f h) than 06:00-02:00 does "
        "(%.2f h), and %s than daylight's %g h do (%.2f h). Daylight at Benban is %s than at Bomen (%s against %s a "
        "day, %.2f h worked against %s). Modules an hour worked are %s (%.0f at Benban, %.0f at Bomen)%s."
        % (
            BENBAN.replace(os.sep, "/"),
            got["manifest"]["outputs"]["run"]["command"],
            got["manifest"]["outputs"]["run"]["commit"],
            "more" if gains else "less",
            "%+.0f %% modules" % (100.0 * (n["modules_per_day"] / d["modules_per_day"] - 1)),
            n["weather"]["open_h"],
            d["weather"]["open_h"],
            closed,
            "less" if heat(n) < heat(e) else "more",
            heat(n),
            heat(e),
            "less" if heat(n) < heat(d) else "more",
            d["weather"]["open_h"],
            heat(d),
            "worse" if d["modules_per_day"] < r["modules"] else "better",
            th(d["modules_per_day"]),
            th(r["modules"]),
            d["hours"],
            r["hours"],
            "the same at both sites" if same else "not the same at both sites",
            rate_b,
            rate_r,
            ": the cell is the limit, and its rovers keep up on the longer, narrower site"
            if same
            else "",
        )
    ]
    return out


# What each assumption is (site_sensitivity.py's names): its label, its value's unit and its basis. Every value and
# every figure comes from the committed output; what is typed here is what the assumption is and why it is ours.
ASSUMPTIONS = {
    "hours_a_day": (
        "Hours a day after the weather",
        "%s h, every day (derived; public holidays averaged in; the model works them less the mud days)",
        "the window 07:00-18:00 every day but the NSW public holidays (Goulburn River's approvals, S20) less "
        'the weather\'s loss at the proposed limits ("Working hours and weather": its limit sets and the '
        "other windows there)",
        " h",
    ),
    "yard_kits": (
        "Kits the cell's yard holds",
        "%s",
        "room for the next load while one is used",
        "",
    ),
    "cell_reset_min": (
        "Minutes to clear a stop of the cell",
        "%s min",
        "an attendant tries first (S16, S17), the "
        "escalated share (task 372's by failure mode, S22) to the technician based at the cell since "
        'task 400 ("Stops and uptime": its composition and its cases)',
        " min",
    ),
    "row_bays": (
        "Bays a row",
        "%s",
        "published NX rows hold 78-89 modules; the owner's mix of 9 and 8 alternating in every row",
        "",
    ),
    "rover_uptime": (
        "Each rover's uptime",
        "%s",
        "run 357: hardware, stops a trip and the time to reach and reset a rover (ours)",
        "",
    ),
    "blocks_east_west": (
        "Columns of blocks",
        "%s (the site's blocks kept)",
        "a square field like Bomen's",
        "",
    ),
    "corridor_width_m": (
        "Corridor width",
        "%s m",
        "two lanes with headland for a laden turn, the cell's pad between",
        " m",
    ),
    "corridor_widths_m": (
        "Corridor widths, south to north",
        "%s m",
        "each as wide as what it serves needs (task 479): "
        "the cell's corridor its pad and door, the others a laden turn into one band beside a second "
        'one-way lane, the outer two no route ("The reference site"); halved and doubled all '
        "together",
        " m",
    ),
    "gap_m": ("Gap kept between rovers", "%s m", "beyond their half lengths", " m"),
    "cell_hardware_q": (
        "The cell's hardware downtime",
        "%s h an hour (derived)",
        "`cell_parts.csv`: each part's count "
        "x MTTR / MTBF, the arms' MTBF published (S18), the rest ours, spares on site",
        "",
    ),
    "row_end_set_s": (
        "The row-end crew's time a bay",
        "%s s",
        'a telehandler and two people lift the bay off the rover and seat it ("Who sets a bay")',
        " s",
    ),
    "corner_lateral_accel": (
        "Lateral acceleration at a corner",
        "%s m/s²",
        "about a tenth of the rover's tip limit",
        "",
    ),
    "road_width_m": (
        "Road width",
        "%s m",
        "a 4 m track (S5) and the inverter stations' pads",
        " m",
    ),
    "rover_stops_a_trip": (
        "Rover stops a trip",
        "%s",
        "how often (not how long: the rovers' uptime)",
        "",
    ),
    "kit_bays": (
        "A shuttle load",
        "%s bays",
        "pallets, tubes and rails for as many bays on a 13.6 m flatbed",
        "",
    ),
    "move_hours": (
        "A move of the cell",
        "%s h (derived)",
        'the sum of `move_steps` ("The cell\'s move"); every step scaled',
        " h",
    ),
    "yard_s_a_bay": (
        "Yard hand's seconds a bay",
        "%s s",
        "a quarter pallet change, a tube, ten rails (sets people only)",
        " s",
    ),
    "shuttle_speed": ("Shuttle speed", "%s m/s", "a laden flatbed on site tracks", " m/s"),
    "shuttle_load_s": ("Shuttle loading", "%s s", "a telehandler", " s"),
    "shuttle_unload_s": ("Shuttle unloading", "%s s", "a telehandler", " s"),
}


def assumption_rows(text):
    ref = int(one(r"^reference: (\d+) modules a day", text, "assumptions' reference").group(1))
    rows = []
    for line in text.splitlines()[2:]:
        m = re.match(r"^(\S+)\s+(\S+)\s+(.*?)\s{2,}(.*)$", line)
        if not m:
            if line.strip():  # task 491: a row not understood fails, not left out of the table
                raise ValueError("site_figures.py: assumptions' line not understood: %s" % line)
            continue
        cells = re.findall(r"\s*(.+?): (\d+) \(([+-][\d.]+) %\)", m.group(4))
        if len(cells) != 2:
            raise ValueError("site_figures.py: assumptions' line not understood: %s" % line)
        rows.append((m.group(1), m.group(2), m.group(3).replace(" bays a row", ""), cells))
    return ref, rows


PAIRED_WHY = (
    "each as wide as what it serves needs (task 479), bands paired back to back (task 491): the cell's "
    "corridor its pad and door, four a laden turn into the bands either side beside a second one-way lane, one "
    "a turn into one band, Bomen's median gap between the pairs, the outer two no route (\"The reference "
    'site"); halved and doubled all together'
)


def paired(v):
    """Task 491: corridor widths as the sensitivity prints them ("0/19.5/3.8/.../0" or "0/15.5x4/20/..."): a gap
    between paired bands (narrower than a corridor with lanes, 6 m) in them."""
    try:
        return any(0 < float(w.split("x")[0]) < 6.0 for w in str(v).split("/"))
    except ValueError:
        return False


def block_assumptions(got):
    ref, rows = assumption_rows(got["assumptions"])
    out = [
        caption(
            got,
            "assumptions",
            "each assumption of ours halved and doubled, the rest the reference's, the best "
            "move rule chosen again; a value held at its bound says so; rows by the larger "
            "move",
        ),
        "",
        "Modules the rovers set a day against the reference's **%s**:" % th(ref),
        "",
        "| Assumption | Value | Basis | Halved | Doubled |",
        "|---|---|---|---|---|",
    ]
    for name, basis, v, cells in rows:
        label, fmt, why, unit = ASSUMPTIONS.get(name, (name, "%s", basis, ""))
        if name == "corridor_widths_m" and paired(v):
            why = PAIRED_WHY
        if all(int(c[1]) == ref for c in cells):
            hc = ["no change", "no change"]
        else:
            hc = [
                "%s%s: %s (%s %%)"
                % (
                    x.replace(" bays a row", ""),
                    unit if "held" not in x else "",
                    th(mo),
                    "0.0" if float(pc) == 0 else pc,
                )
                for x, mo, pc in cells
            ]
        out.append("| %s | %s | %s | %s | %s |" % (label, fmt % v, why, hc[0], hc[1]))
    out += [
        "| Module rating | 620 W | a mid bin of the published 610-635 W | MW a day only, in proportion | |",
        "| Unladen speed | the laden field speed | the step on the tyres binds it, not the load | not varied | |",
    ]
    return out


BLOCKS = (
    ("inputs", block_inputs),
    ("weather limits", block_limits),
    ("weather windows", block_windows),
    ("start years", block_start_years),
    ("start years prose", block_start_years_prose),
    ("us start years", lambda got: block_start_years(got, "us start")),
    ("start month", block_start),
    ("losses", block_losses),
    ("reset", block_reset),
    ("run", block_run),
    ("move", block_move),
    ("sweep", block_sweep),
    ("levers", block_levers),
    ("benban", block_benban),
    ("crew", block_crew),
    ("benban prose", block_benban_prose),
    ("assumptions", block_assumptions),
    ("us", block_us),
    ("us prose", block_us_prose),
    ("land", block_land),
)


def blocks(got):
    out = {}
    for name, f in BLOCKS:
        if name in ("benban", "benban prose") and got["benban"] is None:
            continue
        if name in ("us", "us prose") and got.get("us") is None:
            continue
        if name in ("start years", "start years prose") and got.get("start") is None:
            continue
        if name == "us start years" and got.get("us start") is None:
            continue
        if (
            name == "land" and got.get("land") is None
        ):  # task 482: written on main by the publish job
            continue
        out[name] = "\n".join([begin(name), ""] + f(got) + ["", end(name)])
    return out


def with_blocks(readme, bs):
    for name, text in bs.items():
        i, j = readme.find(begin(name)), readme.find(end(name))
        if i < 0 or j < i:
            raise ValueError("site_figures.py: site/README.md has no markers for %s" % name)
        readme = readme[:i] + text + readme[j + len(end(name)) :]
    return readme


def stale_blocks(readme, bs):
    """The blocks the README does not show as the committed outputs give them."""
    return [name for name, text in bs.items() if readme.count(text) != 1]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--run", nargs="*", metavar="NAME", help="rerun these outputs (all when none is named)"
    )
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    if a.run is not None:
        bad = [
            n
            for n in a.run
            if n not in FILE and n not in ("inputs", "benban", "us", "start", "us-start", "land")
        ]
        if bad:
            sys.exit(
                "site_figures.py: no output %s (%s, inputs, benban, us, start, us-start, land)"
                % (bad, ", ".join(FILE))
            )
        run(tree, a.run)
    rpath = os.path.join(tree, README)
    readme = open(rpath).read()
    bs = blocks(load(tree))
    if not a.check:
        new = with_blocks(readme, bs)
        with open(rpath, "w", newline="\n") as f:
            f.write(new)
        print("site_figures.py: %d blocks written to %s" % (len(bs), README))
        return 0
    failed = []
    for name in stale_blocks(readme, bs):
        failed.append(
            "site/README.md's block %s is not its committed output's (site_figures.py --write)"
            % name
        )
    fp, commit = fingerprint(tree)
    man = load(tree)["manifest"]["outputs"]
    for name in list(FILE) + ["inputs"]:
        o = man.get(name)
        if not o or o["fingerprint"] != fp:
            failed.append(
                "docs/site-figures/%s was run at other inputs than the tree's (ran at %s; site_figures.py "
                "--run %s)" % (FILE.get(name, "inputs.json"), o["commit"] if o else "never", name)
            )
    why = benban_stale(tree, load(tree)["benban"])
    if why:
        failed.append(why)
    why = us_stale(tree, load(tree)["us"])
    if why:
        failed.append(why)
    why = start_stale(tree, load(tree)["start"])
    if why:
        failed.append(why)
    why = start_stale(tree, load(tree)["us start"], us=True)
    if why:
        failed.append(why)
    why = land_stale(tree, load(tree)["land"])
    if why:
        failed.append(why)
    for f in failed:
        print("site_figures.py: " + f)
    print("site_figures.py --check: %s" % ("ok" if not failed else "%d stale" % len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
