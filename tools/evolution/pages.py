#!/usr/bin/env python3
"""Pages, captions and registry entries from rover_cell/versions.json and rover_cell/scores/*.json.

The README's generated block (between the lines below) opens with "## Results": a table of each part's
measure now, read from the same records as its section, then the sections in the order the work goes: the
rover cell, from the registry; the field placement, from field_placement/recording.json (task 189;
tools/video/placement_record.sh); the site, from docs/site/site.json (task 334; tools/video/site_film.sh),
its labelled cases one line each, shown in full in site/README.md; the working system on its trucks, from
docs/transport/transport.json (task 338; tools/video/transport.sh). It ends with "## Run it" on the chosen
layout. The title, the opening paragraph and the tree are written by hand.

Usage:
  pages.py write [--root DIR]     write <program>/progress.md, the cycle-time
                                  charts <program>/cycle.svg and the
                                  README's results block
  pages.py check [--root DIR]     (also --check) compare with the files; print the
                                  ones that differ, exit 1; else "pages: up to date"
  pages.py caption ID [--root DIR]
                                  the lines burned into the recording of version ID
  (registering a version is tools/evolution/add.sh with registry.py add; making it chosen is
   tools/evolution/promote.sh; rover_cell/versions.json is written from rover_cell/versions/ by
   registry.py write, on main: task 452)
  pages.py rehash ID --why W [--commit HASH|this]
                                  record, in its file rover_cell/versions/<layout>.json,
                                  the sha256 that the layout and plan files
                                  version ID records have now, keeping the old ones and the reason
                                  in its "rehashed" list; for a change that leaves the
                                  version what it was (the chosen flag leaving the
                                  layout files), never for a change of the cell

The README's results go between the lines
  <!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->
  <!-- END results -->
Output is deterministic: no times, no machine names, "\\n" line ends, UTF-8.
Python 3 standard library only. Exit 2 on a usage or data error.
"""

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
from xml.sax.saxutils import escape as xml_escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates as gate_rules  # noqa: E402  (task 453: a gate's limit and verdict from layout/gate_rules.json)

RULES_NOW = {}  # the tree's gate rules (main sets them from --root)


BEGIN = "<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->"
END = "<!-- END results -->"
REPO_URL = "https://github.com/org-004/solar-bay-assembly/commit/"
COUNTS = {"arms", "part_count"}
THREE_SIG = {"failures_per_bay", "physics_share"}


class Error(Exception):
    pass


# ---------------------------------------------------------------- loading


def repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read_text(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def load_json(path):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as e:
        raise Error("cannot read %s: %s" % (path, e))


def sha256_of(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError as e:
        raise Error("cannot read %s: %s" % (path, e))


def m8_of(v):
    """A version's 8-module type as a version of its own for the tables, or None."""
    m8 = v.get("m8")
    if not m8:
        return None
    return {
        "id": v["id"] + "/m8",
        "layout": m8["layout"],
        "plan": m8["plan"],
        "scores": m8["scores"],
    }


def layout_of(v):
    return os.path.splitext(os.path.basename(v["layout"]["path"]))[0] if v.get("layout") else ""


class Registry:
    def __init__(self, root):
        self.root = root
        self.data = load_json(os.path.join(root, "rover_cell", "versions.json"))
        self.directions = self.data.get("directions", [])
        self.versions = sorted(self.data.get("versions", []), key=lambda v: v["id"])
        self._cards = {}
        self._hashes = {}
        self._git_done = False
        for v in self.versions:
            if v.get("scores"):
                self._cards[v["id"]] = load_json(os.path.join(root, v["scores"]))
            if (v.get("m8") or {}).get("scores"):
                self._cards[m8_of(v)["id"]] = load_json(os.path.join(root, v["m8"]["scores"]))

    def card(self, v):
        return self._cards.get(v["id"])

    def of_direction(self, d):
        return [v for v in self.versions if v["direction"] == d["id"]]

    def commit(self, v):
        """The commit's short hash, or the resolution text for 'this'."""
        if v["commit"] != "this":
            return v["commit"]
        if v["id"] not in self._hashes:
            self._hashes[v["id"]] = self._resolve(v["id"])
        return self._hashes[v["id"]]

    def _resolve(self, vid):
        # A page cannot hold the hash of the commit that adds it, and a page
        # that looked the hash up would differ before and after landing and
        # between a full and a shallow clone. So the page names the commit by
        # the git log command that finds it, the same text everywhere.
        return (
            'the commit that added %s: `git log --format=%%h -S \'"id": "%s"\' '
            "-- rover_cell/versions.json | tail -1`" % (vid, vid)
        )

    def commit_link(self, v):
        c = self.commit(v)
        return c if v["commit"] == "this" else "[%s](%s%s)" % (c, REPO_URL, c)


# ---------------------------------------------------------------- figures


def norm_unit(name, unit):
    if name == "cycle_s" and unit == "s":
        return "s per bay"
    if name == "arms":
        return "arms"
    if unit == "1":
        return ""
    return unit


def items(reg, v):
    """name -> {value, unit, known, rank, better, basis, source} for a version.

    A cycle_s of a bay is marked "one_bay" when it is the time of one bay: a
    version's own figure (no plan), or a scorecard whose plan holds one bay
    (no interval_s). A scorecard of three bays back to back carries one_bay_s
    and interval_s beside its cycle_s (layout/scorecard.md)."""
    out = {}
    for f in v.get("figures", []):
        out[f["name"]] = {
            "value": f.get("value"),
            "unit": norm_unit(f["name"], f.get("unit", "")),
            "known": f.get("known", "none"),
            "source": f.get("source", ""),
        }
    card = reg.card(v)
    if card:
        for m in card.get("measures", []):
            out[m["name"]] = {
                "value": m.get("value"),
                "unit": norm_unit(m["name"], m.get("unit", "")),
                "known": m.get("known", "none"),
                "rank": m.get("rank", ""),
                "better": m.get("better", ""),
                "basis": m.get("basis", ""),
            }
        for f in card.get("figures", []):
            out[f["name"]] = {
                "value": f.get("value"),
                "unit": f.get("unit", ""),
                "known": f.get("known", "none"),
                "basis": f.get("basis", ""),
            }
    cyc = out.get("cycle_s")
    if cyc is not None and cyc["unit"] == "s per bay":
        interval = out.get("interval_s")
        cyc["one_bay"] = interval is None or interval["value"] is None
    return out


def one_bay(reg, v):
    """The time of one bay: one_bay_s beside a cycle of several bays, or a
    cycle_s that is one bay's; none otherwise."""
    its = items(reg, v)
    if its.get("one_bay_s") is not None:
        return with_unit("one_bay_s", its["one_bay_s"])
    cyc = its.get("cycle_s")
    if cyc is not None and cyc.get("one_bay") and cyc["value"] is not None:
        return fmt("cycle_s", cyc["value"]) + " s"
    return "none"


def of_bays(reg, vs):
    """Whether any of the versions has a cycle time of a bay (the column "One bay")."""
    return any((items(reg, v).get("cycle_s") or {}).get("unit") == "s per bay" for v in vs)


def cycle_cell(reg, v):
    """cycle_s with its unit, marked "(one bay)" where it is one bay's."""
    cyc = items(reg, v).get("cycle_s")
    text = with_unit("cycle_s", cyc)
    return text + (
        " (one bay)" if cyc is not None and cyc.get("one_bay") and cyc["value"] is not None else ""
    )


def fmt(name, value):
    if value is None:
        return "none"
    if isinstance(value, str):
        return value
    if name.endswith("_s"):
        return "%.2f" % value
    if name.endswith("_kg"):
        return "%.1f" % value
    if name in COUNTS:
        return str(int(round(value)))
    if name in THREE_SIG:
        return "%.3g" % value
    if float(value).is_integer():
        return str(int(value))
    return "%.6g" % value


def with_unit(name, it):
    if it is None or it["value"] is None:
        return "none"
    s = fmt(name, it["value"])
    unit = it["unit"]
    if unit == "arms" and it["value"] == 1:
        unit = "arm"
    return s + (" " + unit if unit else "")


def cell(reg, v, name):
    return with_unit(name, items(reg, v).get(name))


def why_now(why):
    """A version's recorded why, with run 329's rule marked as retired: since 2026-12-09 the mass
    in transit is a gate on each platform, not a measure to lower (task 409)."""
    return why.replace(
        "The lightest layout passing every gate (329's rule)",
        "Then the lightest layout passing every gate (329's rule, retired on 2026-12-09: "
        "mass in transit is a gate since)",
    )


def mass_cell(reg, v):
    """mass_in_transit_kg, said whole (layout/cell_mass.h, task 329) or robotics only."""
    it = items(reg, v)
    text = cell(reg, v, "mass_in_transit_kg")
    if it.get("mass_in_transit_kg") is None:
        return text
    return text + (" (whole cell)" if "transit_load_a_kg" in it else " (robotics only)")


def mass_lines(reg, v):
    """The README's lead on the whole cell's mass in transit, when the card counts it."""
    it = items(reg, v)
    if "transit_load_a_kg" not in it:
        return []
    kg = lambda name: (
        "none" if (it.get(name) or {}).get("value") is None else "%.1f kg" % it[name]["value"]
    )
    return [
        "Mass in transit, the whole cell (`rover_cell/mass/rows.csv`): **%s**; platform a %s, "
        "platform b %s, each at most %s kg (a gate, not a measure to lower); %s of it not on a published figure (derived %s, "
        "ours %s); the robotics alone %s."
        % (
            kg("mass_in_transit_kg"),
            kg("transit_load_a_kg"),
            kg("transit_load_b_kg"),
            "{:,.0f}".format(RULES_NOW["transit_load_a_kg"]["limit"]),
            kg("assumed_kg"),
            kg("assumed_kg_derived"),
            kg("assumed_kg_ours"),
            kg("robotics_in_transit_kg"),
        ),
        "",
    ]


def plain(reg, v, name):
    it = items(reg, v).get(name)
    return "none" if it is None else fmt(name, it["value"])


def known_cell(reg, v, name):
    """The value with its unit and, when it is known, how it is known."""
    it = items(reg, v).get(name)
    text = cell(reg, v, name)
    if it is None or it.get("value") is None:
        return text
    return "%s (%s)" % (text, it["known"])


def cycle_known(reg, v):
    it = items(reg, v).get("cycle_s")
    return "none" if it is None or it["value"] is None else it["known"]


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(esc(c) for c in r) + " |")
    return lines


def gate_status(card):
    gates = gate_rules.gates(card, RULES_NOW)
    bad = [g["name"] for g in gates if not g.get("pass")]
    if not gates:
        return "none"
    return "all %d pass" % len(gates) if not bad else "FAIL: " + ", ".join(bad)


# ---------------------------------------------------------------- chosen/best


def best_version(reg, d):
    vs = reg.of_direction(d)
    chosen = [v for v in vs if v["status"] == "chosen"]
    if chosen:
        return chosen[-1], True
    rest = [v for v in vs if v["status"] != "candidate"]
    return (rest[-1], False) if rest else (None, False)


def recording_name(v):
    return os.path.basename(v["recording"])


def caption_lines(reg, v):
    lines = ["%s  %s  %s" % (v["id"], v["date"], v["title"])]
    its = items(reg, v)
    parts = []
    cyc = its.get("cycle_s")
    if cyc is None or cyc["value"] is None:
        parts.append("cycle time: none at this version")
    else:
        parts.append(
            "cycle %s (%s%s)"
            % (with_unit("cycle_s", cyc), cyc["known"], ", one bay" if cyc.get("one_bay") else "")
        )
    arms = its.get("arms")
    if arms is not None and arms["value"] is not None:
        n = int(round(arms["value"]))
        parts.append("%d %s" % (n, "arm" if n == 1 else "arms"))
    lines.append(", ".join(parts))
    src = v.get("recording_source")
    if (
        src
        and src.get("added_at")
        and src["added_at"]
        not in (v["commit"], reg.commit(v) if v["commit"] == "this" else v["commit"])
    ):
        lines.append("recorded at %s" % src["added_at"])
    return lines


def alt_text(reg, v):
    t = "; ".join(caption_lines(reg, v)[:2])
    return t.replace("[", "(").replace("]", ")")


# ---------------------------------------------------------------- tables


def measure_table(card):
    rows = []
    for m in card.get("measures", []):
        rows.append(
            [
                m.get("rank", ""),
                m["name"],
                fmt(m["name"], m.get("value")),
                norm_unit(m["name"], m.get("unit", "")) or "-",
                m.get("better", ""),
                m.get("known", ""),
                m.get("basis", ""),
            ]
        )
        if m["name"] == "cycle_s":
            # Beside cycle_s, not ranked (layout/scorecard.md).
            for f in card.get("figures", []):
                rows.append(
                    [
                        "not ranked",
                        f["name"],
                        fmt(f["name"], f.get("value")),
                        f.get("unit", "") or "-",
                        "-",
                        f.get("known", ""),
                        f.get("basis", ""),
                    ]
                )
    for m in (card.get("mix") or {}).get("measures", []):
        # The mix of 8 and 9 module bays (layout/scorecard.md, "The mix").
        rows.append(
            [
                "mix" if m.get("rank") == "beside" else m.get("rank", ""),
                m["name"],
                "%.2f" % m["value"] if m.get("value") is not None else "none",
                "s" if m["name"].startswith("changeover_s") else "s per module",
                m.get("better", ""),
                m.get("known", ""),
                m.get("basis", ""),
            ]
        )
    return table(["Rank", "Measure", "Value", "Unit", "Better", "How known", "Basis"], rows)


def gate_table(card):
    rows = []
    for g in gate_rules.gates(card, RULES_NOW):
        rows.append(
            [
                g["name"],
                "%s %s" % (fmt(g["name"], g.get("figure")), g.get("unit", "")),
                "%s %s %s"
                % (g.get("holds", ""), fmt(g["name"], g.get("limit")), g.get("unit", "")),
                "pass" if g.get("pass") else "FAIL",
            ]
        )
    return table(["Gate", "Figure", "Limit", "Result"], rows)


def figure_table(v):
    rows = []
    for f in v.get("figures", []):
        rows.append(
            [
                f["name"],
                fmt(f["name"], f.get("value")),
                f.get("unit", ""),
                f.get("known", ""),
                f.get("source", ""),
            ]
        )
    return table(["Figure", "Value", "Unit", "How known", "Source"], rows)


def state_blocks(reg, v, heading_note=""):
    out = []
    card = reg.card(v)
    if card:
        out += measure_table(card) + [""] + gate_table(card) + [""]
        out += [
            "The measures and gates are defined in [the scorecard](../layout/scorecard.md).",
            "",
        ]
    if v.get("figures"):
        out += figure_table(v) + [""]
    if not card and not v.get("figures"):
        out += ["This version records no figures.", ""]
    return out


def compare_table(reg, prev, v):
    a, b = items(reg, prev), items(reg, v)
    rows = []
    for name in sorted(set(a) & set(b)):
        x, y = a[name], b[name]
        if x["value"] is None or y["value"] is None:
            diff = "not comparable: not known"
        elif x.get("one_bay", False) != y.get("one_bay", False):
            diff = "not comparable: one bay against the average of three"
        elif x["unit"] != y["unit"]:
            diff = "not comparable: %s vs %s" % (x["unit"] or "no unit", y["unit"] or "no unit")
        else:
            d = round(y["value"] - x["value"], 9)
            diff = ("+" if d > 0 else "") + fmt(name, d) + (" " + y["unit"] if y["unit"] else "")
        if x["known"] != y["known"]:
            diff += " (%s \u2192 %s)" % (x["known"], y["known"])
        rows.append([name, with_unit(name, x), with_unit(name, y), diff])
    if not rows:
        return ["No measure or figure is shared by the two versions.", ""]
    return table(
        ["Measure", "Before (%s)" % prev["id"], "Now (%s)" % v["id"], "Difference"], rows
    ) + [""]


def link_files(v):
    parts = []
    if v.get("layout"):
        parts.append("[layout](../%s)" % v["layout"]["path"])
    if v.get("plan"):
        parts.append("[plan](../%s)" % v["plan"]["path"])
    if v.get("scores"):
        parts.append("[scorecard](../%s)" % v["scores"])
    return "**Files.** " + ", ".join(parts) if parts else ""


def competition_table(reg, v, cands):
    rows = []
    for w in [v] + cands:
        rows.append(
            [
                w["id"] + (" (this version)" if w is v else ""),
                cycle_cell(reg, w),
                one_bay(reg, w),
                plain(reg, w, "arms"),
                plain(reg, w, "part_count"),
                mass_cell(reg, w),
                plain(reg, w, "failures_per_bay"),
                cycle_known(reg, w),
                "[%s](../docs/evolution/%s)" % (recording_name(w), recording_name(w)),
                "[%s](../%s)" % (os.path.basename(w["layout"]["path"]), w["layout"]["path"])
                if w.get("layout")
                else "none",
                reg.commit_link(w),
                w["status"],
            ]
        )
    return table(
        [
            "Version",
            "Cycle time",
            "One bay",
            "Arms",
            "Part count",
            "Mass in transit",
            "Failures per bay",
            "Cycle time is",
            "Recording",
            "Layout",
            "Commit",
            "Status",
        ],
        rows,
    )


# ---------------------------------------------------------------- direction page


def chart_unit(reg, vs):
    for v in reversed(vs):
        it = items(reg, v).get("cycle_s")
        if it and it["value"] is not None:
            return it["unit"]
    return None


def physics_block(reg, v):
    """The recording of the version's cycle in physics, when its file exists."""
    name = "%s-physics.gif" % v["id"]
    if not os.path.exists(os.path.join(reg.root, "docs", "evolution", name)):
        return []
    layout = os.path.splitext(os.path.basename(v["layout"]["path"]))[0]
    return [
        "This recording shows the module arm's take and set of one module of %s in physics "
        "(`rover_cell/physics/%s.json`, `//physics:run_physics`)." % (v["id"], layout),
        "",
        "![%s in physics: the module arm takes and sets one module](../docs/evolution/%s)"
        % (v["id"], name),
        "",
    ]


def direction_page(reg, d):
    vs = reg.of_direction(d)
    L = (
        ["# " + d["title"], "", d["description"], ""]
        + ([d["assumed"], ""] if d.get("assumed") else [])
        + ["**Limits.** " + d["limits"], ""]
    )
    if not vs:
        L += [
            "No version yet: nothing of this direction has been built or planned.",
            "",
            "[Back to the README](../README.md)",
            "",
        ]
        return "\n".join(L)
    best, chosen = best_version(reg, d)
    L += ["## Where it stands", ""]
    if best is None:
        L += ["Only candidates exist: no version of this direction is chosen or settled.", ""]
    else:
        if chosen:
            L += ['The chosen version is %s, "%s".' % (best["id"], best["title"]), ""]
        else:
            L += [
                'No version is chosen; the newest version that is not a candidate is %s, "%s".'
                % (best["id"], best["title"]),
                "",
            ]
        L += state_blocks(reg, best)
    L += ["## Progress", ""]
    rows = []
    for v in vs:
        bay = [one_bay(reg, v)] if of_bays(reg, vs) else []
        rows.append(
            [
                v["id"],
                v["date"],
                v["title"] + (" (candidate)" if v["status"] == "candidate" else ""),
                cycle_cell(reg, v),
            ]
            + bay
            + [
                plain(reg, v, "arms"),
                plain(reg, v, "part_count"),
                mass_cell(reg, v),
                cycle_known(reg, v),
            ]
        )
    L += table(
        ["Version", "Date", "Title", "Cycle time"]
        + (["One bay"] if of_bays(reg, vs) else [])
        + ["Arms", "Part count", "Mass in transit", "Cycle time is"],
        rows,
    ) + [""]
    if any(items(reg, v).get("one_bay_s") is not None for v in vs):
        L += [
            "The cycle time of a version with a plan is the average bay of three bays planned back "
            "to back, (end of bay 2's bay out \u2212 start of bay 0's tube in) / 3; \"One bay\" is its "
            "bay 0 alone, from tube in to bay out. A version without a plan has the time of one bay, "
            "marked so ([the scorecard](../layout/scorecard.md)).",
            "",
        ]
    unit = chart_unit(reg, vs)
    if unit is None:
        L += ["No version of this direction has a cycle time yet, so there is no chart.", ""]
    else:
        L += [
            "![Cycle time of each version](cycle.svg)",
            "",
            "A filled circle is a cycle time that is planned, a square one that is measured, a hollow "
            "circle one that is modelled; a lighter marker is a candidate that was not chosen.",
        ]
        if any(items(reg, v).get("one_bay_s") is not None for v in vs):
            L[-1] += (
                ' A value marked "1 bay" is one bay\'s; the others are the average of three bays back to back.'
            )
        left = [
            v["id"]
            for v in vs
            if (items(reg, v).get("cycle_s") or {}).get("value") is not None
            and items(reg, v)["cycle_s"]["unit"] != unit
        ]
        if left:
            L[-1] += (
                " The chart shows %s only; %s %s left out because the cycle time there is in a different unit."
                % (
                    unit,
                    ", ".join(left),
                    "is" if len(left) == 1 else "are",
                )
            )
        L += [""]
    settled = [v for v in vs if v["status"] != "candidate"]
    for i in range(len(settled) - 1, -1, -1):
        v = settled[i]
        L += (
            [
                "## %s %s" % (v["id"], v["title"]),
                "",
                "![%s](../docs/evolution/%s)" % (alt_text(reg, v), recording_name(v)),
                "",
            ]
            + physics_block(reg, v)
            + [
                "%s, %s, commit %s" % (v["date"], v["status"], reg.commit_link(v)),
                "",
                "**What changed.** " + v["changed"],
                "",
                "**Why.** " + why_now(v["why"]),
                "",
            ]
        )
        L += state_blocks(reg, v)
        if i > 0:
            L += [
                "**Against %s.**" % settled[i - 1]["id"],
                "",
                "Each figure as the two versions' own sources report it; the conditions of a run "
                "may differ between them (see each figure's source).",
                "",
            ] + compare_table(reg, settled[i - 1], v)
        else:
            L += ["First version of this direction.", ""]
        cands = [w for w in vs if w.get("competed_with") == v["id"]]
        if cands:
            L += (
                ["**Candidates it was chosen over.**", ""] + competition_table(reg, v, cands) + [""]
            )
        files = link_files(v)
        if files:
            L += [files, ""]
    L += ["[Back to the README](../README.md)", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- chart


def nice_max(x):
    import math

    if x <= 0:
        return 1.0
    mag = 10 ** math.floor(math.log10(x))
    for m in (1, 2, 2.5, 5, 10):
        if x <= m * mag:
            return m * mag
    return 10 * mag


def chart_svg(reg, d):
    vs = reg.of_direction(d)
    unit = chart_unit(reg, vs)
    if unit is None:
        return None
    W, H, ml, mr, mt, mb = 640, 300, 72, 24, 44, 56
    pts = []
    for i, v in enumerate(vs):
        it = items(reg, v).get("cycle_s")
        if it and it["value"] is not None and it["unit"] == unit:
            pts.append((i, v, it))
    top = nice_max(max(p[2]["value"] for p in pts) * 1.05)
    pw, ph = W - ml - mr, H - mt - mb
    n = len(vs)

    def X(i):
        return ml + pw * (i + 0.5) / n

    def Y(val):
        return mt + ph * (1 - val / top)

    S = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'font-family="DejaVu Sans, Arial, sans-serif" font-size="11">' % (W, H, W, H),
        "<title>Cycle time of each version, %s</title>" % xml_escape(unit),
        '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H),
        '<text x="%d" y="22" font-size="14" font-weight="bold" fill="#222222">Cycle time of each version (%s)</text>'
        % (ml, xml_escape(unit)),
    ]
    for k in range(6):
        val = top * k / 5
        y = Y(val)
        S.append(
            '<line x1="%d" y1="%.2f" x2="%d" y2="%.2f" stroke="#e1e5ea" stroke-width="1"/>'
            % (ml, y, W - mr, y)
        )
        S.append(
            '<text x="%d" y="%.2f" text-anchor="end" fill="#444444">%s</text>'
            % (ml - 6, y + 4, "%g" % round(val, 4))
        )
    S.append(
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#444444"/>' % (ml, mt + ph, W - mr, mt + ph)
    )
    S.append(
        '<text transform="translate(16 %.2f) rotate(-90)" text-anchor="middle" fill="#444444">cycle time (%s)</text>'
        % (mt + ph / 2, xml_escape(unit))
    )
    for i, v in enumerate(vs):
        S.append(
            '<text x="%.2f" y="%d" text-anchor="middle" fill="#444444">%s</text>'
            % (X(i), mt + ph + 16, xml_escape(v["id"]))
        )
    line = [p for p in pts if p[1]["status"] != "candidate"]
    if len(line) > 1:
        S.append(
            '<polyline fill="none" stroke="#1f5fa8" stroke-width="1.5" points="%s"/>'
            % " ".join("%.2f,%.2f" % (X(p[0]), Y(p[2]["value"])) for p in line)
        )
    for i, v, it in pts:
        colour = "#9aa5b1" if v["status"] == "candidate" else "#1f5fa8"
        fill = "#ffffff" if it["known"] == "modelled" else colour
        if it["known"] == "measured":
            S.append(
                '<rect x="%.2f" y="%.2f" width="10" height="10" fill="%s" stroke="%s" stroke-width="2"/>'
                % (X(i) - 5, Y(it["value"]) - 5, fill, colour)
            )
        else:
            S.append(
                '<circle cx="%.2f" cy="%.2f" r="5" fill="%s" stroke="%s" stroke-width="2"/>'
                % (X(i), Y(it["value"]), fill, colour)
            )
        label = fmt("cycle_s", it["value"])
        if it.get("one_bay") and any(items(reg, w).get("one_bay_s") is not None for w in vs):
            label += " (1 bay)"
        S.append(
            '<text x="%.2f" y="%.2f" text-anchor="middle" fill="#222222">%s</text>'
            % (X(i), Y(it["value"]) - 10, xml_escape(label))
        )
    ly = H - 12
    S.append(
        '<circle cx="%d" cy="%d" r="4" fill="#1f5fa8" stroke="#1f5fa8" stroke-width="2"/>'
        % (ml, ly - 4)
    )
    S.append('<text x="%d" y="%d" fill="#444444">planned</text>' % (ml + 10, ly))
    S.append(
        '<rect x="%d" y="%d" width="8" height="8" fill="#1f5fa8" stroke="#1f5fa8" stroke-width="2"/>'
        % (ml + 86, ly - 8)
    )
    S.append('<text x="%d" y="%d" fill="#444444">measured</text>' % (ml + 100, ly))
    S.append(
        '<circle cx="%d" cy="%d" r="4" fill="#ffffff" stroke="#1f5fa8" stroke-width="2"/>'
        % (ml + 180, ly - 4)
    )
    S.append('<text x="%d" y="%d" fill="#444444">modelled</text>' % (ml + 190, ly))
    S.append(
        '<circle cx="%d" cy="%d" r="4" fill="#9aa5b1" stroke="#9aa5b1" stroke-width="2"/>'
        % (ml + 270, ly - 4)
    )
    S.append('<text x="%d" y="%d" fill="#444444">candidate</text>' % (ml + 280, ly))
    S.append("</svg>")
    return "\n".join(S) + "\n"


# ---------------------------------------------------------------- README


def mix_of(reg, v):
    """The mix's measures of a version's card by name ({} when the card states no mix)."""
    card = reg.card(v) or {}
    ms = {m["name"]: m.get("value") for m in (card.get("mix") or {}).get("measures", [])}
    return ms if ms.get("s_per_module") is not None else {}


def mix_lines(reg, v):
    """The rover cell's lead for a version whose card states the mix: seconds a module over
    three bays of 8 and three of 9, the worse type and the bound."""
    ms = mix_of(reg, v)
    if not ms:
        return []
    s = lambda name: "none" if ms.get(name) is None else "%.2f s" % ms[name]
    worse = "8" if (ms.get("s_per_module_m8") or 0) > (ms.get("s_per_module_m9") or 0) else "9"
    m8 = m8_of(v)
    return [
        "**%s** a module over the owner's mix (planned), %s: three bays of 8 modules and three of 9 "
        "back to back, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. "
        "The worse type is %s modules, %s a module; the lower bound for the mix is %s. One layout "
        "builds both: `%s` and its 8-module twin `%s`."
        % (
            s("s_per_module"),
            v["id"],
            worse,
            s("s_per_module_worse"),
            s("s_per_module_bound"),
            layout_of(v),
            layout_of(m8) if m8 else (reg.card(v) or {})["mix"].get("layout_m8", ""),
        ),
        "",
    ]


def same_or_each(values):
    """One value when the bay types agree on it, else each, 9 modules first: '9' or '9 / 8'."""
    return values[0] if len(set(values)) == 1 else " / ".join(values)


def equipment_lines(reg, vs):
    """The cell's equipment and placement error, once for both bay types (one cell)."""
    f = lambda name, get: same_or_each([get(reg, v, name) for v in vs])
    return [
        "The cell: %s arms, %s pieces of equipment, placement error %s."
        % (f("arms", plain), f("part_count", plain), f("placement_mm", known_cell)),
        "",
    ]


def results_block(reg):
    L = []
    for d in reg.directions:
        L += ["### " + d["title"], ""] + (
            [d["assumed"], ""] if d.get("assumed") else []
        )  # task 493: one source
        link = "[%s: progress and versions](%s)" % (d["title"], page_path(d))
        best, chosen = best_version(reg, d)
        candidates = [v for v in reg.of_direction(d) if v["status"] == "candidate"]
        if best is None and candidates:
            # Only candidates: the newest one, said to be one, rather than none.
            best = candidates[-1]
            L += [
                "Only candidates exist; the newest, %s, is a candidate weighed against %s, not chosen."
                % (best["id"], best.get("competed_with") or "no version"),
                "",
            ]
        if best is None:
            L += ["No version yet.", "", link, ""]
            continue
        L += mix_lines(reg, best)
        L += ["![%s](%s)" % (alt_text(reg, best), best["recording"]), ""]
        m8 = m8_of(best)
        if m8:
            L += ["The recording shows a bay of 9 modules (`%s`)." % layout_of(best), ""]
        L += closeup_lines(reg.root, best)
        bay = of_bays(reg, [best])
        ms = mix_of(reg, best)
        types = [(best, "9 modules" if m8 else best["id"], "s_per_module_m9")] + (
            [(m8, "8 modules", "s_per_module_m8")] if m8 else []
        )
        rows = []
        for v, label, per_module in types:
            c = reg.card(v)
            rows.append(
                [label]
                + (
                    ["none" if ms.get(per_module) is None else "%.2f s" % ms[per_module]]
                    if ms
                    else []
                )
                + [
                    cycle_cell(reg, v)
                    + ("" if cycle_known(reg, v) == "none" else " (%s)" % cycle_known(reg, v))
                ]
                + ([one_bay(reg, v)] if bay else [])
                + [
                    plain(reg, v, "failures_per_bay"),
                    plain(reg, v, "physics_share"),
                    gate_status(c) if c else "none",
                ]
            )
        L += table(
            ["Bay, " + best["id"] if m8 else "Version"]
            + (["Seconds a module"] if ms else [])
            + ["Cycle time"]
            + (["One bay"] if bay else [])
            + ["Failures per bay", "Physics share", "Gates"],
            rows,
        ) + [""]
        L += equipment_lines(reg, [v for v, _, _ in types])
        L += mass_lines(reg, best) or ["Mass in transit: %s." % mass_cell(reg, best), ""]
        L += [link, ""]
    return "\n".join(L)


CLOSEUPS_RECORD = "docs/closeups/closeups.json"


def closeups_shown(record, v):
    """Task 494: the close-ups are shown only while their record names version v and v's plan (its sha256)."""
    return (
        bool(record)
        and record.get("version") == v["id"]
        and record.get("plan_sha256") == (v.get("plan") or {}).get("sha256")
    )


def closeup_lines(root, v):
    """The rover cell's close-ups of a rail and of a module being fastened (task 494), under its recording, from
    docs/closeups/closeups.json (tools/video/closeups.sh): none unless the record is of version v and its plan."""
    path = os.path.join(root, CLOSEUPS_RECORD)
    if not os.path.isfile(path):
        return []
    r = load_json(path)
    if not closeups_shown(r, v):
        return []
    films = [(k, r["films"][k]) for k in ("rail", "module") if k in r.get("films", {})]
    keys = ("gif", "index", "bay", "from_s", "to_s", "shows", "not_drawn", "frames_a_second")
    if len(films) != 2 or not all(
        all(k in f for k in keys) and os.path.isfile(os.path.join(root, f["gif"])) for _, f in films
    ):
        return []
    L = [
        "Close up, %s: its committed plan played back at real time, %g frames a second (`viewer_layout "
        "--play`, not physics), in the middle bay of three at the line's end stations; no shade structure is "
        "drawn. Recorded by `%s`." % (v["id"], films[0][1]["frames_a_second"], r["command"]),
        "",
    ]
    for kind, f in films:
        what = (
            "a rail held at its place while its strap is tightened from below"
            if kind == "rail"
            else "a module set on its rails and riveted from below"
        )
        L += [
            "![%s: %s](%s)" % (v["id"], what, f["gif"]),
            "",
            "**%s %d of bay %d**, %.1f to %.1f s of the plan: %s; %s."
            % (
                kind.capitalize(),
                f["index"],
                f["bay"],
                f["from_s"],
                f["to_s"],
                f["shows"],
                f["not_drawn"],
            ),
            "",
        ]
    return L


SITE_RECORD = "docs/site/site.json"


def site_whole(r):
    """Modules a day of a site film's record as a whole number: the one the film burns and site_run.py prints
    (site_film.py's modules_per_day_whole, task 462), not 1285.5 rounded again to 1,286."""
    w = r.get("modules_per_day_whole")
    return "{:,}".format(int(round(r["modules_per_day"])) if w is None else w)


SITE_LIMITS = {"gif": 4_000_000, "close": 4_000_000}


def site_lines(root):
    """The README's site section from docs/site/site.json (task 334; tools/video/site_film.sh
    writes it with the films from a record of the site model)."""
    r = load_json(os.path.join(root, SITE_RECORD))
    films = r.get("films", {})
    for k in ("gif", "close"):
        f = films.get(k)
        if not f or not os.path.exists(os.path.join(root, f.get("path", ""))):
            raise Error("%s: no film %s, or its file is missing" % (SITE_RECORD, k))
        if f["bytes"] > SITE_LIMITS[k]:
            raise Error(
                "%s: %s is %d bytes, over %d" % (SITE_RECORD, f["path"], f["bytes"], SITE_LIMITS[k])
            )
    if r["last_frame"] != r["totals"]:
        raise Error(
            "%s: the last frame's counters %s are not the record's totals %s"
            % (SITE_RECORD, r["last_frame"], r["totals"])
        )
    commit = r["commit"]
    link = (
        commit
        if "+" in commit or commit == "unknown"
        else "[`%s`](%s%s)" % (commit, REPO_URL, commit)
    )
    g, c = films["gif"], films["close"]
    alt = (
        "Simulation: the site model's run at %s played back from above, %s modules set in %.1f days by one "
        "working system, %s modules a day"
        % (commit, "{:,}".format(r["modules"]), r["days"], site_whole(r))
    )
    L = [
        "### The site: one working system builds a %.1f MWdc solar farm" % r["site_mw"],
        "",
        "One working system is the cell, which stands on its two skids beside the rows and builds each "
        "bay (a torque tube with its rails and 8 or 9 modules), and %d rovers that carry each bay out "
        "and set it on its piles%s."
        % (
            r["fleet"],
            (
                " between %s and %s every day: %g hours worked a day on average, the weather's stops, the hours the ground is "
                "too wet to drive (by the soil moisture on record) and the public holidays taken out"
                % (r["window"][0], r["window"][1], r["hours_a_day"])
            )
            if "window" in r
            else ", %g hours worked a day" % r["hours_a_day"],
        ),
        "",
        "![%s](%s)" % (alt, g["path"]),
        "",
        "| Modules a day | MWdc a day | Days for this site | Days for 1 GW | Systems for 1 GW in 90 days "
        "| The cell alone, modules a day |",
        "|---|---|---|---|---|---|",
        "| **%s** | %.2f | %.1f | %.0f | %d | %s |"
        % (
            site_whole(r),
            r["mw_per_day"],
            r["days"],
            r["days_1gw"],
            r["systems_1gw_90d"],
            "{:,}".format(int(round(r["cell_alone_per_day"]))),
        ),
        "",
        "%s: %s, %.1f MWdc, %s modules; %d rovers at %.1f m/s, uptime %.2f, %g h a day, %d moves of the "
        "cell. A simulation: the site model's record at %s played back, every rover where the model put it "
        "and every counter the record's own (x%s in this GIF). %s"
        % (
            r["case"][0].upper() + r["case"][1:],
            r["site"].split(",")[0],
            r["site_mw"],
            "{:,}".format(r["modules"]),
            r["fleet"],
            r["speed"],
            r["uptime"],
            r["hours_a_day"],
            r["moves"],
            link,
            "{:,}".format(g["speedup"]),
            row_end_sentence(r),
        ),
        "",
        "![Simulation: the same run closer, a few rows next to the cell over %g hours of day %d from %s](%s)"
        % (c["hours"], c["day"], c["starts"], c["path"]),
        "",
        "The same record closer and to scale, %d m across: a few rows next to the cell over %g hours of day %d "
        "from %s, x%s. Both remade from a fresh record by `%s`."
        % (
            c["across_m"],
            c["hours"],
            c["day"],
            c["starts"],
            "{:,}".format(c["speedup"]),
            r["command"],
        ),
        "",
    ]
    best = r.get("best")
    if best:
        case = best["case"].split(":")[0]
        L += [
            "The case of the site model's table where the cell is the limit, %s (the site model's run at %s): "
            "**%s** modules a day, the site in %.1f days."
            % (case, best["commit"], site_whole(best), best["days"]),
            "",
        ]
    L += crew_lines(r)
    L += labelled_cases_lines(root)
    L += ["[The site model](site/README.md)", ""]
    return L


SECOND_SITE = ("docs/site-benban/benban_night.json", "docs/site-benban/benban_cases.json")


def second_site_case(root):
    """Task 380: a second case at another site, from the labelled film's JSON and site_windows.py's cases
    (tools/video/site_film_second.sh writes both): (the film's case, the daylight case), or None when the
    files are absent. Never the system's figure; the README lists it under the labelled cases and the site
    model's README shows it in full."""
    film_path, cases_path = (os.path.join(root, p) for p in SECOND_SITE)
    if not os.path.exists(film_path):
        return None
    r, cs = load_json(film_path), load_json(cases_path)
    f = r["films"].get("gif")
    if not f or not os.path.exists(os.path.join(root, f["path"])):
        raise Error("%s: no film gif, or its file is missing" % SECOND_SITE[0])
    if r["last_frame"] != r["totals"]:
        raise Error("%s: the last frame's counters are not the record's totals" % SECOND_SITE[0])
    by = {c["name"]: c for c in cs["cases"]}
    night = [
        c
        for c in cs["cases"]
        if abs(c["modules_per_day"] - r["modules_per_day"]) < 0.06
        and abs(c["hours"] - r["hours_a_day"]) < 1e-9
    ]
    if not night or "daylight" not in by:
        raise Error(
            "%s: the film's case is not one of %s's, or no daylight case"
            % (SECOND_SITE[0], SECOND_SITE[1])
        )
    return night[0], by["daylight"]


US_CASE = "docs/site-us/fifth_standard_cases.json"


def us_case(root):
    """Task 472: the labelled US case (Fifth Standard Solar, California, by daylight within its permit), from
    site_case.py's cases (site/site_figures.py --run us writes them): its default window's case, or None when the
    file is absent. Never the system's figure; the site model's README shows it in full."""
    path = os.path.join(root, US_CASE)
    if not os.path.exists(path):
        return None
    cs = load_json(path)["cases"]
    if not cs or any(k not in cs[0] for k in ("modules_per_day", "mud", "label_site", "mw")):
        raise Error("%s: no case with its modules a day, mud and label" % US_CASE)
    return cs[0]


CELL_WINDOW = "docs/site-cell-window/site_cell_window.txt"
CELL_WINDOW_HOURS = {"cell 07-22": "07:00-22:00", "cell 06-24": "06:00-24:00"}


def cell_window_cases(root):
    """Task 399: the labelled after-hours case at the reference site ("If the Secretary agreed", task 389, landed by
    393), from site_cell_window.py's committed output read by its own parser: its cases, or None when the output
    is absent. Never the system's figure; the README lists it under the labelled cases and the site model's
    README shows it in full."""
    path = os.path.join(root, CELL_WINDOW)
    if not os.path.exists(path):
        return None
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "site_cell_window", os.path.join(root, "site", "site_cell_window.py")
    )
    scw = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.join(root, "site"))
    try:
        spec.loader.exec_module(scw)
    finally:
        sys.path.pop(0)
    with open(path, encoding="utf-8") as f:
        g = scw.parse(f.read())
    if not g["cases"]:
        raise Error("%s: no after-hours case" % CELL_WINDOW)
    return g["cases"]


