#!/usr/bin/env python3
"""Ways to set line K's four rivets a module, by mass in transit and seconds a module (task 350).

  python3 -I docs/rover-cell-rivet-feed/rivet_feed.py            # print every table
  python3 -I docs/rover-cell-rivet-feed/rivet_feed.py --check    # every table line must be in README.md
  python3 -I docs/rover-cell-rivet-feed/rivet_feed.py --extract  # rewrite kr10_rivet_segments.json from
                                                                 # run 332's plans (git, 7770a96)

Mass: each option's items for four guns, published or ours, against K's rivet rows in
rover_cell/mass/rows.csv (main). Time: an upper bound on the change in s a module, from the
rivet arms' committed timelines: line K's plans on main (rover_cell/plans/rover_cell_line_k{,_m8}.json,
KR 20 rivet arms) and run 332's KR 10 plans (segments kept in kr10_rivet_segments.json).
"""

import csv
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROWS = os.path.join(ROOT, "rover_cell", "mass", "rows.csv")
README = os.path.join(HERE, "README.md")
KR10_SEGMENTS = os.path.join(HERE, "kr10_rivet_segments.json")
KR10_REV = "7770a96"  # branch org/332-find-a-lighter-rivet-arm
KR10_PLANS = (
    "docs/rover-cell-rivet-arm/plans/rover_cell_line_k_kr10.json",
    "docs/rover-cell-rivet-arm/plans/rover_cell_line_k_kr10_m8.json",
)
K_PLANS = ("rover_cell/plans/rover_cell_line_k.json", "rover_cell/plans/rover_cell_line_k_m8.json")

GATE_S = 18.0
MIX_S = {"K (KR 20, main)": 15.58, "K with KR 10 (332)": 15.97}
DEAD_END_KG, DEAD_END_S = 300.0, 1.0  # the task's bar: an option must save >= 300 kg at <= +1.0 s

# Sources (URLs; read 2026-12-09).
S = {
    "gav": "https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf",
    "abp": "https://www.howmet.com/wp-content/uploads/sites/3/2023/05/Auto-Bulb_Brochure.pdf",
    "bv4500": "https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf",
    "bv4500b": "https://cdn.shopify.com/s/files/1/0301/4426/6378/files/Cordless_Huck_Gun_HG-BV4500-2022.pdf",
    "honsel": "https://www.honsel.de/en/products/processing/battery-riveters/rivdom-ebz-2-fero/",
    "pbgold": "https://www.gripwell.com.sg/PowerBird-Pro",
    "pbpro": "https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf",
    "hfs": "https://www.hfsindustrial.com/pub/media/resources/images/image/2/0/20230505_hfs_europe_tooling_catalog.pdf",
    "918": "https://manualshive.com/en/manual/arconic/918-series/2964816?page=5",
    "san": "https://san.titgemeyer.com/fileadmin/titgemeyer/downloads/automation/kataloge/en/10204EN1121_1_The_SAN_system.pdf",
    "rna": "https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf",
    "ga": "https://atlascopco.com/content/dam/atlas-copco/local-countries/japan/documents/ct-brochures/GA%205-110_%E7%B5%A6%E6%B2%B9%E5%BC%8F%E3%82%B3%E3%83%B3%E3%83%97%E3%83%AC%E3%83%83%E3%82%B5%E7%B7%8F%E5%90%88%E3%82%AB%E3%82%BF%E3%83%AD%E3%82%B0_2024.pdf",
    "rows": "rover_cell/mass/rows.csv (main)",
}

# K's rivet system rows (rows.csv, layout rover_cell_line_k).
K_RIVET_ITEMS = re.compile(
    r"GAV HF supply unit|rivet gun GAV HF|rivet feed and hydraulic hose|"
    r"air compressor|air receiver|compressed air filters"
)

