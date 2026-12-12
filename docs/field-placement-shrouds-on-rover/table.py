"""Task 486 (R5): the sweeps of field_placement/records/rover486/ (the landed tree: 1.29 m body, J and F on
the carriage, the PRO S) beside task 464's of field_placement/records/neck_default/ (the same commands and
seeds on the 1.40 m rover without shrouds): within every limit, the median seconds with the entry, the faults
by kind, the three tightest margins and their draws (the drive's force left out: the entry drives at its
2.5 kN traction by design), and each failing draw with its cause (R8).
  python3 -I docs/field-placement-shrouds-on-rover/table.py      (from the root; stdlib)
"""

import os, re, sys

AFTER = os.path.join("field_placement", "records", "rover486")
BEFORE = os.path.join("field_placement", "records", "neck_default")
NAMES = [
    "9_150",
    "8_150",
    "9_200",
    "8_200",
    "9_300",
    "8_300",
    "9_400",
    "8_400",
    "9_500",
    "8_500",
    "9_215",
    "8_215",
    "9_drive_215",
    "8_drive_215",
    "9_drive_300",
    "8_drive_300",
]


def read(d, name):
    path = os.path.join(d, name + ".txt")
    if not os.path.exists(path):
        return None
    t = open(path, encoding="utf-8").read().splitlines()
    r = {"cmd": t[0][2:], "faults": [], "limits": [], "failures": "", "shrouds": "", "entry": ""}
    rows = False
    for l in t:
        m = re.match(r"within every gate and every limit: (\d+) of (\d+)", l)
        if m:
            r["within"], r["draws"] = int(m[1]), int(m[2])
        m = re.match(r"over its limit in (\d+) of \d+ draws: (.*)", l)
        if m:
            r["faults"].append("%s %s" % (re.sub(r" \(.*\)$", "", m[2]), m[1]))
        m = re.match(r"failed at '(.*)': (\d+)", l)
        if m:
            r["faults"].append("%s %s" % (m[1], m[2]))
        m = re.match(r"seconds per bay placed with the entry.*median ([\d.]+)", l)
        if m:
            r["median"] = float(m[1])
        if l.startswith("failures: "):
            r["failures"] = l[len("failures: ") :]
        if l.startswith("shrouds (C16") and not r["shrouds"]:
            r["shrouds"] = l
        if l.startswith("shrouds in the entry") and not r["entry"]:
            r["entry"] = l
        if l.startswith("limit (tightest first)"):
            rows = True
            continue
        if rows:
            m = re.match(r"(.+?)\s+([-\d.e+]+)\s+([-\d.e+]+)\s+([-\d.e+]+)\s+(\d+)$", l)
            if not m:
                rows = False
                continue
            r["limits"].append((m[1].strip(), float(m[2]), float(m[3]), float(m[4]), int(m[5])))
    return r


def margin(x):
    name, peak, lim, used, draw = x
    if name.startswith("C16 shroud"):
        if used >= 1000:  # least 0: the part meets the obstacle (shroud_clearance.cc)
            return "%s in contact (d%d)" % (name.split(" to ")[0], draw)
        return "%s %.0f %% of its C16 (d%d)" % (name.split(" to ")[0], used, draw)
    if name.startswith("C16"):
        return "%s %.1f mm (d%d)" % (
            name.split(",")[0].replace("C16 entry to ", "C16 to "),
            5000.0 / peak,
            draw,
        )
    return "%s %s / %s (d%d)" % (re.sub(r" \(.*\)$", "", name), ("%g" % peak), ("%g" % lim), draw)


def tight(r, n=3):
    return [x for x in r["limits"] if not x[0].startswith("drive force")][:n]


if __name__ == "__main__":
    print(
        "| sweep | within before | within after | median s before | after | faults after (draws) | three tightest margins after |"
    )
    print("|---|---|---|---|---|---|---|")
    for n in NAMES:
        a, b = read(AFTER, n), read(BEFORE, n)
        if a is None or "within" not in a:
            print(
                "| `%s` | %s | not run | | | | |"
                % (n, "%d/%d" % (b["within"], b["draws"]) if b else "-")
            )
            continue
        print(
            "| `%s` | %s | **%d/%d** | %s | %.3f | %s | %s |"
            % (
                n,
                "%d/%d" % (b["within"], b["draws"]) if b else "-",
                a["within"],
                a["draws"],
                "%.3f" % b["median"] if b else "-",
                a["median"],
                "; ".join(a["faults"]) or "none",
                "; ".join(margin(x) for x in tight(a)),
            )
        )
    print(
        "\nEach failing draw and its cause (draw(gate)), the shrouds' tightest moment over the draws:"
    )
    for n in NAMES:
        a = read(AFTER, n)
        if a is None:
            continue
        print("\n- `%s`: %s" % (n, a["failures"] or "none failed"))
        for x in a["limits"]:
            if x[0].startswith("C16 shroud"):
                print("  - %s" % margin(x))
        if a["entry"]:
            print("  - first draw's entry: %s" % a["entry"].split(": ", 1)[1])
