"""The transport record (docs/transport/transport.json) against the tree (task 338).

Its counts, loads, gross masses and margins equal what tools/video/transport.py computes from the
chosen version's scorecard, interfaces/rover_envelope.json, site/reference_site.json and
docs/transport/vehicles.json (the stowed height is the record's, from the checker's transport rows
when the pictures were made); every value of the data is published, derived or ours, and each
published or derived one names a source with a URL and the date it was read; every picture exists,
is the record's size and at most 600 kB.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "video"))
import transport  # noqa: E402

failures = []


def check(ok, what):
    if not ok:
        failures.append(what)


rec = transport.load(transport.RECORD, ROOT)
fig = transport.figures(ROOT, rec["cell"]["stowed_top_m"])
for key, value in fig.items():
    check(
        rec.get(key) == value,
        "record %s is %s; the tree gives %s"
        % (key, json.dumps(rec.get(key))[:300], json.dumps(value)[:300]),
    )

_, _, card = transport.chosen(ROOT)
cell_kg = sum(t["load_kg"] for t in rec["cell"]["trucks"])
check(
    abs(cell_kg - transport.card_measure(card, "mass_in_transit_kg")) < 0.15,
    "the cell's trucks carry %.1f kg, the scorecard's mass in transit is %.1f"
    % (cell_kg, transport.card_measure(card, "mass_in_transit_kg")),
)
check(
    sum(t["rovers"] for t in rec["rovers"]["trucks"]) == rec["fleet"],
    "not every rover is on a truck",
)
check(rec["system_trucks"] == rec["cell"]["count"] + rec["rovers"]["count"], "system trucks")
for top in rec["cell"]["stowed_top_m"].values():
    check(0.37 < top <= 2.896, "a stowed top of %s m is outside the platform's envelope" % top)

data = transport.load(transport.DATA, ROOT)
sources = data["sources"]

# Task 422: each platform on its own tandem LCG rollback (run 413), and the chosen version's every
# platform inside its mass gate, drive tandem, height and width: a chosen line that would not travel
# legally fails here.
trucks = rec["cell"]["trucks"]
check(
    [t["skids"] for t in trucks] == [["a"], ["b"]],
    "not one platform a truck: %s" % [t["skids"] for t in trucks],
)
for t in trucks:
    check(
        set(t["margins"]) == {"mass", "drive tandem", "height", "width"},
        "%s: margins %s" % (t["skids"], list(t["margins"])),
    )
    check(
        t["legal"],
        "platform %s does not travel legally on its rollback: %s"
        % (t["skids"][0], json.dumps(t["margins"])),
    )
    check(t["deck_height_m"] == round(47.25 * 0.0254, 5), "the LCG deck is not 47.25 in")
for s, c in rec["cell"]["centre_of_mass"].items():
    check(
        abs(c["kg"] - rec["cell"]["loads_kg"][s]) < 0.15,
        "platform %s: the rows placed along the skid weigh %.1f kg, "
        "the scorecard %.1f" % (s, c["kg"], rec["cell"]["loads_kg"][s]),
    )

# The gate at its edges (AC3): 10,700 kg passes and 10,701 fails; a stowed top 1 mm over 13 ft 6 in on
# the LCG deck fails; the drive tandem at run 413's 33,807 lb for 10,700 kg mid-skid, and over 34,000 lb
# with the centre of mass a metre off the middle.
deck = 47.25 * 0.0254
top_ok = rec["cell"]["stowed_top_m"]["a"]
at = transport.platform_truck(data, "a", 10700.0, 0.0, top_ok)
check(at["legal"], "10,700 kg mid-skid fails: %s" % json.dumps(at["margins"]))
check(
    abs(at["tandem_lb"] - 33807) < 1,
    "drive tandem at 10,700 kg mid-skid %.1f lb, run 413 33,807" % at["tandem_lb"],
)
over = transport.platform_truck(data, "a", 10701.0, 0.0, top_ok)
check(not over["legal"] and over["margins"]["mass"]["margin"] < 0, "10,701 kg passes the gate")
tall = transport.platform_truck(data, "a", 5000.0, 0.0, 4.1148 - deck + 0.001)
check(
    not tall["legal"]
    and tall["tightest"] == "height"
    and abs(tall["margins"]["height"]["margin"] + 0.001) < 1e-6,
    "a stowed top 1 mm over 4.1148 m passes: %s" % json.dumps(tall["margins"]["height"]),
)
level = transport.platform_truck(data, "a", 5000.0, 0.0, 4.1148 - deck)
check(level["legal"], "a stowed top at 4.1148 m fails")
for com in (1.0, -1.0):
    aft = transport.platform_truck(data, "a", 10700.0, com, top_ok)
    check(
        not aft["legal"] and aft["margins"]["drive tandem"]["margin"] < 0,
        "10,700 kg with its centre of mass %+.1f m passes the drive tandem" % com,
    )


# Task 434: the fleet on run 429's way W2, two rovers in file on each 40 ft full-tilt gooseneck behind an
# F-450 pickup; every rig of the record legal, and a load that leaves under C16's 50 mm along or across, or a
# lashing eye a person cannot reach, fails. The rover's mass is the envelope's, everything counted.
import copy  # noqa: E402

rv = rec["rovers"]
check(
    rv["way"] == "W2" and rv["per_load"] == 2,
    "the rovers' way is %s, %s a rig" % (rv["way"], rv["per_load"]),
)
check(rv["count"] == -(-rec["fleet"] // 2), "%d rigs for %d rovers" % (rv["count"], rec["fleet"]))
for t in rv["trucks"]:
    check(
        t["legal"],
        "a rover rig is over a limit: %s"
        % json.dumps({k: m for k, m in t["margins"].items() if m["margin"] < 0}),
    )
    check(
        t["rovers"] < 2 or t["margins"]["gap along"]["figure"] >= 0.05, "under 50 mm between rovers"
    )
    check(t["margins"]["deck side"]["figure"] >= 0.05, "under 50 mm to the deck's side")
check(
    not transport.failures(rec), "the record has a truck over a limit: %s" % transport.failures(rec)
)
env = {f["name"]: f["value"] for f in transport.load(transport.ENVELOPE, ROOT)["fields"]}
check(
    rec["rover"]["mass_kg"] == round(env["mass_counted"], 1) <= 2600.0,
    "the rover's %s kg is not the envelope's mass_counted %s, at most 2,600"
    % (rec["rover"]["mass_kg"], env["mass_counted"]),
)
rover = transport.envelope(ROOT)


def rig_with(change):
    d = copy.deepcopy(data)
    r = copy.deepcopy(rover)
    change(d, r)
    return transport.rover_rig(d, r, 2)


ok = rig_with(lambda d, r: None)
check(
    ok["legal"] and abs(ok["space_m"] - 0.512) < 0.001,
    "W2 at the tree: %s" % json.dumps(ok["margins"])[:300],
)
# The deck 1 m shorter: 179 mm a space, 2 x 0.10 m of stopping between the rovers leaves -21 mm.
short = rig_with(lambda d, r: d["gooseneck"]["deck_ft"].update(value=40 - 1.0 / transport.FT))
check(
    not short["legal"] and short["margins"]["gap along"]["margin"] < 0, "a deck 1 m shorter passes"
)
# A rover 0.30 m wider over the tyres: 499 mm to each side less the stop error, but its eye 0.15 m nearer
# the centre is out of reach (0.80 m in of 0.70).
wide = rig_with(
    lambda d, r: (
        r.update(width_m=r["width_m"] + 0.30),
        r["tie_downs"].update(x_m=r["tie_downs"]["x_m"] - 0.15),
    )
)
check(
    not wide["legal"] and wide["margins"]["tie-down reach in"]["margin"] < 0,
    "an eye 0.80 m in is reached",
)
# A rover 2.30 m wide over its tyres leaves 46 mm each side of a 102 in deck after the stop error: under C16.
fat = rig_with(lambda d, r: r.update(width_m=2.30))
check(
    not fat["legal"] and fat["margins"]["deck side"]["margin"] < 0,
    "46 mm to the deck's side passes",
)
# An eye rated under the chain's 6,600 lb, three eyes, or a pickup's payload short by the pin fail too.
weak = rig_with(lambda d, r: r["tie_downs"].update(wll_n=6599 * transport.LBF))
check(
    not weak["legal"] and weak["margins"]["eye rating"]["margin"] < 0,
    "an eye under 6,600 lb passes",
)
heavy = rig_with(lambda d, r: r.update(mass_kg=r["mass_kg"] + 2000.0))
check(
    not heavy["legal"] and heavy["margins"]["pickup payload"]["margin"] < 0,
    "an F-450 over its payload passes",
)


def values(node, path):
    if isinstance(node, dict):
        if "basis" in node and "value" in node:
            yield path, node
        else:
            for k, v in node.items():
                if k != "sources":
                    yield from values(v, path + "." + k)


n = 0
for path, v in values(data, "vehicles"):
    n += 1
    check(v["basis"] in ("published", "derived", "ours"), "%s: basis %s" % (path, v["basis"]))
    if v["basis"] != "ours":
        s = sources.get(v["source"])
        check(
            s is not None and s.get("url") and s.get("read"),
            "%s: no source with a URL and a date" % path,
        )
check(n >= 20, "only %d values in the data" % n)

for name, p in rec["pictures"].items():
    f = os.path.join(ROOT, p["path"])
    check(os.path.exists(f), "%s: no %s" % (name, p["path"]))
    if os.path.exists(f):
        check(
            os.path.getsize(f) == p["bytes"] <= transport.MAX_BYTES,
            "%s: %d bytes, the record %d, at most %d"
            % (name, os.path.getsize(f), p["bytes"], transport.MAX_BYTES),
        )

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("transport record: ok (%d values, %d pictures)" % (n, len(rec["pictures"])))