def labelled_cases_lines(root):
    """The site's labelled cases, under their own heading below the reference and never in a column with
    its figure: one line each, linked to the site model's README, which shows each in full."""
    night = second_site_case(root)
    after = cell_window_cases(root)
    us = us_case(root)
    if night is None and after is None and us is None:
        return []
    fmt = lambda v: "{:,}".format(int(round(v)))
    L = ["#### Labelled cases, not the system's figure", ""]
    if night is not None:
        n, d = night
        L.append(
            "- [A second site: Benban plot 16-2 (Egypt), worked at night](site/README.md#a-second-case-benban-"
            "plot-16-2-egypt-where-night-work-is-lawful). %s The same system (%d rovers, cell %s) at a site "
            "rebuilt like Bomen at %.1f MWdc: %s modules a day at night (%s), %s by daylight."
            % (
                n["label_site"],
                n["fleet"],
                n["version"],
                n["mw"],
                fmt(n["modules_per_day"]),
                n["label"].split(" (")[0].split(": ", 1)[-1],
                fmt(d["modules_per_day"]),
            )
        )
    if us is not None:
        L.append(
            "- [A US case: Fifth Standard Solar (California), by daylight](site/README.md#a-us-case-fifth-standard-"
            "solar-california-by-daylight-within-its-permit). %s The same system (%d rovers, cell %s) at a site "
            "rebuilt like Bomen at %.1f MWdc: %s modules a day (%s-%s at the mud's edges) within its permit's "
            "hours by daylight, mud %.1f %% of the hours worked."
            % (
                us["label_site"],
                us["fleet"],
                us["version"],
                us["mw"],
                fmt(us["modules_per_day"]["mid"]),
                fmt(us["modules_per_day"]["high"]),
                fmt(us["modules_per_day"]["low"]),
                100 * us["mud"]["mid"],
            )
        )
    if after is not None:
        a_day = [c["a_day"] for c in after]
        L.append(
            "- [If the Secretary agreed, the cell would build after hours](site/README.md#if-the-secretary-"
            "agreed-the-cell-builds-after-hours). Not lawful at Bomen as consented: condition 10 of its "
            "consent allows work outside its hours only if the Secretary agrees, and no record shows that "
            "agreement for module work. The cell alone building bays onto stands after hours, the rovers "
            "setting them by day: %s to %s modules a day, rover-set, over %d cases of hours and stock."
            % (fmt(min(a_day)), fmt(max(a_day)), len(a_day))
        )
    return L + [""]


