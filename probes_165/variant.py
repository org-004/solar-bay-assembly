"""Write a variant of a layout: python3 variant.py SRC NAME key=value ...
split=rail|side|module : hole division between pin_arm_a and pin_arm_b
tc=S : both pin arms' tool_change_s ; alo/ahi/blo/bhi : track limits
bolts_a=LIST bolts_b=LIST : strap bolt division"""
import json, sys
src, name = sys.argv[1], sys.argv[2]
kw = dict(a.split('=', 1) for a in sys.argv[3:])
L = json.load(open(src)); L['name'] = name
arms = {a['name']: a for a in L['arms']}
def holes(sel):
    return ','.join(str(4*m+i) for m in range(9) for i in range(4) if sel(m, i))
split = kw.get('split')
if split:
    if split == 'rail': A = lambda m, i: i in (0, 1)
    elif split == 'side': A = lambda m, i: i in (0, 2)
    elif split == 'side2': A = lambda m, i: i in (0, 3)
    else: raise SystemExit(split)
    for w in L['work']:
        if w['kind'] in ('locate', 'pin', 'swage'):
            w['points'] = holes(A) if w['arm'] == 'pin_arm_a' else holes(lambda m, i: not A(m, i))
for k, arm, end in (('alo', 'pin_arm_a', 'lo'), ('ahi', 'pin_arm_a', 'hi'), ('blo', 'pin_arm_b', 'lo'), ('bhi', 'pin_arm_b', 'hi')):
    if k in kw:
        t = arms[arm]['track']; t[end] = float(kw[k])
        lo, hi = t['lo'], t['hi']; b = t['beam']
        b['size'][1] = hi - lo + 0.45; b['pos'][1] = (hi + lo) / 2
if 'tc' in kw:
    for a in ('pin_arm_a', 'pin_arm_b'): arms[a]['tool_change_s'] = float(kw['tc'])
for k, arm in (('bolts_a', 'pin_arm_a'), ('bolts_b', 'pin_arm_b')):
    if k in kw:
        for w in L['work']:
            if w['kind'] == 'strap_bolt' and w['arm'] == arm: w['points'] = kw[k]
L['work'] = [w for w in L['work'] if w.get('points') not in ('',)]
json.dump(L, open(name + '.json', 'w'), indent=1)
