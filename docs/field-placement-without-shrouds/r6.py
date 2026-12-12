"""Task 523 (R6): the failing draws of the two cases 486 named (the 9 at 150 kN/m, the 9 onto the drive at 215),
by kind, before task 486 (464's records, the 1.40 m body, the Zivid), in 486 (J and F on) and now (523: J and F
off), from the sweeps' records; then the draws that fail now, each with its kind.

    python3 -I docs/field-placement-without-shrouds/r6.py      (from the repository's root; stdlib)

A draw fails a gate (`failed at '<gate>'`: not inserted, jammed, latch, timeout) or, placed, goes over a limit
row (`over its limit in N of 100 draws: <row>`); a draw can be over several rows, so the rows' counts may sum to
more than the failing draws.
"""
import os
import re

R = os.path.join("field_placement", "records")
CASES = {
    "9 at 150 kN/m": ("neck_default/9_150.txt", "rover486/9_150.txt", "rover523/9_150.txt"),
    "9 onto the drive at 215 kN/m": ("neck_default/9_drive_215.txt", "rover486/9_drive_215.txt",
                                     "rover523/9_drive_215.txt"),
}
WHEN = ("before 486 (464)", "486 (J, F on)", "523 (J, F off)")


def kinds(path):
    out, within, fails = {}, None, ""
    for line in open(os.path.join(R, path), encoding="utf-8"):
        m = re.match(r"within every gate and every limit: (\d+) of (\d+)", line)
        if m:
            within = int(m[1])
        m = re.match(r"failed at '(.*)': (\d+)", line)
        if m:
            out["gate: " + m[1]] = int(m[2])
        m = re.match(r"over its limit in (\d+) of \d+ draws: (.*)", line)
        if m:
            out["limit: " + re.sub(r"\s*\(.*$", "", m[2]).replace(" to piles, placed bay or drive, limit / least", "")] = int(m[1])
        if line.startswith("failures: "):
            fails = line[len("failures: "):].strip()
    return within, out, fails


def main():
    for case, paths in CASES.items():
        got = [kinds(p) for p in paths]
        print("## %s\n" % case)
        print("| kind | " + " | ".join(WHEN) + " |")
        print("|---|" + "---|" * len(WHEN))
        print("| within every gate and limit (of 100) | " + " | ".join(str(g[0]) for g in got) + " |")
        for k in sorted(set().union(*(g[1] for g in got))):
            print("| %s | %s |" % (k, " | ".join(str(g[1].get(k, 0)) for g in got)))
        print("\nfailing draws now (gate failures; draws over a limit row only are in the record's margins table):\n")
        print("    " + (got[2][2] or "none") + "\n")


if __name__ == "__main__":
    main()
