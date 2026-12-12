#!/usr/bin/env python3
"""How the rover cell's design improved by itself, each step with the inference dollars it took.

    python3 site/improvement/improvement.py           # writes README.md and improvement.svg beside it
    python3 site/improvement/improvement.py --check   # exit 1 when a committed output differs

Reads, at this checkout, only: rover_cell/versions.json (which versions were chosen; the file in the
working tree, which the publish job writes from rover_cell/versions/ before this runs), each chosen
version's scorecard as git holds it at each commit that changed it (the measure when it was
chosen and each later re-scoring), and org's ledger export site/ledger/runs.csv and turns.csv
(the dollars of every run and of the manager's turns). No figure is typed here: every number
written is read or computed from those files and from git's commit times. Needs the full git
history (not a shallow clone); standard library only. Output is deterministic.

Task 453: the page depends only on the versions and records it shows. It names the newest commit among
those (a step's, a re-scoring's, a candidate's registering commit), not the newest commit that touched the
registry or any card, so a commit that changes none of them leaves the page as it was.
`--inputs` prints the fingerprint of everything the page is computed from (the commits it reads, the
registry's entries it shows, the ledger, this code); the publish job reruns the page only when it moved.

The rules it applies (also written into README.md):
- A step is a chosen version's registering commit (the first commit holding its id in the
  registry), or a later commit that changed the P0 figure on its scorecard while it was chosen.
- A run led to a step when it delivered that commit, delivered the branch the commit message
  names, or the commit subject names its task or run number. A run joined to a candidate's
  commit led to a candidate. Every other rover-cell run led to no version and is counted in the
  period in which it ended.
- The manager's turns, summed by UTC day in the export, are split over the periods of that day
  in proportion to their hours (the last day ends at the newest run's end in the export).
- The measure is the one of its time: seconds a module of one bay type (cycle over three bays /
  modules in the bay) until task 197, seconds a module over the mix of 8 and 9 module bays from
  then, mass in transit under the seconds gate from the owner's change, counted for robotics only
  until task 329 and for the whole cell from then. A change of definition is a break, never a step.
"""

import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from xml.sax.saxutils import escape as xml_escape

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "tools",
        "evolution",
    ),
)
import gates as gate_rules  # noqa: E402  (task 453)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_MD = "site/improvement/README.md"
OUT_SVG = "site/improvement/improvement.svg"
COMMAND = "python3 site/improvement/improvement.py"
PROGRAM = "rover-cell"
REGISTRIES = (
    "rover_cell/versions.json",
    "versions/versions.json",
)  # after and before the move of 12-04
INPUTS = (
    "rover_cell/versions.json",
    "rover_cell/scores",
    "site/ledger/runs.csv",
    "site/ledger/turns.csv",
)
LEDGER = ("site/ledger/runs.csv", "site/ledger/turns.csv")
REPO = "org-004/solar-bay-assembly"
URL = "https://github.com/org-004/solar-bay-assembly/commit/"
# The changes of the measure's definition: the commit that made each, and what it changed. Their
# dates are the commits' own, except where the message states the day the owner changed it.
BREAKS = [
    {
        "commit": "9968ce4",
        "era": "mix",
        "what": "seconds a module over the mix of 8 and 9 module bays (task 197); before it, the cycle "
        "of one bay type over three bays, divided by its modules",
    },
    {
        "commit": "f9056df",
        "era": "mass",
        "day_from": r"P0 measure since (\d{4}-\d{2}-\d{2})",
        "what": "P0 becomes the mass in transit, under a gate on seconds a module (the owner); the hour "
        "is not in the tree, so the break is drawn at the start of the day",
    },
    {
        "commit": "f9056df",
        "era": "whole",
        "what": "mass counted for the whole cell from its rows (task 329); before it, robotics only",
    },
]
# Episode of a new bay type (the 8-module bay beside the 9): the paths its work changed.
BAY_TYPE_PATHS = (
    "*_m8.json",
    "rover_cell/bay_count",
    "bay_count",
    "tools/evolution/bay_types.py",
    "layout/scorecard_mix.cc",
    "layout/scorecard_mix.h",
)


class Error(Exception):
    pass


# Every commit the page reads a record or a time at (task 453: inputs_key, the page's fingerprint).
READ = set()


