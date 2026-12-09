#!/usr/bin/env python3
"""Task 402's R1 table from the committed plan extracts (plans/*.json.gz, made by run_probes.sh and
torque.py): each probe's s a module over the mix on two seeds against line N's on the same seeds,
the KR 210's worst torque ratio against its 0.86 / 0.88 limits, the steady stop's module-arm
busy / hold / idle, and a verdict.

  python3 -I docs/rover-cell-module-seconds/table.py [--check README.md]

--check exits 1 when a printed line is missing from the page.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plans  # noqa: E402
import gzip, json  # noqa: E401,E402

SEEDS = (1, 2)
CLOSED_S = 0.05      # the task: a lever that wins less a module is closed
GATE_S = 18.0
PROBES = [  # (probe, label, gate note: None when the torque decides it, else why it cannot be taken as is)
    ("light", "1. light pair gripper (58 kg, 392)", None),
    ("offaxis", "2. off-axis hold removed (ceiling: off-axis at 0.88)", "ceiling only: needs a take with no off-axis hold (both modules at once from side-by-side pallets: 387's pallets, out of scope)"),
    ("onetack", "3a. one tack a module (two a stop)", None),
    ("tack2", "3b. tacks 2.0 s (or let go 1.0 s into the tack)", "the 2.0 s tack is assumed (no maker publishes the tool's cycle, run 350): open only on a measured tack"),
    ("light_tack2", "1 + 3b", "as 3b"),
]


def name_of(probe, m8):
    return "rover_cell_line_n" + ("" if probe == "n" else "_" + probe) + ("_m8" if m8 else "")


def path(probe, m8, seed, kind=""):
    return os.path.join(HERE, "plans", "%s.s%d%s.json.gz" % (name_of(probe, m8), seed, kind))


def have(probe):
    return all(os.path.exists(path(probe, m8, s)) for m8 in (False, True) for s in SEEDS)


def mix(probe, seed):
    c9 = plans.cycle_s(plans.load(path(probe, False, seed)))
    c8 = plans.cycle_s(plans.load(path(probe, True, seed)))
    return c9, c8, 3 * (c9 + c8) / 51.0


def torque(probe):
    """Worst module-arm ratio off the axis (limit 0.86) and otherwise (0.88), both types, both seeds."""
    worst = {True: (0.0, ""), False: (0.0, "")}
    for m8 in (False, True):
        for s in SEEDS:
            p = path(probe, m8, s, ".torque")
            if not os.path.exists(p):
                return None
            with gzip.open(p, "rt") as f:
                for g in json.load(f)["segments"]:
                    if g["ratio"] > worst[g["off_axis"]][0]:
                        worst[g["off_axis"]] = (g["ratio"], "%s %s step %d%s s%d" % (
                            g["axis"], "m8" if m8 else "m9", g["step"], "", s))
    return worst


def fmt_torque(w):
    if w is None:
        return "not run", True
    ok = w[True][0] <= 0.86 + 5e-5 and w[False][0] <= 0.88 + 5e-5
    return "%.4f / 0.86 (%s); %.4f / 0.88 (%s)" % (w[True][0], w[True][1], w[False][0], w[False][1]), ok


def main(argv):
    out = []
    base = {s: mix("n", s) for s in SEEDS}
    out.append("| probe | seed | cycle 9 / 8, s | s a module (mix) | N same seed | change |")
    out.append("|---|---|---|---|---|---|")
    for s in SEEDS:
        c9, c8, m = base[s]
        out.append("| N (v55) | %d | %.2f / %.2f | %.3f | %.3f | +0.000 |" % (s, c9, c8, m, m))
    verdicts = []
    for probe, label, note in PROBES:
        if not have(probe):
            continue
        d = []
        for s in SEEDS:
            c9, c8, m = mix(probe, s)
            d.append(m - base[s][2])
            out.append("| %s | %d | %.2f / %.2f | %.3f | %.3f | %+.3f |" % (label, s, c9, c8, m, base[s][2], d[-1]))
        verdicts.append((probe, label, note, d))
    out.append("")
    out.append("| lever | change on seeds 1 / 2, s a module | mean | KR 210 worst ratio: off the axis; otherwise | verdict |")
    out.append("|---|---|---|---|---|")
    for probe, label, note, d in verdicts:
        tq, ok = fmt_torque(torque(probe))
        mean = sum(d) / len(d)
        if not ok and note is None:
            v = "closed: fails the torque gate"
        elif max(d) > -CLOSED_S:
            v = "closed: wins under %.2f s on a seed" % CLOSED_S
        elif note is None:
            v = "**open: %.2f s a module**" % -mean
        else:
            v = "open with %.2f s a module, %s" % (-mean, note)
        out.append("| %s | %s | %+.3f | %s | %s |" % (label, " / ".join("%+.3f" % x for x in d), mean, tq, v))
    out.append("")
    out.append("| probe (bay of 9, bay 1, stop 4, seed 1 / 2) | stop s | module arm busy / hold / idle, s |")
    out.append("|---|---|---|")
    for probe, label, _ in [("n", "N (v55)", None)] + PROBES:
        if not have(probe):
            continue
        st = [plans.steady_stop(plans.load(path(probe, False, s))) for s in SEEDS]
        out.append("| %s | %s | %s |" % (label, " / ".join("%.2f" % x[0] for x in st),
                                         " ; ".join("%.2f / %.2f / %.2f" % x[1:] for x in st)))
    text = "\n".join(out)
    print(text)
    if len(argv) == 3 and argv[1] == "--check":
        page_path = argv[2] if os.path.exists(argv[2]) else os.path.join(HERE, argv[2])
        with open(page_path) as f:
            page = f.read()
        missing = [l for l in out if l and l not in page]
        for l in missing:
            sys.stderr.write("missing from %s: %s\n" % (argv[2], l))
        return 1 if missing else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