def row_end_sentence(r):
    if "others_per_day" not in r:  # a record before task 339
        return (
            "The figure still counts each row's first bay (%.1f %% of the modules), which a rover cannot set "
            "yet." % (100.0 * r["row_end_share"])
        )
    return (
        "The figure counts only the modules the rovers set: each row's first bay (%.1f %% of the modules), "
        "which a rover cannot set, is set by a row-end crew, %s modules a day beside it."
        % (100.0 * r["row_end_share"], "{:,}".format(int(round(r["others_per_day"]))))
    )


def crew_lines(r):
    """Output per person (task 347), from site.json's 'crew' (site_film.py, site/site_crew.py, the trades
    of site/reference_site.json); the trades themselves are listed in the site model's README."""
    c = r.get("crew")
    if not c:
        return []
    cs = c["cases"]
    ref = cs["reference"]
    b = c["bar"]
    L = [
        "The people the working system needs on the site: %d trades, each number ours with its basis in "
        "[`site/reference_site.json`](site/reference_site.json) (`crew`), listed in [the site model's "
        "README](site/README.md#the-crew-task-347)." % len(c["trades"]),
        "",
        "| Modules a paid person-hour (the weather's stops paid, task 371) | Low crew | Reference | High crew |",
        "|---|---|---|---|",
    ]
    for part, what in (
        ("system", "The system's own work (rover-set modules over the system's crew), simulated"),
        (
            "site",
            "Everything the site gets from the system (all its modules over everyone above), simulated",
        ),
    ):
        L.append(
            "| %s | %.1f | **%.1f** | %.1f |"
            % (what, cs["low"]["mph"][part], ref["mph"][part], cs["high"]["mph"][part])
        )
    L += [
        "| People a shift, the system's / everyone | %d / %d | %d / %d | %d / %d |"
        % tuple(
            x
            for k in ("low", "reference", "high")
            for x in (cs[k]["shift"]["system"], cs[k]["shift"]["site"])
        ),
        "",
        "The published bar, claimed by the makers or reported by the press (run 335's study of what a "
        "builder buys on): by hand %g-%g modules a person-hour; robot-assisted "
        "crews %g (Maximo) and %g (Luminous); Gritt claims %g-%g panels a person a day for an 8-person crew. "
        "Piles, wiring, the joints' fastening and commissioning are left to others and counted in no figure "
        "here."
        % (
            b["by_hand"][0],
            b["by_hand"][1],
            b["maximo"],
            b["luminous"],
            b["gritt_a_person_a_day"][0],
            b["gritt_a_person_a_day"][1],
        ),
        "",
    ]
    return L


