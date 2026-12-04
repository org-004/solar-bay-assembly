"""Two-stage variant: python3 two_stage.py SRC NAME OFFSET2 [alo ahi blo bhi]"""
import json, sys
src, name, off = sys.argv[1], sys.argv[2], float(sys.argv[3])
L = json.load(open(src)); L['name'] = name
st = L['staging']['stages']
s1 = dict(st[0]); s1.update(rails='0-4', modules='0-3')
s2 = dict(st[-1]); s2.update(name='2', tube_offset_m=off, rails='5-9', modules='4-8')
L['staging']['stages'] = [s1, s2]
L.pop('order', None)
arms = {a['name']: a for a in L['arms']}
for k in ('rail_set', 'module_set'):
    arms['module_arm']['stops'].pop(k, None)
if len(sys.argv) > 4:
    lims = [float(x) for x in sys.argv[4:8]]
    for arm, (lo, hi) in (('pin_arm_a', lims[0:2]), ('pin_arm_b', lims[2:4])):
        t = arms[arm]['track']; t['lo'], t['hi'] = lo, hi
        t['beam']['size'][1] = hi - lo + 0.45; t['beam']['pos'][1] = (hi + lo) / 2
json.dump(L, open(name + '.json', 'w'), indent=1)
