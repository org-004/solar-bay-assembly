#!/usr/bin/env python3
"""landing_test.py: the landing page's figures against their sources (task 341, R5).

    python3 tools/landing/landing_test.py        (or bazel test //tools/landing:landing_test)

Runs tools/landing/build.py on this tree and, beside it, the figures' own commands: the KPI
(kpi/site.py --kpi modules_per_day, series "reference") and the site model's printed figures
(site/site_run.py). Fails when a figure on the page (each <data> element) differs from its
source at the precision shown, when a figure has no source check here, when a digit stands on
the page outside a figure (typed by hand) or a linked citation, when the template holds a digit, when the page loads
anything from outside or runs a script, or when the site weighs 8 MB or more. About 50 s.
"""

import html.parser
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "evolution"))
import gates as gate_rules  # noqa: E402  (task 453: a gate's limit and verdict from layout/gate_rules.json)

TREE = os.path.dirname(os.path.dirname(HERE))
MAX_BYTES = 8 * 1000 * 1000
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print("FAIL: " + msg)


def load(rel):
    with open(os.path.join(TREE, rel), encoding="utf-8") as f:
        return json.load(f)


class Page(html.parser.HTMLParser):
    """The <data> figures, the visible text outside figures, the cards and the outside links."""

    SKIP = {"svg", "style", "title", "data", "time"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.figures, self.text, self.refs, self.scripts, self.cites = [], [], [], 0, []
        self.stack, self.cur, self.cards, self.card_tags, self.in_card = [], None, 0, 0, None

    def skipping(self):
        return any(t in self.SKIP or c in ("commit", "quoted", "cite") for t, c in self.stack)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, push=False)

    def handle_starttag(self, tag, attrs, push=True):
        a = dict(attrs)
        cls = a.get("class", "")
        if tag == "script":
            self.scripts += 1
        for k in ("src", "href", "poster"):
            if a.get(k):
                self.refs.append((tag, a[k]))
        if cls == "cite":  # a cited document's number: not a figure, and read at its source
            self.cites.append((tag, a.get("href", "")))
        if tag == "data":
            self.cur = {"key": a.get("data-key"), "value": a.get("value"), "text": ""}
        if tag == "div" and cls == "card":
            self.cards += 1
            self.in_card = len(self.stack)
        if cls == "sim" and self.in_card is not None:
            self.card_tags += 1
        if push and tag not in ("img", "meta", "link", "br"):
            self.stack.append((tag, cls))

    def handle_endtag(self, tag):
        if tag == "data" and self.cur is not None:
            self.figures.append(self.cur)
            self.cur = None
        while tag in (t for t, _ in self.stack):
            t, _ = self.stack.pop()
            if self.in_card is not None and len(self.stack) <= self.in_card:
                self.in_card = None
            if t == tag:
                break

    def handle_data(self, data):
        if self.cur is not None:
            self.cur["text"] += data
        elif not self.skipping():
            self.text.append(data)


def shown_number(text):
    """The number a figure shows and the half-unit of its last digit."""
    m = re.search(r"-?[\d,]+(\.\d+)?", text)
    if not m:
        return None, None
    s = m.group(0).replace(",", "")
    places = len(s.split(".")[1]) if "." in s else 0
    return float(s), 0.5 * 10**-places + 1e-9


def run_all(out):
    env = dict(os.environ)
    commit = []
    if (
        subprocess.run(["git", "-C", TREE, "rev-parse", "HEAD"], capture_output=True).returncode
        != 0
    ):
        commit = ["--commit", "test"]
    procs = {
        "build": subprocess.Popen(
            [sys.executable, "-B", os.path.join(HERE, "build.py"), "--out", out, "--tree", TREE]
            + commit,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        ),
        "kpi": subprocess.Popen(
            [
                sys.executable,
                "-B",
                os.path.join(TREE, "kpi", "site.py"),
                "--kpi",
                "modules_per_day",
                TREE,
            ],
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        ),
        "site": subprocess.Popen(
            [sys.executable, "-B", os.path.join(TREE, "site", "site_run.py"), "--tree", TREE],
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        ),
    }
    got = {}
    for name, p in procs.items():
        stdout, _ = p.communicate()
        if p.returncode != 0:
            raise SystemExit("FAIL: %s exited %d" % (name, p.returncode))
        got[name] = stdout
    return got


