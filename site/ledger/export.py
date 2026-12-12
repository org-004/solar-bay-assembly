#!/usr/bin/env python3
"""Exports what each engineer run and each manager turn cost, from org's ledger, as CSV.

The ledger lives on the organization's own machine, not in this repository; engineers cannot
read it. Its manager runs this and commits the two files beside it, so that a figure of how
the design improves by itself (the figure by version, each step with its inference dollars)
can be drawn from the tree:

    python3 -I site/ledger/export.py <ledger dir> site/ledger

runs.csv:  one row per run that ended: its run and spec ids, program, title, outcome, when it
           was dispatched and ended (UTC), hours, the dollars it took and its forecast, and the
           commits it delivered (repo@branch@head, ';'-separated). A version in
           rover_cell/versions.json joins a run by the commit that added it or by its title.
turns.csv: the manager's turns summed by program and UTC day, in dollars.

Standard library only. Nothing but ids, titles, times, dollars and public commits is written.
"""

import csv
import datetime
import json
import os
import sys


def utc(ts):
    if not ts:
        return ""
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def runs(ledger):
    rows = []
    for run_id in sorted(os.listdir(os.path.join(ledger, "runs"))):
        base = os.path.join(ledger, "runs", run_id)
        run = load(os.path.join(base, "run.json")) or {}
        status = load(os.path.join(base, "mirror", "status.json")) or {}
        result = load(os.path.join(base, "mirror", "result.json")) or {}
        actuals = load(os.path.join(base, "mirror", "actuals.json")) or {}
        if not status.get("finished_at"):
            continue
        cost = (status.get("cost") or {}).get("usd")
        est = (actuals.get("after_planning") or {}).get("est_cost_usd")
        started = run.get("dispatched_at") or status.get("started_at")
        hours = (status["finished_at"] - started) / 3600 if started else None
        commits = ";".join(
            "%s@%s@%s" % (a.get("repo", ""), a.get("branch", ""), a.get("head", ""))
            for a in result.get("artifacts") or []
            if isinstance(a, dict) and a.get("head")
        )
        rows.append(
            {
                "run_id": run_id,
                "spec_id": run.get("spec_id") or status.get("spec_id") or "",
                "program": run.get("program") or "",
                "title": (run.get("title") or status.get("title") or "").replace("\n", " "),
                "outcome": result.get("status") or status.get("state") or "",
                "dispatched_utc": utc(started),
                "ended_utc": utc(status["finished_at"]),
                "hours": "" if hours is None else "%.2f" % hours,
                "cost_usd": "" if cost is None else "%.2f" % cost,
                "forecast_usd": "" if est is None else "%.2f" % est,
                "commits": commits,
            }
        )
    return rows


def turns(ledger):
    sums = {}
    with open(os.path.join(ledger, "manager.jsonl")) as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("kind") != "turn" or not e.get("cost_usd"):
                continue
            key = (e.get("program") or "", utc(e.get("at"))[:10])
            sums[key] = sums.get(key, 0.0) + e["cost_usd"]
    return [
        {"program": p, "day_utc": d, "cost_usd": "%.2f" % c} for (p, d), c in sorted(sums.items())
    ]


def write(path, rows, fields):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: export.py <ledger dir> <out dir>")
    ledger, out = sys.argv[1], sys.argv[2]
    r = runs(ledger)
    write(os.path.join(out, "runs.csv"), r, list(r[0].keys()) if r else ["run_id"])
    t = turns(ledger)
    write(os.path.join(out, "turns.csv"), t, ["program", "day_utc", "cost_usd"])
    print(
        "export: %d runs, $%.2f; %d turn-days, $%.2f"
        % (
            len(r),
            sum(float(x["cost_usd"] or 0) for x in r),
            len(t),
            sum(float(x["cost_usd"]) for x in t),
        )
    )


if __name__ == "__main__":
    main()
