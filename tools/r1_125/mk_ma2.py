# Writes layouts/rover_cell_v2_ma2.json from rover_cell_v2.json (run 125): a
# second KR 210 R2700-2 module-setting station, mirrored across the lane onto
# platform a, which takes and sets every module from the pallet, now beyond
# platform a's -Y end; v2's module arm keeps the rails.
#   python3 -I tools/r1_125/mk_ma2.py layouts/rover_cell_v2.json layouts/rover_cell_v2_ma2.json ['{"x": -2.35}']
import copy, json, sys
src, out = sys.argv[1], sys.argv[2]
P = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
d = json.load(open(src))
NAME = P.get('name', 'rover_cell_v2_ma2')
X2 = P.get('x', -2.35)          # the new arm's base, across the lane from v2's (2.35)
PX = P.get('pallet_x', -3.21)   # the pallet, mirrored from v2's 3.21
NEW = 'module_arm_a'

d['name'] = NAME
d['title'] = ("The rover cell, version 2 with a second module arm: rover_cell_v2 and a second KUKA KR 210 R2700-2 "
              "on a track on platform a, mirrored across the lane, which sets every module; v2's module arm sets the rails")
d['summary'] = ("rover_cell_v2 (run 115) and a second module-setting station (run 125, not planned): a KUKA KR 210 R2700-2, "
                "module_arm_a, on a track of its own on platform a, the mirror of v2's module arm across the lane (base %.2f m "
                "from the tube's axis and 0.65 m below it, its beam on platform a's deck, over the pin arms' line on the lane "
                "floor). It takes every module from the pallet, which moves to platform a's -Y end (the mirror of v2's place), "
                "and sets them; v2's module_arm keeps the rail rack at platform b's +Y end and sets every rail. Rails and "
                "modules split by kind because the form has one rail rack (stock \"rails\", one pick point) that only an arm on "
                "platform b reaches, and because per stage four or three rails (about 10 s each) against three modules (about "
                "11 s each) is the most even split one rail rack allows. Everything else as rover_cell_v2: the rover, the pin "
                "arms, the bolt arm, the stages, the order of work and every process time." % abs(X2))

arms = d['arms']
ma = next(a for a in arms if a['name'] == 'module_arm')
V2_STOPS = copy.deepcopy(ma['stops'])
m2 = copy.deepcopy(ma)
# v2's arm: rails only.
ma['does'] = ("Stands on platform b and reaches across the lane: takes each rail from the rail rack beyond platform b's +Y "
              "end and sets it on the tube (run 125: the modules are module_arm_a's). Base 1.95 m across from the tube's "
              "axis and 0.65 m below it, as rover_cell_v2.")
ma['stops'] = {k: v for k, v in ma['stops'].items() if k in ('rail_take', 'rail_set')}
# The new arm: v2's arm mirrored through the plane x = 0.
m2['name'] = NEW
m2['does'] = ("Stands on platform a, the mirror of module_arm across the lane, and reaches across it over the pin arms' "
              "line: takes each module off the pallet beyond platform a's -Y end by its glass and sets it on its rails "
              "from straight opposite. Base %.2f m across from the tube's axis and 0.65 m below it (run 125)." % abs(X2))
m2['base_pos'] = [X2, 0.0, ma['base_pos'][2]]
m2['base_rpy_deg'] = [0, 0, -90]
m2['track']['beam']['pos'][0] = X2
m2['track']['source'] = ("Designed here as an envelope, as module_arm's: a floor-mounted linear unit of the KL 4000 kind on "
                         "a raised beam 0.68 m high standing on the deck of platform a (run 125).")
m2['stops'] = {k: v for k, v in V2_STOPS.items() if k in ('module_take', 'module_set')}
m2['rack'] = 'a'
m2['tools'][0]['name'] = 'module_gripper'
m2['tools'][0]['does'] = "Holds a module by its glass with suction cups (module_arm's combined gripper less the rail clamp, same envelope and mass)."
m2['first_tool'] = m2['stow_tool'] = 'module_gripper'


