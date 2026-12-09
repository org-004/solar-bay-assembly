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

SEEDS = (1, 2, 3)   # 1 and 2 for every probe; 3 where planned (a lever near the seed noise)
CLOSED_S = 0.05      # the task: a lever that wins less a module is closed
GATE_S = 18.0
PROBES = [  # (probe, label, gate note: None when the torque decides it, else why it cannot be taken as is)
    ("light", "1. light pair gripper (58 kg, 392), N's 0.86 / 0.88", None),
    ("light87", "1'. light pair gripper, closed pair and empty at 0.87", None),
    ("offaxis", "2. off-axis hold removed (ceiling: off-axis at 0.88)", "ceiling only: needs a take with no off-axis hold (both modules at once from side-by-side pallets: 387's pallets, out of scope)"),
    ("onetack", "3a. one tack a module (two a stop)", None),
    ("tack2", "3b. tacks 2.0 s (or let go 1.0 s into the tack)", "the 2.0 s tack is assumed (no maker publishes the tool's cycle, run 350): open only on a measured tack"),
    ("light_tack2", "1 + 3b", "as 3b, and with lever 1 timed as N, which clips in physics on the bay of 8 (1 + 4's record): 1' (0.87) is the one to add to 3b"),
    ("wait", "4. module arm's wait pose lowered (j3 155 -> 140 deg)", None),
    ("light_wait", "1 + 4", None),
    ("light87_wait", "1' + 4", None),
]


def name_of(probe, m8):
    return "rover_cell_line_n" + ("" if probe == "n" else "_" + probe) + ("_m8" if m8 else "")


def path(probe, m8, seed, kind=""):
    return os.path.join(HERE, "plans", "%s.s%d%s.json.gz" % (name_of(probe, m8), seed, kind))


def seeds(probe):
    return [s for s in SEEDS if all(os.path.exists(path(p, m8, s)) for p in (probe, "n") for m8 in (False, True))]


def have(probe):
    return len(seeds(probe)) >= 2


def mix(probe, seed):
    c9 = plans.cycle_s(plans.load(path(probe, False, seed)))
    c8 = plans.cycle_s(plans.load(path(probe, True, seed)))
    return c9, c8, 3 * (c9 + c8) / 51.0


def torque(probe):
    """Worst module-arm ratio off the axis (limit 0.86) and otherwise (0.88), both types, both seeds."""
    worst = {True: (0.0, ""), False: (0.0, "")}
    for m8 in (False, True):
        for s in seeds(probe):
            p = path(probe, m8, s, ".torque")
            if not os.path.exists(p):
                return None
            with gzip.open(p, "rt") as f:
                for g in json.load(f)["segments"]:
                    if g["ratio"] > worst[g["off_axis"]][0]:
                        worst[g["off_axis"]] = (g["ratio"], "%s %s step %d%s s%d" % (
                            g["axis"], "m8" if m8 else "m9", g["step"], "", s))
    return worst


def physics_clips(probe):
    """Clips in the probe's physics records (physics/<name>.json), or None when it has none."""
    found, clips = False, []
    for m8 in (False, True):
        f = os.path.join(HERE, "physics", name_of(probe, m8) + ".json")
        if not os.path.exists(f):
            continue
        found = True
        with open(f) as fh:
            for st in record_steps(json.load(fh)):
                for j, x in enumerate(st["torque_ratio"][:6]):
                    if x >= 1.0:
                        clips.append("%s step %d j%d" % ("m8" if m8 else "m9", st["number"], j + 1))
    return sorted(set(clips)) if found else None


def fmt_torque(w):
    if w is None:
        return "not run", True
    ok = w[True][0] <= 0.86 + 5e-5 and w[False][0] <= 0.88 + 5e-5
    return "%.4f / 0.86 (%s); %.4f / 0.88 (%s)" % (w[True][0], w[True][1], w[False][0], w[False][1]), ok


def record_steps(node):
    if isinstance(node, dict):
        if isinstance(node.get("torque_ratio"), list) and "number" in node:
            yield node
        for v in node.values():
            yield from record_steps(v)
    elif isinstance(node, list):
        for v in node:
            yield from record_steps(v)


