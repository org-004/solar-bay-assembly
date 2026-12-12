"""Task 501: the band's verdicts and joint peaks by step, and the judged quantities' flips.

    python3 -I compare.py STEP=[BAND_RECORD:]CACHE ...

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
NAMES += [
    "face_gap_mm",
    "hole_spread_mm",
    "penetration_mm",
    "latch_engaged",
    "latch_held",
    "latch_depth_mm",
    "latch_offset_mm",
    "latch_window_mm",
    "release_s",
]
LIMIT = {"axial": 1500.0, "drive": 2500.0}
JUDGED = (
    ["raw", "cfc60"]
    + ["avg%dms" % w for w in (1, 2, 5, 10, 20)]
    + ["lp%dHz" % c for c in (1000, 300, 100, 30)]
)


# placement_limits.h's rows (the cache's order) and their limits. The strokes, the travel, the
# roll and the swivel (rows 7-10, 12-14) are left out: no band bay comes near them at any step
# (checked: the verdicts below equal the band records' at every step that has one).
ROWS = {
    0: ("axial", 1500.0),
    1: ("X_near", 3000.0),
    2: ("X_far", 3000.0),
    3: ("Z_near", 3000.0),
    4: ("Z_far", 3000.0),
    5: ("drive", 2500.0),
    6: ("roll_torque", 1500.0),
    11: ("cradle_low", 100.0),
    15: ("c16_piles", 100.0),
    16: ("c16_placed", 100.0),
}


def read_cache(path):
    """{(site, bay, type): the outcome's gate, limit values and signals}."""
    out = {}
    for line in open(path):
        w = line.split()
        if not w or w[0] != "bay" or "sig" not in w:
            continue
        key = (int(w[1]), int(w[2]), int(w[3]))
        i = w.index("sig")
        n = int(w[i + 1])
        sig = dict(zip(NAMES, map(float, w[i + 2 : i + 2 + n])))
        sig["cpu"] = float(w[w.index("cpu") + 1]) if "cpu" in w else -1
        sig["gate"] = "" if w[4] == "1" else w[5]
        sig["values"] = [float(w[9 + 2 * k]) for k in range(17)]
        sig["drive_stage"] = int(w[10 + 2 * 5])
        out[key] = sig
    return out


def read_band(path):
    """The band record's verdict a bay ({key: ok})."""
    out, key = {}, None
    for line in open(path):
        m = re.match(r"bay (\d+) (\d+) (\d) ", line)
        if m:
            key = tuple(int(x) for x in m.groups())
        m = re.match(r"  at [0-9.]+ ms: (ok|fault) ", line)
        if m and key:
            out[key] = m.group(1) == "ok"
            key = None
    return out


def verdict(sig, judged):
    """The kinds of a bay with the axial and the drive's force judged on `judged`."""
    kinds = set()
    if sig["gate"]:
        kinds.add("gate:" + sig["gate"])
    for k, (name, limit) in ROWS.items():
        v = sig["values"][k]
        if judged != "raw" and name in LIMIT:
            v = sig[name + "_" + judged]
            if (
                name == "drive" and sig["drive_stage"] == 0
            ):  # the peak was the entry's traction: it stays
                v = max(v, sig["values"][5])
        if v > limit:
            kinds.add(name)
    return kinds


def main(argv):
    runs = []
    for a in argv:
        label, rest = a.split("=", 1)
        band, cache = rest.split(":", 1) if ":" in rest else ("", rest)
        c = read_cache(cache)
        if band:  # the verdicts here equal the band record's
            b = read_band(band)
            bad = [k for k in c if k in b and b[k] != (not verdict(c[k], "raw"))]
            print("%s: %d bays, %d verdicts differ from %s" % (label, len(c), len(bad), band))
        runs.append((label, c))
    keys = set(runs[0][1])
    for _, c in runs:
        keys &= set(c)
    keys = sorted(keys)
    print("bays in every run: %d" % len(keys))
    print(
        "\nCPU-s a placement:",
        ", ".join("%s %.1f" % (l, sum(c[k]["cpu"] for k in keys) / len(keys)) for l, c in runs),
    )
    kinds = sorted({k for _, c in runs for key in keys for k in verdict(c[key], "raw")})
    print("\nfaults by kind (each step's raw peak, as the count judges since 414):\n")
    print("| kind | " + " | ".join(l + " ms" for l, _ in runs) + " |")
    print("|---|" + "---|" * len(runs))
    for k in kinds:
        print(
            "| %s | " % k
            + " | ".join(str(sum(k in verdict(c[key], "raw") for key in keys)) for _, c in runs)
            + " |"
        )
    print(
        "| **bays faulted** | "
        + " | ".join(str(sum(bool(verdict(c[key], "raw")) for key in keys)) for _, c in runs)
        + " |"
    )
    print("\npeaks: median over the bays; |change| to the next step median / p90 / max:")
    for q in (
        "axial_raw",
        "axial_cfc60",
        "axial_avg10ms",
        "drive_raw",
        "drive_cfc60",
        "face_gap_mm",
        "latch_depth_mm",
        "latch_offset_mm",
    ):
        med = [sorted(c[k][q] for k in keys)[len(keys) // 2] for _, c in runs]
        parts = []
        for (la, ca), (lb, cb) in zip(runs, runs[1:]):
            d = sorted(abs(ca[k][q] - cb[k][q]) for k in keys)
            parts.append(
                "%s->%s %.3g / %.3g / %.3g" % (la, lb, d[len(d) // 2], d[int(0.9 * len(d))], d[-1])
            )
        print("  %-16s median %s; %s" % (q, " ".join("%.4g" % m for m in med), "; ".join(parts)))
    print("\nfaults and flips by what the joint's forces are judged on:\n")
    print(
        "| judged on | "
        + " | ".join("faults " + l for l, _ in runs)
        + " | "
        + " | ".join("flips %s->%s" % (a[0], b[0]) for a, b in zip(runs, runs[1:]))
        + " |"
    )
    print("|---|" + "---|" * (2 * len(runs) - 1))
    for j in JUDGED:
        f = [sum(bool(verdict(c[k], j)) for k in keys) for _, c in runs]
        flips = [
            sum(bool(verdict(ca[k], j)) != bool(verdict(cb[k], j)) for k in keys)
            for (_, ca), (_, cb) in zip(runs, runs[1:])
        ]
        print(
            "| %s | " % j
            + " | ".join(map(str, f))
            + " | "
            + " | ".join("%d (sqrt %.1f)" % (x, math.sqrt(f[i + 1])) for i, x in enumerate(flips))
            + " |"
        )
    # Flips of each kind between consecutive steps (raw judging): a kind present at one step, not the other.
    print("\nkinds gained / lost between consecutive steps (raw):")
    for (la, ca), (lb, cb) in zip(runs, runs[1:]):
        gl = {}
        for k in keys:
            va, vb = verdict(ca[k], "raw"), verdict(cb[k], "raw")
            for x in va - vb:
                gl.setdefault(x, [0, 0])[1] += 1
            for x in vb - va:
                gl.setdefault(x, [0, 0])[0] += 1
        print(
            "  %s -> %s: %s"
            % (la, lb, ", ".join("%s +%d -%d" % (x, g, l) for x, (g, l) in sorted(gl.items())))
        )
    (la, ca), (lb, cb) = runs[-2], runs[-1]
    print(
        "\nverdicts that flip between %s and %s ms (raw judging): face gap mm, axial raw / CFC 60 N"
        % (la, lb)
    )
    for k in keys:
        va, vb = verdict(ca[k], "raw"), verdict(cb[k], "raw")
        if bool(va) != bool(vb):
            print(
                "  site %d bay %d type %d: %s -> %s; gap %.3f -> %.3f; axial %.0f -> %.0f / %.0f -> %.0f"
                % (
                    k
                    + (
                        ",".join(sorted(va)) or "ok",
                        ",".join(sorted(vb)) or "ok",
                        ca[k]["face_gap_mm"],
                        cb[k]["face_gap_mm"],
                        ca[k]["axial_raw"],
                        cb[k]["axial_raw"],
                        ca[k]["axial_cfc60"],
                        cb[k]["axial_cfc60"],
                    )
                )
            )
    for l, c in runs:
        for q in ("axial", "drive"):
            fails = [c[k] for k in keys if c[k][q + "_raw"] > LIMIT[q]]
            if fails:
                lo = sorted(x[q + "_longest_s"] * 1e3 for x in fails)
                print(
                    "%s ms: %s past %.0f N on %d bays; the longest stretch past it median %.3f ms, p90 %.3f, max %.3f;"
                    " CFC 60 past it on %d"
                    % (
                        l,
                        q,
                        LIMIT[q],
                        len(fails),
                        lo[len(lo) // 2],
                        lo[int(0.9 * len(lo))],
                        lo[-1],
                        sum(x[q + "_cfc60"] > LIMIT[q] for x in fails),
                    )
                )


if __name__ == "__main__":
    main(sys.argv[1:])
