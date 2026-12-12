#!/usr/bin/env python3
"""build.py: the project's public landing page, written from the tree it runs in.

    python3 tools/landing/build.py --out DIR [--tree TREE] [--commit TEXT]

Writes a static site to DIR (index.html, style.css, the pictures under media/, figures.json):
no server, no tracking, no scripts. Every number on the page is read from TREE's committed
files or computed by TREE's site model at build time (site/site_run.py's reference case, about
45 s); the template (page.html) holds words only, and tools/landing/landing_test.py holds each
figure to its source. The page says at the top and beside each figure that it is a simulation
and names the commit it was built from (git at TREE, else GITHUB_SHA, else --commit).

What it reads at TREE:
  site/                         the site model: modules a day, days, crew, the site half built
  site/reference_site.json      the assumptions shown (values, basis and reasons)
  rover_cell/versions.json      the cell's version the site model reads, its scorecards (seconds
                                a module, mass in transit, process seconds) and recording; the
                                chart of seconds a module by version
  field_placement/recording.json  the rover's placement recording and its seconds
  docs/landing/films.json       the page's four videos (cell, module, placement, site), shown
                                whatever version, recording or figures the tree has, and what
                                each is a recording of; one that is not of the page's figures
                                says so (C18: they change only on the owner's word,
                                docs/landing/approved.json)
  */landing.json                further pictures a later task adds (tools/landing/README.md)

Three pictures in the joint's section are not computed from the tree: the rivet that needs no
clip (drawing.rivet_guide(): the project's concept, marked as not yet calculated) and, beside it
for contrast, the clip and rivet of another maker's published patent application
(drawing.rivet_clip(), CLIP_PATENT: cited, and said to be neither ours nor simulated) and a
lockbolt placed by hand (drawing.lockbolt(): a generic one). All three are schematics moved by
the stylesheet alone, and each carries a boxed estimate of one joint's parts (JOINT_PRICE).
"""

import argparse
import datetime
import glob
import gzip
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawing  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "evolution"))
import gates as gate_rules  # noqa: E402  (task 453: a gate's limit and verdict from layout/gate_rules.json)

REPO = "https://github.com/org-004/solar-bay-assembly"
ORG = "https://github.com/org-004"
DASHBOARD = "https://org-004.github.io/org/"
PLACEMENT_RECORD = "field_placement/recording.json"
ICONS = (
    "favicon.svg",
    "favicon.png",
    "apple-touch-icon.png",
)  # the browser tab's sun, beside this file
FILMS = "docs/landing/films.json"  # the page's videos and what each shows (tools/video/landing_films.sh)
# Another maker's clip, shown as an illustration beside the project's own concept (drawing.rivet_clip):
# the published application it is drawn after (number, where it is read, publication date). Not
# ours, not simulated: the page says so beside it and cites this.
CLIP_PATENT = (
    "US 2026/0085708 A1",
    "https://patents.google.com/patent/US20260085708A1/en",
    "2026-03-26",
)
# One joint's parts in US dollars, the high end of an estimate, boxed on each of the three schematics.
# None is a quote and none is computed from the tree: the README says where each comes from.
JOINT_PRICE = {"guide": "0.60", "clip": "0.88", "lockbolt": "0.34"}

# The gates of a chosen version shown on the page: scorecard name -> (words, unit shown, scale, places)
GATES = (
    ("check_rows_failed", "Checks of the layout that fail", "", 1, 0),
    (
        "least_clearance_m",
        "Least clearance of anything in motion, away from its work",
        "mm",
        1000,
        1,
    ),
    ("least_work_clearance_m", "Least clearance of a tool at its work", "mm", 1000, 1),
    (
        "motor_torque_ratio",
        "Largest motor torque against its motor's limit, any joint of any arm",
        "",
        1,
        2,
    ),
    ("transit_load_a_kg", "Load on the first platform in transit", "kg", 1, 0),
    ("transit_load_b_kg", "Load on the second platform in transit", "kg", 1, 0),
)
EXTRA_ROOTS = ("site", "rover_cell", "field_placement", "docs")

