"""Task 492: how typical the reference site's wet-ground loss is among the utility PV plants built 2019-2025.

    python3 -I docs/site-typical/typical.py [DATA_DIR]      the whole table again (one command; ~15 min with the
                                                              ERA5 cached in DATA_DIR, ~1 h more to fetch it)
    python3 -I docs/site-typical/typical.py --table         the committed results printed again (results.json)
    python3 -I docs/site-typical/typical.py --corrected [DATA_DIR]   task 504: the Midwest group (and the US, as a
                                                              sensitivity) by the corrected chain, Bomen's check, the
                                                              AU plants with logged classes; into results.json

For each plant of sample.csv (drawn by sample.py's rule) this writes a site file (sites/<id>.json) with a 'weather' and a
'soil' block and runs the committed method on it, unchanged: site/weather/era5_site.py (the weather's limits and table
B5's mud by task 469's chain at the site's own topsoil) on ten years (2015-2024) of hourly ERA5 and ERA5-Land soil
moisture from the Open-Meteo archive (no key), at the reference's hours: 07:00-18:00 local time every day, no public
holiday off. Then the reference model (site/site_run.py run_case at the tree's reference site, version and fleet) at
those hours: hours_a_day = the window's hours worked a day after the weather (B3), mud_days = B5's mid share; nothing
else changes, so only climate and soil differ.

What this adds to era5_site.py, in this file only (era5_site.py is not changed):
  - RCI: the remoulded cone index relations of the other USCS classes, from the same table era5_site.py's CL and CH
    come from (CRREL SR04-1, Frankenstein & Koenig 2004, Table 5.2.1, RCI c1 c2; after Sullivan et al. 1997): SM, SC
    and SM-SC 12.542 2.955; ML 11.936 2.407; CL-ML 14.236 3.137; MH 23.641 5.191; OL 17.399 3.584; OH 12.189 1.942.
    The table's sands (SW, SP, and SP-SM, SW-SM by their sand) have 3.987 0.815, which never reaches the rover's
    VCI50 of 75.7 psi above 0.7 % moisture: no usable relation; peat (PT) has no strength; gravels (G*) 300 psi at any
    moisture (no mud). A plant whose topsoil has no usable relation is reported as 'no relation' with its class and
    never given a share.
  - ERA5_LAND: H-TESSEL's six texture classes (Balsamo et al. 2009, J. Hydrometeorol. 10, 623; ECMWF Tech. Memo.
    563, Table 2: saturation, field capacity, wilting point m3/m3): coarse 0.403/0.244/0.059, medium 0.439/0.347/0.151,
    medium-fine 0.430/0.383/0.133, fine 0.520/0.448/0.279, very fine 0.614/0.541/0.335, organic 0.766/0.663/0.267.
    The class at the plant: the one whose saturation ERA5-Land's wettest hour of the ten years reaches (within 0.001
    m3/m3: the model holds the layer at most at saturation; as tasks 466, 469 and 472 read Bomen and Fifth Standard);
    else ERA5's own soil type at the nearest 0.25 deg cell (era5_slt.json, from the ERA5 static field 'slt' of the
    public ARCO-ERA5 bucket); else the finest class whose saturation the wettest hour does not pass.
  - Australian topsoil: SLGA gives no Unified class. The rule (ours): SLGA's 0-5 cm clay (< 2 um), silt (2-20 um)
    and sand (20 um-2 mm) to USDA fractions by putting a fifth of SLGA's sand (the 20-50 um part, log-linear between
    20 um and 2 mm) into silt; the USDA texture class of those; the Unified class most often given to that texture
    class in the US topsoils (SSURGO, top horizon of major components, representative classes; sda_tex_uscs.txt):
    C, SIC -> CH; CL, SICL, SIL, L, SC (a tie with CH) -> CL; SI -> ML; SCL -> SC; SL, LS -> SM; S -> SP-SM. Field
    capacity and wilting point by weight = SLGA's drained upper limit and 15 bar limit (volumetric) / bulk density.
"""

import contextlib
import csv
import io
import json
import math
import os
import re
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, "site", "weather"))
sys.path.insert(0, os.path.join(TREE, "site"))
import era5_site  # noqa: E402

