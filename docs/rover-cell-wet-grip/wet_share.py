"""The share of module takes on wet glass at the reference site (task 471, R1). Stdlib only.

    python3 -I wet_share.py --url                  the Open-Meteo archive URL (ERA5, Bomen's grid point)
    python3 -I wet_share.py ERA5_JSON              print the table (wet_share.md's)
    python3 -I wet_share.py ERA5_JSON --write      write wet_share.md beside this script
    python3 -I wet_share.py ERA5_JSON --check      exit 1 unless wet_share.md is what the data give
    wet_share.sh [DATA_DIR] fetches the data (4.7 MB, ~10 s) and runs --check.

The hours: 2015-2024, 07:00-18:00 local (Australia/Sydney) every day (the reference window, site/README.md),
less the hours the cell stops for weather at the reference's limits (gust over 12 m/s, rain over 1 mm in the
hour, air over 35 degC, a thunder hour and the next: site/weather/era5_site.py). Takes are spread evenly over the
hours worked, so the share of takes is the share of worked hours.

Where the glass is. A module arm takes the front module of a pallet of 36 standing on their long edges, frames
touching (library parts.md). The glass it grips was, until the previous take (about 30 s before), facing the
back of the module in front of it across the frame's 30 mm: no sky above it, no rain on it. So the glass is wet
at the take only by what reaches it in the open in those seconds or what it brings with it:

  W1 drizzle: ERA5 precipitation of at least 0.1 mm in the hour (its resolution) and at most 1 mm (above that the
     cell stops). The exposed face is taken as wet for the whole hour (ours, conservative: a vertical face in
     drizzle catches drops; nothing says how many). Under a roof over the pallets: none reach it (ours).
  W2 sweat: the stack's glass colder than the air's dew point when it is uncovered (condensation onto a sheet
     at T_c whenever p_sat(T_d) > p_sat(T_c): Vuollekoski et al. 2015, HESS 19:601, eq. 8; the cargo-sweat rule).
     The stack follows the air with a lag: dT_s/dt = (T_a - T_s) / tau, tau = C / (h A), with C the modules'
     heat capacity (32.4 kg each at 850 J/kg K: glass ~840, aluminium ~900; derived), A the stack's outer area
     (front, back and four edge faces of the 2,382 x 1,134 modules at 32 mm each; derived) and h the convective
     coefficient of Richards (2009) as Vuollekoski eq. 5, 5.9 + 4.1 u (511+294)/(511+T_a) W/m2K, u the wind at
     2 m from ERA5's 10 m wind by the log profile (z0 0.03 m, open farmland; ours). A pallet half used (18
     modules) is the mean over a pallet's life. A roof does not change it: the stack's lag is to the air.
  W0 dew on glass in the open (not a take's case: the front module of a pallet left open overnight is 1 take in
     36; printed for comparison with the 0.15 of task 419, which assumed it): the energy balance of
     Vuollekoski 2015 eqs. 1-5 and 8 with evaporation allowed (a wet sheet dries when T_c > T_d), for a 1 m2 sheet
     of module (12.0 kg at 850 J/kg K, emissivity 0.9), vertical (half its view to the sky, half to the ground
     at the air's temperature), with the sky's long-wave from ERA5's air temperature, dew point and cloud cover:
     clear-sky emissivity 1.24 (e/T)^(1/7) (Brutsaert 1975, WRR 11:742) times (1 + 0.22 N^2) (Bolz 1949), and
     ERA5's short-wave on half of it. Wet while more than 1 g/m2 lies on it (ours). Under a roof the sky is the
     roof's underside at the air's temperature: no radiative cooling, no dew.
"""

import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wet_share.md")
LAT, LON = -35.06, 147.42  # the reference's grid point (site/weather/weather.sh)
YEARS = (2015, 2024)
VARS = (
    "temperature_2m,dew_point_2m,precipitation,cloud_cover,wind_speed_10m,wind_gusts_10m,"
    "shortwave_radiation,weather_code"
)
TZ = ZoneInfo("Australia/Sydney")
WINDOW = (7, 18)
LIMITS = dict(gust=12.0, rain=1.0, heat=35.0)
DRIZZLE_MM = 0.1
MODULE_KG, C_MODULE = 32.4, 850.0
L, W, PITCH = 2.382, 1.134, 0.032
SIGMA = 5.670e-8


