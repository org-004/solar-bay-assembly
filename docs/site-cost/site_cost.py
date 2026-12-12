#!/usr/bin/env python3
"""What one working system costs to buy, and what it and its whole crew add to a watt installed
(task 336; ported to main with the crew by trade by task 366).

Reads, does not copy:
  the site model         site/site_run.py's reference case (its run's summary: the cell's version,
                         the fleet, modules and MW a day of rover-set modules, the row-end crew's
                         modules a day, the hours a day, the moves) and site/site_crew.py's crew by
                         trade in its low, reference and high cases, run here at this tree
  rover_cell/mass/rows.csv   the chosen version's layout's items (rover_cell/versions.json)
  docs/site-cost/prices.csv  one price line an item or a group, low and high, with its basis
  docs/site-cost/assumptions.json  every other input (wages by trade, hours paid, power, wear,
                         transport, the hand bar), with its basis

Run from anywhere:  python3 -I docs/site-cost/site_cost.py [--write | --check [--full]]   (about a minute: the site model)
--write pastes the output into README.md and writes its summary blocks from it (task 403); --check fails if a
row of the layout has no price, a trade of the crew has no wage, README.md's copy of the output differs, or its
summary blocks are not what the output gives. tools/check.sh runs --check; //docs/site-cost:summary_test checks
the summary blocks against the README's copy without running the model. Standard library only.
Task 440: --write also writes fingerprint.json, a fingerprint of everything the run reads (site/site_figures.py's
fingerprint with INPUT_FILES and the chosen version's entry) and a hash of the output it pasted. --check then passes
in a few seconds without running the model when both are the tree's (the summary blocks are still compared with
the README's copy), and runs it and compares as before when either differs or the stamp is missing; --full always
runs it (tools/check.sh --all).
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
CASES = ("low", "reference", "high")
# Task 440: what a run reads beyond site_figures.fingerprint's (site_inputs.read, the model's code, the weather).
# rover_cell/mass/rows.csv enters as the rows a run keeps (layout_rows, without the column that selects them), so
# that rows edited for another layout run nothing.
INPUT_FILES = (
    "docs/site-cost/site_cost.py",
    "docs/site-cost/assumptions.json",
    "docs/site-cost/prices.csv",
    "site/reference_site.json",
)
STAMP = HERE / "fingerprint.json"


def inputs_fingerprint():
    """(fingerprint, commit) of everything a run reads at this tree; as data, the chosen version's entry (its layout)
    and the layout's rows of rover_cell/mass/rows.csv."""
    sys.path.insert(0, str(ROOT / "site"))
    import site_figures as sf
    import site_inputs

    v = site_inputs.chosen_version(str(ROOT))
    rows = [
        {k: x for k, x in r.items() if k != "layouts"}
        for r in layout_rows(Path(v["layout"]["path"]).stem)
    ]
    fp, commit = sf.fingerprint(str(ROOT), INPUT_FILES, {"version": v, "rows": rows})
    return fp, commit


def quick_check():
    """Task 440: None when the stamp vouches for README.md's copy of the output at this tree's inputs and the
    summary blocks are its; else why the model must run."""
    fp, _ = inputs_fingerprint()  # puts site/ on the path
    import site_figures as sf

    readme = (HERE / "README.md").read_text()
    m = OUTPUT_RE.search(readme)
    why = sf.stamp_stale(str(STAMP), fp, m.group(1) if m else "")
    if why is None:
        bad = stale(readme)
        if bad:
            raise SystemExit(
                "site_cost --check: "
                + "; ".join(bad)
                + "; run python3 -I docs/site-cost/site_cost.py --write"
            )
        print(
            "site_cost --check: ok (fingerprint %s: the inputs are those of README.md's output; --full runs the model)"
            % fp
        )
    return why


def site_figures():
    """The site model's reference case and its crew, run at this tree."""
    sys.path.insert(0, str(ROOT / "site"))
    import site_crew
    import site_inputs
    import site_run

    inp = site_inputs.read(str(ROOT))
    r = site_run.run_case(inp)
    v = site_inputs.chosen_version(str(ROOT))
    rating = site_inputs.value(inp["site"]["module"], "rating_w")
    return dict(
        version=v["id"],
        layout=Path(v["layout"]["path"]).stem,
        r=r,
        rating=rating,
        site_mw=r["modules"] * rating / 1e6,
        crews={c: site_crew.crew(inp, r, c) for c in CASES},
    )


def award_hours(a):
    """Task 375: (weight, hours paid a worked day low / high, people a position) from the award's rates
    (assumptions.json people.award) over the reference window's days (site/reference_site.json): each
    day's hours at 1.0 up to the ordinary hours of a shift on a weekday, then the day's overtime steps;
    averaged over the week. The high adds the hand-over hours a day, paid as overtime."""
    aw = a["people"]["award"]
    ref = json.loads((ROOT / "site/reference_site.json").read_text())["operations"]["hours_a_day"][
        "windows"
    ]["reference"]

    def day_paid(i, h):
        if i < 5:
            o = min(h, aw["ordinary_h_a_shift"])
            steps, paid, h = aw["weekday"], o, h - o
        else:
            steps, paid = aw["saturday" if i == 5 else "sunday"], 0.0
        for n, rate in steps:
            x = h if n is None else min(h, n)
            paid += x * rate
            h -= x
        return paid

    spans = [s[1] - s[0] if s else 0 for s in ref["days"]]
    worked = sum(spans)
    paid = [
        sum(day_paid(i, h + (extra if h else 0)) for i, h in enumerate(spans)) / 7.0
        for extra in aw["handover_h"]
    ]
    return (
        sum(day_paid(i, h) for i, h in enumerate(spans)) / worked,
        paid,
        worked / aw["ordinary_h_a_week"],
    )


