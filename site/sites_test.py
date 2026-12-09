"""//site:sites_test: a second site file is whole and its hours are its weather table's (task 380).

For each site file under site/sites/ (today site/sites/benban_16_2.json, Benban plot 16-2, Egypt):
  - every value carries its basis (published, derived or ours); a published one names its source, and every
    source named has a 'what' and a URL or path;
  - each working window's hours worked a day is table B3's of <site>.weather.md (written by
    site/weather/era5_site.sh from ERA5 at the site; the raw data are not committed and not read here), at the
    window's hours a week, and B3's hours = its window hours less its loss;
  - hours_a_day, window_h, work_starts_h and move_in_stop are the default window's;
  - the file carries its label, which says it is simulated and that no public record shows anyone installing
    modules at night;
  - the reference stays the model's default site (site_inputs.SITE is site/reference_site.json).
Run by Bazel in the runfiles tree, or by hand from the repository's root: python3 site/sites_test.py.
"""

import glob
import json
import os
import re
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "site"))

import site_inputs  # noqa: E402
import site_weather  # noqa: E402

failed = []


def check(ok, what):
    print("%s: %s" % ("ok" if ok else "FAIL", what))
    if not ok:
        failed.append(what)


def values(d, path=""):
    if isinstance(d, dict):
        if "value" in d:
            yield path, d
            return
        for k, v in d.items():
            if k != "sources":
                yield from values(v, path + "." + k)


check(site_inputs.SITE == os.path.join("site", "reference_site.json"), "the reference is the model's default site")
files = sorted(glob.glob(os.path.join(ROOT, "site", "sites", "*.json")))
check(bool(files), "site/sites/ holds a site file")
for path in files:
    name = os.path.basename(path)
    data = json.load(open(path))
    src = data["sources"]
    bad = [p for p, v in values(data) if v.get("basis") not in ("published", "derived", "ours")]
    check(not bad, "%s: every value has a basis (none missing: %s)" % (name, ", ".join(bad[:5])))
    unsourced = [p for p, v in values(data) if v["basis"] == "published" and not v.get("source")]
    check(not unsourced, "%s: every published value names its source (%s)" % (name, ", ".join(unsourced[:5])))
    named = set()
    for p, v in values(data):
        named |= set(re.findall(r"\b([BS]\d+)\b", str(v.get("source", ""))))
    check(named <= set(src) and all(s.get("what") and s.get("url") for s in src.values()),
          "%s: the sources named (%s) are listed, each with what and url" % (name, ", ".join(sorted(named))))
    label = data.get("label", "")
    check(label.startswith("Simulated") and "No public record shows anyone installing modules at night" in label,
          "%s: its label says it is simulated and that no public record shows night installation" % name)
    h = data["operations"]["hours_a_day"]
    table = site_weather.site_windows(path[:-len(".json")] + ".weather.md")
    for wname, w in h["windows"].items():
        b = table.get(wname)
        week = sum(s[1] - s[0] for s in w["days"] if s)
        check(b is not None and abs(b["hours"] - w["hours"]["value"]) < 1e-9 and abs(b["week_h"] - week) < 1e-9,
              "%s: window %s works %.2f h a day, table B3's %s, at %g h a week" % (
                  name, wname, w["hours"]["value"], b and b["hours"], week))
        if b:
            check(abs(b["open_h"] - sum(b["lost_h"].values()) - b["hours"]) < 0.011,
                  "%s: B3 %s: %.3f h less %.2f lost = %.2f" % (name, wname, b["open_h"], sum(b["lost_h"].values()), b["hours"]))
    d = h["windows"][h["default_window"]]
    check(h["value"] == d["hours"]["value"] and h["window_h"] == max(s[1] - s[0] for s in d["days"] if s)
          and data["operations"]["work_starts_h"]["value"] == d["work_starts_h"]
          and data["operations"]["move_in_stop"]["value"] == d["move_in_stop"],
          "%s: hours_a_day %.2f, window_h, work_starts_h and move_in_stop are the default window's (%s)" % (
              name, h["value"], h["default_window"]))
    # task 408: the post-rain mud days are the site's own weather's (table B4), the default window's mid rule
    md = site_weather.site_mud(path[:-len(".json")] + ".weather.md")
    m = data["operations"].get("mud_days")
    dw = md.get(h["default_window"], {})
    check(m is not None and dw and abs(m["value"] - dw["mid"]) < 1e-9 and abs(m["low"] - dw["low"]) < 1e-9
          and abs(m["high"] - dw["high"]) < 1e-9,
          "%s: mud_days is table B4's %s rows (%s)" % (name, h["default_window"], dw))
print("sites_test: %s" % ("FAILED: " + "; ".join(failed) if failed else "ok"))
sys.exit(1 if failed else 0)
