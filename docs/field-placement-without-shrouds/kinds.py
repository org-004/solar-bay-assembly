"""Task 523, R4: two fault counts on the same bays compared by type and by kind, with task 513's rule.

    python3 -I docs/field-placement-without-shrouds/kinds.py BEFORE AFTER

BEFORE and AFTER are `fault_count` records (a line a bay, its fault kinds last). For each kind (the
part of a bay's fault before ':': clearance, not_inserted, force_limit, ...; clearance and force limits split by
row) and each of the 9, the 8 and the mix: faults per 1,000 bays in each record and the difference
AFTER - BEFORE with its 95 % interval, paired by site (field_placement/count_rates.py's `paired`:
site-cluster standard error; never bay by bay). A bay with two kinds counts once in each; the total
row is count_rates.py's. Prints a Markdown table.
"""
import importlib.util
import os
import re
import sys

ROOT = os.getcwd()
spec = importlib.util.spec_from_file_location("count_rates", os.path.join(ROOT, "field_placement", "count_rates.py"))
CR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CR)

BAY = re.compile(r"^bay (\d+) (\d+) (\d) (\S+) (ok|fault) .* (\S+)$")


def kinds_of(token):
    if token == "-" or ":" not in token:
        return set()
    out = set()
    for k in token.split(","):
        head, _, rest = k.partition(":")
        out.add(head + ":" + rest if head in ("clearance", "force_limit") else head)
    return out


def read(path):
    """{(site, p, type): (fault 0/1, {kinds})}"""
    out = {}
    with open(path) as f:
        for line in f:
            m = BAY.match(line.rstrip("\n"))
            if m:
                key = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
                out[key] = (1 if m.group(5) == "fault" else 0, kinds_of(m.group(6)) if m.group(5) == "fault" else set())
    return out


def main(argv):
    if len(argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    a, b = read(argv[0]), read(argv[1])
    common = sorted(set(a) & set(b))
    kinds = sorted(set().union(*(a[k][1] for k in common), *(b[k][1] for k in common)))
    print("| kind | type | before per 1,000 | after per 1,000 | after - before (95 %, paired by site) | moved |")
    print("|---|---|---|---|---|---|")
    for kind in ["all"] + kinds:
        va = {k: (a[k][0] if kind == "all" else int(kind in a[k][1])) for k in common}
        vb = {k: (b[k][0] if kind == "all" else int(kind in b[k][1])) for k in common}
        for label, keys in CR.groups(common):
            fa, n, pa, _, _, _ = CR.rate(va, keys)
            fb, _, pb, _, _, _ = CR.rate(vb, keys)
            if fa == 0 and fb == 0:
                continue
            _, _, d, se, _, _ = CR.paired(va, vb, keys)
            lo, hi = d - CR.Z * se, d + CR.Z * se
            print("| %s | %s | %.1f (%d of %d) | %.1f (%d) | %+.1f (%+.1f..%+.1f) | %s |"
                  % (kind, label, 1e3 * pa, fa, n, 1e3 * pb, fb, 1e3 * d, 1e3 * lo, 1e3 * hi,
                     "yes" if lo > 0 or hi < 0 else "no"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
