#!/usr/bin/env python3
"""clang-tidy over the translation units a change reaches; fails on any finding.

    python3 tools/tidy.py [--base REV] [--all] [--jobs N] [--config NAME]... [--no-cache]
                          [FILE.cc ...]

The units are this repository's own .cc files (git ls-files) that Bazel
compiles. Which of them are read:
  default    those a change against REV (default origin/main) reaches: each .cc
             changed since the merge base of HEAD and REV (committed, staged,
             unstaged or untracked), and each .cc that includes a changed or
             deleted header, directly or through the repository's own headers.
             A change to .clang-tidy reaches every unit.
  --all      every unit (about 20 minutes on 3 cores).
  FILE.cc    the files given.

The compile database comes from `bazel aquery --config=opt` (plus any
--config NAME) into a temporary directory, so .bazelrc's flags are in it.
Before reading, the headers the units need (outside libraries, generated
headers) are made with `bazel build --output_groups=compilation_prerequisites_INTERNAL_`.
Findings are kept for the repository's own files only; the checks are those
of .clang-tidy, except that the per-change modes (default and FILE.cc) leave
out clang-analyzer-* on test units; --all, and a change to .clang-tidy
(which reaches every unit), keep every check on every unit.
  A test unit is a .cc that Bazel compiles only for cc_test targets (the same
  set as the *_test.cc names that Bazel compiles).
  Why: run 269 measured clang-tidy on a 79-unit change at 1,647.6 CPU-s, 62%
  of it clang-analyzer, and the 34 test units' analyzer work alone 49% (800.1
  CPU-s); no cut that keeps every finding reached 0.75x of the time. The weekly
  --all pass still runs the analyzer on test code, so a finding there fails
  within a week. To undo: set ANALYZER_OFF_ON_TESTS = False below (or revert
  the commit that added it); .clang-tidy's header comment says the same.
Results are cached per unit under ${XDG_CACHE_HOME:-~/.cache}/sba-tidy, off
with --no-cache. A cached result is reused only when its key is the same: the
clang-tidy version, .clang-tidy, the header filter, the check set chosen for
the unit, its compile command and the content of every file the preprocessor
reads for it (its include closure, system headers too). Findings are cached
and printed again, so they still fail the run; a unit that does not parse or
whose clang-tidy crashes is never cached. The cache is pruned at the end of a
run: entries unused for 30 days go, then the oldest until at most 2,000
entries and 64 MiB remain. Exit status 0 when nothing was found, 1 on any finding or a
unit that does not parse, 2 on bad usage. When the change cannot be computed
(a shallow clone, REV missing) it exits 1 and says to use --all.
Environment: CLANG_TIDY (default clang-tidy-18), BAZEL (default bazel).
"""

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

ANALYZER_OFF_ON_TESTS = True  # see the docstring; False undoes it
ANALYZER = "-clang-analyzer-*"
CACHE_MAX_ENTRIES, CACHE_MAX_BYTES, CACHE_MAX_AGE = 2000, 64 << 20, 30 * 86400

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCLUDE = re.compile(r'^\s*#\s*include\s*"([^"]+)"', re.M)
DIAG = re.compile(r"^(.+?):(\d+):(\d+): (warning|error): (.*)$")


