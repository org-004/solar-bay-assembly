import sys, json, io, contextlib
WPY, HOURS, SM, THR = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
sys.argv = [WPY, HOURS]; g = {'__file__': WPY, '__name__': 'wp'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(WPY).read(), WPY, 'exec'), g)
d = json.load(open(SM))['hourly']; sm = {t[:13]: a for t, a in zip(d['time'], d['soil_moisture_0_to_7cm'])}
ww = [r for r in g['rows'] if r['work']]; out = []
for m in range(12):
    x = [r for r in ww if r['m'] == m]; worked = [r for r in x if not g['stopped'](r)]
    out.append(round(100 * sum(1 for r in worked if sm[r['t'].strftime('%Y-%m-%dT%H')] > THR) / len(worked), 1))
print(THR, out)