def load(layout):
    a = json.loads((HERE / "assumptions.json").read_text())
    weight, paid, rota = award_hours(a)
    a["people"]["award_weight"], a["people"]["rota_people"] = weight, rota
    a["people"]["hours_paid_per_worked_day"] = [round(x, 2) for x in paid]
    prices = list(csv.DictReader(open(HERE / "prices.csv", newline="")))
    return a, prices, layout_rows(layout)


def layout_rows(layout):
    """The rows of rover_cell/mass/rows.csv that name the layout."""
    with open(ROOT / "rover_cell/mass/rows.csv", newline="") as f:
        return [r for r in csv.DictReader(f) if layout in r["layouts"].split()]


def fx_pair(p, fx):
    cur = p["currency"].split("/")
    return float(p["low"]) * fx[cur[0]], float(p["high"]) * fx[cur[-1]]


def price_cell(rows, prices, fx):
    """One priced line a row of rows.csv."""
    out, missing = [], []
    cell = [p for p in prices if p["scope"] == "cell"]
    for r in rows:
        qty = float(r["qty"])
        hit = None
        for p in cell:
            if re.search(p["match"], r["item"]):
                lo, hi = fx_pair(p, fx)
                hit = dict(key=p["key"], unit=p["unit"], low=lo, high=hi, basis=p["basis"])
                break
        if hit is None:
            missing.append(r["item"])
            continue
        n = qty * float(r["unit_kg"]) if hit["unit"] == "kg" else qty
        out.append(
            dict(
                key=hit["key"],
                item=r["item"],
                scope="cell",
                n=n,
                unit=hit["unit"],
                low=n * hit["low"],
                high=hit["high"] * n,
                basis=hit["basis"],
            )
        )
    return out, missing


def price_rovers(prices, fx, fleet):
    out = []
    for p in prices:
        if p["scope"] != "rover":
            continue
        lo, hi = fx_pair(p, fx)
        n = float(p["qty"]) * fleet
        out.append(
            dict(
                key=p["key"],
                item=p["source"].split(";")[0][:60],
                scope="rover",
                n=n,
                unit=p["unit"],
                low=n * lo,
                high=n * hi,
                basis=p["basis"],
            )
        )
    return out


def price_system(prices, fx, cell_hw):
    out = []
    for p in prices:
        if p["scope"] != "system":
            continue
        lo, hi = fx_pair(p, fx)
        if p["unit"] == "share_cell_hw":
            lo, hi = lo * cell_hw[0], hi * cell_hw[1]
        out.append(
            dict(
                key=p["key"],
                item=p["source"].split(";")[0][:60],
                scope="system",
                n=1,
                unit="each",
                low=lo,
                high=hi,
                basis=p["basis"],
            )
        )
    return out


def price_spares(prices, fx, fleet, kit_rovers):
    """The spares kit: a line '=key' takes that line's price a unit (and its basis); else its own (ours)."""
    keyed = {p["key"]: p for p in prices}
    out = []
    for p in prices:
        if not p["scope"].startswith("spares_"):
            continue
        src = keyed[p["match"][1:]] if p["match"].startswith("=") else p
        lo, hi = fx_pair(src, fx)
        n = float(p["qty"])
        if p["scope"] == "spares_fleet":
            n *= math.ceil(fleet / float(kit_rovers))
        out.append(
            dict(
                key=p["key"],
                item=p["source"],
                scope=p["scope"],
                n=n,
                unit=p["unit"],
                low=n * lo,
                high=n * hi,
                basis=src["basis"],
            )
        )
    return out


def build(a, prices, rows, fleet):
    fx = {k: v for k, v in a["fx_usd"].items() if k != "basis"}
    cell, missing = price_cell(rows, prices, fx)
    rov = price_rovers(prices, fx, fleet)
    cell_hw = (sum(x["low"] for x in cell), sum(x["high"] for x in cell))
    sysl = price_system(prices, fx, cell_hw)
    spares = price_spares(prices, fx, fleet, a["spares"]["fleet_rovers_a_kit"])
    return cell + rov + sysl + spares, missing


def tot(lines, scope=None):
    ls = [x for x in lines if scope is None or x["scope"] == scope]
    return sum(x["low"] for x in ls), sum(x["high"] for x in ls)


def by_key(lines):
    agg = {}
    for x in lines:
        g = agg.setdefault(
            x["key"],
            dict(
                key=x["key"], scope=x["scope"], n=0, unit=x["unit"], low=0, high=0, basis=x["basis"]
            ),
        )
        g["n"] += x["n"]
        g["low"] += x["low"]
        g["high"] += x["high"]
    return list(agg.values())


# ---------------------------------------------------------------- people by trade


def wage(a, tid):
    w = a["people"]["wages"].get(tid)
    if w is None:
        raise SystemExit(
            "site_cost: the crew's trade '%s' has no wage in assumptions.json people.wages" % tid
        )
    occ = w["occupations"]
    return sum(o["usd_per_hour"] * o["n"] for o in occ) / sum(o["n"] for o in occ)


