r"""check.py: the time model and full checks of plannable draws (run 175, R3).

    python3 probes_175/check.py --csv probes_175/draws.csv --out probes_175/checks.csv \
        --full loose=3,nominal=6,tight=6 --pick-seed 175175

Rebuilds each draw's layout with generate.build (the layout generate.py writes)
and checks it with check_layout built from the set's checker commit (b9927f6,
the harness's clean build, as probe.check and generate.full_check do), one
call at a time:
  time  every plannable draw whose set caps the bay time: --checks time --steps,
        the `# bay time` line against the cap (the generator refuses a layout over it)
  full  a random sample of plannable draws per tier: every row (--report-out),
        as generate.full_check runs it, with the failing rows grouped by check and arm
Rows are appended to --out as they finish, so a stopped run keeps what it did.
"""

import argparse
import collections
import csv
import os
import random
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sample  # noqa: E402  (puts layout_gen/rover and bench on the path)
import draw_1  # noqa: E402
import generate  # noqa: E402
import harness  # noqa: E402
import probe  # noqa: E402

FIELDS = ["kind", "seed", "id", "tier", "cap_s", "moves", "rows", "failing", "failing_groups",
          "bay_time_s", "over_cap", "wall_s"]


def cs_of(seed, set_id):
    for cs in draw_1.held_out_sets(int(seed)):
        if cs["id"] == set_id:
            return cs
    raise SystemExit("no %s in seed %s" % (set_id, seed))


def time_model(layout, commit):
    checker = harness.CleanChecker(sample.ROOT, os.path.expanduser("~/.cache/layout_gen_bench"))
    argv, cwd, env = checker.command(commit)
    import json
    import tempfile
    d = tempfile.mkdtemp(prefix="time175-")
    os.makedirs(os.path.join(d, "layouts"))
    lay = dict(layout, name="generated")
    with open(os.path.join(d, "layouts", "generated.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(lay, indent=2) + "\n")
    env = dict(os.environ, **env, LAYOUT_DIR=os.path.join(d, "layouts"))
    env.pop("ROVER_ENVELOPE", None)
    t0 = time.monotonic()
    p = subprocess.run(argv + ["generated", "--checks", "time", "--steps"], cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wall = time.monotonic() - t0
    m = re.search(r"# bay time ([0-9.]+) s", p.stdout)
    rows = [line for line in p.stdout.splitlines() if line.startswith("time,")]
    return (float(m.group(1)) if m else None), wall, p


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--full", default="loose=3,nominal=6,tight=6")
    ap.add_argument("--pick-seed", type=int, default=175175)
    ap.add_argument("--skip-time", action="store_true")
    a = ap.parse_args(argv)
    with open(a.csv, encoding="utf-8") as f:
        draws = [r for r in csv.DictReader(f) if r["status"] in ("written", "check")]
    rng = random.Random(a.pick_seed)
    picks = []
    for part in a.full.split(","):
        tier, k = part.split("=")
        pool = [r for r in draws if r["tier"] == tier]
        picks += rng.sample(pool, int(k))
    # Interleave the tiers so that a run cut short is still spread across them.
    by = collections.defaultdict(list)
    for r in picks:
        by[r["tier"]].append(r)
    order = []
    while any(by.values()):
        for t in ("tight", "nominal", "loose"):
            if by[t]:
                order.append(by[t].pop(0))
    done = set()
    if os.path.exists(a.out):
        with open(a.out, encoding="utf-8") as f:
            done = {(r["kind"], r["seed"], r["id"]) for r in csv.DictReader(f)}
    new = not os.path.exists(a.out)
    out = open(a.out, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    if new:
        w.writeheader()

    jobs = [("full", r) for r in order]
    if not a.skip_time:
        jobs += [("time", r) for r in draws if r["cap_s"]]
    print("full checks: %s" % ", ".join("%s/%s" % (r["seed"], r["id"]) for r in order), flush=True)
    for kind, r in jobs:
        if (kind, r["seed"], r["id"]) in done:
            continue
        cs = cs_of(r["seed"], r["id"])
        lay, _, used, missing = generate.build(cs)
        assert lay is not None, (r["seed"], r["id"], missing)
        cap = cs["checker"]["bay_time_cap_s"]
        row = {"kind": kind, "seed": r["seed"], "id": r["id"], "tier": r["tier"], "cap_s": cap or "",
               "moves": " ; ".join(generate.combination(used))}
        if kind == "time":
            bay, wall, p = time_model(lay, cs["checker"]["commit"])
            row.update(bay_time_s=bay, over_cap=int(bay is None or bay > cap), wall_s="%.1f" % wall)
        else:
            report, wall, err = probe.check(lay, cs["checker"]["commit"], name="generated")
            rows = report.get("rows", [])
            failing = [x for x in rows if not x.get("pass")]
            groups = collections.Counter("%s %s" % (x["check"], x.get("arm", "")) for x in failing)
            bay = report.get("bay_time_s")
            row.update(rows=len(rows), failing=len(failing) if rows else "error",
                       failing_groups="; ".join("%s: %d" % kv for kv in groups.items())
                       or ("" if rows else (report.get("error") or err[-200:])),
                       bay_time_s=bay, over_cap=int(bool(cap) and (bay or 0) > cap),
                       wall_s="%.1f" % wall)
            if failing:
                ex = failing[:3]
                print("  e.g. " + " | ".join("%s %s %s: %s (limit %s)" % (
                    x["check"], x.get("arm", ""), x.get("item"), x.get("figure"), x.get("limit"))
                    for x in ex), flush=True)
        w.writerow(row)
        out.flush()
        print(row, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
