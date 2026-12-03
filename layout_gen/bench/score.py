r"""score.py: the benchmark's score vector from the harness's CSV.

    python3 layout_gen/bench/score.py RUN_DIR/results.csv [--reps 10000]

Prints, for the public and the held-out sets apart (and the public anchors and
drawn sets apart again), four figures, each with a bootstrap 95 % interval
over sets (sets resampled with replacement, percentile interval, seeded):

  success_rate        valid sets / sets
  par2_wall_s         mean over sets of the generator's wall seconds, a set
                      that is not valid counting twice the cap (2 x 1,200 s)
  total_dollars       sum of the dollars the generator reported
  median_bay_time_s   median bay time (time model) of the valid layouts

It never folds them into one number. The held-out figure is the headline.
"""

import argparse
import csv
import random
import statistics
import sys

import harness

SEED = 20261203
GROUPS = [("public", lambda r: r["group"] == "public"),
          ("held-out", lambda r: r["group"] == "held-out"),
          ("public anchors", lambda r: r["group"] == "public" and r["tier"] == "anchor"),
          ("public drawn", lambda r: r["group"] == "public" and r["tier"] != "anchor")]


def success_rate(rows):
    return sum(r["valid"] == "1" for r in rows) / len(rows)


def par2_wall_s(rows, cap_s=harness.CAP_S):
    return statistics.fmean(float(r["wall_s"]) if r["valid"] == "1" else 2 * cap_s for r in rows)


def total_dollars(rows):
    return sum(float(r["dollars"]) for r in rows if r["dollars"] != "")


def median_bay_time_s(rows):
    bays = [float(r["bay_time_s"]) for r in rows if r["valid"] == "1" and r["bay_time_s"] != ""]
    return statistics.median(bays) if bays else None


MEASURES = [("success_rate", success_rate, "%.3f"), ("par2_wall_s", par2_wall_s, "%.1f"),
            ("total_dollars", total_dollars, "%.4f"), ("median_bay_time_s", median_bay_time_s, "%.1f")]


def bootstrap(rows, f, reps, rng):
    """The 2.5 and 97.5 percentiles of f over resamples of rows; None if f
    has no value in any resample."""
    got = []
    for _ in range(reps):
        v = f([rows[rng.randrange(len(rows))] for _ in rows])
        if v is not None:
            got.append(v)
    if not got:
        return None
    got.sort()
    return got[int(0.025 * (len(got) - 1))], got[int(0.975 * (len(got) - 1))]


def score(rows, reps=10000):
    """{group: (n, {measure: (value, interval)})} for each group with rows."""
    out = {}
    for name, keep in GROUPS:
        sub = [r for r in rows if keep(r)]
        if not sub:
            continue
        figures = {}
        for m, f, _ in MEASURES:
            rng = random.Random(SEED)
            figures[m] = (f(sub), bootstrap(sub, f, reps, rng))
        out[name] = (len(sub), figures)
    return out


def text(result):
    lines = ["%-15s %4s  %s" % ("sets", "n", "  ".join("%-30s" % m for m, _, _ in MEASURES))]
    for name, (n, figures) in result.items():
        cells = []
        for m, _, fmt in MEASURES:
            v, ci = figures[m]
            if v is None:
                cells.append("%-30s" % "-")
            else:
                c = (fmt % v) + (" [%s, %s]" % (fmt % ci[0], fmt % ci[1]) if ci else "")
                cells.append("%-30s" % c)
        lines.append("%-15s %4d  %s" % (name, n, "  ".join(cells)))
    return "\n".join(line.rstrip() for line in lines) + "\n"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("csv")
    ap.add_argument("--reps", type=int, default=10000)
    a = ap.parse_args(argv)
    with open(a.csv, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("score.py: %s has no rows" % a.csv)
    missing = [r["set"] for r in rows if r["dollars"] == ""]
    sys.stdout.write(text(score(rows, a.reps)))
    if missing:
        print("sets without a dollar figure (no sidecar; counted invalid): %s" % " ".join(missing))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
