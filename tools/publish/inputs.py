#!/usr/bin/env python3
"""What each generator of the publish job reads, its fingerprint, and the audit that catches a read it does not
declare (task 453). Imported by tools/publish/publish.py; standard library only.

A generator's inputs (publish.Gen):
  reads    the files of the tree it reads: glob patterns (relative to the tree), or a snippet run in the tree
           that prints them as a JSON list (the site models, whose own fingerprints say what they read);
  keys     commands run in the tree whose output is part of the fingerprint: what it reads through git's
           history (improvement.py --inputs: the commits it reads; registry.py: the commits that added versions);
  history  the paths its git commands may name (the audit holds its git reads to them);
  helpers  files it reads that are not inputs, each with the reason (the publish machinery, a helper module
           whose functions do not shape the output);
  probe    an input the audit edits (a line end appended) to show the fingerprint moves and the generator is
           then stale (the job reruns it);
  fp       the fingerprint itself (for the site models, their own).

The four generators that ran on every push until task 453 (versions, pages, improvement, new-part) keep their
fingerprint in tools/publish/stamps.json (written by the job, one entry each: the fingerprint, a hash of the
outputs it wrote and the commit it ran at); the site models keep theirs in their own stamps (task 440, 462).

The audit (publish.py audit, and publish.py check for each generator it proves): runs the generator's proof
in a worktree with tools/publish/audit/sitecustomize.py on PYTHONPATH, which records every file its Python
processes open or list and every command they start; fails on a file of the tree read that is neither an
input, an output nor a helper, and on a git command naming a path outside `history`. Then it edits `probe`
and fails unless the generator is then stale (the job would rerun it).
"""

import fnmatch
import glob
import hashlib
import json
import os
import subprocess
import sys

STAMPS = "tools/publish/stamps.json"
AUDIT_DIR = "tools/publish/audit"
# Read by every generator's process and never an input: the audit's own hook, Python's caches.
ALWAYS = (AUDIT_DIR + "/*",)


def expand(tree, patterns):
    """The files of the tree the patterns name, sorted (a pattern naming no file names nothing)."""
    out = set()
    for pat in patterns:
        if any(c in pat for c in "*?["):
            out.update(
                os.path.relpath(p, tree)
                for p in glob.glob(os.path.join(tree, pat), recursive=True)
                if os.path.isfile(p)
            )
        elif os.path.isfile(os.path.join(tree, pat)):
            out.add(pat)
    return sorted(out)


def run_py(tree, args, env=None):
    p = subprocess.run(
        [sys.executable, "-B"] + args, cwd=tree, capture_output=True, text=True, env=env
    )
    if p.returncode != 0:
        raise RuntimeError(
            "python3 %s exited %d: %s" % (" ".join(args[:2]), p.returncode, p.stderr[-800:])
        )
    return p.stdout


def declared(g, tree):
    """The files of the tree g declares it reads."""
    if isinstance(g.reads, str):
        return sorted(set(json.loads(run_py(tree, ["-c", g.reads]))))
    return expand(tree, g.reads)


def key_output(tree, cmd):
    if cmd[0] == "git":
        p = subprocess.run(["git", "-C", tree] + cmd[1:], capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError("git %s: %s" % (" ".join(cmd[1:]), p.stderr))
        return p.stdout
    return run_py(tree, cmd)


def fingerprint(g, tree):
    """A hash of every file g reads, byte for byte, and of its keys' output."""
    h = hashlib.sha256()
    for rel in declared(g, tree):
        with open(os.path.join(tree, rel), "rb") as f:
            h.update(rel.encode() + b"\0" + f.read() + b"\0")
    for cmd in g.keys:
        h.update(" ".join(cmd).encode() + b"\0" + key_output(tree, cmd).encode() + b"\0")
    return h.hexdigest()[:16]


def output_hash(g, tree, blocks_of):
    """A hash of what g wrote: its whole files and its blocks (its stamp entry left out)."""
    h = hashlib.sha256()
    for rel in g.outputs(tree):
        p = os.path.join(tree, rel)
        h.update(
            rel.encode()
            + b"\0"
            + (open(p, "rb").read() if os.path.isfile(p) else b"(none)")
            + b"\0"
        )
    for rel in g.blocks:
        p = os.path.join(tree, rel)
        text = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
        h.update(
            rel.encode() + b"\0" + json.dumps(blocks_of(text, g.name), sort_keys=True).encode()
        )
    return h.hexdigest()[:16]


def load_stamps(tree):
    p = os.path.join(tree, STAMPS)
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}


def stamp_stale(g, tree, blocks_of):
    """Why g's committed outputs are not vouched for by its stamp at this tree's inputs; None when they are."""
    st = load_stamps(tree).get("stamps", {}).get(g.name)
    if not st:
        return "no stamp in %s" % STAMPS
    fp = fingerprint(g, tree)
    if st.get("fingerprint") != fp:
        return "the inputs' fingerprint is %s, the stamp's %s (run at %s)" % (
            fp,
            st.get("fingerprint"),
            st.get("commit"),
        )
    if st.get("output") != output_hash(g, tree, blocks_of):
        return "the committed outputs are not the ones the stamp's run wrote"
    return None


