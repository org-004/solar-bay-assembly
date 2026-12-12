"""fault_count's shards merged write the record one run writes, byte for byte (task 501, R5).

A count can be split across runs and machines: `fault_count ... --shard A:B --cache FILE`
places the bays of sites A to B-1 only (and their sites' sensing) and keeps their outcomes in
FILE, writing no record; `fault_count ... --merge FILE --merge FILE ...` (the same other flags)
reads the shards' outcomes, places nothing, and writes the record. This test counts a few bays
(the north row end of two sites, the 8 only, at 0.1 ms throughout so that it stays small: the
step does not enter the bookkeeping) once in one run and once as two shards and a merge, and
compares the two records. The shards are counted independently, so the test also shows that
one seed run twice gives the same record. Task 513: each cache line keeps the net axial and drive
values on every judging, so the shards' caches merged with `--judge raw` must give, byte for byte, the
record of a run judged on raw peaks (`--judge raw`) that placed the bays itself: the default judging
(the masts' frame) and the raw one come from the same placements. Run by Bazel in the runfiles tree.
"""

import os
import re
import subprocess
import sys
import tempfile
import threading

COUNT = os.path.join("field_placement", "fault_count")
FLAGS = [
    "--bays",
    "20",
    "--case",
    "row_end_north",
    "--type",
    "8",
    "--dt",
    "0.1",
    "--contact-dt",
    "0",
]


def run(args):
    p = subprocess.run([COUNT] + FLAGS + args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("fault_count %s: exit %d\n%s" % (" ".join(args), p.returncode, p.stderr[-2000:]))


def main():
    tmp = os.environ.get("TEST_TMPDIR") or tempfile.mkdtemp()
    whole = os.path.join(tmp, "whole.txt")
    merged = os.path.join(tmp, "merged.txt")
    shards = [os.path.join(tmp, "shard%d.cache" % k) for k in range(2)]
    jobs = [threading.Thread(target=run, args=(["--threads", "2", "--record", whole],))]
    jobs += [
        threading.Thread(
            target=run,
            args=(["--threads", "1", "--shard", "%d:%d" % (k, k + 1), "--cache", shards[k]],),
        )
        for k in range(2)
    ]
    raw_whole, raw_merged = os.path.join(tmp, "raw_whole.txt"), os.path.join(tmp, "raw_merged.txt")
    jobs.append(
        threading.Thread(
            target=run, args=(["--judge", "raw", "--threads", "1", "--record", raw_whole],)
        )
    )
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
    for s in shards:
        if not os.path.exists(s):
            sys.exit("no shard written: " + s)
    run(["--merge", shards[0], "--merge", shards[1], "--record", merged])
    a, b = open(whole, "rb").read(), open(merged, "rb").read()
    bays = {
        tuple(l.split()[1:4]) for l in a.decode().splitlines() if re.match(r"bay \d+ \d+ \d ", l)
    }
    if {b[0] for b in bays} != {"0", "1"}:
        sys.exit("expected bays of sites 0 and 1, got %s" % sorted(bays))
    if a != b:
        sys.exit(
            "the merged record differs from the one run's:\n%s\n----\n%s" % (a.decode(), b.decode())
        )
    if b"judged on its mean over 22.9 ms" not in a:
        sys.exit("the default record is not judged on the masts' frame:\n" + a.decode()[:600])
    run(["--judge", "raw", "--merge", shards[0], "--merge", shards[1], "--record", raw_merged])
    ra, rb = open(raw_whole, "rb").read(), open(raw_merged, "rb").read()
    if ra != rb:
        sys.exit(
            "the shards judged again on raw peaks differ from a raw run:\n%s\n----\n%s"
            % (ra.decode(), rb.decode())
        )
    # A merge that lacks a shard places nothing and fails.
    p = subprocess.run(
        [COUNT] + FLAGS + ["--merge", shards[0], "--record", os.path.join(tmp, "part.txt")],
        capture_output=True,
        text=True,
    )
    if p.returncode == 0:
        sys.exit("a merge of one shard of two wrote a record")
    print(
        "fault_count_shard_test: %d bays, one run and two shards merged give the same %d bytes; judged again on raw "
        "peaks, the same %d bytes as a raw run" % (len(bays), len(a), len(ra))
    )


if __name__ == "__main__":
    main()