# ---- one presenter: a small bowl feeder that holds one rivet upright for the nose to push onto
PRESENTER = [
    ("RNA SRC-B 200-2 bowl drive unit", 11.0, "published", "rna"),
    ("RNA bowl 330 mm for the SRC-B 200", 2.6, "published", "rna"),
    ("linear feeder and rail to the nest", 5.0, "ours", None),
    ("feeder controller", 2.0, "ours", None),
    ("escapement and pick nest (rivet upright, mandrel up)", 2.0, "ours", None),
    ("bracket to the skid", 8.0, "ours", None),
]
PRESENTER_KG = sum(i[1] for i in PRESENTER)

# ---- air, for the options that keep it (as task 345 sized it)
RIVETS_PER_MIN = 4 * 60.0 / 15.58  # four rivets a module at K's 15.58 s (all four guns)
GAV_SUCTION_NL_MIN = 340.0  # a unit, GAV brochure p. 17
GAV_NL_RIVET = 30.0
SET_S = 3.0  # K's work segment a rivet (ours, library)
SAN_NL_RIVET = (
    150.0 + 30.0 + 21.0
)  # SAN2VB blast "to 150 l", SAN2RH exhaust 30, SANRHP 21 (SAN catalogue)
# Atlas Copco GA VSD+ at 0.7 MPa (catalogue 2024, 400 V masses): (model, kg, max m3/min)
GA = [
    ("GA 7 VSD+ FF", 268.0, 1.30),
    ("GA 11 VSD+ FF", 271.0, 1.95),
    ("GA 15 VSD+ FF", 279.0, 2.51),
    ("GA 18 VSD+ FF", 480.0, 3.75),
    ("GA 22 VSD+ FF", 485.0, 4.51),
]


def smallest_ga(m3_min):
    for name, kg, cap in GA:
        if cap >= m3_min:
            return name, kg, cap
    raise ValueError(m3_min)


def air_items(m3_min):
    name, kg, cap = smallest_ga(m3_min)
    return [
        (
            "air compressor %s (%.2f of %.2f m3/min)" % (name, m3_min, cap),
            1,
            kg,
            "platform",
            "published",
            "ga",
        ),
        ("air receiver 200 l (K's row)", 1, 54.0, "platform", "published", "rows"),
        ("filters, regulator, drops (K's row)", 1, 10.0, "platform", "ours", "rows"),
    ]


def gav_air_m3(duty):
    return (4 * GAV_SUCTION_NL_MIN * duty + RIVETS_PER_MIN * GAV_NL_RIVET) / 1000.0