def inputs_key():
    """After everything(): a hash of the commits read; with the files the publish job hashes byte for byte
    (rover_cell/versions.json, the ledger, the code), everything the page is computed from."""
    full = git("rev-parse", *sorted(READ)).split() if READ else []
    return hashlib.sha256("\n".join(sorted(set(full))).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- git and files


def git(*args):
    try:
        return subprocess.run(
            ["git", "-C", ROOT] + list(args), capture_output=True, text=True, check=True
        ).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        raise Error("git %s failed: %s" % (" ".join(args), getattr(e, "stderr", e)))


def at(commit, path):
    """A file at a commit, or None where it did not exist."""
    try:
        return subprocess.run(
            ["git", "-C", ROOT, "show", "%s:%s" % (commit, path)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except subprocess.CalledProcessError:
        return None


def json_at(commit, path):
    text = at(commit, path)
    return None if text is None else json.loads(text)


def when(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(
        datetime.timezone.utc
    )


def commit_info(rev):
    READ.add(rev)
    h, t, s = git("log", "-1", "--abbrev=7", "--format=%H%x09%h%x09%cI", rev).strip().split("\t")
    body = git("log", "-1", "--format=%B", rev)
    return {"hash": h, "short": t, "time": when(s), "subject": body.split("\n")[0], "body": body}


def registry_at(commit):
    for path in REGISTRIES:
        data = json_at(commit, path)
        if data is not None:
            return data
    return None


# ---------------------------------------------------------------- the measure


def named(card, name):
    for block in (
        card.get("measures") or [],
        card.get("figures") or [],
        (card.get("mix") or {}).get("measures") or [],
    ):
        for m in block:
            if m.get("name") == name and m.get("value") is not None:
                return m["value"]
    return None


def figures_of(card, layout, rules=None):
    """Seconds a module (mix, or one bay type), mass in transit (whole cell or robotics) and gates."""
    f = {
        "s_mix": named(card, "s_per_module"),
        "cycle_s": named(card, "cycle_s"),
        "bay_modules": (layout or {}).get("bay_modules", 9),
        "whole": "cell_mass" in card,
    }
    f["s_one"] = None if f["cycle_s"] is None else f["cycle_s"] / f["bay_modules"]
    mass = named(card, "mass_in_transit_kg")
    f["mass_whole"] = mass if f["whole"] else None
    f["mass_robotics"] = named(card, "robotics_in_transit_kg") if f["whole"] else mass
    # Task 453: a ruled gate's limit and verdict from layout/gate_rules.json at the card's commit (a card written
    # before it holds them, and is read as it was written when that commit has no rules).
    gates = gate_rules.gates(card, rules or {})
    f["gates_pass"] = all(g.get("pass") for g in gates) if gates else None
    f["gate_s"] = next((g for g in gates if g.get("name") == "s_per_module"), None)
    return f


def registry_now():
    """The registry as the tree has it: the working tree's rover_cell/versions.json (on main the publish job
    writes it from rover_cell/versions/ first, task 452), else HEAD's."""
    path = os.path.join(ROOT, REGISTRIES[0])
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return registry_at("HEAD")


def card_at(commit, version_id, entry=None):
    """The figures of version_id's card at commit. entry: the version's registry entry now, used for its paths
    where the registry at commit does not have it yet (since task 452 a version lands as its own file and is
    numbered in rover_cell/versions.json by the publish job after its landing commit)."""
    READ.add(commit)
    reg = registry_at(commit)
    v = next((v for v in (reg or {}).get("versions", []) if v["id"] == version_id), None) or entry
    if v is None or not isinstance(v.get("scores"), str):
        return None
    card = json_at(commit, v["scores"])
    if card is None:
        return None
    layout = json_at(commit, v["layout"]["path"]) if v.get("layout") else None
    return figures_of(card, layout, gate_rules.rules_of(at(commit, gate_rules.RULES)))


# ---------------------------------------------------------------- the ledger


def read_ledger():
    runs = []
    with open(os.path.join(ROOT, LEDGER[0]), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["cost"] = float(r["cost_usd"] or 0)
            r["hrs"] = float(r["hours"] or 0)
            r["end"] = when(r["ended_utc"])
            r["start"] = when(r["dispatched_utc"]) if r["dispatched_utc"] else r["end"]
            r["num"] = int(re.match(r"(\d+)", r["run_id"]).group(1))
            r["delivered"] = [c.split("@") for c in r["commits"].split(";") if c]
            runs.append(r)
    turns = []
    with open(os.path.join(ROOT, LEDGER[1]), newline="", encoding="utf-8") as f:
        for t in csv.DictReader(f):
            turns.append(
                {"program": t["program"], "day": t["day_utc"], "cost": float(t["cost_usd"])}
            )
    return runs, turns


def joins(run, info):
    """Whether a run led to a commit: it delivered it, or the commit names its branch or number."""
    for repo, branch, head in run["delivered"]:
        if repo == REPO and len(head) >= 7 and info["hash"].startswith(head):
            return True
        if (
            repo == REPO
            and branch.startswith("org/")
            and re.search(r"Branch: %s\b" % re.escape(branch), info["body"])
        ):
            return True
    return bool(re.search(r"\((?:task|run)s? (?:[0-9, and]*\b)?%d\b" % run["num"], info["subject"]))


# ---------------------------------------------------------------- the steps


def era_of(t, breaks):
    era = "one"
    for b in breaks:
        if t >= b["time"]:
            era = b["era"]
    return era


def registering_commit(v):
    """The commit that registered v: its "commit" when it names one (a version numbered by the publish job,
    task 452: the commit that landed its file), else the first commit holding its id in the registry."""
    if re.fullmatch(r"[0-9a-f]{7,40}", v.get("commit") or ""):
        return v["commit"]
    out = git(
        "log", "--reverse", "--format=%H", "-S", '"id": "%s"' % v["id"], "--", *REGISTRIES
    ).split()
    if not out:
        raise Error("no commit adds %s to the registry" % v["id"])
    return out[0]


def steps_of(breaks):
    head = registry_now()
    if head is None:
        raise Error("no rover_cell/versions.json")
    adds = {}
    for v in head["versions"]:
        if v["direction"] != PROGRAM:
            continue
        adds[v["id"]] = commit_info(registering_commit(v))
    chosen = [
        v
        for v in head["versions"]
        if v["direction"] == PROGRAM and v["status"] in ("chosen", "superseded")
    ]
    candidates = [
        v for v in head["versions"] if v["direction"] == PROGRAM and v["status"] == "candidate"
    ]
    steps = []
    for i, v in enumerate(chosen):
        info = adds[v["id"]]
        f = card_at(info["hash"], v["id"], v)
        if f is None:
            raise Error("%s has no scorecard at %s" % (v["id"], info["short"]))
        steps.append({"version": v, "kind": "chosen", "commit": info, "fig": f})
        # Re-scorings while it was chosen: commits that changed its card's figure of the era.
        end = adds[chosen[i + 1]["id"]]["hash"] if i + 1 < len(chosen) else "HEAD"
        paths = sorted({v["scores"]} | {p for p in [card_path_at(info["hash"], v["id"])] if p})
        revs = git(
            "log", "--reverse", "--format=%H", "%s..%s" % (info["hash"], end), "--", *paths
        ).split()
        last = f
        for rev in revs:
            g = card_at(rev, v["id"], v)
            if g is None:
                continue
            ci = commit_info(rev)
            if (
                measure_key(era_of(ci["time"], breaks), g)
                != measure_key(era_of(ci["time"], breaks), last)
                or g["whole"] != last["whole"]
            ):
                steps.append({"version": v, "kind": "re-scored", "commit": ci, "fig": g})
                last = g
    steps.sort(key=lambda s: s["commit"]["time"])
    for s in steps:
        s["era"] = era_of(s["commit"]["time"], breaks)
    return steps, candidates, adds


def card_path_at(commit, version_id):
    reg = registry_at(commit)
    v = next((v for v in (reg or {}).get("versions", []) if v["id"] == version_id), None)
    return v.get("scores") if v else None


def measure_key(era, f):
    """The figure a step is judged on in its era, rounded as the card states it."""
    if era == "one":
        return None if f["s_one"] is None else round(f["s_one"], 2)
    if era == "mix":
        return None if f["s_mix"] is None else round(f["s_mix"], 2)
    m = f["mass_whole"] if f["whole"] else f["mass_robotics"]
    return None if m is None else round(m, 1)


def seconds_of(s):
    f = s["fig"]
    return (
        (f["s_mix"], "mix") if f["s_mix"] is not None and s["era"] != "one" else (f["s_one"], "one")
    )


# ---------------------------------------------------------------- dollars


def attribute(steps, candidates, adds, runs, turns, horizon):
    """Each step's period, its runs by what they led to, the manager's share, hours."""
    cand_infos = [(c["id"], adds[c["id"]]) for c in candidates]
    led = {}
    for r in runs:
        for k, s in enumerate(steps):
            if joins(r, s["commit"]):
                led[r["run_id"]] = ("step", k)
                break
        else:
            for cid, info in cand_infos:
                if joins(r, info):
                    led[r["run_id"]] = ("candidate", cid)
                    break
    periods = []
    bounds = [None] + [s["commit"]["time"] for s in steps] + [horizon]
    prog = [r for r in runs if r["program"] == PROGRAM]
    first = min(r["start"] for r in prog)
    for k in range(len(steps) + 1):
        lo, hi = bounds[k] or first, bounds[k + 1]
        p = {"lo": lo, "hi": hi, "to_step": [], "candidate": [], "none": [], "manager": 0.0}
        for r in runs:
            how = led.get(r["run_id"])
            if how and how[0] == "step":
                if how[1] == k:
                    p["to_step"].append(r)
                continue
            if r["program"] != PROGRAM:
                continue
            last = k == len(steps)
            inside = (bounds[k] is None or r["end"] > bounds[k]) and (last or r["end"] <= hi)
            if inside:
                (p["candidate"] if how else p["none"]).append(r)
        periods.append(p)
    for t in turns:
        if t["program"] != PROGRAM:
            continue
        d0 = datetime.datetime.fromisoformat(t["day"]).replace(tzinfo=datetime.timezone.utc)
        d1 = min(d0 + datetime.timedelta(days=1), horizon)
        span = (d1 - d0).total_seconds()
        for k, p in enumerate(periods):
            lo = d0 if k == 0 else max(d0, p["lo"])
            hi = d1 if k == len(periods) - 1 else min(d1, p["hi"])
            if hi > lo and span > 0:
                p["manager"] += t["cost"] * (hi - lo).total_seconds() / span
    cum = 0.0
    for p in periods:
        p["d_step"] = sum(r["cost"] for r in p["to_step"])
        p["d_cand"] = sum(r["cost"] for r in p["candidate"])
        p["d_none"] = sum(r["cost"] for r in p["none"])
        p["total"] = p["d_step"] + p["d_cand"] + p["d_none"] + p["manager"]
        p["eng_h"] = sum(r["hrs"] for r in p["to_step"] + p["candidate"] + p["none"])
        cum += p["total"]
        p["cum"] = cum
        p["wall_h"] = (p["hi"] - p["lo"]).total_seconds() / 3600
    return periods, led


# ---------------------------------------------------------------- formatting


def usd(x):
    return "$%s" % "{:,.2f}".format(x)


def usd0(x):
    return "$%s" % "{:,.0f}".format(x)


def day(t):
    return t.strftime("%Y-%m-%d %H:%M")


def runs_cell(rs):
    if not rs:
        return "none"
    return ", ".join(
        "%d %s (%s)" % (r["num"], usd(r["cost"]), r["outcome"])
        for r in sorted(rs, key=lambda r: r["run_id"])
    )


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + [
        "| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in rows
    ]


def secs_text(s):
    v, kind = seconds_of(s)
    if v is None:
        return "none"
    return "%.2f s (%s)" % (
        v,
        "mix" if kind == "mix" else "%d-module bay" % s["fig"]["bay_modules"],
    )


def mass_text(s):
    f = s["fig"]
    if s["era"] in ("one", "mix"):
        return "(not the measure)"
    parts = []
    if f["mass_whole"] is not None:
        parts.append("**%s kg** whole cell" % "{:,.1f}".format(f["mass_whole"]))
    if f["mass_robotics"] is not None:
        parts.append(
            "%s kg robotics%s"
            % ("{:,.1f}".format(f["mass_robotics"]), "" if f["whole"] else " only")
        )
    return "; ".join(parts) or "none"


def gate_text(s):
    g = s["fig"]["gate_s"]
    if s["era"] in ("one", "mix"):
        return (
            "all pass"
            if s["fig"]["gates_pass"]
            else ("fails a gate" if s["fig"]["gates_pass"] is False else "none")
        )
    v, _ = seconds_of(s)
    limit = g["limit"] if g else None
    if limit is None:
        return "all pass" if s["fig"]["gates_pass"] else "fails a gate"
    return "%.2f %s %.1f s: %s" % (
        v,
        "<" if v < limit else ">=",
        limit,
        "pass" if v < limit else "**fails**",
    )


def label(s):
    return s["version"]["id"] + ("" if s["kind"] == "chosen" else " re-scored")


# ---------------------------------------------------------------- the step sizes


def moves(steps):
    """Each step's move against the step before, in seconds a module (same definition: one bay
    type or the mix) and in kg in transit (both after the owner's change, counted by the same
    rule); None across a break."""
    out = []
    for k, s in enumerate(steps):
        m = {"s": None, "kg": None, "rule": None}
        prev = steps[k - 1] if k else None
        if prev is not None:
            a, ka = seconds_of(prev)
            b, kb = seconds_of(s)
            if ka == kb and a is not None and b is not None:
                m["s"] = b - a
            if prev["era"] in ("mass", "whole") and s["fig"]["whole"] == prev["fig"]["whole"]:
                key = "mass_whole" if s["fig"]["whole"] else "mass_robotics"
                if prev["fig"][key] is not None and s["fig"][key] is not None:
                    m["kg"] = s["fig"][key] - prev["fig"][key]
                    m["rule"] = "whole cell" if s["fig"]["whole"] else "robotics only"
        out.append(m)
    return out


def moved_text(k, s, m):
    if k == 0:
        return "first"
    parts = ["break (seconds)" if m["s"] is None else "%+.2f s" % m["s"]]
    if s["era"] in ("mass", "whole"):
        parts.append("break (kg)" if m["kg"] is None else "{:+,.1f} kg".format(m["kg"]))
    return "; ".join(parts)


# ---------------------------------------------------------------- the page


def provenance(src):
    return (
        "**Planned and simulated, not measured.** Every figure of the cell is a planner's or "
        "scorecard's figure from a simulation; every dollar is inference spend from org's ledger. "
        "Written by `%s` from the tree at commit [`%s`](%s%s) (the newest commit among the steps and "
        "candidates shown) and the ledger export of commit [`%s`](%s%s) (runs ended to %s UTC). "
        "No number is typed by hand; `%s --check` fails when this page or the figure differs from "
        "what the tree gives."
        % (
            COMMAND,
            src["tree"],
            URL,
            src["tree"],
            src["ledger"],
            URL,
            src["ledger"],
            day(src["horizon"]),
            COMMAND,
        )
    )


def page(steps, periods, breaks, runs, turns, led, src, candidates):
    mv = moves(steps)
    L = [
        "# How the design improves by itself: the rover cell, each step with what it cost",
        "",
        provenance(src),
        "",
        "![The rover cell's measure by step, and the dollars of each period](improvement.svg)",
        "",
        "A **step** is a chosen version, or a later re-scoring of the chosen version's card that moved its "
        "figure. The dollars of a step's row are those spent since the step before: the runs that led to "
        "it, runs that led to a candidate never chosen, runs of the program that led to no version (dead "
        "ends, research, tooling), and the program's manager turns.",
        "",
    ]
    rows = []
    for k, s in enumerate(steps):
        p = periods[k]
        moved = moved_text(k, s, mv[k])
        rows.append(
            [
                str(k + 1),
                day(s["commit"]["time"]),
                "[%s](%s%s) %s" % (label(s), URL, s["commit"]["short"], s["commit"]["short"]),
                s["version"]["title"] if s["kind"] == "chosen" else s["commit"]["subject"],
                secs_text(s),
                mass_text(s),
                gate_text(s),
                moved,
                runs_cell(p["to_step"]),
                usd(p["d_step"]),
                usd(p["d_cand"]),
                usd(p["d_none"]),
                usd(p["manager"]),
                usd(p["total"]),
                "%.1f h / %.1f h" % (p["wall_h"], p["eng_h"]),
                usd(p["cum"]),
            ]
        )
    p = periods[-1]
    rows.append(
        [
            "",
            "to %s" % day(p["hi"]),
            "since the newest step",
            "no new step yet",
            "",
            "",
            "",
            "",
            "",
            usd(0),
            usd(p["d_cand"]),
            usd(p["d_none"]),
            usd(p["manager"]),
            usd(p["total"]),
            "%.1f h / %.1f h" % (p["wall_h"], p["eng_h"]),
            usd(p["cum"]),
        ]
    )
    L += ["## Each step", ""]
    L += table(
        [
            "#",
            "Commit time (UTC)",
            "Step",
            "What changed",
            "Seconds a module",
            "Mass in transit",
            "Gates (of the card then)",
            "Moved",
            "Runs that led to it (run, $, outcome)",
            "$ led to it",
            "$ to candidates",
            "$ to no version",
            "$ manager",
            "$ period",
            "Hours: wall / engineer",
            "$ cumulative",
        ],
        rows,
    ) + [""]
    L += [
        "## Where the measure's definition changed",
        "",
        "Each is drawn as a break in the figure: the figures on either side are not compared and no step "
        "is counted across it.",
        "",
    ]
    for i, b in enumerate(breaks):
        L.append(
            "%d. %s, commit [`%s`](%s%s): %s."
            % (i + 1, day(b["time"]), b["commit"], URL, b["commit"], b["what"])
        )
    L += [""]
    L += ["## What led to no version, period by period", ""]
    rows = []
    for k, p in enumerate(periods):
        name = label(steps[k]) if k < len(steps) else "after %s" % label(steps[-1])
        rows.append([name, usd(p["d_none"]), runs_cell(p["none"]), runs_cell(p["candidate"])])
    L += table(
        [
            "Period up to",
            "$ to no version",
            "Runs that led to no version",
            "Runs that led to a candidate",
        ],
        rows,
    ) + [""]
    L += totals(steps, periods, runs, turns, mv)
    L += bay_type(runs, steps)
    L += placement(runs, turns)
    L += [
        "## How it is read",
        "",
        "- Steps: chosen and superseded versions of `rover_cell/versions.json` at HEAD; each one's first "
        "commit holding its id is its time. Its figures are its scorecard as git holds it at that commit; "
        "later commits that changed the figure of the era on its card while it was chosen are re-scorings.",
        "- Seconds a module before task 197 are the card's `cycle_s` (three bays back to back) over the "
        "modules of the layout's bay (`bay_modules`, 9 when the layout does not say).",
        "- A run led to a step when it delivered that commit, delivered the branch its message names, or "
        "the commit subject names its task or run number; all runs of that number count (a failed first "
        "run included). Runs joined to a candidate's commit led to a candidate. Other runs of the "
        "program are counted in the period they ended in.",
        "- Manager turns of the program are summed by UTC day in the export; each day is split over the "
        "periods it spans by hours, the last day ending at the newest run's end.",
        "- Runs before programs (empty program in the export) and other programs' runs are not in the "
        "rover cell's dollars; they are totalled below the table.",
        "",
    ]
    return "\n".join(L)


def totals(steps, periods, runs, turns, mv):
    prog = [r for r in runs if r["program"] == PROGRAM]
    in_steps = sum(p["total"] for p in periods)
    d_runs = sum(p["d_step"] + p["d_cand"] + p["d_none"] for p in periods)
    d_none = sum(p["d_none"] for p in periods)
    d_cand = sum(p["d_cand"] for p in periods)
    d_mgr = sum(p["manager"] for p in periods)
    other = sum(r["cost"] for p in periods for r in p["to_step"] if r["program"] != PROGRAM)
    first_to_newest = periods[len(steps) - 1]["cum"] - periods[0]["cum"]
    newest = steps[-1]
    last_chosen = [s for s in steps if s["kind"] == "chosen"][-1]
    L = ["## Totals", ""]
    rows = [
        ["Rover-cell runs and manager turns, all periods", usd(in_steps)],
        [
            "of which runs",
            "%s (%d runs of the program%s)"
            % (
                usd(d_runs),
                len(prog),
                ", and %s of other programs' runs that led to a step" % usd(other) if other else "",
            ),
        ],
        ["of which manager turns", usd(d_mgr)],
        [
            "Runs that led to no version",
            "%s, **%.1f %%** of all the rover cell's dollars"
            % (usd(d_none), 100 * d_none / in_steps),
        ],
        [
            "Runs that led to a candidate never chosen",
            "%s, %.1f %%" % (usd(d_cand), 100 * d_cand / in_steps),
        ],
        [
            "From the first chosen version (%s, %s) to the newest step (%s, %s)"
            % (
                steps[0]["version"]["id"],
                day(steps[0]["commit"]["time"]),
                label(newest),
                day(newest["commit"]["time"]),
            ),
            usd(first_to_newest),
        ],
        [
            "From the first chosen version to the newest chosen version (%s, %s)"
            % (last_chosen["version"]["id"], day(last_chosen["commit"]["time"])),
            usd(periods[steps.index(last_chosen)]["cum"] - periods[0]["cum"]),
        ],
        ["Up to the first chosen version", usd(periods[0]["cum"])],
    ]
    for key, unit in (("s", "s a module"), ("kg", "kg in transit")):
        ks = [k for k, m in enumerate(mv) if m[key] is not None]
        if ks:
            k = min(ks, key=lambda k: mv[k][key])
            rows.append(
                [
                    "Largest single step in %s" % unit,
                    "%s (%s): %s%s, for %s spent since the step before (%s of it on the runs that led to it)"
                    % (
                        label(steps[k]),
                        day(steps[k]["commit"]["time"]),
                        ("%+.2f s" % mv[k][key])
                        if key == "s"
                        else "{:+,.1f} kg".format(mv[k][key]),
                        "" if key == "s" else ", " + mv[k]["rule"],
                        usd(periods[k]["total"]),
                        usd(periods[k]["d_step"]),
                    ),
                ]
            )
    worse = [
        "%s (%s)"
        % (
            label(steps[k]),
            "; ".join(
                x
                for x in (
                    ("%+.2f s" % m["s"]) if (m["s"] or 0) > 0 else "",
                    "{:+,.1f} kg".format(m["kg"]) if (m["kg"] or 0) > 0 else "",
                )
                if x
            ),
        )
        for k, m in enumerate(mv)
        if (m["s"] or 0) > 0 or (m["kg"] or 0) > 0
    ]
    flat = [
        label(steps[k])
        for k, m in enumerate(mv)
        if k
        and m["s"] == 0
        and (m["kg"] == 0 or (m["kg"] is None and steps[k]["era"] in ("one", "mix")))
    ]
    rows.append(["Steps that made a figure worse", ", ".join(worse) or "none"])
    rows.append(["Steps that moved no figure", ", ".join(flat) or "none"])
    L += table(["What", "Dollars"], rows) + [""]
    before = [r for r in runs if not r["program"]]
    rows = [
        [
            "before programs (empty program)",
            str(len(before)),
            usd(sum(r["cost"] for r in before)),
            usd(sum(t["cost"] for t in turns if not t["program"])),
            "%s to %s"
            % (
                min(r["start"] for r in before).strftime("%Y-%m-%d"),
                max(r["end"] for r in before).strftime("%Y-%m-%d"),
            ),
        ]
    ]
    for prog_id in sorted({r["program"] for r in runs if r["program"]}):
        rs = [r for r in runs if r["program"] == prog_id]
        rows.append(
            [
                prog_id,
                str(len(rs)),
                usd(sum(r["cost"] for r in rs)),
                usd(sum(t["cost"] for t in turns if t["program"] == prog_id)),
                "%s to %s"
                % (
                    min(r["start"] for r in rs).strftime("%Y-%m-%d"),
                    max(r["end"] for r in rs).strftime("%Y-%m-%d"),
                ),
            ]
        )
    L += [
        "Every program in the export, for scale. Runs before programs predate the split into programs "
        "(some delivered to `org-004/solar-panel-pick-place`, the project's earlier repository); they are "
        "shown here as before programs and not attributed to the rover cell.",
        "",
    ]
    L += table(["Program", "Runs", "$ runs", "$ manager turns", "Runs from / to"], rows) + [""]
    return L


def bay_type(runs, steps):
    """The 8-module bay beside the 9: the runs that changed its paths up to the first chosen card
    with the mix of both types, and their dollars and hours."""
    start = next((s for s in steps if s["fig"]["s_mix"] is not None), None)
    if start is None:
        return [
            "## A new bay type",
            "",
            "No chosen card states both bay types; the record has no such episode.",
            "",
        ]
    revs = git(
        "log", "--reverse", "--format=%H", start["commit"]["hash"], "--", *BAY_TYPE_PATHS
    ).split()
    infos = [commit_info(r) for r in revs]
    rs = [r for r in runs if any(joins(r, i) for i in infos)]
    rs.sort(key=lambda r: r["start"])
    L = ["## What a new bay type cost: the 8-module bay beside the 9", ""]
    if not rs:
        return L + [
            "No run joins a commit that changed the bay-type paths; the record does not measure it.",
            "",
        ]
    wall = (start["commit"]["time"] - rs[0]["start"]).total_seconds() / 3600
    L += [
        "From the first run that changed a bay's module count to the first chosen card scoring both types "
        "(%s, %s, %.2f s a module over the mix, every gate %s): **%s** over %d runs, %.1f engineer-hours, "
        "%.1f hours of wall clock. Runs: %s. Counted: runs whose commits on `main` changed %s. Not counted: "
        "manager turns (the export sums them by day, not by task) and later work on the changeover between "
        "types. The record holds this one episode; a new tracker would be measured the same way if its "
        "work's paths were named."
        % (
            label(start),
            day(start["commit"]["time"]),
            start["fig"]["s_mix"],
            "passing" if start["fig"]["gates_pass"] else "not passing",
            usd(sum(r["cost"] for r in rs)),
            len(rs),
            sum(r["hrs"] for r in rs),
            wall,
            runs_cell(rs),
            ", ".join(BAY_TYPE_PATHS),
        ),
        "",
    ]
    return L


def placement(runs, turns):
    rs = [r for r in runs if r["program"] == "field-placement"]
    return [
        "## Field placement",
        "",
        "Not drawn: field placement keeps no dated record of versions. `field_placement/recording.json` "
        "holds one baseline and `field_placement/records/` the current sweeps; each earlier figure is only "
        "in a commit message. What would make it drawable: a registry like `rover_cell/versions.json` with, "
        "per chosen controller or machine, its id, commit, date and the measure (`placed_s` over the mix, "
        "`placed_ok`) as the sweep wrote it. Its spend so far: %s over %d runs and %s of manager turns."
        % (
            usd(sum(r["cost"] for r in rs)),
            len(rs),
            usd(sum(t["cost"] for t in turns if t["program"] == "field-placement")),
        ),
        "",
    ]


# ---------------------------------------------------------------- the figure


def svg(steps, periods, breaks, src):
    n = len(steps) + 1
    W, ml, mr = 1240, 70, 60
    pw = W - ml - mr
    col = pw / n
    X = lambda k: ml + col * (k + 0.5)
    top1, h1 = 92, 200  # seconds a module
    top2, h2 = top1 + h1 + 56, 150  # mass in transit
    top3, h3 = top2 + h2 + 64, 170  # dollars
    H = top3 + h3 + 170
    S = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'font-family="DejaVu Sans, Arial, sans-serif" font-size="10">' % (W, H, W, H),
        "<title>The rover cell's measure by chosen version, and the inference dollars of each step</title>",
        '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H),
        '<text x="%d" y="22" font-size="15" font-weight="bold" fill="#222">How the rover cell\'s design improved by '
        "itself: each step and the inference dollars it took</text>" % ml,
        '<text x="%d" y="40" font-size="11" fill="#a33">Planned and simulated, not measured. Drawn by %s from the tree at %s '
        "and the ledger export of %s (runs to %s UTC).</text>"
        % (ml, xml_escape(COMMAND), src["tree"], src["ledger"], day(src["horizon"])),
        '<text x="%d" y="56" font-size="10" fill="#555">A step is a chosen version or a re-scoring of the chosen card. '
        "Dashed red lines are changes of the measure's definition, not steps.</text>" % ml,
    ]

    def axis(top, h, lo, hi, ticks, unit, title, fmt):
        out = [
            '<text x="%d" y="%d" font-size="12" font-weight="bold" fill="#222">%s</text>'
            % (ml, top - 10, xml_escape(title))
        ]
        for i in range(ticks + 1):
            val = lo + (hi - lo) * i / ticks
            y = top + h * (1 - i / ticks)
            out.append(
                '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e3e6ea"/>' % (ml, y, W - mr, y)
            )
            out.append(
                '<text x="%d" y="%.1f" text-anchor="end" fill="#444">%s</text>'
                % (ml - 5, y + 3, fmt(val))
            )
        out.append(
            '<text transform="translate(14 %.1f) rotate(-90)" text-anchor="middle" fill="#444">%s</text>'
            % (top + h / 2, unit)
        )
        return out

    def scale(top, h, lo, hi):
        return lambda v: top + h * (1 - (v - lo) / (hi - lo))

    # Panel 1: seconds a module.
    secs = [(k, seconds_of(s)) for k, s in enumerate(steps)]
    smax = nice(max(v for _, (v, _) in secs if v is not None))
    Y1 = scale(top1, h1, 0, smax)
    S += axis(
        top1,
        h1,
        0,
        smax,
        5,
        "s a module",
        "Seconds a module (lower is better): P0 until the owner's change, then a gate",
        lambda v: "%g" % round(v, 3),
    )
    g = next((s["fig"]["gate_s"] for s in steps if s["fig"]["gate_s"]), None)
    kg0 = next((k for k, s in enumerate(steps) if s["era"] in ("mass", "whole")), None)
    if g and kg0 is not None:
        y = Y1(g["limit"])
        S.append(
            '<line x1="%.1f" y1="%.1f" x2="%d" y2="%.1f" stroke="#a33" stroke-dasharray="2,2"/>'
            % (X(kg0) - col / 2, y, W - mr, y)
        )
        S.append(
            '<text x="%.1f" y="%.1f" fill="#a33">gate: under %g s a module, from the owner\'s change</text>'
            % (X(kg0) - col / 2 + 4, y + 13, g["limit"])
        )
    for kind, colour, dash in (("one", "#7a8ea6", "4,3"), ("mix", "#1f5fa8", "")):
        pts = [(k, v) for k, (v, kd) in secs if v is not None and kd == kind]
        for seg in runs_of(pts, steps, kind):
            if len(seg) > 1:
                S.append(
                    '<polyline fill="none" stroke="%s" stroke-width="1.6" %s points="%s"/>'
                    % (
                        colour,
                        'stroke-dasharray="%s"' % dash if dash else "",
                        " ".join("%.1f,%.1f" % (X(k), Y1(v)) for k, v in seg),
                    )
                )
        for k, v in pts:
            gate_era = steps[k]["era"] in ("mass", "whole")
            fill = "#ffffff" if kind == "one" or gate_era else colour
            S.append(
                '<circle cx="%.1f" cy="%.1f" r="3.5" fill="%s" stroke="%s" stroke-width="1.5"/>'
                % (X(k), Y1(v), fill, colour)
            )
            S.append(
                '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="9" fill="#222">%.1f</text>'
                % (X(k), Y1(v) - 7, v)
            )
    # Panel 2: mass in transit, from the owner's change on.
    mass = [(k, s) for k, s in enumerate(steps) if s["era"] in ("mass", "whole")]
    vals = [
        v
        for _, s in mass
        for v in (s["fig"]["mass_whole"], s["fig"]["mass_robotics"])
        if v is not None
    ]
    mmax = nice(max(vals)) if vals else 1
    Y2 = scale(top2, h2, 0, mmax)
    S += axis(
        top2,
        h2,
        0,
        mmax,
        4,
        "kg",
        "Mass in transit: P0 from the owner's change of 2026-12-08; a gate since 2026-12-09 (10,700 kg a platform)",
        lambda v: "{:,.0f}".format(v),
    )
    for key, colour, name in (
        ("mass_robotics", "#7a8ea6", "robotics only (the count before task 329)"),
        ("mass_whole", "#1f5fa8", "whole cell (task 329 on)"),
    ):
        pts = [(k, s["fig"][key]) for k, s in mass if s["fig"][key] is not None]
        if len(pts) > 1:
            S.append(
                '<polyline fill="none" stroke="%s" stroke-width="1.6" points="%s"/>'
                % (colour, " ".join("%.1f,%.1f" % (X(k), Y2(v)) for k, v in pts))
            )
        for k, v in pts:
            S.append(
                '<circle cx="%.1f" cy="%.1f" r="3.5" fill="%s" stroke="%s"/>'
                % (X(k), Y2(v), colour, colour)
            )
            S.append(
                '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="9" fill="#222">%s</text>'
                % (X(k), Y2(v) - 7, "{:,.0f}".format(v))
            )
        if pts:
            row = 0 if key == "mass_whole" else 1
            S.append(
                '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1.6"/>'
                % (ml + 10, top2 + 14 + 14 * row, ml + 30, top2 + 14 + 14 * row, colour)
            )
            S.append(
                '<text x="%d" y="%.1f" fill="#444">%s</text>'
                % (ml + 36, top2 + 18 + 14 * row, name)
            )
    if not mass:
        S.append(
            '<text x="%d" y="%d" fill="#444">No step since the owner\'s change.</text>'
            % (ml + 10, top2 + h2 / 2)
        )
    # Panel 3: dollars of each period, stacked; cumulative written above.
    dmax = nice(max(p["total"] for p in periods))
    Y3 = scale(top3, h3, 0, dmax)
    S += axis(
        top3,
        h3,
        0,
        dmax,
        4,
        "US$ (inference)",
        "Inference dollars since the step before (bars) and in all (above each bar), rover-cell runs and manager turns",
        lambda v: "%g" % v,
    )
    parts = (
        ("d_step", "#1f5fa8", "runs that led to the step"),
        ("d_cand", "#8fb3dc", "runs that led to a candidate"),
        ("d_none", "#e08a2c", "runs that led to no version"),
        ("manager", "#b0b0b0", "manager turns"),
    )
    bw = col * 0.62
    for k, p in enumerate(periods):
        base = 0.0
        for key, colour, _ in parts:
            if p[key] > 0:
                S.append(
                    '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
                    % (X(k) - bw / 2, Y3(base + p[key]), bw, Y3(base) - Y3(base + p[key]), colour)
                )
            base += p[key]
        S.append(
            '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="8.5" fill="#222">%s</text>'
            % (X(k), Y3(base) - 4, usd0(p["cum"]))
        )
    # Column labels under the dollars, and the breaks over all panels.
    for k in range(n):
        name = label(steps[k]).replace(" re-scored", "*") if k < len(steps) else "since"
        when_ = (
            steps[k]["commit"]["time"].strftime("%m-%d %H:%M")
            if k < len(steps)
            else "to " + periods[-1]["hi"].strftime("%m-%d")
        )
        y = top3 + h3 + 14
        S.append(
            '<text x="%.1f" y="%d" text-anchor="middle" font-size="9.5" fill="#222">%s</text>'
            % (X(k), y, xml_escape(name))
        )
        S.append(
            '<text transform="translate(%.1f %d) rotate(-60)" text-anchor="end" font-size="8.5" fill="#555">%s</text>'
            % (X(k) + 3, y + 10, when_)
        )
    for i, b in enumerate(breaks):
        k = next((k for k, s in enumerate(steps) if s["commit"]["time"] >= b["time"]), len(steps))
        x = ml + col * k + (4 if i == 2 else 0)
        S.append(
            '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c0392b" stroke-dasharray="5,3" stroke-width="1.2"/>'
            % (x, top1 - 4, x, top3 + h3)
        )
        S.append(
            '<text x="%.1f" y="%d" font-size="10" font-weight="bold" fill="#c0392b" text-anchor="middle">%d</text>'
            % (x, top1 - 8, i + 1)
        )
    ly = top3 + h3 + 92
    for i, b in enumerate(breaks):
        S.append(
            '<text x="%d" y="%d" font-size="9.5" fill="#c0392b">%d. %s (%s): %s</text>'
            % (
                ml,
                ly + 13 * i,
                i + 1,
                b["time"].strftime("%Y-%m-%d %H:%M"),
                b["commit"],
                xml_escape(b["what"]),
            )
        )
    ly += 13 * len(breaks) + 6
    x = ml
    for key, colour, name in parts:
        S.append('<rect x="%d" y="%d" width="10" height="10" fill="%s"/>' % (x, ly - 9, colour))
        S.append('<text x="%d" y="%d" fill="#444">%s</text>' % (x + 14, ly, name))
        x += 14 + 6 * len(name) + 20
    S.append(
        '<circle cx="%d" cy="%d" r="3.5" fill="#fff" stroke="#7a8ea6" stroke-width="1.5"/>'
        % (x + 4, ly - 4)
    )
    S.append('<text x="%d" y="%d" fill="#444">one bay type (before 1)</text>' % (x + 12, ly))
    x += 150
    S.append(
        '<circle cx="%d" cy="%d" r="3.5" fill="#fff" stroke="#1f5fa8" stroke-width="1.5"/>'
        % (x + 4, ly - 4)
    )
    S.append(
        '<text x="%d" y="%d" fill="#444">mix, a gate only (after 2); * re-scored</text>'
        % (x + 12, ly)
    )
    S.append("</svg>")
    return "\n".join(S) + "\n"


def runs_of(pts, steps, kind):
    """Consecutive points of one definition, split where a break lies between them."""
    segs, cur = [], []
    for k, v in pts:
        if cur and k != cur[-1][0] + 1:
            segs.append(cur)
            cur = []
        cur.append((k, v))
    if cur:
        segs.append(cur)
    return segs


def nice(x):
    import math

    mag = 10 ** math.floor(math.log10(x))
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if x * 1.08 <= m * mag:
            return m * mag
    return 10 * mag


# ---------------------------------------------------------------- main


def everything():
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise Error(
            "a shallow clone: the steps are read from git's history (git fetch --unshallow)"
        )
    runs, turns = read_ledger()
    horizon = max(r["end"] for r in runs)
    breaks = []
    for b in BREAKS:
        info = commit_info(b["commit"])
        t = info["time"]
        if b.get("day_from"):
            m = re.search(b["day_from"], info["body"])
            if not m:
                raise Error("commit %s no longer states the day of the change" % b["commit"])
            t = datetime.datetime.fromisoformat(m.group(1)).replace(tzinfo=datetime.timezone.utc)
        breaks.append(dict(b, time=t))
    breaks.sort(key=lambda b: b["time"])
    steps, candidates, adds = steps_of(breaks)
    periods, led = attribute(steps, candidates, adds, runs, turns, horizon)
    shown = [s["commit"] for s in steps] + [adds[c["id"]] for c in candidates]
    src = {
        "tree": max(shown, key=lambda i: i["time"])["short"],
        "ledger": git("log", "-1", "--abbrev=7", "--format=%h", "--", *LEDGER).strip(),
        "horizon": horizon,
    }
    if git("status", "--porcelain", "--", *LEDGER).strip():
        src["ledger"] += "+uncommitted"
    return {
        OUT_MD: page(steps, periods, breaks, runs, turns, led, src, candidates),
        OUT_SVG: svg(steps, periods, breaks, src),
    }


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--check", action="store_true", help="exit 1 when a committed output differs")
    p.add_argument(
        "--inputs", action="store_true", help="print the fingerprint of the commits the page reads"
    )
    args = p.parse_args(argv)
    try:
        files = everything()
    except Error as e:
        print("improvement.py: %s" % e, file=sys.stderr)
        return 2
    if args.inputs:
        print(inputs_key())
        return 0
    bad = []
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        if args.check:
            try:
                with open(path, encoding="utf-8") as f:
                    same = f.read() == text
            except OSError:
                same = False
            if not same:
                bad.append(rel)
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote %s" % rel)
    if bad:
        print(
            "improvement.py: %s differ from what the tree gives; run %s"
            % (", ".join(bad), COMMAND),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