def people_a_day(a, fig, case, hours_paid, loaded):
    """USD a worked day by trade: {id: (part, people, usd)}. Shift trades are paid hours_paid a worked
    day each; the move crew its person-hours over the build (site_crew.py) spread over the build's days."""
    r = fig["r"]
    out = {}
    for _, tid, part, scales, n, ph in fig["crews"][case]["rows"]:
        h = ph / r["days"] if scales == "move" else n * hours_paid
        out[tid] = (part, n, h * wage(a, tid) * loaded)
    return out


def operating(a, fig, case):
    """case low / mid / high: people (the system's and the others'), power, wear, transport."""
    i = {"low": 0, "high": 1}.get(case)
    pick = (lambda x: x[i]) if i is not None else (lambda x: (x[0] + x[1]) / 2)
    pp = a["people"]
    crew_case = "reference" if case == "mid" else case
    by = people_a_day(
        a, fig, crew_case, pick(pp["hours_paid_per_worked_day"]), pick(pp["loaded_factor"])
    )
    sys_people = sum(v[2] for v in by.values() if v[0] == "system")
    others = sum(v[2] for v in by.values() if v[0] == "others")
    r = fig["r"]
    fleet = r["fleet"]
    pw = a["power"]
    power = (
        (pick(pw["cell_kw_avg"]) + fleet * pick(pw["rover_kw_avg"]))
        * r["hours_a_day"]
        * pick(pw["usd_per_kwh"])
    )
    t = a["transport"]
    flats = math.ceil(fleet / t["rovers_a_load"]) + t["other_loads"]

    def transport(j):
        miles = t["miles_between_sites"][j]
        return (
            t["heavy_loads"] * miles * t["heavy_usd_per_mile"][j]
            + flats * miles * t["flat_usd_per_mile"][j]
            + (t["heavy_loads"] + flats) * t["per_load_fees"][j]
            + t["move_labour_usd"][j]
        )

    tr = transport(i) if i is not None else (transport(0) + transport(1)) / 2
    return dict(
        people=sys_people,
        others=others,
        power=power,
        by=by,
        wear_share=pick(a["wear"]["share_of_hardware_a_year"]),
        transport=tr,
    )


def per_watt(capital, hardware, op, mw_day, site_mw, life, util, interest=0.0, whole=False):
    """Cents a watt: capital, people, power, wear, transport. whole: the others' people (the row-end
    crew) added, over the site's MW a day (rover-set and the row-end crew's)."""
    w_day = mw_day * 1e6
    w_year = w_day * 365 * util
    crf = (
        1 / life
        if interest == 0
        else interest * (1 + interest) ** life / ((1 + interest) ** life - 1)
    )
    c = dict(
        capital=capital * crf / w_year,
        people=(op["people"] + (op["others"] if whole else 0.0)) / w_day,
        power=op["power"] / w_day,
        wear=op["wear_share"] * hardware / w_year,
        transport=op["transport"] / (site_mw * 1e6),
    )
    return {k: 100 * v for k, v in c.items()}


def hand_cents(a):
    h = a["hand"]
    by_hours = [100 * x * h["usd_per_hour"] / 1e6 for x in h["hours_per_mw"]]
    by_modules = [
        100 * h["usd_per_hour"] / (m * h["module_w"])
        for m in reversed(h["modules_per_person_hour"])
    ]
    return by_hours, by_modules


def verdict(lo, hi, hand):
    if hi < hand[0]:
        return "below hand"
    if lo > hand[1]:
        return "above hand"
    return "overlapping hand"


# ---------------------------------------------------------------- printing


def money(x):
    return f"{x / 1e6:,.2f} M" if x >= 1e6 else f"{x / 1e3:,.0f} k"


class Case:
    def __init__(self, a, prices, rows, fig):
        self.lines, self.missing = build(a, prices, rows, fig["r"]["fleet"])
        self.cap = tot(self.lines)
        c, v = tot(self.lines, "cell"), tot(self.lines, "rover")
        self.hw = (c[0] + v[0], c[1] + v[1])
        self.ops = {k: operating(a, fig, k) for k in ("low", "mid", "high")}
        self.mw = fig["r"]["mw_per_day"]
        self.mw_site = fig["r"]["site_modules_per_day"] * fig["rating"] / 1e6
        self.site_mw = fig["site_mw"]

    def cents(self, case, life, util, whole=False, interest=0.0, mw=None, **swap):
        """Cents a watt in a case (low, mid, high); swap replaces capital, hardware or an operating input."""
        j = {"low": 0, "high": 1}.get(case)
        cap = self.cap[j] if j is not None else sum(self.cap) / 2
        hw = self.hw[j] if j is not None else sum(self.hw) / 2
        op = dict(self.ops[case])
        cap = swap.pop("capital", cap)
        op.update(swap)
        md = (self.mw_site if whole else self.mw) if mw is None else mw
        return per_watt(cap, hw, op, md, self.site_mw, life, util, interest, whole)

    def total(self, *args, **kw):
        return sum(self.cents(*args, **kw).values())


