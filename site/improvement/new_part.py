#!/usr/bin/env python3
"""What a new module or tracker would cost to bring to a passing design, estimated from analogous changes.

    python3 site/improvement/new_part.py           # writes new_part.md beside it
    python3 site/improvement/new_part.py --check   # exit 1 when the committed page differs

No new module or tracker has been brought in. The design has been re-derived after changes of what
the cell must handle; those are the analogues. Their classification is ours and committed in
analogues.csv (one row a fact: the change, the first run that responded, the commit where a passing
chosen version existed again, each run counted and why, runs left out and why, candidates dropped,
and how a new module or tracker maps to the analogues, each with its basis). This script reads it,
org's ledger export (site/ledger/runs.csv, turns.csv), and each passing version's scorecard as git
holds it (through improvement.py), checks the classification against them, and writes the page.
No figure is typed here. Standard library only; needs the full git history.
"""

import argparse
import csv
import datetime
import hashlib
import os
import sys

import improvement as imp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = imp.ROOT
CLASSES = "site/improvement/analogues.csv"
OUT_MD = "site/improvement/new_part.md"
COMMAND = "python3 site/improvement/new_part.py"
INPUTS = (
    imp.INPUTS
)  # the classification is named by its content's hash, so it may land with this page
# Programs whose runs design the machine: the "window" count takes every run of these. Platform
# (org's tooling) and site (which changes no machine) are left out.
MACHINE = ("rover-cell", "field-placement", "layout-gen")
PARTS = (
    ("module", "A new module of the same kind (framed, crystalline)"),
    ("tracker", "A new tracker (single-axis, torque tube on piles)"),
)
KINDS = ("change", "first", "passing", "run", "excluded", "dropped", "maps")


class Error(Exception):
    pass


