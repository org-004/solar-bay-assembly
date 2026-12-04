r"""harness.py: scores a layout generator on constraint sets (layout_gen/bench/README.md).

    python3 layout_gen/bench/harness.py run --generator 'CMD {set} {out}' \
        --sets public|anchors|drawn|none|SET.json ... [--held-out-seed N] --out RUN_DIR
    python3 layout_gen/bench/harness.py survey --out RUN_DIR      # R7: drawn sets
                                                                  # against the 7 layouts
    --bench 1 (either command): constraint-set/1, the lane-and-rover form (run
    133): the keywords name sets_1/, held-out sets come from draw_1.py, and the
    survey reads the rover layouts (survey_1.py adds the moves each set needs).

run, for each set: runs the generator once (its command with {set} the set's
file and {out} an empty directory for it), under a cap of 20 min wall; reads
{out}/layout.json and the sidecar {out}/generator.json ("dollars",
"checker_calls"); compares every field the set fixes with the layout
(conform.py); renames the layout bench_<set id> and writes it alone into a
fresh layouts directory; checks it with check_layout built from a clean
checkout (git archive) of the commit the set pins; then judges the set's own
limits on the report and writes one row to RUN_DIR/results.csv (COLUMNS).
The check is timed around the check_layout process itself.
"""

import argparse
import csv
import glob
import hashlib
import json
import os
import resource
import shlex
import shutil
import signal
import subprocess
import sys
import time

import conform
import conform_rover
import draw
import draw_1
import schema

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CAP_S = 1200.0
LAYOUT = "layout.json"
SIDECAR = "generator.json"
COLUMNS = ["set", "group", "tier", "generator_commit", "checker_commit", "checker_build",
           "wall_s", "cpu_s", "dollars", "checker_calls", "valid", "invalid_because",
           "failing_rows", "failing_row_names", "bay_time_s", "witness_ratio", "check_wall_s"]


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True).stdout.strip()


BENCHES = {0: draw, 1: draw_1}


def draw_for(cs_or_id):
    """draw (constraint-set/0) or draw_1 (/1), from a set or its id."""
    sid = cs_or_id["id"] if isinstance(cs_or_id, dict) else cs_or_id
    return draw_1 if sid.split("_")[0] in (draw_1.PREFIX, draw_1.HELD_OUT_PREFIX) else draw