def report(a, prices, rows, fig):
    out = []
    p = out.append
    r = fig["r"]
    fleet = r["fleet"]
    k = Case(a, prices, rows, fig)
    if k.missing:
        raise SystemExit("rows without a price: " + "; ".join(k.missing))
    lines = k.lines
    groups = sorted(by_key(lines), key=lambda g: -(g["low"] + g["high"]))
    total = k.cap
    mid = sum(total) / 2

    p(f"## The site model's figures at this tree (site/site_run.py's reference case, run here)")
    p("")
    p(
        f"cell {fig['version']} ({fig['layout']}), fleet {fleet}, {r['hours_a_day']:.2f} h worked a day, "
        f"the cell's uptime {r['uptime']:.3f}, {r['moves']} moves of the cell"
    )
    p(
        f"rover-set: {r['modules_per_day']:.0f} modules a day, {k.mw:.3f} MW a day; the row-end crew's: "
        f"{r['others_per_day']:.0f} modules a day; the site's whole: {r['site_modules_per_day']:.0f} modules a day, "
        f"{k.mw_site:.3f} MW a day; the site {fig['site_mw']:.1f} MWdc in {r['days']:.1f} days"
    )
    sh = {c: fig["crews"][c]["shift"] for c in CASES}
    p(
        "people a shift low / reference / high: the system's "
        + " / ".join(str(sh[c]["system"]) for c in CASES)
        + ", the row-end crew "
        + " / ".join(str(sh[c]["others"]) for c in CASES)
        + "; the move crew "
        + " / ".join(
            str(next(x[4] for x in fig["crews"][c]["rows"] if x[3] == "move")) for c in CASES
        )
        + " a move"
    )
    p("")
    p(
        f"## Priced list: {fig['layout']} ({len(rows)} rows of rover_cell/mass/rows.csv), {fleet} rovers and the spares kit, USD"
    )
    p("")
    p("| line | scope | qty | low | high | basis |")
    p("|---|---|---|---|---|---|")
    for g in groups:
        q = (
            f"{g['n']:,.0f} kg"
            if g["unit"] == "kg"
            else (f"{g['n']:,.0f} kWh" if g["unit"] == "kWh" else f"{g['n']:g}")
        )
        p(
            f"| {g['key']} | {g['scope']} | {q} | {g['low']:,.0f} | {g['high']:,.0f} | {g['basis']} |"
        )
    p("")
    p("## Totals, USD")
    p("")
    p("| part | low | high |")
    p("|---|---|---|")
    for s, name in (
        ("cell", "the cell's items"),
        ("rover", f"{fleet} rovers"),
        ("system", "integration, engineering, commissioning, supply cable"),
        ("spares_cell", "spares kit, the cell (site/cell_parts.csv's spares)"),
        ("spares_fleet", "spares kit, the fleet"),
    ):
        lo, hi = tot(lines, s)
        p(f"| {name} | {lo:,.0f} | {hi:,.0f} |")
    p(f"| **one working system** | **{total[0]:,.0f}** | **{total[1]:,.0f}** |")
    p("")
    shares = {}
    for b in BASES:
        ls = [x for x in lines if x["basis"] == b]
        shares[b] = (
            sum(x["low"] for x in ls) / total[0],
            sum(x["high"] for x in ls) / total[1],
            sum(x["low"] + x["high"] for x in ls) / 2 / mid,
        )
    p("| basis of the price | share of the low | of the high | of the mid |")
    p("|---|---|---|---|")
    for b in BASES:
        p(
            f"| {b} | {100 * shares[b][0]:.1f} % | {100 * shares[b][1]:.1f} % | {100 * shares[b][2]:.1f} % |"
        )
    p("")
    p(
        f"TOTAL one working system: USD {money(total[0])} to {money(total[1])} (mid {money(mid)}); "
        f"on prices that are ours: {100 * shares['ours'][2]:.0f} % of the mid ({100 * shares['ours'][0]:.0f} % of the low, {100 * shares['ours'][1]:.0f} % of the high)"
    )
    p("")
    p("Five lines that carry most of it (by mid):")
    p("")
    for i, g in enumerate(groups[:5], 1):
        m = (g["low"] + g["high"]) / 2
        p(
            f"{i}. {g['key']} ({g['scope']}, {g['basis']}): USD {money(g['low'])}-{money(g['high'])}, {100 * m / mid:.1f} % of the mid"
        )
    top5 = sum(g["low"] + g["high"] for g in groups[:5]) / 2 / mid
    p("")
    p(f"The five together: {100 * top5:.1f} % of the mid.")
    p("")

    # people by trade
    pp = a["people"]
    hp, lf = pp["hours_paid_per_worked_day"], pp["loaded_factor"]
    om = k.ops["mid"]
    p(
        f"## People by trade (site/reference_site.json 'crew'; wages BLS OEWS May 2025 means, which occupation is ours)"
    )
    p("")
    p(
        f"Hours paid (task 375, the award MA000020 over the reference window, 07:00-18:00 every day): a paid-hour weight of "
        f"{pp['award_weight']:.3f} on the hours worked, {hp[0]:g} h paid a worked day (ordinary-hour equivalents), {hp[1]:g} with a "
        f"{pp['award']['handover_h'][1]:g} h hand-over; the 7 days covered by rotating the crew, {pp['rota_people']:.2f} people on the "
        f"payroll a position ({pp['rota_people'] * pp['award']['ordinary_h_a_week']:.0f} h a week) at {pp['award']['ordinary_h_a_week']} "
        f"ordinary hours a week."
    )
    p("")
    p(
        f"USD a worked day at the reference crew, {sum(hp) / 2:g} h paid a worked day and a loaded factor of {sum(lf) / 2:g} (the mids of {hp[0]}-{hp[1]} h and {lf[0]}-{lf[1]})."
    )
    p("")
    p(
        "| trade | part | people low / ref / high | USD an hour | occupations (SOC) | USD a worked day |"
    )
    p("|---|---|---|---|---|---|")
    for _, tid, part, scales, n, _ in fig["crews"]["reference"]["rows"]:
        ns = " / ".join(
            str(next(x[4] for x in fig["crews"][c]["rows"] if x[1] == tid)) for c in CASES
        )
        unit = " a move" if scales == "move" else " a shift"
        occ = ", ".join(f"{o['n']} {o['soc']}" for o in pp["wages"][tid]["occupations"])
        p(
            f"| {tid.replace('_', ' ')} | {'the system' if part == 'system' else 'row end'} | {ns}{unit} | "
            f"{wage(a, tid):.2f} | {occ} | {om['by'][tid][2]:,.0f} |"
        )
    p(f"| **the system's** | | | | | **{om['people']:,.0f}** |")
    p(f"| **the whole site's** | | | | | **{om['people'] + om['others']:,.0f}** |")
    p("")

    # cost a watt
    hb, hm = hand_cents(a)
    ol, oh = k.ops["low"], k.ops["high"]
    p(
        f"## Cost a watt installed, US cents (the system: {k.mw:.3f} MW a day, rover-set; the whole site: {k.mw_site:.3f}, "
        f"the row-end crew's modules and its people added; site {fig['site_mw']:.1f} MWdc)"
    )
    p("")
    p(
        f"Per worked day: the system's people USD {ol['people']:,.0f}-{oh['people']:,.0f} (crew low-high), the row-end crew "
        f"USD {ol['others']:,.0f}-{oh['others']:,.0f}, power USD {ol['power']:,.0f}-{oh['power']:,.0f}; "
        f"wear {100 * ol['wear_share']:.0f}-{100 * oh['wear_share']:.0f} % of hardware a year (hardware USD {money(k.hw[0])}-{money(k.hw[1])}); "
        f"transport a site USD {ol['transport']:,.0f}-{oh['transport']:,.0f}."
    )
    p("")
    p(
        "| life | days worked | capital | people | power | wear | transport | the system low-high | mid | the whole site low-high | mid |"
    )
    p("|---|---|---|---|---|---|---|---|---|---|---|")
    ref = None
    for life in a["lives_years"]:
        for u in a["utilisations"]:
            lo, hi = k.cents("low", life, u), k.cents("high", life, u)
            cell = lambda n: f"{lo[n]:.3f}-{hi[n]:.3f}"
            m = k.total("mid", life, u)
            wl, wh, wm = (k.total(c, life, u, whole=True) for c in ("low", "high", "mid"))
            p(
                f"| {life} y | {100 * u:.0f} % | {cell('capital')} | {cell('people')} | {cell('power')} | {cell('wear')} | {cell('transport')} | "
                f"**{sum(lo.values()):.2f}-{sum(hi.values()):.2f}** | {m:.2f} | **{wl:.2f}-{wh:.2f}** | {wm:.2f} |"
            )
            if life == 5 and u == 0.8:
                ref = (sum(lo.values()), sum(hi.values()), m, wl, wh, wm, lo, hi)
    p("")
    p(
        f"By hand (run 335's sources): mechanical tracker labour {hb[0]:.2f}-{hb[1]:.2f} cents a watt "
        f"({a['hand']['hours_per_mw'][0]}-{a['hand']['hours_per_mw'][1]} h a MW at USD {a['hand']['usd_per_hour']} an hour); "
        f"setting modules only {hm[0]:.2f}-{hm[1]:.2f} ({a['hand']['modules_per_person_hour'][0]}-{a['hand']['modules_per_person_hour'][1]} modules a person-hour, {a['hand']['module_w']} W)."
    )
    p("")
    people_share = (ref[6]["people"] + ref[7]["people"]) / (ref[0] + ref[1])
    p(
        f"REFERENCE 5 y, 80 % of days: the system {ref[0]:.2f}-{ref[1]:.2f} cents a watt (mid {ref[2]:.2f}; people {100 * people_share:.0f} % of it), "
        f"the whole site {ref[3]:.2f}-{ref[4]:.2f} (mid {ref[5]:.2f}); by hand {hb[0]:.2f}-{hb[1]:.2f}"
    )
    p(
        f"AGAINST HAND (tracker labour {hb[0]:.2f}-{hb[1]:.2f}): the system {verdict(ref[0], ref[1], hb)}, "
        f"the whole site {verdict(ref[3], ref[4], hb)}; mids {ref[2]:.2f} and {ref[5]:.2f} against the hand's bottom {hb[0]:.2f}: "
        f"{'below' if ref[2] < hb[0] else 'not below'} and {'below' if ref[5] < hb[0] else 'not below'}. "
        f"Against setting modules only ({hm[0]:.2f}-{hm[1]:.2f}): the system {verdict(ref[0], ref[1], hm)}, the whole site {verdict(ref[3], ref[4], hm)}"
    )
    p("")

    # sensitivity at 5 y, 80 %
    base = k.total("mid", 5, 0.8)
    mean_wage = (
        om["people"] / (sh["reference"]["system"] * sum(hp) / 2 * sum(lf) / 2)
        if sh["reference"]["system"]
        else 0.0
    )
    one = sum(hp) / 2 * sum(lf) / 2 * mean_wage
    sw = [
        ("days worked 50 % / 80 %", k.total("mid", 5, 0.5), base),
        ("life 3 y / 10 y", k.total("mid", 3, 0.8), k.total("mid", 10, 0.8)),
        (
            "capital at its low / high",
            k.total("mid", 5, 0.8, capital=k.cap[0]),
            k.total("mid", 5, 0.8, capital=k.cap[1]),
        ),
        (
            "the crew by trade at its low / high case (site_crew.py), at the mid hours and factor",
            k.total("mid", 5, 0.8, people=operating_crew(a, fig, "low")),
            k.total("mid", 5, 0.8, people=operating_crew(a, fig, "high")),
        ),
        (
            f"hours paid {hp[0]} / {hp[1]} h x loaded factor {lf[0]} / {lf[1]}, the reference crew",
            k.total(
                "mid", 5, 0.8, people=om["people"] * hp[0] * lf[0] / (sum(hp) / 2 * sum(lf) / 2)
            ),
            k.total(
                "mid", 5, 0.8, people=om["people"] * hp[1] * lf[1] / (sum(hp) / 2 * sum(lf) / 2)
            ),
        ),
        (
            f"one person a shift less / more (USD {mean_wage:.2f} an hour, the system's mean)",
            k.total("mid", 5, 0.8, people=om["people"] - one),
            k.total("mid", 5, 0.8, people=om["people"] + one),
        ),
        (
            f"the site model's MW a day -10 % / +10 % ({0.9 * k.mw:.3f} / {1.1 * k.mw:.3f})",
            k.total("mid", 5, 0.8, mw=0.9 * k.mw),
            k.total("mid", 5, 0.8, mw=1.1 * k.mw),
        ),
        (
            "wear 5 % / 10 % of hardware a year",
            k.total("mid", 5, 0.8, wear_share=ol["wear_share"]),
            k.total("mid", 5, 0.8, wear_share=oh["wear_share"]),
        ),
        (
            "transport a site low / high",
            k.total("mid", 5, 0.8, transport=ol["transport"]),
            k.total("mid", 5, 0.8, transport=oh["transport"]),
        ),
        (
            "power low / high",
            k.total("mid", 5, 0.8, power=ol["power"]),
            k.total("mid", 5, 0.8, power=oh["power"]),
        ),
        (
            f"capital charged at {100 * a['capital_recovery']['interest_sensitivity']:.0f} %/yr / none",
            k.total("mid", 5, 0.8, interest=a["capital_recovery"]["interest_sensitivity"]),
            base,
        ),
    ]
    sw.sort(key=lambda s: (-round(abs(s[1] - s[2]), 6), s[0]))
    p(
        f"## Sensitivity of the system's cost a watt at 5 y and 80 % of days, mid case {base:.3f} cents a watt"
    )
    p("")
    p("| assumption swung (others at mid) | first | second | swing |")
    p("|---|---|---|---|")
    for name, x, y in sw:
        p(f"| {name} | {x:.3f} | {y:.3f} | {abs(x - y):.3f} |")
    p("")
    p("MOST SENSITIVE: " + "; ".join(f"{s[0]} ({s[1]:.3f} / {s[2]:.3f})" for s in sw[:3]))
    p("")
    return "\n".join(out)