def grab(pattern, text, n=1):
    m = re.search(pattern, text)
    if not m:
        raise SystemExit("FAIL: the site model's output lacks /%s/" % pattern)
    return (
        [float(m.group(i + 1).replace(",", "")) for i in range(n)] if n > 1 else float(m.group(1))
    )


def sources(got):
    """key -> (expected value, scale): the page shows value * scale."""
    want = {}
    kpi = [json.loads(s) for s in got["kpi"].splitlines() if s.strip()]
    ref = [k for k in kpi if k["kpi"] == "modules_per_day" and k["series"] == "reference"]
    if len(ref) != 1:
        raise SystemExit("FAIL: kpi/site.py printed no reference modules_per_day")
    want["modules_per_day"] = ref[0]["value"]
    s = got["site"]
    want["mw_per_day"] = grab(r"MW a day: ([\d.]+) MWdc", s)
    want["days_site"], want["days_1gw"], want["days_target"], want["systems_1gw_90d"] = grab(
        r"the site ([\d.]+), 100 MW [\d.]+, 1 GW ([\d.]+); working systems for 1 GW in (\d+) days: (\d+)",
        s,
        4,
    )
    want["site_modules"], want["site_bays"], want["site_mw"] = grab(
        r"; (\d+) modules of [\d.]+ W in (\d+) bays, ([\d.]+) MWdc", s, 3
    )
    want["hero_bays_set"] = int(want["site_bays"] * 0.5)  # the drawing is taken when half are set
    want["fleet"], want["hours_a_day"], want["moves"] = grab(
        r"case: fleet (\d+), field speed [\d.]+ m/s, uptime [\d.]+, ([\d.]+) h a day, .*?, (\d+) moves of",
        s,
        3,
    )
    m = re.search(
        r"people a shift \(reference_site.json 'crew', every number ours\): (\d+) -- the system's (\d+) "
        r"\(([^)]*)\), others' (\d+) \(([^)]*)\); a move: move crew (\d+) ",
        s,
    )
    if not m:
        raise SystemExit("FAIL: the site model's output lacks the crew line")
    want["crew"] = float(m.group(1))
    want["crew_system"], want["crew_others"] = float(m.group(2)), float(m.group(4))
    for part in (m.group(3) + ", " + m.group(5)).split(", "):
        name, n = part.rsplit(" ", 1)
        want["crew." + name.replace(" ", "_")] = float(n)
    want["crew.move_crew"] = float(m.group(6))
    want["mph_system"], want["mph_site"] = grab(
        r"modules a person-hour \(simulated\): the system's own work ([\d.]+) .*?; everything the site gets from "
        r"the system ([\d.]+) ",
        s,
        2,
    )
    want["row_end_share"] = (grab(r"row-end bays ([\d.]+) %", s) / 100.0, 100.0)
    want["cycle_s"] = grab(r"cycle ([\d.]+) / [\d.]+ s a bay of 9", s)
    version = re.search(r"inputs at \S+: cell (v\d+) ", s).group(1)

    reg = load("rover_cell/versions.json")
    v = [x for x in reg["versions"] if x["id"] == version][0]
    card = load(v["scores"])
    meas = {m["name"]: m["value"] for m in card["measures"]}
    mix = {m["name"]: m["value"] for m in card["mix"]["measures"]}
    want["version"] = version
    want["s_per_module"] = mix["s_per_module"]
    for k in (
        "mass_in_transit_kg",
        "robotics_in_transit_kg",
        "assumed_kg",
        "failures_per_bay",
        "arms",
    ):
        want[k] = meas[k]
    want["physics_share"] = (meas["physics_share"], 100.0)
    want["process_all_s"] = card["process"]["all_s"]
    want["process_assumed_s"] = card["process"]["all_assumed_s"]

    # A film recorded of another registered version than the chosen one (docs/landing/films.json,
    # pinned): the page names that version and gives its own cycle and arms beside the film.
    if os.path.isfile(os.path.join(TREE, "docs/landing/films.json")):
        films = load("docs/landing/films.json")["films"]
        for key, name in (("cell", "cell_film"), ("module", "joint_film")):
            fv = [
                x for x in reg["versions"] if key in films and x["id"] == films[key].get("version")
            ]
            if not fv:
                continue
            want[name + "_version"] = fv[0]["id"]
            if key == "cell":
                fm = {m["name"]: m["value"] for m in load(fv[0]["scores"])["measures"]}
                want["film_cycle_s"], want["film_arms"] = fm["cycle_s"], fm["arms"]
        # C18: the placement's and the site's films are shown whatever the tree's figures; when they are not
        # the page's, the page names the commit each is of and the figures it carries.
        if "placement" in films:
            pf = films["placement"]
            want["placement_film_at"] = pf["recorded_at"]
            want["placement_film_s"] = pf["seconds_without_entry"]
            want["placement_film_with_entry_s"] = pf["seconds_with_entry"]
        if "site" in films:
            sf = films["site"]
            want["site_film_at"], want["site_film_version"] = sf["recorded_at"], sf["version"]
            want["site_film_modules_per_day"], want["site_film_days"] = (
                sf["modules_per_day"],
                sf["days"],
            )

    for g in gate_rules.gates(card, gate_rules.rules(TREE)):
        scale = 1000.0 if g["unit"] == "m" else 1.0
        want["gate." + g["name"]] = (g["figure"], scale)
        want["limit." + g["name"]] = (g["limit"], scale)

    rec = load("field_placement/recording.json")
    want["placement_s"] = rec["seconds_without_entry"]
    want["placement_with_entry_s"] = rec["seconds_with_entry"]
    want["placement_at"] = rec["recorded_at"]

    sitef = load("site/reference_site.json")
    for section in ("operations", "module"):
        for k, it in sitef[section].items():
            if isinstance(it, dict) and "value" in it:
                # The shares the page shows as percentages are held to their source times a hundred.
                want["assumed." + k] = (
                    (it["value"], 100.0) if k in ("mud_days", "ramp_start_rate") else it["value"]
                )

    pts = []
    for x in sorted(reg["versions"], key=lambda x: x["id"]):
        if x["status"] == "candidate" or not x.get("scores"):
            continue
        c = load(x["scores"])
        ms = {m["name"]: m.get("value") for m in (c.get("mix") or {}).get("measures", [])}
        if ms.get("s_per_module") is not None:
            pts.append((x["id"], ms["s_per_module"]))
    want["chart_first_version"], want["chart_first_s"] = pts[0]
    want["chart_last_version"], want["chart_last_s"] = pts[-1]
    want["chart_versions"] = len(pts)
    return want


