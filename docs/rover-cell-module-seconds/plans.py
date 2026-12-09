#!/usr/bin/env python3
"""Task 402's plan extracts: `extract PLAN OUT.json.gz SEED` keeps of a full plan what the table
needs (events, steps, each arm's segments without paths) so that the committed outputs stay small;
the rest of this module reads them (cycle_s, the steady stop)."""
import gzip
import json
import sys

DROP = ("path", "path_speed", "built", "queries", "seed", "budget", "found", "reason", "from", "to")


def extract(src, out, seed):
    with open(src) as f:
        p = json.load(f)
    keep = {k: p[k] for k in ("layout", "layout_sha256", "complete", "bays", "bay_planned_s", "events", "steps")}
    keep["seed"] = int(seed)
    keep["figures_seed"] = p["figures"]["seed"]
    keep["arms"] = [{"name": a["name"], "segments": [{k: v for k, v in s.items() if k not in DROP}
                                                     for s in a["segments"]]} for a in p["arms"]]
    with gzip.open(out, "wt") as f:
        json.dump(keep, f, separators=(",", ":"))


def load(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def cycle_s(p):
    """(end of the last bay's bay_out - start of bay 0's tube_in) / bays (layout/scorecard.md)."""
    t0 = min(e["t0"] for e in p["events"] if e["kind"] == "tube_in" and e["bay"] == 0)
    t1 = max(e["t1"] for e in p["events"] if e["kind"] == "bay_out")
    return (t1 - t0) / p["bays"]


def steady_stop(p, bay=1, stop=4, arm="module_arm"):
    """docs/rover-cell-line-m/compare.py's rule: (stop s, busy, hold, idle) of `arm` between the
    transfers into stop `stop` and the next of bay `bay`; a wait right after a work holding a
    part is the hold."""
    tr = {e["to_stage"]: e["t0"] for e in p["events"] if e["bay"] == bay and e["kind"] == "transfer"}
    t0, t1 = tr[stop], tr[stop + 1]
    a = next(a for a in p["arms"] if a["name"] == arm)
    busy = hold = 0.0
    held = False
    for s in a["segments"]:
        lo, hi = max(s["t0"], t0), min(s["t1"], t1)
        if hi > lo:
            if s["kind"] == "wait":
                if held:
                    hold += hi - lo
            else:
                busy += hi - lo
        held = s["kind"] == "work" and s.get("held", "") != ""
    return t1 - t0, busy, hold, t1 - t0 - busy - hold


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "extract":
        extract(*sys.argv[2:])
        sys.exit(0)
    sys.stderr.write(__doc__ + "\n")
    sys.exit(2)