def operating_crew(a, fig, case):
    """The system's people a worked day with the crew of a case, at the mid hours and factor."""
    pp = a["people"]
    by = people_a_day(
        a, fig, case, sum(pp["hours_paid_per_worked_day"]) / 2, sum(pp["loaded_factor"]) / 2
    )
    return sum(v[2] for v in by.values() if v[0] == "system")


# ---------------------------------------------------------------- the summary (task 403)
# The README's summary bullets and "What the figures say" repeat the output's figures: they are written from the
# committed output block by summary(), never typed (site_cost.py --write; --check and //docs/site-cost:summary_test
# fail when they differ).

OUTPUT_RE = re.compile(r"<!-- site_cost output -->\n```\n(.*?)```\n<!-- end -->", re.S)


def begin(name):
    return f"<!-- site_cost.py --write: begin {name} (from the output below; do not edit) -->"


def end(name):
    return f"<!-- site_cost.py --write: end {name} -->"


def _one(pattern, text, what):
    m = re.search(pattern, text, re.M)
    if not m:
        raise ValueError(f"site_cost: no {what} in the output")
    return m


def _f(x):
    return float(x.replace(",", ""))


def _verdict(v):
    return {
        "overlapping hand": "overlaps the hand's",
        "below hand": "lies below the hand's",
        "above hand": "lies above the hand's",
    }.get(v, v)


