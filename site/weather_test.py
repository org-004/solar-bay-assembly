"""//site:weather_test: the site model's hours a day are the weather table's (task 358, R1).

  - site/reference_site.json's hours_a_day is its working window less table A2's hours lost a day
    over the year at the proposed limits, read from the committed site/weather/tables.md (written
    by site/weather/weather.sh; the raw records are not committed and not read here);
  - its basis is "derived" and it names the table as its source;
  - the three limit sets lose hours in order (stricter > proposed > looser > 0), each month too;
  - start_month.csv agrees with table A3: the days to work A3's 1,090 h from each start month are
    within a day of A3's (A3 counts whole days, the csv's mean banked hours are interpolated).

Run by Bazel in the runfiles tree, or by hand from the repository's root: python3 site/weather_test.py.
"""

import json
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "site"))

import site_weather  # noqa: E402

failed = []


def check(ok, what):
    print("%s: %s" % ("ok" if ok else "FAIL", what))
    if not ok:
        failed.append(what)


ops = json.load(open(os.path.join(ROOT, "site", "reference_site.json")))["operations"]
h = ops["hours_a_day"]
lost = site_weather.lost(ROOT)
year = lost["proposed"]["Year"]
check(abs(h["value"] - (h["window_h"] - year)) < 1e-9,
      "hours_a_day %.2f = the window %.2f less A2's Year at the proposed limits %.2f" % (h["value"], h["window_h"], year))
check(h["basis"] == "derived", "hours_a_day's basis is derived (%s)" % h["basis"])
check("site/weather/tables.md" in h["source"], "hours_a_day names the table as its source")
for m in site_weather.MONTHS + ("Year",):
    s, p, l = (lost[k][m] for k in site_weather.SETS)
    check(s > p > l > 0, "%s: stricter %.2f > proposed %.2f > looser %.2f > 0" % (m, s, p, l))
text = open(os.path.join(ROOT, "site", "weather", "tables.md")).read()
a3 = {r.split("|")[1].strip(): float(r.split("|")[2]) for r in text[text.index("## A3 "):].splitlines()
      if r.startswith("| ") and r.split("|")[1].strip() in site_weather.MONTHS}
days = site_weather.calendar_days(ROOT, 1090.0)
for m in site_weather.MONTHS:
    check(0 <= a3[m] - days[m] < 1.0, "%s start: %.1f days by start_month.csv, %.1f by A3" % (m, days[m], a3[m]))
print("weather_test: %s" % ("FAILED: " + "; ".join(failed) if failed else "ok"))
sys.exit(1 if failed else 0)