def git(*args):
    p = subprocess.run(
        ["git"] + list(args), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if p.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def repo_files():
    """Tracked and untracked (not ignored) files that exist."""
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return sorted(set(f for f in out.split("\0") if f and os.path.isfile(os.path.join(ROOT, f))))


def changed_files(base):
    """{path: deleted?} of the change against base."""
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise RuntimeError("this clone is shallow")
    merge_base = git("merge-base", "HEAD", base).strip()
    out = git("diff", "--name-status", "--no-renames", "-z", merge_base).split("\0")
    files = {path: st.startswith("D") for st, path in zip(out[0::2], out[1::2]) if path}
    for f in git("ls-files", "-z", "--others", "--exclude-standard").split("\0"):
        if f:
            files[f] = False
    return files


def reached_units(changed, files):
    """{unit: reason} for the .cc files a change reaches; None for every unit."""
    if ".clang-tidy" in changed:
        return None
    includers = {}
    for f in files:
        if f.endswith((".h", ".cc")):
            with open(os.path.join(ROOT, f), errors="replace") as fh:
                for name in INCLUDE.findall(fh.read()):
                    includers.setdefault(name, set()).add(f)
    units = {f: "changed" for f, deleted in changed.items() if f.endswith(".cc") and not deleted}
    todo = [(h, h) for h in sorted(changed) if h.endswith(".h")]
    seen = set(h for h, _ in todo)
    while todo:
        header, origin = todo.pop()
        for f in sorted(includers.get(header, ())):
            if f not in seen:
                seen.add(f)
                todo.append((f, origin))
                if f.endswith(".cc"):
                    units.setdefault(f, "includes %s" % origin)
    return units


def compile_database(bazel, flags, own, outdir):
    """Writes outdir/compile_commands.json for the units in own.

    Returns (the units, the execution root, the units only cc_test targets compile)."""
    execroot = subprocess.run(
        bazel + ["info"] + flags + ["execution_root"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.strip()
    out = subprocess.run(
        bazel + ["aquery"] + flags + ['mnemonic("CppCompile", //...)', "--output=jsonproto"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout
    # Outside libraries are read from the output base's external/, which no
    # later Bazel command unlinks, rather than through the execution root.
    external = os.path.join(os.path.dirname(os.path.dirname(execroot)), "external")
    entries, kinds = {}, {}
    db = json.loads(out)
    classes = {c["id"]: c["name"] for c in db.get("ruleClasses", [])}
    targets = {t["id"]: classes.get(t.get("ruleClassId")) for t in db.get("targets", [])}
    for action in db.get("actions", []):
        args = action["arguments"]
        unit = next((a for a in args if a in own), None)
        if unit is None:
            continue
        kinds.setdefault(unit, set()).add(targets.get(action.get("targetId")))
        if unit in entries:
            continue
        # clang-tidy is another compiler: drop what only GCC understands.
        args = [
            re.sub(
                r"^(-I|-isystem|-iquote|-idirafter)?external/",
                lambda m: (m.group(1) or "") + external + "/",
                a,
            )
            for a in args
            if not a.startswith("-W") and a != "-fno-canonical-system-headers"
        ]
        entries[unit] = {"directory": execroot, "file": unit, "arguments": args}
    with open(os.path.join(outdir, "compile_commands.json"), "w") as f:
        json.dump(list(entries.values()), f)
    return set(entries), execroot, set(u for u, k in kinds.items() if k == {"cc_test"})


def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else p.encode("utf-8", "replace"))
        h.update(b"\0")
    return h.hexdigest()


class Cache:
    """Results of clang-tidy per unit, in files named by their key."""

    def __init__(self, enabled):
        base = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
        self.dir = os.path.join(base, "sba-tidy")
        self.enabled = enabled
        self.files = {}  # path -> content digest, for this run

    def path(self, key):
        return os.path.join(self.dir, key[:2], key + ".json")

    def get(self, key):
        try:
            with open(self.path(key)) as f:
                entry = json.load(f)
            os.utime(self.path(key))
            return entry["rc"], entry["out"]
        except (OSError, ValueError, KeyError):
            return None

    def put(self, key, rc, out):
        path = self.path(key)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            tmp = "%s.%d.tmp" % (path, os.getpid())
            with open(tmp, "w") as f:
                json.dump({"rc": rc, "out": out}, f)
            os.replace(tmp, path)
        except OSError:
            pass

    def file_digest(self, path):
        if path not in self.files:
            try:
                with open(path, "rb") as f:
                    self.files[path] = hashlib.sha256(f.read()).hexdigest()
            except OSError:
                self.files[path] = None
        return self.files[path]

    def prune(self):
        now, entries = time.time(), []
        for d, _, names in os.walk(self.dir):
            for n in names:
                p = os.path.join(d, n)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if n.endswith(".tmp") and now - st.st_mtime < 3600:
                    continue
                entries.append((st.st_mtime, st.st_size, p))
        entries.sort(reverse=True)  # newest first
        size = 0
        for i, (mtime, nbytes, p) in enumerate(entries):
            size += nbytes
            if (
                p.endswith(".tmp")
                or now - mtime > CACHE_MAX_AGE
                or i >= CACHE_MAX_ENTRIES
                or size > CACHE_MAX_BYTES
            ):
                size -= nbytes
                try:
                    os.remove(p)
                except OSError:
                    pass


def include_closure(entry):
    """The files the preprocessor reads for a compile database entry, or None."""
    args, skip, cmd = entry["arguments"], False, []
    for a in args:
        if skip:
            skip = False
        elif a in ("-o", "-MF", "-MT", "-MQ"):
            skip = True
        elif a not in ("-c", "-MD", "-MMD", "-MP", "-MG"):
            cmd.append(a)
    p = subprocess.run(
        cmd + ["-M"],
        cwd=entry["directory"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        errors="replace",
    )
    if p.returncode != 0:
        return None
    text = p.stdout.replace("\\\n", " ")
    return sorted(set(t for t in text.split()[1:] if t != "\\"))


def main():
    started = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--config", action="append", default=[])
    ap.add_argument("--no-cache", action="store_true", help="neither read nor write the cache")
    ap.add_argument("files", nargs="*")
    o = ap.parse_args()

    files = repo_files()
    own = set(f for f in files if f.endswith(".cc"))
    if o.files:
        chosen = {os.path.relpath(os.path.abspath(f), ROOT): "given" for f in o.files}
    elif o.all:
        chosen = None
    else:
        try:
            chosen = reached_units(changed_files(o.base), files)
        except RuntimeError as e:
            print("tidy: the change against %s cannot be computed (%s); use --all" % (o.base, e))
            return 1
        if chosen == {}:
            print("tidy: no unit reached by the change against %s" % o.base)
            return 0
    if chosen is None:
        print("tidy: every unit")
    else:
        for u, why in sorted(chosen.items()):
            print("tidy: %s (%s)" % (u, why))
    sys.stdout.flush()

    tidy = shlex.split(os.environ.get("CLANG_TIDY", "clang-tidy-18"))
    if shutil.which(tidy[0]) is None:
        print("tidy: %s is not installed (apt-get install clang-tidy-18)" % tidy[0])
        return 1
    bazel = shlex.split(os.environ.get("BAZEL", "bazel"))
    flags = ["--config=opt"] + ["--config=" + c for c in o.config]
    subprocess.run(
        bazel
        + ["build"]
        + flags
        + ["--output_groups=compilation_prerequisites_INTERNAL_", "//..."],
        cwd=ROOT,
        check=True,
    )

    with tempfile.TemporaryDirectory(prefix="tidy-") as tmp:
        known, execroot, tests = compile_database(bazel, flags, own, tmp)
        with open(os.path.join(tmp, "compile_commands.json")) as f:
            commands = {e["file"]: e for e in json.load(f)}
        # Every check on every unit under --all and when .clang-tidy changed
        # (every unit reached); otherwise no analyzer on test units.
        lean = tests if ANALYZER_OFF_ON_TESTS and chosen is not None else set()
        for u in sorted(set(chosen or ()) - known):
            print("tidy: %s is compiled by no Bazel target; skipped" % u)
        # The biggest first, so that the last units to run are small.
        units = sorted(
            known if chosen is None else known & set(chosen),
            key=lambda u: -os.path.getsize(os.path.join(ROOT, u)),
        )
        # Findings in the repository's own headers, by exact path; the headers
        # of outside libraries are read, not judged.
        headers = sorted(f for f in files if f.endswith(".h"))
        header_filter = "(^|/)(%s)$" % "|".join(re.escape(h) for h in headers)
        cmd = tidy + [
            "-p",
            tmp,
            "--quiet",
            "--config-file=" + os.path.join(ROOT, ".clang-tidy"),
            "--header-filter=" + header_filter,
        ]

        cache = Cache(not o.no_cache)
        version = subprocess.run(
            tidy + ["--version"], stdout=subprocess.PIPE, text=True, errors="replace"
        ).stdout
        with open(os.path.join(ROOT, ".clang-tidy"), "rb") as f:
            config = f.read()

        def run(unit):
            """(unit, exit status, output, cached?, may the result be cached?)"""
            extra = ["--checks=" + ANALYZER] if unit in lean else []
            key = None
            if cache.enabled:
                deps = include_closure(commands[unit])
                if deps is not None:
                    root = commands[unit]["directory"]
                    key = digest(
                        version,
                        config,
                        header_filter,
                        " ".join(extra),
                        "\n".join(commands[unit]["arguments"]),
                        *["%s %s" % (d, cache.file_digest(os.path.join(root, d))) for d in deps],
                    )
                    hit = cache.get(key)
                    if hit is not None:
                        return unit, hit[0], hit[1], True, key
            p = subprocess.run(
                cmd + extra + [unit],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
            )
            return unit, p.returncode, p.stdout, False, key

        def own_path(path):
            p = os.path.realpath(path if os.path.isabs(path) else os.path.join(execroot, path))
            return p[len(ROOT) + 1 :] if p.startswith(ROOT + "/") else None

        findings, failed, hits, reran = set(), [], 0, []
        with concurrent.futures.ThreadPoolExecutor(max(1, o.jobs)) as ex:
            for unit, rc, out, cached, key in ex.map(run, units):
                hits += cached
                if not cached:
                    reran.append(unit)
                seen, broken = False, False
                for line in out.splitlines():
                    m = DIAG.match(line)
                    if not m:
                        continue
                    path = own_path(m.group(1))
                    if "[clang-diagnostic-error]" in line:
                        failed.append("%s: does not parse: %s" % (unit, line))
                        broken = True
                    elif path is not None:
                        findings.add("%s:%s:%s: %s" % (path, m.group(2), m.group(3), m.group(5)))
                    seen = True
                if rc != 0 and not seen:
                    failed.append("%s: clang-tidy exited %d: %s" % (unit, rc, out.strip()[-300:]))
                    broken = True
                if key is not None and not cached and not broken:
                    cache.put(key, rc, out)
        if cache.enabled:
            cache.prune()
            if hits and reran:
                print(
                    "tidy: run, not cached: %s%s"
                    % (" ".join(reran[:20]), " ..." if len(reran) > 20 else "")
                )
    for line in sorted(findings) + failed:
        print(line)
    print(
        "tidy: %d units (%d cached, %d test units without the analyzer), %d findings, "
        "%d failed, %.0f s"
        % (
            len(units),
            hits,
            len(lean & set(units)),
            len(findings),
            len(failed),
            time.monotonic() - started,
        )
    )
    return 1 if findings or failed else 0


if __name__ == "__main__":
    sys.exit(main())
