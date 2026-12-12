import json, sys, re

# For each plan: sets of modules that start before a bolt of their rails ends; every bolt ends
# before the next transfer (or the release) after it starts.
for path in sys.argv[1:]:
    p = json.load(open(path))
    early, worst, bad = 0, 0.0, 0
    for b in range(p["bays"]):
        st = {s["what"]: s for s in p["steps"] if s["bay"] == b}
        ev = sorted(
            [e for e in p["events"] if e["bay"] == b and e["kind"] in ("transfer", "release")],
            key=lambda e: e["t0"],
        )
        for w, s in st.items():
            m = re.match(r"set module (\d+)$", w)
            if m:
                k = int(m.group(1))
                bolts = [st["bolt rail %d" % r]["end"] for r in (k, k + 1)]
                sets = [st["set rail %d" % r]["end"] for r in (k, k + 1)]
                assert s["start"] >= max(sets) - 1e-6, (path, b, w)
                if s["start"] < max(bolts) - 1e-6:
                    early += 1
                    worst = max(worst, max(bolts) - s["start"])
            m = re.match(r"bolt rail (\d+)$", w)
            if m:
                nxt = [e for e in ev if e["t0"] >= s["start"] - 1e-6]
                if not nxt or s["end"] > nxt[0]["t0"] + 1e-6:
                    bad += 1
    print(
        f"{path}: {early} module sets start before a bolt of their rails ends (most {worst:.2f} s ahead); bolts after the next transfer/release: {bad}"
    )
