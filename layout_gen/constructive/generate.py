r"""generate.py: the constructive generator (run 103), one constraint set in, one layout out.

    python3 layout_gen/constructive/generate.py --set SET.json --out DIR [--no-check]

For the set, construct.py lists candidates: each template (a checked witness
cell under templates/), fastest bay time first, with the set's own figures
written in and adapted to what the set changes. Candidates that do not keep
every figure the set fixes (conform.py) are not checked. The others are pruned
with the checker's cheap kinds, then its pose kinds, and the first that passes
one full check and the set's own limits (mass, bay-time cap) is written:

  DIR/layout.json     the layout (named lg_constructive_<set id>)
  DIR/generator.json  {"generator", "dollars": 0, "checker_calls", "candidate", ...}

For a set it cannot answer it writes no layout.json and DIR/verdict.json:
  {"verdict": "infeasible", "rule": <name>, "why": ...}   a proven rule (construct.RULES)
  {"verdict": "open", "rows": [{kind, name, figure, limit, least_margin}, ...]}
     the failing rows of its best attempt (the furthest-checked candidate with
     the fewest failing rows; when no candidate conforms, the fields that differ,
     as rows of kind "conform").

The checker is check_layout built from a clean checkout of the set's pinned
commit, as the harness builds it (harness.CleanChecker, cache
~/.cache/layout_gen_bench). --no-check stops before the checker: the first
candidate that conforms is written (tests). Deterministic; no model calls.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))
sys.path.insert(0, HERE)

import conform  # noqa: E402
import construct  # noqa: E402

CHEAP = "load,allowed,transport,hold,ways,port"
POSE = "reach,clearance,time,approach"
BUDGET_S = 900.0   # no new full check after this many seconds (the harness's cap is 1,200)
MAX_ROWS = 25


def parse_rows(text):
    """The rows of check_layout's CSV printout (--checks)."""
    import csv
    rows = []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    for r in csv.DictReader(lines):
        if r.get("check") and r.get("result") in ("pass", "fail"):
            rows.append({"check": r["check"], "item": r["item"], "arm": r.get("arm", ""),
                         "tool": r.get("tool", ""), "figure": float(r["figure"] or 0),
                         "limit": float(r["limit"] or 0), "pass": r["result"] == "pass"})
    return rows


def as_verdict_rows(failing):
    out = []
    for r in failing[:MAX_ROWS]:
        name = r["item"] + ("" if not r.get("arm") else " (%s%s)" % (
            r["arm"], "" if not r.get("tool") else ", " + r["tool"]))
        out.append({"kind": r["check"], "name": name, "figure": round(r["figure"], 4),
                    "limit": round(r["limit"], 4),
                    "least_margin": round(r["figure"] - r["limit"], 4)})
    return out


class Checker:
    """check_layout at the set's pinned commit, counted."""

    def __init__(self, commit, cache):
        import harness
        self.argv, self.cwd, self.env = harness.CleanChecker(ROOT, cache).command(commit)
        self.calls = 0
        self.dir = tempfile.mkdtemp(prefix="lg_constructive_")

    def run(self, lay, checks):
        """(rows, report or None): checks a kind list, or everything when None."""
        self.calls += 1
        layouts = os.path.join(self.dir, "layouts")
        os.makedirs(layouts, exist_ok=True)
        with open(os.path.join(layouts, lay["name"] + ".json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(lay, indent=2) + "\n")
        env = dict(os.environ, **self.env, LAYOUT_DIR=layouts)
        argv = self.argv + [lay["name"]]
        report_path = os.path.join(self.dir, "report.json")
        argv += ["--checks", checks] if checks else ["--report-out", report_path]
        p = subprocess.run(argv, cwd=self.cwd, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, text=True)
        if checks:
            rows = parse_rows(p.stdout)
            if not rows:
                rows = [{"check": "checker", "item": "exit %d: %s" % (
                    p.returncode, (p.stderr.strip().splitlines() or [""])[-1]),
                    "figure": 0.0, "limit": 0.0, "pass": False}]
            return rows, None
        try:
            with open(report_path, encoding="utf-8") as f:
                report = json.load(f)["report"]
            os.remove(report_path)
        except (OSError, ValueError, KeyError):
            return [{"check": "checker", "item": "exit %d: %s" % (
                p.returncode, (p.stderr.strip().splitlines() or [""])[-1]),
                "figure": 0.0, "limit": 0.0, "pass": False}], None
        return report.get("rows", []), report


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=2) + "\n")


