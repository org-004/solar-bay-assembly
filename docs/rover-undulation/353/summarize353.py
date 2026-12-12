"""Task 353: the tables of README.md from the evidence files beside it (stdlib only).

    python3 -I docs/rover-undulation/353/summarize353.py

Reads r1/, lim9/, r3/ and sweeps/ here, and task 330's sweeps and undulation points
(docs/entry-tail/330/, the same field_placement/ code at c = 1.0 mm) for the c = 1.0 columns.
Each evidence file's first line is its placement_sweep command.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
E330 = os.path.join(HERE, "..", "..", "entry-tail", "330")


def read(path):
    with open(path) as f:
        return f.read().splitlines()


def sections(lines):
    """A --mix sweep prints two bays: split at '== bay N'; one bay otherwise."""
    cuts = [i for i, l in enumerate(lines) if l.startswith("== bay ")]
    if not cuts:
        return [lines]
    return [lines[a:b] for a, b in zip(cuts, cuts[1:] + [len(lines)])]


DRAW = re.compile(r"^draw (\d+): fails [0-9.]+ s gate '([^']*)'.*?P1-P7 ((?:[0-9.]+ ?){7})")


def failures(lines):
    """[(draw, cause, phase)]: a failed draw records no time for the phase it fails in, so the
    phase is the one after the last of P1-P7 with time spent (P6 the slide onto the neck); a
    gate found after P7 (e.g. 'inserted': the face more than 0.43 mm off its shoulder) is 'release'."""
    out = []
    for l in lines:
        m = DRAW.match(l)
        if m:
            t = [float(x) for x in m.group(3).split()]
            ph = max((i for i, x in enumerate(t) if x > 0), default=0) + 2
            out.append((int(m.group(1)), m.group(2), "P%d" % ph if ph <= 7 else "release"))
    return out


def within(lines):
    for l in lines:
        m = re.match(r"within every gate and every limit: (\d+) of (\d+)", l)
        if m:
            return int(m.group(1)), int(m.group(2))
    return None


def fails_text(lines):
    """Gate failures by draw, then draws within every gate but over a limit: the table names
    only each limit's peak draw, so the count of such draws is given beside it."""
    out = ["d%d %s (%s)" % x for x in failures(lines)]
    w = within(lines)
    over = (w[1] - w[0] - len(out)) if w else 0
    if over > 0:
        peaks = [
            "%s %s / %s d%s" % (n, p, lim, dr)
            for n, p, lim, u, dr in margins(lines, True)
            if float(p) > float(lim)
        ]
        out.append("%d over a limit (peak %s)" % (over, "; ".join(peaks)))
    return ", ".join(out) if out else "-"


def point(path):
    lines = read(path)
    w = within(lines)
    return lines, "%d/%d" % w if w else "?"


def r1_table():
    print("| c (mm) | dip (deg) | within | failures (draw, cause, phase) |")
    print("|---|---|---|---|")
    d = os.path.join(HERE, "r1")
    for f in sorted(os.listdir(d)):
        m = re.match(r"c([0-9.]+)_m([0-9.]+)\.txt$", f)
        if m:
            lines, w = point(os.path.join(d, f))
            print("| %s | -%s | %s | %s |" % (m.group(1), m.group(2), w, fails_text(lines)))


def lim9_table():
    print("| c (mm) | dip (deg) | within | failures (draw, cause, phase) |")
    print("|---|---|---|---|")
    d = os.path.join(HERE, "lim9")
    rows = []
    for f in os.listdir(d):
        m = re.match(r"c([0-9.]+)_m([0-9.]+)\.txt$", f)
        if m:
            rows.append((m.group(1), float(m.group(2)), f))
    for c, dip, f in sorted(rows):
        lines, w = point(os.path.join(d, f))
        print("| %s | -%.2f | %s | %s |" % (c, dip, w, fails_text(lines)))


def margins(sec, every=False):
    """The limits table, tightest first, less the drive force (the drive's own cap, at it by design)."""
    out, on = [], False
    for l in sec:
        if l.startswith("limit (tightest first)"):
            on = True
            continue
        if on:
            if l.startswith("within every"):
                break
            m = re.match(r"(.+?)\s{2,}([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(\d+)$", l)
            if m and (every or not m.group(1).startswith("drive force")):
                out.append((m.group(1).strip(), m.group(2), m.group(3), m.group(4), m.group(5)))
    return out


def grab(sec, pattern, default="?"):
    for l in sec:
        m = re.search(pattern, l)
        if m:
            return m.groups()
    return default


SWEEPS = [
    ("9", "300"),
    ("8", "300"),
    ("9", "150"),
    ("8", "150"),
    ("9", "200"),
    ("8", "200"),
    ("9", "400"),
    ("8", "400"),
    ("9", "500"),
    ("8", "500"),
]


def sweep_sec(d, bay, k, fmt="%s_%s.txt", mix="mix_300.txt"):
    if k == "300":
        for s in sections(read(os.path.join(d, mix))):
            if s[0].startswith("== bay %s" % bay):
                return s
        return None
    return read(os.path.join(d, fmt % (bay, k)))


P1IMU = os.path.join(HERE, "..", "..", "p1-imu", "sweeps")