def read_classes():
    with open(os.path.join(ROOT, CLASSES), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for i, r in enumerate(rows):
        if r["kind"] not in KINDS:
            raise Error(
                "%s row %d: kind %r is not one of %s"
                % (CLASSES, i + 2, r["kind"], ", ".join(KINDS))
            )
        if r["basis"] not in ("ours", "record"):
            raise Error("%s row %d: basis must be ours or record" % (CLASSES, i + 2))
        if not r["reason"].strip():
            raise Error("%s row %d: no reason" % (CLASSES, i + 2))
    return rows


def hours(a, b):
    return (b - a).total_seconds() / 3600


def merged(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def turns_over(turns, program, intervals, horizon):
    """A program's manager turns over the intervals, each UTC day's sum split by hours."""
    total = 0.0
    for t in turns:
        if t["program"] != program:
            continue
        d0 = datetime.datetime.fromisoformat(t["day"]).replace(tzinfo=datetime.timezone.utc)
        d1 = min(d0 + datetime.timedelta(days=1), horizon)
        span = (d1 - d0).total_seconds()
        for lo, hi in merged(intervals):
            a, b = max(lo, d0), min(hi, d1)
            if b > a and span > 0:
                total += t["cost"] * (b - a).total_seconds() / span
    return total


def analogue(name, rows, by_id, runs, turns, horizon):
    def one(kind):
        rs = [r for r in rows if r["kind"] == kind]
        if len(rs) != 1:
            raise Error("analogue %s needs one %s row, has %d" % (name, kind, len(rs)))
        return rs[0]

    change, first, passing = one("change"), one("first"), one("passing")
    a = {"name": name, "change": change, "change_info": imp.commit_info(change["ref"])}
    if first["ref"] not in by_id:
        raise Error("analogue %s: first run %s is not in the ledger" % (name, first["ref"]))
    a["first"] = by_id[first["ref"]]
    vid, _, rev = passing["ref"].partition("@")
    info = imp.commit_info(rev)
    fig = imp.card_at(info["hash"], vid)
    if fig is None:
        raise Error("analogue %s: %s has no scorecard at %s" % (name, vid, rev))
    if not fig["gates_pass"]:
        raise Error("analogue %s: %s's card at %s does not pass every gate" % (name, vid, rev))
    a.update(version=vid, passing=info, fig=fig, passing_row=passing)
    lo, hi = a["first"]["start"], info["time"]
    a["window"] = (lo, hi)
    counted = []
    for r in rows:
        if r["kind"] != "run":
            continue
        run = by_id.get(r["ref"])
        if run is None:
            raise Error("analogue %s: run %s is not in the ledger" % (name, r["ref"]))
        if not lo <= run["start"] < hi:
            raise Error(
                "analogue %s: run %s was not dispatched between its first run and %s"
                % (name, r["ref"], rev)
            )
        counted.append((run, r))
    if not counted:
        raise Error("analogue %s counts no run" % name)
    a["counted"] = counted
    wide = {r["run_id"]: r for r in runs if r["program"] in MACHINE and lo <= r["start"] < hi}
    wide.update({run["run_id"]: run for run, _ in counted})
    a["wide"] = sorted(wide.values(), key=lambda r: r["start"])
    a["excluded"] = []
    for r in rows:
        if r["kind"] == "excluded":
            if r["ref"] not in wide or r["ref"] in {run["run_id"] for run, _ in counted}:
                raise Error(
                    "analogue %s: excluded run %s is not an uncounted run of its window"
                    % (name, r["ref"])
                )
            a["excluded"].append(r)
    # Narrow: the counted runs, and each of their programs' manager turns over the window in the
    # share the counted runs hold of that program's runs started in the window.
    mgr = 0.0
    for prog in sorted({run["program"] for run, _ in counted}):
        mine = sum(run["cost"] for run, _ in counted if run["program"] == prog)
        alls = sum(r["cost"] for r in a["wide"] if r["program"] == prog)
        if alls > 0:
            mgr += turns_over(turns, prog, [(lo, hi)], horizon) * mine / alls
    a["narrow"] = {
        "runs": sum(run["cost"] for run, _ in counted),
        "manager": mgr,
        "eng_h": sum(run["hrs"] for run, _ in counted),
        "wall_h": hours(lo, hi),
    }
    a["narrow"]["usd"] = a["narrow"]["runs"] + mgr
    end = max([hi] + [r["end"] for r in a["wide"]])
    a["wide_end"] = end
    a["wide_count"] = summed([a], turns, horizon)
    return a


def summed(items, turns, horizon):
    """The window count of one or more analogues: each run once, manager turns over the union of
    the windows, wall hours summed (one analogue after the other)."""
    runs = {}
    for a in items:
        for r in a["wide"]:
            runs[r["run_id"]] = r
    spans = [a["window"] for a in items]
    mgr = sum(turns_over(turns, p, spans, horizon) for p in MACHINE)
    d_runs = sum(r["cost"] for r in runs.values())
    return {
        "runs": d_runs,
        "manager": mgr,
        "usd": d_runs + mgr,
        "n": len(runs),
        "eng_h": sum(r["hrs"] for r in runs.values()),
        "wall_h": sum(hours(a["window"][0], a["wide_end"]) for a in items),
    }


def estimate(part, maps, by_name, turns, horizon):
    items = [by_name[m["ref"]] for m in maps]
    big = max(items, key=lambda a: a["narrow"]["usd"])
    low = dict(big["narrow"], basis=big["name"])
    central = {
        k: sum(a["narrow"][k] for a in items) for k in ("usd", "runs", "manager", "eng_h", "wall_h")
    }
    central["basis"] = " + ".join(a["name"] for a in items)
    high = summed(items, turns, horizon)
    high["basis"] = " | ".join(a["name"] for a in items)
    return {"part": part, "items": items, "low": low, "central": central, "high": high}


# ---------------------------------------------------------------- the page


def runs_list(rs):
    return ", ".join(
        "%d" % r["num"]
        if not r["run_id"].endswith(("-r2", "-r3", "-r4", "-r5", "-r6"))
        else "%d (%s)" % (r["num"], r["run_id"].rsplit("-", 1)[1])
        for r in rs
    )


def provenance(src):
    return (
        "**Estimate from analogous changes, inference dollars only, not measured.** No new module or "
        "tracker has been brought in. Each figure is the inference spend, from org's ledger, of runs "
        "that re-derived the design after a change of what the cell must handle; which runs count, and "
        "how a new part maps to those changes, is ours (`%s`, sha256 `%s`). Written by `%s` from the tree "
        "at commit [`%s`](%s%s) (the newest commit whose records it reads) and the "
        "ledger export of commit [`%s`](%s%s) (runs ended to %s UTC). No number is typed "
        "by hand; `%s --check` fails when this page differs from what the tree gives."
        % (
            CLASSES,
            src["classes"],
            COMMAND,
            src["tree"],
            imp.URL,
            src["tree"],
            src["ledger"],
            imp.URL,
            src["ledger"],
            imp.day(src["horizon"]),
            COMMAND,
        )
    )


def fig3(x):
    return [imp.usd0(x["usd"]), "%.1f" % x["eng_h"], "%.1f" % x["wall_h"]]


def page(analogues, dropped, maps, ests, src):
    L = [
        "# What a new module or tracker would cost to bring to a passing design",
        "",
        provenance(src),
        "",
        "A **passing design** is a chosen version of the cell whose scorecard passes every gate. An "
        "**analogue** is a change of what the cell must handle after which the design was derived again, "
        "from the first run that responded to the commit where a passing chosen version existed again.",
        "",
        "## The estimate",
        "",
    ]
    rows = []
    for e in ests:
        rows.append(
            [dict(PARTS)[e["part"]], ", ".join(a["name"] for a in e["items"])]
            + ["%s / %s / %s" % tuple(imp.usd0(e[k]["usd"]) for k in ("low", "central", "high"))]
            + ["%.1f / %.1f / %.1f" % tuple(e[k]["eng_h"] for k in ("low", "central", "high"))]
            + ["%.1f / %.1f / %.1f" % tuple(e[k]["wall_h"] for k in ("low", "central", "high"))]
        )
    L += imp.table(
        [
            "New part",
            "Analogues it maps to",
            "Inference $ low / central / high",
            "Engineer-hours low / central / high",
            "Wall hours low / central / high",
        ],
        rows,
    ) + [""]
    L += [
        "- **Low**: the costliest single analogue the part maps to, counting its needed runs (the part's "
        "changes done in one pass cost at least that).",
        "- **Central**: the analogues the part maps to, one after the other, each counting its needed runs "
        "and their share of the manager's turns.",
        "- **High**: every run of the machine programs (%s) started in those analogues' windows, each run "
        "once, with all their manager turns over the windows; wall hours run until the last of those runs "
        "ended." % ", ".join(MACHINE),
        "",
    ]
    for e in ests:
        L += [
            "%s: low is %s; central %s; high %s, %d runs."
            % (
                dict(PARTS)[e["part"]],
                e["low"]["basis"],
                e["central"]["basis"],
                e["high"]["basis"],
                e["high"]["n"],
            )
        ]
    L += [
        "",
        "## Not counted",
        "",
        "- **The makers' approval**: the project's rail and blind rivets lie outside every tracker's UL 3703 "
        "listing and every module maker's mounting list; no source prices that approval, and a new module "
        "or tracker would need it again.",
        "- **A bench test**: none is within reach for months; every figure here is designed and simulated.",
        "- Hardware, tooling and the people who decide; the field placement's own re-derivation is only in "
        "the high (its runs started in a window are counted there).",
        "- Today's cell is a line of fixed stations (from v47); the rover and bay analogues re-derived the "
        "earlier rover cell. The rail analogue is the one on today's architecture.",
        "",
    ]
    L += ["## How a new part maps to the analogues", ""]
    rows = [[m["part"], m["ref"], m["basis"], m["reason"]] for m in maps]
    L += imp.table(["New part", "Analogue", "Basis", "Why"], rows) + [""]
    L += [
        "Basis: **record** where the link is in a commit or run of the record, **ours** where it is our "
        "judgement. The figures of each analogue are from the record (ledger and git); which runs count "
        "is ours.",
        "",
    ]
    L += ["## The analogues", ""]
    rows = []
    for a in analogues:
        n, w = a["narrow"], a["wide_count"]
        rows.append(
            [
                a["name"],
                "[`%s`](%s%s)" % (a["change_info"]["short"], imp.URL, a["change_info"]["short"]),
                "%s, %s" % (a["first"]["run_id"], imp.day(a["first"]["start"])),
                "%s [`%s`](%s%s), %s, every gate passing"
                % (
                    a["version"],
                    a["passing"]["short"],
                    imp.URL,
                    a["passing"]["short"],
                    imp.day(a["passing"]["time"]),
                ),
                runs_list([run for run, _ in a["counted"]]),
                "%s + %s = %s" % (imp.usd(n["runs"]), imp.usd(n["manager"]), imp.usd(n["usd"])),
                "%.1f / %.1f" % (n["eng_h"], n["wall_h"]),
                "%s (%d runs) + %s = %s"
                % (imp.usd(w["runs"]), w["n"], imp.usd(w["manager"]), imp.usd(w["usd"])),
                "%.1f / %.1f" % (w["eng_h"], w["wall_h"]),
            ]
        )
    L += imp.table(
        [
            "Analogue",
            "Change",
            "First run, dispatched (UTC)",
            "Passing again",
            "Runs counted",
            "$ counted runs + manager share",
            "Hours engineer / wall",
            "$ window: runs + manager",
            "Window hours engineer / wall",
        ],
        rows,
    ) + [""]
    for a in analogues:
        L += [
            "### %s" % a["name"],
            "",
            "**What changed** (%s): %s" % (a["change"]["basis"], a["change"]["reason"]),
            "",
            "**Passing again**: %s" % a["passing_row"]["reason"],
            "",
        ]
        rows = [
            [
                run["run_id"],
                run["program"],
                run["outcome"],
                imp.usd(run["cost"]),
                "%.2f" % run["hrs"],
                imp.day(run["start"]),
                r["reason"],
            ]
            for run, r in a["counted"]
        ]
        L += imp.table(
            ["Run counted", "Program", "Outcome", "$", "Hours", "Dispatched (UTC)", "Why (ours)"],
            rows,
        ) + [""]
        if a["excluded"]:
            L += (
                ["Left out of the count, in the window:", ""]
                + ["- %s: %s" % (r["ref"], r["reason"]) for r in a["excluded"]]
                + [""]
            )
        counted = {run["run_id"] for run, _ in a["counted"]}
        rest = sorted(
            (r for r in a["wide"] if r["run_id"] not in counted), key=lambda r: r["run_id"]
        )
        L += [
            "Every run of the window not counted (in the high only): %s."
            % (runs_list(rest) or "none"),
            "",
        ]
    L += ["## Candidates dropped", ""]
    L += imp.table(
        ["Candidate", "Evidence", "Why it is dropped (ours)"],
        [[d["analogue"], d["ref"], d["reason"]] for d in dropped],
    ) + [""]
    L += [
        "## How it is read",
        "",
        "- `%s`: one row a fact. `change`: the commit that set it; `first`: the first run that responded; "
        "`passing`: the version and commit where a chosen card passed every gate again (checked here against "
        "the card as git holds it); `run`: a run counted, which must have been dispatched in the window; "
        "`excluded`: a run of the window left out; `dropped`: a candidate not used; `maps`: what a new part "
        "would require." % CLASSES,
        "- Runs and their dollars, hours and outcomes are `site/ledger/runs.csv`; every run of a number "
        "counts (a failed first try included). Manager turns are `turns.csv`, summed by program and UTC day; "
        "a day is split by hours over a window. The counted share of a program's turns is its counted runs' "
        "dollars over all its runs started in the window.",
        "- Wall hours: from the first run's dispatch to the passing commit (window: to the end of the last "
        "run started in it). Engineer-hours: the runs' hours in the ledger.",
        "",
    ]
    return "\n".join(L)


def everything():
    if imp.git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise Error(
            "a shallow clone: the passing cards are read from git's history (git fetch --unshallow)"
        )
    rows = read_classes()
    runs, turns = imp.read_ledger()
    by_id = {r["run_id"]: r for r in runs}
    horizon = max(r["end"] for r in runs)
    names = []
    for r in rows:
        if (
            r["kind"] in ("change", "first", "passing", "run", "excluded")
            and r["analogue"] not in names
        ):
            names.append(r["analogue"])
    analogues = [
        analogue(n, [r for r in rows if r["analogue"] == n], by_id, runs, turns, horizon)
        for n in names
    ]
    if len(analogues) < 2:
        raise Error("fewer than two analogues are kept; the estimate is not written (task 384, R6)")
    by_name = {a["name"]: a for a in analogues}
    dropped = [r for r in rows if r["kind"] == "dropped"]
    maps = [dict(r, part=r["analogue"]) for r in rows if r["kind"] == "maps"]
    for m in maps:
        if m["ref"] not in by_name:
            raise Error("%s maps to %s, which is not a kept analogue" % (m["part"], m["ref"]))
    ests = []
    for part, _ in PARTS:
        mine = [m for m in maps if m["part"] == part]
        if not mine:
            raise Error("no maps row for %s" % part)
        ests.append(estimate(part, mine, by_name, turns, horizon))
    with open(os.path.join(ROOT, CLASSES), "rb") as f:
        classes = hashlib.sha256(f.read()).hexdigest()[:12]
    newest = max(
        imp.git("log", "--no-walk", "--format=%ct %h", "--abbrev=7", *sorted(imp.READ)).split("\n")[
            :-1
        ],
        key=lambda line: int(line.split()[0]),
    ).split()[1]
    src = {
        "classes": classes,
        "tree": newest,
        "ledger": imp.git("log", "-1", "--abbrev=7", "--format=%h", "--", *imp.LEDGER).strip(),
        "horizon": horizon,
    }
    if imp.git("status", "--porcelain", "--", *imp.LEDGER).strip():
        src["ledger"] += "+uncommitted"
    return {OUT_MD: page(analogues, dropped, maps, ests, src) + "\n"}


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--check", action="store_true", help="exit 1 when the committed page differs")
    p.add_argument(
        "--inputs", action="store_true", help="print the fingerprint of the commits the page reads"
    )
    args = p.parse_args(argv)
    try:
        files = everything()
    except (Error, imp.Error) as e:
        print("new_part.py: %s" % e, file=sys.stderr)
        return 2
    if args.inputs:
        print(imp.inputs_key())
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
            "new_part.py: %s differs from what the tree gives; run %s" % (", ".join(bad), COMMAND),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
