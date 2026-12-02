"""Per bay and pin arm: work, motion and idle seconds, the arm's last block of the bay
against the bay's release, and the arm's steps after the module arm's last set (run 080)."""
import json, sys
p = json.load(open(sys.argv[1]))
steps = {s["number"]: s for s in p["steps"]}
rel = {e.get("bay", 0): e for e in p["events"] if e["kind"] == "release"}
segs = {a["name"]: a["segments"] for a in p["arms"]}
for bay in sorted(rel):
    r0, r1 = rel[bay]["t0"], rel[bay]["t1"]
    prev = rel.get(bay - 1, {"t1": 0.0})["t1"]
    sets = [s for s in p["steps"] if s.get("bay", 0) == bay and s["what"].startswith("set module")]
    last_set = max(sets, key=lambda s: s["end"])
    print(f"bay {bay}: window {prev:.2f}..{r0:.2f} (release start), module arm's last set "
          f"'{last_set['what']}' ends {last_set['end']:.2f}")
    for arm in ("pin_arm_a", "pin_arm_b", "pin_arm_c"):
        mine = [g for g in segs[arm] if steps.get(g["step"], {}).get("bay", 0) == bay]
        work = sum(g["t1"] - g["t0"] for g in mine if g["kind"] in ("work", "approach", "retreat"))
        waits = [g for g in mine if g["kind"] == "wait"]
        move = sum(g["t1"] - g["t0"] for g in mine if g["kind"] == "move")
        st = sorted({g["step"] for g in mine})
        hole = [steps[n] for n in st if steps[n]["what"].split()[0] in ("locate", "pin", "swage", "bolt", "strap")]
        last = max((steps[n]["end"] for n in st if steps[n]["what"].split()[0] in ("locate","pin","swage")), default=0)
        t_first = min(g["t0"] for g in mine); t_last = max(g["t1"] for g in mine)
        idle = sum(g["t1"] - g["t0"] for g in waits if g["t0"] > prev + 1e-6)
        after = [steps[n]["what"] for n in st if steps[n]["start"] >= last_set["end"] - 1e-6
                 and steps[n]["what"].split()[0] in ("locate", "pin", "swage")]
        print(f"  {arm}: work {work:.1f} s, motion {move:.1f} s, idle {idle:.1f} s after the bay starts; "
              f"last hole step ends {last:.2f} = {r0 - last:.2f} s before the release; after the last set: {len(after)} steps "
              f"({', '.join(after[:3])}{' ... ' + after[-1] if len(after) > 3 else ''})")
        for g in waits:
            if g["t1"] - g["t0"] > 0.5 and g["t0"] > prev + 1e-6:
                print(f"      wait {g['t0']:.2f}..{g['t1']:.2f} ({g['t1']-g['t0']:.2f} s): {g['reason']}")
