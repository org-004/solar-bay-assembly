#!/usr/bin/env python3
"""What one working system costs to buy, and what that adds to a watt installed (task 336).

Reads, does not copy:
  rover_cell/mass/rows.csv   the chosen line's items (layout in assumptions.json)
  site/README.md             MW a day by fleet and the people a shift (run 333's committed figures)
  docs/site-cost/prices.csv  one price line an item or a group, low and high, with its basis
  docs/site-cost/assumptions.json  every other input, with its basis

Run from anywhere:  python3 -I docs/site-cost/site_cost.py [--check]
--check fails if a row of the layout has no price, or if README.md's copy of the output differs.
Standard library only.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASES = ("list", "market", "steel_kg", "ours")


def load():
    a = json.loads((HERE / "assumptions.json").read_text())
    prices = list(csv.DictReader(open(HERE / "prices.csv", newline="")))
    rows = [r for r in csv.DictReader(open(ROOT / "rover_cell/mass/rows.csv", newline=""))
            if a["layout"]["value"] in r["layouts"].split()]
    return a, prices, rows


def site_figures():
    """MW a day by fleet (uptime 0.85, rule best, 1.0 m/s) and feeders a shift, from site/README.md."""
    text = (ROOT / "site/README.md").read_text()
    mw = {}
    for m in re.finditer(r"^best\s+0\.85\s+(\d+)\s+1\.0\s+(\d+)\s+([\d.]+)\s", text, re.M):
        mw[int(m.group(1))] = float(m.group(3))
    feeders = int(re.search(r"people a shift feeding the cell \(ours\): (\d+)", text).group(1))
    ref = float(re.search(r"^MW a day: ([\d.]+) MWdc", text, re.M).group(1))
    assert abs(mw[10] - ref) < 1e-9, "sweep table and reference figure disagree"
    return mw, feeders


def fx_pair(p, fx):
    cur = p["currency"].split("/")
    return float(p["low"]) * fx[cur[0]], float(p["high"]) * fx[cur[-1]]


def price_cell(rows, prices, fx, override=None):
    """One priced line a row of rows.csv: (key, item, qty, low, high, basis)."""
    out, missing = [], []
    cell = [p for p in prices if p["scope"] == "cell"]
    for r in rows:
        qty = float(r["qty"])
        hit = None
        if override:
            for pat, ov in override.items():
                if re.search(pat, r["item"]):
                    hit = ov
        if hit is None:
            for p in cell:
                if re.search(p["match"], r["item"]):
                    lo, hi = fx_pair(p, fx)
                    hit = dict(key=p["key"], unit=p["unit"], low=lo, high=hi, basis=p["basis"])
                    break
        if hit is None:
            missing.append(r["item"])
            continue
        n = qty * float(r["unit_kg"]) if hit["unit"] == "kg" else qty
        out.append(dict(key=hit["key"], item=r["item"], scope="cell", n=n, unit=hit["unit"],
                        low=n * hit["low"], high=n * hit["high"], basis=hit["basis"]))
    return out, missing


def price_rovers(prices, fx, fleet):
    out = []
    for p in prices:
        if p["scope"] != "rover":
            continue
        lo, hi = fx_pair(p, fx)
        n = float(p["qty"]) * fleet
        out.append(dict(key=p["key"], item=p["source"].split(";")[0][:60], scope="rover", n=n,
                        unit=p["unit"], low=n * lo, high=n * hi, basis=p["basis"]))
    return out


def price_system(prices, fx, cell_hw):
    out = []
    for p in prices:
        if p["scope"] != "system":
            continue
        lo, hi = fx_pair(p, fx)
        if p["unit"] == "share_cell_hw":
            lo, hi = lo * cell_hw[0], hi * cell_hw[1]
        out.append(dict(key=p["key"], item=p["source"].split(";")[0][:60], scope="system", n=1,
                        unit="each", low=lo, high=hi, basis=p["basis"]))
    return out


def build(a, prices, rows, fleet, override=None):
    fx = {k: v for k, v in a["fx_usd"].items() if k != "basis"}
    cell, missing = price_cell(rows, prices, fx, override)
    rov = price_rovers(prices, fx, fleet)
    cell_hw = (sum(l["low"] for l in cell), sum(l["high"] for l in cell))
    sysl = price_system(prices, fx, cell_hw)
    lines = cell + rov + sysl
    return lines, missing


def tot(lines, scope=None):
    ls = [l for l in lines if scope is None or l["scope"] == scope]
    return sum(l["low"] for l in ls), sum(l["high"] for l in ls)


def by_key(lines):
    agg = {}
    for l in lines:
        g = agg.setdefault(l["key"], dict(key=l["key"], scope=l["scope"], n=0, unit=l["unit"],
                                          low=0, high=0, basis=l["basis"], items=set()))
        g["n"] += l["n"]
        g["low"] += l["low"]
        g["high"] += l["high"]
        g["items"].add(l["item"])
    return list(agg.values())


# ---------------------------------------------------------------- cost a watt

def operating(a, fleet, feeders, lo):
    """Per worked day (people, power), per year as a share of hardware (wear), per site (transport)."""
    i = 0 if lo else 1
    pp = a["people"]
    wage_h = feeders * pp["feeder_wage"]["value"] + pp["others_a_shift"]["value"] * pp["tech_wage"]["value"]
    people = wage_h * pp["hours_paid_per_worked_day"][i] * pp["loaded_factor"][i]
    pw = a["power"]
    power = (pw["cell_kw_avg"][i] + fleet * pw["rover_kw_avg"][i]) * 20 * pw["usd_per_kwh"][i]
    t = a["transport"]
    flats = math.ceil(fleet / t["rovers_a_load"]) + t["other_loads"]
    miles = t["miles_between_sites"][i]
    transport = (t["heavy_loads"] * miles * t["heavy_usd_per_mile"][i] + flats * miles * t["flat_usd_per_mile"][i]
                 + (t["heavy_loads"] + flats) * t["per_load_fees"][i] + t["move_labour_usd"][i])
    return dict(people=people, power=power, wear_share=a["wear"]["share_of_hardware_a_year"][i],
                transport=transport)


def per_watt(capital, hardware, op, mw_day, site_mw, life, util, interest=0.0):
    """Cents a watt: capital, people, power, wear, transport."""
    w_day = mw_day * 1e6
    w_year = w_day * 365 * util
    crf = 1 / life if interest == 0 else interest * (1 + interest) ** life / ((1 + interest) ** life - 1)
    c = dict(capital=capital * crf / w_year,
             people=op["people"] / w_day,
             power=op["power"] / w_day,
             wear=op["wear_share"] * hardware / w_year,
             transport=op["transport"] / (site_mw * 1e6))
    return {k: 100 * v for k, v in c.items()}


def hand_cents(a):
    h = a["hand"]
    by_hours = [100 * x * h["usd_per_hour"] / 1e6 for x in h["hours_per_mw"]]
    by_modules = [100 * h["usd_per_hour"] / (m * h["module_w"]) for m in reversed(h["modules_per_person_hour"])]
    return by_hours, by_modules


# ---------------------------------------------------------------- printing

def money(x):
    return f"{x / 1e6:,.2f} M" if x >= 1e6 else f"{x / 1e3:,.0f} k"


def system_case(a, prices, rows, fleet, mw, feeders, override=None):
    lines, missing = build(a, prices, rows, fleet, override)
    cap = tot(lines)
    hw = (tot(lines, "cell")[0] + tot(lines, "rover")[0], tot(lines, "cell")[1] + tot(lines, "rover")[1])
    ops = (operating(a, fleet, feeders, True), operating(a, fleet, feeders, False))
    return dict(lines=lines, missing=missing, cap=cap, hw=hw, ops=ops, mw=mw[fleet])


def cents_range(a, case, life, util, site_mw, mw_day=None, interest=0.0):
    md = case["mw"] if mw_day is None else mw_day
    lo = per_watt(case["cap"][0], case["hw"][0], case["ops"][0], md, site_mw, life, util, interest)
    hi = per_watt(case["cap"][1], case["hw"][1], case["ops"][1], md, site_mw, life, util, interest)
    return lo, hi


def mid_cents(a, case, life, util, site_mw, mw_day=None, interest=0.0, swap=None):
    """Mid case (each input at the mean of its low and high), optionally with one input swapped."""
    md = case["mw"] if mw_day is None else mw_day
    cap = sum(case["cap"]) / 2
    hw = sum(case["hw"]) / 2
    op = {k: (case["ops"][0][k] + case["ops"][1][k]) / 2 for k in case["ops"][0]}
    if swap:
        name, val = swap
        if name == "capital":
            cap = val
        elif name in op:
            op[name] = val
    c = per_watt(cap, hw, op, md, site_mw, life, util, interest)
    return sum(c.values())


def report(a, prices, rows):
    out = []
    p = out.append
    mw, feeders = site_figures()
    fleet = a["fleet"]["value"]
    site_mw = a["site"]["site_mwdc"]
    k = system_case(a, prices, rows, fleet, mw, feeders)
    if k["missing"]:
        raise SystemExit("rows without a price: " + "; ".join(k["missing"]))
    lines = k["lines"]
    groups = sorted(by_key(lines), key=lambda g: -(g["low"] + g["high"]))
    total = k["cap"]
    mid = sum(total) / 2

    p(f"## Priced list: {a['layout']['value']} ({len(rows)} rows of rover_cell/mass/rows.csv) and {fleet} rovers, USD")
    p("")
    p("| line | scope | qty | low | high | basis |")
    p("|---|---|---|---|---|---|")
    for g in groups:
        q = f"{g['n']:,.0f} kg" if g["unit"] == "kg" else (f"{g['n']:,.0f} kWh" if g["unit"] == "kWh" else f"{g['n']:g}")
        p(f"| {g['key']} | {g['scope']} | {q} | {g['low']:,.0f} | {g['high']:,.0f} | {g['basis']} |")
    p("")
    p("## Totals, USD")
    p("")
    p("| part | low | high |")
    p("|---|---|---|")
    for s, name in (("cell", "the cell's items"), ("rover", f"{fleet} rovers"), ("system", "integration, engineering, commissioning, supply cable")):
        lo, hi = tot(lines, s)
        p(f"| {name} | {lo:,.0f} | {hi:,.0f} |")
    p(f"| **one working system** | **{total[0]:,.0f}** | **{total[1]:,.0f}** |")
    p("")
    shares = {}
    for b in BASES:
        ls = [l for l in lines if l["basis"] == b]
        shares[b] = (sum(l["low"] for l in ls) / total[0], sum(l["high"] for l in ls) / total[1],
                     sum(l["low"] + l["high"] for l in ls) / 2 / mid)
    p("| basis of the price | share of the low | of the high | of the mid |")
    p("|---|---|---|---|")
    for b in BASES:
        p(f"| {b} | {100 * shares[b][0]:.1f} % | {100 * shares[b][1]:.1f} % | {100 * shares[b][2]:.1f} % |")
    p("")
    p(f"TOTAL one working system: USD {money(total[0])} to {money(total[1])} (mid {money(mid)}); "
      f"on prices that are ours: {100 * shares['ours'][2]:.0f} % of the mid ({100 * shares['ours'][0]:.0f} % of the low, {100 * shares['ours'][1]:.0f} % of the high)")
    p("")
    p("Five lines that carry most of it (by mid):")
    p("")
    for i, g in enumerate(groups[:5], 1):
        m = (g["low"] + g["high"]) / 2
        p(f"{i}. {g['key']} ({g['scope']}, {g['basis']}): USD {money(g['low'])}-{money(g['high'])}, {100 * m / mid:.1f} % of the mid")
    top5 = sum(g["low"] + g["high"] for g in groups[:5]) / 2 / mid
    p("")
    p(f"The five together: {100 * top5:.1f} % of the mid.")
    p("")

    # cost a watt
    hb, hm = hand_cents(a)
    p(f"## Cost a watt installed, US cents (MW a day {k['mw']:.3f} from site/README.md; site {site_mw} MWdc)")
    p("")
    ol, oh = k["ops"]
    p(f"Per worked day: people USD {ol['people']:,.0f}-{oh['people']:,.0f}, power USD {ol['power']:,.0f}-{oh['power']:,.0f}; "
      f"wear {100 * ol['wear_share']:.0f}-{100 * oh['wear_share']:.0f} % of hardware a year (hardware USD {money(k['hw'][0])}-{money(k['hw'][1])}); "
      f"transport a site USD {ol['transport']:,.0f}-{oh['transport']:,.0f}.")
    p("")
    p("| life | days worked | capital | people | power | wear | transport | total low-high | total mid |")
    p("|---|---|---|---|---|---|---|---|---|")
    ref = None
    for life in a["lives_years"]:
        for u in a["utilisations"]:
            lo, hi = cents_range(a, k, life, u, site_mw)
            cell = lambda n: f"{lo[n]:.3f}-{hi[n]:.3f}"
            m = mid_cents(a, k, life, u, site_mw)
            p(f"| {life} y | {100 * u:.0f} % | {cell('capital')} | {cell('people')} | {cell('power')} | {cell('wear')} | {cell('transport')} | "
              f"**{sum(lo.values()):.2f}-{sum(hi.values()):.2f}** | {m:.2f} |")
            if life == 5 and u == 0.8:
                ref = (sum(lo.values()), sum(hi.values()), m)
    p("")
    p(f"By hand (run 335's sources): mechanical tracker labour {hb[0]:.2f}-{hb[1]:.2f} cents a watt "
      f"({a['hand']['hours_per_mw'][0]}-{a['hand']['hours_per_mw'][1]} h a MW at USD {a['hand']['usd_per_hour']} an hour); "
      f"setting modules only {hm[0]:.2f}-{hm[1]:.2f} ({a['hand']['modules_per_person_hour'][0]}-{a['hand']['modules_per_person_hour'][1]} modules a person-hour, {a['hand']['module_w']} W).")
    p("")
    p(f"REFERENCE 5 y, 80 % of days: system {ref[0]:.2f}-{ref[1]:.2f} cents a watt (mid {ref[2]:.2f}); by hand {hb[0]:.2f}-{hb[1]:.2f}")
    p("")

    # sensitivity at 5 y, 80 %
    base = mid_cents(a, k, 5, 0.8, site_mw)
    rs = a["row_end_share"]["value"]
    hand_mid = sum(hb) / 2
    sw = []
    sw.append(("days worked 50 % / 80 % (mid life 5 y)", mid_cents(a, k, 5, 0.5, site_mw), base))
    sw.append(("life 3 y / 10 y", mid_cents(a, k, 3, 0.8, site_mw), mid_cents(a, k, 10, 0.8, site_mw)))
    sw.append(("capital at its low / high", mid_cents(a, k, 5, 0.8, site_mw, swap=("capital", k["cap"][0])),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("capital", k["cap"][1]))))
    sw.append(("people: hours paid x loaded factor low / high", mid_cents(a, k, 5, 0.8, site_mw, swap=("people", ol["people"])),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("people", oh["people"]))))
    per_person = (ol["people"] + oh["people"]) / 2 / (feeders * a["people"]["feeder_wage"]["value"] + a["people"]["others_a_shift"]["value"] * a["people"]["tech_wage"]["value"]) * a["people"]["tech_wage"]["value"]
    sw.append(("people a shift 4 / 6 (one tech less / more)", mid_cents(a, k, 5, 0.8, site_mw, swap=("people", (ol["people"] + oh["people"]) / 2 - per_person)),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("people", (ol["people"] + oh["people"]) / 2 + per_person))))
    sw.append(("wear 5 % / 10 % of hardware a year", mid_cents(a, k, 5, 0.8, site_mw, swap=("wear_share", ol["wear_share"])),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("wear_share", oh["wear_share"]))))
    sw.append(("transport a site low / high", mid_cents(a, k, 5, 0.8, site_mw, swap=("transport", ol["transport"])),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("transport", oh["transport"]))))
    sw.append(("power low / high", mid_cents(a, k, 5, 0.8, site_mw, swap=("power", ol["power"])),
               mid_cents(a, k, 5, 0.8, site_mw, swap=("power", oh["power"]))))
    sw.append((f"row-end bays ({100 * rs:.1f} %) taken out of the MW a day and set by hand at the hand mid / as counted by run 333",
               mid_cents(a, k, 5, 0.8, site_mw, mw_day=k["mw"] * (1 - rs)) * (1 - rs) + rs * hand_mid, base))
    sw.append((f"the cell's uptime 0.85 / 1.0 (MW a day {k['mw']:.3f} / {mw_u1(a):.3f})",
               base, mid_cents(a, k, 5, 0.8, site_mw, mw_day=mw_u1(a))))
    sw.append((f"capital charged at {100 * a['capital_recovery']['interest_sensitivity']:.0f} %/yr / none",
               mid_cents(a, k, 5, 0.8, site_mw, interest=a["capital_recovery"]["interest_sensitivity"]), base))
    sw.sort(key=lambda s: -abs(s[1] - s[2]))
    p(f"## Sensitivity at 5 y and 80 % of days, mid case {base:.3f} cents a watt")
    p("")
    p("| assumption swung (others at mid) | first | second | swing |")
    p("|---|---|---|---|")
    for name, x, y in sw:
        p(f"| {name} | {x:.3f} | {y:.3f} | {abs(x - y):.3f} |")
    p("")

    # R5: lighter cell, fleets 5 and 20
    lc = a["lighter_cell"]
    g2 = lc["two_module_gripper"]
    override = {r"module vacuum gripper \(module_arm_a\)": dict(key="two_module_gripper", unit="each", low=g2["low"], high=g2["high"], basis="ours")}
    light_rows = [r for r in rows if not re.search(lc["drop"], r["item"])]
    p("## The lighter cell and other fleets (MW a day from site/README.md's sweep; lighter cell at line K's MW a day, ours)")
    p("")
    p("| cell | fleet | MW a day | capital low-high, USD | cents a watt at 5 y, 80 %: low-high (mid) | at 10 y, 80 % |")
    p("|---|---|---|---|---|---|")
    for name, rr, ov in (("K (10 arms)", rows, None), ("lighter (one KR 210, two-module gripper)", light_rows, override)):
        for f in (5, 10, 20):
            c = system_case(a, prices, rr, f, mw, feeders, ov)
            lo, hi = cents_range(a, c, 5, 0.8, site_mw)
            lo10, hi10 = cents_range(a, c, 10, 0.8, site_mw)
            p(f"| {name} | {f} | {c['mw']:.3f} | {money(c['cap'][0])}-{money(c['cap'][1])} | "
              f"{sum(lo.values()):.2f}-{sum(hi.values()):.2f} ({mid_cents(a, c, 5, 0.8, site_mw):.2f}) | "
              f"{sum(lo10.values()):.2f}-{sum(hi10.values()):.2f} |")
    p("")
    return "\n".join(out)


def mw_u1(a):
    text = (ROOT / "site/README.md").read_text()
    m = re.search(r"^best\s+1\.00\s+10\s+1\.0\s+\d+\s+([\d.]+)\s", text, re.M)
    return float(m.group(1))


def main(argv):
    a, prices, rows = load()
    for pr in prices:
        assert pr["basis"] in BASES, pr["key"]
    text = report(a, prices, rows)
    print(text)
    if "--check" in argv:
        readme = (HERE / "README.md").read_text()
        m = re.search(r"<!-- site_cost output -->\n```\n(.*?)```\n<!-- end -->", readme, re.S)
        if not m or m.group(1).rstrip("\n") != text.rstrip("\n"):
            raise SystemExit("site_cost --check: README.md's copy of the output differs; paste the output again")
        print("site_cost --check: ok (every row priced; README matches)")


if __name__ == "__main__":
    main(sys.argv[1:])