RCI_MORE = {
    "SM": (12.542, 2.955),
    "SC": (12.542, 2.955),
    "SC-SM": (12.542, 2.955),
    "SM-SC": (12.542, 2.955),
    "ML": (11.936, 2.407),
    "CL-ML": (14.236, 3.137),
    "MH": (23.641, 5.191),
    "OL": (17.399, 3.584),
    "OH": (12.189, 1.942),
}
TEXTURES = {
    "coarse": (0.059, 0.244, 0.403),
    "medium": (0.151, 0.347, 0.439),
    "medium-fine": (0.133, 0.383, 0.430),
    "fine": (0.279, 0.448, 0.520),
    "very fine": (0.335, 0.541, 0.614),
    "organic": (0.267, 0.663, 0.766),
}
SLT = {
    1: "coarse",
    2: "medium",
    3: "medium-fine",
    4: "fine",
    5: "very fine",
    6: "organic",
    7: "organic",
}
TEX_USCS = {
    "C": "CH",
    "SIC": "CH",
    "CL": "CL",
    "SICL": "CL",
    "SIL": "CL",
    "L": "CL",
    "SC": "CL",
    "SI": "ML",
    "SCL": "SC",
    "SL": "SM",
    "LS": "SM",
    "S": "SP-SM",
}
TZ = {
    "AZ": "America/Phoenix",
    "CA": "America/Los_Angeles",
    "NV": "America/Los_Angeles",
    "CO": "America/Denver",
    "FL": "America/New_York",
    "GA": "America/New_York",
    "NC": "America/New_York",
    "OH": "America/New_York",
    "PA": "America/New_York",
    "VA": "America/New_York",
    "MI": "America/Detroit",
    "IN": "America/Indiana/Indianapolis",
    "IL": "America/Chicago",
    "WI": "America/Chicago",
    "TX": "America/Chicago",
    "NSW1": "Australia/Sydney",
    "VIC1": "Australia/Melbourne",
    "QLD1": "Australia/Brisbane",
    "SA1": "Australia/Sydney",
}  # SA's half hour: era5_site.py needs whole hours (ERA5 is hourly in UTC); 30 min early
VARS = "temperature_2m,precipitation,wind_gusts_10m,weather_code"  # the four era5_site.py reads
BOMEN = dict(
    mid=0.293, low=0.313, high=0.271
)  # the settled threshold (tasks 469, 477; reference_site.json mud_days)
BOMEN_SHARE, FIFTH_SHARE = 38.30, 14.56
# the reference's 11 NSW public holidays (site/weather/weather.py) less Easter's four, which era5_site.py's rules
# (fixed dates, nth weekdays) cannot express
NSW = {
    "name": "NSW public holidays but Easter",
    "fixed": [[1, 1], [1, 26], [4, 25], [12, 25], [12, 26]],
    "nth_weekday": [[6, 0, 2], [10, 0, 1]],
}  # the reference's mud_days; fifth_standard.weather.md B5
WINDOW = {
    "label": "the reference's hours: 07:00-18:00 every day, no public holiday off",
    "days": [[7, 18]] * 7,
    "work_starts_h": 7,
    "move_in_stop": 0,
}


def usda_class(clay, silt, sand):
    """The USDA texture triangle (Soil Survey Manual), from the fractions (%)."""
    if silt + 1.5 * clay < 15:
        return "S"
    if silt + 1.5 * clay >= 15 and silt + 2 * clay < 30:
        return "LS"
    if (7 <= clay < 20 and sand > 52 and silt + 2 * clay >= 30) or (
        clay < 7 and silt < 50 and silt + 2 * clay >= 30
    ):
        return "SL"
    if 7 <= clay < 27 and 28 <= silt < 50 and sand <= 52:
        return "L"
    if (silt >= 50 and 12 <= clay < 27) or (50 <= silt < 80 and clay < 12):
        return "SIL"
    if silt >= 80 and clay < 12:
        return "SI"
    if 20 <= clay < 35 and silt < 28 and sand > 45:
        return "SCL"
    if 27 <= clay < 40 and 20 < sand <= 45:
        return "CL"
    if 27 <= clay < 40 and sand <= 20:
        return "SICL"
    if clay >= 35 and sand > 45:
        return "SC"
    if clay >= 40 and silt >= 40:
        return "SIC"
    return "C"


def au_soil(s):
    move = s["sand"] / 5.0
    clay, silt, sand = s["clay"], s["silt"] + move, s["sand"] - move
    tex = usda_class(clay, silt, sand)
    return dict(
        uscs=TEX_USCS[tex],
        texture=tex,
        usda=[clay, round(silt, 1), round(sand, 1)],
        bulk_density_g_cm3=s["bd"],
        field_capacity_pct=round(s["dul"] / s["bd"], 2),
        wilting_point_pct=round(s["l15"] / s["bd"], 2),
    )


def relation(uscs):
    """'ok', 'none' (no usable relation) or 'gravel' (no mud)."""
    if uscs in era5_site.RCI or uscs in RCI_MORE:
        return "ok"
    if uscs and uscs[0] == "G":
        return "gravel"
    return "none"