def url():
    return (
        "https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%d-12-31"
        "&end_date=%d-01-01&hourly=%s&wind_speed_unit=ms&timezone=GMT&models=era5"
        % (LAT, LON, YEARS[0] - 1, YEARS[1] + 1, VARS)
    )


def psat(t):  # Pa, over water (Magnus, Alduchov and Eskridge 1996)
    return 610.94 * math.exp(17.625 * t / (t + 243.04))


def u2(u10):  # the log profile, z0 0.03 m
    z0 = 0.03
    return u10 * math.log((2 + z0) / z0) / math.log((10 + z0) / z0)


def h_conv(u, ta):  # Richards 2009 as Vuollekoski 2015 eq. 5, W/m2K
    return 5.9 + 4.1 * u * (511 + 294) / (511 + ta)


def stack_tau(u, ta, modules=18):
    c = modules * MODULE_KG * C_MODULE
    a = 2 * L * W + 2 * (L + W) * modules * PITCH
    return c / (h_conv(u, ta) * a)


def load(path):
    e = json.load(open(path))["hourly"]
    rows = []
    for i, ts in enumerate(e["time"]):
        # Open-Meteo's hourly value at T is for the hour ending at T: keyed T - 1 h (site/weather/load.py).
        t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(hours=1)
        code = e["weather_code"][i]
        rows.append(
            dict(
                t=t,
                ta=e["temperature_2m"][i],
                td=e["dew_point_2m"][i],
                rain=e["precipitation"][i] or 0.0,
                cloud=(e["cloud_cover"][i] or 0.0) / 100.0,
                u10=e["wind_speed_10m"][i] or 0.0,
                gust=e["wind_gusts_10m"][i] or 0.0,
                sw=e["shortwave_radiation"][i] or 0.0,
                ts=code is not None and 95 <= code <= 99,
            )
        )
    return rows


def stopped(r, prev):
    return (
        r["ta"] > LIMITS["heat"]
        or r["gust"] > LIMITS["gust"]
        or r["rain"] > LIMITS["rain"]
        or r["ts"]
        or (prev is not None and prev["ts"])
    )


def sky_lw(ta, td, n):
    e = psat(td) / 100.0  # hPa
    tk = ta + 273.15
    eps = min(1.0, 1.24 * (e / tk) ** (1.0 / 7.0) * (1 + 0.22 * n * n))
    return eps * SIGMA * tk**4


def simulate(rows, tau_scale=1.0, roof=False):
    """Per hour: (stack temperature at the hour's middle, open glass's dew in g/m2 at its end)."""
    ts = rows[0]["ta"]
    tc, dew = rows[0]["ta"], 0.0
    mc = 12.0 * C_MODULE  # J/K per m2 of module
    out = []
    dt = 60.0
    for k, r in enumerate(rows):
        nxt = rows[k + 1] if k + 1 < len(rows) else r
        mid_ts = None
        for s in range(60):
            f = (s + 0.5) / 60.0
            ta = r["ta"] + (nxt["ta"] - r["ta"]) * f
            td = r["td"] + (nxt["td"] - r["td"]) * f
            u = u2(r["u10"])
            tau = stack_tau(u, ta) * tau_scale
            ts += (ta - ts) * (1 - math.exp(-dt / tau))
            if s == 30:
                mid_ts = ts
            # The open vertical sheet (W0).
            h = h_conv(u, ta)
            sigma_t4 = SIGMA * (ta + 273.15) ** 4
            lw_in = sigma_t4
            if not roof:
                lw_in = 0.5 * sky_lw(ta, td, r["cloud"]) + 0.5 * sigma_t4
            sw = 0.0 if roof else 0.5 * r["sw"]
            k_m = 0.622 * h / (1005.0 * 101325.0)
            cond = k_m * (psat(td) - psat(tc))  # kg/m2 s; < 0: drying
            if cond < 0 and dew <= 0:
                cond = 0.0
            p = (
                0.9 * sw
                + 0.9 * lw_in
                - 0.9 * SIGMA * (tc + 273.15) ** 4
                + h * (ta - tc)
                + 2.45e6 * cond
            )
            # One side faces out; the other (the next module's back) is taken at the sheet's own temperature.
            tc += p * dt / (mc + 4186.0 * dew / 1000.0)
            dew = max(0.0, dew + cond * dt * 1000.0)
        out.append((mid_ts, dew))
    return out


