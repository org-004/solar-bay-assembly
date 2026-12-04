"""Re-implementation of the b9927f6 checker's time model (src/layout_check.cc
TimeRows/PhaseTime/SideBySide, src/layout_stages.cc stage sum) over a --steps CSV."""
import csv, re, sys

def side_by_side(lead, follow):
    n = min(len(lead), len(follow)); best = before = 0.0; after = sum(follow)
    for k in range(n):
        before += lead[k]; best = max(best, before + after); after -= follow[k]
    return best

def phase_time(pieces, units, narms):
    # pieces: dicts arm, unit, lead, magazine, set, t (in step order)
    lead = {}; follow = {}; hl = set(); hf = set()
    for p in pieces:
        d = lead if p['lead'] else follow
        d.setdefault(p['arm'], [0.0]*units)[p['unit']] += p['t']
        (hl if p['lead'] else hf).add(p['arm'])
    arms = hl | hf
    if len(arms) <= 1:
        return sum(p['t'] for p in pieces)
    if len(arms) == 2 and len(hl) == 1 and len(hf) == 1 and hl != hf:
        return side_by_side(lead[next(iter(hl))], follow[next(iter(hf))])
    free = {}; lead_end = [0.0]*units
    for p in pieces:
        s = free.get(p['arm'], 0.0)
        if not p['lead']: s = max(s, lead_end[p['unit']])
        if p['set'] and p['unit'] > 0: s = max(s, lead_end[p['unit']-1])
        e = s + p['t']; free[p['arm']] = e
        if p['lead']: lead_end[p['unit']] = max(lead_end[p['unit']], e)
    return max(free.values())

def stages_of(rows):
    """Split the step rows into stages at 'move the tube'."""
    st = [[]]; fixed = []
    for r in rows:
        if r['what'].startswith('move the tube'):
            fixed.append(float(r['time_s'])); st.append([])
        else:
            st[-1].append(r)
    return st, fixed

def stage_time(rows):
    tube = sum(float(r['time_s']) for r in rows if r['what'] in ('tube in', 'clamp'))
    ro = sum(float(r['time_s']) for r in rows if r['what'] in ('release', 'bay out'))
    back = {}
    rails, mods = [], []
    rail_units, mod_units = {}, {}
    pend = {}  # tool change time pending per arm
    phase = 'rails'
    seen_back = False
    for r in rows:
        w, arm, t = r['what'], r['arm'], float(r['time_s'])
        if w in ('tube in', 'clamp', 'release', 'bay out'): continue
        if w == 'back to wait' or (w == 'tool change' and seen_back):
            seen_back = True; back[arm] = back.get(arm, 0.0) + t; continue
        if w == 'tool change':
            pend[arm] = pend.get(arm, 0.0) + t; continue
        m = re.match(r'(take|set|bolt) rail (\d+)', w)
        if m:
            k = int(m.group(2)); u = rail_units.setdefault(k, len(rail_units))
            rails.append(dict(arm=arm, unit=u, lead=m.group(1) != 'bolt', magazine=False,
                              set=m.group(1) == 'set', t=t + pend.pop(arm, 0.0)))
            continue
        m = re.match(r'(take|set) module (\d+)', w)
        if m:
            k = int(m.group(2)); u = mod_units.setdefault(k, len(mod_units))
            mods.append(dict(arm=arm, unit=u, lead=True, magazine=False, set=m.group(1) == 'set',
                             t=t + pend.pop(arm, 0.0)))
            continue
        if w == 'take a pin magazine':
            mods.append(dict(arm=arm, unit=None, lead=False, magazine=True, set=False,
                             t=t + pend.pop(arm, 0.0)))
            continue
        m = re.match(r'(locate|pin|swage) (\d+)/(\d+)', w)
        if m:
            u = mod_units[int(m.group(2))]
            mods.append(dict(arm=arm, unit=u, lead=False, magazine=False, set=False,
                             t=t + pend.pop(arm, 0.0)))
            continue
        raise ValueError(w)
    # a magazine is counted with the unit of the arm's next hole (unit 0 if none)
    for i, p in enumerate(mods):
        if p['magazine']:
            nxt = [q for q in mods[i+1:] if q['arm'] == p['arm'] and not q['lead'] and not q['magazine']]
            p['unit'] = nxt[0]['unit'] if nxt else 0
    R = phase_time(rails, len(rail_units), 9)
    M = phase_time(mods, len(mod_units), 9)
    end = max(ro, max(back.values()) if back else 0.0)
    return tube, R, M, end

def bay_time(path):
    rows = [r for r in csv.DictReader(l for l in open(path) if not l.startswith(('#', 'time,', 'reach', 'clearance')))]
    rows = [r for r in rows if r.get('what')]
    st, fixed = stages_of(rows)
    total = sum(fixed); out = []
    for s in st:
        tube, R, M, end = stage_time(s)
        out.append((tube, R, M, end)); total += tube + R + M + end
    return total, out, fixed

if __name__ == '__main__':
    for p in sys.argv[1:]:
        tot, out, fixed = bay_time(p)
        print(p, '%.2f' % tot, ['tube %.1f rails %.1f modules %.1f end %.1f' % o for o in out], fixed)
