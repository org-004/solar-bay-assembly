import json, sys

a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
tmax = float(sys.argv[3])


def moves(p):
    out = {}
    for arm in p["arms"]:
        for s in arm["segments"]:
            if s["kind"] == "move" and s["t0"] < tmax:
                out[(arm["name"], s["step"], s["from"], s["to"])] = s
    return out


ma, mb = moves(a), moves(b)
for k in mb:
    if k in ma and ma[k]["path"] != mb[k]["path"]:
        x, y = ma[k], mb[k]
        print(
            "replanned",
            k,
            "t0 %.2f->%.2f dur %.2f->%.2f"
            % (x["t0"], y["t0"], x["t1"] - x["t0"], y["t1"] - y["t0"]),
        )


def pw(p):
    r = {}
    for arm in p["arms"]:
        r[arm["name"]] = sum(
            s["t1"] - s["t0"]
            for s in arm["segments"]
            if s["kind"] == "wait" and "to pass" in (s.get("reason") or "") and s["t0"] < tmax
        )
    return r


print("pass waits base", {k: round(v, 2) for k, v in pw(a).items()})
print("pass waits new ", {k: round(v, 2) for k, v in pw(b).items()})
