#!/usr/bin/env python3
"""site_regions.py: the modules a day a builder could expect in their own region, beside the reference farm
(task 507; the study is tasks 492 and 504, docs/site-typical/).

    python3 site/site_regions.py [--tree DIR] [--quick] [--write | --check [--full]]

Prints, offline, from docs/site-typical/results.json (each sampled farm's hours worked a day after the weather and
its mud share, by 492's chain, under "corrected" by 504's and under "insitu" by 514's) and the tree's site model
(site_run.run_case on site_inputs.read, so the modules a day follow the chosen cell version): a table by region (US
dry West, Texas and Southeast; US Midwest/Northeast by the corrected chain; the US; Australia; all), each with the
draws it counts, the MW they stand for, mud % and modules a day at P25 / median / P75 (MW-weighted, typical.py's
wq), and how far the region's chain was checked on the ground; Bomen run on the farms' basis and the reference
figure beside it; the draws left out and why; and how far one draw moves each quantile (the margin). No network:
ERA5 is not read here.

--quick takes the farms' modules a day from results.json as committed (only Bomen's two cases are run): a check
of the machinery, not the figures. --write writes the output to docs/site-regions/regions.md, its stamp
docs/site-regions/fingerprint.json (site_figures.fingerprint with INPUT_FILES, the commit it ran at, a hash of the
output) and the block of site/README.md between its markers. --check passes without running the model when the
stamp vouches for the committed output at the tree's fingerprint and the README block is the output's; otherwise
(or with --full) it runs the model and compares. The publish job (tools/publish/publish.py, generator
site-regions) runs --write on main whenever the fingerprint moves; never on a branch.
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RESULTS = os.path.join("docs", "site-typical", "results.json")
INPUT_FILES = ("site/site_regions.py", "docs/site-typical/results.json")
OUT = os.path.join("docs", "site-regions", "regions.md")
STAMP = os.path.join("docs", "site-regions", "fingerprint.json")
README = os.path.join("site", "README.md")
BEGIN = "<!-- site_regions.py --write: begin (from docs/site-regions/regions.md; do not edit) -->"
END = "<!-- site_regions.py --write: end -->"

# typical.py's groups (task 504): the six humid Midwest/Northeast draws by the corrected chain.
MIDWEST = ("US-407235", "US-407314", "US-407207", "US-406727", "US-405831", "US-406959")
POWELLS = "US-404814"  # humid Virginia, 492's chain (73.4 %): no correction carried to it (504)

CHECKED = {
    "dry": "In-situ moisture at 3 of 13 farms (511, python3 -I docs/site-typical/insitu_511.py): at Robins AFB and SR "
    "Toombs (GA), AEMN stations 11 and 17 km away on the same sandy soils put 0.3 and 0.8 % of days of a year "
    "over the limit where the chain puts 0.6 and 6.1 % (a 30 cm sensor, daily: the only open record there); "
    "the thresholds matching the stations lie within the chain's +-0.026 band, so the shares stand. Waco's (TX) "
    "is unchecked: SCAN Riesel (26 km) is on a silty clay, where the chain overstates (84 % of hours against "
    "55 %) because that clay's limit lies at its wilting point, as ANSON's does.",
    "midwest": "Corrected chain (504): in-situ moisture stations at 2 of the 6 farms (Darien WI, Arche OH) and dated "
    "boring logs near Arche (8 of 13 agree); the other 4 corrected by the same rule, unchecked.",
    "us": "Its two parts' checks: the Midwest/Northeast at 2 farms of 6, the dry regions at 3 of 13 (one of them, "
    "Waco, on another soil).",
    "au": "Soil classes from a texture rule (SLGA), checked by dated logs at 1 farm of 8 (Wellington, where the "
    "logged clay leaves its share at 0 %) and by in-situ moisture at 2 (514, python3 -I "
    "docs/site-typical/insitu_514.py). Darlington Point corrected: OzNet Y2 (4 km, 0-5 cm, same sandy clay "
    "loam), over the 2.5 years its probe reads the wet range (2015-20), puts 34 % of hours over the farm's limit "
    "where ERA5-Land through the chain puts 51 %; the ERA5-Land threshold matching it (0.259, against the "
    "chain's 0.209) gives a share of 29 % (was 51 %). Y4 (9 km) and Y2 after Feb 2020 never read above 0.22, "
    "under the soil's field capacity (0.29), and are not used. Sunraysia untested: OzNet M5 (17 km, same "
    "soil) never reads above 0.21 in 2001-14, so its 6 % stands as the chain gives it. The other 4 farms with a "
    "share: no open in-situ record within 50 km.",
    "all": "As its regions: compared with the ground at 7 farms of 27.",
    "bomen": "Checked by 9 dated strength logs within 44 km (477).",
}


def load(tree):
    with open(os.path.join(tree, RESULTS)) as f:
        return json.load(f)


def wq(vals, p):
    """Weighted quantile (typical.py's): the inverse of the midpoint-interpolated weighted distribution."""
    v = sorted(vals)
    tot = sum(w for _, w in v)
    cum, pts = 0.0, []
    for x, w in v:
        pts.append(((cum + w / 2) / tot, x))
        cum += w
    if p <= pts[0][0]:
        return pts[0][1]
    for (p0, x0), (p1, x1) in zip(pts, pts[1:]):
        if p <= p1:
            return x0 + (x1 - x0) * (p - p0) / (p1 - p0)
    return pts[-1][1]


def below(vals, b):
    tot = sum(w for _, w in vals)
    return sum(w * (1.0 if x < b else 0.5 if x == b else 0.0) for x, w in vals) / tot


class Model:
    """modules a day for (hours worked a day after the weather, mud % of them) by the tree's site model,
    as typical.py's model(): only hours_a_day and mud_days differ from the reference."""

    def __init__(self, tree, quick):
        import site_inputs
        import site_run

        self.run_case, self.inp, self.quick, self.cache = (
            site_run.run_case,
            site_inputs.read(tree),
            quick,
            {},
        )
        self.version = self.inp["version"]

    def reference(self):
        return round(self.run_case(self.inp)["modules_per_day"], 1)

    def __call__(self, hours, mud_pct, committed=None):
        if self.quick and committed is not None:
            return committed
        key = (hours, mud_pct)
        if key not in self.cache:
            if hours * (1 - mud_pct / 100.0) < 0.005:  # no hour left to work: never built
                self.cache[key] = 0.0
            else:
                r = self.run_case(
                    self.inp, overrides={"hours_a_day": hours, "mud_days": mud_pct / 100.0}
                )
                self.cache[key] = round(r["modules_per_day"], 1)
        return self.cache[key]


def draws(res, model):
    """Every draw with its region, chain, mud % and modules a day; left-out draws carry 'why'."""
    cor = res["corrected"]["plants"]
    ins = res.get("insitu", {}).get(
        "plants", {}
    )  # task 514: draws whose threshold in-situ moisture corrects
    out = []
    for p in res["plants"]:
        d = dict(
            id=p["id"],
            name=p["name"],
            state=p["state"],
            country=p["country"],
            mw=float(p["mw"]),
            step_mw=p["step_mw"],
            uscs=p.get("uscs"),
        )
        src = p
        if p["id"] in MIDWEST:
            d["region"], d["chain"] = "midwest", "504 corrected"
            src = cor[p["id"]]
        elif p["country"] == "AU":
            d["region"] = "au"
            if p["id"] in ins:
                src, d["chain"] = ins[p["id"]], "492, threshold matched to in-situ moisture (514)"
            elif p["id"] in cor and cor[p["id"]].get("group") == "au_bore":
                src, d["chain"] = cor[p["id"]], "492, class from logs"
            else:
                d["chain"] = "492, class by the AU rule"
        else:
            d["region"], d["chain"] = "dry", "492"
        if "mid_pct" not in src:
            d["why"] = (
                "no relation: topsoil %s, a sand whose strength never falls to the rover's limit, so the "
                "chain gives no mud share" % p.get("uscs")
            )
        elif p.get("below_wp") and p["id"] not in MIDWEST and src is p:
            d["why"] = (
                "out of the chain's range: its limit moisture (%.3f) lies below its topsoil's wilting point "
                "(%.3f), so every hour but the driest is mud (%.1f %%)"
                % (p["theta_limit"], p["wp"], p["mid_pct"])
            )
        elif p["id"] == POWELLS:
            d["why"] = (
                "humid and not corrected: 492's chain gives %.1f %% mud; 504's station check does not reach "
                "its sandy clay (SC), so no checked figure exists" % p["mid_pct"]
            )
        d["hours"] = src["hours_weather"]
        if "mid_pct" in src:
            d["mud"] = src["mid_pct"]
            d["modules"] = model(src["hours_weather"], src["mid_pct"], src.get("modules"))
        out.append(d)
    return out


REGIONS = (
    ("US dry: West, Texas and Southeast (492's chain)", "dry", lambda d: d["region"] == "dry"),
    ("US Midwest/Northeast (504's corrected chain)", "midwest", lambda d: d["region"] == "midwest"),
    ("US, both above", "us", lambda d: d["country"] == "US"),
    (
        "Australia (492's chain, AU soil rule; Darlington Point by in-situ moisture)",
        "au",
        lambda d: d["country"] == "AU",
    ),
    ("All shown, US and Australia by MW", "all", lambda d: True),
)


def stats(ds):
    mud = [(d["mud"], d["step_mw"]) for d in ds]
    mod = [(d["modules"], d["step_mw"]) for d in ds]
    return (
        [wq(mud, q) for q in (0.25, 0.5, 0.75)],
        [wq(mod, q) for q in (0.25, 0.5, 0.75)],
        mud,
        mod,
    )


def th(x):
    return "{:,}".format(int(round(x)))


def lines(tree, quick):
    import site_inputs

    res = load(tree)
    model = Model(tree, quick)
    ds = draws(res, model)
    shown = [d for d in ds if "modules" in d and "why" not in d]
    be = res["checks"]["bomen_everyday"]
    bomen = model(be["hours_weather"], be["mid_pct"], be.get("modules") if quick else None)
    ref = model.reference()
    ops = model.inp["site"]["operations"]
    ref_mud = 100 * site_inputs.value(ops, "mud_days")
    ref_h = site_inputs.value(ops, "hours_a_day")
    commit = site_inputs.commit_of(tree, model.inp["files"] + list(INPUT_FILES))
    out = []
    w = out.append
    w(
        "Simulation: the site model at `%s` (cell %s, one working system: 10 rovers, the reference's layout and "
        "uptime) run at each sampled farm's hours worked after its weather and its mud share. Not a build record; "
        "the farms' weather and ground are ERA5 and ERA5-Land with soil maps, checked on the ground only where the "
        "last column says.%s"
        % (
            commit,
            model.version,
            " QUICK: the farms' modules a day are results.json's as committed, not this tree's."
            if quick
            else "",
        )
    )
    w("")
    w(
        "| Region | Draws counted (of drawn) | MW they stand for | Mud, %% of hours worked: P25 / median / P75 | "
        "Modules a day: P25 / median / P75 | Share of its MW below Bomen run alike (%s a day) | "
        "How it was checked on the ground |" % th(bomen)
    )
    w("|---|---|---|---|---|---|---|")
    margins = []
    for label, key, sel in REGIONS:
        drawn = [d for d in ds if sel(d)]
        got = [d for d in shown if sel(d)]
        (m25, m50, m75), (q25, q50, q75), mud, mod = stats(got)
        w(
            "| %s | %d of %d | %s | %.1f / **%.1f** / %.1f | %s / **%s** / %s | %.0f %% | %s |"
            % (
                label,
                len(got),
                len(drawn),
                th(sum(x for _, x in mod)),
                m25,
                m50,
                m75,
                th(q25),
                th(q50),
                th(q75),
                100 * below(mod, bomen),
                CHECKED[key],
            )
        )
        base = [q25, q50, q75]
        worst = [(0.0, "-")] * 3
        for d in got:
            rest = [x for x in got if x is not d]
            if not rest:
                continue
            q = stats(rest)[1]
            worst = [
                max(worst[i], (q[i] - base[i], d["name"]), key=lambda t: abs(t[0]))
                for i in range(3)
            ]
        margins.append((label, base, worst))
    w(
        "| Bomen (NSW), run as the farms are: 07-18 every day, ERA5 weather at its point, no holiday off | - | "
        "120.6 MWdc | **%.1f** | **%s** | - | %s |" % (be["mid_pct"], th(bomen), CHECKED["bomen"])
    )
    w(
        "| **The reference figure**: Bomen as the site figure runs it, NSW public holidays off, the reference's "
        "weather tables | - | 120.6 MWdc | %.1f | **%s** | - | %s |"
        % (ref_mud, th(ref), CHECKED["bomen"])
    )
    w("")
    w(
        "The two Bomen rows differ by %+.1f modules a day (%s against %s) only in how the days are counted, not in "
        "the ground: the farms are all run at 07-18 every day with no holiday off and their weather from ERA5 at "
        "their own point (Bomen so: %.2f h a day after the weather, mud %.2f %%), while the reference keeps NSW "
        "public holidays off and the weather tables of the reference site (%.2f h a day after the weather, mud %.2f %%). "
        "Compare a region with the first Bomen row; the second is the site figure as published."
        % (bomen - ref, th(bomen), th(ref), be["hours_weather"], be["mid_pct"], ref_h, ref_mud)
    )
    w("")
    w(
        "Each draw stands for its country's step of MW in the sample (sample.csv `step_mw`: each US draw %s MW, each "
        "Australian %s MW), so the quantiles are MW-weighted, and Australia's 8 draws weigh %.0f %% of all shown."
        % (
            th(ds[0]["step_mw"]),
            th([d for d in ds if d["country"] == "AU"][0]["step_mw"]),
            100
            * sum(d["step_mw"] for d in shown if d["country"] == "AU")
            / sum(d["step_mw"] for d in shown),
        )
    )
    w("")
    w("Left out of every quantile above:")
    w("")
    w("| Draw | State | Its own MW | MW it stands for | Why |")
    w("|---|---|---|---|---|")
    for d in ds:
        if "why" in d:
            w(
                "| %s | %s | %s | %s | %s |"
                % (d["name"], d["state"], th(d["mw"]), th(d["step_mw"]), d["why"])
            )
    left = [d for d in ds if "why" in d and d["country"] == "US"]
    w("")
    w(
        "So the US rows stand for %s of the %s MW the US draws stand for (%.0f %%)."
        % (
            th(sum(d["step_mw"] for d in shown if d["country"] == "US")),
            th(sum(d["step_mw"] for d in ds if d["country"] == "US")),
            100
            * (
                1
                - sum(d["step_mw"] for d in left)
                / sum(d["step_mw"] for d in ds if d["country"] == "US")
            ),
        )
    )
    w("")
    w(
        "How far one draw moves each figure (the margin): the largest change of modules a day at P25 / median / P75 "
        "when any one draw of the region is left out, and the draw."
    )
    w("")
    w("| Region | P25 | Median | P75 |")
    w("|---|---|---|---|")
    for label, base, worst in margins:
        w(
            "| %s | %s | %s | %s |"
            % (label, *("%s: %+d (%s)" % (th(b), round(x), n) for b, (x, n) in zip(base, worst)))
        )
    w("")
    us504 = [d for d in ds if d["country"] == "US" and "mud" in d]
    q = stats(us504)[1]
    w(
        "For continuity with 504's table (US with ANSON counted at its 100 %% and Powells Creek by 492's chain, %d "
        "draws): %s / %s / %s modules a day." % (len(us504), th(q[0]), th(q[1]), th(q[2]))
    )
    return "\n".join(out) + "\n"


def readme_block(text):
    return BEGIN + "\n\n" + text + "\n" + END


def with_block(readme, block):
    i, j = readme.find(BEGIN), readme.find(END)
    if i < 0 or j < i:
        sys.exit("site_regions.py: %s has no markers (%s ... %s)" % (README, BEGIN, END))
    return readme[:i] + block + readme[j + len(END) :]


def unstamped(text):
    """The output without the commit it names (a rerun at a later commit compares equal)."""
    return re.sub(r"the site model at `[^`]*`", "the site model at `-`", text, count=1)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--quick", action="store_true")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument(
        "--full", action="store_true", help="--check: run the model even when the stamp vouches"
    )
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    out_path, readme_path = os.path.join(tree, OUT), os.path.join(tree, README)
    old = open(out_path).read() if os.path.isfile(out_path) else ""
    if a.check and not a.full and not a.quick:
        import site_figures

        fp, _ = site_figures.fingerprint(tree, INPUT_FILES)
        why = site_figures.stamp_stale(os.path.join(tree, STAMP), fp, old)
        if why is None:
            readme = open(readme_path).read()
            if with_block(readme, readme_block(old)) != readme:
                print(
                    "site_regions.py: %s is stale: run python3 site/site_regions.py --write"
                    % README
                )
                return 1
            print(
                "site_regions.py --check: ok (fingerprint %s: the inputs are those of the committed output; "
                "--full runs the model)" % fp
            )
            return 0
        print("site_regions.py --check: running the model (%s)" % why)
    if (a.write or a.check) and a.quick:
        sys.exit("site_regions.py: --write and --check need the model's figures, not --quick")
    text = lines(tree, a.quick)
    if not (a.write or a.check):
        sys.stdout.write(text)
        return 0
    readme = open(readme_path).read()
    if a.check:
        bad = []
        if unstamped(old) != unstamped(text):
            bad.append(OUT)
        if with_block(readme, readme_block(old)) != readme:
            bad.append(README)
        for p in bad:
            print("site_regions.py: %s is stale: run python3 site/site_regions.py --write" % p)
        return 1 if bad else 0
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="\n") as f:
        f.write(text)
    with open(readme_path, "w", newline="\n") as f:
        f.write(with_block(readme, readme_block(text)))
    import site_figures

    fp, commit = site_figures.fingerprint(tree, INPUT_FILES)
    site_figures.write_stamp(
        os.path.join(tree, STAMP), "python3 site/site_regions.py --write", fp, commit, text
    )
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
