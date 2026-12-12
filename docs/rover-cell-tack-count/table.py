#!/usr/bin/env python3
"""R3's table (task 454): each tack pattern's count, its 95 % Poisson interval, the tacked
stage's faults apart, and its seconds a module over the mix on two planner seeds.

  python3 -I docs/rover-cell-tack-count/table.py NAME=RECORD.json[:S1,S2] ...   (from the root)

RECORD: a count's record (count_faults --out or --write). S1,S2: the mix's seconds a module on
seeds 1 and 2 (else read from the seed files in this directory and the plans' cards).
Standard library only: the exact (Garwood) interval from the chi-square quantiles by bisection.
"""

import json
import math
import sys


def gammainc_lower(a, x):
    """Regularised lower incomplete gamma P(a, x), by series or continued fraction."""
    if x <= 0:
        return 0.0
    if x < a + 1:
        term = 1.0 / a
        total = term
        n = a
        for _ in range(10000):
            n += 1
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return total * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1 / d if abs(d) > 1e-300 else 1e300
        c = b + an / c if abs(c) > 1e-300 else b + an * 1e300
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return 1.0 - math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi2_quantile(p, k):
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = (lo + hi) / 2
        if gammainc_lower(k / 2.0, mid / 2.0) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def interval(n):
    lo = 0.0 if n == 0 else chi2_quantile(0.025, 2 * n) / 2
    hi = chi2_quantile(0.975, 2 * (n + 1)) / 2
    return lo, hi


def main(argv):
    print(
        "| pattern | modules | faults | per 1,000 | 95 % interval | tacked stage (kinds) | per 1,000 | "
        "s a module, seed 1 / 2 |"
    )
    print("|---|---|---|---|---|---|---|---|")
    for arg in argv[1:]:
        name, rest = arg.split("=", 1)
        path, _, secs = rest.partition(":")
        r = json.load(open(path))
        m = r["modules"]
        n = r["faults_total"]
        tack = {k["kind"]: k["faults"] for k in r["by_kind"] if k["kind"].startswith("tack_")}
        nt = sum(tack.values())
        lo, hi = interval(n)
        tlo, thi = interval(nt)
        kinds = ", ".join("%s %d" % (k, v) for k, v in sorted(tack.items())) or "none"
        print(
            "| %s | %d | %d | %.1f | %.1f-%.1f | %d (%s) | %.1f (%.1f-%.1f) | %s |"
            % (
                name,
                m,
                n,
                1000.0 * n / m,
                1000.0 * lo / m,
                1000.0 * hi / m,
                nt,
                kinds,
                1000.0 * nt / m,
                1000.0 * tlo / m,
                1000.0 * thi / m,
                secs.replace(",", " / ") or "-",
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