def options():
    """Each option: dict(key, name, feed, range, set_s, pick, items[(what, qty, kg, where, basis, src)])."""
    o = []
    o.append(
        dict(
            key="K",
            name="K today: 4 Gesipa GAV HF, fed, with air",
            rng="GAV HF 4.8-8.0 mm all materials (published)",
            feed="blown through the hose package from its supply unit",
            set_s="3.0 start to start (ours; 2 s theoretical, gav)",
            pick="fed",
            items=None,
        )
    )
    duty_set = SET_S * (RIVETS_PER_MIN / 4) / 60.0
    m3 = gav_air_m3(duty_set)
    o.append(
        dict(
            key="K-air",
            name="K with suction only while setting (R4, not published)",
            rng="as K",
            feed="as K",
            set_s="as K",
            pick="fed",
            items=[
                ("Gesipa GAV HF supply unit", 4, 270.0, "platform", "published", "gav"),
                ("rivet gun GAV HF + mount", 4, 8.0, "arm", "ours", "rows"),
                ("feed and hydraulic hose package", 4, 12.0, "platform", "ours", "rows"),
            ]
            + air_items(m3),
        )
    )
    m3 = SAN_NL_RIVET * RIVETS_PER_MIN / 1000.0
    o.append(
        dict(
            key="SAN",
            name="Titgemeyer SAN, fed: SAN2RH head, SAN2VB feeder each gun, with air",
            rng="6.4 mm stainless, structural class (Magna-Bulb etc.; published class)",
            feed="blown from a vibration unit (SAN2VB) through a hose",
            set_s="not published: 3.0 (ours, as K)",
            pick="fed",
            items=[
                ("SAN2RH riveting head", 4, 5.6, "arm", "published", "san"),
                ("head bracket", 4, 1.0, "arm", "ours", None),
                ("SAN2VB vibration unit (rivet supply)", 4, 105.0, "platform", "published", "san"),
                ("SAN2RC charging unit", 4, 7.5, "platform", "published", "san"),
                ("SANRHP pneumatic-hydraulic amplifier", 4, 7.5, "platform", "published", "san"),
                ("SANK2 control unit (no mass published)", 4, 1.0, "platform", "ours", None),
                ("feed and hydraulic hose package", 4, 12.0, "platform", "ours", None),
            ]
            + air_items(m3),
        )
    )
    o.append(
        dict(
            key="HYD",
            name="Huck 2480 hydraulic tool, loose rivet picked, 918-5 powerrig a platform",
            rng="Auto-Bulb 1/4 in (ABP, steel and 400 stainless): 2480 with nose 99-3305 (published, abp)",
            feed="robot pushes the nose onto a rivet in a presenter",
            set_s="3.0 (ours, as K)",
            pick="single",
            items=[
                ("Huck 2480 hydraulic tool, 2.2 lb", 4, 1.0, "arm", "published", "abp"),
                ("nose assembly 99-3305 (no mass published)", 4, 0.5, "arm", "ours", None),
                ("tool mount and compliance", 4, 1.0, "arm", "ours", None),
                (
                    "Huck 918-5 powerrig, 3 tool circuits, 724 lb operational",
                    2,
                    328.0,
                    "platform",
                    "published",
                    "918",
                ),
                ("hydraulic hose pair 3.6 m", 4, 4.0, "platform", "ours", "hfs"),
                ("rivet presenter (below)", 4, PRESENTER_KG, "platform", "ours", "rna"),
            ],
        )
    )
    batt = [
        ("spare 18 V 5 Ah battery, one a tool", None, 0.7, "platform", "ours", None),
        ("charger, one a platform", 2, 0.6, "platform", "ours", "pbpro"),
        ("trigger interface to the robot controller", 4, 0.5, "platform", "ours", None),
        ("rivet presenter (below)", 4, PRESENTER_KG, "platform", "ours", "rna"),
    ]

    def batt_items(tools):
        return [(w, (tools if q is None else q), kg, wh, b, s) for (w, q, kg, wh, b, s) in batt]

    o.append(
        dict(
            key="BAT1",
            name="Huck BV4500-118 battery tool, one an arm, loose rivet picked",
            rng="Auto-Bulb 1/4 in (ABP, steel and 400 stainless): BV4500-118 with nose 99-3305 (published, abp)",
            feed="robot pushes the nose onto a rivet in a presenter",
            set_s="3.0 (ours, as K)",
            pick="single",
            items=[
                ("Huck BV4500-118 with 5 Ah battery", 4, 2.5, "arm", "published", "bv4500"),
                ("nose assembly 99-3305 (no mass published)", 4, 0.5, "arm", "ours", None),
                ("tool mount and compliance", 4, 1.0, "arm", "ours", None),
            ]
            + batt_items(4),
        )
    )
    o.append(
        dict(
            key="BAT2",
            name="Two Huck BV4500-118 on each arm, loose rivets picked in idle time",
            rng="as BAT1 (published, abp)",
            feed="both noses loaded at a presenter while the arm waits",
            set_s="3.0 (ours, as K)",
            pick="double",
            items=[
                ("Huck BV4500-118 with 5 Ah battery", 8, 2.5, "arm", "published", "bv4500"),
                ("nose assembly 99-3305 (no mass published)", 8, 0.5, "arm", "ours", None),
                ("twin-tool mount and compliance", 4, 1.5, "arm", "ours", None),
            ]
            + batt_items(8),
        )
    )
    o.append(
        dict(
            key="BAT2-H",
            name="Two Honsel RIVDOM eBZ 2 FERO on each arm, loose rivets picked in idle time",
            rng="stainless A2 to 6.4 mm, high-strength bulbing class (FERO-BULB 'or comparable'; published class)",
            feed="both noses loaded at a presenter while the arm waits",
            set_s="3.0 (ours, as K)",
            pick="double",
            items=[
                (
                    "Honsel RIVDOM eBZ 2 FERO with battery, 20 kN",
                    8,
                    2.0,
                    "arm",
                    "published",
                    "honsel",
                ),
                ("nosepiece (in the 2.0 kg)", 8, 0.0, "arm", "published", "honsel"),
                ("twin-tool mount and compliance", 4, 1.5, "arm", "ours", None),
            ]
            + batt_items(8),
        )
    )
    o.append(
        dict(
            key="BAT2-S",
            name="BAT2 with one presenter a platform shared by its two arms",
            rng="as BAT1 (published, abp)",
            feed="as BAT2; presenter between the two arms of a platform (reach not checked)",
            set_s="3.0 (ours, as K)",
            pick="double",
            items=[
                ("Huck BV4500-118 with 5 Ah battery", 8, 2.5, "arm", "published", "bv4500"),
                ("nose assembly 99-3305 (no mass published)", 8, 0.5, "arm", "ours", None),
                ("twin-tool mount and compliance", 4, 1.5, "arm", "ours", None),
            ]
            + [
                (w, q, kg, wh, b, s)
                for (w, q, kg, wh, b, s) in batt_items(8)
                if "presenter" not in w
            ]
            + [
                (
                    "rivet presenter (below), one a platform",
                    2,
                    PRESENTER_KG,
                    "platform",
                    "ours",
                    "rna",
                )
            ],
        )
    )
    return o