# The assumptions of the reference site shown on the page: (section, key, label, unit, one line of
# why); the unit "%" shows a share as a percentage. A summary: the ones that move the figure most when halved or doubled (site/README.md,
# "Assumptions of ours"), the mud days and the first weeks' ramp (task 408), then the fleet and
# the module. The line is written here for a reader in a hurry and holds no digit; the file's
# full reason is one link away.
SHOWN = (
    (
        "operations",
        "hours_a_day",
        "Working hours a day, before mud",
        "h",
        "Daytime only, every day of the week, less public holidays and ten years of local weather.",
    ),
    (
        "operations",
        "mud_days",
        "Share of those hours lost to mud",
        "%",
        "An hour is lost when the recorded soil moisture is above what the laden rover needs to drive.",
    ),
    (
        "operations",
        "cell_reset_min",
        "Minutes to clear a stop of the cell",
        "min",
        "An attendant at the cell tries first; the harder stops go to a technician based there.",
    ),
    (
        "operations",
        "yard_kits",
        "Deliveries of parts the cell's yard holds",
        "",
        "Room for the next load while one is being used.",
    ),
    (
        "operations",
        "ramp_start_rate",
        "Share of the full rate on a site's first day",
        "%",
        "A new site starts slower, as a published piling crew did.",
    ),
    (
        "operations",
        "ramp_days",
        "Working days to reach the full rate",
        "",
        "The rate rises steadily from the first day.",
    ),
    (
        "operations",
        "fleet",
        "Rovers in the reference system",
        "",
        "The fleet the reference system is sized at.",
    ),
    (
        "module",
        "rating_w",
        "Module rating",
        "W",
        "A mid bin of the published range for a module of this size.",
    ),
)


class Error(Exception):
    pass


# ---------------------------------------------------------------- formatting


def grouped(x, nd):
    return "{:,.{}f}".format(x, nd)


def esc(s):
    return html.escape(str(s), quote=True)


class Figures:
    """The figures the page shows: key -> (value, text). Each becomes a <data> element and a
    line of figures.json; landing_test.py holds them to their sources."""

    def __init__(self, commit):
        self.commit = commit
        self.items = {}

    def put(self, key, value, text, source):
        if key in self.items and self.items[key]["text"] != text:
            raise Error("figure %s shown twice with different text" % key)
        self.items[key] = {"key": key, "value": value, "text": text, "source": source}
        return '<data value="%s" data-key="%s">%s</data>' % (esc(value), esc(key), esc(text))

    def tag(self, how="Simulation"):
        return '<span class="sim">%s</span>' % esc(how)


# ---------------------------------------------------------------- the tree


