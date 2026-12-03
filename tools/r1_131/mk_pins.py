# Writes the pin-arm levers of run 131 from rover_cell_v2_ma2.json:
#   follow: the two pin arms follow the tube (staging.stages[].holes): the holes
#           of each stage's last module but the last stage's are worked at the
#           next stage, with the tube moved on, on longer tracks.
#   third:  a third KR 20 R1810-2 pin arm, pin_arm_c, appended last.
# The two committed layouts (check_layout: 0 failing rows each):
#   python3 -I tools/r1_131/mk_pins.py follow layouts/rover_cell_v2_ma2.json \
#     layouts/rover_cell_v2_ma2_follow.json '{"a":[-2.6,-1.6],"b":[-0.6,2.6],
#     "assign":{"pin_arm_a":[0,2,3,5],"pin_arm_b":[1,4,6,7,8]},"end_gap":0.2,"a_stow":-2.0}'
#   python3 -I tools/r1_131/mk_pins.py third layouts/rover_cell_v2_ma2.json \
#     layouts/rover_cell_v2_ma2_pin3.json '{"a":[-2.6,-1.45],"c":[-0.7,-0.45],
#     "assign":{"pin_arm_a":"0-3,12-15","pin_arm_c":"4-7,16-19,24-29","pin_arm_b":"8-11,20-23,30-35"}}'
import copy, json, sys

mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
d = json.load(open(src))
arms = {a['name']: a for a in d['arms']}
HALF = 0.25      # a carriage's half length: the beam runs 0.25 m past each end of the track
PLAT = 3.029     # half a 20 ft platform's length, 6.058 m


def holes(mods):
    return ','.join('%d-%d' % (4 * m, 4 * m + 3) for m in mods)


def set_track(a, lo, hi, transit_y):
    t = a['track']
    t['lo'], t['hi'] = lo, hi
    t['beam']['size'][1] = round(hi - lo + 2 * HALF, 3)
    t['beam']['pos'][1] = round((lo + hi) / 2.0, 4)
    a['lane_floor']['transit_shift_m'][1] = transit_y


def set_work(assign):
    # assign: arm -> its modules (a list) or its holes (a points string).
    for w in d['work']:
        if w['kind'] in ('locate', 'pin', 'swage') and w['arm'] in assign:
            v = assign[w['arm']]
            w['points'] = v if isinstance(v, str) else holes(v)


if mode == 'follow':
    name = P.get('name', 'rover_cell_v2_ma2_follow')
    h = P.get('holes', [[0, 1], [2, 3, 4], [5, 6, 7, 8]])
    for st, hh in zip(d['staging']['stages'], h):
        st['holes'] = ','.join(str(m) for m in hh)
    a, b = arms['pin_arm_a'], arms['pin_arm_b']
    a_lo, a_hi = P.get('a', [-3.1, -0.85])
    b_lo, b_hi = P.get('b', [-0.35, 2.6])
    # In transit both beams lie on one line at x = -3.80 on platform a, end to end.
    a_ty = round(-PLAT + P.get('end_gap', 0.01) - (a_lo - HALF), 3)
    b_ty = round(PLAT - P.get('end_gap', 0.01) - (b_hi + HALF), 3)
    set_track(a, a_lo, a_hi, a_ty)
    set_track(b, b_lo, b_hi, b_ty)
    a['wait_track'], b['wait_track'] = a_lo, b_hi
    a['stow_track'] = P.get('a_stow', a_lo)
    b['stow_track'] = P.get('b_stow', b_hi)
    set_work(P.get('assign', {'pin_arm_a': [0, 2, 3, 5, 6], 'pin_arm_b': [1, 4, 7, 8]}))
    d['name'] = name
    d['title'] = ("The rover cell with two module arms and pin arms that follow the tube: rover_cell_v2_ma2 with the "
                  "holes of stage 1's and stage 2's last modules worked at the next stage")
    d['summary'] = ("rover_cell_v2_ma2 (run 125) with pin arms that follow the tube (run 131, not planned): the holes of "
                    "module 2 are worked at stage 2 and those of module 5 at stage 3 (staging.stages[].holes), with the "
                    "tube moved on, so that the pin arms have work while the next stage's first rails and module are "
                    "set. pin_arm_a works modules 0, 2, 3 and 5 on a track of %.2f .. %.2f m, pin_arm_b modules 1, 4, 6, 7 "
                    "and 8 on one of %.2f .. %.2f m; in transit both beams lie end to end at x = -3.80 on platform a, "
                    "moved along Y to fit. Everything else as rover_cell_v2_ma2." % (a_lo, a_hi, b_lo, b_hi))
    for arm, mods in (('pin_arm_a', 'modules 0, 2, 3 and 5'), ('pin_arm_b', 'modules 1, 4, 6, 7 and 8')):
        arms[arm]['does'] += " Run 131: works %s, at the stages staging.stages[].holes names." % mods
