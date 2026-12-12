"""Task 464: the docs' table of the sweeps in field_placement/records/neck_default/ (each opens with its
command): within every limit, faults by kind, the three tightest margins (the drive's force left out: the
entry drives at its 2.5 kN traction by design, 100 % in every record) and the median seconds with the entry;
then the reference row's share of bays set by the rover (task 418's method).
  python3 -I docs/field-placement-neck-default/table.py      (from the root; stdlib)
"""

import os, re, sys

D = os.path.join("field_placement", "records", "neck_default")


def read(name):
    t = open(os.path.join(D, name + ".txt")).read().splitlines()
    r = {"name": name, "cmd": t[0][2:], "faults": [], "limits": []}
    rows = False
    for l in t:
        m = re.match(r"within every gate and every limit: (\d+) of (\d+)", l)
        if m:
            r["within"], r["draws"] = int(m[1]), int(m[2])
        m = re.match(r"over its limit in (\d+) of \d+ draws: (.*)", l)
        if m:
            r["faults"].append("%s %s" % (m[2].replace(" (N)", "").replace(" (m)", ""), m[1]))
        m = re.match(r"failed at '(.*)': (\d+)", l)
        if m:
            r["faults"].append("%s %s" % (m[1], m[2]))
        m = re.match(r"seconds per bay placed with the entry.*median ([\d.]+)", l)
        if m:
            r["median"] = float(m[1])
        if l.startswith("limit (tightest first)"):
            rows = True
            continue
        if rows:
            m = re.match(r"(.+?)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)$", l)
            if not m:
                rows = False
                continue
            r["limits"].append((m[1].strip(), float(m[2]), float(m[3]), float(m[4]), int(m[5])))
    return r


def margin(x):
    name, peak, lim, used, draw = x
    if name.startswith("C16"):
        return "%s %.1f mm (d%d)" % (
            name.split(",")[0].replace("C16 entry to ", "C16 to "),
            5000.0 / peak,
            draw,
        )
    return "%s %s / %s (d%d)" % (re.sub(r" \(.*\)$", "", name), ("%g" % peak), ("%g" % lim), draw)


def tight(r, n=3):
    rows = [x for x in r["limits"] if not x[0].startswith("drive force") and x[3] <= 100.0]
    return rows[:n]


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(os.path.splitext(f)[0] for f in os.listdir(D))
    print(
        "| record | command | within | faults by kind (draws) | three tightest margins | median s |"
    )
    print("|---|---|---|---|---|---|")
    allm = []
    for n in names:
        r = read(n)
        for x in tight(r, 99):
            allm.append((x[3], n, x))
        print(
            "| `%s` | `%s` | %d/%d | %s | %s | %.3f |"
            % (
                n,
                r["cmd"],
                r["within"],
                r["draws"],
                "; ".join(r["faults"]) or "none",
                "; ".join(margin(x) for x in tight(r)),
                r["median"],
            )
        )
    allm.sort(key=lambda a: -a[0])
    print(
        "\nTightest over all (% used): "
        + "; ".join("%s %s (%.1f %%)" % (n, margin(x), u) for u, n, x in allm[:5])
    )

    def rate(n):
        if not os.path.exists(os.path.join(D, n + ".txt")):
            return None
        r = read(n)
        return r["within"] / r["draws"] if "within" in r else None

    for k in (300, 215):
        d8, i9, i8 = rate("8_drive_%d" % k), rate("9_%d" % k), rate("8_%d" % k)
        if None in (d8, i9, i8):
            continue
        share = 2 * d8 + 4 * i9 + 4 * i8
        print(
            "reference row at %d kN/m: 2 x %.2f (drive 8s) + 4 x %.2f (9s) + 4 x %.2f (other 8s) = %.2f of 10"
            % (k, d8, i9, i8, share)
        )
