"""Task 492: the sample, drawn from the committed frames by the rule below (written before any share was computed).

    python3 -I docs/site-typical/sample.py          prints the sample and writes sample.csv

The rule: in each country, systematic sampling with probability proportional to MW: the frame sorted by state (US) or
NEM region (AU) and then by id, laid end to end by MW; n points at a fixed step (total MW / n) from a random start
drawn by Python's random.Random(492).uniform(0, step) (US first, then AU, from the same generator); each point picks
the plant whose MW it falls in. n = 24 (US) and 8 (AU), more than R1's 20 and 6, so that a plant that cannot be run
does not cut the sample below them. Each draw stands for the same MW (the step), so the draws' plain median and
quartiles are the MW-weighted ones of the frame, and the sort by state spreads the draws over the states by their MW
(an implicit stratification). A plant drawn twice is listed twice.
"""

import csv
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
N = {"US": 24, "AU": 8}
SEED = 492


def draw(rows, n, rng, mw):
    total = sum(float(r[mw]) for r in rows)
    step = total / n
    u = rng.uniform(0, step)
    out, acc, i = [], 0.0, 0
    for k in range(n):
        p = u + k * step
        while acc + float(rows[i][mw]) <= p:
            acc += float(rows[i][mw])
            i += 1
        out.append(dict(rows[i], draw=k + 1, step_mw=round(step, 1), point_mw=round(p, 1)))
    return out, total, step


def main():
    rng = random.Random(SEED)
    res = []
    for c, fn, mw in (("US", "us_frame.csv", "mw_ac"), ("AU", "au_frame.csv", "mw")):
        rows = list(csv.DictReader(open(os.path.join(HERE, fn))))
        s, total, step = draw(rows, N[c], rng, mw)
        print(
            "%s: %d plants, %.0f MW in the frame; %d draws, a step of %.1f MW"
            % (c, len(rows), total, N[c], step)
        )
        for r in s:
            res.append(
                dict(
                    country=c,
                    draw=r["draw"],
                    id=r["id"],
                    name=r["name"],
                    state=r.get("state") or r.get("region"),
                    mw=r[mw],
                    year=r.get("year") or r.get("full_commercial_use"),
                    lat=r.get("lat", ""),
                    lon=r.get("lon", ""),
                    step_mw=r["step_mw"],
                    source=r["source"],
                )
            )
    with open(os.path.join(HERE, "sample.csv"), "w", newline="\n") as f:
        w = csv.DictWriter(f, list(res[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(
            "%s %2d %-14s %-45s %-5s %7s %s"
            % (r["country"], r["draw"], r["id"], r["name"][:45], r["state"], r["mw"], r["year"])
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
