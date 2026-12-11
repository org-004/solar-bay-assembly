#!/usr/bin/env python3
"""Task 521's tables, from the saved count texts in counts/ (standard library only).

    python3 -I docs/rover-cell-assumed-spreads/tables.py          # print the tables
    python3 -I docs/rover-cell-assumed-spreads/tables.py --check  # exit 0 when README.md holds them

The counts (README.md, "How it was counted") are of the held line
rover_cell_line_q_shaded_dock_seat_rails_hover_held, 153 modules, look miss 0
(every look_miss_* row scaled to 0):
  counts/s1_base.txt            the count's text, seed 1 (margins, look sweep, look target)
  counts/s1_cases.txt           SBA_CASES reruns of the same count (count_cases.patch)
  counts/s1_pallet_cases.txt    the same for the opened pallets' stacks (rows only they read)
  counts/s1_sensitivity.json.gz --sensitivity, seed 1 (R1)
  counts/s2_sensitivity.json.gz --sensitivity-rows of R1's active rows, seed 2 (R5)
"""
import csv
import gzip
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTS = os.path.join(HERE, "counts")
TABLE = os.path.join(HERE, "..", "..", "rover_cell", "faults", "disturbances.csv")
MULTIPLES = [1.5, 2, 3, 5]
MODULES = 153
LOOK_KINDS = ("look_retried", "look_missed")  # The table's look rates; at 0 in every count here.

# What would measure each quantity that R4 ranks (and the R2 rows' own sources).
MEASURE = {
    "look_miss": "bench test: the six looks on galvanised and anodised parts in shade, tries in sequence "
                 "(sensing.md: 0 misses in 27,273 tries shows 0.011 % at 95 %)",
    "cup_friction_wet": "bench test: an SAXM 100 cup on wet module glass, pull to slip (or a Schmalz datum for that cup on wet glass)",
    "nut_arm_error": "bench test: the nut arm's socket against a located nut, repeated (KR 10's path error at the nut)",
    "wind_gust": "not a bench: the cell's stop speed (the table cuts gusts at 12 m/s; 500 counted 0 with every gust "
                 "fixed at 12) and a site survey of gusts at 10 m",
}


