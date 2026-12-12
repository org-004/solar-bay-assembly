"""//site:weather_test: the site model's hours a day are the weather table's (task 358, R1; task 375).

  - site/reference_site.json's mud_days is table A5's reference rows (task 408; soil moisture thresholds since 467);
  - site/reference_site.json's hours_a_day is table A4's reference row (the reference window's
    hours a calendar day, public holidays off, less the weather's share at the proposed limits),
    read from the committed site/weather/tables.md (written by site/weather/weather.sh from the
    windows in reference_site.json; the raw records are not committed and not read here), and
    agrees with table A2's year loss over the window;
  - A4 has a row for each window of reference_site.json, at its hours a week; window_h is the
    reference window's day and work_starts_h its start;
  - its basis is "derived" and it names the table as its source;
  - the three limit sets lose hours in order (stricter > proposed > looser > 0), each month too;
  - start_month.csv agrees with table A3: the days to work A3's 1,090 h from each start month are
    within 1.5 days of A3's (A3 is the mean of each start year's whole days, the csv the days of the
    years' mean banked hours, interpolated; at 11 h a day the build spans about four months and the
    two means part by up to 1.1 days, task 375).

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
win = site_weather.windows(ROOT)
ref = win["reference"]
check(
    abs(h["value"] - ref["hours"]) < 1e-9,
    "hours_a_day %.2f = A4's reference row %.2f" % (h["value"], ref["hours"]),
)
check(
    abs(h["value"] - ref["open_h"] * (1 - year / h["window_h"])) < 0.01,
    "hours_a_day %.2f = %.3f h a calendar day less A2's Year %.2f of %g h at the proposed limits"
    % (h["value"], ref["open_h"], year, h["window_h"]),
)
for name, w in h["windows"].items():
    week = sum(s[1] - s[0] for s in w["days"] if s)
    check(
        name in win
        and abs(win[name]["week_h"] - week) < 1e-9
        and win[name]["holidays_off"] == w["holidays_off"],
        "A4 has window %s at %g h a week, holidays off %s" % (name, week, w["holidays_off"]),
    )
rw = h["windows"]["reference"]
check(
    h["window_h"] == max(s[1] - s[0] for s in rw["days"] if s),
    "window_h %g is the reference window's day" % h["window_h"],
)
check(
    ops["work_starts_h"]["value"] == rw["work_starts_h"] == min(s[0] for s in rw["days"] if s),
    "work_starts_h %g is the reference window's start" % ops["work_starts_h"]["value"],
)
check(
    ops["move_in_stop"]["value"] == rw["move_in_stop"],
    "move_in_stop %g is the reference window's" % ops["move_in_stop"]["value"],
)
check(h["basis"] == "derived", "hours_a_day's basis is derived (%s)" % h["basis"])
check("site/weather/tables.md" in h["source"], "hours_a_day names the table as its source")
for m in site_weather.MONTHS + ("Year",):
    s, p, l = (lost[k][m] for k in site_weather.SETS)
    check(s > p > l > 0, "%s: stricter %.2f > proposed %.2f > looser %.2f > 0" % (m, s, p, l))
text = open(os.path.join(ROOT, "site", "weather", "tables.md")).read()
a3 = {
    r.split("|")[1].strip(): float(r.split("|")[2])
    for r in text[text.index("## A3 ") :].splitlines()
    if r.startswith("| ") and r.split("|")[1].strip() in site_weather.MONTHS
}
days = site_weather.calendar_days(ROOT, 1090.0)
for m in site_weather.MONTHS:
    check(
        abs(a3[m] - days[m]) < 1.5,
        "%s start: %.1f days by start_month.csv, %.1f by A3" % (m, days[m], a3[m]),
    )
# task 408: the post-rain mud days are table A5's reference rows (mid the value, low and high its range)
md = site_weather.mud(ROOT)["reference"]
m = ops["mud_days"]
check(
    abs(m["value"] - md["mid"]) < 1e-9
    and abs(m["low"] - md["low"]) < 1e-9
    and abs(m["high"] - md["high"]) < 1e-9,
    "mud_days %.4f (%.4f-%.4f) = A5's reference rows mid %.4f, low %.4f, high %.4f"
    % (m["value"], m["low"], m["high"], md["mid"], md["low"], md["high"]),
)
check(0 < md["low"] < md["mid"] < md["high"] < 0.6, "A5: low < mid < high")
check(
    m["basis"] == "derived" and "table A5" in m["source"], "mud_days is derived and names table A5"
)
print("weather_test: %s" % ("FAILED: " + "; ".join(failed) if failed else "ok"))
sys.exit(1 if failed else 0)