def generate(cs, out, no_check=False, cache=None, log=sys.stderr):
    """Writes layout.json or verdict.json, and generator.json, into out."""
    t0 = time.monotonic()
    os.makedirs(out, exist_ok=True)
    side = {"generator": "constructive", "dollars": 0.0, "checker_calls": 0}
    rule = construct.infeasible_rule(cs)
    if rule:
        write_json(os.path.join(out, "verdict.json"),
                   {"verdict": "infeasible", "rule": rule, "why": construct.RULES[rule]})
        write_json(os.path.join(out, "generator.json"), side)
        return "infeasible"
    cands = construct.candidates(cs)
    conforming = [(label, lay) for label, lay, diffs in cands if not diffs]
    tried = []
    best = None  # (stage, failing count, label, failing rows)
    if not conforming:
        label, _, diffs = min(cands, key=lambda c: len(c[2]))
        best = (0, len(diffs), label, [{"kind": "conform", "name": d, "figure": None,
                                       "limit": None, "least_margin": None} for d in diffs])
    checker = None
    if conforming and not no_check:
        checker = Checker(cs["checker"]["commit"], cache or os.path.expanduser(
            "~/.cache/layout_gen_bench"))
    for label, lay in conforming:
        if no_check:
            write_json(os.path.join(out, "layout.json"), lay)
            side["candidate"] = label
            write_json(os.path.join(out, "generator.json"), side)
            return "layout"
        if time.monotonic() - t0 > BUDGET_S:
            tried.append({"candidate": label, "stage": "skipped: budget"})
            continue
        stage_reached, failing, report = 0, [], None
        for stage, checks in ((1, CHEAP), (2, POSE), (3, None)):
            t = time.monotonic()
            rows, report = checker.run(lay, checks)
            failing = [r for r in rows if not r.get("pass")]
            stage_reached = stage
            print("generate.py: %s stage %d: %d rows, %d fail, %.1f s"
                  % (label, stage, len(rows), len(failing), time.monotonic() - t), file=log)
            if failing:
                break
        limits = conform.report_differences(cs, report) if report and not failing else []
        if report is not None and not failing and report.get("pass") and not limits:
            write_json(os.path.join(out, "layout.json"), lay)
            side.update({"checker_calls": checker.calls, "candidate": label,
                         "bay_time_s": report.get("bay_time_s"), "tried": tried})
            write_json(os.path.join(out, "generator.json"), side)
            return "layout"
        vrows = as_verdict_rows(failing) + [{"kind": "limit", "name": x, "figure": None,
                                              "limit": None, "least_margin": None}
                                             for x in limits]
        tried.append({"candidate": label, "stage": stage_reached, "failing": len(vrows)})
        key = (-stage_reached, len(vrows))
        if best is None or key < (-best[0], best[1]):
            best = (stage_reached, len(vrows), label, vrows)
    side["checker_calls"] = checker.calls if checker else 0
    side["tried"] = tried
    write_json(os.path.join(out, "generator.json"), side)
    write_json(os.path.join(out, "verdict.json"),
               {"verdict": "open", "candidate": best[2], "stage": best[0], "rows": best[3]})
    return "open"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-check", action="store_true",
                    help="write the first conforming candidate without the checker")
    ap.add_argument("--cache", default=None)
    a = ap.parse_args(argv)
    cs = construct.load_json(a.set)
    what = generate(cs, a.out, a.no_check, a.cache)
    print("generate.py: %s: %s" % (cs["id"], what), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
