"""site_clock.py: the clock and the daylight of a site record (task 334).

The model counts working seconds only (day d holds [d H, (d+1) H), H = hours_a_day x 3600; the
site stands still between days). The record's header carries what maps them to a clock: the
hour a working day starts (`work_starts_h`, ours) and, one `day` line a day, the date and the
hours of sunrise and sunset at the site's latitude (local solar time; the equation of time and
the time zone are left out, a few minutes). The recordings read these; they compute nothing.
"""

import datetime
import math


def sun_hours(latitude_deg, date):
    """(sunrise, sunset) in hours of local solar time; the sun's centre 0.833 deg below the
    horizon (refraction and its radius). Polar day or night clamps to (12, 12) or (0, 24)."""
    n = date.timetuple().tm_yday
    decl = math.radians(23.44) * math.sin(2.0 * math.pi * (284 + n) / 365.0)
    lat = math.radians(latitude_deg)
    c = (math.sin(math.radians(-0.833)) - math.sin(lat) * math.sin(decl)) / (
        math.cos(lat) * math.cos(decl)
    )
    c = max(-1.0, min(1.0, c))
    half = math.degrees(math.acos(c)) / 15.0
    return round(12.0 - half, 3), round(12.0 + half, 3)


def days(latitude_deg, start_date, n):
    """The record's `day` lines for working days 0..n-1."""
    d0 = datetime.date.fromisoformat(start_date)
    out = []
    for d in range(n):
        date = d0 + datetime.timedelta(days=d)
        rise, set_ = sun_hours(latitude_deg, date)
        out.append(
            {"type": "day", "day": d, "date": date.isoformat(), "sunrise_h": rise, "sunset_h": set_}
        )
    return out


def clock_of(t, hours_a_day, work_starts_h):
    """Working seconds t -> seconds of the clock from the start of working day 0 (its
    work_starts_h). A time on a day's boundary is that day's end."""
    H = hours_a_day * 3600.0
    d = int(t // H)
    if d > 0 and t == d * H:
        d -= 1
    return d * 86400.0 + (t - d * H)


def working_of(c, hours_a_day):
    """Seconds of the clock -> working seconds (between days, the end of the day before)."""
    H = hours_a_day * 3600.0
    d = int(c // 86400.0)
    s = c - d * 86400.0
    return d * H + min(s, H)


def label(c, work_starts_h):
    """(day from 1, "HH:MM") of clock seconds c."""
    d = int(c // 86400.0)
    h = work_starts_h + (c - d * 86400.0) / 3600.0
    m = int(round(h * 60.0)) % (24 * 60)
    return d + 1, "%02d:%02d" % (m // 60, m % 60)