def opener(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def rows():
    with open(TABLE, newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def parse_cases(path):
    """Each case: total, faults by kind, grip need, margins {check: (value, limit, room, where)}."""
    out, cur = {}, None
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("case "):
                name = line[5:].rsplit(" ", 1)[0]
                cur = out[name] = {"total": 0, "kinds": {}, "margins": {}, "need": None}
            elif line.startswith("  total "):
                cur["total"] = int(line.split()[1])
            elif line.startswith("  kind "):
                _, k, n = line.split()
                cur["kinds"][k] = int(n)
            elif line.startswith("  grip need "):
                p = line.split()
                cur["need"] = (float(p[2]), float(p[4]), float(p[6]))
            elif line.startswith("  margin "):
                check, value, limit, room, where = line[9:].split("|", 4)
                cur["margins"][check] = (float(value), float(limit), float(room), where)
    return out


def kinds_text(kinds):
    kinds = {k: n for k, n in kinds.items() if k not in LOOK_KINDS and n}
    return ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "none"


def total(kinds):
    return sum(n for k, n in kinds.items() if k not in LOOK_KINDS)


def per1000(n):
    return f"{1000.0 * n / MODULES:.1f}"


def fmt_k(k):
    return f"{k:g}x"


def sensitivity_table(path, title, only=None):
    if not os.path.exists(path):
        return [f"({title}: {os.path.basename(path)} not counted)"], []
    with opener(path) as f:
        rec = json.load(f)
    nominal = {k["kind"]: k["faults"] for k in rec["by_kind"]}
    n0 = total(nominal)
    lines = [f"{title}: nominal {n0} in {rec['modules']} (seed {rec['seed']}; {kinds_text(nominal)})", "",
             "| row | basis | enters | at half | at twice | at 0 |", "|---|---|---|---|---|---|"]
    table, active, quiet = rows(), [], []
    for s in rec["sensitivity"]:
        if only is not None and s["row"] not in only:
            continue
        half, twice, zero = s["at_half"], s["at_twice"], s["at_zero"]
        strip = lambda d: {k: n for k, n in d.items() if k not in LOOK_KINDS and n}
        if strip(half) == strip(nominal) and strip(twice) == strip(nominal):
            quiet.append(s["row"])
            continue
        active.append(s["row"])
        r = table[s["row"]]
        cell = lambda d: f"{total(d)} ({kinds_text(d)})"
        lines.append(f"| {s['row']} | {r['basis']} | {r['enters']} | {cell(half)} | {cell(twice)} | {cell(zero)} |")
    if not active:
        lines.append("| (none) | | | | | |")
    if only is not None:
        lines += ["", f"Counted again and changing nothing at this seed: {', '.join(quiet) or 'none'}."]
    else:
        lines += ["", f"{len(quiet)} rows counted at half and twice change nothing"
                  f" ({sum(1 for s in rec['sensitivity'] if s['physics'] and s['row'] in quiet)} of them rerun in physics)."]
    return lines, active


def pallet_lines(pc):
    """The rows the opened pallets' stacks read (not in --sensitivity): half and twice."""
    base = pc.get("P:module_lean*1") or pc.get("P:wind_gust*1")
    if base is None:
        return ["(pallet stacks not counted)"]
    out = [f"Pallet stacks (task 487's physics; `--sensitivity` does not rerun them): nominal {base['total']} "
           f"({kinds_text(base['kinds'])})", "",
           "| row | basis | at half | at twice |", "|---|---|---|---|"]
    table = rows()
    for r in ("module_lean", "pallet_tilt", "wind_gust"):
        h, t = pc.get(f"P:{r}*0.5"), pc.get(f"P:{r}*2")
        if h is None or t is None:
            continue
        out.append(f"| {r} | {table[r]['basis']} | {h['total']} ({kinds_text(h['kinds'])}) | "
                   f"{t['total']} ({kinds_text(t['kinds'])}) |")
    return out


def consumed(zero, one):
    """The check whose least room the row takes most of at 1x: (check, room at 0, room at 1, limit, value)."""
    best = None
    for check, (v1, lim, r1, _) in one["margins"].items():
        if check not in zero["margins"]:
            continue
        r0 = zero["margins"][check][2]
        d = r0 - r1
        if d > 1e-9 and (best is None or d > best[0]):
            best = (d, check, r0, r1, lim, v1)
    return best


def r2_table(cases, pc):
    table = rows()
    ours = [i for i, r in table.items() if r["basis"] == "ours"]
    lines = ["| row | spread | enters | first fault at | faults there | at 5x | margin it takes at 1x: least room 0x -> 1x (5x), of limit |",
             "|---|---|---|---|---|---|---|"]
    found = {}
    for rid in ours:
        r = table[rid]
        kind = r["enters"].split(":")[0]
        spread = f"{r['spread']} {r['unit']} {r['distribution']}"
        p = "P:" if rid in ("module_lean", "pallet_tilt") else ""
        src = pc if p else cases
        one = src.get(f"{p}module_lean*1" if p else "module_outline*1")
        if f"{p}{rid}*5" in src:
            first, there = "none up to 5x", "-"
            for k in MULTIPLES:
                c = src[f"{p}{rid}*{k:g}"]
                if c["total"] > 0:
                    first, there = fmt_k(k), f"{c['total']} ({kinds_text(c['kinds'])})"
                    found[rid] = (k, c["total"], c["kinds"])
                    break
            c5 = src[f"{p}{rid}*5"]
            at5 = f"{c5['total']}"
            b = consumed(src[f"{p}{rid}*0"], one)
            r5 = c5["margins"].get(b[1], (0, 0, float("nan")))[2] if b else None
            take = (f"{b[1]}: {b[2]:.4f} -> {b[3]:.4f} (5x {r5:.4f}) of {b[4]:g}" if b else "no check's least room moves")
            where = "pallet stack" if src is pc else kind
            lines.append(f"| {rid} | {spread} | {where}:{r['enters'].split(':')[-1]} | {first} | {there} | {at5} | {take} |")
        elif rid.startswith("look_miss_"):
            lines.append(f"| {rid} | {spread} | {r['enters']} | R3 (rate, not a spread) | - | - | - |")
        elif rid == "wind_direction":
            lines.append(f"| {rid} | {spread} | {r['enters']} | a direction: the whole circle at 1x, no multiple | - | - | - |")
        elif kind == "corrected":
            lines.append(f"| {rid} | {spread} | {r['enters']} | taken out by its look, never drawn: enters no check | - | - | - |")
        elif kind == "left_out" or r["distribution"] == "none":
            lines.append(f"| {rid} | {spread} | {r['enters']} | not in the count (left out / no spread) | - | - | - |")
        else:
            lines.append(f"| {rid} | {spread} | {r['enters']} | not counted | - | - | - |")
    return lines, found


def friction_lines(cases):
    pts = []
    for name, c in cases.items():
        m = re.fullmatch(r"(glass_wet=1;)?cup_friction_wet=(-?[0-9.]+)", name)
        if m:
            mu = round(0.25 + float(m.group(2)), 4)
            pts.append((mu, bool(m.group(1)), c["total"], c["need"]))
    if not pts:
        return ["(friction sweep not counted)"], None
    mus = sorted({p[0] for p in pts}, reverse=True)
    get = {(p[0], p[1]): p for p in pts}
    lines = ["| wet cup friction (fixed) | grip_slip, wet bays as drawn | per 1,000 | every bay wet | per 1,000 |",
             "|---|---|---|---|---|"]
    first = None
    for mu in mus:
        a, b = get.get((mu, False)), get.get((mu, True))
        lines.append(f"| {mu:.3f} | {a[2]} | {per1000(a[2])} | {b[2]} | {per1000(b[2])} |")
        if first is None and a[2] > 0:
            first = mu
    need = cases["module_outline*1"]["need"]
    clean = min(mu for mu in mus if mu > first and get[(mu, False)][2] == 0 and get[(mu, True)][2] == 0)
    at = lambda mu: get[(mu, False)][2]
    lines += ["", f"Worst friction need over the count's takes {need[0]:.4f} (in bays drawn wet {need[1]:.4f}); "
              f"first slip at {first:.3f} (none at {clean:.3f}); the table draws wet friction 0.20-0.30."]
    return lines, (first, clean, need, at(first), at(min(mus)), min(mus))


def look_lines(base_text):
    if not os.path.exists(base_text):
        return ["(base count not saved)"], None
    text = open(base_text).read()
    lines = ["| miss rate a try (every look) | faults | per 1,000 | line stops | recovered |", "|---|---|---|---|---|"]
    for m in re.finditer(r"^  ([0-9.]+) %\s+(\d+)\s+([0-9.]+)\s+(\d+)\s+(\d+) \|", text, re.M):
        lines.append(f"| {m.group(1)} % | {m.group(2)} | {m.group(3)} | {m.group(4)} | {m.group(5)} |")
    lines += ["", "Rate a try at which sensing faults reach 10 per 1,000 (`--look-target 10 --look-retry-repeat 0.25`; "
              "the kind alone, others at 0):", "", "| look | looks | rate a try | faults there | per 1,000 |", "|---|---|---|---|---|"]
    target = {}
    for m in re.finditer(r"^    (\w+)\s+(\d+) looks \([0-9.]+ a module\): ([0-9.]+) % a try \((\d+) sensing faults, ([0-9.]+) per 1,000\)",
                         text, re.M):
        lines.append(f"| {m.group(1)} | {m.group(2)} | {m.group(3)} % | {m.group(4)} | {m.group(5)} |")
        target[m.group(1)] = float(m.group(3))
    one = re.search(r"^  1\.000 %\s+(\d+)\s+([0-9.]+)", text, re.M)
    return lines, (target, int(one.group(1)), float(one.group(2)))


def r4_lines(found, fric, looks, sens1):
    table = rows()
    out = ["| rank | row or quantity | basis | faults come back at | figure there (per 1,000, look miss 0 otherwise) | what measures it |",
           "|---|---|---|---|---|---|"]
    items = []
    if looks:
        target, n1, p1 = looks
        items.append((0.1, "look-miss rate (six `look_miss_*` rows, 1 % a try in the table)", "ours (no published rate, 498)",
                      f"0.1 % a try (0.1x the table's 1 %): 1 recovered retry; 10 / 1,000 at {target.get('all', 0):.3f} % "
                      f"every look (rivet alone {target.get('rivet', 0):.3f} %)",
                      f"6.5 at 0.1 %; {p1:.1f} at the table's 1 % ({n1} in {MODULES})", MEASURE["look_miss"]))
    if fric:
        first, clean, need, n_first, n_low, low = fric
        spread_mult = (0.25 - first) / 0.05
        items.append((spread_mult, "wet cup friction (`cup_friction_wet`, 0.25 +/- 0.05)",
                      "published range (Schmalz 0.2-0.3), unmeasured for SAXM 100",
                      f"{first:.3f} (none at {clean:.3f}; worst need {need[0]:.4f}): "
                      f"the centre less {spread_mult:.1f}x its spread, {0.20 - first:.3f} under Schmalz's low end",
                      f"{per1000(n_first)} at {first:.3f}, {per1000(n_low)} at {low:.3f} (wet bays as drawn)"
                      + (f"; drawn at {fmt_k(sens1['cup_friction_wet'][0])} its spread: "
                         f"{per1000(sens1['cup_friction_wet'][1])}" if "cup_friction_wet" in sens1 else ""),
                      MEASURE["cup_friction_wet"]))
    for rid, (k, n, kinds) in found.items():
        if k < 3:
            items.append((k, f"`{rid}`", table[rid]["basis"], f"{fmt_k(k)} its spread ({kinds_text(kinds)})",
                          per1000(n), MEASURE.get(rid, "bench test of the row's own figure")))
    for rid, (k, n, kinds) in sens1.items():
        if rid == "cup_friction_wet" and fric:
            continue
        items.append((k, f"`{rid}`", table[rid]["basis"], f"{fmt_k(k)} its spread ({kinds_text(kinds)})",
                      per1000(n), MEASURE.get(rid, "the row's source")))
    for i, it in enumerate(sorted(items, key=lambda x: x[0]), 1):
        out.append(f"| {i} | {it[1]} | {it[2]} | {it[3]} | {it[4]} | {it[5]} |")
    beside = [f"`{rid}` at {fmt_k(k)} ({n} in {MODULES}, {per1000(n)} / 1,000; {kinds_text(kinds)})"
              for rid, (k, n, kinds) in found.items() if k >= 3]
    if beside:
        out += ["", "At 3x or more (not ranked): " + "; ".join(beside) + "."]
    return out


def refine_lines(s1, pc, refine):
    """R1's active rows between half and twice (seed 1): faults in the bays' runs plus the pallets'.

    Returns the table and {row: (smallest multiple with a fault, faults, kinds)}."""
    if not os.path.exists(s1):
        return [], {}
    with opener(s1) as f:
        rec = json.load(f)
    at = {}  # row -> {multiple: kinds}
    for s in rec["sensitivity"]:
        if total(s["at_half"]) or total(s["at_twice"]):
            at.setdefault(s["row"], {})[0.5] = dict(s["at_half"])
            at[s["row"]][2.0] = dict(s["at_twice"])
    for name, c in refine.items():
        m = re.fullmatch(r"(\w+)\*([0-9.]+)", name)
        if m and m.group(1) in at and float(m.group(2)) != 1.0:
            at[m.group(1)][float(m.group(2))] = dict(c["kinds"])
    pallet_rows = {}
    for src in (pc, refine):
        for name, c in src.items():
            m = re.fullmatch(r"P:(\w+)\*([0-9.]+)", name)
            if m and m.group(1) == "wind_gust" and float(m.group(2)) != 1.0:
                pallet_rows[float(m.group(2))] = dict(c["kinds"])
    if "wind_gust" in at:
        for k, kinds in pallet_rows.items():
            mine = at["wind_gust"].setdefault(k, {})
            for kk, v in kinds.items():
                mine[kk] = mine.get(kk, 0) + v
    lines = ["R1's active rows between half and twice (seed 1; the wind's faults include the pallets' stacks):", "",
             "| row | multiple | faults in 153 | per 1,000 | by kind |", "|---|---|---|---|---|"]
    found = {}
    for row in sorted(at):
        for k in sorted(at[row]):
            n = total(at[row][k])
            lines.append(f"| {row} | {fmt_k(k)} | {n} | {per1000(n)} | {kinds_text(at[row][k])} |")
            if n > 0 and row not in found:
                found[row] = (k, n, at[row][k])
    return lines, found


def edges_lines(cases, refine, s1):
    """The program's known edges that bring no fault below 3x: where they stand."""
    out = ["", "Known edges that bring no fault back below 3x (placed below the ranking):", ""]
    if os.path.exists(s1):
        with opener(s1) as f:
            rec = json.load(f)
        tw = [x for x in rec["sensitivity"] if x["row"] == "module_twist"]
        if tw:
            out.append(f"- module twist stiffness (`module_twist`, derived 5.5 N/mm, drawn 1.1-9.9): at half "
                       f"{total(tw[0]['at_half'])}, at twice {total(tw[0]['at_twice'])}, at 0 {total(tw[0]['at_zero'])}: "
                       "inert on the held line (no tacked stage); a bench lift test would not move the figure.")
        tack = [x["row"] for x in rec["sensitivity"] if table_enters(x["row"]).startswith("tack:")]
        moved = [r for r in tack if any(total(x[k]) for x in rec["sensitivity"] if x["row"] == r
                                         for k in ("at_half", "at_twice", "at_zero"))]
        out.append(f"- the tack rows ({len(tack)} in `--sensitivity`: {', '.join(tack)}): "
                   f"{len(moved)} change the count at 0, half or twice (no tacked stage on the held line).")
    rooms = [c["margins"]["clearance"][2] for c in cases.values() if "clearance" in c["margins"]]
    if rooms:
        one = cases["module_outline*1"]["margins"]["clearance"]
        out.append(f"- clearance in the count's physics: {one[0]:.2f} mm against {one[1]:.0f} ({one[3].split(' ', 1)[1]}); "
                   f"room {min(rooms):.4f}-{max(rooms):.4f} mm over all {len(rooms)} cases of R2 and R3 "
                   "(no `ours` row moves it, `tube_roll_held` rerun in physics included).")
    for name in sorted(refine):
        c = refine[name]
        if name.startswith("wind_gust*") and "clearance" in c["margins"]:
            m = c["margins"]["clearance"]
            out.append(f"  - with every gust scaled {name.split('*')[1]}x: least clearance {m[0]:.2f} mm (room {m[2]:.4f}), "
                       f"{c['total']} faults in the bays' runs ({kinds_text(c['kinds'])}).")
    return out


def table_enters(rid):
    return rows()[rid]["enters"]


def render():
    cases = parse_cases(os.path.join(COUNTS, "s1_cases.txt"))
    pc = parse_cases(os.path.join(COUNTS, "s1_pallet_cases.txt"))
    refine = parse_cases(os.path.join(COUNTS, "s1_refine_cases.txt"))
    s1 = os.path.join(COUNTS, "s1_sensitivity.json.gz")
    out = ["### R1: `--sensitivity`, seed 1, look miss 0", ""]
    lines, active = sensitivity_table(s1, "Seed 1")
    out += lines + [""] + pallet_lines(pc) + [""]
    lines, sens = refine_lines(s1, pc, refine)
    out += lines + [""]
    out += ["### R5: R1's active rows at seed 2", ""]
    lines, _ = sensitivity_table(os.path.join(COUNTS, "s2_sensitivity.json.gz"), "Seed 2", only=set(active))
    out += lines + [""] + pallet_lines(parse_cases(os.path.join(COUNTS, "s2_pallet_cases.txt"))) + [""]
    out += ["### R2: each `ours` row's smallest multiple (1.5, 2, 3, 5) with a fault in 153, seed 1", ""]
    lines, found = r2_table(cases, pc)
    out += lines + [""]
    out += ["### R3: wet cup friction, fixed for every bay (`--fix cup_friction_wet`), seed 1", ""]
    lines, fric = friction_lines(cases)
    out += lines + [""]
    out += ["### R3: look-miss rate (`--look-retry-repeat 0.25`), seed 1", ""]
    lines, looks = look_lines(os.path.join(COUNTS, "s1_base.txt"))
    out += lines + [""]
    out += ["### R4: what brings faults back below 3x its spread, ranked (smallest multiple first)", ""]
    out += r4_lines(found, fric, looks, sens)
    out += edges_lines(cases, refine, s1)
    return "\n".join(out) + "\n"


def main():
    text = render()
    if "--check" in sys.argv[1:]:
        readme = open(os.path.join(HERE, "README.md")).read()
        m = re.search(r"<!-- tables:begin -->\n(.*?)<!-- tables:end -->", readme, re.S)
        if m is None or m.group(1) != text:
            sys.stdout.write(text)
            sys.stderr.write("tables.py: README.md's tables differ from the counts'\n")
            return 1
        sys.stdout.write(text)
        sys.stderr.write("tables.py: README.md holds the tables\n")
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