def site_file(r, soil, pt):
    lat, lon = pt
    v = lambda x, src: {"value": x, "basis": "published", "source": src}  # noqa: E731
    src = soil.get("source", "")
    d = {
        "about": "Task 492: a sampled plant (sample.csv), at the reference's hours, for the mud share and the weather "
        "share by site/weather/era5_site.py; not a site the model is laid out on.",
        "site": {"name": "%s, %s (%s %s MW)" % (r["name"], r["state"], r["country"], r["mw"])},
        "weather": {
            "latitude_deg": v(lat, r["source"]),
            "longitude_deg": v(lon, r["source"]),
            "years": [2015, 2024],
            "timezone": TZ[r["state"]],
        },
        "operations": {
            "hours_a_day": {
                "default_window": "reference-hours",
                "window_h": 11,
                "windows": {"reference-hours": dict(WINDOW)},
            }
        },
    }
    if r["country"] == "US":
        uscs = soil.get("uscs")
        so = {
            "map_unit": soil.get("map_unit"),
            "component": soil.get("component"),
            "horizon": soil.get("horizon"),
            "texture": soil.get("texture"),
        }
    else:
        a = au_soil(soil)
        uscs = a["uscs"]
        so = {
            "map_unit": "SLGA 90 m cell",
            "component": "SLGA estimate",
            "horizon": "0-5 cm",
            "texture": "%s (USDA %s/%s/%s clay/silt/sand from SLGA %s/%s/%s)"
            % (a["texture"], *a["usda"], soil["clay"], soil["silt"], soil["sand"]),
        }
        soil = dict(soil, **a)
    if soil.get("status") == "ok":
        d["soil"] = {k: v(x, src) for k, x in so.items()}
        d["soil"].update(
            {
                "uscs": v(uscs, src),
                "bulk_density_g_cm3": v(soil["bulk_density_g_cm3"], src),
                "field_capacity_pct": v(soil["field_capacity_pct"], src),
                "wilting_point_pct": v(soil["wilting_point_pct"], src),
                "point_deg": v([lat, lon], r["source"]),
            }
        )
    return d


def fetch(url, path, pause):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=300) as f:
                data = f.read()
            json.loads(data)
            with open(path, "wb") as f:
                f.write(data)
            time.sleep(pause)
            return
        except Exception as e:  # noqa: BLE001  rate limits: wait and try again
            print("  fetch failed (%s), waiting" % e, file=sys.stderr)
            time.sleep(70 * (attempt + 1))
    raise SystemExit("typical.py: could not fetch %s" % url)


def urls(site):
    w = site["weather"]
    lat, lon = w["latitude_deg"]["value"], w["longitude_deg"]["value"]
    base = (
        "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=2014-12-31"
        "&end_date=2025-01-01&timezone=GMT" % (lat, lon)
    )
    return (
        base + "&hourly=%s&wind_speed_unit=ms&models=era5" % VARS,
        base + "&hourly=soil_moisture_0_to_7cm&models=era5_land",
    )


def texture(sm_path, slt):
    top = max(
        v for v in json.load(open(sm_path))["hourly"]["soil_moisture_0_to_7cm"] if v is not None
    )
    near = [k for k, t in TEXTURES.items() if abs(t[2] - top) <= 0.001]
    if near:
        return near[0], top, "ERA5-Land's wettest hour %.3f = the class's saturation" % top
    k = SLT[slt]
    if top <= TEXTURES[k][2] + 0.001:
        return (
            k,
            top,
            "ERA5 soil type %d at the nearest 0.25 deg cell (wettest hour %.3f)" % (slt, top),
        )
    k = min((t[2], k) for k, t in TEXTURES.items() if t[2] >= top)[1]
    return k, top, "the finest class the wettest hour %.3f does not pass" % top


def run_b5(site_path, era5, sm, threshold=None):
    """era5_site.py's tables for a site file; returns B3's and B5's numbers for the reference-hours window."""
    era5_site.RCI.update(RCI_MORE)
    era5_site.ERA5_LAND.update(TEXTURES)
    orig = era5_site.mud_threshold
    if threshold:
        era5_site.mud_threshold = lambda soil: dict(
            orig(soil), mid=threshold["mid"], low=threshold["low"], high=threshold["high"]
        )
    out = tempfile.mktemp(suffix=".md")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            era5_site.main([site_path, era5, out] + ([sm] if sm else []))
    finally:
        era5_site.mud_threshold = orig
    text = open(out).read()
    os.remove(out)
    res = {}
    m = re.search(
        r"^\| reference-hours \| [^|]+\| [\d.]+ \| ([\d.]+) \| [^|]+\| ([\d.]+) % \| \*\*([\d.]+)\*\* \|$",
        text,
        re.M,
    )
    res["window_h"], res["weather_pct"], res["hours_weather"] = (
        float(m[1]),
        float(m[2]),
        float(m[3]),
    )
    for rule in ("low", "mid", "high"):
        m = re.search(
            r"^\| reference-hours \| %s: soil moisture over ([\d.]+) m3/m3 \|[^*]+\*\*([\d.]+) %%\*\*"
            % rule,
            text,
            re.M,
        )
        if m:
            res[rule + "_thr"], res[rule + "_pct"] = float(m[1]), float(m[2])
    return res, text


def model(hours, mud_pct):
    import site_inputs
    import site_run

    inp = site_inputs.read(TREE)
    if hours * (1 - mud_pct / 100.0) < 0.005:  # no hour left to work: the site is never built
        return 0.0, 0.0, inp["version"]
    r = site_run.run_case(inp, overrides={"hours_a_day": hours, "mud_days": mud_pct / 100.0})
    return round(r["modules_per_day"], 1), r["hours_a_day"], inp["version"]


def wq(vals, p):
    """Weighted quantile (values, weights): the inverse of the midpoint-interpolated weighted distribution."""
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
    """The weighted share of the values below b (ties half)."""
    tot = sum(w for _, w in vals)
    return sum(w * (1.0 if x < b else 0.5 if x == b else 0.0) for x, w in vals) / tot