def sweeps_table(rebased=False):
    print(
        "| sweep | c (mm) | within | median s | joint tilt med/max deg | net axial max N | latch engaged | latch window least mm | C16 piles / placed mm | three tightest (% used, draw) | failures |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for bay, k in SWEEPS:
        if rebased:  # main after task 388 (P1 from the entry's settle): 388's after-* at c = 1.0
            runs = (
                ("1.0", P1IMU, "after-%s-%s.txt", "after-mix.txt"),
                ("1.2", os.path.join(HERE, "sweeps_rebased"), "%s_%s.txt", "mix_300.txt"),
            )
        else:
            runs = (
                ("1.0", os.path.join(E330, "sweeps"), "%s_%s.txt", "mix_300.txt"),
                ("1.2", os.path.join(HERE, "sweeps"), "%s_%s.txt", "mix_300.txt"),
            )
        for c, d, fmt, mix in runs:
            try:
                s = sweep_sec(d, bay, k, fmt, mix)
            except FileNotFoundError:
                s = None
            if not s:
                print("| %s @ %s | %s | (not run) |||||||||" % (bay, k, c))
                continue
            w = within(s)
            med = grab(s, r"^seconds per bay placed \(arrival.*median ([0-9.]+)")[0]
            tilt = grab(s, r"^joint \(counted\): tilt median ([0-9.]+) max ([0-9.]+)")
            ax = grab(s, r"^net axial joint force, arrival.*?max (\d+) N")[0]
            lat = grab(s, r"^latch: engaged at release \(truth\) (\d+) of (\d+)")
            win = grab(s, r"^latch: window less offset at release median [0-9.]+ least ([0-9.]+)")[
                0
            ]
            c16 = grab(
                s, r"C16 \(>= 50 mm\) least to the piles ([0-9.]+) mm.*placed bay ([0-9.]+) mm"
            )
            top = "; ".join(
                "%s %s/%s %s%% d%s" % (n, p, lim, u, dr) for n, p, lim, u, dr in margins(s)[:3]
            )
            print(
                "| %s @ %s | %s | %d/%d | %s | %s / %s | %s | %s/%s | %s | %s / %s | %s | %s |"
                % (
                    bay,
                    k,
                    c,
                    w[0],
                    w[1],
                    med,
                    tilt[0],
                    tilt[1],
                    ax,
                    lat[0],
                    lat[1],
                    win,
                    c16[0],
                    c16[1],
                    top,
                    fails_text(s),
                )
            )


R3_POINTS = {
    "8": ["1", "2", "-0.25", "-0.5", "-0.75"],
    "9": ["0.75", "1.5", "-0.25", "-0.5", "-0.75"],
}


def r3_file(c, bay, top, crest):
    """Where a design-case point is: this task's r3/, its limit searches (pile top 1.47), or 330's."""
    cand = [os.path.join(HERE, "r3", "c%s_b%s_p%s_c%s.txt" % (c, bay, top, crest))]
    if top == "1.47" and crest.startswith("-"):
        dip = "%.2f" % -float(crest)
        cand.append(os.path.join(HERE, "r1" if bay == "8" else "lim9", "c%s_m%s.txt" % (c, dip)))
    if c == "1.0":
        cand.append(os.path.join(E330, "undulation", "und_b%s_p%s_c%s.txt" % (bay, top, crest)))
    for p in cand:
        if os.path.exists(p):
            return p
    return None


def r3_table(limits):
    print(
        "| bay | c (mm) | pile top m | crest/dip deg | within | failures (draw, cause, phase) | file |"
    )
    print("|---|---|---|---|---|---|---|")
    totals = {}
    for bay in ("9", "8"):
        for c in ("1.0", "1.2"):
            n_ok = n = 0
            for top in ("1.21", "1.47"):
                for crest in R3_POINTS[bay]:
                    if crest.startswith("-") and -float(crest) > limits[(bay, c)] + 1e-9:
                        continue
                    p = r3_file(c, bay, top, crest)
                    if not p:
                        print("| %s | %s | %s | %s | (not run) | | |" % (bay, c, top, crest))
                        continue
                    lines = read(p)
                    w = within(lines)
                    n_ok += w[0]
                    n += w[1]
                    print(
                        "| %s | %s | %s | %s | %d/%d | %s | %s |"
                        % (
                            bay,
                            c,
                            top,
                            crest,
                            w[0],
                            w[1],
                            fails_text(lines),
                            os.path.relpath(p, HERE),
                        )
                    )
            totals[(bay, c)] = (n_ok, n)
    print()
    print("| bay | c (mm) | dips to (deg) | within | success |")
    print("|---|---|---|---|---|")
    for (bay, c), (k, n) in totals.items():
        print(
            "| %s | %s | %.2f | %d/%d | %.1f %% |"
            % (bay, c, limits[(bay, c)], k, n, 100.0 * k / n if n else 0)
        )


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    # R3's dips run at 0.25 deg steps up to each bay's dip limit at that c (README).
    limits = {("8", "1.0"): 0.65, ("8", "1.2"): 0.75, ("9", "1.0"): 0.70, ("9", "1.2"): 0.70}
    for name, fn in (
        ("r1", r1_table),
        ("lim9", lim9_table),
        ("sweeps", sweeps_table),
        ("rebased", lambda: sweeps_table(True)),
        ("r3", lambda: r3_table(limits)),
    ):
        if which in ("all", name):
            print("## %s\n" % name)
            fn()
            print()


if __name__ == "__main__":
    main()