def write_stamp(g, tree, commit, blocks_of):
    path = os.path.join(tree, STAMPS)
    doc = load_stamps(tree)
    doc["about"] = (
        "Task 453: the fingerprint of what each generator read when the publish job last ran it, a hash "
        "of the outputs it wrote and the commit it ran at (tools/publish/inputs.py). Written by the job."
    )
    doc.setdefault("stamps", {})[g.name] = {
        "fingerprint": fingerprint(g, tree),
        "commit": commit,
        "output": output_hash(g, tree, blocks_of),
    }
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")


# ---------------------------------------------------------------- the audit


def audit_env(tree, log):
    env = dict(os.environ, PUBLISH_AUDIT_LOG=log)
    env["PYTHONPATH"] = os.path.join(tree, AUDIT_DIR) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )
    return env


def unisolated(cmd):
    """-I ignores PYTHONPATH, so the audit runs the command without it (it only drops the user's site)."""
    return [a for a in cmd if a != "-I"]


def records(log, tree):
    """(files of the tree read, git commands) from an audit log."""
    real = os.path.realpath(tree)
    reads, gits = set(), []
    if not os.path.isfile(log):
        return reads, gits
    for line in open(log, encoding="utf-8"):
        r = json.loads(line)
        if r[0] == "x":
            args = r[1]
            if args and os.path.basename(args[0]) == "git":
                gits.append(args)
            elif args:
                exe = os.path.realpath(os.path.join(r[2], args[0]))
                if exe.startswith(real + os.sep):
                    reads.add(os.path.relpath(exe, real))
            continue
        if r[0] != "r":
            continue
        p = os.path.realpath(os.path.join(r[2], r[1]))
        if not p.startswith(real + os.sep):
            continue
        rel = os.path.relpath(p, real)
        if "__pycache__" in rel.split(os.sep) or rel.startswith(".git" + os.sep) or rel == ".git":
            continue
        reads.add(rel + ("/" if os.path.isdir(p) else ""))
    return reads, gits


def git_paths(args):
    """The paths a git command names: after "--", and REV:PATH of git show."""
    out = []
    if "--" in args:
        out += args[args.index("--") + 1 :]
    if "show" in args:
        out += [
            a.split(":", 1)[1]
            for a in args[args.index("show") + 1 :]
            if ":" in a and not a.startswith("-")
        ]
    return out


def covered(rel, names, patterns):
    if rel.endswith("/"):  # a directory listed: covered when it holds a declared file or pattern
        d = rel
        return any(n.startswith(d) for n in names) or any(
            p.startswith(d) or fnmatch.fnmatch(d, p) for p in patterns
        )
    return (
        rel in names
        or any(fnmatch.fnmatch(rel, p) for p in patterns)
        or (any(c in rel for c in "*?[") and any(fnmatch.fnmatch(n, rel) for n in names))
    )  # a git pathspec


def audit(g, tree, gitdir, outputs, prove_cmds, stale, probe=True, after=None):
    """[problems] of generator g at tree (a worktree whose files may be edited): its proof run under the hook,
    every read held to its declarations, then its probe edited and g shown stale."""
    log = os.path.join(gitdir, "publish-audit-%s.log" % g.name)
    if os.path.exists(log):
        os.remove(log)
    env = audit_env(tree, log)
    problems = []
    for cmd in prove_cmds:
        p = subprocess.run(
            [sys.executable, "-B"] + unisolated(cmd),
            cwd=tree,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if p.returncode != 0:
            return ["python3 %s exited %d: %s" % (" ".join(cmd), p.returncode, p.stderr[-800:])]
    if after:
        after(
            tree
        )  # a stamped generator: its proof is the job's command; stamp it, as the job does
    reads, gits = records(log, tree)
    names = set(declared(g, tree)) | set(outputs)
    patterns = (
        list(ALWAYS)
        + [h for h, _ in g.helpers]
        + list(g.reads if not isinstance(g.reads, str) else [])
    )
    for rel in sorted(reads):
        if not covered(rel, names, patterns):
            problems.append(
                "reads %s, which is not among its inputs (tools/publish/publish.py GENERATORS: %s)"
                % (rel.rstrip("/") + (" (lists it)" if rel.endswith("/") else ""), g.name)
            )
    for args in gits:
        for path in git_paths(args):
            # A path of its declared history, or one of its declared files (git log -1 and git status on its
            # inputs: the commit its output names, task 450's C9).
            if not any(
                path == h or path.startswith(h.rstrip("/") + "/") or fnmatch.fnmatch(path, h)
                for h in g.history
            ) and not covered(path, names, patterns):
                problems.append(
                    "git %s names %s, outside its declared history" % (" ".join(args[3:5]), path)
                )
    problems = list(dict.fromkeys(problems))
    if probe and g.probe:
        full = os.path.join(tree, g.probe)
        before = open(full, "rb").read()
        try:
            was, fp0 = stale(tree), g.fp(tree)
            with open(full, "ab") as f:
                f.write(b"\n")
            fp1, now = g.fp(tree), stale(tree)
            if fp1 == fp0:
                problems.append(
                    "its fingerprint did not move when %s was edited: it misses it" % g.probe
                )
            elif now is None:
                problems.append("is not stale after %s was edited" % g.probe)
            else:
                g.probe_result = "%s edited: fingerprint %s -> %s, %s" % (
                    g.probe,
                    fp0,
                    fp1,
                    "stale (was fresh): the job reruns it" if was is None else "still stale",
                )
        finally:
            with open(full, "wb") as f:
                f.write(before)
    return problems
