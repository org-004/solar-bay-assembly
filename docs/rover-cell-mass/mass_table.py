"""Whole-cell mass in transit, lines I and J, from rows.csv (run 321).

  python3 -I mass_table.py                 per-platform and cell totals, kg by basis
  python3 -I mass_table.py --md            the README's generated tables
  python3 -I mass_table.py --check README.md   totals printed, then README checked against them

Run from any directory; it reads rows.csv and pedestal.py beside itself.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pedestal as P  # noqa: E402

LIMIT_KG = 13608.0          # robotics in transit a platform (the owner's figure)
COUNTED_TODAY = {"I": 5692.0, "J": 10556.0}   # scorecard mass_in_transit at 016337e
BASE = ("platform", "skids")  # the platform itself, not its load
LB = 2.20462

# Road (R3): Landoll 440, 53 ft, 19,610 lb +/-3 % (published, Landoll 440/455 brochure 10/2025);
# a tandem-axle day-cab tractor 8,000 kg (ours, typical 16,000-19,000 lb).
TRAILER_KG = 19610 / LB
TRACTOR_KG = 8000.0
US_GROSS_LB = 80000.0


def load():
    rows = []
    with open(os.path.join(HERE, "rows.csv"), newline="") as f:
        for r in csv.DictReader(f):
            r["qty"] = int(r["qty"])
            r["unit_kg"] = float(r["unit_kg"])
            r["kg"] = r["qty"] * r["unit_kg"]
            rows.append(r)
    for r in rows:  # derived pedestals must equal the derivation
        if r["category"] == "pedestals":
            key, z = r["source"].split(":")[1].split("@")
            want = P.pedestal(key, float(z))["kg"]
            if abs(want - r["unit_kg"]) > 1e-6:
                sys.exit("rows.csv %s: %s kg, derivation gives %s" % (r["item"], r["unit_kg"], want))
    return rows


def of(rows, line, platform=None):
    return [r for r in rows if line in r["lines"] and (platform is None or r["platform"] == platform)]


def total(rows):
    return sum(r["kg"] for r in rows)


def totals(rows):
    out = {}
    for line in "IJ":
        t = {}
        for p in "ab":
            rs = of(rows, line, p)
            base = total(r for r in rs if r["category"] in BASE)
            t[p] = dict(total=total(rs), base=base, payload=total(rs) - base)
        cell = of(rows, line)
        t["cell"] = total(cell)
        for b in ("published", "derived", "ours"):
            t[b] = total(r for r in cell if r["basis"] == b)
        out[line] = t
    return out


def plain(rows):
    t = totals(rows)
    lines = []
    for line in "IJ":
        x = t[line]
        for p in "ab":
            y = x[p]
            lines.append("line %s platform %s: %8.1f kg (platform and skids %6.1f, load %7.1f of %.0f)"
                         % (line, p, y["total"], y["base"], y["payload"], LIMIT_KG))
        lines.append("line %s cell:       %8.1f kg (published %.1f, derived %.1f, ours %.1f; counted today %.0f)"
                     % (line, x["cell"], x["published"], x["derived"], x["ours"], COUNTED_TODAY[line]))
    return "\n".join(lines)


def kg(v):
    return "{:,.1f}".format(v)


def md_totals(rows):
    t = totals(rows)
    out = ["| Line | Platform a kg | Platform b kg | Cell kg | Load a / b vs 13,608 | Published | Derived | Ours | Counted today |",
           "|---|---|---|---|---|---|---|---|---|"]
    for line in "IJ":
        x = t[line]
        out.append("| %s | %s | %s | %s | %s / %s | %s | %s | %s | %s |" % (
            line, kg(x["a"]["total"]), kg(x["b"]["total"]), kg(x["cell"]),
            kg(x["a"]["payload"]), kg(x["b"]["payload"]),
            kg(x["published"]), kg(x["derived"]), kg(x["ours"]), kg(COUNTED_TODAY[line])))
    return "\n".join(out)


def md_rows(rows, line):
    out = ["| P | Category | Item | Qty | kg each | kg | Basis | Source / reasoning | Sized |",
           "|---|---|---|---|---|---|---|---|---|"]
    for p in "ab":
        for r in of(rows, line, p):
            src = r["source"]
            if r["category"] == "pedestals":
                key, z = src.split(":")[1].split("@")
                d = P.pedestal(key, float(z))
                src = "Mk %.0f N m, Fh %.0f N (pedestal.py)" % (d["mk"], d["fh"])
            if r["url"]:
                src += " [link](%s)" % r["url"]
            out.append("| %s | %s | %s | %d | %s | %s | %s | %s | %s |" % (
                p, r["category"], r["item"], r["qty"], kg(r["unit_kg"]), kg(r["kg"]), r["basis"],
                src.replace("|", "/"), r["sizing"].replace("|", "/")))
    return "\n".join(out)


def md_categories(rows):
    cats = sorted({r["category"] for r in rows})
    out = ["| Category | Line I kg | Line J kg |", "|---|---|---|"]
    j = {c: total(r for r in of(rows, "J") if r["category"] == c) for c in cats}
    for c in sorted(cats, key=lambda c: -j[c]):
        i = total(r for r in of(rows, "I") if r["category"] == c)
        out.append("| %s | %s | %s |" % (c, kg(i), kg(j[c])))
    return "\n".join(out)


def md_pedestals():
    out = ["| Arm | Base z m | Fv max N | Fh max N | Mk max N m | Column (SHS) | h m | Column kg | Plates + gussets kg | Total kg | Rounded |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, z in (("kr210_r2700_2", 1.20), ("kr20_r1810_2", 1.10), ("kr10_r1100_2", 0.85),
                   ("kr20_r1810_2", 0.45), ("kr20_r1810_2", 0.65)):
        d = P.pedestal(key, z)
        out.append("| %s | %.2f | %.0f | %.0f | %.0f | %.0f x %.1f mm | %.2f | %.1f | %.1f | %.1f | %d |" % (
            key, z, d["fv"], d["fh"], d["mk"], d["b"] * 1000, d["t"] * 1000, d["h"], d["m_col"],
            d["m_top"] + d["m_base"] + d["m_gus"], d["total"], d["kg"]))
    return "\n".join(out)


def md_road(rows):
    t = totals(rows)
    out = ["| Case | Platform gross kg | + trailer + tractor kg | lb | vs 80,000 lb |", "|---|---|---|---|---|"]
    cases = [("line %s platform %s" % (line, p), t[line][p]["total"]) for line in "IJ" for p in "ab"]
    cases.append(("platform at the 13,608 kg limit", LIMIT_KG + t["J"]["a"]["base"]))
    for name, g in cases:
        road = g + TRAILER_KG + TRACTOR_KG
        out.append("| %s | %s | %s | %s | %s |" % (name, kg(g), kg(road), "{:,.0f}".format(road * LB),
                                                     "{:+,.0f}".format(road * LB - US_GROSS_LB)))
    return "\n".join(out)


def blocks(rows):
    return {"totals": md_totals(rows), "rows_I": md_rows(rows, "I"), "rows_J": md_rows(rows, "J"),
            "categories": md_categories(rows), "pedestals": md_pedestals(), "road": md_road(rows)}


def main(argv):
    rows = load()
    if "--md" in argv:
        for name, text in blocks(rows).items():
            print("<!-- %s -->\n%s\n" % (name, text))
        return 0
    print(plain(rows))
    if "--check" in argv:
        readme = open(argv[argv.index("--check") + 1]).read()
        bad = [n for n, text in blocks(rows).items() if text not in readme]
        print("README tables: " + ("match" if not bad else "DIFFER: " + ", ".join(bad)))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