def k_rows():
    items = []
    with open(ROWS, newline="") as f:
        for r in csv.DictReader(f):
            if "rover_cell_line_k" in r["layouts"].split() and K_RIVET_ITEMS.search(r["item"]):
                items.append(
                    (r["item"], int(r["qty"]), float(r["unit_kg"]), r["platform"], r["category"])
                )
    return items


# ---------------------------------------------------------------- time
# Ours: the moves a pick adds, at the KR 10's or KR 20's speeds, presenter beside the arm's wait pose.
M_P = 1.0  # s, wait or hole pose <-> presenter
T_PICK = 1.0  # s, approach 0.3 + push the nose onto the mandrel 0.4 + retreat 0.3
# Swapping tools on a twin head: A6 through 180 deg by the checker's move law (1.5 x dq/speed + 0.3 s).
TWIN_LZ_M = 0.130  # ours: two tools either side of the flange axis, noses ~0.28 m out
KR10_8KG_LZ_AXIS_M = 0.155  # KR 10 R1100-2 payload diagram, 8 kg curve on the axis (run 332)
A6_DEG_S = {"KR 20": 410.0, "KR 10": 433.0}


def a6_swap_s(arm):
    return 1.5 * 180.0 / A6_DEG_S[arm] + 0.3


def segments_from_plan(plan):
    out = {}
    for a in plan["arms"]:
        if a["name"].startswith("rivet_arm"):
            out[a["name"]] = [
                [s["kind"], round(s["t0"], 6), round(s["t1"], 6), s.get("to", "")]
                for s in a["segments"]
            ]
    return {"bays": len([e for e in plan["events"] if e["kind"] == "tube_in"]), "arms": out}


def load_k():
    res = []
    for p in K_PLANS:
        with open(os.path.join(ROOT, p)) as f:
            res.append(segments_from_plan(json.load(f)))
    return res


def load_kr10():
    with open(KR10_SEGMENTS) as f:
        return json.load(f)["plans"]


