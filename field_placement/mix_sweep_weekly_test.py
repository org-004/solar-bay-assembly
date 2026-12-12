"""records/mix_sweep.txt equal to a fresh run (task 200), in shards (run 245).

The record is what the KPI placed_ok reads (kpi/field_placement.py): placement_sweep --mix
--sweep 100 --seed 1, each type's `measure sweep` line (draws counted, within every limit,
median and p95 seconds). One process for the 200 placements of the two types took over an
hour (about 41 CPU s a placement, 8,200 CPU s), the 3600 s limit of one test on a 4-vCPU
runner. records/mix_sweep_draws.txt holds the same sweep a draw a line (`measure draw bay B
i N counts C within W s S`, from `--each`), and this test, in TEST_TOTAL_SHARDS Bazel shards,
runs shard K's slice of the draws (`--first`, `--sweep`, one thread: the shards are the
parallelism) and compares each draw with its line. So every draw is still compared with the
record; the draw lines of the record are checked once, by shard 0, to merge into
mix_sweep.txt's `measure sweep` lines (the same Quantile as placement_sweep.cc: sorted,
index min(n - 1, floor(q n))).

After a change to the placement, rewrite both records from the root of the repository with

    bazel run --config=opt //field_placement:placement_sweep -- --mix --sweep 100 \\
        > field_placement/records/mix_sweep.txt
    bazel run --config=opt //field_placement:placement_sweep -- --mix --sweep 100 --each \\
        | grep '^measure draw ' > field_placement/records/mix_sweep_draws.txt

Run by Bazel in the runfiles tree (weekly, bazel/weekly.bzl).
"""

import os
import re
import subprocess
import sys

RECORDS = os.path.join("field_placement", "records")
DRAW = re.compile(r"measure draw bay (\d) i (\d+) counts (\d) within (\d) s ([0-9.]+)$")
SWEEP = re.compile(r"measure sweep bay (\d) draws (\d+) seed (\d+) ")


def lines(text, prefix):
    return [l for l in text.splitlines() if l.startswith(prefix)]


def quantile(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0.0


def merged(draws, n, seed, bay):
    """The `measure sweep` line the draw lines of one bay type add up to."""
    mine = [d for d in draws if d[0] == bay]
    sec = [d[4] for d in mine if d[2]]
    return "measure sweep bay %d draws %d seed %d counted %d within %d median_s %.4f p95_s %.4f" % (
        bay,
        n,
        seed,
        len(sec),
        sum(d[3] for d in mine),
        quantile(sec, 0.5),
        quantile(sec, 0.95),
    )


def parse(line):
    m = DRAW.match(line)
    return (
        int(m.group(1)),
        int(m.group(2)),
        int(m.group(3)),
        int(m.group(4)),
        float(m.group(5)),
        line,
    )


def touch(name):
    path = os.environ.get(name)
    if path:
        open(path, "ab").close()


def main():
    touch("TEST_SHARD_STATUS_FILE")
    shard = int(os.environ.get("TEST_SHARD_INDEX", "0"))
    shards = int(os.environ.get("TEST_TOTAL_SHARDS", "1"))
    with open(os.path.join(RECORDS, "mix_sweep.txt"), encoding="utf-8") as f:
        want = lines(f.read(), "measure sweep ")
    with open(os.path.join(RECORDS, "mix_sweep_draws.txt"), encoding="utf-8") as f:
        rec_lines = lines(f.read(), "measure draw ")
    m = SWEEP.match(want[0]) if want else None
    if not m or not all(DRAW.match(l) for l in rec_lines):
        print("FAIL: the records have no measure sweep or measure draw lines")
        return 1
    n, seed = int(m.group(2)), int(m.group(3))
    rec = [parse(l) for l in rec_lines]
    bad = []
    if sorted((d[0], d[1]) for d in rec) != sorted((b, i) for b in (9, 8) for i in range(n)):
        bad.append(
            "mix_sweep_draws.txt does not hold draws 0..%d of bays 9 and 8, once each" % (n - 1)
        )
    if shard == 0:
        for b, w in zip((9, 8), want):
            got = merged(rec, n, seed, b)
            if got != w:
                bad.append("the draw lines merge to\n  %s\nbut mix_sweep.txt has\n  %s" % (got, w))
    lo, hi = shard * n // shards, (shard + 1) * n // shards
    if hi > lo and not bad:
        p = subprocess.run(
            [
                os.path.join("field_placement", "placement_sweep"),
                "--mix",
                "--sweep",
                str(hi - lo),
                "--first",
                str(lo),
                "--seed",
                str(seed),
                "--threads",
                "1",
                "--each",
            ],
            stdout=subprocess.PIPE,
            text=True,
        )
        got = {(d[0], d[1]): d[5] for d in map(parse, lines(p.stdout, "measure draw "))}
        if p.returncode != 0:
            bad.append("placement_sweep exit %d" % p.returncode)
        for d in rec:
            if lo <= d[1] < hi and got.get((d[0], d[1])) != d[5]:
                bad.append(
                    "draw %d of bay %d: the record\n  %s\na fresh run\n  %s"
                    % (d[1], d[0], d[5], got.get((d[0], d[1])))
                )
        if len(got) != 2 * (hi - lo):
            bad.append("%d draw lines from the fresh run, %d expected" % (len(got), 2 * (hi - lo)))
    if bad:
        print(
            "FAIL (shard %d of %d, draws %d..%d):\n%s" % (shard, shards, lo, hi - 1, "\n".join(bad))
        )
        return 1
    print("mix_sweep_weekly_test: shard %d of %d ok (draws %d..%d)" % (shard, shards, lo, hi - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
