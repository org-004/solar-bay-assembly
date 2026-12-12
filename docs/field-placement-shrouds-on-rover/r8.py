"""Task 486 (R8): each failing draw of the two cases 464 left below 100/100 (the 9 at 150 kN/m, the 9 onto the
drive at 215), from their `--each` records in field_placement/records/rover486/r8_*.txt: the gate it failed, and
each shroud over its C16 with the part, the obstacle and the phase; then the draws counted by cause.
  python3 -I docs/field-placement-shrouds-on-rover/r8.py      (from the root; stdlib)
"""

import collections, os, re

D = os.path.join("field_placement", "records", "rover486")
for name in ("r8_9_150", "r8_9_drive_215"):
    t = open(os.path.join(D, name + ".txt"), encoding="utf-8").read().splitlines()
    gate, sh = {}, {}
    for l in t:
        m = re.match(r"draw (\d+): (counts|fails) [\d.]+ s gate '([^']*)'", l)
        if m:
            gate[int(m[1])] = m[3]
        m = re.match(
            r"draw (\d+) shrouds: .*?: J ([\d.]+) mm of (\d+) \((.*?), ([^,]*?)\); F ([\d.]+) mm of (\d+) \((.*?), ([^,]*?)\)$",
            l,
        )
        if m:
            sh[int(m[1])] = m.groups()[1:]
    causes, per = collections.Counter(), []
    for i in sorted(gate):
        why = []
        if gate[i]:
            why.append("gate '%s'" % gate[i])
        if i in sh:
            jl, jlim, jw, js, fl, flim, fw, fs = sh[i]
            for s, least, lim, what, stage in (("J", jl, jlim, jw, js), ("F", fl, flim, fw, fs)):
                if float(least) < float(lim):
                    part, ob = what.split(" to ", 1)
                    why.append("%s %s mm of %s (%s to %s, %s)" % (s, least, lim, part, ob, stage))
                    causes[
                        "%s: %s to %s"
                        % (s, re.sub(r"[ ,]*(aisle|far)( side| half)?$", "", part).strip(), ob)
                    ] += 1
        if gate[i]:
            causes["gate: " + gate[i]] += 1
        if why:
            per.append("%d: %s" % (i, "; ".join(why)))
    print("## %s: %d of %d draws fail\n" % (name, len(per), len(gate)))
    for k, v in causes.most_common():
        print("- %s: %d" % (k, v))
    print("\n" + "\n".join("    " + p for p in per) + "\n")
