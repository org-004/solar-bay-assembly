#!/usr/bin/env python3
"""prof.py ROOT BASE OUT MODE... : per-unit CPU-s of clang-tidy over the units BASE reaches (ALL: every unit)."""
import sys, os, json, re, subprocess, time, concurrent.futures, importlib.util
root, base, out = sys.argv[1:4]; modes = sys.argv[4:]
spec = importlib.util.spec_from_file_location("tidy", os.path.join(root, "tools/tidy.py"))
tidy = importlib.util.module_from_spec(spec); spec.loader.exec_module(tidy)
files = tidy.repo_files(); own = set(f for f in files if f.endswith(".cc"))
units = tidy.reached_units(tidy.changed_files(base), files) if base != "ALL" else {u: 1 for u in own}
dbdir = out + ".db"; os.makedirs(dbdir, exist_ok=True)
known, execroot = tidy.compile_database(["bazel"], ["--config=opt"], own, dbdir)
units = sorted(known & set(units), key=lambda u: -os.path.getsize(os.path.join(root, u)))
db = json.load(open(dbdir + "/compile_commands.json"))
byfile = {e["file"]: e for e in db}
for u in units:
    h = u[:-3] + "__hdronly.cc"
    with open(os.path.join(root, u)) as f:
        open(os.path.join(root, h), "w").write("".join(l for l in f if re.match(r'\s*#\s*include', l)))
    e = dict(byfile[u]); e["file"] = h; e["arguments"] = [h if a == u else a for a in e["arguments"]]
    db.append(e)
json.dump(db, open(dbdir + "/compile_commands.json", "w"))
headers = sorted(f for f in files if f.endswith(".h"))
hf = "(^|/)(%s)$" % "|".join(re.escape(h) for h in headers)
excl = [l.strip().rstrip(",") for l in open(os.path.join(root, ".clang-tidy")) if l.strip().startswith("-clang-analyzer")]
MODES = {"full": [], "noanalyzer": ["--checks=-clang-analyzer-*"],
         "analyzer": ["--checks=-*,clang-analyzer-*," + ",".join(excl)],
         "frontend": ["--checks=-*,misc-misleading-bidirectional"]}
def run(job):
    mode, unit = job
    m = mode[4:] if mode.startswith("hdr-") else mode
    src = unit[:-3] + "__hdronly.cc" if mode.startswith("hdr-") else unit
    cmd = ["clang-tidy-18", "-p", dbdir, "--quiet", "--config-file=" + os.path.join(root, ".clang-tidy"),
           "--header-filter=" + hf] + MODES[m] + [src]
    t = time.time()
    p = subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    o = p.stdout.read(); _, st, ru = os.wait4(p.pid, 0)
    diags = sorted(set(l for l in o.splitlines() if tidy.DIAG.match(l)))
    return dict(mode=mode, unit=unit, cpu=ru.ru_utime + ru.ru_stime, wall=time.time() - t, rss=ru.ru_maxrss, diags=diags)
res = []
with concurrent.futures.ThreadPoolExecutor(3) as ex:
    for mode in modes:
        t = time.time()
        r = list(ex.map(run, [(mode, u) for u in units]))
        res += r
        print("%s: %d units cpu %.1f wall %.1f diags %d" % (mode, len(r), sum(x["cpu"] for x in r), time.time() - t, sum(len(x["diags"]) for x in r)), flush=True)
for u in units:
    os.remove(os.path.join(root, u[:-3] + "__hdronly.cc"))
json.dump(res, open(out, "w"), indent=0)
