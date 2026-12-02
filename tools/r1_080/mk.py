import json, sys, collections
src, suffix, note = sys.argv[1], sys.argv[2], sys.argv[3]
changes = json.loads(sys.argv[4])
d = json.load(open(src), object_pairs_hook=collections.OrderedDict)
base = d["name"]
d["name"] = base + suffix
d["title"] = d["title"] + " Run 080 candidate: " + note
d["summary"] = base + " (v25, run 077) with only these fields changed (run 080): " + note
for path, v in changes.items():
    o = d
    keys = path.split(".")
    for k in keys[:-1]:
        o = o[k]
    o[keys[-1]] = v
out = src.rsplit("/", 1)[0] + "/" + d["name"] + ".json"
json.dump(d, open(out, "w"), indent=2, ensure_ascii=False)
open(out, "a").write("\n")
print(out)