TRANSPORT_RECORD = "docs/transport/transport.json"
TRANSPORT_MAX_BYTES = 600_000
LB = 0.45359237


def transport_margin(t, key=None):
    """A truck's tightest margin (or its margin `key`) in words: 'width 0.153 m (2.438 of 2.591 m)'."""
    key = key or t["tightest"]
    m = t["margins"][key]
    if m["unit"] == "lb":
        return "%s %s lb (%s of %s lb)" % (
            key,
            "{:,}".format(int(round(m["margin"]))),
            "{:,}".format(int(round(m["figure"]))),
            "{:,}".format(int(round(m["limit"]))),
        )
    if m["unit"] == "kg" and key == "mass":
        return "mass %s kg (%s of %s kg)" % (
            "{:,.1f}".format(m["margin"]),
            "{:,.1f}".format(m["figure"]),
            "{:,.0f}".format(m["limit"]),
        )
    if m["unit"] == "kg":
        return "%s %s lb (%s of %s lb gross)" % (
            t["tightest"],
            "{:,}".format(int(round(m["margin"] / LB))),
            "{:,}".format(int(round(m["figure"] / LB))),
            "{:,}".format(int(round(m["limit"] / LB))),
        )
    if m["margin"] < 0.1:
        return "%s %.1f mm (%.4f of %.4f m)" % (key, 1000 * m["margin"], m["figure"], m["limit"])
    return "%s %.3f m (%.3f of %.3f m)" % (key, m["margin"], m["figure"], m["limit"])


