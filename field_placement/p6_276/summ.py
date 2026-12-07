import sys, glob, re
# summ.py NAME...: per case and bay: P6, release_s, within, the three tightest limits (% used)
want = {"300_z": (9, 8), "500_34": (9,), "500_37": (9,), "500_82": (8,), "150_25": (8,), "150_27": (8,), "150_79": (8,)}
for name in sys.argv[1:]:
    for case, bays in want.items():
        try: txt = open("/root/scratch/scr/%s_%s.txt" % (name, case)).read().split("\n")
        except OSError: continue
        blocks, cur = [], None
        for i, l in enumerate(txt):
            if l.startswith("phase  P1"): cur = {"P": txt[i + 1].split()[1:]}; blocks.append(cur)
            elif l.startswith("limit (tightest first)") and cur is not None: cur["lim"] = []; cur["li"] = i + 1
        for b in blocks:
            j = b["li"]; b["lim"] = []
            while j < len(txt) and txt[j].strip():
                m = re.match(r"(.+?)\s{2,}(\S+)\s+(\S+)\s+(\S+)\s+\d+$", txt[j])
                if m: b["lim"].append((m.group(1).strip(), m.group(2), m.group(3), float(m.group(4))))
                j += 1
        meas = {int(m.group(1)): (m.group(2), m.group(3)) for m in (re.match(r"measure bay (\d) counts \d within (\d) release_s (\S+)", l) for l in txt) if m}
        for bi, bay in enumerate((9, 8)):
            if bay not in bays or bi >= len(blocks): continue
            b = blocks[bi]
            pick = lambda p: [x for x in b["lim"] if x[0].startswith(p)]
            zs = sorted(pick("cradle Z2 force") + pick("cradle Z3 force") + pick("cradle Z6 force") + pick("cradle Z7 force"), key=lambda x: -x[3])
            cs = sorted(pick("C16"), key=lambda x: -x[3])
            tight = pick("net axial")[:1] + zs[:1] + pick("drive travel")[:1] + cs[:1]
            print("%-10s %-7s bay %d P6 %s P7 %s rel %s within %s | %s" % (name, case, bay, b["P"][5], b["P"][6], meas.get(bay, ("?", "?"))[1], meas.get(bay, ("?", "?"))[0],
                  "; ".join("%s %s/%s (%.1f%%)" % (x[0][:22], x[1], x[2], x[3]) for x in tight)))
