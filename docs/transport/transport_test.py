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
    check(rec.get(key) == value, "record %s is %s; the tree gives %s" % (
        key, json.dumps(rec.get(key))[:300], json.dumps(value)[:300]))

_, _, card = transport.chosen(ROOT)
cell_kg = sum(t["load_kg"] for t in rec["cell"]["trucks"])
check(abs(cell_kg - transport.card_measure(card, "mass_in_transit_kg")) < 0.15,
      "the cell's trucks carry %.1f kg, the scorecard's mass in transit is %.1f" % (
          cell_kg, transport.card_measure(card, "mass_in_transit_kg")))
check(sum(t["rovers"] for t in rec["rovers_today"]["trucks"]) == rec["fleet"], "not every rover is on a truck")
check(rec["system_trucks"] == rec["cell"]["count"] + rec["rovers_today"]["count"], "system trucks")
for top in rec["cell"]["stowed_top_m"].values():
    check(0.37 < top <= 2.896, "a stowed top of %s m is outside the platform's envelope" % top)

data = transport.load(transport.DATA, ROOT)
sources = data["sources"]

# Task 422: each platform on its own tandem LCG rollback (run 413), and the chosen version's every
# platform inside its mass gate, drive tandem, height and width: a chosen line that would not travel
# legally fails here.
trucks = rec["cell"]["trucks"]
check([t["skids"] for t in trucks] == [["a"], ["b"]], "not one platform a truck: %s" % [t["skids"] for t in trucks])
for t in trucks:
    check(set(t["margins"]) == {"mass", "drive tandem", "height", "width"}, "%s: margins %s" % (t["skids"], list(t["margins"])))
    check(t["legal"], "platform %s does not travel legally on its rollback: %s" % (t["skids"][0], json.dumps(t["margins"])))
    check(t["deck_height_m"] == round(47.25 * 0.0254, 5), "the LCG deck is not 47.25 in")
for s, c in rec["cell"]["centre_of_mass"].items():
    check(abs(c["kg"] - rec["cell"]["loads_kg"][s]) < 0.15, "platform %s: the rows placed along the skid weigh %.1f kg, "
          "the scorecard %.1f" % (s, c["kg"], rec["cell"]["loads_kg"][s]))

# The gate at its edges (AC3): 10,700 kg passes and 10,701 fails; a stowed top 1 mm over 13 ft 6 in on
# the LCG deck fails; the drive tandem at run 413's 33,807 lb for 10,700 kg mid-skid, and over 34,000 lb
# with the centre of mass a metre off the middle.
deck = 47.25 * 0.0254
top_ok = rec["cell"]["stowed_top_m"]["a"]
at = transport.platform_truck(data, "a", 10700.0, 0.0, top_ok)
check(at["legal"], "10,700 kg mid-skid fails: %s" % json.dumps(at["margins"]))
check(abs(at["tandem_lb"] - 33807) < 1, "drive tandem at 10,700 kg mid-skid %.1f lb, run 413 33,807" % at["tandem_lb"])
over = transport.platform_truck(data, "a", 10701.0, 0.0, top_ok)
check(not over["legal"] and over["margins"]["mass"]["margin"] < 0, "10,701 kg passes the gate")
tall = transport.platform_truck(data, "a", 5000.0, 0.0, 4.1148 - deck + 0.001)
check(not tall["legal"] and tall["tightest"] == "height" and abs(tall["margins"]["height"]["margin"] + 0.001) < 1e-6,
      "a stowed top 1 mm over 4.1148 m passes: %s" % json.dumps(tall["margins"]["height"]))
level = transport.platform_truck(data, "a", 5000.0, 0.0, 4.1148 - deck)
check(level["legal"], "a stowed top at 4.1148 m fails")
for com in (1.0, -1.0):
    aft = transport.platform_truck(data, "a", 10700.0, com, top_ok)
    check(not aft["legal"] and aft["margins"]["drive tandem"]["margin"] < 0,
          "10,700 kg with its centre of mass %+.1f m passes the drive tandem" % com)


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
        check(s is not None and s.get("url") and s.get("read"), "%s: no source with a URL and a date" % path)
check(n >= 20, "only %d values in the data" % n)

for name, p in rec["pictures"].items():
    f = os.path.join(ROOT, p["path"])
    check(os.path.exists(f), "%s: no %s" % (name, p["path"]))
    if os.path.exists(f):
        check(os.path.getsize(f) == p["bytes"] <= transport.MAX_BYTES,
              "%s: %d bytes, the record %d, at most %d" % (name, os.path.getsize(f), p["bytes"], transport.MAX_BYTES))

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("transport record: ok (%d values, %d pictures)" % (n, len(rec["pictures"])))
