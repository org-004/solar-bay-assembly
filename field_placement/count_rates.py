"""The fault count's rates with their scatter, and the rule that says whether two counts differ (task 513, R3).

    python3 field_placement/count_rates.py RECORD [RECORD_B] [--sites A:B]

RECORD is a `fault_count` record (`field_placement/records/fault_count.txt`'s form: a line a bay,
`bay site bay-of-row type case ok|fault ...`). One record: its faults per 1,000 by type and over the
mix, each with its 95 % interval. Two records: each one's rate on the bays they share, and the
difference B - A with its 95 % interval; `moved` when the interval excludes zero.

The rule, and why (docs/field-placement-fault-count/README.md, "Comparing two counts"):

- Never bay by bay. The joint's verdicts are chaotic in the draw (task 501): a 1e-4 change in one
  sensor's noise flips a bay's verdict as often as halving the step. A count is a sample of bays,
  each faulting with its own probability; the rate is what is compared.
- The bays of one site are not independent: they share its tyres, ground and sensing, and the 9 and
  the 8 are placed on the same draw. So the interval is taken over sites (clusters), not bays:
  for one count, f_s faults of n_s bays at site s, p = F / N,
  var(p) = S / (S - 1) * sum_s (f_s - p n_s)^2 / N^2.
- Two counts on the same bays (the same seed and sites, a change to the scene, the judging or the
  step): the difference is paired by site, d_s = f_s(B) - f_s(A) on the common bays,
  d = sum d_s / N, var(d) = S / (S - 1) * sum_s (d_s - d n_s)^2 / N^2. Pairing removes the draws'
  spread; the chaotic flips stay in it, as they must.
- Two counts on different bays: var = var(p_A) + var(p_B).
- 95 %: 1.96 standard errors. The binomial standard error sqrt(p (1 - p) / N) is printed beside,
  with the ratio of the measured one to it.

`--sites A:B` keeps the bays of sites A to B-1 only. Exit 0; 2 on a wrong argument or an unread record.
"""

import math
import re
import sys

BAY = re.compile(r"^bay (\d+) (\d+) (\d) (\S+) (ok|fault) ")
Z = 1.96


def read(path, sites=None):
    """{(site, p, type): 1 if a fault else 0} of a record's bay lines."""
    out = {}
    with open(path) as f:
        for line in f:
            m = BAY.match(line)
            if not m:
                continue
            s, p, t = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if sites and not sites[0] <= s < sites[1]:
                continue
            out[(s, p, t)] = 1 if m.group(5) == "fault" else 0
    return out


def by_site(v, keys):
    sums = {}
    for k in keys:
        f, n = sums.get(k[0], (0, 0))
        sums[k[0]] = (f + v[k], n + 1)
    return sums


def rate(v, keys):
    """(faults, bays, p, site-cluster se, binomial se, sites)."""
    keys = list(keys)
    n = len(keys)
    if n == 0:
        return 0, 0, 0.0, 0.0, 0.0, 0
    f = sum(v[k] for k in keys)
    p = f / n
    sums = by_site(v, keys)
    s = len(sums)
    var = (
        s / (s - 1) * sum((fs - p * ns) ** 2 for fs, ns in sums.values()) / n**2
        if s > 1
        else float("nan")
    )
    return f, n, p, math.sqrt(var), math.sqrt(p * (1 - p) / n), s


def paired(a, b, keys):
    """(gained, lost, d, site-cluster se of d, McNemar's se of d, sites) of B - A on the same bays."""
    keys = list(keys)
    n = len(keys)
    gained = sum(1 for k in keys if b[k] and not a[k])
    lost = sum(1 for k in keys if a[k] and not b[k])
    d = (gained - lost) / n
    sums = {}
    for k in keys:
        ds, ns = sums.get(k[0], (0, 0))
        sums[k[0]] = (ds + b[k] - a[k], ns + 1)
    s = len(sums)
    var = (
        s / (s - 1) * sum((ds - d * ns) ** 2 for ds, ns in sums.values()) / n**2
        if s > 1
        else float("nan")
    )
    mcnemar = math.sqrt(max((gained + lost) / n - d * d, 0) / max(n - 1, 1))
    return gained, lost, d, math.sqrt(var), mcnemar, s