def extract():
    plans = []
    for p in KR10_PLANS:
        txt = subprocess.run(
            ["git", "-C", ROOT, "show", "%s:%s" % (KR10_REV, p)],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        plans.append(segments_from_plan(json.loads(txt)))
    with open(KR10_SEGMENTS, "w") as f:
        json.dump(
            {
                "source": "rivet arms' segments of %s at %s (run 332)"
                % (", ".join(KR10_PLANS), KR10_REV),
                "plans": plans,
            },
            f,
            separators=(",", ":"),
        )
        f.write("\n")


def sets(segs):
    """Each rivet set of one arm: (start, end, idle before it if a first set else None, move s, wait s)."""
    out = []
    last_end = None
    gap = []
    for kind, t0, t1, to in segs:
        if kind == "work":
            moves = sum(b - a for k, a, b, _ in gap if k == "move")
            waits = sum(b - a for k, a, b, _ in gap if k == "wait")
            returned = any(k == "move" and t == "wait" for k, a, b, t in gap)
            first = last_end is None or returned
            out.append(
                dict(
                    t0=t0,
                    t1=t1,
                    first=first,
                    idle=waits if first else None,
                    move=moves,
                    wait=0.0 if first else waits,
                )
            )
            last_end = t1
            gap = []
        else:
            gap.append((kind, t0, t1, to))
    return out


def stops_with_finish(arms):
    """Finish sets (a set right after a tack) clustered into stops: start times within 8 s."""
    starts = sorted(s["t0"] for segs in arms.values() for s in sets(segs) if not s["first"])
    groups = []
    for t in starts:
        if groups and t - groups[-1][-1] < 8.0:
            groups[-1].append(t)
        else:
            groups.append([t])
    return groups


def bound(plans, arm, pick):
    """Upper bound on +s a module over the mix (3 bays of 9, 3 of 8) for one pick scheme."""
    rows = {}
    per_bay = []
    for plan in plans:
        arms = plan["arms"]
        allsets = [s for segs in arms.values() for s in sets(segs)]
        tf_moves = [s["move"] for s in allsets if not s["first"]]
        idles = [s["idle"] for s in allsets if s["first"]]
        n_stops = len(stops_with_finish(arms))
        if pick == "fed":
            need_idle, extra = 0.0, 0.0
        elif pick == "single":
            need_idle = 2 * M_P + T_PICK
            extra = max(
                0.0, (2 * M_P + T_PICK) - min(tf_moves)
            )  # detour against the shortest planned move
        elif pick == "double":
            need_idle = 2 * M_P + 2 * T_PICK + a6_swap_s(arm)
            extra = max(0.0, a6_swap_s(arm) - min(tf_moves))
        short = sum(
            max(0.0, need_idle - i) for i in idles[1:]
        )  # the first set of the plan waits for the tube
        add = n_stops * extra + short
        per_bay.append(add / plan["bays"])
        rows.setdefault("stops", []).append(n_stops / plan["bays"])
        rows.setdefault("min_idle", []).append(min(idles[1:]))
        rows.setdefault("need_idle", []).append(need_idle)
        rows.setdefault("extra", []).append(extra)
        rows.setdefault("tf_move", []).append(min(tf_moves))
    s_module = (3 * per_bay[0] + 3 * per_bay[1]) / 51.0
    rows["ds"] = s_module
    return rows


# ---------------------------------------------------------------- tables
def fmt_kg(x):
    return "{:,.1f}".format(x)


def tables():
    out = []
    k = k_rows()
    base = sum(q * kg for _, q, kg, _, _ in k)
    out.append("### K's rivet rows (rows.csv, main)")
    out.append("")
    out.append("| item | qty | kg each | kg |")
    out.append("|---|---|---|---|")
    for item, q, kg, plat, cat in k:
        out.append(
            "| %s (%s, %s) | %d | %s | %s |" % (item, plat, cat, q, fmt_kg(kg), fmt_kg(q * kg))
        )
    out.append("| **K's rivet system** | | | **%s** |" % fmt_kg(base))
    out.append("")
    out.append("### Presenter (one)")
    out.append("")
    out.append("| item | kg | basis |")
    out.append("|---|---|---|")
    for w, kg, b, s in PRESENTER:
        out.append("| %s | %s | %s%s |" % (w, fmt_kg(kg), b, (", " + s) if s else ""))
    out.append("| **one presenter** | **%s** | |" % fmt_kg(PRESENTER_KG))
    out.append("")
    t_k = load_k()
    t_10 = load_kr10()
    ranked = []
    for o in options():
        if o["items"] is None:
            total, tool = base, 8.0
        else:
            total = sum(q * kg for _, q, kg, _, _, _ in o["items"])
            per_arm = [q * kg for _, q, kg, wh, _, _ in o["items"] if wh == "arm"]
            tool = sum(per_arm) / 4.0
        b20 = bound(t_k, "KR 20", o["pick"])
        b10 = bound(t_10, "KR 10", o["pick"])
        ranked.append((base - total, o, total, tool, b20, b10))
    ranked.sort(key=lambda r: -r[0])
    out.append("### Options, ranked by kg saved on K (four guns)")
    out.append("")
    out.append(
        "| rank | option | kg in transit | kg saved on K | tool kg on arm | set s | feed | "
        "+s a module, KR 20 / KR 10 (bound) | KR 10 s a module | meets bar |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    summary = {}
    for i, (saved, o, total, tool, b20, b10) in enumerate(ranked, 1):
        mix10 = MIX_S["K with KR 10 (332)"] + b10["ds"]
        ok = saved >= DEAD_END_KG and b10["ds"] <= DEAD_END_S and b20["ds"] <= DEAD_END_S
        out.append(
            "| %d | %s (`%s`) | %s | %s | %s | %s | %s | +%.2f / +%.2f | %.2f | %s |"
            % (
                i,
                o["name"],
                o["key"],
                fmt_kg(total),
                fmt_kg(saved),
                fmt_kg(tool),
                o["set_s"],
                o["feed"],
                b20["ds"],
                b10["ds"],
                mix10,
                "yes" if ok else "no",
            )
        )
        summary[o["key"]] = dict(
            saved=saved, total=total, tool=tool, b20=b20, b10=b10, mix10=mix10, ok=ok
        )
    out.append("")
    out.append("### Items a option (qty x kg; arm = on the rivet arm, platform = on the deck)")
    out.append("")
    out.append("| option | item | qty | kg each | where | basis | source |")
    out.append("|---|---|---|---|---|---|---|")
    for o in options():
        for w, q, kg, wh, b, s in o["items"] or []:
            out.append(
                "| `%s` | %s | %d | %s | %s | %s | %s |"
                % (o["key"], w, q, fmt_kg(kg), wh, b, S[s] if s else "—")
            )
    out.append("")
    out.append("### Time bound inputs (from the committed timelines)")
    out.append("")
    out.append(
        "| plan | stops with a finish set, a bay (9 / 8) | least idle before a tack (9 / 8) | "
        "least tack-to-finish move (9 / 8) |"
    )
    out.append("|---|---|---|---|")
    for name, b in (
        ("K, KR 20 (main)", summary["BAT1"]["b20"]),
        ("K with KR 10 (332)", summary["BAT1"]["b10"]),
    ):
        out.append(
            "| %s | %.0f / %.0f | %.2f / %.2f s | %.2f / %.2f s |"
            % (
                name,
                b["stops"][0],
                b["stops"][1],
                b["min_idle"][0],
                b["min_idle"][1],
                b["tf_move"][0],
                b["tf_move"][1],
            )
        )
    out.append("")
    out.append("| input (ours) | value |")
    out.append("|---|---|")
    out.append("| move between the arm's pose and its presenter, each way | %.1f s |" % M_P)
    out.append("| pick: approach, push onto the mandrel, retreat | %.1f s |" % T_PICK)
    out.append(
        "| twin head's tool swap: A6 180 deg, 1.5 x 180/speed + 0.3 s | KR 10 %.2f s, KR 20 %.2f s |"
        % (a6_swap_s("KR 10"), a6_swap_s("KR 20"))
    )
    out.append("| set, every option | %.1f s |" % SET_S)
    out.append("")
    out.append("| pick scheme | idle needed before a tack | added a stop (finish) | ")
    out.append("|---|---|---|")
    for key in ("BAT1", "BAT2"):
        b = summary[key]["b10"]
        out.append("| %s (KR 10) | %.2f s | %.2f s |" % (key, b["need_idle"][0], b["extra"][0]))
    out.append("")
    # R4
    duty_set = SET_S * (RIVETS_PER_MIN / 4) / 60.0
    out.append("### Air for four GAV HF by suction duty (R4)")
    out.append("")
    out.append("| suction duty | air m3/min | smallest GA VSD+ FF | kg | change on K's 271 kg |")
    out.append("|---|---|---|---|---|")
    for duty in (1.0, duty_set):
        m3 = gav_air_m3(duty)
        name, kg, cap = smallest_ga(m3)
        out.append(
            "| %.3f | %.2f | %s (%.2f) | %s | %+.1f kg |"
            % (duty, m3, name, cap, fmt_kg(kg), kg - 271.0)
        )
    out.append("")
    # margins
    best = summary["BAT2"]
    out.append("### Margins of the recommendation (`BAT2`)")
    out.append("")
    out.append("| margin | value | limit |")
    out.append("|---|---|---|")
    out.append(
        "| twin head on a KR 10 (R5): mass, and its centre on the flange axis | %s kg at Lz %.3f m (ours) | "
        "8 kg curve: 8.0 kg, %.3f m on the axis (332's reading) |"
        % (fmt_kg(best["tool"]), TWIN_LZ_M, KR10_8KG_LZ_AXIS_M)
    )
    out.append(
        "| seconds a module, KR 10 | %.2f s | gate %.1f s (%.2f s spare) |"
        % (best["mix10"], GATE_S, GATE_S - best["mix10"])
    )
    stops_per_module = 3 * (best["b10"]["stops"][0] + best["b10"]["stops"][1]) / 51.0
    out.append(
        "| set time each rivet may grow before +1.0 s a module (tack and finish on the chain, "
        "%.3f stops a module) | +%.2f s | 3.0 s assumed |"
        % (stops_per_module, DEAD_END_S / (2 * stops_per_module))
    )
    out.append(
        "| each +0.1 s on the set, upper bound | +%.2f s a module | — |" % (0.2 * stops_per_module)
    )
    out.append(
        "| idle before a tack against two picks, KR 10 | %.2f s | %.2f s needed |"
        % (min(best["b10"]["min_idle"]), best["b10"]["need_idle"][0])
    )
    out.append("| kg saved against the 300 kg bar | %s kg | 300 kg |" % fmt_kg(best["saved"]))
    return out, summary


def main(argv):
    if "--extract" in argv:
        extract()
        return 0
    out, _ = tables()
    if "--check" in argv:
        with open(README) as f:
            text = f.read()
        missing = [l for l in out if l.strip() and l not in text]
        for l in missing:
            print("MISSING:", l)
        n = len([l for l in out if l.strip()])
        print("%d of %d table lines in README.md" % (n - len(missing), n))
        # every kg and second total quoted in the prose above the tables must be one the tables print
        prose = text.split("## Tables")[0]
        gen = "\n".join(out)
        quoted = re.findall(r"([+−-]?\d[\d,]*\.\d+) ?(kg|s\b|m³/min)", prose)
        bad = [q for q, _ in quoted if q.replace("−", "-").lstrip("+-") not in gen]
        for q in bad:
            print("PROSE FIGURE NOT IN TABLES:", q)
        print(
            "%d of %d kg / s figures in the prose found in the tables"
            % (len(quoted) - len(bad), len(quoted))
        )
        return 1 if missing or bad else 0
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
