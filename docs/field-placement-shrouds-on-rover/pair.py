"""Task 486 (R5): the count on the envelope's rover paired bay by bay with task 414's record, over the bays
both counted (the first N of each type on the same seed): faults per 1,000 by type and by kind, before and
after, and every bay whose verdict changed.
  python3 -I docs/field-placement-shrouds-on-rover/pair.py BEFORE AFTER     (from the root; stdlib)
BEFORE is 414's record (git show 8b08602d:field_placement/records/fault_count.txt), AFTER this task's.
"""

import collections, sys


def read(path):
    got = {}
    for l in open(path, encoding="utf-8"):
        f = l.split()
        if len(f) >= 12 and f[0] == "bay" and f[5] in ("ok", "fault"):
            kinds = [] if f[11] == "-" else [k.split(":")[0] for k in f[11].split(",")]
            got[(int(f[1]), int(f[2]), f[3])] = {
                "case": f[4],
                "fault": f[5] == "fault",
                "s": float(f[6]),
                "kinds": kinds,
                "gate": f[10],
                "tight": "%s %s %%" % (f[8], f[9]),
            }
    return got


def main():
    before, after = read(sys.argv[1]), read(sys.argv[2])
    keys = sorted(set(before) & set(after))
    print(
        "bays paired: %d (%s)"
        % (
            len(keys),
            ", ".join("%s %d" % (t, sum(1 for k in keys if k[2] == t)) for t in ("9", "8")),
        )
    )
    print("\n| type | bays | faults before | per 1,000 | faults after | per 1,000 |")
    print("|---|---|---|---|---|---|")
    for t in ("9", "8", "mix"):
        ks = [k for k in keys if t == "mix" or k[2] == t]
        b = sum(before[k]["fault"] for k in ks)
        a = sum(after[k]["fault"] for k in ks)
        print(
            "| %s | %d | %d | %.1f | %d | %.1f |"
            % (t, len(ks), b, 1000.0 * b / len(ks), a, 1000.0 * a / len(ks))
        )
    print("\n| kind | type | before per 1,000 | after per 1,000 |")
    print("|---|---|---|---|")
    for t in ("9", "8"):
        ks = [k for k in keys if k[2] == t]
        cb, ca = collections.Counter(), collections.Counter()
        for k in ks:
            cb.update(set(before[k]["kinds"]))
            ca.update(set(after[k]["kinds"]))
        for kind in sorted(set(cb) | set(ca)):
            print(
                "| %s | %s | %.1f | %.1f |"
                % (kind, t, 1000.0 * cb[kind] / len(ks), 1000.0 * ca[kind] / len(ks))
            )
    changed = [k for k in keys if before[k]["fault"] != after[k]["fault"]]
    print(
        "\nverdicts changed: %d (fault -> ok %d, ok -> fault %d)"
        % (
            len(changed),
            sum(before[k]["fault"] for k in changed),
            sum(after[k]["fault"] for k in changed),
        )
    )
    print("\n| site | bay | type | case | before | after |")
    print("|---|---|---|---|---|---|")
    for k in changed:

        def v(r):
            return "fault: %s" % ",".join(r["kinds"]) if r["fault"] else "ok (%s)" % r["tight"]

        print(
            "| %d | %d | %s | %s | %s | %s |"
            % (k[0], k[1], k[2], after[k]["case"], v(before[k]), v(after[k]))
        )
    mixed = [k for k in keys if before[k]["case"] != after[k]["case"]]
    if mixed:
        print("\nwarning: %d bays drew a different case (the seeds differ)" % len(mixed))


main()