def groups(keys):
    keys = sorted(keys)
    return [
        ("9", [k for k in keys if k[2] == 9]),
        ("8", [k for k in keys if k[2] == 8]),
        ("mix", keys),
    ]


def one(name, v):
    for label, keys in groups(v):
        f, n, p, se, binom, s = rate(v, keys)
        if n == 0:
            continue
        print(
            "rate %s %-3s %4d of %4d: %7.2f per 1,000, 95 %% %.2f..%.2f (se %.2f over %d sites; binomial %.2f, x%.2f)"
            % (
                name,
                label,
                f,
                n,
                1e3 * p,
                1e3 * (p - Z * se),
                1e3 * (p + Z * se),
                1e3 * se,
                s,
                1e3 * binom,
                se / binom if binom > 0 else float("nan"),
            )
        )


def two(a, b):
    common = set(a) & set(b)
    if common:
        print("the same bays: %d (A has %d, B %d); paired by site" % (len(common), len(a), len(b)))
        for label, keys in groups(common):
            if not keys:
                continue
            fa, n, pa, _, _, _ = rate(a, keys)
            fb, _, pb, _, _, _ = rate(b, keys)
            g, l, d, se, mcn, s = paired(a, b, keys)
            lo, hi = d - Z * se, d + Z * se
            print(
                "diff %-3s B - A = %+.2f per 1,000 (A %.2f, B %.2f on %d bays), 95 %% %+.2f..%+.2f; flips %d "
                "(%.2f %% of bays: %d gained, %d lost); se %.2f over %d sites (McNemar %.2f); %s"
                % (
                    label,
                    1e3 * d,
                    1e3 * pa,
                    1e3 * pb,
                    n,
                    1e3 * lo,
                    1e3 * hi,
                    g + l,
                    100.0 * (g + l) / n,
                    g,
                    l,
                    1e3 * se,
                    s,
                    1e3 * mcn,
                    "moved" if lo > 0 or hi < 0 else "not moved",
                )
            )
        return
    print("no bays in common: independent counts")
    for label, ka in groups(a):
        kb = [k for k in b if label == "mix" or str(k[2]) == label]
        _, na, pa, sa, _, _ = rate(a, ka)
        _, nb, pb, sb, _, _ = rate(b, kb)
        if na == 0 or nb == 0:
            continue
        d, se = pb - pa, math.sqrt(sa * sa + sb * sb)
        lo, hi = d - Z * se, d + Z * se
        print(
            "diff %-3s B - A = %+.2f per 1,000 (A %.2f of %d, B %.2f of %d), 95 %% %+.2f..%+.2f; %s"
            % (
                label,
                1e3 * d,
                1e3 * pa,
                na,
                1e3 * pb,
                nb,
                1e3 * lo,
                1e3 * hi,
                "moved" if lo > 0 or hi < 0 else "not moved",
            )
        )


def main(argv):
    paths, sites = [], None
    i = 0
    while i < len(argv):
        if argv[i] == "--sites" and i + 1 < len(argv) and re.fullmatch(r"\d+:\d+", argv[i + 1]):
            sites = tuple(int(x) for x in argv[i + 1].split(":"))
            i += 2
        elif not argv[i].startswith("--"):
            paths.append(argv[i])
            i += 1
        else:
            paths = []
            break
    if not 1 <= len(paths) <= 2:
        sys.stderr.write(__doc__.split("\n\n")[1] + "\n")
        return 2
    try:
        counts = [read(p, sites) for p in paths]
    except OSError as e:
        sys.stderr.write("count_rates: %s\n" % e)
        return 2
    for name, v in zip("AB", counts):
        if not v:
            sys.stderr.write("count_rates: no bay lines in %s\n" % paths["AB".index(name)])
            return 2
        one(name, v)
    if len(counts) == 2:
        two(*counts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
