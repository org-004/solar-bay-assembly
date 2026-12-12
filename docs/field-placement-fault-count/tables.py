"""Task 414: the figures' tables of docs/field-placement-fault-count/README.md from the
committed records (field_placement/records/fault_count*.txt). Standard library only:

    python3 docs/field-placement-fault-count/tables.py   (from the repository's root)
"""

import os
import re
import sys

REC = os.path.join("field_placement", "records")


def read(name):
    with open(os.path.join(REC, name), encoding="utf-8") as f:
        return f.read()


def main():
    c = read("fault_count.txt")
    out = []
    out.append(
        "| bays | counted | faults | per 1,000 | need a person | recovered | mean s a bay placed |"
    )
    out.append("|---|---|---|---|---|---|---|")
    for t in ("9", "8"):
        m = re.search(
            r"^measure faults type %s bays (\d+) faulted (\d+) per_1000 ([0-9.]+) person (\d+) "
            r"recovered (\d+) placed (\d+) placed_s ([0-9.]+)" % t,
            c,
            re.M,
        )
        b, f, p, pe, r, pl, s = m.groups()
        out.append(
            "| %s modules | %s | %s | %.1f | %s | %s | %.3f |"
            % (t, b, f, float(p), pe, r, float(s))
        )
    m = re.search(
        r"^measure faults mix bays (\d+) faulted (\d+) per_1000 ([0-9.]+) person (\d+) "
        r"person_share ([0-9.]+) recovered (\d+) placed_s ([0-9.]+)",
        c,
        re.M,
    )
    b, f, p, pe, sh, r, s = m.groups()
    out.append(
        "| **mix** | %s | %s | **%.1f** | %s (%.2f %%) | %s | %.3f |"
        % (b, f, float(p), pe, 100 * float(sh), r, float(s))
    )
    out.append("")
    out.append("| case (both types) | bays | faults, per 1,000 | need a person | mean s |")
    out.append("|---|---|---|---|---|")
    for name, rest in re.findall(
        r"^  (\w+)\s+(.*)$", c[c.index("by case") : c.index("measure faults type")], re.M
    ):
        m = re.match(
            r"(\d+) of (\d+): (?:([0-9.]+) per 1,000|fewer than 3 in \d+ \(95 %\), under [0-9.]+ per 1,000)"
            r"; needs a person (\d+); mean ([0-9.]+) s",
            rest,
        )
        f, b, p, pe, s = m.groups()
        out.append(
            "| %s | %s | %s, %s | %s | %s |" % (name, b, f, p or "fewer than 3 in %s" % b, pe, s)
        )
    out.append("")
    out.append(
        "| rank | cause (kind, which gate or limit) | bays (9 / 8) | recovered / a person | phases | cases |"
    )
    out.append("|---|---|---|---|---|---|")
    for i, m in enumerate(
        re.finditer(
            r"^cause (.+?)\s+(\d+) \(9: (\d+), 8: (\d+); recovered (\d+), a person (\d+)\); "
            r"drew out: (.*?); cases: (.*?); phases: (.*)$",
            c,
            re.M,
        )
    ):
        key, n, n9, n8, rec, per, drew, cases, phases = m.groups()
        out.append(
            "| %d | %s | %s (%s / %s) | %s / %s | %s | %s |"
            % (i + 1, key, n, n9, n8, rec, per, phases, cases)
        )
    out.append("")
    out.append("Tightest margins among the bays within every limit (the drive's force left out):")
    out.append("")
    for line in re.findall(r"^margin (.*)$", c, re.M):
        out.append("- " + line)
    try:
        band = read("fault_count_band.txt")
        out.append("")
        out.append("R3b: " + re.search(r"^band: (.*)$", band, re.M).group(1))
        out.append("")
        for line in re.findall(r"^band change (.*)$", band, re.M):
            out.append("- " + line)
    except OSError:
        pass
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