def _within(x, lo, hi):
    return "below" if x < lo else ("above" if x > hi else "inside")


def summary(text):
    """The README's summary blocks, from an output of report()."""
    m = _one(
        r"^TOTAL one working system: USD ([\d.]+) M to ([\d.]+) M \(mid ([\d.]+) M\); on prices that are ours: "
        r"(\d+) % of the mid",
        text,
        "total",
    )
    cap = m.group(1, 2, 3)
    ours = int(m.group(4))
    tot = {
        k: (_f(a), _f(b))
        for k, a, b in re.findall(
            r"^\| \**(.+?)\** \| \**([\d,]+)\** \| \**([\d,]+)\** \|$", text, re.M
        )
    }
    fleet = int(_one(r"^cell \S+ \(\S+\), fleet (\d+),", text, "fleet").group(1))
    mid = sum(tot["one working system"]) / 2
    spares = [sum(tot[k][i] for k in tot if k.startswith("spares kit")) / 1e6 for i in (0, 1)]
    rovers = 100 * sum(tot[f"{fleet} rovers"]) / 2 / mid
    shares = {
        b: float(x)
        for b, x in re.findall(r"^\| (\w+) \| [\d.]+ % \| [\d.]+ % \| ([\d.]+) % \|$", text, re.M)
    }
    published = 100 - shares["ours"]
    m = _one(
        r"^rover-set: (\d+) modules a day, ([\d.]+) MW a day; the row-end crew's: (\d+) modules a day",
        text,
        "site",
    )
    mods, mw, rowend = int(m.group(1)), m.group(2), int(m.group(3))
    m = _one(
        r"^REFERENCE 5 y, 80 % of days: the system ([\d.]+)-([\d.]+) cents a watt \(mid ([\d.]+); people (\d+) % of "
        r"it\), the whole site ([\d.]+)-([\d.]+) \(mid ([\d.]+)\)",
        text,
        "reference",
    )
    sys_lo, sys_hi, sys_mid, people, w_lo, w_hi, w_mid = m.groups()
    m = _one(
        r"^By hand \(run 335's sources\): mechanical tracker labour ([\d.]+)-([\d.]+) cents a watt .*setting modules "
        r"only ([\d.]+)-([\d.]+)",
        text,
        "hand",
    )
    hb, hm = m.group(1, 2), m.group(3, 4)
    m = _one(
        r"^AGAINST HAND \(tracker labour [\d.-]+\): the system ([\w ]+), the whole site ([\w ]+);",
        text,
        "verdict",
    )
    v_sys, v_site = m.group(1, 2)
    m = _one(
        r"^people a shift low / reference / high: the system's (\d+) / (\d+) / (\d+), the row-end crew (\d+) / (\d+) / "
        r"(\d+)",
        text,
        "people",
    )
    crew_low, crew_ref, row_ref = m.group(1), m.group(2), m.group(5)
    most = _one(r"^MOST SENSITIVE: (.*)$", text, "most sensitive").group(1)
    m = _one(
        r"^\| the site model's MW a day -10 % / \+10 % \([\d.]+ / [\d.]+\) \| ([\d.]+) \| ([\d.]+) \|",
        text,
        "MW swing",
    )
    mw_swing = m.group(1, 2)
    low_crew = _one(
        r"^\| the crew by trade at its low / high case .*? \| ([\d.]+) \| ([\d.]+) \|",
        text,
        "crew swing",
    ).group(1)
    m = _one(
        r"^USD a worked day at the reference crew, ([\d.]+) h paid a worked day", text, "hours paid"
    )
    hours_mid = m.group(1)
    usd_sys = _one(
        r"^\| \*\*the system's\*\* \|.*\| \*\*([\d,]+)\*\* \|$", text, "the system's people"
    ).group(1)
    row = _one(
        r"^\| 5 y \| 80 % \| ([\d.]+)-([\d.]+) \| ([\d.]+)-([\d.]+) \|", text, "5 y 80 % row"
    )
    capital, people_mid = row.group(1, 2), (_f(row.group(3)) + _f(row.group(4))) / 2
    hlo, hhi = _f(hb[0]), _f(hb[1])

    s = [
        f"- **Capital: USD {cap[0]} M to {cap[1]} M (mid {cap[2]} M).** The spares kit is USD {spares[0]:.2f}-"
        f"{spares[1]:.2f} M of it.",
        f"- **{ours} % of the mid rests on prices that are ours.** Published list, dealer and used-market prices",
        f"  carry {published:.0f} %. The {fleet} rovers are {rovers:.0f} % of the mid, and no part of a rover's price is "
        f"known beyond its",
        "  sensors and scanners.",
        f"- **At 5 years and 80 % of days worked, the system costs {sys_lo}-{sys_hi} cents a watt installed (mid "
        f"{sys_mid})**,",
        f"  over the {mods:,} modules a day ({mw} MW) the rovers set. **The whole site, with the row-end crew's",
        f"  people and its {rowend:,} modules a day added, costs {w_lo}-{w_hi} (mid {w_mid}).** By hand, mechanical "
        f"tracker",
        f"  labour costs {hb[0]}-{hb[1]} cents a watt, and setting modules alone {hm[0]}-{hm[1]} (run 335's sources).",
        f"- **At the reference the system's range {_verdict(v_sys)}, and so does the whole site's**"
        if v_sys == v_site
        else f"- **At the reference the system's range {_verdict(v_sys)}, the whole site's {_verdict(v_site)}**",
        f"  (tracker labour {hb[0]}-{hb[1]}).",
        f"  The system's mid ({sys_mid}) lies {_within(_f(sys_mid), hlo, hhi)} the hand's range, the whole site's "
        f"({w_mid}) {_within(_f(w_mid), hlo, hhi)} it.",
        f"- **People are {people} % of the system's figure** (at the reference, low and high together): {crew_ref} a "
        f"shift on",
        f"  the system and {row_ref} at the row end (task 347's crew).",
        f"- **The three assumptions it is most sensitive to** (the system at 5 y, 80 %, mid {sys_mid}): {most}.",
        f"  The site model's MW a day: ±10 % gives {mw_swing[0]} / {mw_swing[1]}.",
    ]
    holds = _f(sys_mid) < hlo
    w = [
        f"- **People carry most of the figure.** {crew_ref} people a shift on the system, each trade at its own wage "
        f"and",
        f"  paid {hours_mid} h a worked day at the mid, cost USD {usd_sys} a worked day. Spread over {mw} MW a day, "
        f"people",
        f"  alone are {people_mid:.2f} cents a watt at the mid.",
        f"- **Capital is {capital[0]}-{capital[1]} cents a watt at 5 y and 80 %** (history, not rerun: 0.09-0.21 at "
        f"the 20 h window",
        "  before task 375, when the same system set about twice the watts a year).",
        f"- **Below hand {'holds at the mid' if holds else 'does not hold'}.** At the reference the system's range "
        f"({sys_lo}-{sys_hi}) {_verdict(v_sys)}",
        f"  ({hb[0]}-{hb[1]}), and its mid ({sys_mid}) lies {_within(_f(sys_mid), hlo, hhi)} the hand's range. The low "
        f"crew alone",
        f"  ({crew_low} a shift, other inputs at mid) gives {low_crew}, {_within(_f(low_crew), hlo, hhi)} the hand's "
        f"range. Run 335 found this labour",
        "  under 1 % of a plant's cost: the system's case is time kept and scarce people, not cents a watt.",
        f"- **What would move it most:** fewer people on the system (the low crew of {crew_low} a shift gives "
        f"{low_crew}), more",
        "  modules a day (an attendant clearing stops in 1 min, `site_sensitivity.py --reset`), and longer",
        '  lawful hours (the case "if night work were approved", site/README.md).',
    ]
    # Task 404: the award's figures in "Cost a watt: how it is counted" and the rovers' total in "What it does not settle".
    m = _one(
        r"^Hours paid \(task 375, [^)]*\): a paid-hour weight of ([\d.]+) on the hours worked, ([\d.]+) h paid a worked "
        r"day \(ordinary-hour equivalents\), ([\d.]+) with a ([\d.]+) h hand-over; the 7 days covered by rotating the "
        r"crew, ([\d.]+) people on the payroll a position \((\d+) h a week\) at (\d+) ordinary hours a week",
        text,
        "award",
    )
    weight, h_lo, h_hi, hand_over, rota, week, ordinary = m.groups()
    m = _one(
        r"^USD a worked day at the reference crew, ([\d.]+) h paid a worked day and a loaded factor of ([\d.]+) \(the "
        r"mids of [\d.]+-[\d.]+ h and ([\d.]+)-([\d.]+)\)",
        text,
        "loaded factor",
    )
    lf_mid, lf_lo, lf_hi = m.group(2), m.group(3), m.group(4)
    award = [
        f"- **Hours paid, from the output below:** the award's rates over the window give **{weight}** paid hours an hour",
        f"  worked, **{h_lo} h** paid a worked day (ordinary-hour equivalents), and {h_hi} h with a {hand_over} h hand-over",
        f"  each day (ours). Covering 7 days lawfully means rotating the crew: {week} h a week a position over {ordinary}",
        f"  ordinary hours a person is {rota} people on the payroll a position; the rotation changes the head count, not",
        f"  the hours paid. The low case takes each trade's low people, {h_lo} h and {lf_lo}; the high takes the high,",
        f"  {h_hi} h and {lf_hi}; the mid takes the reference crew at {hours_mid} h and {lf_mid}.",
    ]
    rv = tot[f"{fleet} rovers"]
    rover = [
        "- **The rover has no maker's price for anything but its sensors and scanners.** The %d rovers are"
        % fleet,
        "  USD %.2f-%.2f M of the total. A costed rover design, or a builder's quote for one, would move the"
        % (rv[0] / 1e6, rv[1] / 1e6),
        "  share of ours more than any other line.",
    ]
    return {"summary": s, "what the figures say": w, "award": award, "rover total": rover}


