#!/usr/bin/env python3
"""clang-tidy over the translation units a change reaches; fails on any finding.

    python3 tools/tidy.py [--base REV] [--all] [--jobs N] [--config NAME]... [FILE.cc ...]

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
of .clang-tidy. Exit status 0 when nothing was found, 1 on any finding or a
unit that does not parse, 2 on bad usage. When the change cannot be computed
(a shallow clone, REV missing) it exits 1 and says to use --all.
Environment: CLANG_TIDY (default clang-tidy-18), BAZEL (default bazel).
"""
import argparse
import concurrent.futures
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCLUDE = re.compile(r'^\s*#\s*include\s*"([^"]+)"', re.M)
DIAG = re.compile(r"^(.+?):(\d+):(\d+): (warning|error): (.*)$")


def git(*args):
    p = subprocess.run(["git"] + list(args), cwd=ROOT, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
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
    """Writes outdir/compile_commands.json for the units in own; returns the units."""
    execroot = subprocess.run(bazel + ["info"] + flags + ["execution_root"], cwd=ROOT, check=True,
                              stdout=subprocess.PIPE, text=True).stdout.strip()
    out = subprocess.run(bazel + ["aquery"] + flags + ['mnemonic("CppCompile", //...)',
                                                       "--output=jsonproto"],
                         cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True).stdout
    # Outside libraries are read from the output base's external/, which no
    # later Bazel command unlinks, rather than through the execution root.
    external = os.path.join(os.path.dirname(os.path.dirname(execroot)), "external")
    entries = {}
    for action in json.loads(out).get("actions", []):
        args = action["arguments"]
        unit = next((a for a in args if a in own), None)
        if unit is None or unit in entries:
            continue
        # clang-tidy is another compiler: drop what only GCC understands.
        args = [re.sub(r"^(-I|-isystem|-iquote|-idirafter)?external/",
                       lambda m: (m.group(1) or "") + external + "/", a)
                for a in args if not a.startswith("-W") and a != "-fno-canonical-system-headers"]
        entries[unit] = {"directory": execroot, "file": unit, "arguments": args}
    with open(os.path.join(outdir, "compile_commands.json"), "w") as f:
        json.dump(list(entries.values()), f)
    return set(entries), execroot


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--config", action="append", default=[])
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
    subprocess.run(bazel + ["build"] + flags + [
        "--output_groups=compilation_prerequisites_INTERNAL_", "//..."], cwd=ROOT, check=True)

    with tempfile.TemporaryDirectory(prefix="tidy-") as tmp:
        known, execroot = compile_database(bazel, flags, own, tmp)
        for u in sorted(set(chosen or ()) - known):
            print("tidy: %s is compiled by no Bazel target; skipped" % u)
        # The biggest first, so that the last units to run are small.
        units = sorted(known if chosen is None else known & set(chosen),
                       key=lambda u: -os.path.getsize(os.path.join(ROOT, u)))
        # Findings in the repository's own headers, by exact path; the headers
        # of outside libraries are read, not judged.
        headers = sorted(f for f in files if f.endswith(".h"))
        header_filter = "(^|/)(%s)$" % "|".join(re.escape(h) for h in headers)
        cmd = tidy + ["-p", tmp, "--quiet", "--config-file=" + os.path.join(ROOT, ".clang-tidy"),
                      "--header-filter=" + header_filter]

        def run(unit):
            p = subprocess.run(cmd + [unit], cwd=ROOT, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, errors="replace")
            return unit, p.returncode, p.stdout

        def own_path(path):
            p = os.path.realpath(path if os.path.isabs(path) else os.path.join(execroot, path))
            return p[len(ROOT) + 1:] if p.startswith(ROOT + "/") else None

        findings, failed = set(), []
        with concurrent.futures.ThreadPoolExecutor(max(1, o.jobs)) as ex:
            for unit, rc, out in ex.map(run, units):
                seen = False
                for line in out.splitlines():
                    m = DIAG.match(line)
                    if not m:
                        continue
                    path = own_path(m.group(1))
                    if "[clang-diagnostic-error]" in line:
                        failed.append("%s: does not parse: %s" % (unit, line))
                    elif path is not None:
                        findings.add("%s:%s:%s: %s" % (path, m.group(2), m.group(3), m.group(5)))
                    seen = True
                if rc != 0 and not seen:
                    failed.append("%s: clang-tidy exited %d: %s" % (unit, rc, out.strip()[-300:]))
    for line in sorted(findings) + failed:
        print(line)
    print("tidy: %d units, %d findings, %d failed" % (len(units), len(findings), len(failed)))
    return 1 if findings or failed else 0


if __name__ == "__main__":
    sys.exit(main())
