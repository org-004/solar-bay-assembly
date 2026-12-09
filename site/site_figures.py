#!/usr/bin/env python3
"""site_figures.py (task 399): the figure tables of site/README.md, written from the site model's committed
outputs in docs/site-figures/ (each the stdout of one command at a named commit), never typed by hand.

  python3 site/site_figures.py --run [NAME ...]   # rerun the commands at the tree (all: about 35 min), then --write
  python3 site/site_figures.py --write            # rewrite the README's marked blocks from the committed outputs
  python3 site/site_figures.py --check            # exit 1 when a block or an output is stale (tools/check.sh)

The outputs (SOURCES): site_run.py (the reference case), site_sensitivity.py --reset, --move, --weather and
--levers, site_run.py --reset 2.0 and 5.0, and site_run.py --sweep; inputs.json is what the model read (the
cell, the placing, the rover, table A2's losses). manifest.json records, for each, its command, the commit
it ran at and a fingerprint of everything the model reads (site_inputs.read at the tree, the model's code,
the weather tables). --check fails when an output's fingerprint is not the tree's (a move of the cell, the
reset, the window ...: rerun --run, machine time only) or when a README block differs from what the
committed outputs give. //site:figures_test checks the blocks against the committed outputs without
running the model (under 1 s). The Benban table is read from docs/site-benban/benban_cases.json
(site_windows.py --json, written by tools/video/site_film_second.sh).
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
)
FILE = {n: f for n, f, _ in SOURCES}
CMD = {n: "python3 " + " ".join(c) for n, _, c in SOURCES}
# What the model reads beyond site_inputs.read: its own code and the weather tables.
MODEL_FILES = tuple("site/%s.py" % m for m in ("site_inputs", "site_model", "site_geometry", "site_traffic", "site_clock",
                                                "site_weather", "site_crew", "site_run", "site_sensitivity")) + (
    "site/weather/tables.md", "site/weather/start_month.csv")


def begin(name):
    return "<!-- site_figures.py --write: begin %s (from docs/site-figures/; do not edit) -->" % name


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


def fingerprint(tree):
    """A hash of everything the site model reads at the tree: what site_inputs.read returns (but where and
    at which commit), the model's code and the weather tables."""
    site_inputs, _ = model(tree)
    inp = site_inputs.read(tree)
    inp = {k: v for k, v in inp.items() if k not in ("tree", "commit")}
    h = hashlib.sha256(json.dumps(inp, sort_keys=True, default=str).encode())
    for rel in MODEL_FILES:
        with open(os.path.join(tree, rel), "rb") as f:
            h.update(rel.encode() + b"\0" + f.read())
    return h.hexdigest()[:16], site_inputs.commit_of(tree, inp["files"])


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
        weather[s] = {"year": site_weather.limits(tree)[s], "worst": [worst, months[worst]], "best": [best, months[best]]}
    r = inp["rover"]
    return {"version": inp["version"],
            "cell": {str(k): {f: v[f] for f in ("cycle_s", "one_bay_s", "failures_per_bay")} for k, v in inp["cell"].items()},
            "placing": {str(k): {f: v[f] for f in ("placed_s", "entry_s")} for k, v in inp["placing"].items()},
            "rover": {"speed_travel": r["speed_travel"], "accel_travel": r["accel_travel"],
                      "turning_radius": r["turning_radius"], "length": r["length"], "width": r["width"],
                      "bay_length": {str(k): v for k, v in r["bay_length"].items()}},
            "window_h": ops["hours_a_day"]["window_h"], "reset_min": ops["cell_reset_min"]["value"],
            "weather_lost": weather}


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
        man["outputs"][name] = {"file": fname, "command": CMD[name], "commit": commit, "fingerprint": fp,
                                "seconds": int(round(time.time() - t0))}
        save(mpath, man)        # after each output: a stopped run keeps what it finished
    if not names or "inputs" in names:
        with open(os.path.join(out, "inputs.json"), "w", newline="\n") as f:
            json.dump(inputs_snapshot(tree), f, indent=1, sort_keys=True)
            f.write("\n")
        man["outputs"]["inputs"] = {"file": "inputs.json", "command": "site_inputs.read and site_weather (A2)",
                                    "commit": commit, "fingerprint": fp, "seconds": 0}
    save(mpath, man)


def save(path, man):
    with open(path, "w", newline="\n") as f:
        json.dump(man, f, indent=1, sort_keys=True)
        f.write("\n")


# ---------------------------------------------------------------- reading the committed outputs