CREW_WORDS = r"robot[- ](?:assisted )?crews?|published crews?|maximo|luminous|gritt"
CLAIM_WORDS = (
    r"level with|on a par|on par|par with|matches|matching|equal|as (?:many|fast|productive)|above|higher|greater|"
    r"more\b[\w\s-]*?\bthan|beats?|better|exceeds?|ahead|outpaces?|outperforms?|tops?|best|rivals?|faster"
)


def crew_claims(text, mph_system, bar):
    """Task 371: sentences that put the system level with or above a published robot crew while its
    modules a person-hour (the system's own work, simulated) are below that crew's claimed figure.
    bar: {name: modules a person-hour}; a sentence naming no crew is held to the lowest robot crew's."""
    bad = []
    for sentence in re.split(r"(?<=[.;!?])\s+", re.sub(r"\s+", " ", text)):
        if not (
            re.search(CREW_WORDS, sentence, re.I)
            and re.search(r"\b(?:%s)\b" % CLAIM_WORDS, sentence, re.I)
        ):
            continue
        named = [v for k, v in bar.items() if re.search(r"\b%s\b" % k, sentence, re.I)]
        if mph_system < (max(named) if named else min(bar.values())):
            bad.append(sentence.strip())
    return bad


def robot_bar(site_out):
    m = re.search(r"robot-assisted crews ([\d.]+) \((\w+)\) and ([\d.]+) \((\w+)\)", site_out)
    if not m:
        raise SystemExit("FAIL: the site model's output lacks the published robot crews")
    return {m.group(2): float(m.group(1)), m.group(4): float(m.group(3))}