elif mode == 'third':
    name = P.get('name', 'rover_cell_v2_ma2_pin3')
    a, b = arms['pin_arm_a'], arms['pin_arm_b']
    c = copy.deepcopy(a)
    c['name'] = 'pin_arm_c'
    cy = P.get('c_nest', -0.6)
    a_lo, a_hi = P.get('a', [-2.6, -1.7])
    b_lo, b_hi = P.get('b', [0.4, 2.6])
    c_lo, c_hi = P.get('c', [-0.75, -0.45])
    set_track(a, a_lo, a_hi, 0.0)
    set_track(b, b_lo, b_hi, 0.0)
    set_track(c, c_lo, c_hi, 0.0)
    a['wait_track'], b['wait_track'] = a_lo, b_hi
    a['stow_track'] = min(max(a['stow_track'], a_lo), a_hi)
    b['stow_track'] = min(max(b['stow_track'], b_lo), b_hi)
    c['wait_track'] = c['stow_track'] = P.get('c_wait', cy)
    c['stops'] = {'pins_take': [cy]}
    c['does'] = ("Stands on the lane's floor inside the portal on a short axis of its own between pin_arm_a's and "
                 "pin_arm_b's, 1.35 m from the tube's axis and 1.20 m below it, and locates, pins and swages from below "
                 "the middle of the work (run 131: a third pin arm, appended last).")
    c['track']['source'] = ("Designed here as an envelope, as pin_arm_a's: a belt-driven axis on a short beam standing on "
                            "the lane's floor inside the portal, the third of three on one line (run 131).")
    c['lane_floor']['basis'] = ("ours: on the lane's floor while the cell works, as pin_arm_a; in transit the arm on its beam "
                                "stands on platform a's deck between pin_arm_a's and pin_arm_b's beams, moved -2.690 m "
                                "across and 0.37 m up, its beam at x = -3.80 (run 131)")
    d['arms'].append(c)
    # A third magazine: a nest on the pin lane beside pin_arm_c.
    pins = next(st for st in d['stocks'] if st['name'] == 'pins_1')
    p3 = copy.deepcopy(pins)
    p3['name'] = 'pins_2'
    p3['pick_pos'][1] = cy
    p3['how'] = p3['how'].replace('beside pin_arm_b', 'beside pin_arm_c (run 131)')
    d['stocks'].insert(d['stocks'].index(pins) + 1, p3)
    lane = next(it for it in d['items'] if it['name'] == 'pin_lane')
    nest = copy.deepcopy(next(bx for bx in lane['boxes'] if bx['name'] == 'nest_1'))
    nest['name'] = 'nest_2'
    nest['pos'][1] = cy
    lane['boxes'].append(nest)
    for w in list(d['work']):
        if w['kind'] in ('locate', 'pin', 'swage', 'pins_take') and w['arm'] == 'pin_arm_b':
            w2 = copy.deepcopy(w)
            w2['arm'] = 'pin_arm_c'
            w2['points'] = '2' if w['kind'] == 'pins_take' else ''
            w2['note'] = w2['note'] + ' By pin_arm_c (run 131).'
            d['work'].insert(d['work'].index(w) + 1, w2)
    set_work(P.get('assign', {'pin_arm_a': '0-3,12-15,24-25', 'pin_arm_c': '4-7,16-19,26-29',
                              'pin_arm_b': '8-11,20-23,30-35'}))
    d['name'] = name
    d['title'] = ("The rover cell with two module arms and a third pin arm: rover_cell_v2_ma2 and a third KUKA KR 20 "
                  "R1810-2, pin_arm_c, on a short track between the two pin arms")
    d['summary'] = ("rover_cell_v2_ma2 (run 125) with a third pin arm (run 131, not planned): pin_arm_c, a KR 20 R1810-2 "
                    "on its own short track (%.2f .. %.2f m) on the pin arms' line on the lane floor between pin_arm_a's "
                    "(now %.2f .. %.2f m) and pin_arm_b's (now %.2f .. %.2f m), appended last, with a third magazine nest "
                    "(stock pins_2) on the pin lane at y = %.2f. At stages 1 and 2 each pin arm works one module (a the "
                    "-Y one, c the middle, b the +Y one); at stage 3 pin_arm_c works module 6 and half of module 7, "
                    "pin_arm_b the rest. In transit the three beams lie end to end at x = -3.80 on platform a. "
                    "Everything else as rover_cell_v2_ma2." % (c_lo, c_hi, a_lo, a_hi, b_lo, b_hi, cy))
else:
    raise SystemExit('unknown mode ' + mode)

d['stowed_apart'] = True  # The rows rack a/b stowed apart (src/layout_stowed.h).
json.dump(d, open(out, 'w'), indent=2)
open(out, 'a').write('\n')