def load(tree):
    d = os.path.join(tree, OUT)
    got = {"manifest": json.load(open(os.path.join(d, "manifest.json"))),
           "inputs": json.load(open(os.path.join(d, "inputs.json")))}
    for name, fname, _ in SOURCES:
        got[name] = open(os.path.join(d, fname)).read()
    bp = os.path.join(tree, BENBAN)
    got["benban"] = json.load(open(bp)) if os.path.exists(bp) else None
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
    m = one(r"^uptime: the cell's ([\d.]+), derived .* each cleared in ([\d.]+) min .*each rover's ([\d.]+)", text, "uptime")
    g["uptime"], g["reset"], g["rover_uptime"] = m.group(1), float(m.group(2)), m.group(3)
    g["days"] = one(r"^days to build: the site ([\d.]+)", text, "days").group(1)
    m = one(r"^case: fleet (\d+), field speed ([\d.]+) m/s, uptime [\d.]+, ([\d.]+) h a day", text, "case")
    g["fleet"], g["speed"], g["hours"] = int(m.group(1)), m.group(2), m.group(3)
    g["version"] = one(r"^inputs at [^:]*: cell (v\d+)", text, "cell version").group(1)
    return g


def caption(got, name, what):
    o = got["manifest"]["outputs"][name]
    r = run_figures(got["run"])
    return ("`%s` at `%s` (%s; cell %s, fleet %d at %s m/s, %s h worked a day, the cell's reset %g min, its uptime "
            "%s):" % (o["command"], o["commit"], what, r["version"], r["fleet"], r["speed"], r["hours"], r["reset"], r["uptime"]))


def code(text):
    return ["```", text.rstrip("\n"), "```"]


# ---------------------------------------------------------------- the blocks

def block_inputs(got):
    i = got["inputs"]
    c, p, r = i["cell"], i["placing"], i["rover"]
    rows = [
        ("The cell's cycle a bay (seconds between bays back to back)", "`rover_cell/versions.json`: the newest `chosen` of direction "
         "`rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s`",
         "%.2f s (9), %.2f s (8)" % (c["9"]["cycle_s"], c["8"]["cycle_s"])),
        ("A rover's time in the cell (tube in to bay out)", "the same scores files: figure `one_bay_s`",
         "%.2f s (9), %.2f s (8)" % (c["9"]["one_bay_s"], c["8"]["one_bay_s"])),
        ("The cell's faults a bay", "the same: measure `failures_per_bay`",
         "%.4f (9), %.4f (8)" % (c["9"]["failures_per_bay"], c["8"]["failures_per_bay"])),
        ("Placing a bay, stopped in the aisle to release", "`field_placement/records/mix_sweep.txt`: each type's sweep median "
         "\"with the entry\"", "%.3f s (9), %.3f s (8)" % (p["9"]["placed_s"], p["8"]["placed_s"])),
        ("The rover's entry (and, mirrored, its exit)", "the same: \"entry driven\" median",
         "%.3f s (9), %.3f s (8)" % (p["9"]["entry_s"], p["8"]["entry_s"])),
        ("Field speed, acceleration", "`interfaces/rover_envelope.json` fields `speed_travel`, `accel_travel`",
         "%.1f m/s, %.1f m/s²" % (r["speed_travel"], r["accel_travel"])),
        ("Turning radius, body, bay lengths", "the same: `turning_radius`, `length`, `width`, `bays[].length`",
         "%g m; %.2f x %.2f m; %.3f / %.3f m" % (r["turning_radius"], r["length"], r["width"], r["bay_length"]["9"],
                                               r["bay_length"]["8"])),
    ]
    o = got["manifest"]["outputs"]["inputs"]
    out = ["| What | From | At `%s` (%s) |" % (o["commit"], i["version"]), "|---|---|---|"]
    out += ["| %s | %s | %s |" % row for row in rows]
    return out


def block_run(got):
    return [caption(got, "run", "the reference case: the window, the weather's year average, the derived uptime, "
                                "no work outside the window"), ""] + code(got["run"])


def block_move(got):
    lines = re.findall(r"^move (\w+)\s+([\d.]+) h .*: +(\d+) modules a day \(([+-][\d.]+) %\), (.*)$", got["move"], re.M)
    out = [caption(got, "move", "the derived move and its low and high cases, each step at its low or high time, "
                                "the move rule chosen again"), ""] + code(got["move"])
    rules = sorted({l[4] for l in lines})
    if rules == ["never moved"]:
        out += ["", "The best rule never moves the cell at %s, so neither the move's time (%s to %s h) nor the rule "
                "that keeps its steps inside the window moves the figure: **%s** in each case." % (
                    run_figures(got["run"])["version"], lines[1][1], lines[2][1], th(lines[0][2]))]
    return out