def check_figures(page, want, figures_json, commit):
    seen = {}
    for f in page.figures:
        key, text = f["key"], f["text"]
        if key in seen and seen[key] != text:
            fail("figure %s shown as %r and as %r" % (key, seen[key], text))
        seen[key] = text
        if key not in want:
            fail("figure %s (%r) has no source check in landing_test.py" % (key, text))
            continue
        exp = want[key]
        scale = 1.0
        if isinstance(exp, tuple):
            exp, scale = exp
        if isinstance(exp, str):
            if text != exp or f["value"] != exp:
                fail("%s: the page shows %r, its source %r" % (key, text, exp))
            continue
        try:
            if abs(float(f["value"]) - exp) > max(1e-3 * abs(exp), 0.06):
                fail("%s: the page's value %s, its source %s" % (key, f["value"], exp))
        except ValueError:
            fail("%s: the page's value %r is not a number" % (key, f["value"]))
        num, half = shown_number(text)
        if num is None or abs(num - exp * scale) > half:
            fail("%s: the page shows %r, its source %s (x %g)" % (key, text, exp, scale))
    for k in (
        "modules_per_day",
        "mw_per_day",
        "days_site",
        "days_1gw",
        "s_per_module",
        "mass_in_transit_kg",
        "crew",
        "row_end_share",
    ):
        if k not in seen:
            fail("the page lacks the figure %s" % k)
    # A video of a version that is not the chosen one must say which version it is of.
    if os.path.isfile(os.path.join(TREE, "docs/landing/films.json")):
        films = load("docs/landing/films.json")["films"]
        shown = {os.path.basename(ref) for tag, ref in page.refs if tag == "video"}
        for key, name in (("cell", "cell_film_version"), ("module", "joint_film_version")):
            f = films.get(key)
            if (
                f
                and os.path.basename(f["video"]) in shown
                and f["version"] != want["version"]
                and name not in seen
            ):
                fail(
                    "the page shows %s, a recording of %s, beside version %s without naming it"
                    % (f["video"], f["version"], want["version"])
                )
        # C18 (the owner, 2026-12-10): the page shows each of its four films and posters whatever the tree's
        # version, placement recording or site figures; nothing in build.py swaps one for another recording.
        for key in ("cell", "module", "placement", "site"):
            f = films.get(key)
            if not f or os.path.basename(f["video"]) not in shown:
                fail(
                    "the page does not show its %s film (docs/landing/films.json): its films change only on the "
                    "owner's word (C18)" % key
                )
            elif os.path.basename(f["poster"]) not in shown:  # a <video>'s src and its poster
                fail("the page shows %s without its poster %s" % (f["video"], f["poster"]))
        # The site's film carries its run's figures in its frames: when they are not the page's, the page
        # names them and the run's commit and version.
        f = films.get("site")
        if f and os.path.basename(f["video"]) in shown:
            differs = f["version"] != want["version"]
            for key, name in (("modules_per_day", "modules_per_day"), ("days", "days_site")):
                exp = want[name][0] if isinstance(want[name], tuple) else want[name]
                differs = differs or abs(f[key] - exp) > 0.05
            if differs and not all(
                k in seen
                for k in (
                    "site_film_at",
                    "site_film_version",
                    "site_film_modules_per_day",
                    "site_film_days",
                )
            ):
                fail(
                    "the page shows %s, recorded at %s (%s, %s modules a day, %s days), beside its own figures "
                    "without naming the film's"
                    % (f["video"], f["recorded_at"], f["version"], f["modules_per_day"], f["days"])
                )
        f = films.get("placement")
        if (
            f
            and os.path.basename(f["video"]) in shown
            and f["recorded_at"] != want["placement_at"]
            and not all(
                k in seen
                for k in ("placement_film_at", "placement_film_s", "placement_film_with_entry_s")
            )
        ):
            fail(
                "the page shows %s, recorded at %s, beside the placement of %s without naming it"
                % (f["video"], f["recorded_at"], want["placement_at"])
            )
    fj = {x["key"]: x["text"] for x in figures_json["figures"]}
    if fj != seen:
        fail("figures.json and the page's figures differ")
    if figures_json["commit"] != commit:
        fail("figures.json names commit %r, the page %r" % (figures_json["commit"], commit))
    print("figures checked: %d" % len(seen))


