"""Weather at a second site from ERA5 alone (task 380), with the reference site's limits. Stdlib only.

    python3 -I era5_site.py --url SITE_FILE                 the Open-Meteo archive URL of the site's ERA5
    python3 -I era5_site.py SITE_FILE ERA5_JSON OUT.md      the tables (era5_site.sh runs both)

SITE_FILE's 'weather' block gives the grid point (latitude_deg, longitude_deg), the years and the local time
zone (IANA; the fetch takes a day either side, so that every local hour of the years is in it); its operations.hours_a_day.windows the working windows (as site/reference_site.json's: the hours
worked each day of the week, Monday first; hours past 24 belong to the day before). A working hour is lost when
any of the reference's proposed limits (task 356, site/weather/weather.py; tasks 358, 376) is passed in it:
  - a gust over 12 m/s at 10 m (ERA5 wind_gusts_10m, the hour's maximum),
  - rain over 1 mm in the hour (ERA5 precipitation),
  - air over 35 degC at 2 m (ERA5 temperature_2m),
  - thunder in the hour or the hour before (ERA5 weather_code 95-99, as Open-Meteo derives it).
Dust, which the reference counts from its station's reports, has no station here and is not counted (ERA5 has
no dust; site/README.md says so). Open-Meteo's hourly values at T are for the hour ending at T: keyed T - 1 h,
as weather/load.py keys them for the reference.

The tables: B1 the weather by month over all hours; B2 the hours each window loses a working day by month;
B3 each window's hours a week, its hours a calendar day, the hours lost a day by cause (each hour put to the
first cause in the order heat, gust, rain, thunder) and the hours worked a day: the site file's hours_a_day of
that window (site/sites_test.py holds them equal).
"""
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LIMITS = dict(gust=12.0, rain=1.0, heat=35.0)
CAUSES = ('heat', 'gust', 'rain', 'thunder')
VARS = 'temperature_2m,precipitation,wind_speed_10m,wind_gusts_10m,weather_code'


def url(site):
    w = site['weather']
    return ('https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=%d-12-31&end_date=%d-01-01'
            '&hourly=%s&wind_speed_unit=ms&timezone=GMT&models=era5' % (
                w['latitude_deg']['value'], w['longitude_deg']['value'], w['years'][0] - 1, w['years'][1] + 1, VARS))


def in_window(w, lt):
    """Whether local time lt is in window w (hours past 24 belong to the day before)."""
    for back in (0, 1):
        d = (lt - timedelta(days=back)).date()
        span = w['days'][d.weekday()]
        if span and span[0] <= lt.hour + 24 * back < span[1]:
            return True
    return False


def cause(r):
    if r['temp'] is not None and r['temp'] > LIMITS['heat']:
        return 'heat'
    if (r['gust'] or 0) > LIMITS['gust']:
        return 'gust'
    if (r['rain'] or 0) > LIMITS['rain']:
        return 'rain'
    if r['ts'] or r['ts_prev']:
        return 'thunder'
    return None