def block_sweep(got):
    r = run_figures(got["run"])
    return [caption(got, "sweep", "every case the reference's but the rule, the uptime, the fleet and the field speed; "
                                  "\"never\" and \"max200\" at uptime 1.0 only for the reference fleet and speed, "
                                  "\"max200\" with plain moves"),
            "",
            "The uptime column is the cell's: %s is the derived (a %g-min reset, the rovers at their own %s), 1.000 sets "
            "the cell and each rover to 1.0. Columns: modules the rovers set a day, MW a day, days for the site and for "
            "1 GW, working systems for 1 GW in 90 days, the cell's and the rovers' idle shares, the cell's waits for the "
            "fleet, its moves, its faults and deliveries (%% of the working time), the longest laden drive, and what "
            "limits the day:" % (r["uptime"], r["reset"], r["rover_uptime"]), ""] + code(got["sweep"])


def block_levers(got):
    t = got["levers"]
    ref = int(one(r"^reference: (\d+) modules a day", t, "levers' reference").group(1))
    rows = dict((k.strip(), (int(v), p)) for k, v, p in re.findall(r"^(\S.*?)\s+(\d+) \(([+-][\d.]+) %\)$", t, re.M))
    best = max(rows.items(), key=lambda kv: abs(float(kv[1][1])))
    out = [caption(got, "levers", "the inputs of the other programs, moved one at a time, the best move rule chosen "
                                  "again"), ""] + code(t)
    if "rover-cell: cycle a bay -10 %" in rows and "rover-cell: failures a bay -20 %" in rows:
        out += ["", "Against the reference's %s: the cell's cycle -10 %% gives %s (%s %%), its failures a bay -20 %% %s "
                "(%s %%); the largest move of all is \"%s\", %s (%s %%)." % (
                    th(ref), th(rows["rover-cell: cycle a bay -10 %"][0]), rows["rover-cell: cycle a bay -10 %"][1],
                    th(rows["rover-cell: failures a bay -20 %"][0]), rows["rover-cell: failures a bay -20 %"][1],
                    best[0], th(best[1][0]), best[1][1])]
    return out


LIMITS = {"stricter": ("10 m/s", "over 0.2 mm/h", "the hour and the next", "35 degC"),
          "proposed": ("12 m/s", "over 1 mm/h", "the hour and the next", "35 degC"),
          "looser": ("15 m/s", "none", "the hour only", "40 degC")}


def block_limits(got):
    w = got["inputs"]["weather_lost"]
    wh = got["inputs"]["window_h"]
    rows = {m.group(1): m for m in re.finditer(
        r"^weather (\w+)\s+([\d.]+) h a day \(([\d.]+) lost to the weather\): +(\d+) modules a day \(([+-][\d.]+) %\), "
        r"site ([\d.]+) days", got["weather"], re.M)}
    out = [caption(got, "weather", "each limit set's hours, table A2's year at the reference window; the best move rule "
                                   "chosen again; the change against the proposed limits"), "",
           "| Limit set | Gust at 10 m | Rain | Thunder | Heat | Hours lost a day of the %g h window (worst month / best) "
           "| Hours worked | Modules a day | Site, days |" % wh, "|---|---|---|---|---|---|---|---|---|"]
    for s in ("stricter", "proposed", "looser"):
        m, l = rows[s], w[s]
        cells = [s if s != "proposed" else "proposed (the reference)"] + list(LIMITS[s]) + [
            "%.2f (%.2f %s / %.2f %s)" % (l["year"], l["worst"][1], l["worst"][0], l["best"][1], l["best"][0]),
            m.group(2), th(m.group(4)) + ("" if s == "proposed" else " (%s %%)" % m.group(5)), m.group(6)]
        if s == "proposed":
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    return out


WINDOWS = {"reference": ("07:00-18:00 every day, public holidays off (the reference)", "Goulburn River's approvals (S20)"),
           "consent": ("Mon-Fri 07:00-18:00, Sat 08:00-13:00, public holidays off: the consent as written",
                       "Bomen SSD 8835 Sch 3 C10 (S19)"),
           "night": ("**If night work were approved:** 06:00-02:00 every day (the old 20 h window, ours; its move steps "
                     "in the stop)", "none in NSW (task 373)")}