def transport_lines(root):
    """The README's section of the working system on its trucks from docs/transport/transport.json
    (task 338; tools/video/transport.sh writes the pictures and the record). Its one picture is the whole
    working system (the owner, 2026-12-09 20:50: the caption counts the whole system, so the picture shows
    it); the others stay checked and in docs/transport/. Since task 434 the rovers ride run 429's way W2."""
    r = load_json(os.path.join(root, TRANSPORT_RECORD))
    pics = r["pictures"]
    for k in ("cell", "working", "fleet", "system"):
        p = pics.get(k)
        if not p or not os.path.exists(os.path.join(root, p["path"])):
            raise Error("%s: no picture %s, or its file is missing" % (TRANSPORT_RECORD, k))
        if (
            p["bytes"] > TRANSPORT_MAX_BYTES
            or os.path.getsize(os.path.join(root, p["path"])) != p["bytes"]
        ):
            raise Error(
                "%s: %s is not the record's %d bytes at most %d"
                % (TRANSPORT_RECORD, p["path"], p["bytes"], TRANSPORT_MAX_BYTES)
            )
    commit = r["commit"]
    link = commit if "+" in commit else "[`%s`](%s%s)" % (commit, REPO_URL, commit)
    cell, rv = r["cell"], r["rovers"]
    n_cell, n_rigs, n_all = cell["count"], rv["count"], r["system_trucks"]

    def n_of(n, what):
        return "%d %s%s" % (n, what, "" if n == 1 else "s")

    def platform_t(t):
        return (
            "Platform %s on its own %s: %s kg on the deck of the %s kg gate, centre of mass %+.2f m along the "
            "skid (taken %.2f m behind its middle, the worse way round), drive tandem %s lb of %s, stowed top "
            "%.4f m of %.4f on the %.0f mm deck, width %.3f of %.3f m; **tightest margin %s**%s"
            % (
                t["skids"][0],
                t["trailer"],
                "{:,.1f}".format(t["load_kg"]),
                "{:,.0f}".format(t["margins"]["mass"]["limit"]),
                t["com_m"],
                t["com_behind_m"],
                "{:,}".format(int(round(t["tandem_lb"]))),
                "{:,}".format(int(t["margins"]["drive tandem"]["limit"])),
                t["height_m"],
                r["limits"]["height_m"],
                1000 * t["deck_height_m"],
                t["margins"]["width"]["figure"],
                t["margins"]["width"]["limit"],
                transport_margin(t),
                "" if t["legal"] else " (**over a limit**)",
            )
        )

    def rig_margin(m):
        if m["unit"] == "m":
            return "%.0f mm (%.3f of %.2f m)" % (1000 * m["margin"], m["figure"], m["limit"])
        if m["unit"] == "lb":
            return "%s lb (%s of %s lb)" % (
                "{:,}".format(int(round(m["margin"]))),
                "{:,}".format(int(round(m["figure"]))),
                "{:,}".format(int(round(m["limit"]))),
            )
        if m["unit"] == "deg":
            return "%.2f deg (a deck tilted %.0f deg against the %.1f deg the rover climbs)" % (
                m["margin"],
                m["figure"],
                m["limit"],
            )
        return "%g (%g of %g)" % (m["margin"], m["figure"], m["limit"])

    cell_t = "; ".join(platform_t(t) for t in cell["trucks"])
    winch_t = " and ".join(
        "%s lb (%s)" % ("{:,}".format(int(round(t["winch"]["pull_lb"]))), t["skids"][0])
        for t in cell["trucks"]
    )
    w0 = cell["trucks"][0]["winch"]
    t0 = rv["trucks"][0]
    order = sorted(
        t0["margins"], key=lambda k: t0["margins"][k]["margin"] / abs(t0["margins"][k]["limit"])
    )
    tight = "; ".join(
        "(%d) **%s %s**, basis: %s"
        % (i + 1, k, rig_margin(t0["margins"][k]), t0["margins"][k]["basis"])
        for i, k in enumerate(order[:3])
    )
    pay = t0["margins"]["pickup payload"]
    rover = r["rover"]
    td = rover["tie_downs"]
    ld = rv["loading"]
    legal = all(t["legal"] for t in cell["trucks"] + rv["trucks"])
    return [
        "### The working system on the road: %s, %s for the cell and %s for the rovers"
        % (n_of(n_all, "vehicle"), n_of(n_cell, "rollback"), n_of(n_rigs, "rig")),
        "",
        "**A working system travels on %d vehicles, with no crane and no ramp:** each of the cell's two "
        "platforms is winched on and off its own tilt-bed rollback, and the %d rovers ride %s, %d in single "
        "file on each, driving themselves up the tilted deck. Counted from the model at %s, version %s (`%s`), "
        "from the scored mass, the rover envelope and the road and makers' limits."
        % (
            n_all,
            r["fleet"],
            n_of(n_rigs, "pickup-drawn tilt trailer"),
            rv["per_load"],
            link,
            r["version"],
            r["layout"],
        ),
        "",
        "![The whole working system on the road: %s for the cell and %s carrying the %d rovers, %d vehicles in "
        "all, a person for scale](%s)"
        % (
            n_of(n_cell, "rollback"),
            n_of(n_rigs, "rig"),
            r["fleet"],
            n_all,
            pics["system"]["path"],
        ),
        "",
        "**The rovers: %d trucks for %d rovers** (run 429's way %s, adopted): each a %s towing a %s, the "
        "rovers %.0f mm apart in file (%.0f mm after both rovers' worst stops, C16 asks 50) and %.0f mm from "
        "each deck side. A rover is %.2f x %.2f x %.2f m (masts down, %.3f m over its wheels) and **%s kg** "
        "with everything the envelope counts (`interfaces/rover_envelope.json`, `mass_counted`; four lashing "
        "eyes of %s lb WLL included, %.1f kg). A person standing on the ground hooks a chain to each eye, "
        "%.2f m up and %.2f m in from the deck's side. Loading takes about %d minutes a rig for %d people "
        "(ours, not timed): %.1f person-hours to load the fleet, %.2f h for one crew, and the same to unload."
        % (
            n_rigs,
            r["fleet"],
            rv["way"],
            t0["truck"],
            t0["trailer"],
            1000 * t0["space_m"],
            1000 * t0["margins"]["gap along"]["figure"] if "gap along" in t0["margins"] else 0,
            1000 * t0["side_m"],
            rover["length_m"],
            rover["width_m"],
            rover["height_m"],
            t0["over_length_m"],
            "{:,.1f}".format(rover["mass_kg"]),
            "{:,}".format(int(round(td["wll_n"] / 4.4482216))),
            td["added_mass_kg"],
            t0["eye_up_m"],
            t0["eye_in_m"],
            ld["minutes_a_rig"],
            ld["people_a_rig"],
            ld["person_hours"],
            ld["elapsed_h_one_crew"],
        ),
        "",
        "Its three tightest margins, each as a share of its limit: %s. The pickup's payload keeps %s."
        % (tight, rig_margin(pay)),
        "",
        "The cell as it travels, every arm at its stow pose: **%s kg** in transit (the scorecard) on **%s, one "
        "platform a tandem low-deck (LCG) rollback** (run 413; the owner, 2026-12-09). %s. Winching each up the "
        "%.0f deg deck on its steel runners (static friction %.1f) pulls %s against a %s lb winch (%s lb with "
        "polyethylene shoes; %s lb planetary option)."
        % (
            "{:,.1f}".format(cell["mass_kg"]),
            n_of(n_cell, "rollback"),
            cell_t,
            w0["angle_deg"],
            w0["mu"],
            winch_t,
            "{:,}".format(int(w0["winch_lb"])),
            " / ".join(
                "{:,}".format(int(round(t["winch"]["pull_poly_lb"]))) for t in cell["trucks"]
            ),
            "{:,}".format(int(w0["winch_option_lb"])),
        ),
        "",
        "Every vehicle is inside its limits%s. The pictures of the cell stowed and working and of the rovers' "
        "rigs alone are in `docs/transport/`, drawn from dimensions with their sources "
        "(`docs/transport/vehicles.json`) and remade with this section's record by `%s`; "
        "`python3 -I tools/video/transport.py --check` fails when any is over a limit."
        % ("" if legal else " **except where marked**", r["command"]),
        "",
    ]