def table(res):
    out = []
    P = out.append
    P(
        "| # | plant | state | MW | lat, lon | weather % | topsoil (USCS, texture; source) | ERA5-Land class | mud "
        "threshold m3/m3 (low/high) | mud % of hours worked (low-high) | hours worked a day | modules a day |"
    )
    P("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in res["plants"]:
        thr = (
            "%.3f (%.3f/%.3f)" % (r["mid_thr"], r["low_thr"], r["high_thr"])
            if "mid_pct" in r
            else r["relation"]
        )
        mud = (
            "**%.2f** (%.2f-%.2f)" % (r["mid_pct"], r["low_pct"], r["high_pct"])
            if "mid_pct" in r
            else ("no relation" if r["relation"] == "none" else r["relation"])
        )
        P(
            "| %s %s | %s (%s) | %s | %s | %.4f, %.4f | %.2f | %s, %s; %s | %s | %s | %s | %s | %s |"
            % (
                r["country"],
                r["draw"],
                r["name"] + (" (*)" if r.get("below_wp") else ""),
                r["year"],
                r["state"],
                r["mw"],
                r["lat"],
                r["lon"],
                r["weather_pct"],
                r["uscs"],
                r["texture"],
                r["soil_source"],
                r["era5_class"],
                thr,
                mud,
                "%.2f" % r["hours"] if "hours" in r else "-",
                r.get("modules", "-"),
            )
        )
    return "\n".join(out)


def summary(res):
    out = []
    P = out.append
    ref, be = res["reference"], res["checks"]["bomen_everyday"]
    P(
        "Bomen (the reference): mud %.2f %% of hours worked, %.1f modules a day (%s, this tree); run as the sample is "
        "(07-18 every day, ERA5 weather): mud %.2f %%, %.1f modules a day. Each draw stands for its country's step of "
        "MW (sample.csv step_mw), so the quantiles are MW-weighted; the plants with no relation are left out of them."
        % (BOMEN_SHARE, ref["modules"], ref["version"], be["mid_pct"], be["modules"])
    )
    P(
        "\n| group | draws with a share | MW they stand for | mud %%: P25 / median / P75 | MW with mud above Bomen's "
        "38.30 %% | Bomen's percentile (mud) | modules a day: P25 / median / P75 | MW with fewer modules a day than "
        "Bomen as run here (%.0f) | no relation: draws, their own MW, MW they stand for |"
        % be["modules"]
    )
    P("|---|---|---|---|---|---|---|---|---|")
    for g, sel in (
        ("all (US + AU, by MW)", lambda r: True),
        ("US", lambda r: r["country"] == "US"),
        ("AU", lambda r: r["country"] == "AU"),
        ("all, less the chain out of range (*)", lambda r: not r.get("below_wp")),
    ):
        ps = [r for r in res["plants"] if sel(r)]
        ok = [r for r in ps if "mid_pct" in r]
        no = [r for r in ps if "mid_pct" not in r]
        mud = [(r["mid_pct"], r["step_mw"]) for r in ok]
        mod = [(r["modules"], r["step_mw"]) for r in ok]
        P(
            "| %s | %d of %d | %.0f | %.1f / **%.1f** / %.1f | %.0f %% | %.0f | %.0f / **%.0f** / %.0f | %.0f %% | "
            "%d, %.0f MW, %.0f MW (%.0f %%) |"
            % (
                g,
                len(ok),
                len(ps),
                sum(w for _, w in mud),
                wq(mud, 0.25),
                wq(mud, 0.5),
                wq(mud, 0.75),
                100 * (1 - below(mud, BOMEN_SHARE)),
                100 * below(mud, BOMEN_SHARE),
                wq(mod, 0.25),
                wq(mod, 0.5),
                wq(mod, 0.75),
                100 * below(mod, be["modules"]),
                len(no),
                sum(float(r["mw"]) for r in no),
                sum(r["step_mw"] for r in no),
                100 * sum(r["step_mw"] for r in no) / sum(r["step_mw"] for r in ps),
            )
        )
    P(
        "\n(*) a plant whose strength-limit moisture (the relation at VCI50, by volume) lies below its own topsoil's "
        "wilting point: the chain then puts the threshold below ERA5-Land's wilting point, and every hour but the "
        "driest is mud: %s."
        % (
            ", ".join(
                "%s %s (%.3f < %.3f)" % (r["id"], r["name"], r["theta_limit"], r["wp"])
                for r in res["plants"]
                if r.get("below_wp")
            )
            or "none"
        )
    )
    return "\n".join(out)


def checks(res):
    c = res["checks"]
    return "\n".join(
        [
            "| check | this code | committed | difference |",
            "|---|---|---|---|",
            "| Bomen, mud %% of hours worked (07-18, NSW holidays off but Easter; settled threshold 0.293; ERA5 weather) "
            "| %.2f | %.2f | %+.2f |"
            % (c["bomen"]["mid_pct"], BOMEN_SHARE, c["bomen"]["mid_pct"] - BOMEN_SHARE),
            "| Bomen as the sample is run (07-18 every day, no holiday off) | %.2f | %.2f | %+.2f |"
            % (
                c["bomen_everyday"]["mid_pct"],
                BOMEN_SHARE,
                c["bomen_everyday"]["mid_pct"] - BOMEN_SHARE,
            ),
            "| Fifth Standard, mud %% at the reference's hours (its site file) | %.2f | %.2f | %+.2f |"
            % (c["fifth"]["mid_pct"], FIFTH_SHARE, c["fifth"]["mid_pct"] - FIFTH_SHARE),
            "| Bomen by the AU rule (SLGA at the grid point -> %s %s, threshold %s) | %s | %.2f | - |"
            % (
                c["bomen_rule"]["uscs"],
                c["bomen_rule"]["texture"],
                c["bomen_rule"].get("mid_thr", "-"),
                c["bomen_rule"].get("mid_pct", c["bomen_rule"]["relation"]),
                BOMEN_SHARE,
            ),
            "| Bomen modules a day as the sample is run (%.2f h after the weather, mud %.2f %%) | %.1f | %.1f (the tree's "
            "reference, %s) | %+.1f |"
            % (
                c["bomen_everyday"]["hours_weather"],
                c["bomen_everyday"]["mid_pct"],
                c["bomen_everyday"]["modules"],
                res["reference"]["modules"],
                res["reference"]["version"],
                c["bomen_everyday"]["modules"] - res["reference"]["modules"],
            ),
        ]
    )


# ---- Task 504: the corrected chain ------------------------------------------------------------------------------------
# R1 (insitu.py) found ERA5-Land's 0-7 cm theta within +0.007 to +0.044 m3/m3 of in-situ topsoil moisture near Darien
# (WI) and Arche (OH), while 492's chain maps the real soil's limit moisture into ERA5-Land's texture class between
# wilting point and field capacity, which at these silt loams lowers the threshold by ~0.07 and puts 72-89 % of hours
# over it where the stations put 45-58 %. The corrected chain: the threshold is the plant's real-soil limit by volume
# (era5_site.mud_threshold's 'theta': CRREL SR04-1 at VCI50 75.7 psi x SSURGO bulk density), unmapped, plus the
# stations' mean bias (ERA5-Land minus station, insitu/insitu.json); low/high +-CHAIN_ERR as before.
# MIDWEST: the six humid Midwest/Northeast draws 492 names (70-93 %); the result. ALL_US: every US draw with a relation,
# a sensitivity only (the stations check silt loams in the humid Midwest, not the dry West's soils).
MIDWEST = ["US-407235", "US-407314", "US-407207", "US-406727", "US-405831", "US-406959"]
# R4: Unified classes from dated borehole or geotechnical logs at or near the Australian farms. Found for one of eight:
# Wellington (Douglas Partners 91256.00, Feb 2018, test pits and bores of 10 Jan 2018 at Goolma Road; RTS Appendix
# D1, lightsourcebp.com): silt topsoil typically 0.02 m (0-0.25 m) over hard gravelly clay and silty clay, 'generally
# intermediate to high plasticity clay (CI to CH) ... in accordance with the USCS'; the clay the wheels run on: CH.
AU_BORE = {
    "AU-WELLSF1": dict(
        uscs="CH",
        source="Douglas Partners 91256.00 (Feb 2018), Wellington test pits 10 Jan "
        "2018: thin silt topsoil over hard CI-CH clay",
    )
}


def corrected_threshold(soil, bias):
    c = era5_site.mud_threshold(soil)
    mid = round(c["theta"] + bias, 3)
    return dict(
        mid=mid, low=round(mid + era5_site.CHAIN_ERR, 3), high=round(mid - era5_site.CHAIN_ERR, 3)
    )


def corrected(argv):
    """typical.py --corrected [DATA_DIR]: Bomen's check, the MIDWEST plants by the corrected chain, the other US plants
    for the ALL_US sensitivity, and the AU_BORE plants by their logged class; into results.json 'corrected'."""
    data = argv[0] if argv else os.path.join(tempfile.gettempdir(), "site-typical-era5")
    pause = float(os.environ.get("TYPICAL_PAUSE", "45"))
    os.makedirs(data, exist_ok=True)
    work = tempfile.mkdtemp()
    soil = json.load(open(os.path.join(HERE, "soil.json")))
    slt = json.load(open(os.path.join(HERE, "era5_slt.json")))
    pts = {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, "au_points.csv")))}
    res = json.load(open(os.path.join(HERE, "results.json")))
    ins = json.load(open(os.path.join(HERE, "insitu", "insitu.json")))
    bias = round(sum(r["bias"] for r in ins) / len(ins), 3)
    old = {r["id"]: r for r in res["plants"]}
    cor = {"bias": bias, "stations": len(ins), "plants": {}, "checks": {}}

    def get(key, site):
        u1, u2 = urls(site)
        e, s = os.path.join(data, key + ".era5.json"), os.path.join(data, key + ".sm.json")
        fetch(u1, e, pause)
        fetch(u2, s, pause)
        return e, s

    # Bomen's check, as main() runs it: the settled 0.293, the reference's calendar (NSW holidays off but Easter)
    bomen_row = dict(
        country="AU",
        draw=0,
        id="AU-BOMENSF1",
        name="Bomen Solar Farm",
        state="NSW1",
        mw="121.0",
        year="2020-11",
        source=pts["AU-BOMENSF1"]["source"],
        step_mw=0,
    )
    sb = site_file(
        bomen_row,
        soil["AU-BOMENSF1"],
        (float(pts["AU-BOMENSF1"]["lat"]), float(pts["AU-BOMENSF1"]["lon"])),
    )
    sb["soil"].update(
        {
            "uscs": {
                "value": "CL",
                "basis": "published",
                "source": "reference_site.json mud_days (S32)",
            },
            "era5_land_texture": {
                "value": "medium",
                "basis": "derived",
                "source": "tasks 466, 469",
            },
        }
    )
    sb["operations"]["hours_a_day"]["holidays"] = {
        "value": NSW,
        "basis": "published",
        "source": "site/weather/weather.py holidays()",
    }
    sb["operations"]["hours_a_day"]["windows"]["reference-hours"].update(holidays_off=True)
    path = os.path.join(work, "AU-BOMENSF1.json")
    json.dump(sb, open(path, "w"), indent=1)
    e, s = get("AU-BOMENSF1", sb)
    cor["checks"]["bomen"], _ = run_b5(path, e, s, threshold=BOMEN)
    print(
        "Bomen check: %.2f %% (committed %.2f)" % (cor["checks"]["bomen"]["mid_pct"], BOMEN_SHARE),
        flush=True,
    )
    plants = list(csv.DictReader(open(os.path.join(HERE, "sample.csv"))))
    order = sorted(plants, key=lambda r: (r["id"] not in MIDWEST, r["country"] != "US"))
    for r in order:
        o = old[r["id"]]
        if r["country"] == "US" and o.get("relation") != "ok":
            continue
        if r["country"] == "AU" and r["id"] not in AU_BORE:
            continue
        pt = (o["lat"], o["lon"])
        sf = site_file(r, soil[r["id"]], pt)
        e, s = get(r["id"], sf)
        tex, top, how = texture(s, slt[r["id"]]["slt"])
        sf["soil"]["era5_land_texture"] = {"value": tex, "basis": "derived", "source": how}
        row = {
            k: o[k]
            for k in (
                "id",
                "name",
                "state",
                "country",
                "mw",
                "year",
                "step_mw",
                "lat",
                "lon",
                "draw",
            )
        }
        row["group"] = (
            "midwest" if r["id"] in MIDWEST else "au_bore" if r["country"] == "AU" else "us_other"
        )
        if r["country"] == "AU":
            b = AU_BORE[r["id"]]
            sf["soil"]["uscs"] = {"value": b["uscs"], "basis": "published", "source": b["source"]}
            row.update(
                uscs=b["uscs"], uscs_rule=o["uscs"], log=b["source"], relation=relation(b["uscs"])
            )
            thr = None
        else:
            thr = corrected_threshold(sf["soil"], bias)
            row.update(uscs=o["uscs"], relation="ok")
        p = os.path.join(work, r["id"] + ".json")
        json.dump(sf, open(p, "w"), indent=1)
        if row["relation"] == "ok":
            x, _ = run_b5(p, e, s, threshold=thr)
            c = era5_site.mud_threshold(sf["soil"])
            row.update(
                x,
                theta_limit=round(c["theta"], 3),
                was_thr=o.get("mid_thr"),
                was_pct=o.get("mid_pct"),
                was_modules=o.get("modules"),
                era5_class=tex,
            )
            row["modules"], row["hours"], _ = model(row["hours_weather"], row["mid_pct"])
        cor["plants"][r["id"]] = row
        print(
            "%s %s thr %s mud %s (was %s) modules %s"
            % (
                r["id"],
                r["name"][:28],
                row.get("mid_thr"),
                row.get("mid_pct"),
                o.get("mid_pct"),
                row.get("modules"),
            ),
            flush=True,
        )
    res["corrected"] = cor
    with open(os.path.join(HERE, "results.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print("\n" + corrected_table(res))
    return 0


def corrected_table(res):
    cor = res["corrected"]
    out = []
    P = out.append
    P("## Corrected (task 504)\n")
    P("| check | this code | committed | difference |\n|---|---|---|---|")
    P(
        "| Bomen, mud %% of hours worked (07-18, NSW holidays off but Easter; settled threshold 0.293; ERA5 weather), "
        "rerun by --corrected | %.2f | %.2f | %+.2f |"
        % (
            cor["checks"]["bomen"]["mid_pct"],
            BOMEN_SHARE,
            cor["checks"]["bomen"]["mid_pct"] - BOMEN_SHARE,
        )
    )
    P(
        "\nCorrected chain: threshold = the plant's real-soil limit moisture by volume (unmapped) %+.3f m3/m3 (the mean "
        "bias of ERA5-Land 0-7 cm over %d in-situ stations, insitu.py).\n"
        % (cor["bias"], cor["stations"])
    )
    P(
        "| # | plant | state | group | USCS | limit theta (real soil) | threshold 492 -> corrected (low/high) | mud % "
        "of hours worked 492 -> corrected (low-high) | modules a day 492 -> corrected |"
    )
    P("|---|---|---|---|---|---|---|---|---|")
    rows = sorted(
        cor["plants"].values(),
        key=lambda r: (r["group"] != "midwest", r["group"], r["country"], r["draw"]),
    )
    for r in rows:
        if "mid_pct" not in r:
            P(
                "| %s %s | %s | %s | %s | %s (rule %s; %s) | - | - | no relation | - |"
                % (
                    r["country"],
                    r["draw"],
                    r["name"],
                    r["state"],
                    r["group"],
                    r["uscs"],
                    r.get("uscs_rule"),
                    r.get("log", ""),
                )
            )
            continue
        P(
            "| %s %s | %s | %s | %s | %s%s | %.3f | %s -> %.3f (%.3f/%.3f) | %s -> **%.2f** (%.2f-%.2f) | %s -> %.1f |"
            % (
                r["country"],
                r["draw"],
                r["name"],
                r["state"],
                r["group"],
                r["uscs"],
                " (rule %s; %s)" % (r["uscs_rule"], r["log"]) if r.get("uscs_rule") else "",
                r["theta_limit"],
                "%.3f" % r["was_thr"] if r.get("was_thr") else "-",
                r["mid_thr"],
                r["low_thr"],
                r["high_thr"],
                "%.2f" % r["was_pct"] if r.get("was_pct") is not None else "-",
                r["mid_pct"],
                r["low_pct"],
                r["high_pct"],
                r.get("was_modules", "-"),
                r["modules"],
            )
        )
    for label, groups in (
        (
            "corrected: the Midwest group by the corrected chain%s"
            % (", AU by logged classes" if any(r["group"] == "au_bore" for r in rows) else ""),
            ("midwest", "au_bore"),
        ),
        (
            "sensitivity, out of the check's range and not a result: every US draw by the corrected "
            "chain (the unmapped limit holds only where ERA5-Land's texture class fits the topsoil, as "
            "at the checked silt loams and loams; at sands in a fine class it overstates, at clays in a "
            "coarse or medium class it understates)%s"
            % (", AU by logged classes" if any(r["group"] == "au_bore" for r in rows) else ""),
            ("midwest", "us_other", "au_bore"),
        ),
    ):
        new = []
        for o in res["plants"]:
            c = cor["plants"].get(o["id"])
            if c and c["group"] in groups:
                n = dict(
                    o,
                    **{
                        k: c[k]
                        for k in ("mid_pct", "low_pct", "high_pct", "mid_thr", "modules")
                        if k in c
                    },
                )
                if "mid_pct" not in c:
                    n.pop("mid_pct", None)
                n["below_wp"] = False if c["group"] != "au_bore" else o.get("below_wp")
                new.append(n)
            else:
                new.append(o)
        P("\n### %s\n" % label)
        P(summary(dict(res, plants=new)))
    return "\n".join(out)


def main(argv):
    if argv and argv[0] == "--table":
        res = json.load(open(os.path.join(HERE, "results.json")))
        print(checks(res) + "\n\n" + table(res) + "\n\n" + summary(res))
        if "corrected" in res:
            print("\n" + corrected_table(res))
        return 0
    if argv and argv[0] == "--corrected":
        return corrected(argv[1:])
    data = argv[0] if argv else os.path.join(tempfile.gettempdir(), "site-typical-era5")
    pause = float(os.environ.get("TYPICAL_PAUSE", "45"))
    os.makedirs(data, exist_ok=True)
    os.makedirs(os.path.join(HERE, "sites"), exist_ok=True)
    soil = json.load(open(os.path.join(HERE, "soil.json")))
    slt = json.load(open(os.path.join(HERE, "era5_slt.json")))
    pts = {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, "au_points.csv")))}
    plants = list(csv.DictReader(open(os.path.join(HERE, "sample.csv"))))
    res = {"plants": [], "checks": {}}

    def get(key, site):
        u1, u2 = urls(site)
        e, s = os.path.join(data, key + ".era5.json"), os.path.join(data, key + ".sm.json")
        fetch(u1, e, pause)
        fetch(u2, s, pause)
        return e, s

    # the checks first: Bomen at the settled threshold, Fifth Standard by its committed site file
    bomen_row = dict(
        country="AU",
        draw=0,
        id="AU-BOMENSF1",
        name="Bomen Solar Farm",
        state="NSW1",
        mw="121.0",
        year="2020-11",
        source=pts["AU-BOMENSF1"]["source"],
        step_mw=0,
    )
    pb = (float(pts["AU-BOMENSF1"]["lat"]), float(pts["AU-BOMENSF1"]["lon"]))
    sb = site_file(bomen_row, soil["AU-BOMENSF1"], pb)
    path = os.path.join(HERE, "sites", "AU-BOMENSF1.json")
    rule = dict(sb["soil"])
    sb["soil"].update(
        {
            "uscs": {
                "value": "CL",
                "basis": "published",
                "source": "reference_site.json mud_days (S32)",
            },
            "era5_land_texture": {
                "value": "medium",
                "basis": "derived",
                "source": "tasks 466, 469",
            },
        }
    )
    json.dump(sb, open(path, "w"), indent=1)
    e, s = get("AU-BOMENSF1", sb)
    b, _ = run_b5(path, e, s, threshold=BOMEN)  # like the sample: 07-18 every day, no holiday off
    b["modules"] = model(b["hours_weather"], b["mid_pct"])[0]
    res["checks"]["bomen_everyday"] = b
    cal = json.loads(json.dumps(sb))  # the check: the reference's calendar, its NSW holidays off
    cal["operations"]["hours_a_day"]["holidays"] = {
        "value": NSW,
        "basis": "published",
        "source": "site/weather/weather.py holidays()",
    }
    cal["operations"]["hours_a_day"]["windows"]["reference-hours"].update(
        holidays_off=True,
        label="the reference's hours: 07:00-18:00 every day, NSW public holidays off but Easter's four",
    )
    json.dump(cal, open(path, "w"), indent=1)
    res["checks"]["bomen"], _ = run_b5(path, e, s, threshold=BOMEN)
    sb["soil"] = rule
    tex, top, how = texture(s, slt["AU-BOMENSF1"]["slt"])
    sb["soil"]["era5_land_texture"] = {"value": tex, "basis": "derived", "source": how}
    json.dump(sb, open(path, "w"), indent=1)
    rb = dict(
        uscs=rule["uscs"]["value"],
        texture=rule["texture"]["value"],
        relation=relation(rule["uscs"]["value"]),
    )
    if rb["relation"] == "ok":
        x, _ = run_b5(path, e, s)
        rb.update(x)
    res["checks"]["bomen_rule"] = rb
    f5 = os.path.join(TREE, "site", "sites", "fifth_standard.json")
    e, s = get("US-404664", json.load(open(f5)))
    res["checks"]["fifth"], _ = run_b5(f5, e, s)
    import site_inputs

    ref = site_inputs.read(TREE)
    m, h, ver = model(
        site_inputs.value(ref["site"]["operations"], "hours_a_day"),
        100 * site_inputs.value(ref["site"]["operations"], "mud_days"),
    )
    res["reference"] = dict(modules=m, hours=h, version=ver, commit=ref.get("commit"))
    print(checks(res), flush=True)
    for r in plants:
        pt = (
            (float(r["lat"]), float(r["lon"]))
            if r["country"] == "US"
            else (float(pts[r["id"]]["lat"]), float(pts[r["id"]]["lon"]))
        )
        so = soil[r["id"]]
        sf = site_file(r, so, pt)
        e, s = get(r["id"], sf)
        row = dict(
            r,
            lat=pt[0],
            lon=pt[1],
            step_mw=float(r["step_mw"]),
            soil_source=(
                "SSURGO %s, %s, %s" % (so.get("map_unit"), so.get("component"), so.get("horizon"))
                if r["country"] == "US"
                else "SLGA 0-5 cm at the point; class by the AU rule"
            ),
        )
        if "soil" in sf:
            tex, top, how = texture(s, slt[r["id"]]["slt"])
            sf["soil"]["era5_land_texture"] = {"value": tex, "basis": "derived", "source": how}
            row.update(
                uscs=sf["soil"]["uscs"]["value"],
                texture=sf["soil"]["texture"]["value"],
                era5_class=tex,
                relation=relation(sf["soil"]["uscs"]["value"]),
            )
        else:
            row.update(uscs="-", texture="-", era5_class="-", relation=so.get("status"))
        path = os.path.join(HERE, "sites", r["id"] + ".json")
        if row["relation"] != "ok":
            sf_run = dict(sf)
            sf_run.pop("soil", None)
            json.dump(sf, open(path, "w"), indent=1)
            tmp = path + ".tmp"
            json.dump(sf_run, open(tmp, "w"), indent=1)
            x, _ = run_b5(tmp, e, None)
            os.remove(tmp)
        else:
            json.dump(sf, open(path, "w"), indent=1)
            x, _ = run_b5(path, e, s)
            c = era5_site.mud_threshold(sf["soil"])
            row.update(
                mc_limit=round(c["mc"], 1),
                theta_limit=round(c["theta"], 3),
                wp=round(c["wp"], 3),
                fc=round(c["fc"], 3),
                below_wp=c["theta"] < c["wp"],
            )
        row.update(x)
        if row["relation"] == "gravel":
            row.update(
                mid_pct=0.0,
                low_pct=0.0,
                high_pct=0.0,
                mid_thr=float("nan"),
                low_thr=float("nan"),
                high_thr=float("nan"),
            )
        if "mid_pct" in row:
            row["modules"], row["hours"], _ = model(row["hours_weather"], row["mid_pct"])
        else:
            row["modules_no_mud"], row["hours"], _ = model(row["hours_weather"], 0.0)
        res["plants"].append(row)
        print(
            "%s %s %s %s mud %s modules %s"
            % (
                r["id"],
                r["name"][:30],
                row["uscs"],
                row["era5_class"],
                row.get("mid_pct"),
                row.get("modules"),
            ),
            flush=True,
        )
    with open(os.path.join(HERE, "results.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print("\n" + table(res) + "\n\n" + summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