def block_windows(got):
    out = [caption(got, "weather", "each working window of `reference_site.json` with its own hours from table A4, its "
                                   "clock and its move rule"), "",
           "| Window | Basis | Hours a week | Hours a calendar day | Lost to the weather | Hours worked a day | Modules "
           "the rovers set a day | Site, days |", "|---|---|---|---|---|---|---|---|"]
    for m in re.finditer(r"^window (\w+)\s+([\d.]+) h a day \(([\d.]+) h a week, ([\d.]+) h a calendar day, ([\d.]+) % lost "
                         r"to the weather\): +(\d+) modules a day \(([+-][\d.]+) %\), site ([\d.]+) days -- (.*)$",
                         got["weather"], re.M):
        name = m.group(1)
        label, basis = WINDOWS.get(name, (m.group(9), ""))
        cells = [label, basis, m.group(3), m.group(4), "%s %%" % m.group(5), m.group(2),
                 th(m.group(6)) + ("" if name == "reference" else " (%s %%)" % m.group(7)), m.group(8)]
        if name == "reference":
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    return out


def block_start(got):
    m = one(r"^start month \(proposed limits; (\d+) working hours, ([\d.]+) days at the year's ([\d.]+) h\): (.*)$",
            got["weather"], "start month")
    need, days, hours = m.group(1), float(m.group(2)), m.group(3)
    months = [(a, float(b)) for a, b in re.findall(r"(\w{3}) ([\d.]+)", m.group(4))]
    out = [caption(got, "weather", "days to build the site from the 1st of each month at the proposed limits, banking "
                                   "the reference case's %s working hours (%.1f days at %s h) as each start's weather and "
                                   "public holidays allow, from `weather/start_month.csv`" % (th(need), days, hours)), "",
           "| Start (1st of) | Days to build the site | Against the year average (%.1f) |" % days, "|---|---|---|"]
    for mo, d in months:
        out.append("| %s | %.1f | %+.1f (%+.0f %%) |" % (mo, d, d - days, 100 * (d - days) / days))
    lo, hi = min(months, key=lambda x: x[1]), max(months, key=lambda x: x[1])
    out += ["", "The quickest start is %s, %.1f days; the slowest %s, %.1f: the start month moves the build by %+.0f %% "
            "to %+.0f %% of the year average." % (lo[0], lo[1], hi[0], hi[1], 100 * (lo[1] - days) / days,
                                                  100 * (hi[1] - days) / days)]
    return out


RESETS = {1.0: "An attendant at the cell, few escalations", 2.0: "An attendant at the cell, 2 min",
          3.46: "Study 395's low: the technician at the cell, response and time away at their low",
          3.6: "Before task 375: an attendant, 20 % escalated, no try billed",
          4.08: "Reference: an attendant tries first, 26 % escalated to the technician based at the cell (2 + 0.26 x 8.0 min)",
          4.5: "Study 395's high: the technician at the cell, response and time away at their high",
          4.6: "Before task 400 (the former reference): the technician roaming the site (2 + 0.26 x 10 min)",
          5.0: "A person resets it (357's middle case, ours)", 10.0: "No attendant: a roaming technician"}


