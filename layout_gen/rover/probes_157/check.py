r"""check.py: check one of run 157's layouts with check_layout of b9927f6, every row.

    python3 layout_gen/rover/probes_157/check.py NAME      # e.g. r157_lane_4_3

Builds the pinned checker once as harness.py's clean build does (git archive of
b9927f6 into ~/.cache/layout_gen_bench/checker-<sha>), but with the target of
that commit's tree, //:check_layout (main's harness asks for //layout:check_layout,
which b9927f6 does not have), then runs it on layouts/NAME.json and prints the
failing rows, the row count and the bay time. Exit 0 when every row passes.
"""
import csv
import glob
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SHA = "b9927f6ee98422618abbc12850d6de008ed41cf4"
TREE = os.path.join(os.path.expanduser("~/.cache/layout_gen_bench"), "checker-" + SHA)


def build():
    if os.path.exists(os.path.join(TREE, ".bench_built")):
        return
    if not os.path.isdir(os.path.join(TREE, "src")):
        os.makedirs(TREE, exist_ok=True)
        subprocess.run(["git", "-C", ROOT, "fetch", "--quiet", "origin", SHA], check=False)
        arc = subprocess.Popen(["git", "-C", ROOT, "archive", SHA], stdout=subprocess.PIPE)
        subprocess.run(["tar", "-x", "-C", TREE], stdin=arc.stdout, check=True)
        if arc.wait() != 0:
            sys.exit("check.py: git archive failed")
    subprocess.run(["bazel", "--max_idle_secs=120", "build", "--config=opt", "--config=agent",
                    "//:check_layout"], cwd=TREE, check=True)
    with open(os.path.join(TREE, ".bench_built"), "w", encoding="utf-8") as f:
        f.write("%s //:check_layout (run 157 check.py)\n" % SHA)


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    build()
    main_dir = os.path.join(TREE, "bazel-bin", "check_layout.runfiles", "_main")
    env = dict(os.environ, LAYOUT_DIR=os.path.join(HERE, "layouts"), MODELS_DIR="models")
    env.pop("ROVER_ENVELOPE", None)
    ur10e = sorted(glob.glob(os.path.join(main_dir, "..", "*menagerie_ur10e*", "ur10e.xml")))
    if ur10e:
        env["UR10E_XML"] = os.path.relpath(ur10e[0], main_dir)
    t0 = time.monotonic()
    p = subprocess.run([os.path.join(main_dir, "check_layout"), argv[0]], cwd=main_dir, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wall = time.monotonic() - t0
    lines = p.stdout.splitlines()
    rows = list(csv.DictReader(x for x in lines if x and not x.startswith("#")))
    bad = [r for r in rows if r.get("result") != "pass"]
    for r in bad:
        print("FAIL %s | %s | %s | %s" % (r["check"], r["item"], r["figure"], r["detail"][:160]))
    for x in lines:
        if x.startswith("# bay time") or x.startswith("# margins"):
            print(x)
    print("%s: %d rows, %d failing, exit %d, wall %.1f s" % (argv[0], len(rows), len(bad),
                                                            p.returncode, wall))
    if not rows:
        print(p.stderr[-2000:])
    return p.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