def shares(rows, tau_scale=1.0, sweat_margin=0.0):
    sim = simulate(rows, tau_scale)
    lo = datetime(YEARS[0], 1, 1, tzinfo=TZ)
    hi = datetime(YEARS[1] + 1, 1, 1, tzinfo=TZ)
    n = dict(hours=0, drizzle=0, sweat=0, sweat_dry=0, wet=0, wet_roof=0, dew_open=0)
    by_month = [[0, 0, 0] for _ in range(12)]
    for k, r in enumerate(rows):
        lt = r["t"].astimezone(TZ)
        if not (lo <= lt < hi) or not (WINDOW[0] <= lt.hour < WINDOW[1]):
            continue
        if stopped(r, rows[k - 1] if k else None):
            continue
        n["hours"] += 1
        drizzle = r["rain"] >= DRIZZLE_MM
        td = r["td"] + 0.5 * ((rows[k + 1]["td"] if k + 1 < len(rows) else r["td"]) - r["td"])
        sweat = sim[k][0] < td - sweat_margin
        n["drizzle"] += drizzle
        n["sweat"] += sweat
        n["wet"] += drizzle or sweat
        n["wet_roof"] += sweat
        n["dew_open"] += sim[k][1] > 1.0
        m = by_month[lt.month - 1]
        m[0] += 1
        m[1] += drizzle or sweat
        m[2] += sweat
    return n, by_month


def table(rows):
    n, months = shares(rows)
    pct = lambda a, b: 100.0 * a / b
    lines = [
        "# Wet glass at the take, the reference site (task 471, R1)",
        "",
        "Written by `python3 -I docs/rover-cell-wet-grip/wet_share.py ERA5_JSON --write` (`wet_share.sh` fetches",
        "the data and checks). ERA5 at %.2f, %.2f (Open-Meteo archive), %d-%d, 07-18 local every day, hours the"
        % (LAT, LON, YEARS[0], YEARS[1]),
        "cell stops for weather left out. Rules in the script's header.",
        "",
        "| | hours | share of takes |",
        "|---|---|---|",
        "| hours worked | %d | |" % n["hours"],
        "| W1 drizzle (0.1-1 mm in the hour) | %d | %.2f %% |"
        % (n["drizzle"], pct(n["drizzle"], n["hours"])),
        "| W2 sweat (stack below the air's dew point) | %d | %.2f %% |"
        % (n["sweat"], pct(n["sweat"], n["hours"])),
        "| **wet, no roof (W1 or W2)** | %d | **%.2f %%** |"
        % (n["wet"], pct(n["wet"], n["hours"])),
        "| **wet, roof over the pallets (W2)** | %d | **%.2f %%** |"
        % (n["wet_roof"], pct(n["wet_roof"], n["hours"])),
        "| W0 dew on open vertical glass (not a take's case) | %d | %.2f %% |"
        % (n["dew_open"], pct(n["dew_open"], n["hours"])),
        "",
        "Sensitivity (share of takes wet, no roof / roof):",
        "",
        "| case | no roof | roof |",
        "|---|---|---|",
    ]
    for label, kw in (
        ("stack lag tau x 0.5", dict(tau_scale=0.5)),
        ("stack lag tau x 2", dict(tau_scale=2.0)),
        ("sweat only 0.5 K below the dew point", dict(sweat_margin=0.5)),
    ):
        m, _ = shares(rows, **kw)
        lines.append(
            "| %s | %.2f %% | %.2f %% |"
            % (label, pct(m["wet"], m["hours"]), pct(m["wet_roof"], m["hours"]))
        )
    lines += [
        "",
        "By month (no roof / roof):",
        "",
        "| month | hours | wet | sweat |",
        "|---|---|---|---|",
    ]
    for i, (h, w, s) in enumerate(months):
        lines.append(
            "| %s | %d | %.1f %% | %.1f %% |"
            % (
                "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[i],
                h,
                pct(w, h),
                pct(s, h),
            )
        )
    return "\n".join(lines) + "\n"


def main(argv):
    if argv and argv[0] == "--url":
        print(url())
        return 0
    text = table(load(argv[0]))
    if "--write" in argv:
        open(OUT, "w").write(text)
        print("wet_share.py: wrote %s" % OUT)
    elif "--check" in argv:
        ok = os.path.exists(OUT) and open(OUT).read() == text
        print(
            "wet_share.py: %s"
            % ("check ok" if ok else "check FAILED: wet_share.md differs from the data")
        )
        return 0 if ok else 1
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