def main():
    with tempfile.TemporaryDirectory() as out:
        got = run_all(out)
        print(got["build"].strip())
        with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
            text = f.read()
        with open(os.path.join(out, "figures.json"), encoding="utf-8") as f:
            figures_json = json.load(f)
        page = Page()
        page.feed(text)
        check_figures(page, sources(got), figures_json, figures_json["commit"])

        loose = re.findall(r"\S*\d\S*", " ".join(page.text))
        if loose:
            fail("digits on the page outside a figure: %s" % ", ".join(sorted(set(loose))[:10]))
        if page.scripts:
            fail("the page runs %d scripts" % page.scripts)
        for tag, ref in page.cites:
            if tag != "a" or not ref.startswith("https://"):
                fail(
                    "a citation on the page is not a link to the document it cites: <%s href=%r>"
                    % (tag, ref)
                )
        for tag, ref in page.refs:
            if ref.startswith("#"):  # a place on this page
                continue
            outside = re.match(r"[a-z]+:", ref)
            if tag in ("img", "link", "script", "source", "video") and outside:
                fail("the page loads %s from outside" % ref)
            if not outside and not os.path.exists(os.path.join(out, ref)):
                fail("the page names %s, which the build did not write" % ref)
        if page.cards < 7 or page.card_tags != page.cards:
            fail("%d figure cards, %d of them marked a simulation" % (page.cards, page.card_tags))
        banner = re.search(r'<div class="banner"[^>]*>(.*?)</div>', text, re.S)
        if (
            not banner
            or "Simulation" not in banner.group(1)
            or figures_json["commit"] not in banner.group(1)
        ):
            fail("the top of the page does not say it is a simulation with its commit")
        bar = robot_bar(got["site"])
        mph = sources(got)["mph_system"]
        probe = "The system's %s modules a person-hour sit level with Maximo's claimed %g." % (
            mph,
            bar["Maximo"],
        )
        if mph < bar["Maximo"] and not crew_claims(probe, mph, bar):
            fail("the crew-claim check misses a claim it must catch: %r" % probe)
        print(
            "crew: the system's %s modules a person-hour; published robot crews %s"
            % (mph, ", ".join("%s %g" % kv for kv in sorted(bar.items())))
        )
        for claim in crew_claims(" ".join(page.text), mph, bar):
            fail(
                "the page puts the system level with or above a published robot crew its figures are below: %r"
                % claim
            )
        for word in ("will ", "proven", "deployed"):
            if re.search(r"\b" + word, re.sub(r"<[^>]+>", " ", text), re.I):
                fail("the page says %r of simulated results" % word.strip())
        total = 0
        for root, _, files in os.walk(out):
            total += sum(os.path.getsize(os.path.join(root, n)) for n in files)
        print("site bytes: %d (limit %d)" % (total, MAX_BYTES))
        if total >= MAX_BYTES:
            fail("the site weighs %d bytes, at least %d" % (total, MAX_BYTES))

    with open(os.path.join(HERE, "page.html"), encoding="utf-8") as f:
        tpl = f.read()
    words = re.sub(r"<!--.*?-->|<[^>]+>|\{\{\w+\}\}", " ", tpl, flags=re.S)
    typed = re.findall(r"\S*\d\S*", words)
    if typed:
        fail("the template holds digits: %s" % ", ".join(typed[:10]))
    if FAILS:
        print("landing_test: %d failures" % len(FAILS))
        return 1
    print("landing_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