def physics_rows():
    """R3: the physics records (run_physics --bay 0 --write on the seed-1 plans) in physics/:
    the module arm's worst ratio and every clip (ratio 1.0, the servo's limit), as
    docs/rover-cell-line-n/record.py reads them."""
    d = os.path.join(HERE, "physics")
    out = ["| physics, bay 0, seed 1 | steps | module arm worst: ratio, joint, step | clips (any arm) |",
           "|---|---|---|---|"]
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        with open(os.path.join(d, f)) as fh:
            r = json.load(fh)
        seen, worst, clips = set(), (0.0, "", 0, ""), []
        for st in record_steps(r):
            key = (st.get("arm"), st["number"])
            if key in seen:
                continue
            seen.add(key)
            tr = st["torque_ratio"][:6]
            for j, x in enumerate(tr):
                if x >= 1.0:
                    clips.append("%s step %d j%d" % (st.get("arm"), st["number"], j + 1))
            if st.get("arm") == "module_arm" and max(tr) > worst[0]:
                j = max(range(6), key=lambda i: tr[i])
                worst = (max(tr), "j%d" % (j + 1), st["number"], st.get("what", ""))
        out.append("| %s | %d | %.4f %s, step %d (%s) | %s |" % (
            f[:-5], len(seen), worst[0], worst[1], worst[2], worst[3], "; ".join(clips) or "0"))
    return out


def main(argv):
    out = []
    base = {s: mix("n", s) for s in seeds("n")}
    out.append("| probe | seed | cycle 9 / 8, s | s a module (mix) | N same seed | change |")
    out.append("|---|---|---|---|---|---|")
    for s in seeds("n"):
        c9, c8, m = base[s]
        out.append("| N (v55) | %d | %.2f / %.2f | %.3f | %.3f | +0.000 |" % (s, c9, c8, m, m))
    verdicts = []
    for probe, label, note in PROBES:
        if not have(probe):
            continue
        d = []
        for s in seeds(probe):
            c9, c8, m = mix(probe, s)
            d.append(m - base[s][2])
            out.append("| %s | %d | %.2f / %.2f | %.3f | %.3f | %+.3f |" % (label, s, c9, c8, m, base[s][2], d[-1]))
        verdicts.append((probe, label, note, d))
    out.append("")
    out.append("| lever | change on each seed (1 / 2 / 3), s a module | mean | KR 210 worst ratio: off the axis; otherwise | verdict |")
    out.append("|---|---|---|---|---|")
    out.append("| N (v55), the base | 0 | 0 | %s | base |" % fmt_torque(torque("n"))[0])
    for probe, label, note, d in verdicts:
        tq, ok = fmt_torque(torque(probe))
        mean = sum(d) / len(d)
        clips = physics_clips(probe)
        if clips:
            v = "closed as timed: clips in physics (%s)" % ", ".join(clips)
        elif not ok and note is None:
            v = "closed: fails the torque gate"
        elif not ok and max(d) > -CLOSED_S:
            v = "closed: wins under %.2f s on a seed, and as planned it fails the 0.86 gate" % CLOSED_S
        elif max(d) > -CLOSED_S:
            v = "closed: wins under %.2f s on a seed" % CLOSED_S
        elif note is None:
            v = "**open: %.2f s a module**" % -mean
        else:
            v = "open with %.2f s a module, %s" % (-mean, note)
        out.append("| %s | %s | %+.3f | %s | %s |" % (label, " / ".join("%+.3f" % x for x in d), mean, tq, v))
    out.append("")
    out.append("| probe (bay of 9, bay 1, stop 4, seed 1 / 2 / 3) | stop s | module arm busy / hold / idle, s |")
    out.append("|---|---|---|")
    for probe, label, _ in [("n", "N (v55)", None)] + PROBES:
        if not have(probe):
            continue
        st = [plans.steady_stop(plans.load(path(probe, False, s))) for s in seeds(probe)]
        out.append("| %s | %s | %s |" % (label, " / ".join("%.2f" % x[0] for x in st),
                                         " ; ".join("%.2f / %.2f / %.2f" % x[1:] for x in st)))
    out.append("")
    out += physics_rows()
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
