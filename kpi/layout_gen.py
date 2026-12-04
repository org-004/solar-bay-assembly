#!/usr/bin/env python3
r"""layout_gen.py: layout-gen's P0 KPIs on benchmark /1 (constraint-set/1, the rover lane form), measured at a commit (kpi/README.md).

    python3 kpi/layout_gen.py [--kpi ID] [--sets public|anchors] TREE

TREE is a checkout of the commit to measure. The script runs TREE's own harness
(layout_gen/bench/harness.py) on the public sets of constraint-set/1 and on 10
held-out sets, with TREE's generator (layout_gen/rover/generate.py) and
the checker each set pins, then TREE's score.py on the CSV, and prints JSON
lines {"kpi", "series", "value", "note"}:

  public_valid     public sets valid, of 30
  public_par2_s    PAR-2 wall seconds over the public sets (an invalid set counts
                   twice the 1,200 s cap)
  held_out_valid   held-out sets valid, of 10

The held-out seed is the first 8 hex digits of TREE's HEAD as an integer: fixed
for a commit and unknown before it. The run directory and the CSV are kept under
$KPI_CACHE (default ~/.cache/kpi) by commit, so the three KPIs (org runs one
command per KPI) share one run of a few hours. TREE without the harness or the
generator prints nothing. The valid counts repeat for a commit; the PAR-2
seconds are wall time and move by a few seconds between runs.

--sets anchors runs the 6 anchors and no held-out sets (a quick trial; the
figures it prints are then not the KPIs and the notes say so).
"""

import argparse
import csv
import json
import os
import subprocess
import sys
import time

SERIES = "set1"
GENERATOR = "python3 layout_gen/rover/generate.py --set {set} --out {out}"
KPIS = ("public_valid", "public_par2_s", "held_out_valid")


def head_of(tree):
    return subprocess.run(["git", "-C", tree, "rev-parse", "HEAD"], check=True,
                          stdout=subprocess.PIPE, text=True).stdout.strip()


def seed_of(head):
    return int(head[:8], 16)


def scored(tree, csv_path):
    """{group: {"n", "valid", "par2_wall_s"}} by TREE's score.py, in a child
    process so that TREE's modules never mix with this script's."""
    code = ("import csv, json, sys\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "import score\n"
            "rows = list(csv.DictReader(open(sys.argv[2], encoding='utf-8', newline='')))\n"
            "out = {}\n"
            "for name, (n, f) in score.score(rows, 0).items():\n"
            "    out[name] = {'n': n, 'valid': round(f['success_rate'][0] * n),\n"
            "                 'par2_wall_s': f['par2_wall_s'][0]}\n"
            "print(json.dumps(out))\n")
    p = subprocess.run([sys.executable, "-I", "-c", code,
                        os.path.join(tree, "layout_gen", "bench"), csv_path],
                       check=True, stdout=subprocess.PIPE, text=True)
    return json.loads(p.stdout)


def run_bench(tree, run_dir, sets, seed):
    """The harness at TREE on the sets (and the held-out sets of seed), its
    progress to stderr; then score.py's table to stderr."""
    argv = [sys.executable, os.path.join(tree, "layout_gen", "bench", "harness.py"), "run",
            "--generator", GENERATOR, "--sets", sets, "--out", run_dir, "--repo", tree]
    if seed is not None:
        argv += ["--held-out-seed", str(seed)]
    t0 = time.monotonic()
    subprocess.run(argv, cwd=tree, check=True, stdout=sys.stderr, stdin=subprocess.DEVNULL)
    wall = time.monotonic() - t0
    csv_path = os.path.join(run_dir, "results.csv")
    subprocess.run([sys.executable, os.path.join(tree, "layout_gen", "bench", "score.py"),
                    csv_path, "--reps", "1000"], cwd=tree, check=True, stdout=sys.stderr)
    with open(os.path.join(run_dir, "kpi_done.json"), "w", encoding="utf-8") as f:
        json.dump({"harness_wall_s": round(wall, 1), "seed": seed, "sets": sets}, f)
        f.write("\n")
    print("layout_gen.py: harness and score in %.0f s" % wall, file=sys.stderr)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's line alone")
    ap.add_argument("--sets", choices=["public", "anchors"], default="public")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    need = ["layout_gen/bench/harness.py", "layout_gen/bench/score.py",
            "layout_gen/rover/generate.py"]
    if not all(os.path.isfile(os.path.join(tree, p)) for p in need):
        return 0
    head = head_of(tree)
    full = a.sets == "public"
    seed = seed_of(head) if full else None
    cache = os.environ.get("KPI_CACHE") or os.path.expanduser("~/.cache/kpi")
    run_dir = os.path.join(cache, "layout_gen", "%s-%s" % (head, a.sets))
    if not os.path.isfile(os.path.join(run_dir, "kpi_done.json")):
        if os.path.isdir(run_dir):
            subprocess.run(["rm", "-rf", run_dir], check=True)
        os.makedirs(run_dir)
        run_bench(tree, run_dir, a.sets, seed)
    groups = scored(tree, os.path.join(run_dir, "results.csv"))
    pub, ho = groups.get("public"), groups.get("held-out")
    tag = "" if full else "anchors only, not the KPI; "
    lines = []
    if pub:
        lines.append(("public_valid", pub["valid"],
                      "%s%d of %d public sets valid" % (tag, pub["valid"], pub["n"])))
        lines.append(("public_par2_s", round(pub["par2_wall_s"], 1),
                      "%sPAR-2 over %d public sets, cap 1,200 s" % (tag, pub["n"])))
    if ho:
        lines.append(("held_out_valid", ho["valid"],
                      "held-out seed %d (HEAD %s), %d of %d valid" % (seed, head[:8], ho["valid"],
                                                                      ho["n"])))
    for kpi, value, note in lines:
        if a.kpi in (None, kpi):
            print(json.dumps({"kpi": kpi, "series": SERIES, "value": value, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