def sha256_of(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------ checkers

class Checker:
    """check_layout of some build: check() returns (exit, stderr, seconds)."""

    def label(self, commit):
        raise NotImplementedError

    def command(self, commit):
        """(argv prefix, cwd, env additions) of check_layout for this commit."""
        raise NotImplementedError

    def check(self, commit, layout_dir, name, report_path):
        argv, cwd, env = self.command(commit)
        env = dict(os.environ, **env, LAYOUT_DIR=os.path.abspath(layout_dir))
        # The rover's envelope is the one of the checker's own commit
        # (interfaces/rover_envelope.json in its runfiles), never one the
        # environment points at (constraint-set/1, run 133).
        env.pop("ROVER_ENVELOPE", None)
        t0 = time.monotonic()
        p = subprocess.run(argv + [name, "--report-out", os.path.abspath(report_path)], cwd=cwd,
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return p.returncode, p.stderr, time.monotonic() - t0


def _runfiles_command(bazel_bin):
    main = os.path.join(bazel_bin, "check_layout.runfiles", "_main")
    ur10e = sorted(glob.glob(os.path.join(main, "..", "*menagerie_ur10e*", "ur10e.xml")))
    env = {"MODELS_DIR": "models", "VERSIONS_JSON": "versions/versions.json"}
    if ur10e:
        env["UR10E_XML"] = os.path.relpath(ur10e[0], main)
    return [os.path.join(main, "check_layout")], main, env


class CleanChecker(Checker):
    """check_layout built from a clean checkout of the set's commit: the
    commit's files by git archive into CACHE/checker-<sha>, built there with
    Bazel once, then reused. The generator's tree is never built."""

    def __init__(self, repo, cache, bazel="bazel"):
        self.repo, self.cache, self.bazel = repo, cache, bazel
        self.ready = {}

    def label(self, commit):
        return "clean"

    def _sha(self, commit):
        try:
            return _git(self.repo, "rev-parse", "--verify", commit + "^{commit}")
        except subprocess.CalledProcessError:
            _git(self.repo, "fetch", "--quiet", "origin", commit)
            return _git(self.repo, "rev-parse", "--verify", commit + "^{commit}")

    def command(self, commit):
        if commit not in self.ready:
            sha = self._sha(commit)
            tree = os.path.join(self.cache, "checker-" + sha)
            marker = os.path.join(tree, ".bench_built")
            if not os.path.exists(marker):
                if not os.path.isdir(os.path.join(tree, "src")):
                    shutil.rmtree(tree, ignore_errors=True)
                    os.makedirs(tree)
                    archive = subprocess.Popen(["git", "-C", self.repo, "archive", sha],
                                               stdout=subprocess.PIPE)
                    subprocess.run(["tar", "-x", "-C", tree], stdin=archive.stdout, check=True)
                    if archive.wait() != 0:
                        raise SystemExit("harness.py: git archive %s failed" % sha)
                print("harness.py: building check_layout at %s in %s" % (sha[:12], tree),
                      file=sys.stderr)
                t0 = time.monotonic()
                subprocess.run([self.bazel, "--max_idle_secs=120", "build", "--config=opt",
                                "--config=agent", "//:check_layout"], cwd=tree, check=True)
                with open(marker, "w", encoding="utf-8") as f:
                    f.write("%s built in %.1f s\n" % (sha, time.monotonic() - t0))
            self.ready[commit] = _runfiles_command(os.path.join(tree, "bazel-bin"))
        return self.ready[commit]


class TreeChecker(Checker):
    """The dead end's fallback: check_layout of the repository's own tree,
    whatever its commit; the CSV says so in checker_build."""

    def __init__(self, repo, bazel="bazel"):
        self.repo, self.bazel, self.cmd = repo, bazel, None

    def label(self, commit):
        return "tree:" + _git(self.repo, "rev-parse", "HEAD")

    def command(self, commit):
        if self.cmd is None:
            subprocess.run([self.bazel, "build", "--config=opt", "--config=agent",
                            "//:check_layout"], cwd=self.repo, check=True)
            self.cmd = _runfiles_command(os.path.join(self.repo, "bazel-bin"))
        return self.cmd


class CommandChecker(Checker):
    """A given program in check_layout's place (tests): LAYOUT_DIR, <name>, --report-out."""

    def __init__(self, argv, cwd=None):
        self.argv, self.cwd = list(argv), cwd

    def label(self, commit):
        return "command:" + os.path.basename(self.argv[-1])

    def command(self, commit):
        return self.argv, self.cwd, {}


# ------------------------------------------------------------------ one set

def run_generator(command, set_path, out_dir, cwd, cap_s):
    """Runs the generator once; returns (wall_s, cpu_s, timed_out, exit)."""
    os.makedirs(out_dir, exist_ok=True)
    argv = [t.replace("{set}", os.path.abspath(set_path)).replace("{out}", os.path.abspath(out_dir))
            for t in shlex.split(command)]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.monotonic()
    with open(os.path.join(out_dir, "..", "generator.log"), "w", encoding="utf-8") as log:
        p = subprocess.Popen(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True)
        timed_out = False
        try:
            p.wait(timeout=cap_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
    wall = time.monotonic() - t0
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
    return wall, cpu, timed_out, p.returncode


def _num(v, fmt):
    return "" if v is None else fmt % v


# Held-out ids of either benchmark: /0's ho_ (draw.py), /1's rh_ (draw_1.py, run 150).
HELD_OUT_PREFIXES = ("ho_", draw_1.HELD_OUT_PREFIX + "_")


def score_set(cs, set_path, generator, run_dir, checker, gen_commit, cwd, cap_s=CAP_S,
              witnesses=None):
    """Runs and judges one set; returns its CSV row as a dict."""
    sid = cs["id"]
    commit = cs["checker"]["commit"]
    work = os.path.join(run_dir, sid)
    shutil.rmtree(work, ignore_errors=True)
    out_dir = os.path.join(work, "gen")
    row = {c: "" for c in COLUMNS}
    row.update({"set": sid, "group": "held-out" if sid.startswith(HELD_OUT_PREFIXES) else "public",
                "tier": draw_for(sid).tier_of(sid), "generator_commit": gen_commit,
                "checker_commit": commit, "checker_build": checker.label(commit)})
    why = []
    wall, cpu, timed_out, code = run_generator(generator, set_path, out_dir, cwd, cap_s)
    row["wall_s"], row["cpu_s"] = "%.1f" % wall, "%.1f" % cpu
    if timed_out:
        why.append("timeout: the cap of %.0f s" % cap_s)
    sidecar = None
    try:
        with open(os.path.join(out_dir, SIDECAR), encoding="utf-8") as f:
            sidecar = json.load(f)
        row["dollars"] = "%.4f" % float(sidecar["dollars"])
        row["checker_calls"] = str(int(sidecar["checker_calls"]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        why.append("sidecar: %s %s" % (SIDECAR, type(e).__name__))
    layout = None
    if not timed_out:
        try:
            with open(os.path.join(out_dir, LAYOUT), encoding="utf-8") as f:
                layout = json.load(f)
        except (OSError, ValueError) as e:
            why.append("layout: none (generator exit %s, %s)" % (code, type(e).__name__))
    if layout is not None:
        why += conform_rover.module_for(cs).differences(cs, layout) + conform.tool_differences(layout)
    if layout is not None and not why:
        name = "bench_" + sid
        layout["name"] = name
        layout_dir = os.path.join(work, "check", "layouts")
        os.makedirs(layout_dir)
        path = os.path.join(layout_dir, name + ".json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(layout, indent=2) + "\n")
        report_path = os.path.join(work, "report.json")
        exit_code, err, secs = checker.check(commit, layout_dir, name, report_path)
        row["check_wall_s"] = "%.1f" % secs
        why += judge_report(cs, report_path, exit_code, err, name, sha256_of(path), row,
                            witnesses or {})
    row["valid"] = "0" if why else "1"
    row["invalid_because"] = " | ".join(why)
    return row


def judge_report(cs, report_path, exit_code, err, name, sha, row, witnesses):
    """Reads the checker's report into row; returns why it is not valid."""
    if exit_code != 0:
        last = err.strip().splitlines()[-1] if err.strip() else ""
        return ["checker: exit %d: %s" % (exit_code, last)]
    try:
        with open(report_path, encoding="utf-8") as f:
            file = json.load(f)
        report = file["report"]
    except (OSError, ValueError, KeyError) as e:
        return ["checker: no report (%s)" % type(e).__name__]
    why = []
    if file.get("layout") != name or file.get("layout_sha256") != sha:
        why.append("checker: the report is of %s %s, not of the renamed layout %s %s"
                   % (file.get("layout"), str(file.get("layout_sha256"))[:12], name, sha[:12]))
    if report.get("error"):
        why.append("checker: %s" % report["error"])
    failing = [r for r in report.get("rows", []) if not r.get("pass")]
    row["failing_rows"] = str(len(failing))
    row["failing_row_names"] = "; ".join("%s %s" % (r["check"], r["item"]) for r in failing[:10])
    if failing or not report.get("pass"):
        why.append("checker: %d rows fail" % len(failing))
    bay = report.get("bay_time_s")
    if isinstance(bay, (int, float)):
        row["bay_time_s"] = "%.1f" % bay
        w = witnesses.get(cs["id"], {}).get("bay_time_s")
        if w:
            row["witness_ratio"] = "%.4f" % (float(row["bay_time_s"]) / w)
    why += conform_rover.module_for(cs).report_differences(cs, report)
    return why


# ------------------------------------------------------------------ commands

def load_sets(names, held_out_seed, run_dir, bench=0):
    """(set, path) pairs: keywords public, anchors, drawn, none (no public
    set: the held-out sets alone, run 113), or set files; then the held-out
    sets of the seed, drawn into RUN_DIR/held_out_sets. The keywords and the
    held-out draw are of the benchmark `bench` (0 or 1)."""
    d_mod = BENCHES[bench]
    prefix = getattr(d_mod, "PREFIX", "cs")
    paths = []
    for n in names:
        if n == "none":
            continue
        if n in ("public", "anchors", "drawn"):
            every = sorted(glob.glob(os.path.join(d_mod.SETS_DIR, prefix + "_*.json")))
            k = len(d_mod.ANCHORS)
            paths += {"public": every, "anchors": every[:k], "drawn": every[k:]}[n]
        else:
            paths.append(n)
    if held_out_seed is not None:
        d = os.path.join(run_dir, "held_out_sets")
        d_mod.write(d_mod.held_out_sets(held_out_seed), d)
        paths += sorted(glob.glob(os.path.join(d, getattr(d_mod, "HELD_OUT_PREFIX", "ho") + "_*.json")))
    out, bad = [], []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            cs = json.load(f)
        problems = schema.validate(cs)
        bad += ["%s: %s" % (p, x) for x in problems]
        out.append((cs, p))
    if bad:
        raise SystemExit("harness.py: sets that do not match constraint-set/%d (or the schema they "
                         "name):\n%s" % (bench, "\n".join(bad)))
    return out


def load_witnesses():
    """The witnesses of both benchmarks by set id (their ids differ)."""
    out = {}
    for name in ("witnesses.json", "witnesses_1.json"):
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            out.update(json.load(f)["sets"])
    return out


def make_checker(a):
    if a.checker_command:
        return CommandChecker(shlex.split(a.checker_command))
    if a.checker_build == "tree":
        return TreeChecker(a.repo, a.bazel)
    return CleanChecker(a.repo, a.cache, a.bazel)


def generator_commit(repo):
    head = _git(repo, "rev-parse", "HEAD")
    dirty = _git(repo, "status", "--porcelain", "--untracked-files=no")
    return head + ("+dirty" if dirty else "")


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def cmd_run(a):
    os.makedirs(a.out, exist_ok=True)
    sets = load_sets(a.sets, a.held_out_seed, a.out, a.bench)
    checker = make_checker(a)
    gen_commit = a.generator_commit or generator_commit(a.repo)
    witnesses = load_witnesses()
    rows = []
    for cs, path in sets:
        row = score_set(cs, path, a.generator, a.out, checker, gen_commit, a.cwd or a.repo,
                        a.cap_s, witnesses)
        rows.append(row)
        write_rows(os.path.join(a.out, "results.csv"), rows)
        print("%s valid=%s wall=%ss check=%ss bay=%s %s" % (
            row["set"], row["valid"], row["wall_s"], row["check_wall_s"], row["bay_time_s"],
            row["invalid_because"][:200]), file=sys.stderr)
    print(os.path.join(a.out, "results.csv"))
    return 0


def cmd_survey(a):
    """R7: for each drawn set, which of the existing two-rack layouts conform,
    and of those, which pass the checker at the set's commit (renamed)."""
    os.makedirs(a.out, exist_ok=True)
    sets = load_sets(a.sets or ["drawn"], None, a.out, a.bench)
    checker = make_checker(a)
    form = "rover_cell_*.json" if a.bench == 1 else "two_flat_racks_*.json"
    names = sorted(os.path.basename(p)[:-5] for p in
                   glob.glob(os.path.join(a.repo, "layouts", form)))
    layouts = {n: draw.load_layout(a.repo, n) for n in names}
    reports = {}
    lines = ["set\ttier\tconforming\tvalid"]
    for cs, _ in sets:
        conforming = [n for n in names
                      if not conform_rover.module_for(cs).differences(cs, layouts[n])]
        valid = []
        for n in conforming:
            key = (n, cs["checker"]["commit"])
            if key not in reports:
                d = os.path.join(a.out, "survey", n)
                os.makedirs(os.path.join(d, "layouts"), exist_ok=True)
                lay = dict(layouts[n], name="bench_survey")
                path = os.path.join(d, "layouts", "bench_survey.json")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(json.dumps(lay, indent=2) + "\n")
                code, err, secs = checker.check(key[1], os.path.join(d, "layouts"), "bench_survey",
                                                os.path.join(d, "report.json"))
                print("survey: %s checked in %.1f s, exit %d" % (n, secs, code), file=sys.stderr)
                reports[key] = (code, err, os.path.join(d, "report.json"), sha256_of(path))
            code, err, rp, sha = reports[key]
            row = {}
            if not judge_report(cs, rp, code, err, "bench_survey", sha, row, {}):
                valid.append(n)
        lines.append("%s\t%s\t%s\t%s" % (cs["id"], draw_for(cs).tier_of(cs["id"]),
                                         ",".join(conforming) or "-", ",".join(valid) or "-"))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(a.out, "survey.tsv"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("run", "survey"):
        p = sub.add_parser(name)
        p.add_argument("--sets", nargs="+", default=None if name == "survey" else ["public"])
        p.add_argument("--out", required=True, help="run directory (outside the tree)")
        p.add_argument("--repo", default=ROOT, help="the repository whose commits the sets pin")
        p.add_argument("--cache", default=os.path.expanduser("~/.cache/layout_gen_bench"),
                       help="where clean checkouts of checker commits are built")
        p.add_argument("--bazel", default="bazel")
        p.add_argument("--bench", type=int, choices=sorted(BENCHES), default=0,
                       help="1: constraint-set/1 (sets_1/, draw_1.py, the rover layouts)")
        p.add_argument("--checker-build", choices=["clean", "tree"], default="clean",
                       help="tree: the dead end's fallback, the repository's own build")
        p.add_argument("--checker-command", default=None,
                       help="a program in check_layout's place (tests only)")
        if name == "run":
            p.add_argument("--generator", required=True,
                           help="command; {set} is replaced by the set's file, {out} by its directory")
            p.add_argument("--held-out-seed", type=int, default=None)
            p.add_argument("--generator-commit", default=None)
            p.add_argument("--cwd", default=None, help="the generator's directory (default --repo)")
            p.add_argument("--cap-s", type=float, default=CAP_S)
    a = ap.parse_args(argv)
    return cmd_run(a) if a.cmd == "run" else cmd_survey(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
