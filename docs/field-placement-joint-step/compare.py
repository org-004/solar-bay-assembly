"""Task 501: the band's verdicts and joint peaks by step, and the judged quantities' flips.

    python3 -I compare.py STEP=BAND_RECORD:CACHE ... [--subset]

Each STEP is a label (the step from P6 on, ms); BAND_RECORD is `fault_count --band`'s record at
that step (its kinds a bay), CACHE its `--cache` file (the joint's signals a bay, joint_signal.h).
Prints faults by kind and step, the verdicts that flip between consecutive steps, and the same
for each judged quantity: the net axial and the drive's force raw (as the count judges them
since 414), through a moving average of 1-20 ms and through a 2-stage low-pass of 30-1,000 Hz and through SAE J211's CFC 60.
"""
import math
import re
import sys

NAMES = []
for s in ("axial", "drive"):
    NAMES += [s + "_" + q for q in ("raw", "over_s", "longest_s", "over_Ns")]
    NAMES += [s + "_avg%dms" % w for w in (1, 2, 5, 10, 20)]
    NAMES += [s + "_lp%dHz" % c for c in (1000, 300, 100, 30)]
    NAMES += [s + "_cfc60", s + "_cfc60_longest_s"]
LIMIT = {"axial": 1500.0, "drive": 2500.0}
JUDGED = ["raw", "cfc60"] + ["avg%dms" % w for w in (1, 2, 5, 10, 20)] + ["lp%dHz" % c for c in (1000, 300, 100, 30)]


def read_band(path):
    out, key = {}, None
    for line in open(path):
        m = re.match(r"bay (\d+) (\d+) (\d) ", line)
        if m:
            key = tuple(int(x) for x in m.groups())
            continue
        m = re.match(r"  at [0-9.]+ ms: (ok|fault) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$", line)
        if m and key:
            kinds = set() if m.group(7) == "-" else set(m.group(7).split(","))
            out[key] = {"ok": m.group(1) == "ok", "kinds": kinds, "s": float(m.group(2)), "gate": m.group(6)}
            key = None
    return out


def read_cache(path):
    out = {}
    for line in open(path):
        w = line.split()
        if not w or w[0] != "bay" or "sig" not in w:
            continue
        key = (int(w[1]), int(w[2]), int(w[3]))
        i = w.index("sig")
        n = int(w[i + 1])
        sig = dict(zip(NAMES, map(float, w[i + 2:i + 2 + n])))
        sig["cpu"] = float(w[w.index("cpu") + 1]) if "cpu" in w else -1
        sig["face_gap"] = None
        out[key] = sig
    return out


def verdict(b, sig, judged):
    """The kinds of a bay with the axial and the drive's force judged on `judged`."""
    kinds = set(b["kinds"])
    if judged != "raw":
        for q in ("axial", "drive"):
            kinds.discard("force_limit:" + q)
            if sig[q + "_" + judged] > LIMIT[q]:
                kinds.add("force_limit:" + q)
    return kinds


def main(argv):
    runs = []
    for a in argv:
        label, rest = a.split("=", 1)
        band, cache = rest.split(":", 1)
        runs.append((label, read_band(band), read_cache(cache)))
    keys = set(runs[0][1])
    for _, b, c in runs:
        keys &= set(b) & set(c)
    keys = sorted(keys)
    print("bays in every run: %d" % len(keys))
    print("\nCPU-s a placement:", ", ".join("%s %.1f" % (l, sum(c[k]["cpu"] for k in keys) / len(keys)) for l, _, c in runs))
    # Faults by kind and step (raw: the count's judging).
    kinds = sorted({k for _, b, _ in runs for key in keys for k in b[key]["kinds"]})
    print("\n| kind | " + " | ".join(l for l, _, _ in runs) + " |")
    print("|---|" + "---|" * len(runs))
    for k in kinds:
        print("| %s | " % k + " | ".join(str(sum(k in b[key]["kinds"] for key in keys)) for _, b, _ in runs) + " |")
    print("| **bays faulted** | " + " | ".join(str(sum(bool(b[key]["kinds"]) or not b[key]["ok"] for key in keys))
                                          for _, b, _ in runs) + " |")
    # Peaks of the judged quantities: median and max |change| between consecutive steps.
    print("\nraw peaks, |change| between consecutive steps (median / p90 / max, N):")
    for q in ("axial_raw", "drive_raw", "axial_cfc60", "drive_cfc60", "axial_avg10ms"):
        for (la, _, ca), (lb, _, cb) in zip(runs, runs[1:]):
            d = sorted(abs(ca[k][q] - cb[k][q]) for k in keys)
            print("  %-14s %s -> %s: %.0f / %.0f / %.0f" % (q, la, lb, d[len(d) // 2], d[int(0.9 * len(d))], d[-1]))
    # Flips per judged quantity.
    print("\n| judged on | " + " | ".join("faults " + l for l, _, _ in runs) + " | " +
          " | ".join("flips %s->%s" % (a[0], b[0]) for a, b in zip(runs, runs[1:])) + " |")
    print("|---|" + "---|" * (2 * len(runs) - 1))
    for j in JUDGED:
        f = [sum(bool(verdict(b[k], c[k], j)) for k in keys) for _, b, c in runs]
        flips = [sum(bool(verdict(ba[k], ca[k], j)) != bool(verdict(bb[k], cb[k], j)) for k in keys)
                 for (_, ba, ca), (_, bb, cb) in zip(runs, runs[1:])]
        print("| %s | " % j + " | ".join(map(str, f)) + " | " +
              " | ".join("%d (sqrt %.1f)" % (x, math.sqrt(f[i + 1])) for i, x in enumerate(flips)) + " |")
    # Flips between the two finest steps, by kind, on the count's judging and on each.
    (la, ba, ca), (lb, bb, cb) = runs[-2], runs[-1]
    print("\nverdicts that flip between %s and %s ms (raw judging):" % (la, lb))
    for k in keys:
        va, vb = verdict(ba[k], ca[k], "raw"), verdict(bb[k], cb[k], "raw")
        if bool(va) != bool(vb):
            print("  site %d bay %d type %d: %s -> %s; axial raw %.0f -> %.0f, avg10 %.0f -> %.0f" %
                  (k + (",".join(sorted(va)) or "ok", ",".join(sorted(vb)) or "ok",
                        ca[k]["axial_raw"], cb[k]["axial_raw"], ca[k]["axial_avg10ms"], cb[k]["axial_avg10ms"])))
    # Durations past the limit (R2), at the finest step.
    for q in ("axial", "drive"):
        fails = [cb[k] for k in keys if cb[k][q + "_raw"] > LIMIT[q]]
        if fails:
            lo = sorted(x[q + "_longest_s"] * 1e3 for x in fails)
            tot = sorted(x[q + "_over_s"] * 1e3 for x in fails)
            print("\n%s past %.0f N at %s ms: %d bays; longest stretch median %.3f ms, p90 %.3f, max %.3f; "
                  "time past in all median %.3f ms, max %.3f" %
                  (q, LIMIT[q], lb, len(fails), lo[len(lo) // 2], lo[int(0.9 * len(lo))], lo[-1],
                   tot[len(tot) // 2], tot[-1]))


if __name__ == "__main__":
    main(sys.argv[1:])