def with_summary(readme, text):
    """The README with its summary blocks written from the output text."""
    for name, lines in summary(text).items():
        i, j = readme.find(begin(name)), readme.find(end(name))
        if i < 0 or j < i:
            raise ValueError(f"site_cost: README.md has no markers for {name}")
        readme = (
            readme[:i]
            + "\n".join([begin(name)] + lines + [end(name)])
            + readme[j + len(end(name)) :]
        )
    return readme


def stale(readme, text=None):
    """What README.md does not show as the output gives it (text: a fresh output; None: the README's own copy)."""
    m = OUTPUT_RE.search(readme)
    if not m:
        return ["README.md has no output block"]
    out = []
    if text is not None and m.group(1).rstrip("\n") != text.rstrip("\n"):
        out.append("README.md's copy of the output differs from a run at this tree")
    if with_summary(readme, m.group(1)) != readme:
        out.append("README.md's summary blocks are not what its output gives")
    return out


def main(argv):
    if "--check" in argv and "--full" not in argv:
        why = quick_check()
        if why is None:
            return
        print("site_cost --check: running the model (%s)" % why, file=sys.stderr)
    fig = site_figures()
    a, prices, rows = load(fig["layout"])
    for pr in prices:
        if pr["basis"]:
            assert pr["basis"] in BASES, pr["key"]
    if not rows:
        raise SystemExit(
            "site_cost: no row of rover_cell/mass/rows.csv names the layout %s" % fig["layout"]
        )
    text = report(a, prices, rows, fig)
    print(text)
    path = HERE / "README.md"
    readme = path.read_text()
    if "--write" in argv:
        m = OUTPUT_RE.search(readme)
        readme = readme[: m.start(1)] + text.rstrip("\n") + "\n" + readme[m.end(1) :]
        path.write_text(with_summary(readme, text))
        import site_figures as sf

        fp, commit = inputs_fingerprint()
        sf.write_stamp(
            str(STAMP),
            "python3 -I docs/site-cost/site_cost.py --write",
            fp,
            commit,
            OUTPUT_RE.search(path.read_text()).group(1),
        )
        print("site_cost --write: README.md's output and summary written")
    elif "--check" in argv:
        bad = stale(readme, text)
        if bad:
            raise SystemExit(
                "site_cost --check: "
                + "; ".join(bad)
                + "; run python3 -I docs/site-cost/site_cost.py --write"
            )
        print(
            "site_cost --check: ok (every row priced, every trade paid; README's output and summary match)"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
