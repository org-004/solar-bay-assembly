#!/usr/bin/env python3
"""affected.py: what a change can affect, for tools/check.sh and tidy.sh.

A change is every file that differs between the merge base of HEAD with a
base revision (default origin/main) and the working tree: what is committed
on the branch, what is staged or not, and files git does not track yet
(unless ignored). From it come two sets (ADR 0027):

  tests     The Bazel targets the change can affect, by Bazel's own graph:
            `bazel query "rdeps(//..., <changed>)"`, where <changed> is
            - each changed file that is a target of the graph (a source file
              some rule lists, directly or through a glob); a file no rule
              lists (most documents, the tools' scripts) affects nothing;
            - for a changed BUILD.bazel, the rules whose call the diff's lines
              touch; a change to a line that is not one rule's call (load, a
              variable such as a glob's list, a comprehension) takes every
              rule of that package;
            - for a changed .bzl file, every rule of the packages that load
              it (`rbuildfiles`);
            - for a deleted file, the files that still include it, the files
              that a glob of its package's BUILD.bazel matched beside it, and
              the rules of a BUILD.bazel that still name it.
            A change to MODULE.bazel, MODULE.bazel.lock, .bazelrc or
            .bazelversion affects everything (//...).
  units     The translation units clang-tidy reads: each changed .cc, and
            each .cc that includes a changed (or deleted) header, directly or
            through other headers (the #include lines of the repository's own
            files, as tools/architecture/deps.py reads them). A change to
            .clang-tidy takes every unit.

Each element carries the reason it was chosen. The affected set cannot be
computed in a shallow clone, without the base revision, or when `bazel query`
fails; then Unknown is raised and the caller says to use --all.

As a script: affected.py [--base REV] [--tests|--units|--files] prints the
labels, units or changed files one per line (the reasons on stderr), for
debugging. Exit status 0, or 3 when the set cannot be computed.
"""
import ast
import fnmatch
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import deps  # noqa: E402  (tools/architecture/deps.py: includes, packages)

EVERYTHING = ("MODULE.bazel", "MODULE.bazel.lock", ".bazelrc", ".bazelversion")
DEFAULT_BASE = "origin/main"


class Unknown(Exception):
    """The affected set cannot be computed; the message says why."""


