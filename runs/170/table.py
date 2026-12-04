"""R2: floors per set. The move part of each step (time - process_s - 0.3 s
settle) is scaled by the slowest joint-speed ratio of the arm that does it
against v2's arm (arm_catalog.h: kr10 {300,225,330,360,360,433}, kr20
{200,175,190,430,430,630}, ur10e {120,120,180,180,180,180} deg/s)."""
import copy, sys, floor as f
BASE = {k: copy.deepcopy(getattr(f, k)) for k in
        ("RAIL_LEAD", "BOLT_FIRST", "BOLT", "LOC_FIRST", "MOVE", "MAG", "BACK_P")}
def mv(t, proc, s): return proc + (t - proc - 0.3) * s + 0.3 if t > proc else t
def setup(pin_s, bolt_s, holds=1):
    f.BOLT_FIRST = [mv(t, 6, bolt_s) for t in BASE["BOLT_FIRST"]]
    f.BOLT = mv(BASE["BOLT"], 6, bolt_s)
    f.LOC_FIRST = mv(BASE["LOC_FIRST"], 0, pin_s); f.MOVE = mv(BASE["MOVE"], 0, pin_s)
    f.MAG = mv(BASE["MAG"], 4, pin_s); f.BACK_P = BASE["BACK_P"] * pin_s
    # rail magazine (layout_rail_magazine.cc): a take only at rail % holds == 0,
    # its process 2 s x the rails loaded; a rail with no take loses v2's mean take (5.121 s)
    rl, g = [], 0
    for st in BASE["RAIL_LEAD"]:
        row = []
        for t in st:
            if g % holds: row.append(t - 5.121)
            else: row.append(t + 2.0 * (min(holds, 10 - g) - 1))
            g += 1
        rl.append(row)
    f.RAIL_LEAD = rl
def floors(splits=("b'", "d")):
    out = {}
    for name, (h, b, ft) in f.SPLITS.items():
        if name.split(":")[0] in splits: out[name.split(":")[0]] = f.best(h, b, ft)[0]
    return out
SETS = [("rv_021", 480, "kr20", True), ("rv_022", 450, "ur10e", True),
        ("rv_023", 480, "kr20", False), ("rv_025", 450, "kr20", False),
        ("rv_028", 450, "kr20", True), ("rv_029", 450, "kr20", False)]
PIN = {"kr20": (1.0, 1.0), "ur10e": (200 / 120, 430 / 180)}       # vs v2's KR 20
BOLT = {"kr20": (300 / 200, 330 / 190), "ur10e": (300 / 120, 360 / 180)}  # vs v2's KR 10 (slowest-joint ratios)
f.TC = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
for sid, cap, pm, rm in SETS:
    for lab, i in (("lo", 0), ("hi", 1)):
        setup(PIN[pm][0] if lab == "lo" else PIN[pm][1], BOLT[pm][i])
        r = floors()
        line = "%s cap %d pins %-5s %s: b' %.1f d %.1f" % (sid, cap, pm, lab, r["b'"], r["d"])
        if rm:
            best = min((floors()["d"], h) for h in (2, 3, 4, 5, 10) if not setup(PIN[pm][i], BOLT[pm][i], h))
            line += " | rail magazine best d %.1f (holds %d)" % best
        print(line)