def load(tree, rel):
    try:
        with open(os.path.join(tree, rel), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise Error("cannot read %s: %s" % (rel, e))


def commit_of(tree, given):
    if given:
        return given, None
    try:
        h = subprocess.run(
            ["git", "-C", tree, "rev-parse", "--short=7", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        day = subprocess.run(
            ["git", "-C", tree, "log", "-1", "--format=%cs"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        return h, day
    except (OSError, subprocess.CalledProcessError):
        sha = os.environ.get("GITHUB_SHA", "")
        if sha:
            return sha[:7], None
        raise Error("no commit: TREE is not a git checkout and GITHUB_SHA is unset; give --commit")


def site_run(tree, workdir):
    """The site model's reference case at TREE, its record and the picture of the site half built."""
    sys.path.insert(0, os.path.join(tree, "site"))
    import site_inputs
    import site_run as run

    inp = site_inputs.read(tree)
    record = os.path.join(workdir, "record.jsonl.gz")
    r = run.run_case(inp, record=record)
    if r["modules"] != r["site_modules"]:
        raise Error(
            "the site model placed %d modules of the site's %d" % (r["modules"], r["site_modules"])
        )
    with gzip.open(record, "rt", encoding="utf-8") as f:
        picture, facts = drawing.plan(f)
    return inp, r, picture, facts


def registry(tree):
    sys.path.insert(0, os.path.join(tree, "tools", "evolution"))
    import pages

    return pages, pages.Registry(tree)


def card_measures(card):
    out = {m["name"]: m for m in card.get("measures", [])}
    out.update({f["name"]: f for f in card.get("figures", [])})
    return out


def mix_of(card):
    return {m["name"]: m for m in (card or {}).get("mix", {}).get("measures", [])}


def extras(tree):
    """Pictures a later task adds by committing a landing.json beside its recording (README)."""
    out = []
    for root in EXTRA_ROOTS:
        for path in sorted(
            glob.glob(os.path.join(tree, root, "**", "landing.json"), recursive=True)
        ):
            d = load(tree, os.path.relpath(path, tree))
            for k in ("picture", "title", "caption"):
                if not isinstance(d.get(k), str) or not d[k]:
                    raise Error("%s lacks %s" % (os.path.relpath(path, tree), k))
            d["order"] = d.get("order", 100)
            d["file"] = os.path.relpath(path, tree)
            out.append(d)
    return sorted(out, key=lambda d: (d["order"], d["file"]))


# ---------------------------------------------------------------- sections


def headline(F, r, inp, mix, cm, site_mw):
    ops = inp["site"]["operations"]
    cards = []

    def card(fig, label, sub, how="Simulation"):
        cards.append(
            '<div class="card"><div class="big">%s</div><div class="label">%s</div>'
            '<div class="sub">%s</div>%s</div>' % (fig, label, sub, F.tag(how))
        )

    people = sum(
        max(1, math.ceil(s - 1e-9))
        for s in (r["shuttle_share"], r["loader_share"], r["yard_share"])
    )
    mw = F.put(
        "site_mw", round(site_mw, 1), grouped(site_mw, 1), "site model: the reference site's size"
    )
    card(
        F.put(
            "modules_per_day",
            round(r["modules_per_day"], 1),
            grouped(r["modules_per_day"], 0),
            "site model: reference case",
        ),
        "modules placed a day",
        "by one reference system (the cell and %s rovers) over the whole build of the reference site, "
        "%s working hours a day, faults%s included"
        % (
            F.put("fleet", r["fleet"], "%d" % r["fleet"], "site model: reference case"),
            F.put(
                "hours_a_day",
                r["hours_a_day"],
                "%g" % r["hours_a_day"],
                "site model: reference case",
            ),
            " and the cell's moves" if r["moves"] else "",
        ),
    )
    card(
        F.put("mw_per_day", round(r["mw_per_day"], 3), grouped(r["mw_per_day"], 2), "site model"),
        "MWdc a day",
        "the same days, in the modules' rated power",
    )
    card(
        F.put("days_site", round(r["days"], 1), grouped(r["days"], 1), "site model"),
        "days for the reference site",
        "a site of %s MWdc: %s modules, built bay by bay"
        % (
            mw,
            F.put("site_modules", r["site_modules"], grouped(r["site_modules"], 0), "site model"),
        ),
    )
    card(
        F.put("days_1gw", round(r["days_1gw"], 1), grouped(r["days_1gw"], 0), "site model"),
        "days for a gigawatt",
        "by one reference system; %s reference systems for a gigawatt in %s days"
        % (
            F.put(
                "systems_1gw_90d", r["systems_1gw_90d"], "%d" % r["systems_1gw_90d"], "site model"
            ),
            F.put("days_target", 90, "90", "site model: systems_1gw_90d"),
        ),
    )
    s = mix["s_per_module"]["value"]
    card(
        F.put("s_per_module", round(s, 2), grouped(s, 2) + " s", "chosen version's scorecard: mix"),
        "a module, in the cell",
        "the cell's planned seconds a module over equal numbers of bays of eight and nine modules",
        "Simulation, planned motion",
    )
    kg = cm["mass_in_transit_kg"]["value"]
    card(
        F.put("mass_in_transit_kg", kg, grouped(kg, 1) + " kg", "chosen version's scorecard"),
        "the whole cell in transit",
        "both skids and everything on them, counted part by part; the robots alone %s"
        % F.put(
            "robotics_in_transit_kg",
            cm["robotics_in_transit_kg"]["value"],
            grouped(cm["robotics_in_transit_kg"]["value"], 1) + " kg",
            "chosen version's scorecard",
        ),
        "Model, counted",
    )
    if "crew" in inp["site"]:  # task 347: the whole crew by trade and its output per person
        import site_crew

        c = site_crew.crew(inp, r)
        # A summary: who the people are in one sentence. The trades, the move crew and the site's
        # own modules a person-hour are the site model's to list (site/README.md, "The crew").
        card(
            F.put(
                "crew", c["shift"]["site"], "%d" % c["shift"]["site"], "site model: people a shift"
            ),
            "people a shift on site",
            "our assumption: %s run the system, at %s modules a person-hour, and %s set each row's first "
            "bay by hand"
            % (
                F.put(
                    "crew_system",
                    c["shift"]["system"],
                    "%d" % c["shift"]["system"],
                    "site model: people a shift, the system's",
                ),
                F.put(
                    "mph_system",
                    round(c["mph"]["system"], 1),
                    grouped(c["mph"]["system"], 1),
                    "site model: modules a person-hour, the system's",
                ),
                F.put(
                    "crew_others",
                    c["shift"]["others"],
                    "%d" % c["shift"]["others"],
                    "site model: people a shift, others'",
                ),
            ),
            "Simulation, crew assumed",
        )
    else:
        card(
            F.put("crew", people, "%d" % people, "site model: people a shift feeding the cell"),
            "people a shift feeding the cell",
            "a shuttle driver, a telehandler at the laydown and a yard hand at the cell: our assumption",
            "Simulation, crew assumed",
        )
    return "\n".join(cards)


def chart(F, pages, reg):
    """Seconds a module over the mix by version, every version that is not a candidate."""
    pts = []
    for v in reg.versions:
        if v["status"] == "candidate":
            continue
        ms = mix_of(reg.card(v))
        if ms.get("s_per_module", {}).get("value") is not None:
            pts.append((v["id"], ms["s_per_module"]["value"]))
    if len(pts) < 2:
        return "", ""
    W, H, ml, mr, mt, mb = 720, 330, 34, 8, 28, 46
    top = pages.nice_max(max(p[1] for p in pts) * 1.05)
    pw, ph = W - ml - mr, H - mt - mb

    def X(i):
        return ml + pw * (i + 0.5) / len(pts)

    def Y(val):
        return mt + ph * (1 - val / top)

    S = [
        '<svg class="chart" viewBox="0 0 %d %d" role="img" aria-labelledby="chart-title">' % (W, H),
        '<title id="chart-title">Seconds a module, each version of the cell</title>',
    ]
    for k in range(5):
        val = top * k / 4
        S.append(
            '<line class="grid" x1="%d" y1="%.1f" x2="%d" y2="%.1f"/>'
            % (ml, Y(val), W - mr, Y(val))
        )
        S.append(
            '<text x="%d" y="%.1f" text-anchor="end">%g</text>'
            % (ml - 6, Y(val) + 4, round(val, 3))
        )
    step = max(1, int(math.ceil(len(pts) / 5.0)))
    for i, (vid, _) in enumerate(pts):
        if i % step == 0 or i == len(pts) - 1:
            S.append(
                '<text x="%.1f" y="%d" text-anchor="middle">%s</text>'
                % (X(i), H - mb + 18, esc(vid))
            )
    S.append(
        '<polyline class="line" points="%s"/>'
        % " ".join("%.1f,%.1f" % (X(i), Y(val)) for i, (_, val) in enumerate(pts))
    )
    for i, (vid, val) in enumerate(pts):
        S.append(
            '<circle class="pt%s" cx="%.1f" cy="%.1f" r="3.5"><title>%s: %.2f s</title></circle>'
            % (" end" if i == len(pts) - 1 else "", X(i), Y(val), esc(vid), val)
        )
    for i in (0, len(pts) - 1):
        S.append(
            '<text class="val" x="%.1f" y="%.1f" text-anchor="%s">%.2f s</text>'
            % (
                X(i) + (8 if i == 0 else -2),
                Y(pts[i][1]) - 12,
                "start" if i == 0 else "end",
                pts[i][1],
            )
        )
    S.append("</svg>")
    first, last = pts[0], pts[-1]
    words = (
        "From %s to %s the cell's planned seconds a module went from %s to %s over %s versions. "
        "Each point is a version's committed plan; where a version did worse, it is shown as it is."
        % (
            F.put("chart_first_version", first[0], first[0], "versions.json"),
            F.put("chart_last_version", last[0], last[0], "versions.json"),
            F.put(
                "chart_first_s", round(first[1], 2), grouped(first[1], 2) + " s", "versions.json"
            ),
            F.put("chart_last_s", round(last[1], 2), grouped(last[1], 2) + " s", "versions.json"),
            F.put("chart_versions", len(pts), "%d" % len(pts), "versions.json"),
        )
    )
    return "\n".join(S), words


def assumptions(F, inp):
    rows = []
    for section, key, label, unit, why in SHOWN:
        it = inp["site"][section][key]
        val = it["value"]
        if unit == "%":
            text = "%g %%" % round(100 * val, 2)
        else:
            text = ("%g" % val if isinstance(val, (int, float)) else str(val)) + (
                " " + unit if unit else ""
            )
        rows.append(
            '<li><div class="what"><strong>%s</strong><span>%s</span></div>'
            '<div class="val">%s<span class="basis">%s</span></div></li>'
            % (
                esc(label),
                esc(why),
                F.put("assumed." + key, val, text, "reference_site.json %s.%s" % (section, key)),
                esc(it.get("basis", "")),
            )
        )
    return "\n".join(rows)


def not_shown(F, r, cm, card9):
    """What the page's figures do not yet rest on: a few points, each a short statement and one
    sentence. The fuller record is the scorecard's and the site model's."""
    proc = card9.get("process") or {}
    models = "Every figure on this page comes from the project's models."
    if cm.get("physics_share"):
        models += (
            " %s of the cell's planned seconds for a bay are also run in a physics simulation; "
            "the rest is planned motion only."
            % F.put(
                "physics_share",
                round(cm["physics_share"]["value"], 3),
                grouped(100 * cm["physics_share"]["value"], 0) + " %",
                "chosen version's scorecard",
            )
        )
    items = [
        ("No hardware has been built.", models),
        (
            "The joint is calculated, not tested.",
            "The rivet's pull-out through the module frame's flange is the first test to make, and the rail "
            "and rivet are not yet approved by any tracker or module maker.",
        ),
    ]
    assumed = []
    if proc.get("all_s"):
        all_s = F.put(
            "process_all_s",
            proc["all_s"],
            grouped(proc["all_s"], 0) + " s",
            "chosen version's scorecard: process",
        )
        if proc["all_assumed_s"] == proc["all_s"]:
            assumed.append(
                "All %s of the tools' work in a bay of nine modules is assumed, none of it measured on a tool."
                % all_s
            )
        else:
            assumed.append(
                "%s of the tools' %s of work in a bay of nine modules is assumed, not measured "
                "on a tool."
                % (
                    F.put(
                        "process_assumed_s",
                        proc["all_assumed_s"],
                        grouped(proc["all_assumed_s"], 0) + " s",
                        "chosen version's scorecard: process",
                    ),
                    all_s,
                )
            )
    if cm.get("failures_per_bay"):
        assumed.append(
            "The cell's faults, %s a bay, come from assumed rates, not from a machine."
            % F.put(
                "failures_per_bay",
                cm["failures_per_bay"]["value"],
                "%.3g" % cm["failures_per_bay"]["value"],
                "chosen version's scorecard",
            )
        )
    if assumed:
        items.append(("Working times and faults are assumed.", " ".join(assumed)))
    items.append(
        (
            "People set each row's first bay.",
            "The rover in the model cannot set it, with no placed bay to join: %s of the modules, "
            "left out of the modules a day."
            % F.put(
                "row_end_share",
                round(r["row_end_share"], 4),
                grouped(100 * r["row_end_share"], 1) + " %",
                "site model",
            ),
        )
    )
    items.append(
        (
            "Cost is not reported.",
            "This page gives no price for the cell, the rovers or a built site.",
        )
    )
    return "\n".join("<li><strong>%s</strong> %s</li>" % i for i in items)


def moving(src, alt, poster=None, whole=False):
    """A recording on the page: a video that plays by itself, silent and looping, or a picture.
    whole: the video is shown uncropped, at its own shape (its edges carry words)."""
    if src.endswith(".mp4"):
        return (
            '<video%s src="%s"%s autoplay muted loop playsinline preload="metadata" aria-label="%s"></video>'
            % (
                ' class="whole"' if whole else "",
                esc(src),
                ' poster="%s"' % esc(poster) if poster else "",
                esc(alt),
            )
        )
    return '<img src="%s" alt="%s" loading="lazy">' % (esc(src), esc(alt))


def films(tree):
    """docs/landing/films.json: the page's videos, each with what it was recorded of."""
    path = os.path.join(tree, FILMS)
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)["films"]


def step(title, words, tag, src=None, alt="", crop="", poster=None, whole=False):
    """One step of "How it works": its recording on a plate, its words beside it."""
    plate = ""
    if src:
        crop = "" if src.endswith(".mp4") else crop
        plate = '<figure class="plate%s">%s</figure>' % (
            (" " + crop) if crop else "",
            moving(src, alt, poster, whole),
        )
    return '<li class="step">%s<div class="words"><h3>%s</h3><p>%s</p>%s</div></li>' % (
        plate,
        title,
        words,
        tag,
    )


def clip_cite():
    """The published application the retaining clip is drawn after: its number, linked to where
    it is read, and the day it was published. A citation, not a figure (class "cite")."""
    number, link, day = CLIP_PATENT
    d = datetime.date.fromisoformat(day)
    return '<a class="cite" href="%s">%s</a>, published <time datetime="%s">%d %s</time>' % (
        esc(link),
        esc(number),
        esc(day),
        d.day,
        d.strftime("%B %Y"),
    )


def gates(F, card, tree):
    """The chosen version's gates: each figure beside its limit (a ruled gate's from layout/gate_rules.json)."""
    got = {g["name"]: g for g in gate_rules.gates(card, gate_rules.rules(tree))}
    rows = []
    for name, words, unit, scale, places in GATES:
        g = got.get(name)
        if g is None:
            continue
        if not g.get("pass"):
            raise Error("the chosen version fails its gate %s" % name)

        def shown(x):
            return grouped(x * scale, places) + ((" " + unit) if unit else "")

        rows.append(
            '<tr><th scope="row">%s</th><td class="num">%s</td><td class="num">%s %s</td></tr>'
            % (
                esc(words),
                F.put(
                    "gate." + name,
                    g["figure"],
                    shown(g["figure"]),
                    "chosen version's scorecard: gates",
                ),
                "at most" if g["holds"] == "<=" else "at least",
                F.put(
                    "limit." + name,
                    g["limit"],
                    shown(g["limit"]),
                    "chosen version's scorecard: gates",
                ),
            )
        )
    return "\n".join(rows)


# ---------------------------------------------------------------- the page


def build(tree, out, commit_given=None):
    tree = os.path.abspath(tree)
    commit, day = commit_of(tree, commit_given)
    F = Figures(commit)
    with tempfile.TemporaryDirectory() as work:
        inp, r, picture, facts = site_run(tree, work)
    pages, reg = registry(tree)
    v = [x for x in reg.versions if x["id"] == inp["version"]]
    if not v:
        raise Error("the site model's cell version %s is not in versions.json" % inp["version"])
    v = v[0]
    card9 = reg.card(v)
    cm = card_measures(card9)
    mix = mix_of(card9)
    if "s_per_module" not in mix:
        raise Error("version %s's scorecard has no seconds a module over the mix" % v["id"])
    place = load(tree, PLACEMENT_RECORD)

    os.makedirs(os.path.join(out, "media"), exist_ok=True)
    media = []

    def copy(rel):
        src = os.path.join(tree, rel)
        if not os.path.isfile(src):
            raise Error("a picture the page shows is missing: %s" % rel)
        name = "media/" + os.path.basename(rel)
        if name in media:
            raise Error("two pictures named %s" % os.path.basename(rel))
        shutil.copyfile(src, os.path.join(out, name))
        media.append(name)
        return name

    film = films(tree)
    # C18 (the owner, 2026-12-10): the page's films change only on the owner's word
    # (docs/landing/approved.json), so the page shows each of films.json's four whatever version is
    # chosen, whatever recording.json names and whatever the site model's figures are; one that is
    # not of the page's figures says what it is a recording of. Nothing here swaps a film.
    missing = [k for k in ("cell", "module", "placement", "site") if k not in film]
    if missing:
        raise Error("docs/landing/films.json lacks the page's film of %s" % ", ".join(missing))

    def of_version(key):
        """The film `key` and the registered version it is a recording of."""
        f = film[key]
        fv = [x for x in reg.versions if x["id"] == f.get("version")]
        if not fv:
            raise Error(
                "docs/landing/films.json: the %s film is of %s, not a registered version"
                % (key, f.get("version"))
            )
        return f, fv[0]

    def named(key, fv):
        """The version a film is of, as a figure: the chosen one's, or the film's own."""
        if fv["id"] == v["id"]:
            return F.put("version", v["id"], v["id"], "site model: the cell's version")
        return F.put(key, fv["id"], fv["id"], "docs/landing/films.json: the version recorded")

    cell = of_version("cell")
    cell_film = (copy(cell[0]["video"]), copy(cell[0]["poster"]))
    cell_v = cell[1]
    cell_cm = cm if cell_v["id"] == v["id"] else card_measures(reg.card(cell_v))
    stands_in = "" if cell_v["id"] == v["id"] else "film_"
    pf = film["placement"]
    place_film = (copy(pf["video"]), copy(pf["poster"]))
    place_of = ""
    if pf["recorded_at"] != place["recorded_at"]:
        place_of = (
            " The recording is of the simulation at commit %s: %s; with the drive in, %s. The figures above "
            "are those of commit %s."
            % (
                F.put(
                    "placement_film_at",
                    pf["recorded_at"],
                    pf["recorded_at"],
                    "docs/landing/films.json: the commit recorded",
                ),
                F.put(
                    "placement_film_s",
                    pf["seconds_without_entry"],
                    grouped(pf["seconds_without_entry"], 3) + " s",
                    "docs/landing/films.json",
                ),
                F.put(
                    "placement_film_with_entry_s",
                    pf["seconds_with_entry"],
                    grouped(pf["seconds_with_entry"], 3) + " s",
                    "docs/landing/films.json",
                ),
                F.put(
                    "placement_at",
                    place["recorded_at"],
                    place["recorded_at"],
                    "field_placement/recording.json: the commit recorded",
                ),
            )
        )
    joint = of_version("module")
    joint_film = (copy(joint[0]["video"]), copy(joint[0]["poster"]))
    joint_film_words = "%s The committed plan of version %s, played back at realtime." % (
        esc(joint[0]["caption"]),
        named("joint_film_version", joint[1]),
    )
    how = []
    cyc9 = cell_cm["cycle_s"]["value"]
    how.append(
        step(
            "The cell assembles a bay",
            "Two skids stand either side of a lane. A rover drives into the lane with an empty torque tube; "
            "arms on the skids set its rails and modules and fasten them, and the rover drives out with the "
            "finished bay. The recording is the committed plan of version %s played back: a bay of nine "
            "modules every %s, by %s arms.%s"
            % (
                named("cell_film_version", cell_v),
                F.put(
                    stands_in + "cycle_s",
                    round(cyc9, 2),
                    grouped(cyc9, 2) + " s",
                    "the recorded version's scorecard",
                ),
                F.put(
                    stands_in + "arms",
                    int(cell_cm["arms"]["value"]),
                    "%d" % cell_cm["arms"]["value"],
                    "the recorded version's scorecard",
                ),
                ""
                if not stands_in
                else " The figures on this page are those of version %s."
                % F.put("version", v["id"], v["id"], "site model: the cell's version"),
            ),
            F.tag("Simulation, planned motion"),
            cell_film[0],
            "The cell assembling a bay of nine modules, the committed plan played back",
            "untitled",
            cell_film[1],
        )
    )
    how.append(
        step(
            "A rover sets it on its piles",
            "The rover carries the bay beneath its modules along the aisle between rows, parks under its "
            "place and lowers the bay's tube onto the piles, joining it to the bay before. Simulated in "
            "physics from the hand-over to the release: %s; with the drive in under the row, replayed, %s a "
            "bay.%s"
            % (
                F.put(
                    "placement_s",
                    place["seconds_without_entry"],
                    grouped(place["seconds_without_entry"], 3) + " s",
                    "field_placement/recording.json",
                ),
                F.put(
                    "placement_with_entry_s",
                    place["seconds_with_entry"],
                    grouped(place["seconds_with_entry"], 3) + " s",
                    "field_placement/recording.json",
                ),
                place_of,
            ),
            F.tag("Simulation, physics"),
            place_film[0],
            "The rover setting a finished bay on its piles, in a physics simulation",
            "",
            place_film[1],
        )
    )
    for d in extras(tree):
        how.append(
            step(
                esc(d["title"]),
                '<span class="quoted" data-src="%s">%s</span>'
                % (esc(d["file"]), esc(d["caption"])),
                F.tag(d.get("kind", "Simulation")),
                copy(d["picture"]),
                d["title"],
            )
        )
    # The site's film in the page's palette carries its run's figures in its frames: when they are
    # not the page's, the page names the run it is of and the figures burned into it.
    sf = film["site"]
    site_film = (copy(sf["video"]), copy(sf["poster"]))
    site_of = ""
    if (
        sf["version"] != v["id"]
        or sf["modules_per_day"] != round(r["modules_per_day"], 1)
        or sf["days"] != round(r["days"], 1)
    ):
        site_of = (
            " The recording is of the run at commit %s, with version %s: %s modules a day, %s days for the "
            "site. The figures on this page are those of version %s."
            % (
                F.put(
                    "site_film_at",
                    sf["recorded_at"],
                    sf["recorded_at"],
                    "docs/landing/films.json: the commit recorded",
                ),
                F.put(
                    "site_film_version",
                    sf["version"],
                    sf["version"],
                    "docs/landing/films.json: the version recorded",
                ),
                F.put(
                    "site_film_modules_per_day",
                    sf["modules_per_day"],
                    grouped(sf["modules_per_day"], 1),
                    "docs/landing/films.json: the figure in the film",
                ),
                F.put(
                    "site_film_days",
                    sf["days"],
                    grouped(sf["days"], 1),
                    "docs/landing/films.json: the figure in the film",
                ),
                F.put("version", v["id"], v["id"], "site model: the cell's version"),
            )
        )
    how.append(
        step(
            "The cell moves on",
            "The cell stands on a pad in a corridor of the site and the rovers drive the bays out to their "
            "rows, %s at a time. When the rows near it are built, the cell is stowed and moved to its next "
            "station%s. Parts come to the cell on a shuttle from the laydown. "
            "The drawing at the top of this page is this simulation, half way through.%s"
            % (
                F.put("fleet", r["fleet"], "%d" % r["fleet"], "site model: reference case"),
                (
                    ": %s moves on the reference site"
                    if r["moves"]
                    else "; the reference site is built from a single station, with %s moves"
                )
                % F.put("moves", r["moves"], "%d" % r["moves"], "site model"),
                site_of,
            ),
            F.tag(),
            site_film[0],
            "The reference site filling with bays from above, the site model's record played back",
            poster=site_film[1],
            whole=True,
        )
    )

    os.makedirs(os.path.join(out, "fonts"), exist_ok=True)
    for name in sorted(os.listdir(os.path.join(HERE, "fonts"))):
        shutil.copyfile(os.path.join(HERE, "fonts", name), os.path.join(out, "fonts", name))
        media.append("fonts/" + name)

    chart_svg, chart_words = chart(F, pages, reg)
    site_name = inp["site"]["site"]["name"].split(",")[0]
    blob = "%s/blob/%s/site/reference_site.json" % (REPO, commit.split()[0])
    with open(os.path.join(HERE, "style.css"), "rb") as f:
        style = "style.%s.css" % hashlib.sha256(f.read()).hexdigest()[:8]
    fill = {
        "style": style,
        "commit": '<code class="commit">%s</code>' % esc(commit),
        "built_on": (" on <time>%s</time>" % esc(day)) if day else "",
        "hero": picture,
        "hero_bays_set": F.put(
            "hero_bays_set",
            facts["bays_set"],
            grouped(facts["bays_set"], 0),
            "site model's record: bays set when the drawing is taken",
        ),
        "site_bays": F.put(
            "site_bays", facts["bays"], grouped(facts["bays"], 0), "site model: the site's bays"
        ),
        "lead_modules": F.put(
            "modules_per_day",
            round(r["modules_per_day"], 1),
            grouped(r["modules_per_day"], 0),
            "site model: reference case",
        ),
        "hero_tag": F.tag(),
        "joint_film": moving(
            joint_film[0],
            "Modules set on their rails and riveted from below, the committed plan played back",
            joint_film[1],
        ),
        "joint_film_words": joint_film_words,
        "joint_film_tag": F.tag("Simulation, planned motion"),
        "rivet_guide": drawing.rivet_guide(JOINT_PRICE["guide"]),
        "rivet_guide_tag": F.tag("Concept, not calculated"),
        "rivet_clip": drawing.rivet_clip(JOINT_PRICE["clip"]),
        "clip_cite": clip_cite(),
        "rivet_clip_tag": F.tag("Illustration of a published application"),
        "lockbolt": drawing.lockbolt(JOINT_PRICE["lockbolt"]),
        "lockbolt_tag": F.tag("Illustration of common practice"),
        "gates": gates(F, card9, tree),
        "gates_tag": F.tag("Simulation, checked"),
        "site_name": esc(site_name),
        "site_mw": F.put(
            "site_mw",
            round(r["site_mw"], 1),
            grouped(r["site_mw"], 1),
            "site model: the reference site's size",
        ),
        "headline": headline(F, r, inp, mix, cm, r["site_mw"]),
        "how": "\n".join(how),
        "chart": chart_svg,
        "chart_words": chart_words,
        "chart_tag": F.tag("Simulation, planned motion"),
        "assumed": assumptions(F, inp),
        "assumed_link": esc(blob),
        "not_shown": not_shown(F, r, cm, card9),
        "repo": esc(REPO),
        "commit_link": esc("%s/commit/%s" % (REPO, commit.split()[0])),
        "dashboard": esc(DASHBOARD),
        "org": esc(ORG),
    }
    with open(os.path.join(HERE, "page.html"), encoding="utf-8") as f:
        page = f.read()
    if not chart_svg:
        page = re.sub(r"<!-- chart -->.*<!-- /chart -->", "", page, flags=re.S)

    def sub(m):
        if m.group(1) not in fill:
            raise Error("page.html names {{%s}}, which build.py does not fill" % m.group(1))
        return fill[m.group(1)]

    page = re.sub(r"\{\{(\w+)\}\}", sub, page)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # The stylesheet under the name the page links, which changes with its content (a browser
    # never pairs a new page with a stylesheet it kept), and under its plain name for a page a
    # browser kept from before.
    shutil.copyfile(os.path.join(HERE, "style.css"), os.path.join(out, style))
    shutil.copyfile(os.path.join(HERE, "style.css"), os.path.join(out, "style.css"))
    for name in ICONS:
        shutil.copyfile(os.path.join(HERE, name), os.path.join(out, name))
        media.append(name)
    with open(os.path.join(out, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "commit": commit,
                "built_from": "tools/landing/build.py",
                "figures": sorted(F.items.values(), key=lambda x: x["key"]),
            },
            f,
            indent=1,
        )
        f.write("\n")
    return ["index.html", "style.css", style, "figures.json"] + media


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--out", required=True, help="the directory to write the site to")
    ap.add_argument(
        "--tree", default=os.path.dirname(os.path.dirname(HERE)), help="the checkout to read"
    )
    ap.add_argument("--commit", help="the commit to name when TREE is not a git checkout")
    a = ap.parse_args(argv)
    try:
        files = build(a.tree, a.out, a.commit)
    except Error as e:
        print("build.py: %s" % e, file=sys.stderr)
        return 1
    total = 0
    for name in files:
        size = os.path.getsize(os.path.join(a.out, name))
        total += size
        print("%10d  %s" % (size, name))
    print("%10d  total" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
