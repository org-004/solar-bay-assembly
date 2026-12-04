"""Critical path of a --steps CSV under the b9927f6 time model (general branch of PhaseTime)."""
import csv, re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import model
PROC = {'take rail': 2, 'set rail': 3, 'bolt rail': 6, 'take module': 2, 'set module': 3,
        'take a pin magazine': 4, 'locate': 3, 'pin': 2, 'swage': 3}
def proc_of(what):
    for k, v in PROC.items():
        if what.startswith(k): return v
    return 0.0
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r.get('what')]
st, fixed = model.stages_of(rows)
for si, srows in enumerate(st):
    # rebuild pieces with labels, as model.stage_time does
    pend = {}; rails = []; mods = []; ru = {}; mu = {}; seen_back = False
    for r in srows:
        w, arm, t = r['what'], r['arm'], float(r['time_s'])
        if w in ('tube in', 'clamp', 'release', 'bay out'): print('  stage %d %s %.2f' % (si+1, w, t)); continue
        if w == 'back to wait' or (w == 'tool change' and seen_back):
            seen_back = True; continue
        if w == 'tool change': pend[arm] = pend.get(arm, 0) + t; continue
        tc = pend.pop(arm, 0.0); p = proc_of(w)
        lab = dict(what=w, arm=arm, t=t + tc, proc=p, tc=tc, move=t - p)
        m = re.match(r'(take|set|bolt) rail (\d+)', w)
        if m:
            lab.update(unit=ru.setdefault(int(m.group(2)), len(ru)), lead=m.group(1) != 'bolt', set=m.group(1) == 'set', magazine=False); rails.append(lab); continue
        m = re.match(r'(take|set) module (\d+)', w)
        if m:
            lab.update(unit=mu.setdefault(int(m.group(2)), len(mu)), lead=True, set=m.group(1) == 'set', magazine=False); mods.append(lab); continue
        if w == 'take a pin magazine':
            lab.update(unit=None, lead=False, set=False, magazine=True); mods.append(lab); continue
        m = re.match(r'(locate|pin|swage) (\d+)/(\d+)', w)
        lab.update(unit=mu[int(m.group(2))], lead=False, set=False, magazine=False); mods.append(lab)
    for i, p in enumerate(mods):
        if p['magazine']:
            nxt = [q for q in mods[i+1:] if q['arm'] == p['arm'] and not q['lead'] and not q['magazine']]
            p['unit'] = nxt[0]['unit'] if nxt else 0
    for name, pieces, units in (('rails', rails, len(ru)), ('modules', mods, len(mu))):
        free = {}; lead_end = [0.0] * units; lead_by = [None] * units; last = {}
        for p in pieces:
            s = free.get(p['arm'], 0.0); why = last.get(p['arm'])
            if not p['lead'] and lead_end[p['unit']] > s: s, why = lead_end[p['unit']], lead_by[p['unit']]
            if p['set'] and p['unit'] > 0 and lead_end[p['unit'] - 1] > s: s, why = lead_end[p['unit'] - 1], lead_by[p['unit'] - 1]
            p['start'], p['end'], p['why'] = s, s + p['t'], why
            free[p['arm']] = p['end']; last[p['arm']] = p
            if p['lead'] and p['end'] >= lead_end[p['unit']]: lead_end[p['unit']], lead_by[p['unit']] = p['end'], p
        endp = max(pieces, key=lambda q: q['end'])
        chain = []; q = endp
        while q is not None: chain.append(q); q = q['why']
        chain.reverse()
        P = sum(c['proc'] for c in chain); T = sum(c['tc'] for c in chain); Mv = sum(c['move'] for c in chain)
        print('stage %d %-7s %.2f s = process %.1f + moves %.2f + tool changes %.1f; chain: %s' % (
            si + 1, name, endp['end'], P, Mv, T,
            ' > '.join('%s[%s %.2f]' % (c['what'], c['arm'].replace('pin_arm_', 'P').replace('module_arm', 'M'), c['t']) for c in chain)))
    back = [ (r['arm'], float(r['time_s'])) for r in srows if r['what'] == 'back to wait']
    print('stage %d back to wait %s' % (si + 1, back))
print('transfers', fixed)
