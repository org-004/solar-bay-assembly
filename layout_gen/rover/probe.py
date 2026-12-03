r"""probe.py: one variant of a rover template, built by generate.py's moves, checked.

    python3 layout_gen/rover/probe.py --set SET.json [--set-field PATH=JSON ...]
        [--force MOVE ...] [--template NAME] [--checks KINDS] [--keep DIR] [--name NAME]

Reads a constraint-set/1 set (a committed one, or one changed field by field
with --set-field, e.g. margins.joint_margin_deg=8), builds the layout
generate.py would write for it, with the moves named by --force allowed even
when they are not yet shown, and checks it with check_layout built from the
set's checker commit (the harness's clean build in ~/.cache/layout_gen_bench;
`harness.py run --bench 1` builds it). Prints the conformity differences, the
failing rows grouped by check, item and arm, the bay time and the wall time.
--checks screens with some kinds of rows; without it every row is checked.
This is the tool of run 137's probes (README.md, "Moves"), not part of the
generator.
"""

import argparse
import collections
import copy
import csv
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import conform  # noqa: E402
import conform_rover  # noqa: E402
import generate  # noqa: E402
import harness  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))


def set_field(cs, path, value):
    keys = path.split(".")
    d = cs
    for k in keys[:-1]:
        d = d[k]
    d[keys[-1]] = value


def check(layout, commit, checks=None, keep=None, name="probe"):
    """(report, wall_s, stderr) of check_layout on the layout, renamed `name`."""
    checker = harness.CleanChecker(ROOT, os.path.expanduser("~/.cache/layout_gen_bench"))
    argv, cwd, env = checker.command(commit)
    lay = copy.deepcopy(layout)
    lay["name"] = name
    d = keep or tempfile.mkdtemp(prefix="probe-")
    os.makedirs(os.path.join(d, "layouts"), exist_ok=True)
    with open(os.path.join(d, "layouts", name + ".json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(lay, indent=2) + "\n")
    report_path = os.path.join(d, "report.json")
    env = dict(os.environ, **env, LAYOUT_DIR=os.path.join(d, "layouts"))
    env.pop("ROVER_ENVELOPE", None)
    extra = ["--checks", checks] if checks else ["--report-out", report_path]
    t0 = time.monotonic()
    p = subprocess.run(argv + [name] + extra, cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wall = time.monotonic() - t0
    if checks:  # --report-out writes the whole report only: read the CSV rows
        rows = [r for r in csv.DictReader(line for line in p.stdout.splitlines()
                                          if line and not line.startswith("#"))]
        for r in rows:
            r["pass"] = r.get("result") == "pass"
        return {"rows": rows}, wall, p.stderr
    try:
        with open(report_path, encoding="utf-8") as f:
            report = json.load(f)["report"]
    except (OSError, ValueError, KeyError):
        report = {"rows": [], "error": "no report (exit %d)" % p.returncode}
    return report, wall, p.stderr


def summary(report, wall):
    rows = report.get("rows", [])
    failing = [r for r in rows if not r.get("pass")]
    out = ["rows %d, failing %d, bay time %s s, wall %.1f s%s"
           % (len(rows), len(failing), report.get("bay_time_s"), wall,
              ", error: %s" % report["error"] if report.get("error") else "")]
    groups = collections.OrderedDict()
    for r in failing:
        groups.setdefault((r["check"], r.get("arm", ""), r.get("tool", "")), []).append(r)
    for (chk, arm, tool), rs in groups.items():
        worst = rs[0]
        out.append("  %-10s %-12s %-16s %3d  e.g. %s: %s %s (limit %s) %s"
                   % (chk, arm, tool, len(rs), worst["item"], worst.get("figure"),
                      worst.get("unit", ""), worst.get("limit"), worst.get("detail", "")[:150]))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--set", required=True)
    ap.add_argument("--set-field", action="append", default=[])
    ap.add_argument("--force", nargs="*", default=[])
    ap.add_argument("--template", default=None)
    ap.add_argument("--checks", default=None)
    ap.add_argument("--keep", default=None)
    ap.add_argument("--name", default="probe")
    ap.add_argument("--write", default=None, help="write the layout here and do not check")
    ap.add_argument("--patch", action="append", default=[],
                    help="Python run on the built layout `lay` before the check (a variant)")
    a = ap.parse_args(argv)
    with open(a.set, encoding="utf-8") as f:
        cs = json.load(f)
    for s in a.set_field:
        path, value = s.split("=", 1)
        set_field(cs, path, json.loads(value))
    layout, template, used, missing = generate.build(
        cs, allowed=set(generate.SHOWN) | set(a.force), only=a.template)
    print("template %s, moves %s, missing %s" % (template, used, missing))
    if layout is None:
        return 1
    for code in a.patch:
        exec(code, {"lay": layout, "moves": generate.moves})  # noqa: S102 - a probe's variant
    diffs = conform_rover.differences(cs, layout) + conform.tool_differences(layout)
    for d in diffs:
        print("  differs: " + d)
    if a.write:
        with open(a.write, "w", encoding="utf-8") as f:
            f.write(json.dumps(layout, indent=2) + "\n")
        return 0
    report, wall, err = check(layout, cs["checker"]["commit"], a.checks, a.keep, a.name)
    print(summary(report, wall))
    if not report.get("rows") and err:
        print(err[-2000:])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