PLACEMENT_RECORD = "field_placement/recording.json"
PLACEMENT_KEYS = (
    "recording",
    "recorded_at",
    "task",
    "command",
    "bay",
    "tyre_kn_per_m",
    "seconds_without_entry",
    "entry_seconds",
    "seconds_with_entry",
)


def placement_lines(root):
    """The README's field-placement section from field_placement/recording.json (task 189)."""
    r = load_json(os.path.join(root, PLACEMENT_RECORD))
    missing = [k for k in PLACEMENT_KEYS if k not in r]
    if missing:
        raise Error("%s lacks %s" % (PLACEMENT_RECORD, ", ".join(missing)))
    if not os.path.exists(os.path.join(root, r["recording"])):
        raise Error("%s: its recording %s does not exist" % (PLACEMENT_RECORD, r["recording"]))
    without, entry, with_entry = (
        float(r[k]) for k in ("seconds_without_entry", "entry_seconds", "seconds_with_entry")
    )
    commit = "[`%s`](%s%s)" % (r["recorded_at"], REPO_URL, r["recorded_at"])
    alt = (
        "The rover places a finished bay: the baseline at %s, %.3f s from the hand-over to the "
        "release, %.3f s with the entry" % (r["recorded_at"], without, with_entry)
    )
    return [
        "### Field placement: the rover places a finished bay",
        "",
        "![%s](%s)" % (alt, r["recording"]),
        "",
        "| Seconds a bay, with the entry | Hand-over to release | Entry (parallel park) | Bay | Tyres |",
        "|---|---|---|---|---|",
        "| **%.3f s** | %.3f s (simulated) | %.3f s (replayed, derived) | %s | %g kN/m |"
        % (with_entry, without, entry, r["bay"], float(r["tyre_kn_per_m"])),
        "",
        "The baseline placement (`placement_sweep --baseline`) at %s, simulated in MuJoCo from the "
        "hand-over to the release and drawn from its bodies' poses; the entry before it is replayed, "
        "not simulated. Played at real time; the inset frames the joint. Recorded by task %s with "
        "`%s`, which re-records the GIF and this record after a new baseline."
        % (commit, r["task"], r["command"]),
        "",
        "[Field placement](field_placement/README.md)",
        "",
    ]