def git(*args, check=True):
    p = subprocess.run(["git"] + list(args), cwd=ROOT, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    if check and p.returncode != 0:
        raise Unknown("git %s failed: %s" % (" ".join(args), p.stderr.strip()))
    return p


def bazel_cmd():
    return shlex.split(os.environ.get("BAZEL", "bazel"))


def bazel_query(expr, keep_going=False):
    """Labels a query expression yields. With keep_going, labels that are not
    targets are left out (exit 3 is Bazel's partial result)."""
    cmd = bazel_cmd() + ["query", "--noshow_progress", "--output=label"]
    if keep_going:
        cmd.append("--keep_going")
    p = subprocess.run(cmd + [expr], cwd=ROOT, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    if p.returncode not in ((0, 3) if keep_going else (0,)):
        raise Unknown("bazel query failed (exit %d): %s" % (
            p.returncode, " | ".join(p.stderr.strip().splitlines()[-3:])))
    return [l for l in p.stdout.split() if l.startswith(("//", "@"))]


# ------------------------------------------------------------------ the change

class Change:
    def __init__(self, base):
        self.base = base
        self.merge_base = None
        self.files = {}      # path -> 'A' | 'M' | 'D'
        self.hunks = {}      # path -> [(first, last)] lines of the new file


def changed(base=DEFAULT_BASE):
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        raise Unknown("this clone is shallow (git fetch --unshallow, or use --all)")
    if git("rev-parse", "--verify", "--quiet", base + "^{commit}", check=False).returncode != 0:
        raise Unknown("there is no %s here (git fetch origin, or use --all)" % base)
    c = Change(base)
    mb = git("merge-base", "HEAD", base, check=False)
    if mb.returncode != 0:
        raise Unknown("HEAD and %s have no merge base" % base)
    c.merge_base = mb.stdout.strip()
    out = git("diff", "--name-status", "--no-renames", "-z", c.merge_base).stdout.split("\0")
    for st, path in zip(out[0::2], out[1::2]):
        if path:
            c.files[path] = "D" if st.startswith("D") else ("A" if st.startswith("A") else "M")
    for path in git("ls-files", "--others", "--exclude-standard", "-z").stdout.split("\0"):
        if path:
            c.files[path] = "A"
    for path in [p for p, s in c.files.items() if os.path.basename(p) == "BUILD.bazel" and s == "M"]:
        diff = git("diff", "-U0", c.merge_base, "--", path).stdout
        spans = []
        for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", diff, re.M):
            first, n = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            # A pure deletion (n == 0) sits between line first and first + 1.
            spans.append((first, first + n - 1) if n else (first, first + 1))
        c.hunks[path] = spans
    return c


# ---------------------------------------------------------------- Bazel's side

def package_of(path):
    """The Bazel package (directory with a BUILD.bazel) a path belongs to."""
    d = os.path.dirname(path)
    while True:
        if os.path.exists(os.path.join(ROOT, d, "BUILD.bazel")) or d == "":
            return d
        d = os.path.dirname(d)


def file_label(path):
    pkg = package_of(path)
    rel = path[len(pkg) + 1:] if pkg else path
    return "//%s:%s" % (pkg, rel)


def build_statements(path):
    """[(first line, last line, rule name or None)] for each top-level
    statement of a BUILD file; the name when the statement is one call with a
    literal name=."""
    try:
        tree = ast.parse(deps.read(ROOT, path), path)
    except SyntaxError:
        return None
    out = []
    for st in tree.body:
        name = None
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
            for kw in st.value.keywords:
                if kw.arg == "name" and isinstance(kw.value, ast.Constant):
                    name = kw.value.value
        out.append((st.lineno, st.end_lineno, name))
    return out


def build_change(path, spans, why):
    """Labels a changed BUILD.bazel affects, with reasons."""
    pkg = os.path.dirname(path)
    everything = ("//%s:all" % pkg, "%s: %s" % (path, why))
    stmts = build_statements(path)
    if stmts is None or spans is None:
        return [everything]
    picked = []
    for first, last in spans:
        hit = [s for s in stmts if s[0] <= last and first <= s[1]]
        if not hit:
            # Lines between statements (comments, blank lines) change no rule.
            continue
        for s in hit:
            if s[2] is None:
                return [(everything[0], "%s: line %d is not one rule's call" % (path, s[0]))]
            picked.append(("//%s:%s" % (pkg, s[2]), "%s: the rule's call changed (line %d)"
                           % (path, s[0])))
    return picked


def glob_patterns(build_path):
    text = deps.read(ROOT, build_path)
    pats = []
    for m in re.finditer(r"glob\(\s*\[([^\]]*)\]", text):
        pats += re.findall(r'"([^"]+)"', m.group(1))
    return pats


# ------------------------------------------------------------------ includes

def repo_sources():
    rules = deps.load_rules(ROOT)
    dirs = deps.package_dirs(rules)
    files = [f for f in deps.tracked_files(ROOT) if deps.is_source(f, dirs)]
    untracked = git("ls-files", "--others", "--exclude-standard", "-z").stdout.split("\0")
    files += [f for f in untracked if f and deps.is_source(f, dirs)]
    return [f for f in files if os.path.exists(os.path.join(ROOT, f))], dirs


def includers(sources):
    """header -> set of files that include it directly."""
    by = {}
    for f in sources:
        for _, kind, name in deps.includes(deps.read(ROOT, f)):
            if kind == '"':
                by.setdefault(name, set()).add(f)
    return by


def reach(headers, by):
    """Every file that includes one of headers, directly or not: {file: header}."""
    seen, todo = {}, [(h, h) for h in headers]
    while todo:
        h, origin = todo.pop()
        for f in by.get(h, ()):
            if f not in seen:
                seen[f] = origin
                todo.append((f, origin))
    return seen


def tidy_scope(dirs):
    """The regular expression of the files clang-tidy judges: src/, tests/ and
    the package directories of deps.json."""
    alts = "|".join(["src/[^/]+", "tests/[^/]+"] + [re.escape(d) + "/.+" for d in dirs])
    return "(%s)" % alts


# ------------------------------------------------------------------- the sets

def units(c):
    """{unit: reason} for clang-tidy; None means every unit."""
    if ".clang-tidy" in c.files:
        return None
    sources, dirs = repo_sources()
    scope = re.compile(tidy_scope(dirs) + "$")
    by = includers(sources)
    out = {}
    for f, st in sorted(c.files.items()):
        if f.endswith(".cc") and st != "D" and scope.match(f):
            out[f] = "changed"
    heads = [f for f in sorted(c.files) if f.endswith(".h")]
    for f, h in sorted(reach(heads, by).items()):
        if f.endswith(".cc") and scope.match(f) and f not in out:
            out[f] = "includes %s" % h
    return out


def targets(c):
    """(labels, reasons): the rules the change affects (source files left out). labels is None for
    everything; reasons is [(file, why)] for every changed file."""
    reasons, seeds = [], []
    for f in sorted(c.files):
        if f in EVERYTHING:
            return None, [(f, "changes every build: everything is affected")]
    sources, _ = repo_sources()
    by = includers(sources)
    plain = []
    for f, st in sorted(c.files.items()):
        base = os.path.basename(f)
        if base == "BUILD.bazel" and st != "D":
            for label, why in build_change(f, c.hunks.get(f) if st == "M" else None,
                                           "new" if st == "A" else "changed"):
                seeds.append(label)
                reasons.append((f, why))
        elif f.endswith(".bzl") and st != "D":
            pkgs = bazel_query("rbuildfiles(%s)" % file_label(f))
            for b in pkgs:
                pkg = b[2:].split(":")[0]
                seeds.append("//%s:all" % pkg)
            reasons.append((f, "loaded by %d BUILD file(s)" % len(pkgs)))
        elif st == "D":
            extra = [g for g in reach([f], by) if os.path.exists(os.path.join(ROOT, g))]
            pkg = package_of(f)
            build = os.path.join(pkg, "BUILD.bazel")
            rel = f[len(pkg) + 1:] if pkg else f
            if os.path.exists(os.path.join(ROOT, build)):
                pats = [p for p in glob_patterns(build) if fnmatch.fnmatch(rel, p)]
                for p in pats:
                    for g in sorted(git("ls-files", "-z", "--", os.path.join(pkg, p) if pkg else p)
                                    .stdout.split("\0")):
                        if g and g != f:
                            extra.append(g)
                            break
                if '"%s"' % rel in deps.read(ROOT, build):
                    seeds.append("//%s:all" % pkg)
                    reasons.append((f, "deleted, still named in %s" % build))
            plain += extra
            reasons.append((f, "deleted; stands in: %s" % (", ".join(sorted(set(extra))) or "nothing")))
        else:
            plain.append(f)
    plain = sorted(set(p for p in plain if os.path.exists(os.path.join(ROOT, p))))
    found = set()
    if plain:
        # Only the packages of these files are loaded: a file that no rule
        # lists is not a target and is dropped (exit 3, partial result).
        found = set(bazel_query("set(%s)" % " ".join(file_label(p) for p in plain),
                                keep_going=True))
    for p in plain:
        if p in c.files:
            reasons.append((p, "input of the build graph" if file_label(p) in found
                            else "not an input of any Bazel target"))
    seeds += sorted(found)
    if not seeds:
        return [], reasons
    return bazel_query("kind(rule, rdeps(//..., set(%s)))" % " ".join(sorted(set(seeds)))), reasons


def tests_of(labels):
    """The test targets among labels (bazel query tests())."""
    if not labels:
        return []
    return bazel_query("tests(set(%s))" % " ".join(labels))


def main(argv):
    base, what = DEFAULT_BASE, "--tests"
    i = 0
    while i < len(argv):
        if argv[i] == "--base":
            base = argv[i + 1]
            i += 1
        elif argv[i] in ("--tests", "--units", "--files"):
            what = argv[i]
        else:
            sys.exit(__doc__)
        i += 1
    try:
        c = changed(base)
        if what == "--files":
            for f, st in sorted(c.files.items()):
                print(st, f)
        elif what == "--units":
            u = units(c)
            for f, why in sorted((u or {"(every unit)": ".clang-tidy changed"}).items()):
                print(f)
                sys.stderr.write("  %s: %s\n" % (f, why))
        else:
            labels, reasons = targets(c)
            for f, why in reasons:
                sys.stderr.write("  %s: %s\n" % (f, why))
            for t in (tests_of(labels) if labels is not None else ["//..."]):
                print(t)
    except Unknown as e:
        sys.stderr.write("affected.py: %s\n" % e)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