def block_reset(got):
    rows = []
    for m in re.finditer(r"^reset +([\d.]+) min \((.*?)\): the cell's uptime ([\d.]+), +(\d+) modules a day "
                         r"\(([+-][\d.]+) %\), site ([\d.]+) days", got["reset"], re.M):
        rows.append((float(m.group(1)), m.group(2), m.group(3), int(m.group(4)), m.group(6), m.group(5)))
    ref, nsens = rows[0], len(rows)
    for name in ("reset_2.0", "reset_5.0"):
        r = run_figures(got[name])
        rows.append((r["reset"], "", r["uptime"], r["modules"], r["days"], "%+.1f" % (100.0 * (r["modules"] - ref[3]) / ref[3])))
    out = ["`%s` (%s) and `%s` / `%s` at `%s`, the reference case otherwise (cell %s, fleet %d at %s m/s, %s h), "
           "the best move rule chosen again:" % (
               CMD["reset"], ", ".join("%g" % r[0] for r in rows[:nsens]), CMD["reset_2.0"], CMD["reset_5.0"].split()[-1],
               got["manifest"]["outputs"]["reset"]["commit"], run_figures(got["run"])["version"],
               run_figures(got["run"])["fleet"], run_figures(got["run"])["speed"], run_figures(got["run"])["hours"]), "",
           "| Who clears a stop | Reset | The cell's uptime | Modules the rovers set a day | Days for the site |",
           "|---|---|---|---|---|"]
    for mins, name, up, mod, days, pct in sorted(rows):
        cells = [RESETS.get(mins, name), ("%.1f min" if round(mins, 1) == mins else "%.2f min") % mins, up, th(mod) + ("" if mins == ref[0] else " (%s %%)" % pct), days]
        if mins == ref[0]:
            cells = ["**%s**" % c for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    below = [r for r in rows if r[0] < ref[0]]
    above = [r for r in rows if r[0] > ref[0]]
    if below and above:
        lo, hi = max(below), min(above)
        out += ["", "Each minute a stop takes costs about %s modules a day (%.0f %%) near the reference (%g to %g min)." % (
            th((lo[3] - hi[3]) / (hi[0] - lo[0])), 100.0 * (lo[3] - hi[3]) / (hi[0] - lo[0]) / ref[3], lo[0], hi[0])]
    return out


BENBAN_NAMES = {"daylight": "Daylight (the reference's hours)", "night": "**Night**", "06-02": "06:00-02:00"}


def block_benban(got):
    cs = got["benban"]
    by = {c["name"]: c for c in cs["cases"]}
    c0 = cs["cases"][0]
    out = ["`%s` at `%s` (cell %s, fleet %d, reset %g min), from `%s`:" % (
               cs.get("command", "python3 site/site_windows.py"), c0["commit"], c0["version"], c0["fleet"], c0["reset"],
               BENBAN.replace(os.sep, "/")), "",
           "| Case at Benban 16-2 | Window | Window h a day | Lost to the weather a day (heat / gust) | Hours worked a day "
           "| Modules a day | Days for the site |", "|---|---|---|---|---|---|---|"]
    for c in cs["cases"]:
        w = c["weather"]
        lost = sum(w["lost_h"].values())
        out.append("| %s | %s | %g | %.2f (%.2f / %.2f), %.1f %% | %.2f | **%s** | %.1f |" % (
            BENBAN_NAMES.get(c["name"], c["name"]), c["label"].split(" (")[0].split(": ", 1)[-1], w["open_h"], lost,
            w["lost_h"]["heat"], w["lost_h"]["gust"], 100 * w["lost_share"], c["hours"], th(c["modules_per_day"]), c["days"]))
    if "night" in by and "daylight" in by:
        n, d = by["night"], by["daylight"]
        dm = n["modules_per_day"] - d["modules_per_day"]
        out += ["", "Night against daylight at the same site: **%s%s modules a day (%+.0f %%)**, from %+.2f h worked a "
                "day." % ("+" if dm >= 0 else "-", th(abs(dm)), 100.0 * dm / d["modules_per_day"], n["hours"] - d["hours"])]
    return out


BLOCKS = (("inputs", block_inputs), ("weather limits", block_limits), ("weather windows", block_windows),
          ("start month", block_start), ("reset", block_reset), ("run", block_run), ("move", block_move),
          ("sweep", block_sweep), ("levers", block_levers), ("benban", block_benban))


def blocks(got):
    out = {}
    for name, f in BLOCKS:
        if name == "benban" and got["benban"] is None:
            continue
        out[name] = "\n".join([begin(name), ""] + f(got) + ["", end(name)])
    return out


def with_blocks(readme, bs):
    for name, text in bs.items():
        i, j = readme.find(begin(name)), readme.find(end(name))
        if i < 0 or j < i:
            raise ValueError("site_figures.py: site/README.md has no markers for %s" % name)
        readme = readme[:i] + text + readme[j + len(end(name)):]
    return readme


def stale_blocks(readme, bs):
    """The blocks the README does not show as the committed outputs give them."""
    return [name for name, text in bs.items() if readme.count(text) != 1]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", nargs="*", metavar="NAME", help="rerun these outputs (all when none is named)")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    if a.run is not None:
        bad = [n for n in a.run if n not in FILE and n != "inputs"]
        if bad:
            sys.exit("site_figures.py: no output %s (%s, inputs)" % (bad, ", ".join(FILE)))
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
        failed.append("site/README.md's block %s is not its committed output's (site_figures.py --write)" % name)
    fp, commit = fingerprint(tree)
    man = load(tree)["manifest"]["outputs"]
    for name in list(FILE) + ["inputs"]:
        o = man.get(name)
        if not o or o["fingerprint"] != fp:
            failed.append("docs/site-figures/%s was run at other inputs than the tree's (ran at %s; site_figures.py "
                          "--run %s)" % (FILE.get(name, "inputs.json"), o["commit"] if o else "never", name))
    for f in failed:
        print("site_figures.py: " + f)
    print("site_figures.py --check: %s" % ("ok" if not failed else "%d stale" % len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