def main(argv):
    if argv[0] == '--url':
        print(url(json.load(open(argv[1]))))
        return 0
    site = json.load(open(argv[0]))
    w = site['weather']
    tz = ZoneInfo(w['timezone'])
    e = json.load(open(argv[1]))['hourly']
    H = {}
    for i, ts in enumerate(e['time']):
        t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(hours=1)
        code = e['weather_code'][i]
        H[t] = dict(gust=e['wind_gusts_10m'][i], rain=e['precipitation'][i], temp=e['temperature_2m'][i],
                    ts=code is not None and 95 <= code <= 99)
    y0, y1 = w['years']
    t, T1 = datetime(y0, 1, 1, tzinfo=tz).astimezone(timezone.utc), datetime(y1 + 1, 1, 1, tzinfo=tz).astimezone(timezone.utc)
    rows, prev = [], False
    while t < T1:
        x = H.get(t)
        if x is None:
            raise SystemExit('era5_site.py: no ERA5 hour %s' % t.isoformat())
        lt = t.astimezone(tz)
        rows.append(dict(x, lt=lt, m=lt.month - 1, ts_prev=prev))
        prev = x['ts']
        t += timedelta(hours=1)
    for r in rows:
        r['cause'] = cause(r)
    ndays = len({r['lt'].date() for r in rows})
    out = []
    P = out.append
    lat, lon = w['latitude_deg']['value'], w['longitude_deg']['value']
    P('# Weather at %s: the hours each working window loses\n' % site['site']['name'].split(',')[0])
    P('Written by `site/weather/era5_site.sh %s` (do not edit) from ERA5 hourly at %s N, %s E (the Open-Meteo '
      'archive, %d-%d, %d hours; local time %s), at the reference site\'s proposed limits: a gust over 12 m/s, '
      'rain over 1 mm/h, over 35 degC, thunder (ERA5 weather code 95-99) in the hour or the hour before. Dust is '
      'not counted: no station here. The working windows are read from the site file '
      '(`operations.hours_a_day.windows`); table B3\'s hours worked a day are the site file\'s, held to it by '
      '`//site:sites_test`.\n' % (argv[0].split('site/', 1)[-1] if 'site/' in argv[0] else argv[0], lat, lon, y0, y1,
                                    len(rows), w['timezone']))
    P('## B1 weather by month, all 24 h (share of hours, %)\n')
    P('| Month | gust>12 | rain>1 | thunder (95-99) | >35 degC | >40 degC | mean max degC |')
    P('|---|---|---|---|---|---|---|')
    for m in list(range(12)) + ['yr']:
        s = [r for r in rows if m == 'yr' or r['m'] == m]
        daily = defaultdict(lambda: -99.0)
        for r in s:
            daily[r['lt'].date()] = max(daily[r['lt'].date()], r['temp'])
        P('| %s | %.1f | %.2f | %.2f | %.1f | %.1f | %.1f |' % (
            MON[m] if m != 'yr' else 'Year', 100 * sum((r['gust'] or 0) > 12 for r in s) / len(s),
            100 * sum((r['rain'] or 0) > 1 for r in s) / len(s), 100 * sum(r['ts'] for r in s) / len(s),
            100 * sum(r['temp'] > 35 for r in s) / len(s), 100 * sum(r['temp'] > 40 for r in s) / len(s),
            sum(daily.values()) / len(daily)))
    wins = site['operations']['hours_a_day']['windows']
    for name, win in wins.items():
        if win.get('holidays_off'):
            raise SystemExit('era5_site.py: window %s: public holidays off is not modelled here' % name)
    sel = {name: [r for r in rows if in_window(win, r['lt'])] for name, win in wins.items()}
    P('\n## B2 working hours lost a day by month, each window (all causes)\n')
    P('| Month | ' + ' | '.join(sel) + ' |')
    P('|' + '---|' * (len(sel) + 1))
    for m in list(range(12)) + ['yr']:
        cells = []
        for name, ww in sel.items():
            s = [r for r in ww if m == 'yr' or r['m'] == m]
            days = len({r['lt'].date() for r in rows if m == 'yr' or r['m'] == m})
            cells.append('%.2f' % (sum(1 for r in s if r['cause']) / days))
        P('| %s | %s |' % (MON[m] if m != 'yr' else 'Year', ' | '.join(cells)))
    P('\n## B3 working windows (%d-%d; every day, no public holiday off)\n' % (y0, y1))
    P('| Window | case | hours a week | window hours a calendar day | lost a day: heat / gust / rain / thunder '
      '| lost to the weather | hours worked a day |')
    P('|---|---|---|---|---|---|---|')
    for name, ww in sel.items():
        win = wins[name]
        open_h = len(ww) / ndays
        by = {c: sum(1 for r in ww if r['cause'] == c) / ndays for c in CAUSES}
        lost = sum(by.values())
        week = sum(s[1] - s[0] for s in win['days'] if s)
        P('| %s | %s | %g | %.3f | %s | %.2f %% | **%.2f** |' % (
            name, win['label'], week, open_h, ' / '.join('%.2f' % by[c] for c in CAUSES), 100 * lost / open_h,
            open_h - lost))
    # B4 (task 408): post-rain days too wet to drive, as the reference's table A5 (site/weather/weather.py): the
    # day's rain the sum of the ERA5 hours over the local calendar day; a rule (mm, n) loses the window's hours of
    # the n days after a day of at least mm that the weather has not already stopped.
    day_rain = {}
    for r in rows:
        day_rain[r['lt'].date()] = day_rain.get(r['lt'].date(), 0.0) + (r['rain'] or 0.0)
    years = y1 - y0 + 1
    P('\n## B4 post-rain days too wet to drive (task 408; ERA5 daily rain; the reference\'s rules)\n')
    P('Days a year with at least 10 mm: %.1f; at least 20 mm: %.1f; rain a year %.0f mm.\n' % (
        sum(v >= 10 for v in day_rain.values()) / years, sum(v >= 20 for v in day_rain.values()) / years,
        sum(day_rain.values()) / years))
    P('| Window | rule | lost to mud, share of the hours worked | hours worked a day after mud |')
    P('|---|---|---|---|')
    for name, ww in sel.items():
        start = wins[name]['work_starts_h']
        worked = sum(1 for r in ww if not r['cause'])
        for rule, (mm, n) in (('low', (20.0, 1)), ('mid', (10.0, 1)), ('high', (10.0, 2))):
            lost = sum(1 for r in ww if not r['cause'] and any(day_rain.get(
                (r['lt'] - timedelta(hours=start)).date() - timedelta(days=k), 0.0) >= mm for k in range(1, n + 1)))
            sh = round(lost / worked, 4)
            P('| %s | %s: at least %g mm, the next %d day%s | **%.2f %%** | %.2f |' % (
                name, rule, mm, n, 's' if n > 1 else '', 100 * sh, (worked / ndays) * (1 - sh)))
    with open(argv[2], 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print('\n'.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