def mirror_joints(q):
    # Mirror through x = 0: joint 1's world angle 90 + q1 becomes
    # 180 - (90 + q1) = 90 - q1, which is q1' = 180 - q1 on a base turned -90.
    # Joints 4 and 6 roll about the arm's own axes and change sign; 2, 3 and 5
    # keep theirs.
    q = list(q)
    q1 = 180 - q[0]
    while q1 > 180:
        q1 -= 360
    while q1 < -180:
        q1 += 360
    return [q1, q[1], q[2], -q[3], q[4], -q[5]]


m2['wait_joints_deg'] = mirror_joints(ma['wait_joints_deg'])
m2['stow_joints_deg'] = mirror_joints(ma['stow_joints_deg'])
arms.append(m2)

for w in d['work']:
    if w['kind'] in ('module_take', 'module_set'):
        w['arm'] = NEW
        w['tool'] = 'module_gripper'
        w['note'] = w['note'] + " By module_arm_a (run 125)."

p = d['pallets'][0]
p['pos'][0] = PX
p['how'] = p['how'].replace("beyond platform b's -Y end", "beyond platform a's -Y end (run 125: the mirror of v2's place, "
                            "for module_arm_a)").replace("below the module arm's base", "below module_arm_a's base").replace(
                            "The module arm takes", "module_arm_a takes")
for port in d['ports']:
    if port['name'] == 'modules':
        port['frame_pos'][0] = PX
        port['zone']['pos'][0] = PX
        port['unit'] = port['unit'].replace("platform b's -Y end", "platform a's -Y end (run 125)")
for a in d['approaches']:
    if a['kind'] == 'module_take':
        a['note'] = a['note'].replace("beyond platform b's -Y end", "beyond platform a's -Y end in run 125, as on platform b in 115")
json.dump(d, open(out, 'w'), indent=2)
open(out, 'a').write('\n')

# In transit module_arm_a's beam (x -2.78 .. -1.92 on platform a's deck)
# stands where v2 carried the pin lane (x -2.709) and next to the pin arms'
# beams (x -3.119): the checker has no row for two things stowed on one
# platform, so they move out by box arithmetic: the pin arms' beams to
# x = PIN_TX, the pin lane and its nests to x = LANE_TX.
PIN_TX = P.get('pin_tx', -3.80)
LANE_TX = P.get('lane_tx', -3.40)


def set_shift(obj, x_work, x_transit, why):
    lf = obj['lane_floor']
    lf['transit_shift_m'] = [round(x_transit - x_work, 3), 0.0, 0.37]
    lf['basis'] = lf['basis'].split(', moved')[0].replace(', the beam centred across the platform', '') + why


for a in d['arms']:
    if a['name'] in ('pin_arm_a', 'pin_arm_b'):
        set_shift(a, a['base_pos'][0], PIN_TX,
                  ", moved %.3f m across and 0.37 m up, its beam at x = %.2f, beside platform a's outer side "
                  "(run 125: module_arm_a's beam stands at x -2.78 .. -1.92)" % (PIN_TX - a['base_pos'][0], PIN_TX))
for it in d['items']:
    if it['name'] == 'pin_lane':
        set_shift(it, it['boxes'][0]['pos'][0], LANE_TX,
                  ", moved %.3f m across, the lane at x = %.2f between the pin arms' beams and module_arm_a's "
                  "(run 125)" % (LANE_TX - it['boxes'][0]['pos'][0], LANE_TX))
for s in d['stocks']:
    if s.get('lane_floor'):
        s['lane_floor']['transit_shift_m'] = [round(LANE_TX - s['pick_pos'][0], 3), 0.0, 0.37]
        s['lane_floor']['basis'] = "ours: on the pin lane's nest (item pin_lane), moved as it is (run 125)"
json.dump(d, open(out, 'w'), indent=2)
open(out, 'a').write('\n')