def chosen_cell(reg):
    """The rover cell's version the README leads with: the chosen one, else the newest candidate."""
    for d in reg.directions:
        best, _ = best_version(reg, d)
        if best is None:
            cands = [v for v in reg.of_direction(d) if v["status"] == "candidate"]
            best = cands[-1] if cands else None
        if best is not None:
            return best
    return None


def summary_lines(reg, root):
    """The README's opening table: where each part's measure is now, from the same records as its section."""
    rows = []
    v = chosen_cell(reg)
    if v is not None:
        ms = mix_of(reg, v)
        if ms:
            rows.append(
                [
                    "The rover cell",
                    "Seconds a module over the owner's mix, planned (lower is better)",
                    "**%.2f s**" % ms["s_per_module"],
                    "%s, `%s`" % (v["id"], layout_of(v)),
                ]
            )
        else:
            rows.append(
                [
                    "The rover cell",
                    "Cycle time (lower is better)",
                    "**%s**" % cycle_cell(reg, v),
                    "%s, `%s`" % (v["id"], layout_of(v)),
                ]
            )
    p = load_json(os.path.join(root, PLACEMENT_RECORD))
    rows.append(
        [
            "Field placement",
            "Seconds to place a bay, with the entry; simulated (lower is better)",
            "**%.3f s**" % float(p["seconds_with_entry"]),
            "baseline at `%s`" % p["recorded_at"],
        ]
    )
    r = load_json(os.path.join(root, SITE_RECORD))
    rows.append(
        [
            "The site",
            "Modules a day by one working system at %s; simulated (higher is better)"
            % (r["site"].split(",")[0]),
            "**%s**" % site_whole(r),
            "site model at `%s`" % r["commit"],
        ]
    )
    t = load_json(os.path.join(root, TRANSPORT_RECORD))
    rows.append(
        [
            "On the road",
            "Trucks that carry one working system, no crane",
            "**%d**" % t["system_trucks"],
            "%s at `%s`" % (t["version"], t["commit"]),
        ]
    )
    return (
        ["## Results", ""]
        + table(["Part", "Measure", "Now", "Of"], rows)
        + [
            "",
            "How the design improves by itself, each chosen version with the inference dollars it took, dead ends "
            "and changes of the measure included: [the figure and its table](site/improvement/README.md), planned "
            "and simulated figures written by `python3 site/improvement/improvement.py` from the tree and org's "
            "ledger export.",
            "",
            "**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task "
            "graphs, runs and spend, public and read only. **Landing page** for solar builders and funders: written "
            "from this tree by `python3 tools/landing/build.py --out DIR` and published on every push to `main` "
            "([`tools/landing/`](tools/landing/README.md)).",
            "",
        ]
    )


def run_lines(reg):
    """The README's commands, on the chosen layout."""
    v = chosen_cell(reg)
    name = layout_of(v) if v is not None else "rover_cell_v4"
    cmds = [
        ("bazel run //layout:check_layout -- %s" % name, "every check on a layout"),
        ("bazel run //layout:plan_layout -- %s --summary" % name, "plan three bays back to back"),
        ("bazel run //layout:score_layout -- %s" % name, "the scorecard"),
        (
            "bazel run //layout:viewer_layout -- %s --play" % name,
            "watch the plan (needs a display)",
        ),
        ("bazel test //...", "build and test everything"),
        ("tools/check.sh", "everything a change must pass before it lands"),
    ]
    w = max(len(c) for c, _ in cmds) + 2
    return (
        ["## Run it", "", "On the chosen layout, `%s`:" % name, "", "```"]
        + [c.ljust(w) + "# " + what for c, what in cmds]
        + ["```", ""]
    )


def readme_text(reg):
    """The README between its BEGIN and END lines: the summary, then each part in the order the work
    goes (the cell builds a bay, a rover places it, the site, the system on the road), then the commands."""
    path = os.path.join(reg.root, "README.md")
    text = read_text(path)
    lines = text.split("\n")
    try:
        b = lines.index(BEGIN)
        e = lines.index(END, b + 1)
    except ValueError:
        raise Error("README.md lacks the lines\n%s\n%s" % (BEGIN, END))
    new = (
        lines[: b + 1]
        + [""]
        + summary_lines(reg, reg.root)
        + results_block(reg).split("\n")
        + placement_lines(reg.root)
        + site_lines(reg.root)
        + transport_lines(reg.root)
        + run_lines(reg)
        + lines[e:]
    )
    return "\n".join(new)


def page_path(d):
    """A direction's page, in its program's directory (rover-cell: rover_cell/)."""
    return "%s/progress.md" % d["id"].replace("-", "_")


def chart_path(d):
    return "%s/cycle.svg" % d["id"].replace("-", "_")


def everything(reg):
    files = {}
    for d in reg.directions:
        files[page_path(d)] = direction_page(reg, d)
        svg = chart_svg(reg, d)
        if svg is not None:
            files[chart_path(d)] = svg
    files["README.md"] = readme_text(reg)
    return files


# ---------------------------------------------------------------- add


def git_date(root, commit):
    if commit == "this":
        return datetime.date.today().isoformat()
    try:
        return subprocess.run(
            ["git", "-C", root, "log", "-1", "--format=%ad", "--date=short", commit],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise Error("cannot read the date of commit %s" % commit)


def do_rehash(args, root):
    v = next(
        (
            v
            for v in load_json(os.path.join(root, "rover_cell", "versions.json"))["versions"]
            if v["id"] == args.id
        ),
        None,
    )
    if v is None:
        raise Error("no version %s" % args.id)
    path = os.path.join(
        root, "rover_cell", "versions", layout_of(v) + ".json"
    )  # Its source (task 452).
    v = load_json(path)
    keys = [key for key in ("layout", "plan") if v.get(key)]
    if not keys:
        raise Error("%s records no layout or plan file" % args.id)
    entry = {"date": git_date(root, args.commit), "commit": args.commit, "why": args.why}
    changed = False
    for key in keys:
        now = sha256_of(os.path.join(root, v[key]["path"]))
        if now is None:
            raise Error("%s of %s does not exist" % (v[key]["path"], args.id))
        entry[key + "_sha256_was"] = v[key]["sha256"]
        changed = changed or now != v[key]["sha256"]
        v[key]["sha256"] = now
    if not changed:
        raise Error("the files of %s have the sha256 it records; nothing to rehash" % args.id)
    v.setdefault("rehashed", []).append(entry)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(v, indent=2, ensure_ascii=False) + "\n")
    print(
        "rehashed %s in %s (rover_cell/versions.json follows on main)"
        % (args.id, os.path.relpath(path, root))
    )


# ---------------------------------------------------------------- main


def main(argv):
    p = argparse.ArgumentParser(description="pages from the version registry", add_help=True)
    p.add_argument("command", nargs="?", help="write, check, caption or rehash")
    p.add_argument("id", nargs="?", help="version id (caption, rehash)")
    p.add_argument("--check", action="store_true")
    p.add_argument("--root", default=repo_root())
    p.add_argument("--why")
    p.add_argument("--commit", default="this")
    args = p.parse_args(argv)
    cmd = "check" if args.check and not args.command else args.command
    root = os.path.abspath(args.root)
    global RULES_NOW
    RULES_NOW = gate_rules.rules(root)
    try:
        if cmd in ("add", "add-m8"):
            raise Error(
                "%s moved (task 452): tools/evolution/add.sh registers a candidate "
                "(registry.py add); tools/evolution/promote.sh makes a landed one chosen" % cmd
            )
        if cmd == "rehash":
            if not args.id or not args.why:
                raise Error("rehash needs a version id and --why")
            do_rehash(args, root)
            return 0
        reg = Registry(root)
        if cmd == "caption":
            v = next((v for v in reg.versions if v["id"] == args.id), None)
            if v is None:
                raise Error("no version %s" % args.id)
            print("\n".join(caption_lines(reg, v)))
            return 0
        if cmd == "write":
            for rel, text in sorted(everything(reg).items()):
                full = os.path.join(root, rel)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            print("pages: written")
            return 0
        if cmd == "check":
            bad = []
            for rel, text in sorted(everything(reg).items()):
                full = os.path.join(root, rel)
                if not os.path.exists(full) or read_text(full) != text:
                    bad.append(rel)
            if bad:
                for rel in bad:
                    print("pages: differs or missing: " + rel)
                return 1
            print("pages: up to date")
            return 0
        p.print_usage(sys.stderr)
        return 2
    except Error as e:
        print("pages: " + str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
