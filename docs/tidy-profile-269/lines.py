import json, subprocess, re, sys, collections, os
db = [e for e in json.load(open(sys.argv[1])) if "__hdronly" not in e["file"]]
units = set(json.load(open(sys.argv[2])) and [r["unit"] for r in json.load(open(sys.argv[2]))])
tot = collections.Counter()
for e in db:
    if e["file"] not in units: continue
    a = [x for x in e["arguments"]]
    i = a.index("-o"); a = a[:i] + a[i+2:]
    a = [x for x in a if x != "-c"] + ["-E"]
    out = subprocess.run(a, cwd=e["directory"], capture_output=True, text=True).stdout
    cur = None
    for l in out.splitlines():
        m = re.match(r'# \d+ "([^"]+)"', l)
        if m: cur = m.group(1); continue
        if not l.strip(): continue
        k = "main" if cur == e["file"] else ("own" if not (cur.startswith("/") or "external/" in cur or cur.startswith("<")) else "system/external")
        tot[k] += 1
print(tot, {k: "%.1f%%" % (100*v/sum(tot.values())) for k, v in tot.items()})
